from pathlib import Path

import numpy as np
import tifffile


def read_grayscale_volume(path: str | Path) -> np.ndarray:
    """Read a grayscale TIFF volume and return it in Z, Y, X order."""
    file_path = Path(path)

    if not file_path.is_file():
        raise FileNotFoundError(f"Volume not found: {file_path}")

    volume = np.asarray(tifffile.imread(file_path))

    if volume.ndim == 2:
        volume = volume[np.newaxis, :, :]

    if volume.ndim == 4 and volume.shape[-1] in (3, 4):
        volume = volume[..., 0]

    if volume.ndim != 3:
        raise ValueError(
            f"Expected a 3D grayscale volume, got shape {volume.shape} "
            f"for {file_path}"
        )

    return volume


def write_volume(path: str | Path, volume: np.ndarray) -> Path:
    """Write a three-dimensional NumPy array as a TIFF volume."""
    file_path = Path(path)
    array = np.asarray(volume)

    if array.ndim != 3:
        raise ValueError(f"Expected a 3D array, got shape {array.shape}")

    file_path.parent.mkdir(parents=True, exist_ok=True)
    tifffile.imwrite(file_path, array, photometric="minisblack")

    return file_path
