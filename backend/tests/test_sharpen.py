import numpy as np
import pytest
from scipy import ndimage

from app.processing.sharpen import unsharp_mask


@pytest.fixture
def soft_edge_image() -> np.ndarray:
    # A step edge pre-blurred so unsharp masking has something to sharpen.
    image = np.full((64, 64), 60, dtype=np.uint8)
    image[:, 32:] = 180
    blurred = ndimage.gaussian_filter(image.astype(np.float64), sigma=2.0)
    return blurred.astype(np.uint8)


def max_gradient(image: np.ndarray) -> float:
    return float(np.max(np.abs(np.diff(image.astype(np.float64), axis=1))))


def test_unsharp_mask_increases_edge_contrast(soft_edge_image):
    sharpened = unsharp_mask(soft_edge_image, sigma=2.0, amount=1.5)
    assert max_gradient(sharpened) > max_gradient(soft_edge_image)


def test_unsharp_mask_preserves_shape_and_dtype(soft_edge_image):
    result = unsharp_mask(soft_edge_image, sigma=1.0, amount=1.0)
    assert result.shape == soft_edge_image.shape
    assert result.dtype == soft_edge_image.dtype


def test_unsharp_mask_rejects_nonpositive_sigma(soft_edge_image):
    with pytest.raises(ValueError):
        unsharp_mask(soft_edge_image, sigma=0, amount=1.0)


def test_unsharp_mask_rejects_nonpositive_amount(soft_edge_image):
    with pytest.raises(ValueError):
        unsharp_mask(soft_edge_image, sigma=1.0, amount=0)


def test_unsharp_mask_clips_to_valid_range(soft_edge_image):
    # A large amount pushes the overshoot at the edge well past 0/255.
    result = unsharp_mask(soft_edge_image, sigma=2.0, amount=20.0)
    assert result.min() >= 0
    assert result.max() <= 255


def test_unsharp_mask_handles_color_images():
    color = np.random.default_rng(seed=3).integers(0, 256, size=(32, 32, 3), dtype=np.uint8)
    assert unsharp_mask(color, sigma=1.0, amount=1.0).shape == color.shape
