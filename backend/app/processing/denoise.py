import numpy as np
from scipy import ndimage


def median_denoise(image: np.ndarray, size: int = 3) -> np.ndarray:
    """Replace each pixel with the median of its neighborhood. Effective
    against salt-and-pepper noise while preserving edges better than a
    Gaussian blur of comparable strength."""
    if size < 3 or size % 2 == 0:
        raise ValueError("size must be an odd integer >= 3")

    footprint_size = [size, size] + [1] * (image.ndim - 2)
    result = ndimage.median_filter(image, size=footprint_size)
    return result.astype(image.dtype)
