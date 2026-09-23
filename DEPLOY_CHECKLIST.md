# Pre-Deploy Checklist

Things to verify or fix before deploying Mend to a live server (Day 14 in
PLANNING.md's build plan). Add to this list as new deploy-blocking items are
found during development, rather than letting them get lost in progress.md's
log — this file is what actually gets checked right before deploying.

**The actual #1 blocker right now: no hosting is configured yet.** No
Dockerfile/Procfile/render.yaml/fly.toml exists for the backend. Frontend
is Vercel (account already connected); backend host (Render/Railway/Fly.io
per PLANNING.md) still needs to be picked before anything below matters —
`ALLOWED_ORIGINS`, `DATABASE_URL`, `RESEND_API_KEY`, and the storage
question all depend on which host and what config format it wants.

## Backend

- [x] ~~CORS is hardcoded to localhost.~~ Fixed 2026-09-23:
  `backend/app/main.py` now reads `ALLOWED_ORIGINS` (comma-separated) via
  `app/config.py` instead of a hardcoded list.
  - [ ] **Still need to:** set `ALLOWED_ORIGINS=https://your-real-frontend-domain.com`
    as a real env var on the backend host once the frontend domain exists —
    the code defaults to `http://localhost:5173` if unset, which would
    block the live frontend exactly like the old hardcoded value did.
- [ ] **`DATABASE_URL` must be a real secret on the host, not a committed
  file.** Confirm the deployment platform (Render/Railway/Fly.io) injects
  `DATABASE_URL` via its own environment/secrets manager. Never commit a
  `.env` with real production credentials — `.env`/`.env.*` are gitignored
  repo-wide for exactly this reason.
- [x] ~~Confirm `alembic` (or equivalent) is in place~~ Done 2026-09-23:
  `backend/alembic/` is wired up (`env.py` reads `DATABASE_URL` from
  `app.config.settings`, autogenerates against `Base.metadata`). The live
  dev DB was stamped at a baseline revision matching its already-correct
  schema (`alembic stamp head`, not `upgrade`, since the tables already
  existed). `main.py`'s old `Base.metadata.create_all(engine)` was removed
  — **run `alembic upgrade head` before starting the server on any new
  environment**, including the first deploy of the production DB.
- [ ] **`RESEND_API_KEY` must be a real secret on the host, not a committed
  file** — same rule as `DATABASE_URL` above. Without it, `backend/app/email.py`
  silently only logs instead of sending verification/reset emails (fine for
  dev, not for a real deploy). Also swap `EMAIL_FROM` from Resend's shared
  `onboarding@resend.dev` test sender to a verified sender on a real domain
  before go-live — the test sender is for development, not production
  delivery to arbitrary recipients.
- [x] **Rate limiting added 2026-09-23** (`slowapi`, `backend/app/limiter.py`):
  5/minute on `/auth/login`, `/auth/signup`, `/auth/request-password-reset`;
  20/minute on `/experiments/run`. No host config needed — in-process,
  works as-is once deployed. Note: the limiter's default in-memory storage
  is per-process — if the backend ever runs multiple instances/workers
  behind a load balancer, each instance rate-limits independently (a client
  could get up to N × instance-count requests through). Fine for a single
  instance; revisit with a shared Redis backend if you ever scale out.
- [x] **Upload size cap added 2026-09-23**: `POST /images` rejects files
  over 20 MB (413) instead of reading an unbounded body into memory.
- [x] **`GET /experiments?limit=` capped at 100 added 2026-09-23**,
  regardless of what a client requests.
- [x] **Signup no longer leaks whether an email is already registered,
  added 2026-09-23**: `POST /auth/signup` with a duplicate email now
  returns the same 200 status and response shape as a real signup (`token`/
  `user` both `null` instead of a distinct "already exists" error), and
  emails the real account owner instead. Not airtight — a successful new
  signup still returns a real token immediately (by design, for instant
  login), so `token: null` vs. a real token is still technically
  distinguishable by a determined attacker inspecting response shape rather
  than status text. True enumeration-proofing would mean never auto-logging
  in after signup, which wasn't worth the UX cost here — see `auth.py`.
- [ ] **Decide: open signup or invite-only?** Nothing currently stops a
  stranger who finds the URL from creating an account. If this should stay
  personal-use-only, gate `POST /auth/signup` with an allowlist
  (`ALLOWED_SIGNUP_EMAILS` env var, comma-separated, empty = unrestricted).
  Not implemented — this is a product decision, not a bug.

## Frontend

- [ ] `VITE_API_URL` must point at the deployed backend URL, set via the
  frontend hosting platform's environment variable config, not hardcoded.

## Infra

- [ ] If Postgres runs via `compose.yaml` in production (rather than a
  managed DB), override `POSTGRES_PASSWORD` via a real `.env` on that host
  — never rely on the `mend`/`mend` local-dev default.
- [x] ~~Uploaded/generated images are on local disk~~ Code done 2026-09-23:
  `backend/app/storage.py` stores images in any S3-compatible bucket when
  `S3_BUCKET` is set (Supabase Storage chosen — no card needed), falling
  back to local disk when blank (dev). Free hosts wipe local disk on every
  deploy, restart, and idle spin-down, so production **must** have all
  five `S3_*` vars set on the host or images will silently vanish.
  - [ ] **Still need to:** create the private `mend-images` bucket + S3
    access keys in Supabase, and set `S3_ENDPOINT_URL`, `S3_REGION`,
    `S3_ACCESS_KEY_ID`, `S3_SECRET_ACCESS_KEY`, `S3_BUCKET` on Render.
  - Note: Supabase free projects pause after ~1 week of inactivity;
    images are unavailable until un-paused from the dashboard.
