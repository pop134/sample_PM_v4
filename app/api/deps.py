"""Shared API dependencies.

The ``current_user`` dependency is the authentication middleware: it extracts the
bearer token, resolves it to an active session and yields the authenticated user.
Every protected endpoint reuses it, and ``optional_current_user`` supports pages
that adapt to whether a visitor is signed in.
"""

from __future__ import annotations

from fastapi import Depends, Request
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.errors import AuthError
from app.models import User
from app.services import auth as auth_service


def _extract_bearer_token(request: Request) -> str | None:
    """Return the token from an ``Authorization: Bearer <token>`` header."""

    header = request.headers.get("Authorization")
    if not header:
        return None
    scheme, _, token = header.partition(" ")
    if scheme.lower() != "bearer" or not token:
        return None
    return token.strip()


def optional_current_user(
    request: Request, db: Session = Depends(get_db)
) -> User | None:
    """Resolve the signed-in user if a valid token is present, else ``None``."""

    token = _extract_bearer_token(request)
    if token is None:
        return None
    return auth_service.resolve_session(db, token)


def current_user(user: User | None = Depends(optional_current_user)) -> User:
    """Require an authenticated user; raise ``401`` otherwise."""

    if user is None:
        raise AuthError("authentication required", code="not_authenticated")
    return user


def current_token(request: Request) -> str:
    """Return the raw bearer token, requiring one to be present."""

    token = _extract_bearer_token(request)
    if token is None:
        raise AuthError("authentication required", code="not_authenticated")
    return token
