"""Split, merge and complex-error analysis for 3D instance labels."""

from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from batos.evaluation.instances import (
    border_label_ids,
    label_intersections,
    label_sizes,
)
from batos.io import read_grayscale_volume


@dataclass(frozen=True)
class StructuralErrorConfig:
    """Thresholds controlling significant overlap relationships."""

    minimum_gt_area: int = 1
    ignore_gt_border: bool = False
    minimum_intersection_voxels: int = 1
    minimum_gt_fraction: float = 0.10
    minimum_prediction_fraction: float = 0.10


@dataclass(frozen=True)
class StructuralErrorResult:
    """Tables and aggregate counts from overlap-graph analysis."""

    summary: dict[str, int | float]
    gt_rows: tuple[dict[str, Any], ...]
    prediction_rows: tuple[dict[str, Any], ...]
    edge_rows: tuple[dict[str, Any], ...]


def _validate_config(config: StructuralErrorConfig) -> None:
    if config.minimum_gt_area < 0:
        raise ValueError("minimum_gt_area cannot be negative")

    if config.minimum_intersection_voxels < 1:
        raise ValueError("minimum_intersection_voxels must be at least one")

    for value, name in (
        (config.minimum_gt_fraction, "minimum_gt_fraction"),
        (
            config.minimum_prediction_fraction,
            "minimum_prediction_fraction",
        ),
    ):
        if not 0.0 <= value <= 1.0:
            raise ValueError(f"{name} must be between zero and one")


