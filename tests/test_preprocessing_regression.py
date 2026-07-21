import hashlib
from pathlib import Path

import numpy as np

from batos.io import read_grayscale_volume
from batos.preprocessing import flatten_volume_uint8, robust_uint8


TEST_DIR = Path(__file__).parent
DATA_DIR = TEST_DIR / "data"
REFERENCE_DIR = TEST_DIR / "reference"

LEGACY_ARRAY_SHA256 = (
    "bdecdb5dd331fea8f6fdee09e1866746ba8380e48e279a453ed1694605139e04"
)


def array_sha256(array: np.ndarray) -> str:
    contiguous = np.ascontiguousarray(array)
    return hashlib.sha256(contiguous.tobytes()).hexdigest()


def test_flattening_matches_legacy_implementation() -> None:
    input_volume = read_grayscale_volume(
        DATA_DIR / "synthetic_crop01_gray_8u.tif"
    )

    legacy_volume = read_grayscale_volume(
        REFERENCE_DIR
        / "synthetic_crop01_flatten_lambda15p0_8u.tif"
    )

    original_uint8 = robust_uint8(input_volume)

    migrated_volume = flatten_volume_uint8(
        original_uint8,
        lambda_xy=15.0,
        sigma_z=0.0,
    )

    assert migrated_volume.shape == (96, 96, 96)
    assert migrated_volume.dtype == np.uint8

    assert np.array_equal(migrated_volume, legacy_volume)
    assert array_sha256(migrated_volume) == LEGACY_ARRAY_SHA256

    assert int(migrated_volume.min()) == 0
    assert int(migrated_volume.max()) == 255
