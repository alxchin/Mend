from app.algorithms import ALGORITHMS


def test_list_algorithms_returns_all_registered(client):
    response = client.get("/algorithms")
    assert response.status_code == 200

    body = response.json()
    assert {entry["name"] for entry in body} == set(ALGORITHMS.keys())

    gaussian = next(entry for entry in body if entry["name"] == "gaussian_denoise")
    assert gaussian["params"][0]["name"] == "sigma"
    assert gaussian["params"][0]["default"] == 1.0
    assert "help" in gaussian["params"][0]


def test_fft_view_has_no_params(client):
    response = client.get("/algorithms")
    fft = next(entry for entry in response.json() if entry["name"] == "fft_view")
    assert fft["params"] == []
