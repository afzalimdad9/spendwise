
"""
Tests for SpendWise financial database models.

These tests validate model registration, relationships,
financial precision, ownership constraints, and indexes
without requiring a running PostgreSQL database.
"""

import uuid

from sqlalchemy import (
    CheckConstraint,
    ForeignKeyConstraint,
    Numeric,
    UniqueConstraint,
)
from sqlalchemy.orm import configure_mappers

from app.db.base import Base
from app.models import (
    Budget,
    Category,
    FinancialType,
    Transaction,
    User,
)


def test_all_financial_models_are_registered():
    """Verify every core model is registered in SQLAlchemy metadata."""

    expected_tables = {
        "users",
        "categories",
        "transactions",
        "budgets",
    }

    assert expected_tables.issubset(Base.metadata.tables.keys())


def test_all_models_use_uuid_primary_keys():
    """Verify all core entities use UUID primary keys."""

    for model in (User, Category, Transaction, Budget):
        primary_key = model.__table__.c.id

        assert primary_key.primary_key is True
        assert primary_key.type.python_type is uuid.UUID


def test_all_models_have_timestamps():
    """Verify creation and update timestamps exist on every model."""

    for model in (User, Category, Transaction, Budget):
        columns = model.__table__.columns

        assert "created_at" in columns
        assert "updated_at" in columns
        assert columns.created_at.nullable is False
        assert columns.updated_at.nullable is False


def test_category_has_required_fields():
    """Verify category ownership and classification fields."""

    columns = Category.__table__.columns

    assert columns.user_id.nullable is False
    assert columns.name.type.length == 100
    assert columns.name.nullable is False
    assert columns.type.nullable is False
    assert columns.color.nullable is False
    assert columns.icon.nullable is False
    assert columns.is_archived.nullable is False


def test_category_uses_shared_financial_enum():
    """Verify category classification uses the shared enum type."""

    assert Category.__table__.c.type.type.name == "financial_type"
    assert FinancialType.INCOME.value == "income"
    assert FinancialType.EXPENSE.value == "expense"


def test_category_has_user_scoped_unique_constraints():
    """Verify categories cannot duplicate a name and type per user."""

    constraints = [
        constraint
        for constraint in Category.__table__.constraints
        if isinstance(constraint, UniqueConstraint)
    ]

    unique_column_sets = {
        tuple(column.name for column in constraint.columns)
        for constraint in constraints
    }

    assert ("user_id", "name", "type") in unique_column_sets
    assert ("id", "user_id") in unique_column_sets


def test_transaction_uses_fixed_precision_amount():
    """Prevent floating-point storage for financial amounts."""

    amount = Transaction.__table__.c.amount

    assert isinstance(amount.type, Numeric)
    assert amount.type.precision == 12
    assert amount.type.scale == 2
    assert amount.nullable is False


def test_transaction_amount_must_be_positive():
    """Verify the transaction table has a positive amount constraint."""

    constraints = [
        constraint
        for constraint in Transaction.__table__.constraints
        if isinstance(constraint, CheckConstraint)
    ]

    assert any(
        "amount > 0" in str(constraint.sqltext)
        for constraint in constraints
    )


def test_transaction_has_composite_category_ownership_constraint():
    """Verify a transaction cannot reference another user's category."""

    constraints = [
        constraint
        for constraint in Transaction.__table__.constraints
        if isinstance(constraint, ForeignKeyConstraint)
    ]

    assert any(
        [column.name for column in constraint.columns]
        == ["category_id", "user_id"]
        for constraint in constraints
    )


def test_transaction_has_expected_indexes():
    """Verify indexes support common transaction queries."""

    index_names = {
        index.name for index in Transaction.__table__.indexes
    }

    assert "ix_transactions_user_date" in index_names
    assert "ix_transactions_user_type_date" in index_names
    assert "ix_transactions_category_date" in index_names


def test_budget_uses_fixed_precision_amount():
    """Verify budget amounts use exact decimal storage."""

    amount = Budget.__table__.c.amount

    assert isinstance(amount.type, Numeric)
    assert amount.type.precision == 12
    assert amount.type.scale == 2


def test_budget_has_monthly_uniqueness_constraint():
    """Prevent duplicate budgets for the same user, category, and month."""

    constraints = [
        constraint
        for constraint in Budget.__table__.constraints
        if isinstance(constraint, UniqueConstraint)
    ]

    assert any(
        tuple(column.name for column in constraint.columns)
        == ("user_id", "category_id", "month_start")
        for constraint in constraints
    )


def test_budget_has_first_day_of_month_constraint():
    """Verify monthly budgets must start on the first calendar day."""

    constraints = [
        constraint
        for constraint in Budget.__table__.constraints
        if isinstance(constraint, CheckConstraint)
    ]

    assert any(
        "EXTRACT(DAY FROM month_start)" in str(constraint.sqltext)
        for constraint in constraints
    )


def test_budget_has_composite_category_ownership_constraint():
    """Verify budgets cannot reference another user's category."""

    constraints = [
        constraint
        for constraint in Budget.__table__.constraints
        if isinstance(constraint, ForeignKeyConstraint)
    ]

    assert any(
        [column.name for column in constraint.columns]
        == ["category_id", "user_id"]
        for constraint in constraints
    )


def test_all_orm_relationships_configure():
    """Ensure SQLAlchemy can resolve all declared relationships."""

    configure_mappers()

    assert hasattr(User, "categories")
    assert hasattr(User, "transactions")
    assert hasattr(User, "budgets")

    assert hasattr(Category, "user")
    assert hasattr(Category, "transactions")
    assert hasattr(Category, "budgets")

    assert hasattr(Transaction, "user")
    assert hasattr(Transaction, "category")

    assert hasattr(Budget, "user")
    assert hasattr(Budget, "category")
