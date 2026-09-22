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
