from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.config import settings
from app.database import Base
from app.models import Image
from app.seed import SAMPLE_SPECS, seed_sample_images


def _fresh_session():
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    return sessionmaker(bind=engine, autoflush=False, autocommit=False)()


def test_seed_sample_images_inserts_expected_rows(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "storage_dir", str(tmp_path))
    db = _fresh_session()

    seed_sample_images(db)

    samples = db.query(Image).filter(Image.is_sample.is_(True)).all()
    assert len(samples) == len(SAMPLE_SPECS)
    for image in samples:
        assert image.source_attribution
        assert Path(image.storage_path).exists()
        assert image.width > 0
        assert image.height > 0


def test_seed_sample_images_is_idempotent(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "storage_dir", str(tmp_path))
    db = _fresh_session()

    seed_sample_images(db)
    seed_sample_images(db)

    samples = db.query(Image).filter(Image.is_sample.is_(True)).all()
    assert len(samples) == len(SAMPLE_SPECS)
