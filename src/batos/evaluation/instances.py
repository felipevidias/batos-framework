"""Instance-level evaluation using IoU and Hungarian matching."""

from dataclasses import dataclass

import numpy as np
from scipy.optimize import linear_sum_assignment


@dataclass(frozen=True)
class InstanceEvaluationConfig:
    """Configuration for labeled-instance evaluation."""

    minimum_gt_area: int = 1_000
    ignore_gt_border: bool = False
    thresholds: tuple[float, ...] = (0.25, 0.50)


@dataclass(frozen=True)
class InstanceMetric:
    """Metrics calculated at one IoU threshold."""

    method: str
    threshold: float
    gt_valid: int
    pred_total: int
    pred_eval: int
    pred_ignored_border: int
    true_positives: int
    false_positives: int
    false_negatives: int
    precision: float
    recall: float
    f1: float
    oversegmentation_ratio: float

    def to_row(self) -> dict[str, object]:
        """Return the historical BA-TOS CSV representation."""
        return {
            "method": self.method,
            "threshold": self.threshold,
            "gt_valid": self.gt_valid,
            "pred_total": self.pred_total,
            "pred_eval": self.pred_eval,
            "pred_ignored_border": self.pred_ignored_border,
            "tp": self.true_positives,
            "fp": self.false_positives,
            "fn": self.false_negatives,
            "precision": self.precision,
            "recall": self.recall,
            "f1": self.f1,
            "overseg_ratio_pred_eval_gt": (
                self.oversegmentation_ratio
            ),
        }


@dataclass(frozen=True)
class InstanceMatch:
    """One accepted ground-truth/prediction correspondence."""

    threshold: float
    gt_id: int
    pred_id: int
    iou: float

    def to_row(self) -> dict[str, int | float]:
        """Return the historical match CSV representation."""
        return {
            "threshold": self.threshold,
            "gt_id": self.gt_id,
            "pred_id": self.pred_id,
            "iou": self.iou,
        }


@dataclass(frozen=True)
class InstanceEvaluationResult:
    """Complete result of instance-level evaluation."""

    metrics: tuple[InstanceMetric, ...]
    matches: tuple[InstanceMatch, ...]

    valid_gt_ids: frozenset[int]
    ignored_gt_ids: frozenset[int]
    evaluated_prediction_ids: frozenset[int]
    ignored_prediction_ids: frozenset[int]

    iou_matrix: np.ndarray
    gt_ids: tuple[int, ...]
    prediction_ids: tuple[int, ...]


def border_label_ids(labels: np.ndarray) -> set[int]:
    """Return positive labels touching any face of the volume."""
    labels = np.asarray(labels)

    values = np.concatenate(
        [
            labels[0, :, :].ravel(),
            labels[-1, :, :].ravel(),
            labels[:, 0, :].ravel(),
            labels[:, -1, :].ravel(),
            labels[:, :, 0].ravel(),
            labels[:, :, -1].ravel(),
        ]
    )

    values = values[values > 0]

    return set(values.astype(np.int64).tolist())


def label_sizes(labels: np.ndarray) -> dict[int, int]:
    """Return the voxel count of each positive label."""
    label_ids, counts = np.unique(
        labels,
        return_counts=True,
    )

    positive = label_ids > 0

    return {
        int(label_id): int(count)
        for label_id, count in zip(
            label_ids[positive],
            counts[positive],
            strict=True,
        )
    }


