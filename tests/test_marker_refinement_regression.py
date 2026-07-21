from pathlib import Path

import numpy as np

from batos.io import read_grayscale_volume
from batos.markers.refinement import (
    MarkerRefinementConfig,
    refine_internal_dark_markers,
)


TEST_DIR = Path(__file__).parent
REFERENCE_DIR = TEST_DIR / "reference"
MARKER_REFERENCE = REFERENCE_DIR / "markers"
BACKGROUND_REFERENCE = REFERENCE_DIR / "background"


def test_marker_refinement_matches_legacy_outputs() -> None:
    flattened = read_grayscale_volume(
        REFERENCE_DIR
        / "synthetic_crop01_flatten_lambda15p0_8u.tif"
    )

    internal_dark = read_grayscale_volume(
        BACKGROUND_REFERENCE
        / "synthetic_crop01_internal_dark_candidates.tif"
    )

    result = refine_internal_dark_markers(
        flattened_uint8=flattened,
        internal_dark=internal_dark,
        config=MarkerRefinementConfig(
            connectivity=1,
            area_min=3,
            area_max=900,
            max_dimension=30,
            max_elongation=8.0,
            minimum_fill=0.005,
            center_radius=2,
            ring_inner=4,
            ring_outer=10,
            center_dark_max=205.0,
            minimum_ring_contrast=-2.0,
            nms_minimum_distance=7.0,
            maximum_markers=420,
        ),
    )

    legacy_components = read_grayscale_volume(
        MARKER_REFERENCE
        / "synthetic_crop01_batos_marker_components_raw.tif"
    )

    legacy_centroids = read_grayscale_volume(
        MARKER_REFERENCE
        / "synthetic_crop01_batos_marker_centroids.tif"
    )

    legacy_seed16 = read_grayscale_volume(
        MARKER_REFERENCE
        / "synthetic_crop01_batos_marker_seed16_for_macke.tif"
    )

    assert np.array_equal(
        result.component_seed,
        legacy_components,
    )

    assert np.array_equal(
        result.centroids,
        legacy_centroids,
    )

    assert np.array_equal(
        result.macke_seed16,
        legacy_seed16,
    )

    statistics = result.statistics

    assert statistics["internal_dark_components"] == 9_120
    assert statistics["candidates_before_nms"] == 585
    assert statistics["rejected_by_nms"] == 383
    assert statistics["kept_markers"] == 202

    assert statistics["rejected_area"] == 8_408
    assert statistics["rejected_shape"] == 0
    assert statistics["rejected_center"] == 0
    assert statistics["rejected_contrast"] == 127
