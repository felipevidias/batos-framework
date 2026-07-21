import numpy as np

from batos.analysis.structural_errors import (
    StructuralErrorConfig,
    analyze_structural_errors,
)


def test_structural_error_classification() -> None:
    gt = np.zeros((4, 4, 8), dtype=np.uint16)
    gt[:, :, :4] = 1
    gt[:, :, 4:] = 2

    pred = np.zeros_like(gt)
    pred[:, :2, :4] = 1
    pred[:, 2:, :4] = 2
    pred[:, :, 4:] = 3

    result = analyze_structural_errors(
        gt,
        pred,
        StructuralErrorConfig(
            minimum_gt_fraction=0.10,
            minimum_prediction_fraction=0.10,
        ),
    )

    assert result.summary["split_events"] == 1
    assert result.summary["merge_events"] == 0
    assert result.summary["one_to_one_gt"] == 1
    assert result.summary["missed_gt"] == 0
