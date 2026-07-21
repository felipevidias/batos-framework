from pathlib import Path

import numpy as np

from batos.io import read_grayscale_volume
from batos.preprocessing import preprocess_volume


DATA_DIR = Path(__file__).parent / "data"


def test_preprocess_pipeline_writes_expected_outputs(
    tmp_path: Path,
) -> None:
    result = preprocess_volume(
        input_path=DATA_DIR / "synthetic_crop01_gray_8u.tif",
        output_dir=tmp_path,
        prefix="synthetic_crop01",
        lambda_xy=15.0,
    )

    assert result.original_path.is_file()
    assert result.flattened_path.is_file()

    assert result.original_path.name == "synthetic_crop01_original_8u.tif"
    assert (
        result.flattened_path.name
        == "synthetic_crop01_flatten_lambda15p0_8u.tif"
    )

    written = read_grayscale_volume(result.flattened_path)

    assert np.array_equal(written, result.flattened)
