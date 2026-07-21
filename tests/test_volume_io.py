from pathlib import Path

import numpy as np
import pytest
import tifffile

from batos.io import load_tiff_volume


def test_load_tiff_volume(tmp_path: Path) -> None:
    expected = np.arange(5 * 10 * 12, dtype=np.uint16).reshape(5, 10, 12)
    path = tmp_path / "volume.tif"

    tifffile.imwrite(path, expected)

    loaded = load_tiff_volume(path)

    assert loaded.shape == expected.shape
    assert loaded.dtype == expected.dtype
    assert np.array_equal(loaded, expected)


def test_load_tiff_volume_rejects_2d_image(tmp_path: Path) -> None:
    image = np.zeros((10, 10), dtype=np.uint8)
    path = tmp_path / "image.tif"

    tifffile.imwrite(path, image)

    with pytest.raises(ValueError):
        load_tiff_volume(path)


def test_load_tiff_volume_missing_file() -> None:
    with pytest.raises(FileNotFoundError):
        load_tiff_volume("missing-volume.tif")
