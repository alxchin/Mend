import numpy as np
import pytest

from app.processing.metrics import compute_metrics, mse, psnr, ssim


@pytest.fixture
def clean_image() -> np.ndarray:
    image = np.full((64, 64), 60, dtype=np.uint8)
    image[16:48, 16:48] = 180
    return image


def test_mse_zero_for_identical_images(clean_image):
    assert mse(clean_image, clean_image) == 0.0


def test_mse_matches_manual_calculation():
    image = np.zeros((2, 2), dtype=np.uint8)
    reference = np.full((2, 2), 10, dtype=np.uint8)
    assert mse(image, reference) == pytest.approx(100.0)


def test_mse_rejects_shape_mismatch():
    with pytest.raises(ValueError):
        mse(np.zeros((4, 4), dtype=np.uint8), np.zeros((4, 5), dtype=np.uint8))


def test_psnr_infinite_for_identical_images(clean_image):
    assert psnr(clean_image, clean_image) == float("inf")


def test_psnr_matches_manual_calculation():
    image = np.zeros((2, 2), dtype=np.uint8)
    reference = np.full((2, 2), 10, dtype=np.uint8)
    expected = 10 * np.log10((255.0**2) / 100.0)
    assert psnr(image, reference) == pytest.approx(expected)


def test_psnr_decreases_as_noise_increases(clean_image):
    rng = np.random.default_rng(seed=11)
    mildly_noisy = np.clip(
        clean_image.astype(np.float64) + rng.normal(0, 10, clean_image.shape), 0, 255
    ).astype(np.uint8)
    very_noisy = np.clip(
        clean_image.astype(np.float64) + rng.normal(0, 50, clean_image.shape), 0, 255
    ).astype(np.uint8)
    assert psnr(very_noisy, clean_image) < psnr(mildly_noisy, clean_image)


def test_ssim_is_one_for_identical_images(clean_image):
    assert ssim(clean_image, clean_image) == pytest.approx(1.0)


def test_ssim_decreases_as_images_diverge(clean_image):
    rng = np.random.default_rng(seed=12)
    mildly_noisy = np.clip(
        clean_image.astype(np.float64) + rng.normal(0, 10, clean_image.shape), 0, 255
    ).astype(np.uint8)
    very_noisy = np.clip(
        clean_image.astype(np.float64) + rng.normal(0, 50, clean_image.shape), 0, 255
    ).astype(np.uint8)
    assert ssim(very_noisy, clean_image) < ssim(mildly_noisy, clean_image)


def test_ssim_rejects_shape_mismatch():
    with pytest.raises(ValueError):
        ssim(np.zeros((8, 8), dtype=np.uint8), np.zeros((8, 9), dtype=np.uint8))


def test_compute_metrics_returns_all_three(clean_image):
    rng = np.random.default_rng(seed=13)
    noisy = np.clip(
        clean_image.astype(np.float64) + rng.normal(0, 20, clean_image.shape), 0, 255
    ).astype(np.uint8)
    result = compute_metrics(noisy, clean_image)
    assert set(result.keys()) == {"mse", "psnr", "ssim"}
    assert result["mse"] > 0
    assert result["psnr"] < float("inf")
    assert 0 <= result["ssim"] < 1


def test_metrics_handle_color_images():
    rng = np.random.default_rng(seed=14)
    clean = rng.integers(0, 256, size=(32, 32, 3), dtype=np.uint8)
    noisy = np.clip(clean.astype(np.float64) + rng.normal(0, 15, clean.shape), 0, 255).astype(np.uint8)
    result = compute_metrics(noisy, clean)
    assert result["mse"] > 0
    assert 0 <= result["ssim"] <= 1
