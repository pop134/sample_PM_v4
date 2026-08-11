"""Tests for session listing and logout."""

from __future__ import annotations


def _register(client):
    client.post(
        "/api/auth/register",
        json={"email": "cook@example.com", "username": "chef", "password": "supersecret"},
    )


def _login(client) -> str:
    resp = client.post(
        "/api/auth/login", json={"identifier": "chef", "password": "supersecret"}
    )
    return resp.json()["access_token"]


def _auth(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}


def test_logout_revokes_current_session(client):
    _register(client)
    token = _login(client)

    assert client.get("/api/auth/me", headers=_auth(token)).status_code == 200
    resp = client.post("/api/auth/logout", headers=_auth(token))
    assert resp.status_code == 204
    # The token no longer authenticates.
    assert client.get("/api/auth/me", headers=_auth(token)).status_code == 401


def test_sessions_list_flags_current(client):
    _register(client)
    first = _login(client)
    second = _login(client)  # a second device/session

    resp = client.get("/api/auth/sessions", headers=_auth(second))
    assert resp.status_code == 200
    sessions = resp.json()
    assert len(sessions) == 2
    current = [s for s in sessions if s["is_current"]]
    assert len(current) == 1
    assert all(s["is_active"] for s in sessions)
    # The other token is still usable.
    assert client.get("/api/auth/me", headers=_auth(first)).status_code == 200


def test_logout_others_keeps_current(client):
    _register(client)
    first = _login(client)
    second = _login(client)

    resp = client.post("/api/auth/logout-others", headers=_auth(second))
    assert resp.status_code == 200
    assert resp.json()["revoked"] == 1

    # Current session still works; the other is revoked.
    assert client.get("/api/auth/me", headers=_auth(second)).status_code == 200
    assert client.get("/api/auth/me", headers=_auth(first)).status_code == 401


def test_session_endpoints_require_auth(client):
    assert client.get("/api/auth/sessions").status_code == 401
    assert client.post("/api/auth/logout").status_code == 401
