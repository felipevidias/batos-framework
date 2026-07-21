"""Local watershed splitting of potentially merged 3D instances."""

from dataclasses import asdict, dataclass
import math
from typing import Literal

import numpy as np
from scipy import ndimage as ndi
from skimage.feature import peak_local_max
from skimage.segmentation import watershed


OverflowPolicy = Literal["skip", "topk"]


@dataclass(frozen=True)
class LocalSplitConfig:
    """Parameters for splitting large predicted labels."""

    merge_min_volume: int = 20_000
    min_split_part_size: int = 3_000
    peak_min_distance: int = 12
    peak_threshold: float = 6.0
    max_peaks: int = 4

    bbox_margin: int = 2
    connectivity: int = 1

    grain_volume_median: float | None = None
    expected_parts_extra: int = 0
    overflow_policy: OverflowPolicy = "skip"


@dataclass(frozen=True)
class AutoLocalSplitConfig:
    """Rules used to infer local-split parameters from label volumes."""

    trim_low_percentile: float = 10.0
    trim_high_percentile: float = 90.0
    minimum_clean_labels: int = 5

    merge_volume_factor: float = 1.8
    minimum_part_factor: float = 0.25
    peak_distance_factor: float = 0.45
    peak_threshold_factor: float = 0.25

    minimum_peak_distance: int = 3
    minimum_peak_threshold: float = 2.0
    max_peaks_global_cap: int = 6

    bbox_margin: int = 2
    connectivity: int = 1
    expected_parts_extra: int = 1
    overflow_policy: OverflowPolicy = "skip"

    @classmethod
    def paper(cls) -> "AutoLocalSplitConfig":
        """Return the BA-TOS-LS-AUTO configuration used for the paper."""
        return cls()

    @classmethod
    def tile(cls) -> "AutoLocalSplitConfig":
        """Return the more permissive full-image pilot-tile configuration."""
        return cls(
            merge_volume_factor=1.5,
            minimum_part_factor=0.18,
            peak_distance_factor=0.35,
            peak_threshold_factor=0.18,
            minimum_peak_distance=5,
            minimum_peak_threshold=2.0,
            max_peaks_global_cap=12,
            expected_parts_extra=2,
            overflow_policy="topk",
        )


@dataclass(frozen=True)
class AutoSplitParameters:
    """Automatically inferred grain scale and splitting parameters."""

    grain_volume_median: float
    grain_volume_q25: float
    grain_volume_q75: float
    equivalent_radius: float

    merge_min_volume: int
    min_split_part_size: int
    peak_min_distance: int
    peak_threshold: float
    max_peaks_global_cap: int

    def to_legacy_dict(self) -> dict[str, int | float]:
        """Return names used by the historical BA-TOS scripts."""
        return {
            "grain_volume_median": self.grain_volume_median,
            "grain_volume_q25": self.grain_volume_q25,
            "grain_volume_q75": self.grain_volume_q75,
            "equivalent_radius": self.equivalent_radius,
            "MERGE_MIN_VOLUME": self.merge_min_volume,
            "MIN_SPLIT_PART_SIZE": self.min_split_part_size,
            "PEAK_MIN_DISTANCE": self.peak_min_distance,
            "PEAK_THRESHOLD": self.peak_threshold,
            "MAX_PEAKS_GLOBAL_CAP": self.max_peaks_global_cap,
        }

    def to_dict(self) -> dict[str, int | float]:
        """Return serializable snake-case parameters."""
        return asdict(self)


@dataclass(frozen=True)
class LocalSplitStatistics:
    """Counters generated during local splitting."""

    original_labels: int
    new_labels: int
    candidate_large_labels: int
    labels_split: int
    labels_kept_unsplit: int
    labels_skipped_too_many_peaks: int
    labels_topk_peaks_used: int
    small_split_parts_removed: int

    def to_dict(self) -> dict[str, int]:
        """Return a serializable representation."""
        return asdict(self)


@dataclass(frozen=True)
class LocalSplitResult:
    """Output labels and diagnostic counters."""

    labels: np.ndarray
    statistics: LocalSplitStatistics


@dataclass(frozen=True)
class AutoLocalSplitResult:
    """Output from automatic parameter estimation and local splitting."""

    labels: np.ndarray
    statistics: LocalSplitStatistics
    parameters: AutoSplitParameters


def positive_label_sizes(labels: np.ndarray) -> np.ndarray:
    """Return voxel counts for all positive label IDs."""
    labels = np.asarray(labels)

    ids, counts = np.unique(labels, return_counts=True)
    positive = ids > 0

    return counts[positive].astype(np.float64, copy=False)


