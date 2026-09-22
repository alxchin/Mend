import numpy as np

from app.processing.blur import psf_to_otf


def wiener_deconvolve(image: np.ndarray, psf: np.ndarray, k: float = 0.01) -> np.ndarray:
    """Recover a sharper image from one blurred by a known point-spread
    function, using the closed-form Wiener deconvolution formula:
    F_hat(f) = G(f)*H_conj(f) / (|H(f)|^2 + K), where H is the FFT of the
    PSF, G is the FFT of the degraded image, and K is a noise-related
    regularization constant. K too small over-amplifies noise at
    frequencies where H is near zero; K too large under-sharpens the
    result by suppressing frequencies the blur only partly removed."""
    if psf.ndim != 2:
        raise ValueError("psf must be 2D")
    if psf.shape[0] > image.shape[0] or psf.shape[1] > image.shape[1]:
        raise ValueError("psf must not be larger than the image")
    if k < 0:
        raise ValueError("k must be non-negative")

    otf = psf_to_otf(psf, image.shape[:2])
    wiener_filter = np.conj(otf) / (np.abs(otf) ** 2 + k)

    if image.ndim == 2:
        recovered = _deconvolve_channel(image, wiener_filter)
    else:
        recovered = np.stack(
            [_deconvolve_channel(image[..., c], wiener_filter) for c in range(image.shape[2])],
            axis=-1,
        )
    return _restore_dtype(recovered, image.dtype)


def _deconvolve_channel(channel: np.ndarray, wiener_filter: np.ndarray) -> np.ndarray:
    return np.real(np.fft.ifft2(np.fft.fft2(channel.astype(np.float64)) * wiener_filter))


def _restore_dtype(result: np.ndarray, dtype: np.dtype) -> np.ndarray:
    if np.issubdtype(dtype, np.integer):
        info = np.iinfo(dtype)
        result = np.clip(result, info.min, info.max)
    return result.astype(dtype)
