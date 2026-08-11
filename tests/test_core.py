"""Tests for the shared core building blocks."""

from __future__ import annotations

from app.core.pagination import Page, resolve_page_params
from app.core.security import (
    generate_token,
    hash_password,
    sign_payload,
    unsign_payload,
    verify_password,
)


def test_password_hash_roundtrip():
    hashed = hash_password("s3cret-pass")
    assert hashed != "s3cret-pass"
    assert verify_password("s3cret-pass", hashed)
    assert not verify_password("wrong", hashed)


def test_password_hash_is_salted():
    assert hash_password("same") != hash_password("same")


def test_verify_rejects_malformed_hash():
    assert not verify_password("x", "not-a-valid-hash")


def test_signed_payload_roundtrip():
    token = sign_payload({"uid": 7}, salt="test")
    assert unsign_payload(token, max_age=60, salt="test") == {"uid": 7}


def test_signed_payload_wrong_salt_fails():
    token = sign_payload({"uid": 7}, salt="test")
    assert unsign_payload(token, max_age=60, salt="other") is None


def test_generate_token_is_unique():
    assert generate_token() != generate_token()


def test_resolve_page_params_clamps():
    params = resolve_page_params(page=0, size=100000)
    assert params.page == 1
    assert params.size == 100  # clamped to max_page_size
    assert params.offset == 0


def test_page_envelope_counts_pages():
    params = resolve_page_params(page=2, size=10)
    page = Page.create(items=[1, 2, 3], total=25, params=params)
    assert page.pages == 3
    assert page.page == 2
