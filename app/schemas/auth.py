"""Schemas for the login exchange."""

from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class LoginRequest(BaseModel):
    """Credentials for logging in; the identifier may be an email or username."""

    identifier: str = Field(min_length=1)
    password: str = Field(min_length=1)


class TokenResponse(BaseModel):
    """An issued session token."""

    access_token: str
    token_type: str = "bearer"
    expires_in: int


class SessionRead(BaseModel):
    """A view of one of the user's login sessions."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime
    expires_at: datetime
    revoked_at: datetime | None = None
    is_active: bool
    is_current: bool = False
