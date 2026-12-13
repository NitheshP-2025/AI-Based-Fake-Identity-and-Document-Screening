import numpy as np


def clip01(x: float) -> float:
    return float(max(0.0, min(1.0, x)))


def scale(value: float, low: float, high: float) -> float:
    """Linearly map value from [low, high] to [0, 1], clipped."""
    if high == low:
        return 0.0
    return clip01((value - low) / (high - low))


def ensure_uint8(arr: np.ndarray) -> np.ndarray:
    return np.clip(arr, 0, 255).astype(np.uint8)
