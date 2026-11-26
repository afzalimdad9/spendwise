
"""
Tests for the SpendWise User SQLAlchemy model.

These tests verify model metadata, column definitions,
database constraints, and safe object representation.
"""

import uuid

from sqlalchemy import CheckConstraint, UniqueConstraint

from app.db.base import Base
from app.db.mixins import TimestampMixin, UUIDPrimaryKeyMixin
from app.models import User


def test_user_model_is_registered_in_metadata():
    """Verify that SQLAlchemy recognizes the users table."""

    assert "users" in Base.metadata.tables
    assert User.__tablename__ == "users"


def test_user_model_uses_shared_mixins():
    """Verify that the model inherits shared primary key and timestamps."""

    assert issubclass(User, UUIDPrimaryKeyMixin)
    assert issubclass(User, TimestampMixin)


def test_user_has_uuid_primary_key():
    """Verify that the account identifier uses PostgreSQL-compatible UUID."""

    table = User.__table__
    primary_key = table.c.id

    assert primary_key.primary_key is True
    assert primary_key.type.python_type is uuid.UUID


def test_user_email_is_required_and_unique():
    """Verify email uniqueness and required-field constraints."""

    email_column = User.__table__.c.email

    assert email_column.nullable is False
    assert email_column.unique is True
    assert email_column.type.length == 255


def test_user_password_hash_is_required():
    """Verify that password hashes are mandatory."""

    password_column = User.__table__.c.password_hash

    assert password_column.nullable is False
    assert password_column.type.length == 255


def test_user_currency_defaults_to_pkr():
    """Verify application and database currency defaults."""

    currency_column = User.__table__.c.currency_code

    assert currency_column.nullable is False
    assert currency_column.default.arg == "PKR"
    assert currency_column.server_default is not None


def test_user_is_active_defaults_to_true():
    """Verify that new accounts default to active status."""

    active_column = User.__table__.c.is_active

    assert active_column.nullable is False
    assert active_column.default.arg is True
    assert active_column.server_default is not None


def test_user_has_lowercase_email_constraint():
    """Verify that the database enforces normalized email storage."""

    constraints = [
        constraint
        for constraint in User.__table__.constraints
        if isinstance(constraint, CheckConstraint)
    ]

    assert any(
        "lower(email)" in str(constraint.sqltext)
        for constraint in constraints
    )


def test_user_updated_and_created_timestamps_exist():
    """Verify that shared timestamp columns are present."""

    columns = User.__table__.columns

    assert "created_at" in columns
    assert "updated_at" in columns

    assert columns.created_at.nullable is False
    assert columns.updated_at.nullable is False


def test_user_representation_does_not_expose_password_hash():
    """Ensure account representations do not reveal credentials."""

    user = User(
        email="user@example.com",
        password_hash="sensitive-hash-value",
    )

    representation = repr(user)

    assert "user@example.com" in representation
    assert "sensitive-hash-value" not in representation
    assert "password_hash" not in representation
