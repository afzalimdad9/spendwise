"""
SQLAlchemy declarative base.

All database models inherit from Base so Alembic
can discover their table definitions.
"""

from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    """Base class for all SpendWise database models."""

    pass
