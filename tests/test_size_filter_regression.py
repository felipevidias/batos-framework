from pathlib import Path

import numpy as np

from batos.io import read_grayscale_volume
from batos.postprocessing import filter_labels_by_size


TEST_DIR = Path(__file__).parent
REFERENCE_DIR = TEST_DIR / "reference"


def test_size_filter_matches_legacy() -> None:
    labels = read_grayscale_volume(
        REFERENCE_DIR
        / "watershed"
        / "batos_distance_labels.tif"
    )

    result = filter_labels_by_size(
        labels=labels,
        minimum_size=500,
        relabel=True,
    )

    legacy = read_grayscale_volume(
        REFERENCE_DIR
        / "postprocessing"
        / "batos_distance_filtered_min500_labels.tif"
    )

    assert np.array_equal(result.labels, legacy)

    assert result.statistics["labels_before"] == 202
    assert result.statistics["labels_after"] == 8
    assert result.statistics["labels_removed"] == 194
