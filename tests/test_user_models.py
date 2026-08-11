"""Tests for the account and profile models."""

from __future__ import annotations

import pytest
from sqlalchemy import inspect
from sqlalchemy.exc import IntegrityError

from app.core.security import hash_password
from app.models import Profile, User


def _make_user(**overrides) -> User:
    data = {
        "email": "cook@example.com",
        "username": "chef",
        "password_hash": hash_password("hunter2"),
    }
    data.update(overrides)
    return User(**data)


def test_user_persists_with_timestamps(db):
    user = _make_user()
    db.add(user)
    db.commit()
    db.refresh(user)

    assert user.id is not None
    assert user.is_active is True
    assert user.created_at is not None
    assert user.updated_at is not None


def test_email_is_unique(db):
    db.add(_make_user(username="a"))
    db.commit()
    db.add(_make_user(username="b"))  # same email
    with pytest.raises(IntegrityError):
        db.commit()


def test_username_is_unique(db):
    db.add(_make_user(email="a@example.com"))
    db.commit()
    db.add(_make_user(email="b@example.com"))  # same username
    with pytest.raises(IntegrityError):
        db.commit()


def test_profile_one_to_one_relationship(db):
    user = _make_user()
    user.profile = Profile(display_name="Chef Ann", bio="I love braising.")
    db.add(user)
    db.commit()
    db.refresh(user)

    assert user.profile.id is not None
    assert user.profile.user_id == user.id
    assert user.profile.user is user


def test_deleting_user_cascades_to_profile(db):
    user = _make_user()
    user.profile = Profile(display_name="Temp")
    db.add(user)
    db.commit()
    profile_id = user.profile.id

    db.delete(user)
    db.commit()

    assert db.get(Profile, profile_id) is None


def test_expected_tables_are_registered():
    tables = set(User.metadata.tables)
    assert {"users", "profiles"}.issubset(tables)
    user_columns = {c.name for c in inspect(User).columns}
    assert {"email", "username", "password_hash", "is_active"}.issubset(user_columns)
