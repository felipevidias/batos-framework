"""Postprocessing based on labeled-instance voxel counts."""

from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class SizeFilterResult:
    """Result of filtering labeled instances by size."""

    labels: np.ndarray
    kept_original_ids: tuple[int, ...]
    statistics: dict[str, int]


def relabel_sequential(labels: np.ndarray) -> np.ndarray:
    """Replace positive label IDs with consecutive values from one."""
    labels = np.asarray(labels)

    output = np.zeros(
        labels.shape,
        dtype=np.uint32,
    )

    positive_ids = np.unique(labels)
    positive_ids = positive_ids[positive_ids > 0]

    for new_id, old_id in enumerate(
        positive_ids,
        start=1,
    ):
        output[labels == old_id] = new_id

    return output


def filter_labels_by_size(
    labels: np.ndarray,
    minimum_size: int,
    relabel: bool = False,
) -> SizeFilterResult:
    """Remove labeled instances smaller than a voxel threshold."""
    labels = np.asarray(labels)

    if labels.ndim != 3:
        raise ValueError(
            f"Expected a 3D label volume, got {labels.shape}"
        )

    if minimum_size < 0:
        raise ValueError("minimum_size cannot be negative")

    labels_int = labels.astype(np.int64, copy=False)

    ids, counts = np.unique(
        labels_int,
        return_counts=True,
    )

    positive_mask = ids > 0
    positive_ids = ids[positive_mask]
    positive_counts = counts[positive_mask]

    keep_ids = positive_ids[
        positive_counts >= minimum_size
    ]

    keep_mask = np.isin(labels_int, keep_ids)

    output = labels_int.copy()
    output[~keep_mask] = 0

    if relabel:
        output = relabel_sequential(output)

    before = int(len(positive_ids))
    after = int(len(keep_ids))

    return SizeFilterResult(
        labels=output,
        kept_original_ids=tuple(
            int(label_id) for label_id in keep_ids
        ),
        statistics={
            "labels_before": before,
            "labels_after": after,
            "labels_removed": before - after,
            "minimum_size": int(minimum_size),
        },
    )
