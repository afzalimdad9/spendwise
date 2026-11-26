
"""
Shared enumerations used by SpendWise database models.

Centralizing enum definitions ensures consistent financial
classification across categories, transactions, and budgets.
"""

from enum import Enum


class FinancialType(str, Enum):
    """
    Represents the classification of a financial record.

    Income represents money received.
    Expense represents money spent.
    """

    INCOME = "income"
    EXPENSE = "expense"
