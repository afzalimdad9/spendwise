"""
Budget database model.

Stores monthly spending limits for user-owned categories.
Budgets use fixed-precision amounts and must start on the
first day of a calendar month.
"""

from __future__ import annotations

import uuid
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import (
    CheckConstraint,
    Date,
    ForeignKey,
    ForeignKeyConstraint,
    Index,
    Numeric,
    Uuid,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.db.mixins import TimestampMixin, UUIDPrimaryKeyMixin

if TYPE_CHECKING:
    from app.models.category import Category
    from app.models.user import User


class Budget(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """
    Represents a monthly spending limit for a category.

    One category can have at most one budget per user
    for a given month.
    """

    __tablename__ = "budgets"

    __table_args__ = (
        CheckConstraint(
            "amount > 0",
            name="amount_positive",
        ),
        CheckConstraint(
            "EXTRACT(DAY FROM month_start) = 1",
            name="month_starts_on_first_day",
        ),
        UniqueConstraint(
            "user_id",
            "category_id",
            "month_start",
            name="uq_budgets_user_category_month",
        ),
        ForeignKeyConstraint(
            ["category_id", "user_id"],
            ["categories.id", "categories.user_id"],
            ondelete="RESTRICT",
            name="fk_budgets_category_owner",
        ),
        Index(
            "ix_budgets_user_month",
            "user_id",
            "month_start",
        ),
    )

    user_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
    )

    category_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        nullable=False,
    )

    amount: Mapped[Decimal] = mapped_column(
        Numeric(12, 2),
        nullable=False,
    )

    month_start: Mapped[date] = mapped_column(
        Date,
        nullable=False,
    )

    user: Mapped[User] = relationship(
        "User",
        back_populates="budgets",
        foreign_keys=[user_id],
    )

    category: Mapped[Category] = relationship(
        "Category",
        back_populates="budgets",
        foreign_keys=[category_id, user_id],
        overlaps="budgets,user",
    )

    def __repr__(self) -> str:
        """Return the budget's identifying information."""
        return (
            f"Budget(id={self.id!r}, "
            f"amount={self.amount!r}, month={self.month_start!r})"
        )
