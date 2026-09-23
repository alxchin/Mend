from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app import models  # noqa: F401 (registers tables on Base.metadata)
from app.database import Base, SessionLocal, engine
from app.routers import algorithms, auth, experiments, images
from app.seed import seed_sample_images


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    Base.metadata.create_all(engine)
    db = SessionLocal()
    try:
        seed_sample_images(db)
    finally:
        db.close()
    yield


app = FastAPI(title="Mend API", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(images.router)
app.include_router(algorithms.router)
app.include_router(experiments.router)
app.include_router(auth.router)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
