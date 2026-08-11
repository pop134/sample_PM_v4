# Architecture

Cooking Companion is a single full-Python application. The same process serves
a JSON API and a server-rendered web UI, sharing one data layer and one set of
core utilities.

## Layers

| Layer | Package | Responsibility |
|-------|---------|----------------|
| Core | `app.core` | Cross-cutting building blocks reused everywhere |
| Models | `app.models` | SQLAlchemy ORM models on a single declarative base |
| Schemas | `app.schemas` | Pydantic request/response contracts |
| Services | `app.services` | Business logic independent of transport |
| API | `app.api` | JSON endpoints, mounted under `/api` |
| Web | `app.web` | Jinja2 templates, static assets and page routes |

## Shared building blocks (`app.core`)

These exist so that every feature area behaves consistently and does not
re-implement the same plumbing:

- **config** — typed settings from the environment, cached per process.
- **database** — the engine, session factory, declarative `Base` and the
  `get_db` request dependency.
- **security** — password hashing (PBKDF2) and signed-token helpers used by the
  authentication and session features.
- **pagination** — a page/size contract and `Page` envelope shared by every list
  endpoint.
- **errors** — semantic exception types and the handlers that render them as
  consistent JSON.

## Data access

Models register on a single `Base.metadata`. `init_db()` (called from the app
lifespan) creates the schema; tests build an isolated in-memory database using a
`StaticPool` and override `get_db`, so the suite never touches a real file.

## Delivery

The foundation ships first. Each later change implements one slice of a single
feature, keeping pull requests small and letting shared code stabilise before it
is built upon.
