"""Authentication session data access."""

from __future__ import annotations

from datetime import datetime

from sqlalchemy import select

from app.models import Session as SessionModel
from app.models.base import utcnow
from app.repositories.base import Repository


class SessionRepository(Repository[SessionModel]):
    model = SessionModel

    def create(self, *, user_id: int, token_hash: str, expires_at: datetime) -> SessionModel:
        session = SessionModel(
            user_id=user_id, token_hash=token_hash, expires_at=expires_at
        )
        return self.add(session)

    def get_by_token_hash(self, token_hash: str) -> SessionModel | None:
        return self.db.scalar(
            select(SessionModel).where(SessionModel.token_hash == token_hash)
        )

    def list_for_user(self, user_id: int) -> list[SessionModel]:
        return list(
            self.db.scalars(
                select(SessionModel)
                .where(SessionModel.user_id == user_id)
                .order_by(SessionModel.created_at.desc())
            )
        )

    def revoke(self, session: SessionModel) -> None:
        """Mark a session revoked so its token can no longer authenticate."""

        if session.revoked_at is None:
            session.revoked_at = utcnow()
            self.db.flush()
