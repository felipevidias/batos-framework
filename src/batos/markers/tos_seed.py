"""Tree-of-Shapes seed reconstruction and component cleanup."""

from dataclasses import dataclass

import higra as hg
import numpy as np
import skimage.morphology as morphology
from skimage.measure import label, regionprops

from batos.trees.autodual import Candidate


@dataclass(frozen=True)
class SeedCleanupConfig:
    """Morphological and component-size cleanup parameters."""

    open_radius: int = 0
    close_radius: int = 0
    component_min: int = 2
    component_max: int = 12_000


@dataclass
class SeedCleanupResult:
    """Cleaned seed mask, centroid labels and summary statistics."""

    seed: np.ndarray
    centroids: np.ndarray
    statistics: dict[str, int | float]


def reconstruct_seed_from_candidates(
    tree: object,
    candidates: list[Candidate],
    shape: tuple[int, int, int],
) -> np.ndarray:
    """Reconstruct a binary voxel mask from selected tree nodes."""
    node_values = np.zeros(
        len(tree.parents()),
        dtype=np.uint8,
    )

    for candidate in candidates:
        node = int(candidate["node"])

        try:
            _, subnodes = tree.sub_tree(node)
            node_values[subnodes] = 1
        except Exception:
            node_values[node] = 1

    reconstructed = hg.reconstruct_leaf_data(
        tree,
        node_values,
    )

    reconstructed = np.asarray(reconstructed).reshape(shape)

    return (reconstructed > 0).astype(np.uint8) * 255


def cleanup_seed(
    seed: np.ndarray,
    config: SeedCleanupConfig,
) -> SeedCleanupResult:
    """Clean a reconstructed seed and retain eligible components."""
    seed = np.asarray(seed)

    if seed.ndim != 3:
        raise ValueError(
            f"Expected a three-dimensional seed, got {seed.shape}"
        )

    binary = seed > 0

    if config.open_radius > 0:
        binary = morphology.opening(
            binary,
            morphology.ball(config.open_radius),
        )

    if config.close_radius > 0:
        binary = morphology.closing(
            binary,
            morphology.ball(config.close_radius),
        )

    components = label(
        binary,
        background=0,
        connectivity=1,
    )

    cleaned_seed = np.zeros_like(
        seed,
        dtype=np.uint8,
    )

    centroid_labels = np.zeros_like(
        seed,
        dtype=np.uint16,
    )

    kept_components = 0
    component_sizes: list[int] = []

    for region in regionprops(components):
        component_size = int(region.area)

        if (
            component_size < config.component_min
            or component_size > config.component_max
        ):
            continue

        kept_components += 1
        component_sizes.append(component_size)

        coordinates = region.coords

        cleaned_seed[
            coordinates[:, 0],
            coordinates[:, 1],
            coordinates[:, 2],
        ] = 255

        centroid_z, centroid_y, centroid_x = np.round(
            region.centroid
        ).astype(int)

        centroid_z = int(
            np.clip(
                centroid_z,
                0,
                seed.shape[0] - 1,
            )
        )

        centroid_y = int(
            np.clip(
                centroid_y,
                0,
                seed.shape[1] - 1,
            )
        )

        centroid_x = int(
            np.clip(
                centroid_x,
                0,
                seed.shape[2] - 1,
            )
        )

        if kept_components <= np.iinfo(np.uint16).max:
            centroid_labels[
                centroid_z,
                centroid_y,
                centroid_x,
            ] = kept_components

    statistics: dict[str, int | float] = {
        "num_components_kept": int(kept_components),
        "seed_voxels": int(np.count_nonzero(cleaned_seed)),
        "seed_mean_0_255": float(np.mean(cleaned_seed)),
        "component_size_min": (
            int(min(component_sizes))
            if component_sizes
            else 0
        ),
        "component_size_max": (
            int(max(component_sizes))
            if component_sizes
            else 0
        ),
        "component_size_mean": (
            float(np.mean(component_sizes))
            if component_sizes
            else 0.0
        ),
    }

    return SeedCleanupResult(
        seed=cleaned_seed,
        centroids=centroid_labels,
        statistics=statistics,
    )
