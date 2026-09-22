import numpy as np
from skimage import exposure


def clahe(image: np.ndarray, clip_limit: float = 0.01, kernel_size: int | None = None) -> np.ndarray:
    """Contrast-Limited Adaptive Histogram Equalization: equalizes contrast
    within local tiles instead of globally, boosting local detail without
    amplifying noise in flat regions the way global equalization can. Higher
    clip_limit allows more contrast (and more noise amplification). Color
    images are equalized on the value channel only, so hue/saturation are
    preserved (see skimage.exposure.equalize_adapthist)."""
    if not 0 < clip_limit <= 1:
        raise ValueError("clip_limit must be between 0 and 1")
    if kernel_size is not None and kernel_size < 1:
        raise ValueError("kernel_size must be a positive integer")

    equalized = exposure.equalize_adapthist(image, kernel_size=kernel_size, clip_limit=clip_limit)
    return _restore_dtype(equalized, image.dtype)


def _restore_dtype(result: np.ndarray, dtype: np.dtype) -> np.ndarray:
    # equalize_adapthist always returns float64 in [0, 1]; rescale back to
    # the original integer range (denoise.py/sharpen.py don't need this
    # rescale since their filters stay in the input's native range).
    if np.issubdtype(dtype, np.integer):
        info = np.iinfo(dtype)
        scaled = result * (info.max - info.min) + info.min
        scaled = np.clip(scaled, info.min, info.max)
        return scaled.astype(dtype)
    return result.astype(dtype)
