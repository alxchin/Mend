def _signup(client, email="user@example.com", password="hunter22"):
    return client.post("/auth/signup", json={"email": email, "password": password})


def test_rate_limit_cannot_be_dodged_with_a_spoofed_forwarded_for_header(client):
    codes = [
        client.post(
            "/auth/login",
            json={"email": "nobody@example.com", "password": "wrongpass1"},
            # Client-controlled left side changes every request; the last
            # hop (added by the platform proxy) stays the same.
            headers={"X-Forwarded-For": f"198.51.100.{i}, 203.0.113.9"},
        ).status_code
        for i in range(7)
    ]
    assert codes[:5] == [401] * 5
    assert codes[5:] == [429, 429]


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


def test_signup_duplicate_email_does_not_reveal_account_exists(client):
    _signup(client)
    response = _signup(client)
    # Same 200 status and response shape as a real signup, just with no
    # token/user -- an attacker probing this endpoint can't distinguish
    # "new account created" from "email already registered" from the
    # response alone.
    assert response.status_code == 200, response.text
    body = response.json()
    assert body["token"] is None
    assert body["user"] is None


def test_signup_duplicate_email_notifies_existing_owner(client):
    _signup(client)
    client.sent_emails.clear()
    _signup(client)
    assert len(client.sent_emails) == 1
    assert client.sent_emails[0]["to"] == "user@example.com"
    assert "tried to sign up" in client.sent_emails[0]["subject"]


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


def _extract_token(html: str, param: str) -> str:
    marker = f"{param}="
    start = html.index(marker) + len(marker)
    end = html.index('"', start)
    return html[start:end]


def test_signup_sends_verification_email_and_starts_unverified(client):
    response = _signup(client)
    assert response.json()["user"]["email_verified"] is False

    assert len(client.sent_emails) == 1
    sent = client.sent_emails[0]
    assert sent["to"] == "user@example.com"
    assert "verify" in sent["subject"].lower()


def test_verify_email_success(client):
    _signup(client)
    raw_token = _extract_token(client.sent_emails[0]["html"], "verify_token")

    response = client.post("/auth/verify-email", json={"token": raw_token})
    assert response.status_code == 200, response.text
    assert response.json()["email_verified"] is True


def test_verify_email_rejects_invalid_token(client):
    response = client.post("/auth/verify-email", json={"token": "not-a-real-token"})
    assert response.status_code == 400


def test_verify_email_token_is_single_use(client):
    _signup(client)
    raw_token = _extract_token(client.sent_emails[0]["html"], "verify_token")

    first = client.post("/auth/verify-email", json={"token": raw_token})
    second = client.post("/auth/verify-email", json={"token": raw_token})
    assert first.status_code == 200
    assert second.status_code == 400


def test_resend_verification_requires_auth(client):
    response = client.post("/auth/resend-verification")
    assert response.status_code == 401


def test_resend_verification_sends_a_new_email(client):
    token = _signup(client).json()["token"]
    headers = {"Authorization": f"Bearer {token}"}

    response = client.post("/auth/resend-verification", headers=headers)
    assert response.status_code == 200
    assert len(client.sent_emails) == 2  # signup email + resend


def test_resend_verification_rejects_already_verified(client):
    _signup(client)
    token = _extract_token(client.sent_emails[0]["html"], "verify_token")
    client.post("/auth/verify-email", json={"token": token})

    login = client.post("/auth/login", json={"email": "user@example.com", "password": "hunter22"})
    headers = {"Authorization": f"Bearer {login.json()['token']}"}

    response = client.post("/auth/resend-verification", headers=headers)
    assert response.status_code == 400


def test_request_password_reset_sends_email_for_known_address(client):
    _signup(client)
    client.sent_emails.clear()

    response = client.post("/auth/request-password-reset", json={"email": "user@example.com"})
    assert response.status_code == 200
    assert len(client.sent_emails) == 1
    assert "reset" in client.sent_emails[0]["subject"].lower()


def test_request_password_reset_same_response_for_unknown_address(client):
    _signup(client)
    known = client.post("/auth/request-password-reset", json={"email": "user@example.com"})
    unknown = client.post("/auth/request-password-reset", json={"email": "nobody@example.com"})

    assert known.status_code == unknown.status_code == 200
    assert known.json() == unknown.json()
    # ...but only the known address actually got an email.
    assert len(client.sent_emails) == 2  # signup + the one reset email


def test_reset_password_success_and_invalidates_existing_sessions(client):
    login_token = _signup(client).json()["token"]
    client.post("/auth/request-password-reset", json={"email": "user@example.com"})
    reset_token = _extract_token(client.sent_emails[-1]["html"], "reset_token")

    response = client.post(
        "/auth/reset-password", json={"token": reset_token, "new_password": "newpassword1"}
    )
    assert response.status_code == 200

    # Old session is dead...
    old_session = client.get("/auth/me", headers={"Authorization": f"Bearer {login_token}"})
    assert old_session.status_code == 401

    # ...old password no longer works...
    old_login = client.post("/auth/login", json={"email": "user@example.com", "password": "hunter22"})
    assert old_login.status_code == 401

    # ...but the new one does.
    new_login = client.post(
        "/auth/login", json={"email": "user@example.com", "password": "newpassword1"}
    )
    assert new_login.status_code == 200


def test_reset_password_token_is_single_use(client):
    _signup(client)
    client.post("/auth/request-password-reset", json={"email": "user@example.com"})
    reset_token = _extract_token(client.sent_emails[-1]["html"], "reset_token")

    first = client.post(
        "/auth/reset-password", json={"token": reset_token, "new_password": "newpassword1"}
    )
    second = client.post(
        "/auth/reset-password", json={"token": reset_token, "new_password": "anotherpass2"}
    )
    assert first.status_code == 200
    assert second.status_code == 400


def test_reset_password_rejects_invalid_token(client):
    response = client.post(
        "/auth/reset-password", json={"token": "not-a-real-token", "new_password": "newpassword1"}
    )
    assert response.status_code == 400


def test_reset_password_rejects_short_password(client):
    _signup(client)
    client.post("/auth/request-password-reset", json={"email": "user@example.com"})
    reset_token = _extract_token(client.sent_emails[-1]["html"], "reset_token")

    response = client.post("/auth/reset-password", json={"token": reset_token, "new_password": "short"})
    assert response.status_code == 400
