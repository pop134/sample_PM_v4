"""ORM model registry.

Importing this package registers every model on ``Base.metadata`` so that
``init_db`` and the test fixtures can create the full schema. Feature areas add
their model imports here as they land.
"""

from __future__ import annotations

# Feature models are imported here as they are implemented so that a single
# ``import app.models`` wires up the whole schema.
from app.models.session import Session
from app.models.user import Profile, User

__all__ = ["User", "Profile", "Session"]
