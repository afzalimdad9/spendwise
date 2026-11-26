
"""
User database model.

Stores account identity, authentication credentials,
account currency preferences, and account status.
"""

from sqlalchemy import (
    Boolean,
    CHAR,
    CheckConstraint,
    String,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base
from app.db.mixins import TimestampMixin, UUIDPrimaryKeyMixin


class User(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """
    Represents a SpendWise user account.

    Email addresses are stored in lowercase to ensure
    consistent account lookup and uniqueness.

    Passwords are represented by password hashes only.
    Plaintext passwords must never be persisted.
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

    def __repr__(self) -> str:
        """Return a concise representation without exposing credentials."""

        return f"User(id={self.id!r}, email={self.email!r})"
