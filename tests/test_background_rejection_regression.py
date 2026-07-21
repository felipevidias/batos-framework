from pathlib import Path

import numpy as np

from batos.io import read_grayscale_volume
from batos.markers.background import (
    BackgroundRejectionConfig,
    reject_external_background,
)


TEST_DIR = Path(__file__).parent
DATA_DIR = TEST_DIR / "data"
REFERENCE_DIR = TEST_DIR / "reference"
BACKGROUND_REFERENCE = REFERENCE_DIR / "background"
TOS_REFERENCE = REFERENCE_DIR / "tos"

BASE = "synthetic_crop01"


def test_background_rejection_matches_legacy() -> None:
    original = read_grayscale_volume(
        DATA_DIR / f"{BASE}_gray_8u.tif"
    )

    flattened = read_grayscale_volume(
        REFERENCE_DIR
        / f"{BASE}_flatten_lambda15p0_8u.tif"
    )

    seed = read_grayscale_volume(
        TOS_REFERENCE
        / (
            f"{BASE}_flatten_lambda15p0_8u_"
            "tosconop_autodual_seed_raw.tif"
        )
    )

    result = reject_external_background(
        original_uint8=original,
        flattened_uint8=flattened,
        seed=seed,
        config=BackgroundRejectionConfig(
            dark_percentile=40.0,
            otsu_offset=-10,
            dark_threshold_max=135,
            dark_connectivity=1,
            seed_area_min=1,
            seed_area_max=3_000,
            max_external_overlap=0.10,
            min_internal_overlap=0.00,
            internal_search_radius=6,
            center_dark_max=210.0,
            min_ring_contrast=-5.0,
            max_ring_external_coverage=0.70,
            nms_min_distance=5.0,
        ),
    )

    legacy_dark = read_grayscale_volume(
        BACKGROUND_REFERENCE
        / f"{BASE}_dark_mask.tif"
    )

    legacy_external = read_grayscale_volume(
        BACKGROUND_REFERENCE
        / f"{BASE}_external_dark_background.tif"
    )

    legacy_internal = read_grayscale_volume(
        BACKGROUND_REFERENCE
        / f"{BASE}_internal_dark_candidates.tif"
    )

    legacy_seed = read_grayscale_volume(
        BACKGROUND_REFERENCE
        / f"{BASE}_bgreject_seed_raw.tif"
    )

    legacy_centroids = read_grayscale_volume(
        BACKGROUND_REFERENCE
        / f"{BASE}_bgreject_seed_centroids.tif"
    )

    assert np.array_equal(
        result.dark_mask,
        legacy_dark,
    )

    assert np.array_equal(
        result.external_dark,
        legacy_external,
    )

    assert np.array_equal(
        result.internal_dark,
        legacy_internal,
    )

    assert np.array_equal(
        result.seed,
        legacy_seed,
    )

    assert np.array_equal(
        result.centroids,
        legacy_centroids,
    )

    statistics = result.statistics

    assert statistics["otsu_threshold"] == 129
    assert statistics["dark_percentile_value"] == 55.0
    assert statistics["dark_threshold"] == 55

    assert statistics["dark_voxels"] == 371_867
    assert statistics["external_dark_voxels"] == 358_259
    assert statistics["internal_dark_voxels"] == 13_608

    assert statistics["raw_seed_components"] == 1
    assert statistics["candidates_before_nms"] == 1
    assert statistics["rejected_by_nms"] == 0
    assert statistics["kept_candidates"] == 1

    assert statistics["rejected_seed_area"] == 0
    assert statistics["rejected_external_background"] == 0
    assert statistics["rejected_not_internal_dark"] == 0
    assert statistics["rejected_center_not_dark"] == 0
    assert statistics["rejected_low_ring_contrast"] == 0
    assert statistics["rejected_ring_too_external"] == 0
