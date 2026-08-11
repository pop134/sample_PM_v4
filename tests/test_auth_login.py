"""Tests for login and token issuance."""

from __future__ import annotations

from app.core.security import hash_token
from app.repositories.sessions import SessionRepository
from app.repositories.users import UserRepository


def _register(client, **overrides) -> dict:
    data = {"email": "cook@example.com", "username": "chef", "password": "supersecret"}
    data.update(overrides)
    client.post("/api/auth/register", json=data)
    return data


def test_login_with_email_issues_token(client):
    _register(client)
    resp = client.post(
        "/api/auth/login", json={"identifier": "cook@example.com", "password": "supersecret"}
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["token_type"] == "bearer"
    assert body["access_token"]
    assert body["expires_in"] > 0


def test_login_with_username_issues_token(client):
    _register(client)
    resp = client.post(
        "/api/auth/login", json={"identifier": "chef", "password": "supersecret"}
    )
    assert resp.status_code == 200


def test_issued_token_is_stored_hashed(client, db):
    _register(client)
    resp = client.post(
        "/api/auth/login", json={"identifier": "chef", "password": "supersecret"}
    )
    raw = resp.json()["access_token"]
    user = UserRepository(db).get_by_username("chef")
    stored = SessionRepository(db).get_by_token_hash(hash_token(raw))
    assert stored is not None
    assert stored.user_id == user.id
    assert stored.is_active


def test_wrong_password_is_rejected(client):
    _register(client)
    resp = client.post(
        "/api/auth/login", json={"identifier": "chef", "password": "wrong"}
    )
    assert resp.status_code == 401
    assert resp.json()["error"]["code"] == "invalid_credentials"


def test_unknown_user_is_rejected_the_same_way(client):
    resp = client.post(
        "/api/auth/login", json={"identifier": "ghost", "password": "whatever"}
    )
    assert resp.status_code == 401
    assert resp.json()["error"]["code"] == "invalid_credentials"
