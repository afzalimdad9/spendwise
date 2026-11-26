"""
SpendWise database model package.

Exports registered database models and shared model types
for application modules and migration discovery.
"""

from app.models.enums import FinancialType
from app.models.user import User

__all__ = [
    "FinancialType",
    "User",
]
