"""Tests for updating profiles."""

from __future__ import annotations


def _auth_client(client) -> dict:
    client.post(
        "/api/auth/register",
        json={"email": "cook@example.com", "username": "chef", "password": "supersecret"},
    )
    resp = client.post(
        "/api/auth/login", json={"identifier": "chef", "password": "supersecret"}
    )
    token = resp.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_update_sets_fields(client):
    headers = _auth_client(client)
    resp = client.patch(
        "/api/me/profile",
        headers=headers,
        json={"display_name": "Chef Ann", "bio": "I braise things."},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["display_name"] == "Chef Ann"
    assert body["bio"] == "I braise things."


def test_partial_update_leaves_other_fields(client):
    headers = _auth_client(client)
    client.patch("/api/me/profile", headers=headers, json={"display_name": "Ann"})
    resp = client.patch("/api/me/profile", headers=headers, json={"bio": "New bio"})
    body = resp.json()
    assert body["display_name"] == "Ann"  # preserved
    assert body["bio"] == "New bio"


def test_update_preferences(client):
    headers = _auth_client(client)
    resp = client.patch(
        "/api/me/profile", headers=headers, json={"preferences": {"units": "metric"}}
    )
    assert resp.status_code == 200
    assert resp.json()["preferences"] == {"units": "metric"}


def test_update_requires_auth(client):
    resp = client.patch("/api/me/profile", json={"display_name": "x"})
    assert resp.status_code == 401


def test_update_rejects_unknown_field(client):
    headers = _auth_client(client)
    resp = client.patch("/api/me/profile", headers=headers, json={"is_admin": True})
    assert resp.status_code == 422


def test_update_rejects_too_long_display_name(client):
    headers = _auth_client(client)
    resp = client.patch(
        "/api/me/profile", headers=headers, json={"display_name": "x" * 101}
    )
    assert resp.status_code == 422
