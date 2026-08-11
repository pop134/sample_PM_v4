"""Tests for the authentication session model."""

from __future__ import annotations

from datetime import timedelta

from app.core.security import hash_password
from app.models import Session, User
from app.models.base import utcnow


def _user(db) -> User:
    user = User(
        email="cook@example.com",
        username="chef",
        password_hash=hash_password("hunter2"),
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def test_session_active_when_unexpired(db):
    user = _user(db)
    session = Session(
        user_id=user.id, token_hash="abc", expires_at=utcnow() + timedelta(hours=1)
    )
    db.add(session)
    db.commit()
    assert session.is_active is True


def test_session_inactive_when_expired(db):
    user = _user(db)
    session = Session(
        user_id=user.id, token_hash="abc", expires_at=utcnow() - timedelta(seconds=1)
    )
    db.add(session)
    db.commit()
    assert session.is_active is False


def test_session_inactive_when_revoked(db):
    user = _user(db)
    session = Session(
        user_id=user.id,
        token_hash="abc",
        expires_at=utcnow() + timedelta(hours=1),
        revoked_at=utcnow(),
    )
    db.add(session)
    db.commit()
    assert session.is_active is False
