"""Tests for reading profiles."""

from __future__ import annotations


def _register(client, email="cook@example.com", username="chef"):
    client.post(
        "/api/auth/register",
        json={"email": email, "username": username, "password": "supersecret"},
    )


def _login(client, username="chef") -> str:
    resp = client.post(
        "/api/auth/login", json={"identifier": username, "password": "supersecret"}
    )
    return resp.json()["access_token"]


def test_read_own_profile(client):
    _register(client)
    token = _login(client)
    resp = client.get("/api/me/profile", headers={"Authorization": f"Bearer {token}"})
    assert resp.status_code == 200
    body = resp.json()
    assert body["display_name"] is None
    assert body["preferences"] == {}


def test_read_own_profile_requires_auth(client):
    assert client.get("/api/me/profile").status_code == 401


def test_read_public_profile(client):
    _register(client)
    token = _login(client)
    me = client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
    user_id = me.json()["id"]

    resp = client.get(f"/api/users/{user_id}/profile")
    assert resp.status_code == 200
    assert "preferences" in resp.json()


def test_read_missing_public_profile_is_404(client):
    resp = client.get("/api/users/999/profile")
    assert resp.status_code == 404
    assert resp.json()["error"]["code"] == "not_found"
