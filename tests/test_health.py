"""Smoke tests for the application skeleton."""

from __future__ import annotations


def test_health_ok(client):
    resp = client.get("/api/health")
    assert resp.status_code == 200
    body = resp.json()
    assert body["status"] == "ok"
    assert "version" in body


def test_ready_checks_database(client):
    resp = client.get("/api/ready")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ready"}


def test_home_page_renders(client):
    resp = client.get("/")
    assert resp.status_code == 200
    assert "Cooking Companion" in resp.text
    assert "text/html" in resp.headers["content-type"]