def analyze_structural_errors(
    ground_truth: np.ndarray,
    prediction: np.ndarray,
    config: StructuralErrorConfig | None = None,
) -> StructuralErrorResult:
    """Classify one-to-one, split, merge, complex, missed and spurious cases."""
    config = config or StructuralErrorConfig()
    _validate_config(config)

    ground_truth = np.asarray(ground_truth, dtype=np.int64)
    prediction = np.asarray(prediction, dtype=np.int64)

    if ground_truth.ndim != 3 or prediction.ndim != 3:
        raise ValueError("Ground truth and prediction must be 3D")

    if ground_truth.shape != prediction.shape:
        raise ValueError("Ground truth and prediction shapes must match")

    gt_sizes_all = label_sizes(ground_truth)
    pred_sizes = label_sizes(prediction)
    ignored_border = (
        border_label_ids(ground_truth)
        if config.ignore_gt_border
        else set()
    )
    valid_gt = {
        gt_id
        for gt_id, size in gt_sizes_all.items()
        if size >= config.minimum_gt_area and gt_id not in ignored_border
    }
    gt_sizes = {gt_id: gt_sizes_all[gt_id] for gt_id in valid_gt}
    intersections = label_intersections(ground_truth, prediction)

    gt_neighbors: dict[int, set[int]] = {gt_id: set() for gt_id in valid_gt}
    pred_neighbors: dict[int, set[int]] = {
        pred_id: set() for pred_id in pred_sizes
    }
    edge_rows: list[dict[str, Any]] = []

    for (gt_id, pred_id), intersection in sorted(intersections.items()):
        if gt_id not in valid_gt or pred_id not in pred_sizes:
            continue

        gt_fraction = intersection / max(1, gt_sizes[gt_id])
        pred_fraction = intersection / max(1, pred_sizes[pred_id])
        significant = (
            intersection >= config.minimum_intersection_voxels
            and gt_fraction >= config.minimum_gt_fraction
            and pred_fraction >= config.minimum_prediction_fraction
        )

        edge_rows.append(
            {
                "gt_id": gt_id,
                "pred_id": pred_id,
                "intersection": intersection,
                "gt_fraction": gt_fraction,
                "prediction_fraction": pred_fraction,
                "significant": significant,
            }
        )

        if significant:
            gt_neighbors[gt_id].add(pred_id)
            pred_neighbors[pred_id].add(gt_id)

    gt_rows: list[dict[str, Any]] = []

    for gt_id in sorted(valid_gt):
        neighbors = sorted(gt_neighbors[gt_id])

        if not neighbors:
            classification = "missed"
        elif len(neighbors) == 1:
            pred_id = neighbors[0]
            classification = (
                "one_to_one"
                if len(pred_neighbors[pred_id]) == 1
                else "merge_member"
            )
        elif all(len(pred_neighbors[pred_id]) == 1 for pred_id in neighbors):
            classification = "split"
        else:
            classification = "complex"

        gt_rows.append(
            {
                "gt_id": gt_id,
                "volume": gt_sizes[gt_id],
                "classification": classification,
                "prediction_count": len(neighbors),
                "prediction_ids": ";".join(map(str, neighbors)),
            }
        )

    prediction_rows: list[dict[str, Any]] = []

    for pred_id in sorted(pred_sizes):
        neighbors = sorted(pred_neighbors[pred_id])

        if not neighbors:
            classification = "spurious"
        elif len(neighbors) == 1:
            gt_id = neighbors[0]
            classification = (
                "one_to_one"
                if len(gt_neighbors[gt_id]) == 1
                else "split_member"
            )
        elif all(len(gt_neighbors[gt_id]) == 1 for gt_id in neighbors):
            classification = "merge"
        else:
            classification = "complex"

        prediction_rows.append(
            {
                "pred_id": pred_id,
                "volume": pred_sizes[pred_id],
                "classification": classification,
                "gt_count": len(neighbors),
                "gt_ids": ";".join(map(str, neighbors)),
            }
        )

    def count(rows: list[dict[str, Any]], classification: str) -> int:
        return sum(row["classification"] == classification for row in rows)

    gt_count = len(gt_rows)
    pred_count = len(prediction_rows)
    split_events = count(gt_rows, "split")
    merge_events = count(prediction_rows, "merge")
    complex_gt = count(gt_rows, "complex")
    complex_pred = count(prediction_rows, "complex")

    summary: dict[str, int | float] = {
        "gt_instances": gt_count,
        "prediction_instances": pred_count,
        "one_to_one_gt": count(gt_rows, "one_to_one"),
        "missed_gt": count(gt_rows, "missed"),
        "split_events": split_events,
        "merge_member_gt": count(gt_rows, "merge_member"),
        "complex_gt": complex_gt,
        "one_to_one_prediction": count(prediction_rows, "one_to_one"),
        "spurious_prediction": count(prediction_rows, "spurious"),
        "merge_events": merge_events,
        "split_member_prediction": count(prediction_rows, "split_member"),
        "complex_prediction": complex_pred,
        "split_rate_gt": split_events / gt_count if gt_count else 0.0,
        "miss_rate_gt": count(gt_rows, "missed") / gt_count if gt_count else 0.0,
        "merge_rate_prediction": (
            merge_events / pred_count if pred_count else 0.0
        ),
        "spurious_rate_prediction": (
            count(prediction_rows, "spurious") / pred_count
            if pred_count
            else 0.0
        ),
    }

    return StructuralErrorResult(
        summary=summary,
        gt_rows=tuple(gt_rows),
        prediction_rows=tuple(prediction_rows),
        edge_rows=tuple(edge_rows),
    )


def run_structural_error_analysis(
    ground_truth_path: str | Path,
    prediction_path: str | Path,
    output_dir: str | Path,
    config: StructuralErrorConfig | None = None,
    prefix: str = "structural",
    verbose: bool = True,
) -> StructuralErrorResult:
    """Analyze structural errors and write four CSV artifacts."""
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    result = analyze_structural_errors(
        ground_truth=read_grayscale_volume(ground_truth_path),
        prediction=read_grayscale_volume(prediction_path),
        config=config,
    )

    pd.DataFrame([result.summary]).to_csv(
        output_dir / f"{prefix}_summary.csv",
        index=False,
    )
    pd.DataFrame(result.gt_rows).to_csv(
        output_dir / f"{prefix}_gt_instances.csv",
        index=False,
    )
    pd.DataFrame(result.prediction_rows).to_csv(
        output_dir / f"{prefix}_prediction_instances.csv",
        index=False,
    )
    pd.DataFrame(result.edge_rows).to_csv(
        output_dir / f"{prefix}_overlap_edges.csv",
        index=False,
    )

    if verbose:
        print("[structural]", asdict(config or StructuralErrorConfig()))
        for key, value in result.summary.items():
            print(f"[structural] {key} = {value}")

    return result
