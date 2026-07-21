from pathlib import Path

import numpy as np

from batos.io import read_grayscale_volume
from batos.segmentation import (
    DistanceWatershedConfig,
    distance_watershed,
)


TEST_DIR = Path(__file__).parent
DATA_DIR = TEST_DIR / "data"
REFERENCE_DIR = TEST_DIR / "reference"


def test_distance_watershed_matches_legacy() -> None:
    image = read_grayscale_volume(
        DATA_DIR / "synthetic_crop01_gray_8u.tif"
    )

    markers = read_grayscale_volume(
        REFERENCE_DIR
        / "markers"
        / "synthetic_crop01_batos_marker_components_raw.tif"
    )

    result = distance_watershed(
        image=image,
        markers=markers,
        config=DistanceWatershedConfig(
            threshold_offset=-10.0,
            close_radius=1,
            fill_holes=False,
            force_markers_foreground=True,
            force_radius=1,
            minimum_object_size=0,
            connectivity=1,
        ),
    )

    legacy_labels = read_grayscale_volume(
        REFERENCE_DIR
        / "watershed"
        / "batos_distance_labels.tif"
    )

    legacy_foreground = read_grayscale_volume(
        REFERENCE_DIR
        / "watershed"
        / "batos_distance_foreground_mask.tif"
    )

    legacy_markers = read_grayscale_volume(
        REFERENCE_DIR
        / "watershed"
        / "batos_distance_markers_inside_fg.tif"
    )

    assert np.array_equal(
        result.labels,
        legacy_labels,
    )

    assert np.array_equal(
        result.foreground.astype(np.uint8) * 255,
        legacy_foreground,
    )

    assert np.array_equal(
        result.marker_labels,
        legacy_markers,
    )

    statistics = result.statistics

    assert statistics["otsu_threshold"] == 120
    assert statistics["used_threshold"] == 110
    assert statistics["foreground_voxels"] == 84_158
    assert statistics["raw_marker_components"] == 202
    assert statistics["markers_inside_foreground"] == 202
    assert statistics["final_labels"] == 202
