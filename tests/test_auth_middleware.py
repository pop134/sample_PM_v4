"""Tests for session resolution and the authentication middleware."""

from __future__ import annotations


def _register_and_login(client) -> str:
    client.post(
        "/api/auth/register",
        json={"email": "cook@example.com", "username": "chef", "password": "supersecret"},
    )
    resp = client.post(
        "/api/auth/login", json={"identifier": "chef", "password": "supersecret"}
    )
    return resp.json()["access_token"]


def test_me_returns_current_user(client):
    token = _register_and_login(client)
    resp = client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert resp.status_code == 200
    assert resp.json()["username"] == "chef"


def test_me_requires_authentication(client):
    resp = client.get("/api/auth/me")
    assert resp.status_code == 401
    assert resp.json()["error"]["code"] == "not_authenticated"


def test_me_rejects_invalid_token(client):
    resp = client.get("/api/auth/me", headers={"Authorization": "Bearer nonsense"})
    assert resp.status_code == 401


def test_me_rejects_malformed_header(client):
    _register_and_login(client)
    resp = client.get("/api/auth/me", headers={"Authorization": "Basic abc"})
    assert resp.status_code == 401
