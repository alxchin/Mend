# Mend — Interactive Image Processing & Reconstruction Lab

## 1. Project Summary

**Learn image processing by seeing it happen.**

An interactive full-stack web application for experimenting with image-processing
and reconstruction algorithms — denoising, sharpening, contrast enhancement,
FFT-based analysis, and Wiener deconvolution. Users compare images and inspect
histograms and FFT spectra. PSNR, SSIM, and MSE are available when a known
reference image exists, such as in a synthetic degradation experiment.

**Origin story:** During a Medical Physics degree, techniques like Fourier
transforms, Wiener deconvolution, and point-spread functions were explored
through MATLAB scripts for ultrasound imaging. Those workflows made it hard to
build visual, hands-on intuition for how individual parameters affect a
reconstruction. This project revisits those concepts from a software-engineering
perspective: Mend, an interactive platform where the effect of an algorithm and its
parameters can be seen and measured immediately, and experiments can be saved
and reproduced.

## 2. Tech Stack

| Layer | Choice | Why |
|---|---|---|
| Frontend | Vite + React + TypeScript | Lightweight SPA for a highly interactive application where SEO and server-side rendering offer little benefit |
| Backend | FastAPI (Python) | Typed request/response models, async support, auto-generated API docs, same language as the processing engine |
| Processing engine | NumPy, SciPy, OpenCV, scikit-image | Core numerical/image-processing libraries; NumPy/SciPy used directly for FFT & Wiener deconvolution (implemented from scratch), OpenCV/scikit-image for supporting ops (CLAHE, SSIM) |
| Database | PostgreSQL | Stores experiments and metadata in the same database locally and after deployment; run locally with Docker Compose |
| ORM | SQLAlchemy | Define tables as Python classes instead of raw SQL strings; keeps code portable across database backends |
| File storage | Local disk (MVP) → S3-compatible cloud storage (later) | Databases aren't efficient for large binary files; store file paths in DB, files on disk/cloud |
| Deployment | Render/Railway/Fly.io (backend) + Vercel/Netlify (frontend) | Free/cheap tiers, simple deploy for a portfolio project |
| Deferred | Redis + background workers (RQ/Celery) | Only needed once processing is heavy/async (parameter sweeps, pipelines) — explicitly a v2 decision, not an MVP requirement |

## 3. Architecture (request flow)

```
Browser (React)  --HTTP-->  FastAPI backend  --SQLAlchemy-->  PostgreSQL
                                   |
                                   +--> reads/writes image files on disk
                                   |
                                   +--> NumPy/SciPy/OpenCV processing functions
```

Browser never talks to the database directly — always Browser → Backend → Database.

## 4. Data Model

```
users
  id, email (unique), password_hash, email_verified, created_at

auth_tokens
  id, token_hash (unique), user_id (FK -> users.id), created_at, expires_at

email_verification_tokens
  id, token_hash (unique), user_id (FK -> users.id), created_at, expires_at

password_reset_tokens
  id, token_hash (unique), user_id (FK -> users.id), created_at, expires_at, used_at

images
  id, filename, storage_path, uploaded_at, width, height, channels,
  is_sample, source_attribution, user_id (nullable FK -> users.id)

experiments
  id, image_id (FK -> images.id), reference_image_id (nullable FK -> images.id),
  created_at, notes, user_id (nullable FK -> users.id)

experiment_steps
  id, experiment_id (FK -> experiments.id), order_index,
  algorithm_name, params (JSON), result_storage_path,
  psnr, ssim, mse, processing_time_ms
```

