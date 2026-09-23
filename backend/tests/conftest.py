import numpy as np
import pytest
from fastapi.testclient import TestClient
from PIL import Image as PILImage
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

import app.email as email_module
from app.config import settings
from app.database import Base, get_db
from app.limiter import limiter
from app.main import app


@pytest.fixture(autouse=True)
def _never_use_real_object_storage(monkeypatch):
    """backend/.env may hold real S3 credentials for local dev; without this,
    any test that stores an image would write to the real bucket. Tests that
    want S3 behavior opt in explicitly with a fake client (see test_storage.py)."""
    monkeypatch.setattr(settings, "s3_bucket", "")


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

    # The rate limiter's storage is a module-level singleton shared across
    # the whole test session (all TestClient requests share one fake IP) --
    # reset it per test so one test's requests never count against another's
    # limit.
    limiter.reset()

    monkeypatch.setattr(settings, "storage_dir", str(tmp_path))

    # Never let a test hit the real Resend API, even if a real
    # RESEND_API_KEY is configured in .env for local dev -- capture
    # outgoing emails instead so tests can assert on recipient/subject/body.
    sent_emails: list[dict[str, str]] = []

    def fake_send_email(to: str, subject: str, html: str) -> None:
        sent_emails.append({"to": to, "subject": subject, "html": html})

    monkeypatch.setattr(email_module, "send_email", fake_send_email)

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    test_client = TestClient(app)
    test_client.SessionLocal = TestingSessionLocal
    test_client.sent_emails = sent_emails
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
