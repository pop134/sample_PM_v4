"""Authentication session model.

A ``Session`` represents an issued login token. Persisting sessions (rather than
only signing stateless tokens) means a token can be revoked and a user's active
logins can be listed. The token itself is stored hashed so a database leak does
not expose usable credentials.
"""

from __future__ import annotations

from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.base import IntPrimaryKey, TimestampMixin, utcnow


class Session(IntPrimaryKey, TimestampMixin, Base):
    """A persisted, revocable authentication session."""

    __tablename__ = "sessions"

    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    # A hash of the opaque token; the raw token is only ever held by the client.
    token_hash: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    revoked_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    user: Mapped["User"] = relationship()  # noqa: F821 (User registered on shared metadata)

    @property
    def is_active(self) -> bool:
        """True when the session is neither revoked nor expired."""

        if self.revoked_at is not None:
            return False
        expires = self.expires_at
        # Treat naive timestamps (SQLite round-trips) as UTC for comparison.
        if expires.tzinfo is None:
            expires = expires.replace(tzinfo=utcnow().tzinfo)
        return expires > utcnow()

    def __repr__(self) -> str:  # pragma: no cover - debug aid
        return f"<Session id={self.id} user_id={self.user_id} active={self.is_active}>"
