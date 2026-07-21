import csv
from pathlib import Path

import numpy as np

from batos.io import read_grayscale_volume
from batos.markers import (
    SeedCleanupConfig,
    cleanup_seed,
    reconstruct_seed_from_candidates,
)
from batos.trees import (
    AutodualConfig,
    build_autodual_candidates,
)


TEST_DIR = Path(__file__).parent
REFERENCE_DIR = TEST_DIR / "reference"
TOS_REFERENCE_DIR = REFERENCE_DIR / "tos"

FLATTENED_VOLUME = (
    REFERENCE_DIR
    / "synthetic_crop01_flatten_lambda15p0_8u.tif"
)

LEGACY_SEED = (
    TOS_REFERENCE_DIR
    / (
        "synthetic_crop01_flatten_lambda15p0_8u_"
        "tosconop_autodual_seed_raw.tif"
    )
)

LEGACY_CENTROIDS = (
    TOS_REFERENCE_DIR
    / (
        "synthetic_crop01_flatten_lambda15p0_8u_"
        "tosconop_autodual_seed_centroids.tif"
    )
)

LEGACY_CANDIDATES = (
    TOS_REFERENCE_DIR
    / (
        "synthetic_crop01_flatten_lambda15p0_8u_"
        "tosconop_autodual_candidates.csv"
    )
)


def test_tos_autodual_matches_legacy_outputs() -> None:
    image = read_grayscale_volume(FLATTENED_VOLUME)

    tree_result = build_autodual_candidates(
        image,
        AutodualConfig(
            height_factor=0.012,
            area_factor=22.0,
            area_min=2,
            area_max=2_200,
            delta_parent_min=0,
            dark_percentile_max=78.0,
            support_area_min=20,
            support_area_max=45_000,
            support_max_steps=16,
            min_score=0.35,
            max_selected_nodes=900,
        ),
    )

    reconstructed = reconstruct_seed_from_candidates(
        tree_result.tree,
        tree_result.candidates,
        image.shape,
    )

    cleanup_result = cleanup_seed(
        reconstructed,
        SeedCleanupConfig(
            open_radius=0,
            close_radius=0,
            component_min=2,
            component_max=1_500,
        ),
    )

    legacy_seed = read_grayscale_volume(LEGACY_SEED)
    legacy_centroids = read_grayscale_volume(
        LEGACY_CENTROIDS
    )

    assert np.array_equal(
        cleanup_result.seed,
        legacy_seed,
    )

    assert np.array_equal(
        cleanup_result.centroids,
        legacy_centroids,
    )

    statistics = tree_result.statistics

    assert statistics["num_tree_nodes"] == 1_087_919
    assert statistics["num_min_like_nodes"] == 38_272
    assert statistics["num_max_like_nodes"] == 164_910
    assert (
        statistics[
            "num_candidates_after_autodual_scoring"
        ]
        == 1
    )

    assert cleanup_result.statistics["seed_voxels"] == 67
    assert (
        cleanup_result.statistics["num_components_kept"]
        == 1
    )

    with LEGACY_CANDIDATES.open(
        newline="",
        encoding="utf-8",
    ) as csv_file:
        legacy_candidates = list(
            csv.DictReader(csv_file)
        )

    assert len(tree_result.candidates) == len(
        legacy_candidates
    )

    integer_fields = [
        "node",
        "area",
        "alt",
        "parent_alt",
        "delta_parent",
        "support",
        "support_area",
        "support_steps",
    ]

    float_fields = [
        "score",
        "height",
        "support_height",
        "support_contrast",
        "h_score",
        "delta_score",
        "area_score",
        "dark_score",
        "support_score",
    ]

    for migrated, legacy in zip(
        tree_result.candidates,
        legacy_candidates,
        strict=True,
    ):
        for field in integer_fields:
            assert int(migrated[field]) == int(
                legacy[field]
            )

        for field in float_fields:
            assert np.isclose(
                float(migrated[field]),
                float(legacy[field]),
                rtol=1e-12,
                atol=1e-12,
            )
