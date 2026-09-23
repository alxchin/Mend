# Mend

**Interactive image processing & reconstruction lab.** Upload a photo (or
generate a synthetic test case), apply a denoising, sharpening, contrast, or
deconvolution algorithm, and see the before/after comparison, pixel
histogram, and quality metrics immediately — with the math behind each
algorithm implemented from scratch, not hidden behind a library call.

![Wiener deconvolution recovering a synthetically blurred photo, with real PSNR/SSIM/MSE against the known clean source](docs/screenshots/wiener-deconvolution.png)

*Left: a clean photo after a known Gaussian blur + noise was applied.
Right: recovered via Wiener deconvolution, implemented directly from the
frequency-domain formula. PSNR/SSIM/MSE are computed against the original
clean image, which the app tracks automatically through the degrade →
reconstruct pipeline.*

![Gaussian denoising removing sensor-style noise from a photo](docs/screenshots/gaussian-denoise.png)

## Origin story

During a Medical Physics degree, techniques like Fourier transforms, Wiener
deconvolution, and point-spread functions were explored through MATLAB
scripts for ultrasound imaging. Those workflows made it hard to build
visual, hands-on intuition for how individual parameters affect a
reconstruction. Mend revisits those concepts from a software-engineering
perspective: an interactive platform where the effect of an algorithm and
its parameters can be seen and measured immediately, and experiments can be
saved and reproduced.

## What it does

- Upload an image or generate a synthetic degradation (a known Gaussian
  blur + noise applied to a clean source) for a reference-backed test case.
- Apply one algorithm at a time with adjustable parameters — sliders are
  generated entirely from the backend's algorithm schema, so no frontend
  code changes are needed to add a new algorithm.
- Compare before/after with a draggable slider, a pixel intensity
  histogram, and quality metrics (PSNR, SSIM, MSE) when a known clean
  reference exists.
- Every run is saved; past experiments can be reloaded with their original
  image, algorithm, and parameters restored.

**Algorithms**, all implemented as pure NumPy/SciPy functions with unit
tests:

| Algorithm | What it does |
|---|---|
| Gaussian / median denoise | Smooths noise via a Gaussian kernel or neighborhood median |
| Unsharp masking | Sharpens by subtracting a blurred copy and amplifying the difference |
| CLAHE | Contrast-limited adaptive histogram equalization — boosts local contrast without amplifying noise in flat regions the way global equalization does |
| FFT magnitude spectrum | Log-scaled, zero-frequency-centered view of an image's dominant spatial frequencies |
| Synthetic blur simulation | Applies a known Gaussian PSF (+ optional noise) to a clean image, producing a reference-backed test case |
| Wiener deconvolution | Recovers a sharper image from a known blur, implemented directly from the closed-form frequency-domain formula |

## The math

- **FFT view**: `np.fft.fft2` → `fftshift` → log-magnitude display.
  Log-scaling is needed because raw FFT magnitudes have enormous dynamic
  range; shifting moves the zero-frequency (DC) component to the center of
  the image for intuitive reading.
- **Wiener deconvolution**: implemented directly from the formula
  `F̂(f) = G(f)·H*(f) / (|H(f)|² + K)`, where `H` is the FFT of the known
  point-spread function, `G` is the FFT of the blurred/degraded image, and
  `K` is a noise-related regularization constant. `K` trades off noise
  amplification (`K` too small) against over-smoothed, under-sharpened
  results (`K` too large) — the screenshot above uses `K = 0.02`.
- **CLAHE vs. global histogram equalization**: CLAHE operates on local
  tiles with contrast-limited clipping, which avoids amplifying noise in
  flat regions the way global equalization can.
- **PSNR/MSE vs. SSIM**: MSE/PSNR are implemented from scratch (pixel-wise
  error); SSIM is computed via scikit-image but measures luminance,
  contrast, and structural similarity rather than raw pixel error — two
  images can have similar MSE but very different perceptual quality, or
  vice versa.
- **Reference requirement**: PSNR, MSE, and SSIM only mean something
  against an aligned, known-clean reference image. A baseline score for
  the degraded input and a result score can show whether a reconstruction
  actually helped, within a controlled synthetic-degradation experiment —
  but they're never treated as objective quality scores for an arbitrary
  uploaded image. Histograms and FFT spectra describe an image but don't,
  by themselves, prove an improvement.

## Architecture

```
Browser (React)  --HTTP-->  FastAPI backend  --SQLAlchemy-->  PostgreSQL
                                   |
                                   +--> reads/writes image files on disk
                                   |
                                   +--> NumPy/SciPy/OpenCV processing functions
```

The browser never talks to the database directly. Every algorithm is
registered once, in one place (`backend/app/algorithms.py`), as a
`name → { run function, param schema }` mapping — `GET /algorithms`
serves that schema to the frontend, and `POST /experiments/run` executes
against the same registry, so the parameter bounds/defaults/help text a
user sees are guaranteed to match what actually runs.

| Layer | Choice |
|---|---|
| Frontend | Vite + React + TypeScript |
| Backend | FastAPI (Python) |
| Processing engine | NumPy, SciPy, OpenCV, scikit-image |
| Database | PostgreSQL (via Docker Compose locally) |
| ORM | SQLAlchemy |

See [PLANNING.md](PLANNING.md) for the full design doc — data model, API
surface, and roadmap — and [progress.md](progress.md) for the running
development log.

## Running it locally

```bash
# 1. Postgres
cp .env.example .env               # optional, defaults work out of the box
docker compose up -d

# 2. Backend
cd backend
cp .env.example .env               # optional, defaults match compose.yaml
python -m venv .venv && .venv/Scripts/activate   # or source .venv/bin/activate on macOS/Linux
pip install -r requirements.txt
alembic upgrade head               # creates/updates tables -- run after every pull
python -m uvicorn app.main:app --reload

# 3. Frontend
cd frontend
cp .env.example .env               # optional, points at localhost:8000 by default
npm install
npm run dev
```

Open `http://localhost:5173`. Schema changes go through Alembic migrations
(`backend/alembic/`) — after pulling new model changes, run
`alembic upgrade head` before starting the server. To make a schema change
yourself: edit `app/models.py`, then run
`alembic revision --autogenerate -m "description"` and review the generated
migration before applying it.

## Testing

```bash
cd backend
pytest
```

71 tests covering every processing function (denoise, sharpen, CLAHE, FFT
view, blur simulation, Wiener deconvolution, metrics) against synthetic
inputs with known properties, plus the full `/images`, `/algorithms`, and
`/experiments` API surface.

## Deferred / roadmap

Documented explicitly rather than silently dropped — see
[PLANNING.md](PLANNING.md) §6 and §9 for the full list:

- Multi-step chained pipelines and parameter sweeps
- Authentication / multi-user support
- Cloud object storage (currently local disk — see
  [DEPLOY_CHECKLIST.md](DEPLOY_CHECKLIST.md))
- Interactive frequency-domain masks (low-pass, high-pass, selected
  frequencies)
- Additional algorithms: Richardson-Lucy deconvolution, bilateral
  filtering, non-local means denoising
