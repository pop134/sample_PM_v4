"""Application factory.

``create_app`` wires together configuration, error handling, static assets, the
JSON API routers and the server-rendered web UI. Keeping construction in one
factory makes it trivial for tests to build isolated app instances.
"""

from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app import __version__
from app.api.auth import router as auth_router
from app.api.health import router as health_router
from app.api.profiles import router as profiles_router
from app.core.config import get_settings
from app.core.database import init_db
from app.core.errors import register_error_handlers
from app.web.routes.pages import router as pages_router
from app.web.templating import TEMPLATES_DIR

STATIC_DIR = TEMPLATES_DIR.parent / "static"


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Ensure the schema and media directory exist before serving traffic."""

    settings = get_settings()
    settings.media_root.mkdir(parents=True, exist_ok=True)
    init_db()
    yield


def create_app() -> FastAPI:
    settings = get_settings()

    app = FastAPI(
        title=settings.app_name,
        version=__version__,
        debug=settings.debug,
        lifespan=lifespan,
    )

    register_error_handlers(app)

    app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

    # JSON API routers are grouped under /api; the UI is served at the root.
    app.include_router(health_router, prefix="/api")
    app.include_router(auth_router, prefix="/api")
    app.include_router(profiles_router, prefix="/api")
    app.include_router(pages_router)

    return app


app = create_app()
