"""User account and profile models.

A ``User`` holds the credentials and identity needed to authenticate; the
one-to-one ``Profile`` holds the editable, presentational details. Keeping the
two apart lets profile fields grow without touching the authentication path.
"""

from __future__ import annotations

from sqlalchemy import JSON, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.base import IntPrimaryKey, TimestampMixin


class User(IntPrimaryKey, TimestampMixin, Base):
    """An authenticatable account."""

    __tablename__ = "users"

    email: Mapped[str] = mapped_column(String(320), unique=True, index=True, nullable=False)
    username: Mapped[str] = mapped_column(String(50), unique=True, index=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    is_active: Mapped[bool] = mapped_column(default=True, nullable=False)

    profile: Mapped["Profile"] = relationship(
        back_populates="user",
        uselist=False,
        cascade="all, delete-orphan",
        passive_deletes=True,
    )

    def __repr__(self) -> str:  # pragma: no cover - debug aid
        return f"<User id={self.id} username={self.username!r}>"


class Profile(IntPrimaryKey, TimestampMixin, Base):
    """Editable, presentational details attached to a user."""

    __tablename__ = "profiles"

    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False
    )
    display_name: Mapped[str | None] = mapped_column(String(100), nullable=True)
    bio: Mapped[str | None] = mapped_column(Text, nullable=True)
    # Reference to a stored avatar image (media is managed by a later feature).
    avatar_ref: Mapped[str | None] = mapped_column(String(255), nullable=True)
    # Free-form user preferences (e.g. dietary tags, measurement units).
    preferences: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)

    user: Mapped["User"] = relationship(back_populates="profile")

    def __repr__(self) -> str:  # pragma: no cover - debug aid
        return f"<Profile id={self.id} user_id={self.user_id}>"
