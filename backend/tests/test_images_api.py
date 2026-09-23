def test_get_image_file_returns_png_bytes(client, clean_image_id):
    response = client.get(f"/images/{clean_image_id}/file")
    assert response.status_code == 200
    assert response.headers["content-type"] == "image/png"
    assert response.content[:8] == b"\x89PNG\r\n\x1a\n"


def test_get_image_file_not_found(client):
    response = client.get("/images/999999/file")
    assert response.status_code == 404


def test_upload_rejects_non_image_file(client, tmp_path):
    response = client.post(
        "/images", files={"file": ("not_an_image.png", b"this is definitely not a PNG", "image/png")}
    )
    assert response.status_code == 400
    assert "not a valid image" in response.json()["detail"]

    # No orphaned file should remain on disk after a rejected upload.
    assert list(tmp_path.iterdir()) == []


def test_upload_rejects_file_over_size_cap(client, monkeypatch):
    import app.routers.images as images_module

    monkeypatch.setattr(images_module, "MAX_UPLOAD_BYTES", 10)
    response = client.post(
        "/images", files={"file": ("big.png", b"x" * 11, "image/png")}
    )
    assert response.status_code == 413
    assert "too large" in response.json()["detail"].lower()


def test_upload_anonymous_stamps_no_owner(client, clean_image_id):
    from app.models import Image

    db = client.SessionLocal()
    try:
        image = db.get(Image, clean_image_id)
        assert image.user_id is None
    finally:
        db.close()


def test_upload_authenticated_stamps_owner(client, tmp_path):
    import numpy as np
    from PIL import Image as PILImage

    from app.models import Image

    signup = client.post("/auth/signup", json={"email": "uploader@example.com", "password": "hunter22"})
    user_id = signup.json()["user"]["id"]
    headers = {"Authorization": f"Bearer {signup.json()['token']}"}

    array = np.full((32, 32), 100, dtype="uint8")
    path = tmp_path / "owned.png"
    PILImage.fromarray(array).save(path)
    with path.open("rb") as f:
        response = client.post(
            "/images", files={"file": ("owned.png", f, "image/png")}, headers=headers
        )
    image_id = response.json()["id"]

    db = client.SessionLocal()
    try:
        image = db.get(Image, image_id)
        assert image.user_id == user_id
    finally:
        db.close()
