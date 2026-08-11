"""Application configuration.

Settings are read from environment variables (optionally via a ``.env`` file)
so the same code runs unchanged across local, test and deployed environments.
This module is a shared building block imported by every feature area.
"""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

# Repository root, resolved once so paths do not depend on the current dir.
BASE_DIR = Path(__file__).resolve().parent.parent.parent


class Settings(BaseSettings):
    """Central, typed application settings."""

    model_config = SettingsConfigDict(
        env_prefix="COOKING_",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "Cooking Companion"
    environment: str = "development"
    debug: bool = True

    # Database. Defaults to a local SQLite file; override for other backends.
    database_url: str = f"sqlite:///{BASE_DIR / 'cooking_companion.db'}"

    # Secret used to sign tokens and session cookies. Override in production.
    secret_key: str = "change-me-in-production"

    # Where uploaded media is stored on disk.
    media_root: Path = BASE_DIR / "media_store"

    # How long an issued login session stays valid, in seconds (default 14 days).
    session_ttl_seconds: int = 60 * 60 * 24 * 14

    # Default page size for list endpoints.
    default_page_size: int = 20
    max_page_size: int = 100

    @property
    def is_sqlite(self) -> bool:
        return self.database_url.startswith("sqlite")


@lru_cache
def get_settings() -> Settings:
    """Return a cached settings instance (one per process)."""

    return Settings()
