from pathlib import Path

import numpy as np
import tifffile


def load_tiff_volume(path: str | Path) -> np.ndarray:
    """
    Load a 3D TIFF volume from disk.

    Parameters
    ----------
    path:
        Path to a TIFF or TIFF stack.

    Returns
    -------
    np.ndarray
        Three-dimensional volume in Z, Y, X order.

    Raises
    ------
    FileNotFoundError
        If the input file does not exist.
    ValueError
        If the loaded image is not three-dimensional.
    """
    file_path = Path(path)

    if not file_path.exists():
        raise FileNotFoundError(f"Volume not found: {file_path}")

    volume = tifffile.imread(file_path)

    if volume.ndim != 3:
        raise ValueError(
            f"Expected a 3D volume, but received an array with shape {volume.shape}"
        )

    return volume
