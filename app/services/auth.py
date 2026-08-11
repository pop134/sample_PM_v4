"""Authentication business logic.

The service layer coordinates repositories and security primitives so both the
JSON API and the web UI can share the same behaviour. This module starts with
account registration; login and session handling are added alongside their
features.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import timedelta

from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.errors import AuthError, ConflictError
from app.core.security import generate_token, hash_password, hash_token, verify_password
from app.models import Session as SessionModel
from app.models import User
from app.models.base import utcnow
from app.repositories.sessions import SessionRepository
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


def authenticate(db: Session, *, identifier: str, password: str) -> User:
    """Return the user matching the identifier and password, or raise.

    The identifier may be an email address or a username. The same error is
    raised whether the account is unknown or the password is wrong, so callers
    cannot probe which usernames exist.
    """

    users = UserRepository(db)
    identifier = identifier.strip()
    user = users.get_by_email(identifier.lower()) or users.get_by_username(identifier)
    if user is None or not verify_password(password, user.password_hash):
        raise AuthError("invalid credentials", code="invalid_credentials")
    if not user.is_active:
        raise AuthError("account is disabled", code="account_disabled")
    return user


@dataclass(frozen=True)
class IssuedSession:
    """A freshly issued session and the raw token to hand to the client."""

    token: str
    session: SessionModel
    expires_in: int


def issue_session(db: Session, *, user: User) -> IssuedSession:
    """Create a persisted session for the user and return the raw token.

    Only the hash of the token is stored; the raw value is returned once and
    never again.
    """

    ttl = get_settings().session_ttl_seconds
    raw_token = generate_token()
    session = SessionRepository(db).create(
        user_id=user.id,
        token_hash=hash_token(raw_token),
        expires_at=utcnow() + timedelta(seconds=ttl),
    )
    db.commit()
    db.refresh(session)
    return IssuedSession(token=raw_token, session=session, expires_in=ttl)


def resolve_session(db: Session, raw_token: str) -> User | None:
    """Return the user for a valid, active session token, else ``None``."""

    if not raw_token:
        return None
    session = SessionRepository(db).get_by_token_hash(hash_token(raw_token))
    if session is None or not session.is_active:
        return None
    user = UserRepository(db).get(session.user_id)
    if user is None or not user.is_active:
        return None
    return user


def logout(db: Session, raw_token: str) -> None:
    """Revoke the session identified by the token, if it exists."""

    session = SessionRepository(db).get_by_token_hash(hash_token(raw_token))
    if session is not None:
        SessionRepository(db).revoke(session)
        db.commit()


def list_sessions(db: Session, *, user: User) -> list[SessionModel]:
    """Return the user's sessions, most recent first."""

    return SessionRepository(db).list_for_user(user.id)


def logout_others(db: Session, *, user: User, keep_token: str) -> int:
    """Revoke all of the user's active sessions except the current one.

    Returns the number of sessions revoked.
    """

    repo = SessionRepository(db)
    keep_hash = hash_token(keep_token)
    revoked = 0
    for session in repo.list_for_user(user.id):
        if session.token_hash != keep_hash and session.is_active:
            repo.revoke(session)
            revoked += 1
    db.commit()
    return revoked
