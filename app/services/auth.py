"""Authentication business logic.

The service layer coordinates repositories and security primitives so both the
JSON API and the web UI can share the same behaviour. This module starts with
account registration; login and session handling are added alongside their
features.
"""

from __future__ import annotations

from sqlalchemy.orm import Session

from app.core.errors import ConflictError
from app.core.security import hash_password
from app.models import User
from app.repositories.users import UserRepository


def register_user(db: Session, *, email: str, username: str, password: str) -> User:
    """Create a new account, rejecting duplicate emails or usernames.

    The password is hashed before storage; the plaintext is never persisted.
    """

    users = UserRepository(db)

    if users.get_by_email(email) is not None:
        raise ConflictError("email is already registered", code="email_taken")
    if users.get_by_username(username) is not None:
        raise ConflictError("username is already taken", code="username_taken")

    user = users.create(
        email=email, username=username, password_hash=hash_password(password)
    )
    db.commit()
    db.refresh(user)
    return user
