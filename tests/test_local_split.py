import numpy as np

from batos.postprocessing.local_split import (
    AutoLocalSplitConfig,
    LocalSplitConfig,
    estimate_auto_split_parameters,
    split_large_labels,
    split_large_labels_auto,
)


def sphere(
    shape: tuple[int, int, int],
    center: tuple[int, int, int],
    radius: int,
) -> np.ndarray:
    z, y, x = np.indices(shape)
    center_z, center_y, center_x = center

    return (
        (z - center_z) ** 2
        + (y - center_y) ** 2
        + (x - center_x) ** 2
        <= radius**2
    )


def test_manual_local_split_separates_a_dumbbell() -> None:
    shape = (48, 48, 48)
    labels = np.zeros(shape, dtype=np.int32)

    merged = sphere(shape, (24, 24, 16), 9) | sphere(
        shape,
        (24, 24, 32),
        9,
    )
    labels[merged] = 1

    result = split_large_labels(
        labels,
        LocalSplitConfig(
            merge_min_volume=100,
            min_split_part_size=200,
            peak_min_distance=6,
            peak_threshold=4.0,
            max_peaks=4,
        ),
    )

    assert result.statistics.original_labels == 1
    assert result.statistics.candidate_large_labels == 1
    assert result.statistics.labels_split == 1
    assert result.statistics.new_labels == 2
    assert set(np.unique(result.labels)) == {0, 1, 2}


def test_auto_parameters_and_split_match_paper_rules() -> None:
    shape = (80, 80, 80)
    labels = np.zeros(shape, dtype=np.int32)

    centers = [
        (15, 15, 15),
        (15, 15, 40),
        (15, 40, 15),
        (40, 15, 15),
        (40, 40, 15),
        (15, 40, 40),
    ]

    for label_id, center in enumerate(centers, start=1):
        labels[sphere(shape, center, 5)] = label_id

    merged = sphere(shape, (55, 55, 45), 6) | sphere(
        shape,
        (55, 55, 56),
        6,
    )
    labels[merged] = 7

    parameters = estimate_auto_split_parameters(
        labels,
        AutoLocalSplitConfig.paper(),
    )

    assert parameters.grain_volume_median == 515.0
    assert parameters.merge_min_volume == 927
    assert parameters.min_split_part_size == 129
    assert parameters.peak_min_distance == 3
    assert parameters.peak_threshold == 2.0
    assert parameters.max_peaks_global_cap == 6

    result = split_large_labels_auto(
        labels,
        AutoLocalSplitConfig.paper(),
    )

    assert result.statistics.original_labels == 7
    assert result.statistics.candidate_large_labels == 1
    assert result.statistics.labels_split == 1
    assert result.statistics.new_labels == 8
    assert len(np.unique(result.labels[result.labels > 0])) == 8


def test_tile_preset_preserves_historical_policy() -> None:
    config = AutoLocalSplitConfig.tile()

    assert config.merge_volume_factor == 1.5
    assert config.minimum_part_factor == 0.18
    assert config.peak_distance_factor == 0.35
    assert config.peak_threshold_factor == 0.18
    assert config.minimum_peak_distance == 5
    assert config.max_peaks_global_cap == 12
    assert config.expected_parts_extra == 2
    assert config.overflow_policy == "topk"
