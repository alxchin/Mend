# Pre-Deploy Checklist

Things to verify or fix before deploying Mend to a live server (Day 14 in
PLANNING.md's build plan). Add to this list as new deploy-blocking items are
found during development, rather than letting them get lost in progress.md's
log — this file is what actually gets checked right before deploying.

## Backend

- [ ] **CORS is hardcoded to localhost.** `backend/app/main.py` sets
  `allow_origins=["http://localhost:5173"]` on `CORSMiddleware`. Once the
  frontend has a real deployed domain (Vercel/Netlify per PLANNING.md), the
  backend must allow that origin too, or every request from the live
  frontend will be blocked by the browser. Make it configurable (e.g. an
  `ALLOWED_ORIGINS` env var, comma-separated, parsed in `app/config.py`) and
  set it on the hosting platform to the real frontend URL.
- [ ] **`DATABASE_URL` must be a real secret on the host, not a committed
  file.** Confirm the deployment platform (Render/Railway/Fly.io) injects
  `DATABASE_URL` via its own environment/secrets manager. Never commit a
  `.env` with real production credentials — `.env`/`.env.*` are gitignored
  repo-wide for exactly this reason.
- [ ] Confirm `alembic` (or equivalent) is in place before the first deploy
  if the schema might change after go-live — `create_all` (current approach)
  is fine for a fresh DB but not for migrating an existing one without data
  loss. The 2026-09-23 accounts feature already hit this in dev (needed a
  hand-written `ALTER TABLE` against the live Postgres) — see `progress.md`.
  Set up Alembic before the next schema change, not after another one-off.
- [ ] **`RESEND_API_KEY` must be a real secret on the host, not a committed
  file** — same rule as `DATABASE_URL` above. Without it, `backend/app/email.py`
  silently only logs instead of sending verification/reset emails (fine for
  dev, not for a real deploy). Also swap `EMAIL_FROM` from Resend's shared
  `onboarding@resend.dev` test sender to a verified sender on a real domain
  before go-live — the test sender is for development, not production
  delivery to arbitrary recipients.

## Frontend

- [ ] `VITE_API_URL` must point at the deployed backend URL, set via the
  frontend hosting platform's environment variable config, not hardcoded.

## Infra

- [ ] If Postgres runs via `compose.yaml` in production (rather than a
  managed DB), override `POSTGRES_PASSWORD` via a real `.env` on that host
  — never rely on the `mend`/`mend` local-dev default.
- [ ] **Uploaded/generated images are on local disk (`backend/storage/`), and
  most PaaS hosts (Render/Railway/Fly.io) run the backend on an ephemeral
  filesystem** — a redeploy or restart wipes that directory, silently
  deleting every image while the DB rows that reference them survive,
  leaving broken links. This is already PLANNING.md's planned MVP→later
  tradeoff (local disk now, S3-compatible storage later), not an oversight —
  but it must actually be addressed (S3-compatible storage, or a host's
  persistent-volume feature if it offers one and the backend runs as a
  single instance) before deploying, not discovered after images start
  disappearing.
