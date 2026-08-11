"""Schemas for the login exchange."""

from __future__ import annotations

from pydantic import BaseModel, Field


class LoginRequest(BaseModel):
    """Credentials for logging in; the identifier may be an email or username."""

    identifier: str = Field(min_length=1)
    password: str = Field(min_length=1)


class TokenResponse(BaseModel):
    """An issued session token."""

    access_token: str
    token_type: str = "bearer"
    expires_in: int
