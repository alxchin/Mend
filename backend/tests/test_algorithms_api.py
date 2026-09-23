from app.algorithms import ALGORITHMS


def test_list_algorithms_returns_all_registered(client):
    response = client.get("/algorithms")
    assert response.status_code == 200

    body = response.json()
    assert {entry["name"] for entry in body} == set(ALGORITHMS.keys())

    median = next(entry for entry in body if entry["name"] == "median_denoise")
    assert median["params"][0]["name"] == "size"
    assert median["params"][0]["default"] == 3
    assert "help" in median["params"][0]

    assert "gaussian_denoise" not in {entry["name"] for entry in body}


def test_fft_view_has_no_params(client):
    response = client.get("/algorithms")
    fft = next(entry for entry in response.json() if entry["name"] == "fft_view")
    assert fft["params"] == []


def test_odd_only_int_params_have_step_two(client):
    # median_denoise.size and the psf_size params must stay odd; step=2 (with
    # an odd min) is what lets the UI slider only ever offer valid values.
    response = client.get("/algorithms")
    body = {entry["name"]: entry for entry in response.json()}

    median_size = next(p for p in body["median_denoise"]["params"] if p["name"] == "size")
    assert median_size["step"] == 2
    assert median_size["min"] % 2 == 1

    for algo in ("simulate_blur", "wiener_deconvolve"):
        psf_size = next(p for p in body[algo]["params"] if p["name"] == "psf_size")
        assert psf_size["step"] == 2
        assert psf_size["min"] % 2 == 1


def test_regular_float_params_default_to_step_one(client):
    response = client.get("/algorithms")
    unsharp = next(entry for entry in response.json() if entry["name"] == "unsharp_mask")
    assert unsharp["params"][0]["step"] == 1
