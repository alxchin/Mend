from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware

from app import models  # noqa: F401 (registers tables on Base.metadata)
from app.config import settings
from app.database import SessionLocal
from app.limiter import limiter
from app.routers import algorithms, auth, experiments, images
from app.seed import seed_sample_images


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    # Schema is managed by Alembic migrations (see backend/alembic/) --
    # run `alembic upgrade head` before starting the server, not create_all.
    db = SessionLocal()
    try:
        seed_sample_images(db)
    finally:
        db.close()
    yield


app = FastAPI(title="Mend API", lifespan=lifespan)

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip() for o in settings.allowed_origins.split(",") if o.strip()],
    allow_methods=["*"],
    allow_headers=["*"],
)
app.add_middleware(SlowAPIMiddleware)

app.include_router(images.router)
app.include_router(algorithms.router)
app.include_router(experiments.router)
app.include_router(auth.router)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
