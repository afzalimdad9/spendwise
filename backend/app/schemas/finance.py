
"""
Pydantic schemas for SpendWise financial resources.

These schemas define the public API contract independently from
SQLAlchemy models and keep validation at the HTTP boundary.
"""

from datetime import date, datetime
from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.models.enums import FinancialType


class CategoryCreate(BaseModel):
    """Input required to create a user-owned category."""

    name: str = Field(min_length=1, max_length=100)
    type: FinancialType
    color: str = Field(default="#64748b", pattern=r"^#[0-9A-Fa-f]{6}$")
    icon: str = Field(default="wallet", min_length=1, max_length=50)

    @field_validator("name")
    @classmethod
    def normalize_name(cls, value: str) -> str:
        """Remove surrounding whitespace before uniqueness checks."""
        value = value.strip()
        if not value:
            raise ValueError("Category name cannot be empty")
        return value


class CategoryUpdate(BaseModel):
    """Fields that can be changed on an existing category."""

    name: str | None = Field(default=None, min_length=1, max_length=100)
    color: str | None = Field(default=None, pattern=r"^#[0-9A-Fa-f]{6}$")
    icon: str | None = Field(default=None, min_length=1, max_length=50)

    @field_validator("name")
    @classmethod
    def normalize_name(cls, value: str | None) -> str | None:
        """Normalize category names when the field is supplied."""
        if value is None:
            return value
        value = value.strip()
        if not value:
            raise ValueError("Category name cannot be empty")
        return value


class CategoryRead(BaseModel):
    """Public category representation."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    type: FinancialType
    color: str
    icon: str
    is_archived: bool
    created_at: datetime
    updated_at: datetime


class TransactionCreate(BaseModel):
    """Input required to record income or an expense."""

    category_id: UUID
    amount: Decimal = Field(gt=0, max_digits=12, decimal_places=2)
    type: FinancialType
    description: str = Field(min_length=1, max_length=255)
    transaction_date: date
    payment_method: str | None = Field(default=None, max_length=30)
    notes: str | None = None

    @field_validator("description")
    @classmethod
    def normalize_description(cls, value: str) -> str:
        """Reject descriptions containing only whitespace."""
        value = value.strip()
        if not value:
            raise ValueError("Description cannot be empty")
        return value


class TransactionUpdate(BaseModel):
    """Partial update for a transaction."""

    category_id: UUID | None = None
    amount: Decimal | None = Field(
        default=None, gt=0, max_digits=12, decimal_places=2
    )
    type: FinancialType | None = None
    description: str | None = Field(default=None, min_length=1, max_length=255)
    transaction_date: date | None = None
    payment_method: str | None = Field(default=None, max_length=30)
    notes: str | None = None

    @field_validator("description")
    @classmethod
    def normalize_description(cls, value: str | None) -> str | None:
        """Reject blank descriptions when a description is updated."""
        if value is None:
            return value
        value = value.strip()
        if not value:
            raise ValueError("Description cannot be empty")
        return value


class TransactionRead(BaseModel):
    """Public transaction representation."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    category_id: UUID
    amount: Decimal
    type: FinancialType
    description: str
    transaction_date: date
    payment_method: str | None
    notes: str | None
    created_at: datetime
    updated_at: datetime


class TransactionPage(BaseModel):
    """Paginated transaction response."""

    items: list[TransactionRead]
    total: int
    limit: int
    offset: int


class BudgetCreate(BaseModel):
    """Input required to create a monthly category budget."""

    category_id: UUID
    amount: Decimal = Field(gt=0, max_digits=12, decimal_places=2)
    month_start: date

    @field_validator("month_start")
    @classmethod
    def require_first_day(cls, value: date) -> date:
        """Require a canonical first-of-month budget period."""
        if value.day != 1:
            raise ValueError("month_start must be the first day of a month")
        return value


class BudgetUpdate(BaseModel):
    """Fields that can be changed on an existing budget."""

    amount: Decimal = Field(gt=0, max_digits=12, decimal_places=2)


class BudgetRead(BaseModel):
    """Budget with calculated spending information."""

    id: UUID
    category_id: UUID
    category_name: str
    amount: Decimal
    spent: Decimal
    remaining: Decimal
    utilization_percent: Decimal
    month_start: date
    created_at: datetime
    updated_at: datetime


class CategorySpending(BaseModel):
    """Expense total grouped by category."""

    category_id: UUID
    category_name: str
    color: str
    amount: Decimal


class MonthlyTrend(BaseModel):
    """Income and expense totals for one calendar month."""

    month: str
    income: Decimal
    expenses: Decimal


class DashboardRead(BaseModel):
    """Aggregated financial overview for a calendar month."""

    month_start: date
    income: Decimal
    expenses: Decimal
    balance: Decimal
    savings_rate: Decimal
    category_spending: list[CategorySpending]
    monthly_trends: list[MonthlyTrend]
    recent_transactions: list[TransactionRead]
