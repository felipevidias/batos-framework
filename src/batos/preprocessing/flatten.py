import numpy as np
from scipy import ndimage as ndi

from batos.preprocessing.intensity import robust_uint8


def flatten_volume_uint8(
    volume_uint8: np.ndarray,
    lambda_xy: float = 15.0,
    sigma_z: float = 0.0,
) -> np.ndarray:
    """Correct smooth illumination variations in a uint8 3D volume."""
    volume_uint8 = np.asarray(volume_uint8)

    if volume_uint8.ndim != 3:
        raise ValueError(f"Expected a 3D volume, got {volume_uint8.shape}")

    if volume_uint8.dtype != np.uint8:
        raise TypeError(
            f"Expected uint8 input, got {volume_uint8.dtype}. "
            "Apply robust_uint8 first."
        )

    if lambda_xy <= 0:
        raise ValueError("lambda_xy must be greater than zero")

    if sigma_z < 0:
        raise ValueError("sigma_z cannot be negative")

    volume = volume_uint8.astype(np.float32)

    if sigma_z > 0:
        background = ndi.gaussian_filter(
            volume,
            sigma=(sigma_z, lambda_xy, lambda_xy),
        )
    else:
        background = np.empty_like(volume)

        for z_index in range(volume.shape[0]):
            background[z_index] = ndi.gaussian_filter(
                volume[z_index],
                sigma=lambda_xy,
            )

    if np.any(background > 0):
        background_reference = float(np.median(background[background > 0]))
    else:
        background_reference = float(np.median(background))

    flattened = volume - background + background_reference
    flattened = np.clip(flattened, 0, None)

    return robust_uint8(
        flattened,
        percentile_low=0.5,
        percentile_high=99.5,
    )
