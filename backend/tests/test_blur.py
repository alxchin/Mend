import numpy as np
import pytest

from app.processing.blur import apply_psf, gaussian_psf, simulate_blur


@pytest.fixture
def clean_image() -> np.ndarray:
    # Same shape as the denoise fixture: a bright square on a mid-gray
    # background, giving sharp edges that blurring will visibly soften.
    image = np.full((64, 64), 60, dtype=np.uint8)
    image[16:48, 16:48] = 180
    return image


def max_gradient(image: np.ndarray) -> float:
    return float(np.max(np.abs(np.diff(image.astype(np.float64), axis=1))))


def test_gaussian_psf_sums_to_one():
    psf = gaussian_psf(9, sigma=2.0)
    assert psf.shape == (9, 9)
    assert np.isclose(psf.sum(), 1.0)


def test_gaussian_psf_rejects_invalid_size():
    with pytest.raises(ValueError):
        gaussian_psf(8, sigma=2.0)  # even
    with pytest.raises(ValueError):
        gaussian_psf(0, sigma=2.0)


def test_gaussian_psf_rejects_nonpositive_sigma():
    with pytest.raises(ValueError):
        gaussian_psf(9, sigma=0)


def test_apply_psf_softens_edges(clean_image):
    psf = gaussian_psf(9, sigma=2.0)
    blurred = apply_psf(clean_image, psf)
    assert max_gradient(blurred) < max_gradient(clean_image)


def test_apply_psf_preserves_shape_and_dtype(clean_image):
    psf = gaussian_psf(9, sigma=2.0)
    result = apply_psf(clean_image, psf)
    assert result.shape == clean_image.shape
    assert result.dtype == clean_image.dtype


def test_apply_psf_rejects_psf_larger_than_image(clean_image):
    oversized_psf = gaussian_psf(129, sigma=2.0)
    with pytest.raises(ValueError):
        apply_psf(clean_image, oversized_psf)


def test_apply_psf_handles_color_images():
    color = np.random.default_rng(seed=8).integers(0, 256, size=(32, 32, 3), dtype=np.uint8)
    psf = gaussian_psf(7, sigma=1.5)
    assert apply_psf(color, psf).shape == color.shape


def test_simulate_blur_returns_degraded_image_and_matching_psf(clean_image):
    degraded, psf = simulate_blur(clean_image, sigma=2.0, psf_size=9)
    assert psf.shape == (9, 9)
    assert degraded.shape == clean_image.shape
    assert not np.array_equal(degraded, clean_image)


def test_simulate_blur_with_noise_differs_from_noiseless(clean_image):
    degraded_clean, _ = simulate_blur(clean_image, sigma=2.0, psf_size=9, noise_sigma=0.0)
    degraded_noisy, _ = simulate_blur(clean_image, sigma=2.0, psf_size=9, noise_sigma=10.0, seed=0)
    assert not np.array_equal(degraded_clean, degraded_noisy)
