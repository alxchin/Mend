import numpy as np
import pytest

from app.processing.blur import apply_psf, gaussian_psf
from app.processing.wiener import wiener_deconvolve


def mse(a: np.ndarray, b: np.ndarray) -> float:
    return float(np.mean((a.astype(np.float64) - b.astype(np.float64)) ** 2))


@pytest.fixture
def clean_image() -> np.ndarray:
    image = np.full((64, 64), 60, dtype=np.uint8)
    image[16:48, 16:48] = 180
    return image


def test_wiener_deconvolve_recovers_known_psf_blur(clean_image):
    psf = gaussian_psf(9, sigma=2.0)
    blurred = apply_psf(clean_image, psf)

    recovered = wiener_deconvolve(blurred, psf, k=0.001)

    assert mse(recovered, clean_image) < mse(blurred, clean_image)


def test_wiener_deconvolve_preserves_shape_and_dtype(clean_image):
    psf = gaussian_psf(9, sigma=2.0)
    blurred = apply_psf(clean_image, psf)
    recovered = wiener_deconvolve(blurred, psf, k=0.01)
    assert recovered.shape == clean_image.shape
    assert recovered.dtype == clean_image.dtype


def test_wiener_deconvolve_regularization_reduces_noise_amplification(clean_image):
    # With noise present, a K too close to zero amplifies noise at
    # frequencies where the PSF's response is near zero; a reasonable K
    # trades some sharpness for much less noise amplification.
    psf = gaussian_psf(9, sigma=2.0)
    blurred = apply_psf(clean_image, psf)
    rng = np.random.default_rng(seed=9)
    noisy_blurred = np.clip(blurred.astype(np.float64) + rng.normal(0, 5, blurred.shape), 0, 255).astype(
        np.uint8
    )

    recovered_tiny_k = wiener_deconvolve(noisy_blurred, psf, k=1e-6)
    recovered_reasonable_k = wiener_deconvolve(noisy_blurred, psf, k=0.05)

    assert mse(recovered_reasonable_k, clean_image) < mse(recovered_tiny_k, clean_image)


def test_wiener_deconvolve_rejects_psf_larger_than_image(clean_image):
    oversized_psf = gaussian_psf(129, sigma=2.0)
    with pytest.raises(ValueError):
        wiener_deconvolve(clean_image, oversized_psf, k=0.01)


def test_wiener_deconvolve_rejects_negative_k(clean_image):
    psf = gaussian_psf(9, sigma=2.0)
    with pytest.raises(ValueError):
        wiener_deconvolve(clean_image, psf, k=-0.1)


def test_wiener_deconvolve_handles_color_images():
    color = np.random.default_rng(seed=10).integers(0, 256, size=(32, 32, 3), dtype=np.uint8)
    psf = gaussian_psf(7, sigma=1.5)
    blurred = apply_psf(color, psf)
    assert wiener_deconvolve(blurred, psf, k=0.01).shape == color.shape