`user_id` on `images`/`experiments` is nullable: uploads/runs work fully
anonymously (the landing page's zero-click demo depends on this), and only
get attributed to an account when the requester is authenticated.

Note: `experiment_steps` is modeled as a list from day one, even though MVP
only ever writes one row per experiment. This means multi-step pipelines
(v2) require no schema migration — just inserting more rows and building the
chain-execution logic.

The reference is the clean source image in a synthetic degradation experiment,
or an optional clean reference uploaded by the user. It must have matching
dimensions and aligned content. Without a reference, PSNR, SSIM, and MSE are
null; they are never treated as objective quality scores for an arbitrary
uploaded image. Synthetic degradation must retain both the clean source and
the degraded input as image records: a degradation run returns the degraded
image ID and its clean reference ID for the later reconstruction experiment.

## 5. API Endpoints (MVP)

```
POST   /images                  # upload an image, returns image_id + metadata
GET    /images/:id               # fetch image metadata
GET    /images/samples           # list ready-to-use sample images and attribution

GET    /algorithms                # list algorithms, explanations, parameter schemas,
                                   # defaults, bounds, and per-parameter help text

POST   /experiments/run           # { image_id, algorithm, params,
                                   #   reference_image_id? }
                                   # runs ONE step and saves result + available metrics;
                                   # synthetic degradation also returns a new image_id
                                   # and reference_image_id for a follow-up run
GET    /experiments/:id           # fetch a saved experiment
GET    /experiments               # list the CALLER's saved experiments (paginated, requires auth)

POST   /auth/signup               # { email, password } -> { token, user }; sends a verification email
POST   /auth/login                # { email, password } -> { token, user }
POST   /auth/logout               # invalidates the caller's token
GET    /auth/me                   # the authenticated caller's user record
POST   /auth/verify-email          # { token } -> marks the account verified
POST   /auth/resend-verification   # requires auth; re-sends the verification email
POST   /auth/request-password-reset # { email } -> always the same response either way
POST   /auth/reset-password        # { token, new_password } -> invalidates existing sessions
```

## 6. MVP Scope (build in 1–2 weeks)

**In scope:**
- Upload an image or choose a ready-to-use sample; view it in the browser
- Apply one algorithm at a time with adjustable parameters, see result immediately
- Show a brief explanation of the selected algorithm and help text for each
  parameter, including the effect of changing its value
- Before/after comparison via draggable slider
- Algorithms:
  - Gaussian / median denoising
  - Unsharp masking (sharpening)
  - CLAHE (contrast enhancement)
  - FFT magnitude spectrum view (log-scaled, zero-frequency shifted to center)
  - Synthetic blur simulation (apply a known PSF to a clean image — used to
    generate reference-backed test cases for deconvolution)
  - Wiener deconvolution (implemented from the FFT formula directly, not a
    black-box library call)
- Metrics panel: histogram, FFT spectrum, dimensions and intensity statistics,
  processing time;
  PSNR, SSIM, and MSE only with a known clean reference image. Explain in the
  UI why these scores are unavailable otherwise.
- Save experiments (image + algorithm + params + result + metrics) to the database
- List and reload past experiments
- Ship a few ready-to-use samples (for example a resolution test pattern,
  microscopy image, and synthetic blur/noise case), with suitable licenses and
  attribution. An ultrasound sample is optional if one can be sourced appropriately.

**Explicitly deferred (documented here, not silently dropped):**
- Multi-step chained pipelines
- Parameter sweeps (grid of outputs across a parameter range)
- Authentication / multi-user support
- Async job queue (Redis + workers)
- Cloud object storage
- Interactive frequency-domain masks (low-pass, high-pass, selected frequencies)
- Additional algorithms (Richardson-Lucy deconvolution, bilateral filter,
  non-local means denoising)

## 7. Technical Depth Notes (for interview defense)

- **FFT view**: `np.fft.fft2` → `fftshift` → log-magnitude display. Log-scaling
  is needed because raw FFT magnitudes have enormous dynamic range; shifting
  moves the zero-frequency (DC) component to the center of the image for
  intuitive reading.
- **Wiener deconvolution**: implemented directly from the formula
  `F̂(f) = G(f)·H*(f) / (|H(f)|² + K)`, where H is the FFT of the known
  point-spread function, G is the FFT of the blurred/degraded image, and K is
  a noise-related regularization constant. K trades off noise amplification
  (K too small) against over-smoothed, under-sharpened results (K too large).
- **CLAHE vs. global histogram equalization**: CLAHE operates on local tiles
  with contrast-limited clipping, which avoids amplifying noise in flat
  regions the way global equalization can.
- **PSNR/MSE vs. SSIM**: MSE/PSNR are implemented from scratch (pixel-wise
  error); SSIM is used via scikit-image but should be explainable as
  measuring luminance, contrast, and structural similarity rather than raw
  pixel error — which is why two images can have similar MSE but very
  different perceptual quality (or vice versa).
- **Reference requirement**: PSNR, MSE, and SSIM compare a result to an aligned,
  known clean image. A baseline score for the degraded input and a result score
  can show whether a reconstruction helped within a controlled experiment.
  Histograms and FFT spectra describe images but do not prove improvement.

## 8. 14-Day Build Plan

| Days | Focus |
|---|---|
| 1 | Repo skeleton, FastAPI hello-world, Vite+React hello-world, Docker Compose PostgreSQL + SQLAlchemy models, upload endpoint (save file + DB row) |
| 2–3 | Processing engine: denoise, unsharp, CLAHE, FFT view as pure Python functions with unit tests on synthetic images |
| 4–5 | Blur simulation + Wiener deconvolution; verify recovery of a known-PSF blurred synthetic image |
| 6 | Reference-aware metrics module (PSNR/MSE/SSIM/timing); wire `/experiments/run` end-to-end |
| 7–8 | Frontend: upload/sample UI, algorithm selector driven by `/algorithms` schema, before/after slider |
| 9 | Frontend: histogram + FFT spectrum display, metrics panel, algorithm and parameter explanations |
| 10 | Save/list/reload experiments UI |
| 11 | Styling pass, error handling, loading states, edge cases |
| 12 | Tests for the DSP core |
| 13 | README with math explained, architecture diagram, screenshots/GIF |
| 14 | Deploy + buffer day — see [DEPLOY_CHECKLIST.md](DEPLOY_CHECKLIST.md) first |

## 9. Post-MVP Roadmap (ongoing, no deadline)

1. Multi-step pipelines (schema already supports it — build chain execution + builder UI)
2. Parameter sweeps (run one algorithm across a param range; good use case to
   introduce a background worker + progress polling)
3. Move local disk files to S3-compatible storage
4. ~~Authentication (per-user experiments)~~ — done 2026-09-23, see `progress.md`.
   Bearer-token accounts scope "Past experiments" per user; the core demo
   stays fully anonymous. Email verification and password reset (via Resend)
   also done, same date. Follow-up: real `alembic` migrations (see
   `DEPLOY_CHECKLIST.md`) — now two schema changes deep into manual
   `ALTER TABLE`s instead of one.
5. Redis + RQ/Celery for async processing once pipelines make single requests slow
6. Additional algorithms: Richardson-Lucy deconvolution (iterative vs. Wiener's
   closed-form), bilateral filtering, non-local means denoising
7. Interactive FFT masks for low-pass, high-pass, and selected-frequency experiments

## 10. Repo Structure

```
mend/
├── PLANNING.md              <- this file, at the repo root
├── README.md                 <- project story, screenshots, how to run
├── backend/
│   ├── app/
│   │   ├── main.py           <- FastAPI app entrypoint
│   │   ├── models.py         <- SQLAlchemy table definitions
│   │   ├── schemas.py        <- Pydantic request/response models
│   │   ├── database.py       <- DB connection/session setup
│   │   ├── sample_images/   <- sample manifest and attribution
│   │   ├── routers/          <- one file per group of endpoints
│   │   │   ├── images.py
│   │   │   ├── algorithms.py
│   │   │   └── experiments.py
│   │   └── processing/       <- the actual DSP/image-processing engine
│   │       ├── denoise.py
│   │       ├── sharpen.py
│   │       ├── clahe.py
│   │       ├── fft_view.py
│   │       ├── wiener.py
│   │       └── metrics.py
│   ├── tests/                <- unit tests for processing/ functions
│   ├── storage/               <- uploaded + generated images live here (gitignored)
│   ├── requirements.txt
├── compose.yaml              <- local PostgreSQL service
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── ImageUploader.tsx
│   │   │   ├── BeforeAfterSlider.tsx
│   │   │   ├── AlgorithmForm.tsx
│   │   │   ├── MetricsPanel.tsx
│   │   │   └── ExperimentList.tsx
│   │   ├── api/               <- functions that call the FastAPI backend
│   │   ├── types/              <- shared TypeScript types
│   │   └── App.tsx
│   ├── package.json
│   └── vite.config.ts
└── .gitignore
```

`PLANNING.md` goes at the **repo root**, alongside `README.md` — it's the
internal design doc; the README is the public-facing pitch (interviewers may
read both).
