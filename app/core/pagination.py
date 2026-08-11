"""Reusable pagination helpers.

List endpoints across recipes, media, sessions, reviews and the feed all share
the same page/size query contract and response envelope, defined once here.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Generic, TypeVar

from pydantic import BaseModel

from app.core.config import get_settings

T = TypeVar("T")


@dataclass(frozen=True)
class PageParams:
    """Normalised pagination inputs."""

    page: int
    size: int

    @property
    def offset(self) -> int:
        return (self.page - 1) * self.size

    @property
    def limit(self) -> int:
        return self.size


def resolve_page_params(page: int = 1, size: int | None = None) -> PageParams:
    """Clamp raw query values to safe bounds using configured limits."""

    settings = get_settings()
    resolved_size = size or settings.default_page_size
    resolved_size = max(1, min(resolved_size, settings.max_page_size))
    resolved_page = max(1, page)
    return PageParams(page=resolved_page, size=resolved_size)


class Page(BaseModel, Generic[T]):
    """Envelope returned by paginated list endpoints."""

    items: list[T]
    page: int
    size: int
    total: int

    @property
    def pages(self) -> int:
        if self.size == 0:
            return 0
        return (self.total + self.size - 1) // self.size

    @classmethod
    def create(cls, items: list[T], total: int, params: PageParams) -> "Page[T]":
        return cls(items=items, page=params.page, size=params.size, total=total)
