# Cooking Companion

A full-Python application that helps people cook: browse and follow step-by-step
recipes, take and save photos of their dishes, log cooking sessions, and review
and rate each other's cooking.

Everything — the JSON API, the data layer, **and the web UI** — is implemented
in Python. The interface is server-rendered with Jinja2 templates served by
FastAPI; there is no separate JavaScript build.

## Tech stack

- **FastAPI** — HTTP application and JSON API
- **SQLAlchemy 2.x** — ORM and data access
- **Pydantic v2 / pydantic-settings** — schemas and configuration
- **Jinja2** — server-rendered web UI (the frontend)
- **pytest** — test suite

## Project layout

```
app/
  core/        Shared building blocks: config, database, security, pagination, errors
  models/      SQLAlchemy ORM models (registered on a single metadata)
  schemas/     Pydantic request/response schemas
  api/         JSON API routers, grouped by feature area (served under /api)
  services/    Business logic shared between the API and the web UI
  web/         Server-rendered UI: templates, static assets and page routes
  main.py      Application factory (create_app) wiring it all together
  cli.py       `cooking-companion` command that runs the server
tests/         pytest suite with an isolated in-memory database fixture
```

## Getting started

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt

# Run the test suite
pytest

# Run the app (http://127.0.0.1:8000)
python -m app.cli --reload
```

Configuration is read from environment variables prefixed with `COOKING_`
(e.g. `COOKING_DATABASE_URL`, `COOKING_SECRET_KEY`) or a local `.env` file.

## Development

The codebase is delivered incrementally: the first pull request lands this
shared foundation, and each subsequent pull request implements a slice of a
single feature so that changes stay small and reviewable.
