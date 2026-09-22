import numpy as np


def gaussian_psf(size: int, sigma: float) -> np.ndarray:
    """A normalized 2D Gaussian point-spread function, `size` x `size`,
    summing to 1 so convolution with it preserves overall image brightness."""
    if size < 1 or size % 2 == 0:
        raise ValueError("size must be an odd integer >= 1")
    if sigma <= 0:
        raise ValueError("sigma must be positive")

    ax = np.arange(size) - size // 2
    xx, yy = np.meshgrid(ax, ax)
    psf = np.exp(-(xx**2 + yy**2) / (2 * sigma**2))
    return psf / psf.sum()


def apply_psf(image: np.ndarray, psf: np.ndarray) -> np.ndarray:
    """Blur an image by convolving it with a point-spread function in the
    frequency domain (circular convolution). Channel-safe: each color
    channel is blurred independently with the same PSF. Uses the same
    PSF-to-OTF construction that wiener.py inverts, so a Wiener
    deconvolution with this exact PSF can recover the input cleanly."""
    if psf.ndim != 2:
        raise ValueError("psf must be 2D")
    if psf.shape[0] > image.shape[0] or psf.shape[1] > image.shape[1]:
        raise ValueError("psf must not be larger than the image")

    otf = psf_to_otf(psf, image.shape[:2])

    if image.ndim == 2:
        blurred = _convolve_channel(image, otf)
    else:
        blurred = np.stack(
            [_convolve_channel(image[..., c], otf) for c in range(image.shape[2])], axis=-1
        )
    return _restore_dtype(blurred, image.dtype)


def simulate_blur(
    image: np.ndarray,
    sigma: float = 2.0,
    psf_size: int = 15,
    noise_sigma: float = 0.0,
    seed: int | None = None,
) -> tuple[np.ndarray, np.ndarray]:
    """Simulate a degraded (blurred, optionally noisy) version of a clean
    image using a known Gaussian PSF. Returns (degraded_image, psf) so the
    exact PSF used is available for a later deconvolution experiment."""
    psf = gaussian_psf(psf_size, sigma)
    blurred = apply_psf(image, psf)

    if noise_sigma > 0:
        rng = np.random.default_rng(seed)
        noise = rng.normal(0, noise_sigma, size=blurred.shape)
        blurred = _restore_dtype(blurred.astype(np.float64) + noise, image.dtype)

    return blurred, psf


def psf_to_otf(psf: np.ndarray, shape: tuple[int, int]) -> np.ndarray:
    """Zero-pad a PSF to `shape` and roll it so its center lands at index
    (0, 0) — the convention np.fft.fft2 expects for a convolution kernel —
    then return its optical transfer function (the FFT of the padded PSF).
    Shared with wiener.py so degradation and deconvolution use identical H(f)."""
    padded = np.zeros(shape, dtype=np.float64)
    psf_h, psf_w = psf.shape
    padded[:psf_h, :psf_w] = psf
    padded = np.roll(padded, shift=(-(psf_h // 2), -(psf_w // 2)), axis=(0, 1))
    return np.fft.fft2(padded)


def _convolve_channel(channel: np.ndarray, otf: np.ndarray) -> np.ndarray:
    return np.real(np.fft.ifft2(np.fft.fft2(channel.astype(np.float64)) * otf))


def _restore_dtype(result: np.ndarray, dtype: np.dtype) -> np.ndarray:
    if np.issubdtype(dtype, np.integer):
        info = np.iinfo(dtype)
        result = np.clip(result, info.min, info.max)
    return result.astype(dtype)
