import numpy as np
from skimage.metrics import structural_similarity

# PSNR, SSIM, and MSE only make sense against an aligned, known clean
# reference image (see PLANNING.md §4) — every function here takes one
# explicitly rather than guessing at an implicit "ideal" image.


def mse(image: np.ndarray, reference: np.ndarray) -> float:
    """Mean squared error between an image and a reference, pixel-wise."""
    _validate_shapes(image, reference)
    diff = image.astype(np.float64) - reference.astype(np.float64)
    return float(np.mean(diff**2))


def psnr(image: np.ndarray, reference: np.ndarray, data_range: float | None = None) -> float:
    """Peak Signal-to-Noise Ratio in dB, derived from MSE. Higher is better;
    identical images give +inf. `data_range` is the difference between the
    largest and smallest possible pixel values (255 for uint8); it defaults
    to that range for the reference's dtype."""
    _validate_shapes(image, reference)
    if data_range is None:
        data_range = _default_data_range(reference.dtype)

    error = mse(image, reference)
    if error == 0:
        return float("inf")
    return float(10 * np.log10((data_range**2) / error))


def ssim(image: np.ndarray, reference: np.ndarray, data_range: float | None = None) -> float:
    """Structural Similarity Index (via scikit-image): measures luminance,
    contrast, and structural similarity rather than raw pixel error, so two
    images can have similar MSE but very different SSIM (or vice versa)."""
    _validate_shapes(image, reference)
    if data_range is None:
        data_range = _default_data_range(reference.dtype)

    channel_axis = -1 if image.ndim == 3 else None
    return float(
        structural_similarity(image, reference, data_range=data_range, channel_axis=channel_axis)
    )


def compute_metrics(image: np.ndarray, reference: np.ndarray, data_range: float | None = None) -> dict:
    """MSE, PSNR, and SSIM against a reference in one call — matches the
    `psnr`/`ssim`/`mse` columns on `experiment_steps` in PLANNING.md §4."""
    if data_range is None:
        data_range = _default_data_range(reference.dtype)
    return {
        "mse": mse(image, reference),
        "psnr": psnr(image, reference, data_range=data_range),
        "ssim": ssim(image, reference, data_range=data_range),
    }


def _default_data_range(dtype: np.dtype) -> float:
    if np.issubdtype(dtype, np.integer):
        return float(np.iinfo(dtype).max)
    return 1.0


def _validate_shapes(image: np.ndarray, reference: np.ndarray) -> None:
    if image.shape != reference.shape:
        raise ValueError("image and reference must have matching shape")
