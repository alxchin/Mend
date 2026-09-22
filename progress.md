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
- Processing engine has denoising only (see below) — still need sharpen (unsharp mask), CLAHE, FFT view, blur simulation, Wiener deconvolution, metrics (PSNR/SSIM/MSE).
- No `/experiments` or `/algorithms` routers yet.
- Browser-rendered UI never visually verified (no browser tool available in this environment) — only build + CORS/fetch logic verified.

### Next step (proposed)
Continue `app/processing/` per PLANNING.md Day 2-3: unsharp masking next (similar shape to denoise — pure NumPy/SciPy function + unit test), then CLAHE (via scikit-image, need to add it to requirements) and the FFT magnitude view.

Docker Postgres wiring remains open whenever the user installs Docker Desktop.

## Log

- **2026-09-22**: Frontend↔backend health-check wiring committed (`58b7c8e`) and pushed. Created this progress.md.
- **2026-09-22**: Added `app/processing/denoise.py` — `gaussian_denoise()` and `median_denoise()`, pure NumPy/SciPy functions operating on grayscale or color uint8 arrays, channel-safe (never blur/median across color channels). Added `numpy==2.5.3`, `scipy==1.18.1`, `pytest==9.1.1` to `requirements.txt` (all have prebuilt Python 3.14 Windows wheels). Wrote `tests/test_denoise.py` — 7 tests covering noise reduction (MSE improvement on synthetic Gaussian and salt-and-pepper noise), shape/dtype preservation, param validation, and color-image handling. All passing. First test draft had a bug: a synthetic image with a pure-0 background clipped Gaussian noise asymmetrically (can't go below 0), biasing the noisy image's mean upward and making the "denoised MSE improves" assertion fail; fixed by using a mid-gray background (60/180 instead of 0/200) so noise isn't clipped.
