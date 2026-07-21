import numpy as np

from batos.postprocessing.disconnected import split_disconnected_labels


def test_disconnected_components_receive_distinct_ids() -> None:
    labels = np.zeros((20, 20, 20), dtype=np.uint16)

    labels[2:7, 2:7, 2:7] = 4
    labels[12:17, 12:17, 12:17] = 4

    result = split_disconnected_labels(
        labels,
        minimum_component_size=10,
        connectivity=1,
    )

    assert result.statistics.original_labels == 1
    assert result.statistics.new_labels == 2
    assert result.statistics.labels_split == 1
    assert result.statistics.small_components_removed == 0
    assert set(np.unique(result.labels)) == {0, 1, 2}
