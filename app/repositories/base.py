"""Generic repository base.

A thin, typed wrapper over a SQLAlchemy session that centralises the CRUD and
pagination patterns every feature's data access needs. Feature repositories
subclass this and add their own query methods.
"""

from __future__ import annotations

from typing import Generic, TypeVar

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.database import Base
from app.core.pagination import PageParams

ModelT = TypeVar("ModelT", bound=Base)


class Repository(Generic[ModelT]):
    """Common data-access operations for a single model."""

    model: type[ModelT]

    def __init__(self, db: Session):
        self.db = db

    def get(self, entity_id: int) -> ModelT | None:
        return self.db.get(self.model, entity_id)

    def add(self, entity: ModelT) -> ModelT:
        self.db.add(entity)
        self.db.flush()  # assign primary keys without committing
        return entity

    def delete(self, entity: ModelT) -> None:
        self.db.delete(entity)
        self.db.flush()

    def count(self) -> int:
        return int(self.db.scalar(select(func.count()).select_from(self.model)) or 0)

    def list(self, params: PageParams) -> list[ModelT]:
        stmt = (
            select(self.model)
            .order_by(self.model.id)
            .offset(params.offset)
            .limit(params.limit)
        )
        return list(self.db.scalars(stmt))
