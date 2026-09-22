def test_get_image_file_returns_png_bytes(client, clean_image_id):
    response = client.get(f"/images/{clean_image_id}/file")
    assert response.status_code == 200
    assert response.headers["content-type"] == "image/png"
    assert response.content[:8] == b"\x89PNG\r\n\x1a\n"


def test_get_image_file_not_found(client):
    response = client.get("/images/999999/file")
    assert response.status_code == 404
