"""
SpendWise database model package.

Importing this package registers every model with the shared
SQLAlchemy metadata, making them discoverable by Alembic.
"""

from app.models.enums import FinancialType
from app.models.user import User
from app.models.category import Category
from app.models.transaction import Transaction
from app.models.budget import Budget

__all__ = [
    "FinancialType",
    "User",
    "Category",
    "Transaction",
    "Budget",
]
