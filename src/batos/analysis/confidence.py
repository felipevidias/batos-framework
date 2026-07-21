"""Explainable confidence scores for segmented 3D grain instances."""

from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from scipy import ndimage as ndi
from skimage.feature import peak_local_max

from batos.io import read_grayscale_volume, write_volume
from batos.preprocessing import robust_uint8


@dataclass(frozen=True)
class ConfidenceConfig:
    """Weights and scale parameters for instance confidence."""

    shell_radius: int = 2
    peak_min_distance_factor: float = 0.35
    minimum_peak_distance: int = 2
    peak_threshold_factor: float = 0.20
    minimum_peak_threshold: float = 1.0

    weight_volume: float = 0.25
    weight_shape: float = 0.20
    weight_boundary: float = 0.15
    weight_contrast: float = 0.20
    weight_peak: float = 0.20

    high_threshold: float = 0.75
    medium_threshold: float = 0.50


@dataclass(frozen=True)
class ConfidenceResult:
    """Per-instance confidence rows and confidence label volume."""

    rows: tuple[dict[str, Any], ...]
    confidence_volume: np.ndarray
    summary: dict[str, int | float]


def _border_touch(mask: np.ndarray) -> bool:
    return bool(
        mask[0].any()
        or mask[-1].any()
        or mask[:, 0].any()
        or mask[:, -1].any()
        or mask[:, :, 0].any()
        or mask[:, :, -1].any()
    )


def _robust_volume_scores(volumes: np.ndarray) -> np.ndarray:
    logs = np.log(np.maximum(volumes.astype(np.float64), 1.0))
    median = float(np.median(logs))
    mad = float(np.median(np.abs(logs - median)))
    scale = max(0.20, 1.4826 * mad)
    return np.exp(-np.abs(logs - median) / (2.5 * scale))


def _confidence_level(score: float, config: ConfidenceConfig) -> str:
    if score >= config.high_threshold:
        return "high"
    if score >= config.medium_threshold:
        return "medium"
    return "low"


