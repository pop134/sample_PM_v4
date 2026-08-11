"""Tests for the data-access repositories."""

from __future__ import annotations

from datetime import timedelta

from app.core.pagination import resolve_page_params
from app.core.security import hash_password
from app.models.base import utcnow
from app.repositories.sessions import SessionRepository
from app.repositories.users import ProfileRepository, UserRepository


def test_user_repository_create_makes_profile(db):
    repo = UserRepository(db)
    user = repo.create(
        email="cook@example.com", username="chef", password_hash=hash_password("pw")
    )
    db.commit()

    assert user.id is not None
    assert user.profile is not None
    assert ProfileRepository(db).get_for_user(user.id).id == user.profile.id


def test_user_repository_lookups(db):
    repo = UserRepository(db)
    repo.create(email="a@example.com", username="ann", password_hash="h")
    db.commit()

    assert repo.get_by_email("a@example.com").username == "ann"
    assert repo.get_by_username("ann").email == "a@example.com"
    assert repo.get_by_email("missing@example.com") is None


def test_repository_pagination(db):
    repo = UserRepository(db)
    for i in range(5):
        repo.create(email=f"u{i}@example.com", username=f"u{i}", password_hash="h")
    db.commit()

    params = resolve_page_params(page=1, size=2)
    first = repo.list(params)
    assert len(first) == 2
    assert repo.count() == 5


def test_session_repository_create_and_revoke(db):
    users = UserRepository(db)
    user = users.create(email="a@example.com", username="ann", password_hash="h")
    db.commit()

    sessions = SessionRepository(db)
    session = sessions.create(
        user_id=user.id, token_hash="tok", expires_at=utcnow() + timedelta(hours=1)
    )
    db.commit()

    assert sessions.get_by_token_hash("tok").id == session.id
    assert session.is_active is True

    sessions.revoke(session)
    db.commit()
    assert session.is_active is False
    assert len(sessions.list_for_user(user.id)) == 1
