from pathlib import Path

import numpy as np
import pytest

from batos.io import read_grayscale_volume, write_volume


DATA_DIR = Path(__file__).parent / "data"


def test_read_synthetic_volume() -> None:
    volume = read_grayscale_volume(
        DATA_DIR / "synthetic_crop01_gray_8u.tif"
    )

    assert volume.shape == (96, 96, 96)
    assert volume.dtype == np.uint8
    assert int(volume.min()) == 6
    assert int(volume.max()) == 244


def test_write_and_read_volume(tmp_path: Path) -> None:
    expected = np.arange(120, dtype=np.uint16).reshape(4, 5, 6)
    output_path = tmp_path / "volume.tif"

    write_volume(output_path, expected)
    loaded = read_grayscale_volume(output_path)

    assert np.array_equal(loaded, expected)


def test_missing_volume_is_rejected() -> None:
    with pytest.raises(FileNotFoundError):
        read_grayscale_volume("missing-volume.tif")