def estimate_auto_split_parameters(
    labels: np.ndarray,
    config: AutoLocalSplitConfig | None = None,
) -> AutoSplitParameters:
    """Estimate grain scale and BA-TOS-LS-AUTO parameters robustly."""
    labels = np.asarray(labels)

    if labels.ndim != 3:
        raise ValueError(f"Expected a 3D label volume, got {labels.shape}")

    config = config or AutoLocalSplitConfig.paper()
    sizes = positive_label_sizes(labels)

    if sizes.size == 0:
        raise ValueError("No positive labels found for automatic estimation")

    if not (
        0.0
        <= config.trim_low_percentile
        < config.trim_high_percentile
        <= 100.0
    ):
        raise ValueError("Invalid robust-trimming percentile interval")

    low, high = np.percentile(
        sizes,
        [
            config.trim_low_percentile,
            config.trim_high_percentile,
        ],
    )

    clean = sizes[(sizes >= low) & (sizes <= high)]

    if clean.size < config.minimum_clean_labels:
        clean = sizes

    volume_median = float(np.median(clean))
    volume_q25 = float(np.percentile(clean, 25))
    volume_q75 = float(np.percentile(clean, 75))
    equivalent_radius = float(
        (3.0 * volume_median / (4.0 * math.pi)) ** (1.0 / 3.0)
    )

    return AutoSplitParameters(
        grain_volume_median=volume_median,
        grain_volume_q25=volume_q25,
        grain_volume_q75=volume_q75,
        equivalent_radius=equivalent_radius,
        merge_min_volume=int(
            round(config.merge_volume_factor * volume_median)
        ),
        min_split_part_size=int(
            round(config.minimum_part_factor * volume_median)
        ),
        peak_min_distance=int(
            max(
                config.minimum_peak_distance,
                round(config.peak_distance_factor * equivalent_radius),
            )
        ),
        peak_threshold=float(
            max(
                config.minimum_peak_threshold,
                config.peak_threshold_factor * equivalent_radius,
            )
        ),
        max_peaks_global_cap=int(config.max_peaks_global_cap),
    )


def bounding_box_from_mask(
    mask: np.ndarray,
    margin: int = 2,
) -> tuple[slice, slice, slice] | None:
    """Return a clipped bounding box around a binary 3D mask."""
    coordinates = np.argwhere(mask)

    if coordinates.size == 0:
        return None

    lower = coordinates.min(axis=0)
    upper = coordinates.max(axis=0) + 1

    lower = np.maximum(0, lower - int(margin))
    upper = np.minimum(mask.shape, upper + int(margin))

    return (
        slice(int(lower[0]), int(upper[0])),
        slice(int(lower[1]), int(upper[1])),
        slice(int(lower[2]), int(upper[2])),
    )


def _validate_local_split_config(config: LocalSplitConfig) -> None:
    if config.merge_min_volume < 0:
        raise ValueError("merge_min_volume cannot be negative")

    if config.min_split_part_size < 0:
        raise ValueError("min_split_part_size cannot be negative")

    if config.peak_min_distance < 1:
        raise ValueError("peak_min_distance must be at least one")

    if config.peak_threshold < 0:
        raise ValueError("peak_threshold cannot be negative")

    if config.max_peaks < 2:
        raise ValueError("max_peaks must be at least two")

    if config.connectivity not in (1, 2, 3):
        raise ValueError("connectivity must be 1, 2 or 3")

    if config.overflow_policy not in ("skip", "topk"):
        raise ValueError("overflow_policy must be 'skip' or 'topk'")


def _peak_cap_for_label(
    label_size: int,
    config: LocalSplitConfig,
) -> int:
    if config.grain_volume_median is None:
        return config.max_peaks

    expected_parts = int(
        math.ceil(
            label_size / max(config.grain_volume_median, 1.0)
        )
    )

    return int(
        min(
            config.max_peaks,
            max(2, expected_parts + config.expected_parts_extra),
        )
    )


