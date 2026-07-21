"""Geometric and photometric refinement of BA-TOS marker candidates."""

from dataclasses import dataclass

import numpy as np
from scipy import ndimage as ndi

from batos.markers.background import (
    ring_offsets_2d,
    sample_ring_2d,
    sample_sphere,
    sphere_offsets,
)


ComponentSlice = tuple[slice, slice, slice]


@dataclass(frozen=True)
class MarkerRefinementConfig:
    """Parameters controlling BA-TOS marker refinement."""

    connectivity: int = 1

    area_min: int = 3
    area_max: int = 900
    max_dimension: int = 30
    max_elongation: float = 8.0
    minimum_fill: float = 0.005

    center_radius: int = 2
    ring_inner: int = 4
    ring_outer: int = 10
    center_dark_max: float = 205.0
    minimum_ring_contrast: float = -2.0

    nms_minimum_distance: float = 7.0
    maximum_markers: int = 420

    score_dark_reference: float = 205.0


@dataclass
class MarkerCandidate:
    """A geometrically and photometrically valid marker candidate."""

    component_id: int
    component_slice: ComponentSlice
    component_mask: np.ndarray

    area: int
    dx: int
    dy: int
    dz: int

    elongation: float
    fill: float

    z: int
    y: int
    x: int

    center_mean: float
    ring_mean: float
    ring_contrast: float
    score: float


@dataclass
class MarkerRefinementResult:
    """Outputs and diagnostics from marker refinement."""

    component_seed: np.ndarray
    centroids: np.ndarray
    macke_seed16: np.ndarray

    candidates_before_nms: list[MarkerCandidate]
    kept_candidates: list[MarkerCandidate]

    report_rows: list[tuple[object, ...]]
    statistics: dict[str, int]


def suppress_nearby_markers(
    candidates: list[MarkerCandidate],
    minimum_distance: float,
    maximum_markers: int = 0,
) -> tuple[list[MarkerCandidate], int]:
    """Apply the historical BA-TOS non-maximum suppression rule."""
    if not candidates:
        return [], 0

    ordered = sorted(
        candidates,
        key=lambda candidate: (
            -candidate.score,
            candidate.area,
            candidate.elongation,
        ),
    )

    accepted: list[MarkerCandidate] = []
    rejected = 0
    minimum_distance_squared = float(minimum_distance) ** 2

    for candidate_index, candidate in enumerate(ordered):
        position = np.asarray(
            [candidate.z, candidate.y, candidate.x],
            dtype=np.float64,
        )

        keep = True

        for accepted_candidate in accepted:
            accepted_position = np.asarray(
                [
                    accepted_candidate.z,
                    accepted_candidate.y,
                    accepted_candidate.x,
                ],
                dtype=np.float64,
            )

            distance_squared = float(
                np.sum((position - accepted_position) ** 2)
            )

            if distance_squared < minimum_distance_squared:
                keep = False
                break

        if keep:
            accepted.append(candidate)

            if (
                maximum_markers > 0
                and len(accepted) >= maximum_markers
            ):
                rejected += max(
                    0,
                    len(ordered) - candidate_index - 1,
                )
                break
        else:
            rejected += 1

    return accepted, rejected


