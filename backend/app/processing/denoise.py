import numpy as np
from scipy import ndimage


def gaussian_denoise(image: np.ndarray, sigma: float = 1.0) -> np.ndarray:
    """Smooth an image with a Gaussian kernel. Higher sigma removes more noise
    but blurs edges more aggressively."""
    if sigma <= 0:
        raise ValueError("sigma must be positive")

    # Only blur across spatial axes (0, 1); never mix color channels together.
    sigma_per_axis = [sigma, sigma] + [0] * (image.ndim - 2)
    result = ndimage.gaussian_filter(image.astype(np.float64), sigma=sigma_per_axis)
    return _restore_dtype(result, image.dtype)


def median_denoise(image: np.ndarray, size: int = 3) -> np.ndarray:
    """Replace each pixel with the median of its neighborhood. Effective
    against salt-and-pepper noise while preserving edges better than a
    Gaussian blur of comparable strength."""
    if size < 3 or size % 2 == 0:
        raise ValueError("size must be an odd integer >= 3")

    footprint_size = [size, size] + [1] * (image.ndim - 2)
    result = ndimage.median_filter(image, size=footprint_size)
    return result.astype(image.dtype)


def _restore_dtype(result: np.ndarray, dtype: np.dtype) -> np.ndarray:
    if np.issubdtype(dtype, np.integer):
        info = np.iinfo(dtype)
        result = np.clip(result, info.min, info.max)
    return result.astype(dtype)
