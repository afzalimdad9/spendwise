"""
Unit tests for SpendWise authentication security utilities.

These tests verify password hashing and JWT token behavior
without requiring database access.
"""

from datetime import timedelta
from uuid import uuid4

import jwt
import pytest

from app.core.security import (
    create_access_token,
    decode_access_token,
    hash_password,
    verify_password,
)


def test_password_hash_is_not_plaintext():
    """Ensure passwords are stored as hashes, not plaintext."""

    password = "SpendWise-Strong-Password-2026!"

    password_hash = hash_password(password)

    assert password_hash != password
    assert password_hash.startswith("$argon2")


def test_password_verification_accepts_correct_password():
    """Verify the correct password matches its stored hash."""

    password = "SpendWise-Strong-Password-2026!"

    password_hash = hash_password(password)

    assert verify_password(password, password_hash) is True


def test_password_verification_rejects_incorrect_password():
    """Reject passwords that do not match the stored hash."""

    password_hash = hash_password(
        "SpendWise-Strong-Password-2026!"
    )

    assert verify_password("incorrect-password", password_hash) is False


def test_password_hash_uses_unique_salts():
    """Ensure identical passwords do not produce identical hashes."""

    password = "SpendWise-Strong-Password-2026!"

    first_hash = hash_password(password)
    second_hash = hash_password(password)

    assert first_hash != second_hash


def test_access_token_contains_user_subject():
    """Verify the JWT subject identifies the intended account."""

    user_id = uuid4()

    token = create_access_token(user_id)
    payload = decode_access_token(token)

    assert payload["sub"] == str(user_id)
    assert payload["type"] == "access"
    assert "exp" in payload
    assert "iat" in payload


def test_access_token_rejects_invalid_signature():
    """Prevent tokens signed with another key from being accepted."""

    token = create_access_token(uuid4())

    modified_token = token[:-1] + (
        "a" if token[-1] != "a" else "b"
    )

    with pytest.raises(jwt.InvalidTokenError):
        decode_access_token(modified_token)


def test_access_token_rejects_expired_token():
    """Reject tokens after their expiration time."""

    token = create_access_token(
        uuid4(),
        expires_delta=timedelta(seconds=-1),
    )

    with pytest.raises(jwt.ExpiredSignatureError):
        decode_access_token(token)
