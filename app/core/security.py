"""Security primitives shared across the application.

Password hashing uses PBKDF2-HMAC-SHA256 from the standard library so there are
no native build dependencies. Signed tokens use ``itsdangerous``. These helpers
are the shared foundation the authentication and session features build on.
"""

from __future__ import annotations

import hashlib
import hmac
import secrets

from itsdangerous import BadSignature, SignatureExpired, URLSafeTimedSerializer

from app.core.config import get_settings

_PBKDF2_ROUNDS = 240_000
_SALT_BYTES = 16
_HASH_PREFIX = "pbkdf2_sha256"


def hash_password(password: str) -> str:
    """Return a salted PBKDF2 hash encoded as ``algo$rounds$salt$hash``."""

    salt = secrets.token_hex(_SALT_BYTES)
    derived = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt.encode("utf-8"), _PBKDF2_ROUNDS
    )
    return f"{_HASH_PREFIX}${_PBKDF2_ROUNDS}${salt}${derived.hex()}"


def verify_password(password: str, encoded: str) -> bool:
    """Verify a plaintext password against a stored hash in constant time."""

    try:
        prefix, rounds_s, salt, expected = encoded.split("$")
        rounds = int(rounds_s)
    except (ValueError, AttributeError):
        return False
    if prefix != _HASH_PREFIX:
        return False
    derived = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt.encode("utf-8"), rounds
    )
    return hmac.compare_digest(derived.hex(), expected)


def _serializer(salt: str) -> URLSafeTimedSerializer:
    return URLSafeTimedSerializer(get_settings().secret_key, salt=salt)


def generate_token() -> str:
    """Return a cryptographically strong opaque token."""

    return secrets.token_urlsafe(32)


def hash_token(token: str) -> str:
    """Return a deterministic SHA-256 hash of an opaque token.

    Session tokens are stored hashed so a database leak does not expose usable
    credentials; the hash is deterministic so a presented token can be looked up.
    """

    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def sign_payload(payload: dict, *, salt: str = "generic") -> str:
    """Serialise and sign a small payload into a URL-safe token."""

    return _serializer(salt).dumps(payload)


def unsign_payload(token: str, *, max_age: int, salt: str = "generic") -> dict | None:
    """Return the payload if the signature is valid and unexpired, else ``None``."""

    try:
        return _serializer(salt).loads(token, max_age=max_age)
    except (BadSignature, SignatureExpired):
        return None