def split_large_labels(
    labels: np.ndarray,
    config: LocalSplitConfig | None = None,
) -> LocalSplitResult:
    """Split suspiciously large instances by a local distance watershed."""
    labels = np.asarray(labels)

    if labels.ndim != 3:
        raise ValueError(f"Expected a 3D label volume, got {labels.shape}")

    config = config or LocalSplitConfig()
    _validate_local_split_config(config)

    output = np.zeros(labels.shape, dtype=np.int32)
    next_id = 1

    counters = {
        "original_labels": 0,
        "new_labels": 0,
        "candidate_large_labels": 0,
        "labels_split": 0,
        "labels_kept_unsplit": 0,
        "labels_skipped_too_many_peaks": 0,
        "labels_topk_peaks_used": 0,
        "small_split_parts_removed": 0,
    }

    ids, counts = np.unique(labels, return_counts=True)
    sizes = {
        int(label_id): int(count)
        for label_id, count in zip(ids, counts, strict=True)
        if int(label_id) > 0
    }

    for label_id in sorted(sizes):
        counters["original_labels"] += 1
        label_size = sizes[label_id]
        mask = labels == label_id

        if label_size < config.merge_min_volume:
            output[mask] = next_id
            next_id += 1
            counters["new_labels"] += 1
            counters["labels_kept_unsplit"] += 1
            continue

        counters["candidate_large_labels"] += 1

        bounding_box = bounding_box_from_mask(
            mask,
            margin=config.bbox_margin,
        )

        if bounding_box is None:
            continue

        local_mask = mask[bounding_box]
        distance = ndi.distance_transform_edt(local_mask)

        peaks = peak_local_max(
            distance,
            labels=local_mask.astype(np.uint8),
            min_distance=config.peak_min_distance,
            threshold_abs=config.peak_threshold,
            exclude_border=False,
        )

        if len(peaks) < 2:
            output[mask] = next_id
            next_id += 1
            counters["new_labels"] += 1
            counters["labels_kept_unsplit"] += 1
            continue

        peak_cap = _peak_cap_for_label(label_size, config)

        if len(peaks) > peak_cap:
            if config.overflow_policy == "skip":
                output[mask] = next_id
                next_id += 1
                counters["new_labels"] += 1
                counters["labels_skipped_too_many_peaks"] += 1
                continue

            peak_values = np.asarray(
                [distance[z, y, x] for z, y, x in peaks],
                dtype=np.float64,
            )
            selected = np.argsort(peak_values)[::-1][:peak_cap]
            peaks = peaks[selected]
            counters["labels_topk_peaks_used"] += 1

        markers = np.zeros(local_mask.shape, dtype=np.int32)

        for marker_id, (z, y, x) in enumerate(peaks, start=1):
            markers[z, y, x] = marker_id

        split = watershed(
            -distance,
            markers=markers,
            mask=local_mask,
            connectivity=config.connectivity,
        )

        kept_parts: list[np.ndarray] = []

        for split_id in range(1, int(split.max()) + 1):
            part = split == split_id
            part_size = int(part.sum())

            if part_size >= config.min_split_part_size:
                kept_parts.append(part)
            else:
                counters["small_split_parts_removed"] += 1

        if len(kept_parts) < 2:
            output[mask] = next_id
            next_id += 1
            counters["new_labels"] += 1
            counters["labels_kept_unsplit"] += 1
            continue

        local_output = np.zeros(local_mask.shape, dtype=np.int32)

        for part in kept_parts:
            local_output[part] = next_id
            next_id += 1
            counters["new_labels"] += 1

        output_region = output[bounding_box]
        positive = local_output > 0
        output_region[positive] = local_output[positive]
        output[bounding_box] = output_region

        counters["labels_split"] += 1

    statistics = LocalSplitStatistics(**counters)

    return LocalSplitResult(
        labels=output,
        statistics=statistics,
    )


def split_large_labels_auto(
    labels: np.ndarray,
    config: AutoLocalSplitConfig | None = None,
) -> AutoLocalSplitResult:
    """Estimate parameters and apply BA-TOS-LS-AUTO."""
    config = config or AutoLocalSplitConfig.paper()
    parameters = estimate_auto_split_parameters(labels, config)

    local_config = LocalSplitConfig(
        merge_min_volume=parameters.merge_min_volume,
        min_split_part_size=parameters.min_split_part_size,
        peak_min_distance=parameters.peak_min_distance,
        peak_threshold=parameters.peak_threshold,
        max_peaks=parameters.max_peaks_global_cap,
        bbox_margin=config.bbox_margin,
        connectivity=config.connectivity,
        grain_volume_median=parameters.grain_volume_median,
        expected_parts_extra=config.expected_parts_extra,
        overflow_policy=config.overflow_policy,
    )

    result = split_large_labels(labels, local_config)

    return AutoLocalSplitResult(
        labels=result.labels,
        statistics=result.statistics,
        parameters=parameters,
    )
