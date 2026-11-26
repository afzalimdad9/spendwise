"""
SQLAlchemy declarative base configuration.

Centralizes metadata configuration so all database models
share consistent naming conventions for database constraints.
"""

from sqlalchemy import MetaData
from sqlalchemy.orm import DeclarativeBase


# Consistent names make database constraints easier to identify,
# maintain, and reference in Alembic migration scripts.
NAMING_CONVENTION = {
    "ix": "ix_%(column_0_label)s",
    "uq": "uq_%(table_name)s_%(column_0_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
    "pk": "pk_%(table_name)s",
}


class Base(DeclarativeBase):
    """
    Shared declarative base for all SpendWise database models.

    Every SQLAlchemy model inherits from this class so its
    table definition becomes part of the same metadata collection.
    """

    metadata = MetaData(naming_convention=NAMING_CONVENTION)
