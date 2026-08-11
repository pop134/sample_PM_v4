"""Tests for account registration."""

from __future__ import annotations

from app.core.security import verify_password
from app.repositories.users import UserRepository


def _payload(**overrides) -> dict:
    data = {"email": "Cook@Example.com", "username": "chef", "password": "supersecret"}
    data.update(overrides)
    return data


def test_register_creates_user_with_profile(client, db):
    resp = client.post("/api/auth/register", json=_payload())
    assert resp.status_code == 201
    body = resp.json()
    assert body["email"] == "cook@example.com"  # normalised to lower-case
    assert body["username"] == "chef"
    assert body["is_active"] is True
    assert body["profile"] is not None
    # Password is stored hashed, never echoed back.
    assert "password" not in body


def test_registered_password_is_hashed(client, db):
    client.post("/api/auth/register", json=_payload())
    user = UserRepository(db).get_by_email("cook@example.com")
    assert user is not None
    assert user.password_hash != "supersecret"
    assert verify_password("supersecret", user.password_hash)


def test_duplicate_email_is_rejected(client):
    client.post("/api/auth/register", json=_payload())
    resp = client.post("/api/auth/register", json=_payload(username="other"))
    assert resp.status_code == 409
    assert resp.json()["error"]["code"] == "email_taken"


def test_duplicate_username_is_rejected(client):
    client.post("/api/auth/register", json=_payload())
    resp = client.post("/api/auth/register", json=_payload(email="new@example.com"))
    assert resp.status_code == 409
    assert resp.json()["error"]["code"] == "username_taken"


def test_invalid_email_is_rejected(client):
    resp = client.post("/api/auth/register", json=_payload(email="not-an-email"))
    assert resp.status_code == 422


def test_short_password_is_rejected(client):
    resp = client.post("/api/auth/register", json=_payload(password="short"))
    assert resp.status_code == 422
