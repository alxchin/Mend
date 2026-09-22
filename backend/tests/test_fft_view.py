import numpy as np
import pytest

from app.processing.fft_view import fft_magnitude_spectrum


def test_fft_magnitude_spectrum_shape_and_dtype():
    image = np.random.default_rng(seed=6).integers(0, 256, size=(48, 64), dtype=np.uint8)
    spectrum = fft_magnitude_spectrum(image)
    assert spectrum.shape == image.shape
    assert spectrum.dtype == np.uint8


def test_fft_magnitude_spectrum_centers_dc_component():
    # A flat image has all its energy in the DC bin, which fftshift moves
    # to the exact center — after normalization it should be the brightest pixel.
    flat = np.full((32, 32), 128, dtype=np.uint8)
    spectrum = fft_magnitude_spectrum(flat)
    center = 32 // 2
    assert spectrum[center, center] == spectrum.max()


def test_fft_magnitude_spectrum_shows_frequency_peak():
    # A horizontal sine wave at a known frequency should show up as a
    # distinct peak offset from center by that frequency, brighter than
    # neighboring off-peak frequencies.
    size = 64
    freq = 5
    x = np.arange(size)
    pattern = 128 + 100 * np.sin(2 * np.pi * freq * x / size)
    image = np.tile(pattern, (size, 1)).astype(np.uint8)

    spectrum = fft_magnitude_spectrum(image).astype(np.float64)
    center = size // 2
    peak_col = center + freq
    neighbor_col = center + freq + 4
    assert spectrum[center, peak_col] > spectrum[center, neighbor_col]


def test_fft_magnitude_spectrum_handles_color_images():
    color = np.random.default_rng(seed=7).integers(0, 256, size=(32, 40, 3), dtype=np.uint8)
    spectrum = fft_magnitude_spectrum(color)
    assert spectrum.shape == (32, 40)
    assert spectrum.dtype == np.uint8


def test_fft_magnitude_spectrum_rejects_invalid_ndim():
    with pytest.raises(ValueError):
        fft_magnitude_spectrum(np.zeros(16, dtype=np.uint8))
