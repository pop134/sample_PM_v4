"""Profile API endpoints."""

from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import current_user
from app.core.database import get_db
from app.models import User
from app.schemas.user import ProfileRead, ProfileUpdate
from app.services import profiles as profile_service

router = APIRouter(tags=["profiles"])


@router.get("/me/profile", response_model=ProfileRead)
def read_own_profile(
    user: User = Depends(current_user), db: Session = Depends(get_db)
) -> ProfileRead:
    """Return the authenticated user's profile."""

    profile = profile_service.get_own_profile(db, user=user)
    return ProfileRead.model_validate(profile)


@router.patch("/me/profile", response_model=ProfileRead)
def update_own_profile(
    payload: ProfileUpdate,
    user: User = Depends(current_user),
    db: Session = Depends(get_db),
) -> ProfileRead:
    """Update the authenticated user's profile (partial)."""

    changes = payload.model_dump(exclude_unset=True)
    profile = profile_service.update_own_profile(db, user=user, changes=changes)
    return ProfileRead.model_validate(profile)


@router.get("/users/{user_id}/profile", response_model=ProfileRead)
def read_public_profile(
    user_id: int, db: Session = Depends(get_db)
) -> ProfileRead:
    """Return another user's public profile."""

    profile = profile_service.get_public_profile(db, user_id=user_id)
    return ProfileRead.model_validate(profile)
