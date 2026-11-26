"""
Category database model.

Categories classify financial records as income or expense.
Every category belongs to one user and cannot be referenced
by another user's transactions or budgets.
"""

from __future__ import annotations

import uuid
from typing import TYPE_CHECKING

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Enum,
    ForeignKey,
    Index,
    String,
    UniqueConstraint,
    Uuid,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.db.mixins import TimestampMixin, UUIDPrimaryKeyMixin
from app.models.enums import FinancialType

if TYPE_CHECKING:
    from app.models.budget import Budget
    from app.models.transaction import Transaction
    from app.models.user import User


financial_type_enum = Enum(
    FinancialType,
    name="financial_type",
    values_callable=lambda enum_class: [
        member.value for member in enum_class
    ],
)


class Category(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """
    Represents a user-owned financial category.

    Archived categories remain available for historical
    reporting but should not be offered for new transactions.
    """

    __tablename__ = "categories"

    __table_args__ = (
        UniqueConstraint(
            "id",
            "user_id",
            name="uq_categories_id_user_id",
        ),
        UniqueConstraint(
            "user_id",
            "name",
            "type",
            name="uq_categories_user_name_type",
        ),
        CheckConstraint(
            "length(trim(name)) > 0",
            name="name_not_empty",
        ),
        Index(
            "ix_categories_user_type",
            "user_id",
            "type",
        ),
    )

    user_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
    )

    name: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    type: Mapped[FinancialType] = mapped_column(
        financial_type_enum,
        nullable=False,
    )

    color: Mapped[str] = mapped_column(
        String(7),
        nullable=False,
        default="#64748b",
        server_default=text("'#64748b'"),
    )

    icon: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
        default="wallet",
        server_default=text("'wallet'"),
    )

    is_archived: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=False,
        server_default=text("false"),
    )

    user: Mapped[User] = relationship(
        "User",
        back_populates="categories",
        foreign_keys=[user_id],
    )

    transactions: Mapped[list[Transaction]] = relationship(
        "Transaction",
        back_populates="category",
        foreign_keys="[Transaction.category_id, Transaction.user_id]",
        overlaps="user,transactions",
    )

    budgets: Mapped[list[Budget]] = relationship(
        "Budget",
        back_populates="category",
        foreign_keys="[Budget.category_id, Budget.user_id]",
        overlaps="user,budgets",
    )

    def __repr__(self) -> str:
        """Return the category's identifying information."""
        return (
            f"Category(id={self.id!r}, "
            f"name={self.name!r}, type={self.type.value!r})"
        )