def estimate_instance_confidence(
    labels: np.ndarray,
    image: np.ndarray | None = None,
    config: ConfidenceConfig | None = None,
) -> ConfidenceResult:
    """Estimate explainable confidence from size, shape, boundary and peaks."""
    config = config or ConfidenceConfig()
    labels = np.asarray(labels)

    if labels.ndim != 3:
        raise ValueError(f"Expected a 3D label volume, got {labels.shape}")

    image_uint8: np.ndarray | None = None
    if image is not None:
        image_uint8 = robust_uint8(np.asarray(image))
        if image_uint8.shape != labels.shape:
            raise ValueError("Image and labels must have equal shapes")

    label_ids, counts = np.unique(labels, return_counts=True)
    positive = label_ids > 0
    label_ids = label_ids[positive].astype(np.int64)
    volumes = counts[positive].astype(np.int64)

    if label_ids.size == 0:
        return ConfidenceResult(
            rows=(),
            confidence_volume=np.zeros(labels.shape, dtype=np.uint16),
            summary={
                "instances": 0,
                "mean_confidence": 0.0,
                "high_confidence": 0,
                "medium_confidence": 0,
                "low_confidence": 0,
            },
        )

    volume_scores = _robust_volume_scores(volumes)
    intensity_scale = 255.0

    if image_uint8 is not None:
        p5, p95 = np.percentile(image_uint8, [5, 95])
        intensity_scale = max(1.0, float(p95 - p5))

    weights = np.asarray(
        [
            config.weight_volume,
            config.weight_shape,
            config.weight_boundary,
            config.weight_contrast,
            config.weight_peak,
        ],
        dtype=np.float64,
    )

    if np.any(weights < 0) or float(weights.sum()) <= 0:
        raise ValueError("Confidence weights must be non-negative and non-zero")

    weights /= weights.sum()
    rows: list[dict[str, Any]] = []
    confidence_volume = np.zeros(labels.shape, dtype=np.uint16)
    structure = ndi.generate_binary_structure(3, 1)
    object_slices = ndi.find_objects(labels.astype(np.int64, copy=False))

    for index, (label_id, volume) in enumerate(
        zip(label_ids, volumes, strict=True)
    ):
        object_index = int(label_id) - 1
        component_slice = (
            object_slices[object_index]
            if 0 <= object_index < len(object_slices)
            else None
        )

        if component_slice is None:
            continue

        dimensions = np.asarray(
            [axis.stop - axis.start for axis in component_slice],
            dtype=np.int64,
        )
        bbox_volume = int(np.prod(dimensions))
        fill = float(volume / max(1, bbox_volume))
        elongation = float(dimensions.max() / max(1, dimensions.min()))

        fill_score = float(np.clip(fill / 0.30, 0.0, 1.0))
        elongation_score = float(np.exp(-max(0.0, elongation - 1.0) / 4.0))
        shape_score = float(np.sqrt(fill_score * elongation_score))
        border_touch = any(
            axis.start == 0 or axis.stop == labels.shape[dimension]
            for dimension, axis in enumerate(component_slice)
        )
        boundary_score = 0.25 if border_touch else 1.0

        local_labels = labels[component_slice]
        local_mask = local_labels == label_id
        distance = ndi.distance_transform_edt(local_mask)
        equivalent_radius = float(
            (3.0 * float(volume) / (4.0 * np.pi)) ** (1.0 / 3.0)
        )
        peak_min_distance = max(
            config.minimum_peak_distance,
            int(round(config.peak_min_distance_factor * equivalent_radius)),
        )
        peak_threshold = max(
            config.minimum_peak_threshold,
            config.peak_threshold_factor * equivalent_radius,
        )
        peaks = peak_local_max(
            distance,
            labels=local_mask.astype(np.uint8),
            min_distance=peak_min_distance,
            threshold_abs=peak_threshold,
            exclude_border=False,
        )
        peak_count = int(len(peaks))
        peak_score = 1.0 if peak_count == 1 else float(1.0 / max(1, peak_count))

        interior_mean = float("nan")
        shell_mean = float("nan")
        contrast = float("nan")
        contrast_score = 0.5

        margin = max(1, config.shell_radius)
        expanded_slice = tuple(
            slice(
                max(0, axis.start - margin),
                min(labels.shape[dimension], axis.stop + margin),
            )
            for dimension, axis in enumerate(component_slice)
        )
        expanded_mask = labels[expanded_slice] == label_id

        if image_uint8 is not None:
            local_image = image_uint8[expanded_slice]
            interior_values = local_image[expanded_mask]
            dilated = ndi.binary_dilation(
                expanded_mask,
                structure=structure,
                iterations=margin,
            )
            shell = dilated & ~expanded_mask
            shell_values = local_image[shell]
            interior_mean = float(interior_values.mean())
            shell_mean = (
                float(shell_values.mean())
                if shell_values.size
                else interior_mean
            )
            contrast = abs(interior_mean - shell_mean)
            contrast_score = float(
                np.clip(
                    contrast / max(1.0, 0.12 * intensity_scale),
                    0.0,
                    1.0,
                )
            )

        component_scores = np.asarray(
            [
                volume_scores[index],
                shape_score,
                boundary_score,
                contrast_score,
                peak_score,
            ],
            dtype=np.float64,
        )
        confidence = float(np.dot(weights, component_scores))
        confidence = float(np.clip(confidence, 0.0, 1.0))
        level = _confidence_level(confidence, config)
        weakest_index = int(np.argmin(component_scores))
        weakest_component = (
            "volume",
            "shape",
            "boundary",
            "contrast",
            "peak_ambiguity",
        )[weakest_index]

        rows.append(
            {
                "label_id": int(label_id),
                "volume": int(volume),
                "equivalent_radius": equivalent_radius,
                "bbox_z": int(dimensions[0]),
                "bbox_y": int(dimensions[1]),
                "bbox_x": int(dimensions[2]),
                "fill": fill,
                "elongation": elongation,
                "touches_boundary": border_touch,
                "peak_count": peak_count,
                "interior_mean": interior_mean,
                "shell_mean": shell_mean,
                "shell_contrast": contrast,
                "volume_score": float(volume_scores[index]),
                "shape_score": shape_score,
                "boundary_score": boundary_score,
                "contrast_score": contrast_score,
                "peak_score": peak_score,
                "confidence": confidence,
                "confidence_level": level,
                "weakest_component": weakest_component,
            }
        )
        confidence_region = confidence_volume[expanded_slice]
        confidence_region[expanded_mask] = np.uint16(round(confidence * 65_535))

    confidences = np.asarray([row["confidence"] for row in rows], dtype=float)
    summary: dict[str, int | float] = {
        "instances": len(rows),
        "mean_confidence": float(confidences.mean()),
        "median_confidence": float(np.median(confidences)),
        "minimum_confidence": float(confidences.min()),
        "maximum_confidence": float(confidences.max()),
        "high_confidence": sum(row["confidence_level"] == "high" for row in rows),
        "medium_confidence": sum(
            row["confidence_level"] == "medium" for row in rows
        ),
        "low_confidence": sum(row["confidence_level"] == "low" for row in rows),
    }

    return ConfidenceResult(
        rows=tuple(rows),
        confidence_volume=confidence_volume,
        summary=summary,
    )


def run_confidence_analysis(
    labels_path: str | Path,
    output_dir: str | Path,
    image_path: str | Path | None = None,
    prefix: str = "confidence",
    config: ConfidenceConfig | None = None,
    verbose: bool = True,
) -> ConfidenceResult:
    """Estimate confidence and write CSV, JSON and uint16 TIFF artifacts."""
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    labels = read_grayscale_volume(labels_path)
    image = read_grayscale_volume(image_path) if image_path is not None else None
    result = estimate_instance_confidence(labels, image=image, config=config)

    rows_path = output_dir / f"{prefix}_instances.csv"
    summary_path = output_dir / f"{prefix}_summary.csv"
    volume_path = output_dir / f"{prefix}_volume_uint16.tif"
    pd.DataFrame(result.rows).to_csv(rows_path, index=False)
    pd.DataFrame([result.summary]).to_csv(summary_path, index=False)
    write_volume(volume_path, result.confidence_volume)

    if verbose:
        print("[confidence]", asdict(config or ConfidenceConfig()))
        print(f"[confidence] instances = {result.summary['instances']}")
        print(
            "[confidence] mean = "
            f"{float(result.summary['mean_confidence']):.4f}"
        )
        print(f"[confidence] wrote = {output_dir}")

    return result
