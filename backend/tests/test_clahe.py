import numpy as np
import pytest

from app.processing.clahe import clahe


@pytest.fixture
def low_contrast_image() -> np.ndarray:
    # Narrow band of values (100-115) => low global contrast/std, the kind
    # of hazy/flat image CLAHE is meant to fix.
    rng = np.random.default_rng(seed=4)
    return rng.integers(100, 116, size=(64, 64), dtype=np.uint8)


def test_clahe_increases_contrast(low_contrast_image):
    result = clahe(low_contrast_image, clip_limit=0.02)
    assert result.astype(np.float64).std() > low_contrast_image.astype(np.float64).std()


def test_clahe_preserves_shape_and_dtype(low_contrast_image):
    result = clahe(low_contrast_image, clip_limit=0.01)
    assert result.shape == low_contrast_image.shape
    assert result.dtype == low_contrast_image.dtype


def test_clahe_rejects_invalid_clip_limit(low_contrast_image):
    with pytest.raises(ValueError):
        clahe(low_contrast_image, clip_limit=0)
    with pytest.raises(ValueError):
        clahe(low_contrast_image, clip_limit=1.5)


def test_clahe_rejects_invalid_kernel_size(low_contrast_image):
    with pytest.raises(ValueError):
        clahe(low_contrast_image, kernel_size=0)


def test_clahe_handles_color_images():
    color = np.random.default_rng(seed=5).integers(100, 116, size=(32, 32, 3), dtype=np.uint8)
    result = clahe(color, clip_limit=0.02)
    assert result.shape == color.shape
    assert result.dtype == color.dtype
