"""Request/response schemas for accounts and profiles.

Validation lives here so the API layer stays thin. Email and username formats are
checked with lightweight rules to avoid extra runtime dependencies.
"""

from __future__ import annotations

import re

from pydantic import BaseModel, ConfigDict, Field, field_validator

_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
_USERNAME_RE = re.compile(r"^[A-Za-z0-9_]+$")


class ProfileRead(BaseModel):
    """Public view of a user's profile."""

    model_config = ConfigDict(from_attributes=True)

    display_name: str | None = None
    bio: str | None = None
    avatar_ref: str | None = None
    preferences: dict = {}


class UserRead(BaseModel):
    """Public view of a user account."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    email: str
    username: str
    is_active: bool
    profile: ProfileRead | None = None


class ProfileUpdate(BaseModel):
    """Partial update for a profile; only provided fields are changed."""

    model_config = ConfigDict(extra="forbid")

    display_name: str | None = Field(default=None, max_length=100)
    bio: str | None = Field(default=None, max_length=2000)
    avatar_ref: str | None = Field(default=None, max_length=255)
    preferences: dict | None = None


class UserCreate(BaseModel):
    """Payload for registering a new account."""

    email: str
    username: str = Field(min_length=3, max_length=50)
    password: str = Field(min_length=8, max_length=128)

    @field_validator("email")
    @classmethod
    def _valid_email(cls, value: str) -> str:
        value = value.strip().lower()
        if not _EMAIL_RE.match(value):
            raise ValueError("invalid email address")
        return value

    @field_validator("username")
    @classmethod
    def _valid_username(cls, value: str) -> str:
        if not _USERNAME_RE.match(value):
            raise ValueError("username may contain only letters, digits and underscores")
        return value
