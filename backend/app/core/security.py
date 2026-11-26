"""
Authentication security utilities.

Provides password hashing, password verification, and JWT
access-token creation and validation.

Passwords are never stored or compared in plaintext.
"""

from datetime import datetime, timedelta, timezone
from uuid import UUID

import jwt
from pwdlib import PasswordHash

from app.core.config import get_settings


password_hasher = PasswordHash.recommended()


def hash_password(password: str) -> str:
    """
    Hash a password using the recommended Argon2 configuration.

    The returned hash contains the algorithm parameters and
    salt required for future verification.
    """

    return password_hasher.hash(password)


def verify_password(password: str, password_hash: str) -> bool:
    """
    Verify a plaintext password against its stored hash.

    The plaintext password is used only for verification and
    must never be persisted or logged.
    """

    return password_hasher.verify(password, password_hash)


def create_access_token(
    subject: UUID,
    expires_delta: timedelta | None = None,
) -> str:
    """
    Create a signed JWT access token.

    The subject identifies the authenticated user.
    Tokens have a short expiration to limit exposure if leaked.
    """

    settings = get_settings()

    now = datetime.now(timezone.utc)
    expires_at = now + (
        expires_delta
        or timedelta(minutes=settings.access_token_expire_minutes)
    )

    payload = {
        "sub": str(subject),
        "iat": now,
        "exp": expires_at,
        "type": "access",
    }

    return jwt.encode(
        payload,
        settings.jwt_secret_key.get_secret_value(),
        algorithm=settings.jwt_algorithm,
    )


def decode_access_token(token: str) -> dict:
    """
    Verify and decode an access token.

    Signature, expiration and algorithm are validated.
    Tokens issued for other purposes are rejected.
    """

    settings = get_settings()

    payload = jwt.decode(
        token,
        settings.jwt_secret_key.get_secret_value(),
        algorithms=[settings.jwt_algorithm],
        options={
            "require": ["sub", "iat", "exp", "type"],
        },
    )

    if payload.get("type") != "access":
        raise jwt.InvalidTokenError("Invalid token type")

    return payload