def refine_internal_dark_markers(
    flattened_uint8: np.ndarray,
    internal_dark: np.ndarray,
    config: MarkerRefinementConfig,
) -> MarkerRefinementResult:
    """Convert internal-dark components into refined BA-TOS markers."""
    flattened_uint8 = np.asarray(flattened_uint8)
    internal_dark = np.asarray(internal_dark) > 0

    if flattened_uint8.ndim != 3:
        raise ValueError("Flattened volume must be three-dimensional")

    if flattened_uint8.dtype != np.uint8:
        raise TypeError(
            f"Expected uint8 flattened volume, got {flattened_uint8.dtype}"
        )

    if flattened_uint8.shape != internal_dark.shape:
        raise ValueError(
            "Flattened and internal-dark volumes must have equal shapes"
        )

    if config.connectivity not in (1, 2, 3):
        raise ValueError("Connectivity must be 1, 2 or 3")

    structure = ndi.generate_binary_structure(
        rank=3,
        connectivity=config.connectivity,
    )

    component_labels, number_components = ndi.label(
        internal_dark,
        structure=structure,
    )

    component_slices = ndi.find_objects(component_labels)

    center_offsets = sphere_offsets(config.center_radius)
    ring_offsets = ring_offsets_2d(
        config.ring_inner,
        config.ring_outer,
    )

    candidates: list[MarkerCandidate] = []
    report_rows: list[tuple[object, ...]] = []

    rejected = {
        "area": 0,
        "shape": 0,
        "center": 0,
        "contrast": 0,
    }

    depth, height, width = internal_dark.shape

    for component_id, component_slice in enumerate(
        component_slices,
        start=1,
    ):
        if component_slice is None:
            continue

        component_mask = (
            component_labels[component_slice] == component_id
        )

        area = int(component_mask.sum())

        if area < config.area_min or area > config.area_max:
            rejected["area"] += 1

            report_rows.append(
                (
                    component_id,
                    0,
                    "area",
                    area,
                    0,
                    0,
                    0,
                    0,
                    0,
                    0,
                    0,
                )
            )
            continue

        dz = component_slice[0].stop - component_slice[0].start
        dy = component_slice[1].stop - component_slice[1].start
        dx = component_slice[2].stop - component_slice[2].start

        maximum_dimension = max(dx, dy, dz)
        minimum_dimension = max(1, min(dx, dy, dz))

        elongation = maximum_dimension / minimum_dimension
        fill = area / max(1, dx * dy * dz)

        if (
            maximum_dimension > config.max_dimension
            or elongation > config.max_elongation
            or fill < config.minimum_fill
        ):
            rejected["shape"] += 1

            report_rows.append(
                (
                    component_id,
                    0,
                    "shape",
                    area,
                    dx,
                    dy,
                    dz,
                    elongation,
                    fill,
                    0,
                    0,
                )
            )
            continue

        coordinates = np.argwhere(component_mask)

        slice_origin = np.asarray(
            [
                component_slice[0].start,
                component_slice[1].start,
                component_slice[2].start,
            ]
        )

        centroid = np.rint(
            coordinates.mean(axis=0) + slice_origin
        ).astype(int)

        centroid_z = int(np.clip(centroid[0], 0, depth - 1))
        centroid_y = int(np.clip(centroid[1], 0, height - 1))
        centroid_x = int(np.clip(centroid[2], 0, width - 1))

        center_values = sample_sphere(
            flattened_uint8,
            centroid_z,
            centroid_y,
            centroid_x,
            center_offsets,
        )

        ring_values = sample_ring_2d(
            flattened_uint8,
            centroid_z,
            centroid_y,
            centroid_x,
            ring_offsets,
        )

        center_mean = (
            float(center_values.mean())
            if center_values.size
            else 255.0
        )

        ring_mean = (
            float(ring_values.mean())
            if ring_values.size
            else 0.0
        )

        ring_contrast = ring_mean - center_mean

        if center_mean > config.center_dark_max:
            rejected["center"] += 1

            report_rows.append(
                (
                    component_id,
                    0,
                    "center",
                    area,
                    dx,
                    dy,
                    dz,
                    elongation,
                    fill,
                    center_mean,
                    ring_contrast,
                )
            )
            continue

        if ring_contrast < config.minimum_ring_contrast:
            rejected["contrast"] += 1

            report_rows.append(
                (
                    component_id,
                    0,
                    "contrast",
                    area,
                    dx,
                    dy,
                    dz,
                    elongation,
                    fill,
                    center_mean,
                    ring_contrast,
                )
            )
            continue

        score = (
            ring_contrast
            + max(
                0.0,
                config.score_dark_reference - center_mean,
            )
            * 0.02
        )

        candidates.append(
            MarkerCandidate(
                component_id=component_id,
                component_slice=component_slice,
                component_mask=component_mask,
                area=area,
                dx=dx,
                dy=dy,
                dz=dz,
                elongation=elongation,
                fill=fill,
                z=centroid_z,
                y=centroid_y,
                x=centroid_x,
                center_mean=center_mean,
                ring_mean=ring_mean,
                ring_contrast=ring_contrast,
                score=score,
            )
        )

    kept_candidates, rejected_by_nms = suppress_nearby_markers(
        candidates,
        minimum_distance=config.nms_minimum_distance,
        maximum_markers=config.maximum_markers,
    )

    component_seed = np.zeros(
        internal_dark.shape,
        dtype=np.uint8,
    )

    centroids = np.zeros(
        internal_dark.shape,
        dtype=np.uint16,
    )

    macke_seed16 = np.zeros(
        internal_dark.shape,
        dtype=np.uint16,
    )

    for new_label, candidate in enumerate(
        kept_candidates,
        start=1,
    ):
        output_region = component_seed[
            candidate.component_slice
        ]

        output_region[candidate.component_mask] = 255

        centroids[
            candidate.z,
            candidate.y,
            candidate.x,
        ] = np.uint16(new_label)

        macke_seed16[
            candidate.z,
            candidate.y,
            candidate.x,
        ] = np.uint16(65_535)

        report_rows.append(
            (
                candidate.component_id,
                new_label,
                "keep",
                candidate.area,
                candidate.dx,
                candidate.dy,
                candidate.dz,
                candidate.elongation,
                candidate.fill,
                candidate.center_mean,
                candidate.ring_contrast,
            )
        )

    statistics = {
        "internal_dark_components": int(number_components),
        "candidates_before_nms": int(len(candidates)),
        "rejected_by_nms": int(rejected_by_nms),
        "kept_markers": int(len(kept_candidates)),
        "rejected_area": int(rejected["area"]),
        "rejected_shape": int(rejected["shape"]),
        "rejected_center": int(rejected["center"]),
        "rejected_contrast": int(rejected["contrast"]),
    }

    return MarkerRefinementResult(
        component_seed=component_seed,
        centroids=centroids,
        macke_seed16=macke_seed16,
        candidates_before_nms=candidates,
        kept_candidates=kept_candidates,
        report_rows=report_rows,
        statistics=statistics,
    )
