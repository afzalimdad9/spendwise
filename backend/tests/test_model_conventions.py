
"""
Tests for shared SpendWise SQLAlchemy model conventions.

These tests verify common enum behavior before individual
database models are introduced.
"""

import pytest

from app.models.enums import FinancialType


def test_financial_type_contains_income_and_expense():
    """Verify that both supported financial classifications exist."""

    assert FinancialType.INCOME.value == "income"
    assert FinancialType.EXPENSE.value == "expense"


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        ("income", FinancialType.INCOME),
        ("expense", FinancialType.EXPENSE),
    ],
)
def test_financial_type_from_string(value, expected):
    """Verify that valid database values map to enum members."""

    assert FinancialType(value) is expected


def test_financial_type_rejects_invalid_value():
    """Prevent unsupported financial classifications."""

    with pytest.raises(ValueError):
        FinancialType("transfer")
