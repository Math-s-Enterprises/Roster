"""Require independent proof before trusting both credentials."""
import asyncio
from datetime import datetime, timedelta, timezone

from app import db
from app.services import google_auth
from tests.test_api import auth, register


def profile(sub):
    return dict(email="owner@example.com", google_sub=sub, email_authoritative=True, picture=None, name="Owner")


def test_google_requires_an_explicit_link_to_a_password_account(client, monkeypatch):
    monkeypatch.setattr(google_auth, "verify_id_token", profile)
    token = register(client)
    credential = {"credential": "subject"}
    response = client.post("/api/auth/google", json=credential)
    assert response.status_code == 409
    assert "token" not in response.json()
    link = "/api/auth/google/link"
    assert client.post(link, json=credential).status_code == 401
    wrong = {**credential, "current_password": "not-the-password"}
    assert client.post(link, json=wrong, headers=auth(token)).status_code == 401
    body = {**credential, "current_password": "password123"}
    assert client.post(link, json=body, headers=auth(token)).status_code == 200
    assert client.get("/api/auth/me", headers=auth(token)).status_code == 401
    assert client.post("/api/auth/google", json=credential).status_code == 200
    assert client.post("/api/auth/google", json={"credential": "other"}).status_code == 401


def test_old_mixed_account_requires_recovery_and_revokes_prior_access(client, monkeypatch):
    from app.routes import auth as routes
    monkeypatch.setattr(google_auth, "verify_id_token", profile)
    token = register(client)
    email = "owner@example.com"
    user = asyncio.run(db.users.find_one({"email": email}))
    asyncio.run(db.user_sessions.insert_one({
        "user_id": user["user_id"], "session_token": "old-session",
        "expires_at": datetime.now(timezone.utc) + timedelta(hours=1),
    }))
    client.cookies.set("session_token", "old-session")
    assert client.get("/api/auth/me").status_code == 200
    asyncio.run(db.users.update_one({"email": email}, {"$set": {"google_sub": "subject"}}))
    assert client.get("/api/auth/me").status_code == 401
    password = {"email": email, "password": "password123"}
    assert client.get("/api/auth/me", headers=auth(token)).status_code == 401
    assert client.post("/api/auth/login", json=password).status_code == 401
    credential = {"credential": "subject"}
    assert client.post("/api/auth/google", json=credential).status_code == 409
    monkeypatch.setattr(routes, "generate_reset_token", lambda: "test-reset")
    client.post("/api/auth/forgot-password", json={"email": email})
    reset = client.post("/api/auth/reset-password",
                        json={"token": "test-reset", "password": "replacement"})
    assert reset.status_code == 200
    assert client.get("/api/auth/me").status_code == 401
    assert client.get("/api/auth/me", headers=auth(token)).status_code == 401
    assert client.post("/api/auth/login", json=password).status_code == 401
    assert client.post("/api/auth/google", json=credential).status_code == 200


def test_google_only_sign_in_returns_the_same_account(client, monkeypatch):
    monkeypatch.setattr(google_auth, "verify_id_token", profile)

    asyncio.run(db.users.insert_one({"user_id": "legacy", **profile("subject")}))

    def sign_in():
        return client.post("/api/auth/google", json={"credential": "subject"}).json()["user"]

    assert sign_in()["user_id"] == sign_in()["user_id"]


def test_concurrent_signup_is_not_an_authorization_to_link(client, monkeypatch):
    monkeypatch.setattr(google_auth, "verify_id_token", profile)
    register(client)
    original = db.users.find_one
    reads = 0

    async def concurrent_signup(*args, **kwargs):
        nonlocal reads
        reads += 1
        return None if reads <= 2 else await original(*args, **kwargs)

    monkeypatch.setattr(db.users, "find_one", concurrent_signup)
    assert client.post("/api/auth/google", json={
        "credential": "subject", "password": "signup-password",
    }).status_code == 409


def test_a_google_subject_cannot_be_linked_to_a_second_account(client, monkeypatch):
    monkeypatch.setattr(google_auth, "verify_id_token", profile)
    token = register(client)
    asyncio.run(db.users.insert_one({
        "user_id": "other", "google_sub": "subject", "email": "previous@example.com",
    }))
    result = client.post("/api/auth/google/link", headers=auth(token), json={
        "credential": "subject", "current_password": "password123",
    })
    assert result.status_code == 409
    assert client.get("/api/auth/me", headers=auth(token)).json()["google_linked"] is False
