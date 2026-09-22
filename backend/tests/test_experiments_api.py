def test_run_gaussian_denoise_creates_experiment_and_step(client, clean_image_id):
    response = client.post(
        "/experiments/run",
        json={"image_id": clean_image_id, "algorithm": "gaussian_denoise", "params": {"sigma": 1.5}},
    )
    assert response.status_code == 200, response.text

    body = response.json()
    step = body["experiment"]["steps"][0]
    assert step["algorithm_name"] == "gaussian_denoise"
    assert step["params"] == {"sigma": 1.5}
    assert step["psnr"] is None  # no reference_image_id given
    assert step["processing_time_ms"] > 0
    assert body["generated_image_id"] is None


def test_run_fills_in_defaults_for_missing_params(client, clean_image_id):
    response = client.post(
        "/experiments/run",
        json={"image_id": clean_image_id, "algorithm": "unsharp_mask", "params": {}},
    )
    assert response.status_code == 200, response.text
    assert response.json()["experiment"]["steps"][0]["params"] == {"sigma": 1.0, "amount": 1.0}


def test_run_with_reference_computes_metrics(client, clean_image_id):
    response = client.post(
        "/experiments/run",
        json={
            "image_id": clean_image_id,
            "algorithm": "clahe",
            "params": {},
            "reference_image_id": clean_image_id,
        },
    )
    assert response.status_code == 200, response.text
    step = response.json()["experiment"]["steps"][0]
    assert step["mse"] is not None
    assert step["ssim"] is not None
    assert step["psnr"] is not None


def test_run_unknown_algorithm_returns_400(client, clean_image_id):
    response = client.post(
        "/experiments/run", json={"image_id": clean_image_id, "algorithm": "not_a_real_algorithm"}
    )
    assert response.status_code == 400


def test_run_missing_image_returns_404(client):
    response = client.post(
        "/experiments/run", json={"image_id": 999999, "algorithm": "gaussian_denoise"}
    )
    assert response.status_code == 404


def test_run_missing_reference_image_returns_404(client, clean_image_id):
    response = client.post(
        "/experiments/run",
        json={"image_id": clean_image_id, "algorithm": "gaussian_denoise", "reference_image_id": 999999},
    )
    assert response.status_code == 404


def test_run_rejects_unknown_param(client, clean_image_id):
    response = client.post(
        "/experiments/run",
        json={"image_id": clean_image_id, "algorithm": "gaussian_denoise", "params": {"not_a_param": 1}},
    )
    assert response.status_code == 400


def test_run_rejects_invalid_param_value(client, clean_image_id):
    # size=4 is even; median_denoise requires an odd size.
    response = client.post(
        "/experiments/run",
        json={"image_id": clean_image_id, "algorithm": "median_denoise", "params": {"size": 4}},
    )
    assert response.status_code == 400


def test_simulate_blur_creates_new_image_and_reference(client, clean_image_id):
    response = client.post(
        "/experiments/run",
        json={"image_id": clean_image_id, "algorithm": "simulate_blur", "params": {"sigma": 2.0, "psf_size": 9}},
    )
    assert response.status_code == 200, response.text

    body = response.json()
    assert body["generated_reference_image_id"] == clean_image_id
    generated_id = body["generated_image_id"]
    assert generated_id is not None
    assert generated_id != clean_image_id

    image_response = client.get(f"/images/{generated_id}")
    assert image_response.status_code == 200
    assert image_response.json()["width"] == 32


def test_wiener_deconvolve_round_trip_computes_metrics(client, clean_image_id):
    blur_response = client.post(
        "/experiments/run",
        json={"image_id": clean_image_id, "algorithm": "simulate_blur", "params": {"sigma": 2.0, "psf_size": 9}},
    )
    blur_body = blur_response.json()
    degraded_id = blur_body["generated_image_id"]
    reference_id = blur_body["generated_reference_image_id"]

    recover_response = client.post(
        "/experiments/run",
        json={
            "image_id": degraded_id,
            "algorithm": "wiener_deconvolve",
            "params": {"sigma": 2.0, "psf_size": 9, "k": 0.001},
            "reference_image_id": reference_id,
        },
    )
    assert recover_response.status_code == 200, recover_response.text
    step = recover_response.json()["experiment"]["steps"][0]
    assert step["mse"] is not None
    assert step["ssim"] is not None


def test_get_experiment_by_id(client, clean_image_id):
    run_response = client.post(
        "/experiments/run", json={"image_id": clean_image_id, "algorithm": "gaussian_denoise"}
    )
    experiment_id = run_response.json()["experiment"]["id"]

    get_response = client.get(f"/experiments/{experiment_id}")
    assert get_response.status_code == 200
    assert get_response.json()["id"] == experiment_id


def test_get_experiment_not_found(client):
    response = client.get("/experiments/999999")
    assert response.status_code == 404


def test_list_experiments_paginated(client, clean_image_id):
    for _ in range(3):
        client.post("/experiments/run", json={"image_id": clean_image_id, "algorithm": "gaussian_denoise"})

    first_page = client.get("/experiments", params={"limit": 2, "offset": 0})
    second_page = client.get("/experiments", params={"limit": 2, "offset": 2})

    assert len(first_page.json()) == 2
    assert len(second_page.json()) == 1


def test_get_experiment_result_file_returns_png_bytes(client, clean_image_id):
    run_response = client.post(
        "/experiments/run", json={"image_id": clean_image_id, "algorithm": "gaussian_denoise"}
    )
    experiment_id = run_response.json()["experiment"]["id"]

    response = client.get(f"/experiments/{experiment_id}/result")
    assert response.status_code == 200
    assert response.headers["content-type"] == "image/png"
    assert response.content[:8] == b"\x89PNG\r\n\x1a\n"


def test_get_experiment_result_file_not_found(client):
    response = client.get("/experiments/999999/result")
    assert response.status_code == 404
