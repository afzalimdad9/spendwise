"""
Transaction database model.

Stores income and expense records belonging to users.
Financial amounts use fixed-precision numeric storage to
avoid floating-point rounding errors.
"""

from __future__ import annotations

import uuid
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import (
    CheckConstraint,
    Date,
    Enum,
    ForeignKey,
    ForeignKeyConstraint,
    Index,
    Numeric,
    String,
    Text,
    Uuid,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.db.mixins import TimestampMixin, UUIDPrimaryKeyMixin
from app.models.category import financial_type_enum
from app.models.enums import FinancialType

if TYPE_CHECKING:
    from app.models.category import Category
    from app.models.user import User


class Transaction(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """
    Represents an income or expense transaction.

    Each transaction belongs to exactly one user and one
    category owned by that same user.
    """

    __tablename__ = "transactions"

    __table_args__ = (
        CheckConstraint(
            "amount > 0",
            name="amount_positive",
        ),
        ForeignKeyConstraint(
            ["category_id", "user_id"],
            ["categories.id", "categories.user_id"],
            ondelete="RESTRICT",
            name="fk_transactions_category_owner",
        ),
        Index(
            "ix_transactions_user_date",
            "user_id",
            "transaction_date",
        ),
        Index(
            "ix_transactions_user_type_date",
            "user_id",
            "type",
            "transaction_date",
        ),
        Index(
            "ix_transactions_category_date",
            "category_id",
            "transaction_date",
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

    type: Mapped[FinancialType] = mapped_column(
        financial_type_enum,
        nullable=False,
    )

    description: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    payment_method: Mapped[str | None] = mapped_column(
        String(30),
        nullable=True,
    )

    transaction_date: Mapped[date] = mapped_column(
        Date,
        nullable=False,
    )

    notes: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    user: Mapped[User] = relationship(
        "User",
        back_populates="transactions",
        foreign_keys=[user_id],
    )

    category: Mapped[Category] = relationship(
        "Category",
        back_populates="transactions",
        foreign_keys=[category_id, user_id],
        overlaps="transactions,user",
    )

    def __repr__(self) -> str:
        """Return useful transaction information without exposing notes."""
        return (
            f"Transaction(id={self.id!r}, "
            f"amount={self.amount!r}, type={self.type.value!r})"
        )
