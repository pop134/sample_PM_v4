"""Shared template engine for the server-rendered UI.

The whole frontend is rendered from Python via Jinja2. Centralising the
``Jinja2Templates`` instance means every page shares the same template search
path, globals and helpers.
"""

from __future__ import annotations

from pathlib import Path

from fastapi import Request
from fastapi.templating import Jinja2Templates

from app import __version__
from app.core.config import get_settings

TEMPLATES_DIR = Path(__file__).resolve().parent / "templates"

templates = Jinja2Templates(directory=str(TEMPLATES_DIR))

# Values every template can rely on.
templates.env.globals["app_name"] = get_settings().app_name
templates.env.globals["app_version"] = __version__


def render(request: Request, template: str, context: dict | None = None):
    """Render a template with the request bound in, plus any extra context."""

    return templates.TemplateResponse(request, template, context or {})
