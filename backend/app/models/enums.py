"""
Shared enumerations used by SpendWise database models.

Centralizing enum definitions ensures consistent financial
classification across categories and transactions.
"""

from enum import Enum


class FinancialType(str, Enum):
    """
    Classification of a financial record.

    Income represents money received.
    Expense represents money spent.
    """

    INCOME = "income"
    EXPENSE = "expense"
