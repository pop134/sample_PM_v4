"""Authentication API endpoints."""

from __future__ import annotations

from fastapi import APIRouter, Depends, Response, status
from sqlalchemy.orm import Session

from app.api.deps import current_token, current_user
from app.core.database import get_db
from app.core.security import hash_token
from app.models import User
from app.schemas.auth import LoginRequest, SessionRead, TokenResponse
from app.schemas.user import UserCreate, UserRead
from app.services import auth as auth_service

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=UserRead, status_code=status.HTTP_201_CREATED)
def register(payload: UserCreate, db: Session = Depends(get_db)) -> UserRead:
    """Register a new account."""

    user = auth_service.register_user(
        db, email=payload.email, username=payload.username, password=payload.password
    )
    return UserRead.model_validate(user)


@router.post("/login", response_model=TokenResponse)
def login(payload: LoginRequest, db: Session = Depends(get_db)) -> TokenResponse:
    """Verify credentials and issue a session token."""

    user = auth_service.authenticate(
        db, identifier=payload.identifier, password=payload.password
    )
    issued = auth_service.issue_session(db, user=user)
    return TokenResponse(access_token=issued.token, expires_in=issued.expires_in)


@router.get("/me", response_model=UserRead)
def me(user: User = Depends(current_user)) -> UserRead:
    """Return the currently authenticated account."""

    return UserRead.model_validate(user)


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT, response_class=Response)
def logout(
    _: User = Depends(current_user),
    token: str = Depends(current_token),
    db: Session = Depends(get_db),
) -> Response:
    """Revoke the current session token."""

    auth_service.logout(db, token)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/sessions", response_model=list[SessionRead])
def list_sessions(
    user: User = Depends(current_user),
    token: str = Depends(current_token),
    db: Session = Depends(get_db),
) -> list[SessionRead]:
    """List the current user's sessions, flagging the one in use."""

    current_hash = hash_token(token)
    result = []
    for session in auth_service.list_sessions(db, user=user):
        view = SessionRead.model_validate(session)
        view.is_current = session.token_hash == current_hash
        result.append(view)
    return result


@router.post("/logout-others", response_model=dict)
def logout_others(
    user: User = Depends(current_user),
    token: str = Depends(current_token),
    db: Session = Depends(get_db),
) -> dict:
    """Revoke every other active session, keeping the current one."""

    revoked = auth_service.logout_others(db, user=user, keep_token=token)
    return {"revoked": revoked}
