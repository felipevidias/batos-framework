from pathlib import Path

import numpy as np

from batos.io import read_grayscale_volume
from batos.workflows import run_full_pipeline


TEST_DIR = Path(__file__).parent
DATA_DIR = TEST_DIR / "data"
REFERENCE_DIR = TEST_DIR / "reference"


def test_full_legacy_pipeline_reproduces_synthetic_reference(
    tmp_path: Path,
) -> None:
    result = run_full_pipeline(
        {
            "input": {
                "image": str(
                    DATA_DIR / "synthetic_crop01_gray_8u.tif"
                ),
                "ground_truth": str(
                    DATA_DIR / "synthetic_crop01_label.tif"
                ),
            },
            "output_dir": str(tmp_path / "full"),
            "prefix": "synthetic_crop01",
            "preprocessing": {
                "lambda_xy": 15.0,
                "sigma_z": 0.0,
            },
            "tos": {
                "autodual": {
                    "height_factor": 0.012,
                    "area_factor": 22.0,
                    "area_min": 2,
                    "area_max": 2_200,
                    "delta_parent_min": 0,
                    "dark_percentile_max": 78.0,
                    "support_area_min": 20,
                    "support_area_max": 45_000,
                    "support_max_steps": 16,
                    "min_score": 0.35,
                    "max_selected_nodes": 900,
                },
                "cleanup": {
                    "open_radius": 0,
                    "close_radius": 0,
                    "component_min": 2,
                    "component_max": 1_500,
                },
            },
            "background": {
                "dark_percentile": 40.0,
                "otsu_offset": -10,
                "dark_threshold_max": 135,
                "dark_connectivity": 1,
                "seed_area_min": 1,
                "seed_area_max": 3_000,
                "max_external_overlap": 0.10,
                "min_internal_overlap": 0.00,
                "internal_search_radius": 6,
                "center_dark_max": 210.0,
                "min_ring_contrast": -5.0,
                "max_ring_external_coverage": 0.70,
                "nms_min_distance": 5.0,
            },
            "markers": {
                "connectivity": 1,
                "area_min": 3,
                "area_max": 900,
                "max_dimension": 30,
                "max_elongation": 8.0,
                "minimum_fill": 0.005,
                "center_dark_max": 205.0,
                "minimum_ring_contrast": -2.0,
                "nms_minimum_distance": 7.0,
                "maximum_markers": 420,
            },
            "watershed": {
                "threshold_offset": -10.0,
                "close_radius": 1,
                "fill_holes": False,
                "force_markers_foreground": True,
                "force_radius": 1,
                "minimum_object_size": 0,
                "connectivity": 1,
            },
            "size_filter": {
                "minimum_size": 500,
                "relabel": True,
            },
            "local_split": {
                "enabled": False,
            },
            "evaluation": {
                "enabled": True,
                "minimum_gt_area": 50,
                "ignore_gt_border": False,
                "thresholds": [0.50],
                "method_name": "synthetic_crop01_framework",
            },
        },
        verbose=False,
    )

    migrated = read_grayscale_volume(result.final_labels_path)
    legacy = read_grayscale_volume(
        REFERENCE_DIR
        / "postprocessing"
        / "batos_distance_filtered_min500_labels.tif"
    )

    assert np.array_equal(migrated, legacy)
    assert result.manifest_path.is_file()
    assert result.metrics_path is not None
    assert result.matches_path is not None

    evaluation = result.manifest["stages"]["evaluation"]
    metric = evaluation["metrics"][0]

    assert metric["tp"] == 7
    assert metric["fp"] == 1
    assert metric["fn"] == 11
    assert np.isclose(metric["f1"], 0.5384615384615384)
