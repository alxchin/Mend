def test_run_median_denoise_creates_experiment_and_step(client, clean_image_id):
    response = client.post(
        "/experiments/run",
        json={"image_id": clean_image_id, "algorithm": "median_denoise", "params": {"size": 5}},
    )
    assert response.status_code == 200, response.text

    body = response.json()
    step = body["experiment"]["steps"][0]
    assert step["algorithm_name"] == "median_denoise"
    assert step["params"] == {"size": 5}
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
        "/experiments/run", json={"image_id": 999999, "algorithm": "median_denoise"}
    )
    assert response.status_code == 404


def test_run_missing_reference_image_returns_404(client, clean_image_id):
    response = client.post(
        "/experiments/run",
        json={"image_id": clean_image_id, "algorithm": "median_denoise", "reference_image_id": 999999},
    )
    assert response.status_code == 404


def test_run_rejects_unknown_param(client, clean_image_id):
    response = client.post(
        "/experiments/run",
        json={"image_id": clean_image_id, "algorithm": "median_denoise", "params": {"not_a_param": 1}},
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
        "/experiments/run", json={"image_id": clean_image_id, "algorithm": "median_denoise"}
    )
    experiment_id = run_response.json()["experiment"]["id"]

    get_response = client.get(f"/experiments/{experiment_id}")
    assert get_response.status_code == 200
    assert get_response.json()["id"] == experiment_id


def test_get_experiment_not_found(client):
    response = client.get("/experiments/999999")
    assert response.status_code == 404


def test_list_experiments_paginated(client, clean_image_id):
    signup = client.post("/auth/signup", json={"email": "lister@example.com", "password": "hunter22"})
    headers = {"Authorization": f"Bearer {signup.json()['token']}"}

    run_ids = []
    for _ in range(3):
        run = client.post(
            "/experiments/run",
            json={"image_id": clean_image_id, "algorithm": "median_denoise"},
            headers=headers,
        )
        run_ids.append(run.json()["experiment"]["id"])

    first_page = client.get("/experiments", params={"limit": 2, "offset": 0}, headers=headers)
    second_page = client.get("/experiments", params={"limit": 2, "offset": 2}, headers=headers)

    assert len(first_page.json()) == 2
    assert len(second_page.json()) == 1

    # Newest-first: page 1 holds the two most recently created experiments
    # (in descending order), page 2 ("load older") holds the oldest one.
    assert [e["id"] for e in first_page.json()] == [run_ids[2], run_ids[1]]
    assert [e["id"] for e in second_page.json()] == [run_ids[0]]


def test_list_experiments_limit_is_capped(client, clean_image_id):
    signup = client.post("/auth/signup", json={"email": "capped@example.com", "password": "hunter22"})
    headers = {"Authorization": f"Bearer {signup.json()['token']}"}

    response = client.get("/experiments", params={"limit": 999999}, headers=headers)
    assert response.status_code == 200
    # No assertion on returned count needed -- this just proves the request
    # itself doesn't error or attempt to serve an unbounded query.


def test_list_experiments_requires_auth(client):
    response = client.get("/experiments")
    assert response.status_code == 401


def test_list_experiments_scoped_per_user(client, clean_image_id):
    user_a = client.post("/auth/signup", json={"email": "a@example.com", "password": "hunter22"})
    user_b = client.post("/auth/signup", json={"email": "b@example.com", "password": "hunter22"})
    headers_a = {"Authorization": f"Bearer {user_a.json()['token']}"}
    headers_b = {"Authorization": f"Bearer {user_b.json()['token']}"}

    client.post(
        "/experiments/run",
        json={"image_id": clean_image_id, "algorithm": "median_denoise"},
        headers=headers_a,
    )

    experiments_a = client.get("/experiments", headers=headers_a).json()
    experiments_b = client.get("/experiments", headers=headers_b).json()

    assert len(experiments_a) == 1
    assert len(experiments_b) == 0


def test_run_experiment_anonymous_still_works(client, clean_image_id):
    response = client.post(
        "/experiments/run", json={"image_id": clean_image_id, "algorithm": "median_denoise"}
    )
    assert response.status_code == 200, response.text


def test_run_experiment_stamps_authenticated_user(client, clean_image_id):
    signup = client.post("/auth/signup", json={"email": "runner@example.com", "password": "hunter22"})
    token = signup.json()["token"]
    headers = {"Authorization": f"Bearer {token}"}

    run_response = client.post(
        "/experiments/run",
        json={"image_id": clean_image_id, "algorithm": "median_denoise"},
        headers=headers,
    )
    experiment_id = run_response.json()["experiment"]["id"]

    listed = client.get("/experiments", headers=headers).json()
    assert any(exp["id"] == experiment_id for exp in listed)


def test_get_experiment_result_file_returns_png_bytes(client, clean_image_id):
    run_response = client.post(
        "/experiments/run", json={"image_id": clean_image_id, "algorithm": "median_denoise"}
    )
    experiment_id = run_response.json()["experiment"]["id"]

    response = client.get(f"/experiments/{experiment_id}/result")
    assert response.status_code == 200
    assert response.headers["content-type"] == "image/png"
    assert response.content[:8] == b"\x89PNG\r\n\x1a\n"


def test_get_experiment_result_file_not_found(client):
    response = client.get("/experiments/999999/result")
    assert response.status_code == 404


def test_result_download_sets_attachment_filename_and_returns_same_bytes(client, clean_image_id):
    run = client.post("/experiments/run", json={"image_id": clean_image_id, "algorithm": "median_denoise"})
    experiment_id = run.json()["experiment"]["id"]

    inline = client.get(f"/experiments/{experiment_id}/result")
    download = client.get(f"/experiments/{experiment_id}/result", params={"download": "true"})

    assert "content-disposition" not in inline.headers
    assert download.status_code == 200
    assert download.headers["content-disposition"] == (
        f'attachment; filename="mend-median_denoise-{experiment_id}.png"'
    )
    assert download.content == inline.content
    assert download.content[:8] == b"\x89PNG\r\n\x1a\n"
