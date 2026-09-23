def _signup(client, email="user@example.com", password="hunter22"):
    return client.post("/auth/signup", json={"email": email, "password": password})


def test_signup_creates_user_and_token(client):
    response = _signup(client)
    assert response.status_code == 200, response.text
    body = response.json()
    assert body["user"]["email"] == "user@example.com"
    assert isinstance(body["token"], str) and len(body["token"]) > 20


def test_signup_rejects_invalid_email(client):
    response = _signup(client, email="not-an-email")
    assert response.status_code == 400


def test_signup_rejects_short_password(client):
    response = _signup(client, password="short")
    assert response.status_code == 400


def test_signup_rejects_duplicate_email(client):
    _signup(client)
    response = _signup(client)
    assert response.status_code == 400


def test_login_success(client):
    _signup(client)
    response = client.post("/auth/login", json={"email": "user@example.com", "password": "hunter22"})
    assert response.status_code == 200, response.text
    assert response.json()["user"]["email"] == "user@example.com"


def test_login_wrong_password_matches_unknown_email_message(client):
    _signup(client)
    wrong_password = client.post(
        "/auth/login", json={"email": "user@example.com", "password": "wrongpass"}
    )
    unknown_email = client.post(
        "/auth/login", json={"email": "nobody@example.com", "password": "whatever1"}
    )
    assert wrong_password.status_code == 401
    assert unknown_email.status_code == 401
    assert wrong_password.json()["detail"] == unknown_email.json()["detail"]


def test_me_requires_auth(client):
    response = client.get("/auth/me")
    assert response.status_code == 401


def test_me_returns_current_user(client):
    token = _signup(client).json()["token"]
    response = client.get("/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200
    assert response.json()["email"] == "user@example.com"


def test_logout_invalidates_token(client):
    token = _signup(client).json()["token"]
    headers = {"Authorization": f"Bearer {token}"}

    logout_response = client.post("/auth/logout", headers=headers)
    assert logout_response.status_code == 200

    me_response = client.get("/auth/me", headers=headers)
    assert me_response.status_code == 401


def test_invalid_token_is_rejected(client):
    response = client.get("/auth/me", headers={"Authorization": "Bearer not-a-real-token"})
    assert response.status_code == 401
