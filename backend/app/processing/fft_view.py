import numpy as np


def fft_magnitude_spectrum(image: np.ndarray) -> np.ndarray:
    """Compute the log-scaled magnitude spectrum of an image's 2D FFT, with
    the zero-frequency (DC) component shifted to the center for intuitive
    reading. Color images are converted to grayscale first, since spectral
    structure is a property of spatial layout, not color. Output is a
    single-channel uint8 image normalized to [0, 255] for display."""
    if image.ndim not in (2, 3):
        raise ValueError("image must be 2D (grayscale) or 3D (color)")

    grayscale = _to_grayscale(image)

    spectrum = np.fft.fftshift(np.fft.fft2(grayscale))
    magnitude = np.abs(spectrum)

    # log1p avoids log(0) at zero-magnitude bins and compresses the huge
    # dynamic range between the DC peak and everything else.
    log_magnitude = np.log1p(magnitude)

    return _normalize_to_uint8(log_magnitude)


def _to_grayscale(image: np.ndarray) -> np.ndarray:
    if image.ndim == 2:
        return image.astype(np.float64)
    # Standard luminance weights (ITU-R BT.601); drops any alpha channel.
    weights = np.array([0.299, 0.587, 0.114])
    return image[..., :3].astype(np.float64) @ weights


def _normalize_to_uint8(array: np.ndarray) -> np.ndarray:
    minimum, maximum = array.min(), array.max()
    if maximum == minimum:
        return np.zeros_like(array, dtype=np.uint8)
    normalized = (array - minimum) / (maximum - minimum) * 255
    return normalized.astype(np.uint8)
