import numpy as np
import pytest

from app.processing.denoise import median_denoise


def mse(a: np.ndarray, b: np.ndarray) -> float:
    return float(np.mean((a.astype(np.float64) - b.astype(np.float64)) ** 2))


@pytest.fixture
def clean_image() -> np.ndarray:
    # Simple synthetic pattern: a bright square on a mid-gray background.
    # Backgrounds stay well clear of 0/255 so additive noise below doesn't
    # get clipped asymmetrically and bias the mean.
    image = np.full((64, 64), 60, dtype=np.uint8)
    image[16:48, 16:48] = 180
    return image


@pytest.fixture
def salt_and_pepper_noisy(clean_image: np.ndarray) -> np.ndarray:
    rng = np.random.default_rng(seed=1)
    noisy = clean_image.copy()
    mask = rng.random(clean_image.shape)
    noisy[mask < 0.05] = 0
    noisy[mask > 0.95] = 255
    return noisy


def test_median_denoise_reduces_salt_and_pepper_noise(clean_image, salt_and_pepper_noisy):
    denoised = median_denoise(salt_and_pepper_noisy, size=3)
    assert mse(denoised, clean_image) < mse(salt_and_pepper_noisy, clean_image)


def test_median_denoise_preserves_shape_and_dtype(clean_image):
    result = median_denoise(clean_image, size=3)
    assert result.shape == clean_image.shape
    assert result.dtype == clean_image.dtype


def test_median_denoise_rejects_even_or_small_size(clean_image):
    with pytest.raises(ValueError):
        median_denoise(clean_image, size=2)
    with pytest.raises(ValueError):
        median_denoise(clean_image, size=1)


def test_median_denoise_handles_color_images():
    color = np.random.default_rng(seed=2).integers(0, 256, size=(32, 32, 3), dtype=np.uint8)
    assert median_denoise(color, size=3).shape == color.shape
