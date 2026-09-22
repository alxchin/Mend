from dataclasses import dataclass, field
from typing import Callable

import numpy as np

from app.processing.blur import gaussian_psf, simulate_blur
from app.processing.clahe import clahe
from app.processing.denoise import gaussian_denoise, median_denoise
from app.processing.fft_view import fft_magnitude_spectrum
from app.processing.sharpen import unsharp_mask
from app.processing.wiener import wiener_deconvolve


@dataclass
class ParamSpec:
    name: str
    type: str  # "float" | "int"
    default: float
    min: float
    max: float
    help: str
    # Slider increment. Set to 2 for an int param that must stay odd
    # (paired with an odd `min`) so the UI can only ever offer valid
    # values, instead of a slider allowing any integer and the backend
    # rejecting even ones at run time.
    step: float = 1


@dataclass
class AlgorithmSpec:
    name: str
    label: str
    description: str
    run: Callable[..., np.ndarray]
    params: list[ParamSpec] = field(default_factory=list)
    # True for algorithms whose result should also become a new, usable
    # Image record (currently only synthetic blur simulation) — see
    # PLANNING.md §4: "a degradation run returns the degraded image ID and
    # its clean reference ID for the later reconstruction experiment."
    is_degradation: bool = False


def _simulate_blur_result(
    image: np.ndarray, sigma: float = 2.0, psf_size: int = 15, noise_sigma: float = 0.0
) -> np.ndarray:
    degraded, _psf = simulate_blur(image, sigma=sigma, psf_size=psf_size, noise_sigma=noise_sigma)
    return degraded


def _wiener_deconvolve(image: np.ndarray, sigma: float = 2.0, psf_size: int = 15, k: float = 0.01) -> np.ndarray:
    # The PSF itself isn't persisted anywhere; since it's fully determined
    # by (sigma, psf_size), the same two params used to degrade an image
    # are reused here to regenerate an identical PSF for deconvolution.
    psf = gaussian_psf(psf_size, sigma)
    return wiener_deconvolve(image, psf, k=k)


ALGORITHMS: dict[str, AlgorithmSpec] = {
    "gaussian_denoise": AlgorithmSpec(
        name="gaussian_denoise",
        label="Gaussian Denoise",
        description="Smooths the image with a Gaussian kernel to reduce noise, at the cost of blurring edges.",
        run=gaussian_denoise,
        params=[
            ParamSpec(
                "sigma", "float", default=1.0, min=0.1, max=10.0,
                help="Higher values remove more noise but blur edges more aggressively.",
            ),
        ],
    ),
    "median_denoise": AlgorithmSpec(
        name="median_denoise",
        label="Median Denoise",
        description=(
            "Replaces each pixel with the median of its neighborhood; effective against "
            "salt-and-pepper noise while preserving edges better than Gaussian blur."
        ),
        run=median_denoise,
        params=[
            ParamSpec(
                "size", "int", default=3, min=3, max=15, step=2,
                help="Neighborhood size, must be odd. Larger values remove more noise but blur more detail.",
            ),
        ],
    ),
    "unsharp_mask": AlgorithmSpec(
        name="unsharp_mask",
        label="Unsharp Mask",
        description="Sharpens by subtracting a blurred copy of the image and adding the difference back, amplified.",
        run=unsharp_mask,
        params=[
            ParamSpec(
                "sigma", "float", default=1.0, min=0.1, max=10.0,
                help="Blur radius used to detect edges; higher values sharpen over a wider radius.",
            ),
            ParamSpec(
                "amount", "float", default=1.0, min=0.1, max=5.0,
                help="Strength of the sharpening effect; higher values exaggerate edges (and noise) more.",
            ),
        ],
    ),
    "clahe": AlgorithmSpec(
        name="clahe",
        label="CLAHE (Contrast Enhancement)",
        description=(
            "Contrast-Limited Adaptive Histogram Equalization: boosts local contrast within tiles "
            "without amplifying noise in flat regions the way global equalization can."
        ),
        run=clahe,
        params=[
            ParamSpec(
                "clip_limit", "float", default=0.01, min=0.001, max=1.0,
                help="Contrast clipping limit; higher values allow more contrast (and more noise amplification).",
            ),
        ],
    ),
    "fft_view": AlgorithmSpec(
        name="fft_view",
        label="FFT Magnitude Spectrum",
        description=(
            "Log-scaled magnitude of the image's 2D Fourier transform, zero-frequency centered — "
            "reveals dominant spatial frequencies and periodic structure."
        ),
        run=fft_magnitude_spectrum,
        params=[],
    ),
    "simulate_blur": AlgorithmSpec(
        name="simulate_blur",
        label="Simulate Blur (Synthetic Degradation)",
        description=(
            "Applies a known Gaussian point-spread function (and optional noise) to a clean image, "
            "producing a reference-backed test case for deconvolution."
        ),
        run=_simulate_blur_result,
        is_degradation=True,
        params=[
            ParamSpec("sigma", "float", default=2.0, min=0.5, max=10.0, help="Blur strength (PSF spread); higher values blur more."),
            ParamSpec(
                "psf_size", "int", default=15, min=3, max=63, step=2,
                help="Size of the PSF kernel, must be odd; should comfortably cover the blur's spatial extent.",
            ),
            ParamSpec(
                "noise_sigma", "float", default=0.0, min=0.0, max=50.0,
                help="Standard deviation of additive Gaussian noise; 0 disables noise.",
            ),
        ],
    ),
    "wiener_deconvolve": AlgorithmSpec(
        name="wiener_deconvolve",
        label="Wiener Deconvolution",
        description=(
            "Recovers a sharper image from a known Gaussian blur using the closed-form Wiener formula. "
            "Use the same sigma/psf_size as the blur that degraded the image."
        ),
        run=_wiener_deconvolve,
        params=[
            ParamSpec("sigma", "float", default=2.0, min=0.5, max=10.0, help="PSF spread used to degrade the image."),
            ParamSpec("psf_size", "int", default=15, min=3, max=63, step=2, help="PSF kernel size used to degrade the image, must be odd."),
            ParamSpec(
                "k", "float", default=0.01, min=0.0, max=1.0,
                help="Noise-related regularization constant; too small amplifies noise, too large under-sharpens.",
            ),
        ],
    ),
}


def build_params(spec: AlgorithmSpec, raw_params: dict) -> dict:
    """Fill in defaults for missing params and coerce each value to the type
    its ParamSpec declares, so the same defaults/types shown by /algorithms
    are what /experiments/run actually executes with. Rejects unknown keys."""
    known = {p.name: p for p in spec.params}
    unknown = set(raw_params) - set(known)
    if unknown:
        raise ValueError(f"Unknown parameter(s) for '{spec.name}': {', '.join(sorted(unknown))}")

    result = {}
    for name, param_spec in known.items():
        value = raw_params.get(name, param_spec.default)
        result[name] = int(value) if param_spec.type == "int" else float(value)
    return result
