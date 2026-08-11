"""User and profile data access."""

from __future__ import annotations

from sqlalchemy import select

from app.models import Profile, User
from app.repositories.base import Repository


class UserRepository(Repository[User]):
    model = User

    def get_by_email(self, email: str) -> User | None:
        return self.db.scalar(select(User).where(User.email == email))

    def get_by_username(self, username: str) -> User | None:
        return self.db.scalar(select(User).where(User.username == username))

    def create(self, *, email: str, username: str, password_hash: str) -> User:
        """Create a user together with an empty profile."""

        user = User(email=email, username=username, password_hash=password_hash)
        user.profile = Profile()
        return self.add(user)


class ProfileRepository(Repository[Profile]):
    model = Profile

    def get_for_user(self, user_id: int) -> Profile | None:
        return self.db.scalar(select(Profile).where(Profile.user_id == user_id))