def label_intersections(
    ground_truth: np.ndarray,
    prediction: np.ndarray,
) -> dict[tuple[int, int], int]:
    """Count voxel intersections for GT/prediction label pairs."""
    overlap_mask = (
        (ground_truth > 0)
        & (prediction > 0)
    )

    gt_overlap = ground_truth[overlap_mask]
    pred_overlap = prediction[overlap_mask]

    if gt_overlap.size == 0:
        return {}

    prediction_code_base = int(prediction.max()) + 1

    codes = (
        gt_overlap * prediction_code_base
        + pred_overlap
    )

    unique_codes, counts = np.unique(
        codes,
        return_counts=True,
    )

    intersections: dict[tuple[int, int], int] = {}

    for code, count in zip(
        unique_codes,
        counts,
        strict=True,
    ):
        gt_id = int(code // prediction_code_base)
        pred_id = int(code % prediction_code_base)

        intersections[(gt_id, pred_id)] = int(count)

    return intersections


def evaluate_instances(
    ground_truth: np.ndarray,
    prediction: np.ndarray,
    config: InstanceEvaluationConfig,
    method_name: str = "method",
) -> InstanceEvaluationResult:
    """Evaluate predicted instances against labeled ground truth."""
    ground_truth = np.asarray(
        ground_truth,
        dtype=np.int64,
    )

    prediction = np.asarray(
        prediction,
        dtype=np.int64,
    )

    if ground_truth.ndim != 3:
        raise ValueError(
            "Ground-truth labels must be three-dimensional"
        )

    if prediction.ndim != 3:
        raise ValueError(
            "Prediction labels must be three-dimensional"
        )

    if ground_truth.shape != prediction.shape:
        raise ValueError(
            "Ground truth and prediction must have equal shapes: "
            f"gt={ground_truth.shape}, pred={prediction.shape}"
        )

    if config.minimum_gt_area < 0:
        raise ValueError(
            "minimum_gt_area cannot be negative"
        )

    if not config.thresholds:
        raise ValueError(
            "At least one IoU threshold is required"
        )

    for threshold in config.thresholds:
        if not 0.0 <= threshold <= 1.0:
            raise ValueError(
                "IoU thresholds must be between zero and one"
            )

    gt_sizes = label_sizes(ground_truth)
    prediction_sizes = label_sizes(prediction)

    ignored_border_ids = (
        border_label_ids(ground_truth)
        if config.ignore_gt_border
        else set()
    )

    valid_gt_ids = {
        gt_id
        for gt_id, size in gt_sizes.items()
        if (
            size >= config.minimum_gt_area
            and gt_id not in ignored_border_ids
        )
    }

    ignored_gt_ids = (
        set(gt_sizes)
        - valid_gt_ids
    )

    intersections = label_intersections(
        ground_truth,
        prediction,
    )

    overlaps_by_prediction: dict[
        int,
        list[tuple[int, int]],
    ] = {}

    for (gt_id, prediction_id), intersection in (
        intersections.items()
    ):
        overlaps_by_prediction.setdefault(
            prediction_id,
            [],
        ).append((gt_id, intersection))

    evaluated_prediction_ids: set[int] = set()
    ignored_prediction_ids: set[int] = set()

    for prediction_id in prediction_sizes:
        overlaps = overlaps_by_prediction.get(
            prediction_id,
            [],
        )

        if not overlaps:
            evaluated_prediction_ids.add(
                prediction_id
            )
            continue

        valid_overlap = sum(
            intersection
            for gt_id, intersection in overlaps
            if gt_id in valid_gt_ids
        )

        ignored_overlap = sum(
            intersection
            for gt_id, intersection in overlaps
            if gt_id in ignored_gt_ids
        )

        if ignored_overlap > valid_overlap:
            ignored_prediction_ids.add(
                prediction_id
            )
        else:
            evaluated_prediction_ids.add(
                prediction_id
            )

    gt_ids = tuple(sorted(valid_gt_ids))
    prediction_ids = tuple(
        sorted(evaluated_prediction_ids)
    )

    gt_index = {
        gt_id: index
        for index, gt_id in enumerate(gt_ids)
    }

    prediction_index = {
        prediction_id: index
        for index, prediction_id in enumerate(
            prediction_ids
        )
    }

    iou_matrix = np.zeros(
        (
            len(gt_ids),
            len(prediction_ids),
        ),
        dtype=np.float64,
    )

    for (
        gt_id,
        prediction_id,
    ), intersection in intersections.items():
        if (
            gt_id not in valid_gt_ids
            or prediction_id
            not in evaluated_prediction_ids
        ):
            continue

        gt_size = gt_sizes[gt_id]
        prediction_size = prediction_sizes[
            prediction_id
        ]

        union = (
            gt_size
            + prediction_size
            - intersection
        )

        if union > 0:
            iou_matrix[
                gt_index[gt_id],
                prediction_index[prediction_id],
            ] = intersection / union

    metric_rows: list[InstanceMetric] = []
    match_rows: list[InstanceMatch] = []

    for threshold in config.thresholds:
        matched: list[tuple[int, int, float]] = []

        if iou_matrix.size > 0:
            cost_matrix = 1.0 - iou_matrix

            row_indices, column_indices = (
                linear_sum_assignment(
                    cost_matrix
                )
            )

            matched = [
                (
                    gt_ids[row_index],
                    prediction_ids[column_index],
                    float(
                        iou_matrix[
                            row_index,
                            column_index,
                        ]
                    ),
                )
                for row_index, column_index in zip(
                    row_indices,
                    column_indices,
                    strict=True,
                )
                if (
                    iou_matrix[
                        row_index,
                        column_index,
                    ]
                    >= threshold
                )
            ]

        matched_gt_ids = {
            gt_id
            for gt_id, _, _ in matched
        }

        matched_prediction_ids = {
            prediction_id
            for _, prediction_id, _ in matched
        }

        true_positives = len(matched)
        false_positives = (
            len(evaluated_prediction_ids)
            - len(matched_prediction_ids)
        )
        false_negatives = (
            len(valid_gt_ids)
            - len(matched_gt_ids)
        )

        precision_denominator = (
            true_positives
            + false_positives
        )

        recall_denominator = (
            true_positives
            + false_negatives
        )

        precision = (
            true_positives
            / precision_denominator
            if precision_denominator
            else 0.0
        )

        recall = (
            true_positives
            / recall_denominator
            if recall_denominator
            else 0.0
        )

        f1 = (
            2.0
            * precision
            * recall
            / (precision + recall)
            if precision + recall
            else 0.0
        )

        oversegmentation_ratio = (
            len(evaluated_prediction_ids)
            / len(valid_gt_ids)
            if valid_gt_ids
            else 0.0
        )

        metric_rows.append(
            InstanceMetric(
                method=method_name,
                threshold=float(threshold),
                gt_valid=len(valid_gt_ids),
                pred_total=len(prediction_sizes),
                pred_eval=len(
                    evaluated_prediction_ids
                ),
                pred_ignored_border=len(
                    ignored_prediction_ids
                ),
                true_positives=true_positives,
                false_positives=false_positives,
                false_negatives=false_negatives,
                precision=precision,
                recall=recall,
                f1=f1,
                oversegmentation_ratio=(
                    oversegmentation_ratio
                ),
            )
        )

        match_rows.extend(
            InstanceMatch(
                threshold=float(threshold),
                gt_id=gt_id,
                pred_id=prediction_id,
                iou=iou,
            )
            for gt_id, prediction_id, iou in matched
        )

    return InstanceEvaluationResult(
        metrics=tuple(metric_rows),
        matches=tuple(match_rows),
        valid_gt_ids=frozenset(valid_gt_ids),
        ignored_gt_ids=frozenset(ignored_gt_ids),
        evaluated_prediction_ids=frozenset(
            evaluated_prediction_ids
        ),
        ignored_prediction_ids=frozenset(
            ignored_prediction_ids
        ),
        iou_matrix=iou_matrix,
        gt_ids=gt_ids,
        prediction_ids=prediction_ids,
    )
