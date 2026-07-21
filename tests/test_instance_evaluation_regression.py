import csv
from pathlib import Path

import numpy as np

from batos.evaluation import (
    InstanceEvaluationConfig,
    evaluate_instances,
)
from batos.io import read_grayscale_volume


TEST_DIR = Path(__file__).parent
DATA_DIR = TEST_DIR / "data"
REFERENCE_DIR = TEST_DIR / "reference"
EVALUATION_REFERENCE = (
    REFERENCE_DIR / "evaluation"
)


def test_instance_evaluation_matches_legacy() -> None:
    ground_truth = read_grayscale_volume(
        DATA_DIR
        / "synthetic_crop01_label.tif"
    )

    prediction = read_grayscale_volume(
        REFERENCE_DIR
        / "postprocessing"
        / "batos_distance_filtered_min500_labels.tif"
    )

    result = evaluate_instances(
        ground_truth=ground_truth,
        prediction=prediction,
        config=InstanceEvaluationConfig(
            minimum_gt_area=50,
            ignore_gt_border=False,
            thresholds=(0.50,),
        ),
        method_name="synthetic_crop01_recovery",
    )

    assert len(result.metrics) == 1

    metric = result.metrics[0]

    assert metric.gt_valid == 18
    assert metric.pred_total == 8
    assert metric.pred_eval == 8
    assert metric.pred_ignored_border == 0

    assert metric.true_positives == 7
    assert metric.false_positives == 1
    assert metric.false_negatives == 11

    assert np.isclose(
        metric.precision,
        0.875,
    )

    assert np.isclose(
        metric.recall,
        7 / 18,
    )

    assert np.isclose(
        metric.f1,
        0.5384615384615384,
    )

    assert np.isclose(
        metric.oversegmentation_ratio,
        8 / 18,
    )

    assert len(result.matches) == 7

    legacy_metrics_path = (
        EVALUATION_REFERENCE
        / (
            "synthetic_crop01_recovery_"
            "instance_metrics.csv"
        )
    )

    with legacy_metrics_path.open(
        newline="",
        encoding="utf-8",
    ) as csv_file:
        legacy_rows = list(
            csv.DictReader(csv_file)
        )

    assert len(legacy_rows) == 1

    legacy = legacy_rows[0]

    assert int(legacy["gt_valid"]) == metric.gt_valid
    assert int(legacy["pred_total"]) == metric.pred_total
    assert int(legacy["pred_eval"]) == metric.pred_eval
    assert int(legacy["tp"]) == metric.true_positives
    assert int(legacy["fp"]) == metric.false_positives
    assert int(legacy["fn"]) == metric.false_negatives

    assert np.isclose(
        float(legacy["precision"]),
        metric.precision,
    )

    assert np.isclose(
        float(legacy["recall"]),
        metric.recall,
    )

    assert np.isclose(
        float(legacy["f1"]),
        metric.f1,
    )

    legacy_matches_path = (
        EVALUATION_REFERENCE
        / "synthetic_crop01_recovery_matches.csv"
    )

    with legacy_matches_path.open(
        newline="",
        encoding="utf-8",
    ) as csv_file:
        legacy_matches = list(
            csv.DictReader(csv_file)
        )

    migrated_matches = sorted(
        result.matches,
        key=lambda match: (
            match.threshold,
            match.gt_id,
            match.pred_id,
        ),
    )

    legacy_matches = sorted(
        legacy_matches,
        key=lambda match: (
            float(match["threshold"]),
            int(match["gt_id"]),
            int(match["pred_id"]),
        ),
    )

    assert len(migrated_matches) == len(
        legacy_matches
    )

    for migrated, legacy_match in zip(
        migrated_matches,
        legacy_matches,
        strict=True,
    ):
        assert migrated.gt_id == int(
            legacy_match["gt_id"]
        )

        assert migrated.pred_id == int(
            legacy_match["pred_id"]
        )

        assert np.isclose(
            migrated.iou,
            float(legacy_match["iou"]),
        )
