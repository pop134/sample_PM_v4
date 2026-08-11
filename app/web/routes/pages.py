"""Top-level web pages for the server-rendered UI."""

from __future__ import annotations

from fastapi import APIRouter, Request

from app.web.templating import render

router = APIRouter(tags=["web"])

_FEATURES = [
    {
        "title": "Follow recipes",
        "description": "Browse recipes and cook along with step-by-step guidance and timers.",
    },
    {
        "title": "Capture photos",
        "description": "Take pictures of your dishes and keep them in your gallery.",
    },
    {
        "title": "Keep a journal",
        "description": "Log each cook with notes, photos and how it turned out.",
    },
    {
        "title": "Review each other",
        "description": "Rate and review the community's cooking and discover new dishes.",
    },
]


@router.get("/", name="home")
def home(request: Request):
    """Landing page describing the application."""

    return render(request, "home.html", {"features": _FEATURES})
