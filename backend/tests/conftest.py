import numpy as np
import pytest
from fastapi.testclient import TestClient
from PIL import Image as PILImage
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.config import settings
from app.database import Base, get_db
from app.main import app


@pytest.fixture
def client(tmp_path, monkeypatch):
    """A TestClient wired to a fresh in-memory SQLite DB (shared across
    connections via StaticPool, since the default sqlite3 in-memory DB is
    per-connection) and a scratch storage_dir, so API tests never touch the
    real Postgres config or the real storage/ directory."""
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    TestingSessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
    Base.metadata.create_all(engine)

    monkeypatch.setattr(settings, "storage_dir", str(tmp_path))

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    test_client = TestClient(app)
    test_client.SessionLocal = TestingSessionLocal
    yield test_client
    app.dependency_overrides.clear()


def _upload_png(client: TestClient, tmp_path, array: np.ndarray, filename: str) -> int:
    path = tmp_path / filename
    PILImage.fromarray(array).save(path)
    with path.open("rb") as f:
        response = client.post("/images", files={"file": (filename, f, "image/png")})
    assert response.status_code == 200, response.text
    return response.json()["id"]


@pytest.fixture
def clean_image_id(client, tmp_path) -> int:
    array = np.full((32, 32), 100, dtype=np.uint8)
    array[8:24, 8:24] = 200
    return _upload_png(client, tmp_path, array, "clean.png")
