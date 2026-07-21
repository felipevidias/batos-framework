import numpy as np

from batos.analysis.confidence import estimate_instance_confidence


def test_confidence_scores_are_bounded_and_deterministic() -> None:
    labels = np.zeros((20, 20, 20), dtype=np.uint16)
    labels[4:10, 4:10, 4:10] = 1
    labels[12:18, 12:18, 12:18] = 2

    image = np.zeros_like(labels, dtype=np.uint8)
    image[labels > 0] = 180

    first = estimate_instance_confidence(labels, image=image)
    second = estimate_instance_confidence(labels, image=image)

    assert len(first.rows) == 2
    assert first.rows == second.rows
    assert first.confidence_volume.dtype == np.uint16

    for row in first.rows:
        assert 0.0 <= row["confidence"] <= 1.0
        assert row["confidence_level"] in {"low", "medium", "high"}
