from dataclasses import dataclass
from pathlib import Path

import numpy as np

from batos.io import read_grayscale_volume, write_volume
from batos.preprocessing.flatten import flatten_volume_uint8
from batos.preprocessing.intensity import robust_uint8


@dataclass(frozen=True)
class PreprocessResult:
    input_path: Path
    original_path: Path
    flattened_path: Path
    original: np.ndarray
    flattened: np.ndarray


def preprocess_volume(
    input_path: str | Path,
    output_dir: str | Path,
    prefix: str | None = None,
    lambda_xy: float = 15.0,
    sigma_z: float = 0.0,
) -> PreprocessResult:
    """Run the historical BA-TOS preprocessing stage."""
    input_path = Path(input_path)
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    output_prefix = prefix or input_path.stem

    volume = read_grayscale_volume(input_path)
    original_uint8 = robust_uint8(volume)

    flattened_uint8 = flatten_volume_uint8(
        original_uint8,
        lambda_xy=lambda_xy,
        sigma_z=sigma_z,
    )

    lambda_tag = str(lambda_xy).replace(".", "p")

    original_path = output_dir / f"{output_prefix}_original_8u.tif"
    flattened_path = (
        output_dir
        / f"{output_prefix}_flatten_lambda{lambda_tag}_8u.tif"
    )

    write_volume(original_path, original_uint8)
    write_volume(flattened_path, flattened_uint8)

    return PreprocessResult(
        input_path=input_path,
        original_path=original_path,
        flattened_path=flattened_path,
        original=original_uint8,
        flattened=flattened_uint8,
    )
