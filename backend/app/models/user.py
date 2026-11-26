"""
User database model.

Stores account identity, authentication credentials,
currency preferences, and account status.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import (
    Boolean,
    CHAR,
    CheckConstraint,
    String,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.db.mixins import TimestampMixin, UUIDPrimaryKeyMixin

if TYPE_CHECKING:
    from app.models.budget import Budget
    from app.models.category import Category
    from app.models.transaction import Transaction


class User(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """
    Represents a SpendWise user account.

    Email addresses must be stored in lowercase to ensure
    consistent account lookup and uniqueness.

    Only password hashes are persisted. Plaintext passwords
    must never be stored in the database.
    """

    __tablename__ = "users"

    __table_args__ = (
        CheckConstraint(
            "email = lower(email)",
            name="email_lowercase",
        ),
    )

    email: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        unique=True,
    )

    password_hash: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    currency_code: Mapped[str] = mapped_column(
        CHAR(3),
        nullable=False,
        default="PKR",
        server_default=text("'PKR'"),
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=True,
        server_default=text("true"),
    )

    categories: Mapped[list[Category]] = relationship(
        "Category",
        back_populates="user",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )

    transactions: Mapped[list[Transaction]] = relationship(
        "Transaction",
        back_populates="user",
        foreign_keys="Transaction.user_id",
        passive_deletes=True,
    )

    budgets: Mapped[list[Budget]] = relationship(
        "Budget",
        back_populates="user",
        foreign_keys="Budget.user_id",
        passive_deletes=True,
    )

    def __repr__(self) -> str:
        """Return a concise representation without exposing credentials."""
        return f"User(id={self.id!r}, email={self.email!r})"
