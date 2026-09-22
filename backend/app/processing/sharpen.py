import numpy as np
from scipy import ndimage


def unsharp_mask(image: np.ndarray, sigma: float = 1.0, amount: float = 1.0) -> np.ndarray:
    """Sharpen by subtracting a blurred copy from the original and adding the
    difference back, amplified by `amount`. Higher sigma reaches edges over a
    wider radius; higher amount exaggerates the effect (and any noise) more."""
    if sigma <= 0:
        raise ValueError("sigma must be positive")
    if amount <= 0:
        raise ValueError("amount must be positive")

    # Only blur across spatial axes (0, 1); never mix color channels together.
    sigma_per_axis = [sigma, sigma] + [0] * (image.ndim - 2)
    original = image.astype(np.float64)
    blurred = ndimage.gaussian_filter(original, sigma=sigma_per_axis)
    sharpened = original + amount * (original - blurred)
    return _restore_dtype(sharpened, image.dtype)


def _restore_dtype(result: np.ndarray, dtype: np.dtype) -> np.ndarray:
    if np.issubdtype(dtype, np.integer):
        info = np.iinfo(dtype)
        result = np.clip(result, info.min, info.max)
    return result.astype(dtype)
