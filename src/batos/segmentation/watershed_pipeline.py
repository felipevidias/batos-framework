"""File pipeline for BA-TOS marker-controlled watershed."""

from dataclasses import dataclass
from pathlib import Path

import numpy as np

from batos.io import read_grayscale_volume, write_volume
from batos.segmentation.distance_watershed import (
    DistanceWatershedConfig,
    distance_watershed,
)


@dataclass(frozen=True)
class WatershedPipelineResult:
    """Paths and statistics produced by watershed segmentation."""

    labels_path: Path
    foreground_path: Path
    markers_path: Path
    statistics: dict[str, int | float]


def run_distance_watershed(
    image_path: str | Path,
    markers_path: str | Path,
    output_dir: str | Path,
    prefix: str,
    config: DistanceWatershedConfig,
    verbose: bool = False,
) -> WatershedPipelineResult:
    """Run watershed segmentation and write the core outputs."""
    image_path = Path(image_path)
    markers_path = Path(markers_path)
    output_dir = Path(output_dir)

    output_dir.mkdir(parents=True, exist_ok=True)

    image = read_grayscale_volume(image_path)
    markers = read_grayscale_volume(markers_path)

    result = distance_watershed(
        image=image,
        markers=markers,
        config=config,
    )

    labels_path = output_dir / f"{prefix}_labels.tif"
    foreground_path = (
        output_dir / f"{prefix}_foreground_mask.tif"
    )
    markers_inside_path = (
        output_dir / f"{prefix}_markers_inside_fg.tif"
    )

    maximum_label = int(result.labels.max())

    label_dtype = (
        np.uint16
        if maximum_label <= np.iinfo(np.uint16).max
        else np.uint32
    )

    write_volume(
        labels_path,
        result.labels.astype(label_dtype),
    )

    write_volume(
        foreground_path,
        result.foreground.astype(np.uint8) * 255,
    )

    write_volume(
        markers_inside_path,
        result.marker_labels.astype(np.uint16),
    )

    if verbose:
        statistics = result.statistics

        print(
            "[batos-distance] image shape          :",
            result.grayscale.shape,
        )
        print(
            "[batos-distance] otsu threshold       :",
            statistics["otsu_threshold"],
        )
        print(
            "[batos-distance] used threshold       :",
            statistics["used_threshold"],
        )
        print(
            "[batos-distance] foreground voxels    :",
            statistics["foreground_voxels"],
        )
        print(
            "[batos-distance] raw marker components:",
            statistics["raw_marker_components"],
        )
        print(
            "[batos-distance] markers inside fg    :",
            statistics["markers_inside_foreground"],
        )
        print(
            "[batos-distance] final labels         :",
            statistics["final_labels"],
        )
        print(
            "[batos-distance] wrote labels         :",
            labels_path,
        )

    return WatershedPipelineResult(
        labels_path=labels_path,
        foreground_path=foreground_path,
        markers_path=markers_inside_path,
        statistics=result.statistics,
    )
