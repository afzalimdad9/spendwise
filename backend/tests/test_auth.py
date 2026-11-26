
"""
Integration tests for SpendWise authentication.

Tests registration, duplicate account protection, password
verification, JWT authentication, and protected user endpoints.

These tests require the configured PostgreSQL database.
"""

from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import delete

from app.db.session import SessionLocal
from app.main import app
from app.models.user import User


client = TestClient(app)


@pytest.fixture
def registered_user():
    """
    Create a temporary account for an authentication test.

    The account is removed afterward to keep integration tests
    isolated from one another.
    """

    email = f"{uuid4().hex}@example.com"
    password = "SpendWise-Test-Password-2026!"

    response = client.post(
        "/api/v1/auth/register",
        json={
            "email": email,
            "password": password,
        },
    )

    assert response.status_code == 201

    yield {
        "email": email,
        "password": password,
        "user": response.json(),
    }

    with SessionLocal() as db:
        db.execute(
            delete(User).where(User.email == email)
        )
        db.commit()


def test_register_creates_user_without_exposing_password(
    registered_user,
):
    """Verify registration returns safe public account information."""

    user = registered_user["user"]

    assert user["email"] == registered_user["email"]
    assert user["currency_code"] == "PKR"
    assert user["is_active"] is True

    assert "password_hash" not in user
    assert "password" not in user


def test_register_normalizes_email():
    """Verify email addresses are stored in lowercase."""

    email = f"{uuid4().hex}@example.com"

    response = client.post(
        "/api/v1/auth/register",
        json={
            "email": email.upper(),
            "password": "SpendWise-Test-Password-2026!",
        },
    )

    assert response.status_code == 201
    assert response.json()["email"] == email.lower()

    with SessionLocal() as db:
        db.execute(
            delete(User).where(User.email == email.lower())
        )
        db.commit()


def test_register_rejects_duplicate_email(registered_user):
    """Prevent multiple accounts from using the same email."""

    response = client.post(
        "/api/v1/auth/register",
        json={
            "email": registered_user["email"],
            "password": "Another-Strong-Password-2026!",
        },
    )

    assert response.status_code == 409


def test_register_rejects_short_password():
    """Enforce the minimum password length."""

    response = client.post(
        "/api/v1/auth/register",
        json={
            "email": f"{uuid4().hex}@example.com",
            "password": "short",
        },
    )

    assert response.status_code == 422


def test_login_returns_access_token(registered_user):
    """Verify valid credentials produce a bearer access token."""

    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": registered_user["email"],
            "password": registered_user["password"],
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["access_token"]
    assert data["token_type"] == "bearer"
    assert data["expires_in"] == 900


def test_login_rejects_incorrect_password(registered_user):
    """Reject incorrect passwords without exposing account details."""

    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": registered_user["email"],
            "password": "Incorrect-Password-2026!",
        },
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid email or password"


def test_login_rejects_unknown_email():
    """Reject login attempts for nonexistent accounts."""

    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": f"{uuid4().hex}@example.com",
            "password": "SpendWise-Test-Password-2026!",
        },
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid email or password"


def test_me_requires_authentication():
    """Ensure protected endpoints reject unauthenticated requests."""

    response = client.get("/api/v1/auth/me")

    assert response.status_code == 401


def test_me_returns_authenticated_user(registered_user):
    """Verify the access token identifies the correct user."""

    login_response = client.post(
        "/api/v1/auth/login",
        json={
            "email": registered_user["email"],
            "password": registered_user["password"],
        },
    )

    token = login_response.json()["access_token"]

    response = client.get(
        "/api/v1/auth/me",
        headers={
            "Authorization": f"Bearer {token}",
        },
    )

    assert response.status_code == 200
    assert response.json()["id"] == registered_user["user"]["id"]
    assert response.json()["email"] == registered_user["email"]


def test_me_rejects_invalid_token():
    """Reject tokens that cannot be verified."""

    response = client.get(
        "/api/v1/auth/me",
        headers={
            "Authorization": "Bearer invalid.jwt.token",
        },
    )

    assert response.status_code == 401


def test_me_rejects_nonexistent_user_token(monkeypatch):
    """Reject validly signed tokens whose user no longer exists."""

    from uuid import UUID

    from app.core.security import create_access_token

    nonexistent_user_id = UUID(
        "00000000-0000-0000-0000-000000000001"
    )

    token = create_access_token(nonexistent_user_id)

    response = client.get(
        "/api/v1/auth/me",
        headers={
            "Authorization": f"Bearer {token}",
        },
    )

    assert response.status_code == 401


def test_deactivated_user_cannot_authenticate(registered_user):
    """Prevent disabled accounts from obtaining access tokens."""

    with SessionLocal() as db:
        user = db.scalar(
            delete(User)
            .where(User.email == registered_user["email"])
            .returning(User)
        )

        assert user is not None

        user.is_active = False
        db.add(user)
        db.commit()

    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": registered_user["email"],
            "password": registered_user["password"],
        },
    )

    assert response.status_code == 401
