"""Database engine, session factory and the declarative base.

These are shared primitives used by every model and every request handler that
needs data access. Feature modules import :data:`Base` for their models and the
:func:`get_db` dependency for request-scoped sessions.
"""

from __future__ import annotations

from collections.abc import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.core.config import get_settings

settings = get_settings()


def _engine_kwargs(url: str) -> dict:
    """Connection arguments tuned per backend."""

    if url.startswith("sqlite"):
        # check_same_thread=False lets the SQLite connection be shared across the
        # threadpool FastAPI uses for sync endpoints.
        return {"connect_args": {"check_same_thread": False}}
    return {"pool_pre_ping": True}


engine = create_engine(settings.database_url, future=True, **_engine_kwargs(settings.database_url))

SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, expire_on_commit=False)


class Base(DeclarativeBase):
    """Declarative base shared by all ORM models."""


def get_db() -> Generator[Session, None, None]:
    """FastAPI dependency yielding a request-scoped session."""

    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db() -> None:
    """Create all tables for models registered on :data:`Base`.

    Importing :mod:`app.models` ensures every model is registered before the
    metadata is materialised.
    """

    import app.models  # noqa: F401  (registers models on Base.metadata)

    Base.metadata.create_all(bind=engine)
