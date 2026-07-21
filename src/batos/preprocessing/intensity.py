import numpy as np


def robust_uint8(
    volume: np.ndarray,
    percentile_low: float = 0.5,
    percentile_high: float = 99.5,
) -> np.ndarray:
    """Convert a volume to uint8 using robust percentile normalization."""
    if not 0 <= percentile_low < percentile_high <= 100:
        raise ValueError(
            "Expected 0 <= percentile_low < percentile_high <= 100"
        )

    array = np.asarray(volume)

    if array.dtype == np.uint8:
        return array.copy()

    values = array.astype(np.float32)
    positive_values = values[values > 0]

    if positive_values.size == 0:
        positive_values = values.ravel()

    low = float(np.percentile(positive_values, percentile_low))
    high = float(np.percentile(positive_values, percentile_high))

    if high <= low:
        high = low + 1.0

    normalized = (values - low) * 255.0 / (high - low)

    return np.clip(normalized, 0, 255).astype(np.uint8)
