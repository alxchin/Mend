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
  loss.

## Frontend

- [ ] `VITE_API_URL` must point at the deployed backend URL, set via the
  frontend hosting platform's environment variable config, not hardcoded.

## Infra

- [ ] If Postgres runs via `compose.yaml` in production (rather than a
  managed DB), override `POSTGRES_PASSWORD` via a real `.env` on that host
  — never rely on the `mend`/`mend` local-dev default.
