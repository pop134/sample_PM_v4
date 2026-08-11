"""Profile business logic."""

from __future__ import annotations

from sqlalchemy.orm import Session

from app.core.errors import NotFoundError
from app.models import Profile, User
from app.repositories.users import ProfileRepository, UserRepository


def _ensure_profile(db: Session, user: User) -> Profile:
    """Return the user's profile, creating an empty one if it is missing."""

    profile = ProfileRepository(db).get_for_user(user.id)
    if profile is None:
        profile = Profile(user_id=user.id)
        db.add(profile)
        db.commit()
        db.refresh(profile)
    return profile


def get_own_profile(db: Session, *, user: User) -> Profile:
    """Return the authenticated user's profile."""

    return _ensure_profile(db, user)


def get_public_profile(db: Session, *, user_id: int) -> Profile:
    """Return another user's profile, raising if the user does not exist."""

    user = UserRepository(db).get(user_id)
    if user is None or not user.is_active:
        raise NotFoundError("user not found")
    return _ensure_profile(db, user)


def update_own_profile(db: Session, *, user: User, changes: dict) -> Profile:
    """Apply the provided fields to the user's profile and return it.

    Only keys present in ``changes`` are written, so callers can send partial
    updates. The ``preferences`` map, when supplied, replaces the stored one.
    """

    profile = _ensure_profile(db, user)
    for field, value in changes.items():
        setattr(profile, field, value)
    db.commit()
    db.refresh(profile)
    return profile
