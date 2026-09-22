# Mend — Progress Log

Living doc tracking where the project stands. Updated as work lands so any session (or person) can pick up context fast. See [PLANNING.md](PLANNING.md) for the full design/roadmap this is tracked against.

## Status: Day 1 complete, starting processing engine (Day 2-3)

### Done
- **Repo scaffold**: renamed to Mend, `.gitignore` covers Python/Node/env/storage artifacts, `.claude/settings.json` disables commit/PR attribution.
- **Frontend** (`frontend/`): Vite + React + TypeScript. `src/api/client.ts` + `src/api/health.ts` for typed fetch calls. `App.tsx` shows a live backend connectivity indicator (checking/connected/unreachable) via `GET /health`. Builds clean (`tsc -b && vite build`).
- **Backend** (`backend/`): FastAPI skeleton.
  - `app/config.py` — pydantic-settings, reads `.env` (`DATABASE_URL`, `STORAGE_DIR`).
  - `app/database.py` — SQLAlchemy engine/session/Base.
  - `app/models.py` — `Image`, `Experiment`, `ExperimentStep` per PLANNING.md data model.
  - `app/schemas.py` — `ImageOut`.
  - `app/routers/images.py` — `POST /images` (upload + Pillow dimension read), `GET /images/samples`, `GET /images/{id}`.
  - `app/main.py` — CORS for `http://localhost:5173`, `/health`.
  - Verified: models create valid tables against in-memory SQLite; live uvicorn responds to `/health`; CORS headers confirmed correct via curl with `Origin: http://localhost:5173`.
  - `requirements.txt` pinned to versions with prebuilt wheels for Python 3.14 on Windows (psycopg v3 not psycopg2, Pillow 12.3.0).
- **Infra**: `compose.yaml` for local Postgres 17-alpine (placeholder dev creds `mend`/`mend`). **Untested — Docker not installed on this machine yet.**
- **Security audit**: done before first push — no real secrets tracked, only placeholder localhost dev creds. `.env`/`.env.*` gitignored, `.env.example` files committed.
- **Git history**: stripped `Co-Authored-By: Claude` from early commits via filter-branch + force-push; attribution now disabled going forward.

### Not yet done
- Postgres isn't actually running anywhere (needs Docker Desktop installed by user). Upload endpoint writes files but DB persistence against a real Postgres instance is unverified.
- No `alembic` migrations yet — currently would rely on `create_all` at startup, not yet wired.
- Processing engine has denoising, sharpening, CLAHE, and the FFT view (see below) — still need blur simulation, Wiener deconvolution, metrics (PSNR/SSIM/MSE).
- No `/experiments` or `/algorithms` routers yet.
- Browser-rendered UI never visually verified (no browser tool available in this environment) — only build + CORS/fetch logic verified.

### Next step (proposed)
Day 2-3 processing modules are done. Move into Day 4-5 per PLANNING.md: synthetic blur simulation (apply a known PSF to a clean image, returning both the degraded image and its clean reference), then Wiener deconvolution implemented from the FFT formula (`F̂(f) = G(f)·H*(f) / (|H(f)|² + K)`) and verified against that known-PSF test case.

Docker Postgres wiring remains open whenever the user installs Docker Desktop.

## Log

- **2026-09-22**: Frontend↔backend health-check wiring committed (`58b7c8e`) and pushed. Created this progress.md.
- **2026-09-22**: Added `app/processing/denoise.py` — `gaussian_denoise()` and `median_denoise()`, pure NumPy/SciPy functions operating on grayscale or color uint8 arrays, channel-safe (never blur/median across color channels). Added `numpy==2.5.3`, `scipy==1.18.1`, `pytest==9.1.1` to `requirements.txt` (all have prebuilt Python 3.14 Windows wheels). Wrote `tests/test_denoise.py` — 7 tests covering noise reduction (MSE improvement on synthetic Gaussian and salt-and-pepper noise), shape/dtype preservation, param validation, and color-image handling. All passing. First test draft had a bug: a synthetic image with a pure-0 background clipped Gaussian noise asymmetrically (can't go below 0), biasing the noisy image's mean upward and making the "denoised MSE improves" assertion fail; fixed by using a mid-gray background (60/180 instead of 0/200) so noise isn't clipped.
- **2026-09-22**: Added `app/processing/sharpen.py` — `unsharp_mask()`, same shape as `denoise.py` (channel-safe Gaussian blur via `scipy.ndimage`, float64 working precision, dtype/range restored on output). Formula: `original + amount * (original - blurred)`. Wrote `tests/test_sharpen.py` — 6 tests covering edge-contrast increase (max gradient across a pre-blurred step edge), shape/dtype preservation, param validation (sigma/amount must be positive), output clipping under a large amount (checks for overshoot/ringing instead of wraparound), and color-image handling. All 13 backend tests pass (`.venv/Scripts/python.exe -m pytest`).
- **2026-09-22**: Added `app/processing/clahe.py` — `clahe()`, thin wrapper around `skimage.exposure.equalize_adapthist` (handles grayscale and color automatically — color images are equalized on the V/value channel only, so hue/saturation are preserved). Unlike the Gaussian-filter-based modules, `equalize_adapthist` always returns float64 in `[0, 1]`, so `_restore_dtype` here also rescales back to the original integer range rather than just clipping. Added `scikit-image==0.26.0` to `requirements.txt` (prebuilt cp314 win_amd64 wheel, installed clean into `.venv`). Wrote `tests/test_clahe.py` — 5 tests covering contrast increase (std comparison on a synthetic low-contrast/hazy image), shape/dtype preservation, param validation (`clip_limit` in `(0, 1]`, `kernel_size >= 1`), and color-image handling. Full backend suite now 18 tests, all passing; re-verified `app.main` still imports cleanly after the new dependency.
- **2026-09-22**: Added `app/processing/fft_view.py` — `fft_magnitude_spectrum()`, pure NumPy (`fft2` → `fftshift` → `log1p` magnitude → normalize to uint8 `[0, 255]`), no new dependency. Color images are converted to grayscale first via ITU-R BT.601 luminance weights before the transform, since a spectrum is one 2D property of spatial structure rather than something meaningful per color channel — output is always single-channel regardless of input shape. Wrote `tests/test_fft_view.py` — 5 tests: DC component lands exactly at the shifted center on a flat image, a synthetic horizontal sine wave produces a detectable peak at its known frequency offset (compared against an off-peak neighboring frequency, not against DC, since DC dominates raw magnitude for any nonzero-mean image), shape/dtype, color handling, and rejection of non-2D/3D input. Full backend suite now 23 tests, all passing; re-verified `app.main` still imports cleanly.
