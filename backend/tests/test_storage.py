import io

import numpy as np
import pytest
from botocore.exceptions import ClientError
from PIL import Image as PILImage

from app import storage
from app.config import settings


class FakeS3:
    def __init__(self):
        self.objects: dict[str, bytes] = {}

    def put_object(self, Bucket, Key, Body):
        assert Bucket == "test-bucket"
        self.objects[Key] = Body

    def get_object(self, Bucket, Key):
        assert Bucket == "test-bucket"
        if Key not in self.objects:
            raise ClientError({"Error": {"Code": "NoSuchKey"}}, "GetObject")
        return {"Body": io.BytesIO(self.objects[Key])}


@pytest.fixture
def s3(monkeypatch):
    fake = FakeS3()
    monkeypatch.setattr(settings, "s3_bucket", "test-bucket")
    monkeypatch.setattr(storage, "_s3_client", lambda: fake)
    return fake


def test_save_and_load_roundtrip_in_s3_mode(s3, tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "storage_dir", str(tmp_path))
    location = storage.save_bytes(b"hello", suffix=".png")
    assert location in s3.objects
    assert storage.load_bytes(location) == b"hello"
    assert list(tmp_path.iterdir()) == []


def test_load_missing_key_raises_file_not_found(s3):
    with pytest.raises(FileNotFoundError):
        storage.load_bytes("does-not-exist.png")


def test_missing_key_with_empty_error_code_still_maps_to_file_not_found(monkeypatch):
    class EmptyCodeS3:
        def get_object(self, Bucket, Key):
            raise ClientError(
                {"Error": {"Code": "", "Message": ""}, "ResponseMetadata": {"HTTPStatusCode": 404}},
                "GetObject",
            )

    monkeypatch.setattr(settings, "s3_bucket", "test-bucket")
    monkeypatch.setattr(storage, "_s3_client", lambda: EmptyCodeS3())
    with pytest.raises(FileNotFoundError):
        storage.load_bytes("missing.png")


def test_legacy_local_path_still_readable_in_s3_mode(s3, tmp_path):
    legacy = tmp_path / "old.png"
    legacy.write_bytes(b"legacy")
    assert storage.load_bytes(str(legacy)) == b"legacy"


def test_full_upload_run_fetch_flow_in_s3_mode(client, s3, tmp_path):
    buffer = io.BytesIO()
    PILImage.fromarray(np.full((16, 16), 90, dtype=np.uint8)).save(buffer, format="PNG")

    upload = client.post("/images", files={"file": ("a.png", buffer.getvalue(), "image/png")})
    assert upload.status_code == 200, upload.text
    image_id = upload.json()["id"]

    file_response = client.get(f"/images/{image_id}/file")
    assert file_response.status_code == 200
    assert file_response.headers["content-type"] == "image/png"
    assert file_response.content == buffer.getvalue()

    run = client.post("/experiments/run", json={"image_id": image_id, "algorithm": "gaussian_denoise"})
    assert run.status_code == 200, run.text
    experiment_id = run.json()["experiment"]["id"]

    result = client.get(f"/experiments/{experiment_id}/result")
    assert result.status_code == 200
    assert result.content[:8] == b"\x89PNG\r\n\x1a\n"

    # Everything went to the fake bucket, nothing to local disk.
    assert len(s3.objects) == 2
    assert list(tmp_path.iterdir()) == []


def test_missing_object_returns_404_not_500(client, s3, clean_image_id):
    s3.objects.clear()
    response = client.get(f"/images/{clean_image_id}/file")
    assert response.status_code == 404
