"""Split disconnected components that share the same label ID."""

from dataclasses import asdict, dataclass

import numpy as np
from scipy import ndimage as ndi


@dataclass(frozen=True)
class DisconnectedSplitStatistics:
    """Counters generated while separating disconnected components."""

    original_labels: int
    new_labels: int
    labels_split: int
    small_components_removed: int

    def to_dict(self) -> dict[str, int]:
        """Return a serializable representation."""
        return asdict(self)


@dataclass(frozen=True)
class DisconnectedSplitResult:
    """Output labels and diagnostics."""

    labels: np.ndarray
    statistics: DisconnectedSplitStatistics


def split_disconnected_labels(
    labels: np.ndarray,
    minimum_component_size: int = 500,
    connectivity: int = 1,
) -> DisconnectedSplitResult:
    """Assign a distinct ID to each disconnected component of each label."""
    labels = np.asarray(labels)

    if labels.ndim != 3:
        raise ValueError(f"Expected a 3D label volume, got {labels.shape}")

    if minimum_component_size < 0:
        raise ValueError("minimum_component_size cannot be negative")

    if connectivity not in (1, 2, 3):
        raise ValueError("connectivity must be 1, 2 or 3")

    structure = ndi.generate_binary_structure(3, connectivity)
    output = np.zeros(labels.shape, dtype=np.int32)

    next_id = 1
    original_count = 0
    new_count = 0
    split_count = 0
    removed_count = 0

    label_ids = np.unique(labels)
    label_ids = label_ids[label_ids > 0]

    for label_id in label_ids:
        original_count += 1
        components, number_components = ndi.label(
            labels == label_id,
            structure=structure,
        )

        kept_for_label = 0

        for component_id in range(1, number_components + 1):
            component = components == component_id
            component_size = int(component.sum())

            if component_size < minimum_component_size:
                removed_count += 1
                continue

            output[component] = next_id
            next_id += 1
            new_count += 1
            kept_for_label += 1

        if kept_for_label > 1:
            split_count += 1

    return DisconnectedSplitResult(
        labels=output,
        statistics=DisconnectedSplitStatistics(
            original_labels=original_count,
            new_labels=new_count,
            labels_split=split_count,
            small_components_removed=removed_count,
        ),
    )
