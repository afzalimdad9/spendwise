
"""
Business services for categories, transactions, budgets, and analytics.

Every query is scoped to the authenticated user's UUID. The service
layer owns business rules so HTTP route handlers remain lightweight.
"""

import csv
from datetime import date
from decimal import Decimal
from io import StringIO
from uuid import UUID

from sqlalchemy import func, or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.budget import Budget
from app.models.category import Category
from app.models.enums import FinancialType
from app.models.transaction import Transaction


ZERO = Decimal("0.00")


class ResourceNotFoundError(Exception):
    """Raised when a resource does not exist for the current user."""


class ResourceConflictError(Exception):
    """Raised when a requested operation conflicts with existing data."""


class InvalidFinancialOperationError(Exception):
    """Raised when a financial operation violates a business rule."""


def _next_month(month_start: date) -> date:
    """Return the first day of the month following month_start."""
    if month_start.month == 12:
        return date(month_start.year + 1, 1, 1)
    return date(month_start.year, month_start.month + 1, 1)


def _get_category(
    db: Session,
    user_id: UUID,
    category_id: UUID,
    *,
    include_archived: bool = False,
) -> Category:
    """Resolve a category while enforcing ownership."""
    statement = select(Category).where(
        Category.id == category_id,
        Category.user_id == user_id,
    )
    if not include_archived:
        statement = statement.where(Category.is_archived.is_(False))

    category = db.scalar(statement)
    if category is None:
        raise ResourceNotFoundError("Category not found")
    return category


def list_categories(
    db: Session,
    user_id: UUID,
    *,
    include_archived: bool = False,
) -> list[Category]:
    """Return only categories owned by the authenticated user."""
    statement = select(Category).where(Category.user_id == user_id)
    if not include_archived:
        statement = statement.where(Category.is_archived.is_(False))
    return list(db.scalars(statement.order_by(Category.type, Category.name)).all())


def create_category(
    db: Session,
    user_id: UUID,
    *,
    name: str,
    category_type: FinancialType,
    color: str,
    icon: str,
) -> Category:
    """Create a category owned by the authenticated user."""
    category = Category(
        user_id=user_id,
        name=name,
        type=category_type,
        color=color,
        icon=icon,
    )
    db.add(category)
    try:
        db.commit()
        db.refresh(category)
    except IntegrityError as exc:
        db.rollback()
        raise ResourceConflictError(
            "A category with this name and type already exists"
        ) from exc
    return category


def update_category(
    db: Session,
    user_id: UUID,
    category_id: UUID,
    changes: dict,
) -> Category:
    """Update mutable fields of an owned, active category."""
    category = _get_category(db, user_id, category_id)
    for field, value in changes.items():
        if value is not None:
            setattr(category, field, value)

    try:
        db.commit()
        db.refresh(category)
    except IntegrityError as exc:
        db.rollback()
        raise ResourceConflictError(
            "A category with this name and type already exists"
        ) from exc
    return category


def archive_category(
    db: Session,
    user_id: UUID,
    category_id: UUID,
) -> None:
    """Archive a category without breaking historical references."""
    category = _get_category(db, user_id, category_id)
    category.is_archived = True
    db.commit()


def _validate_category_for_transaction(
    db: Session,
    user_id: UUID,
    category_id: UUID,
    transaction_type: FinancialType,
) -> Category:
    """Require an active category owned by the user with matching type."""
    category = _get_category(db, user_id, category_id)
    if category.type != transaction_type:
        raise InvalidFinancialOperationError(
            "Transaction type must match the selected category type"
        )
    return category


def create_transaction(
    db: Session,
    user_id: UUID,
    data: dict,
) -> Transaction:
    """Create a transaction after validating category ownership and type."""
    _validate_category_for_transaction(
        db, user_id, data["category_id"], data["type"]
    )
    transaction = Transaction(user_id=user_id, **data)
    db.add(transaction)
    db.commit()
    db.refresh(transaction)
    return transaction


def list_transactions(
    db: Session,
    user_id: UUID,
    *,
    limit: int = 20,
    offset: int = 0,
    transaction_type: FinancialType | None = None,
    category_id: UUID | None = None,
    from_date: date | None = None,
    to_date: date | None = None,
    search: str | None = None,
) -> tuple[list[Transaction], int]:
    """Return an owned, filtered and paginated transaction collection."""
    filters = [Transaction.user_id == user_id]

    if transaction_type is not None:
        filters.append(Transaction.type == transaction_type)
    if category_id is not None:
        filters.append(Transaction.category_id == category_id)
    if from_date is not None:
        filters.append(Transaction.transaction_date >= from_date)
    if to_date is not None:
        filters.append(Transaction.transaction_date <= to_date)
    if search:
        pattern = f"%{search.strip()}%"
        filters.append(
            or_(
                Transaction.description.ilike(pattern),
                Transaction.notes.ilike(pattern),
            )
        )

    total = db.scalar(
        select(func.count()).select_from(Transaction).where(*filters)
    ) or 0

    statement = (
        select(Transaction)
        .where(*filters)
        .order_by(
            Transaction.transaction_date.desc(),
            Transaction.created_at.desc(),
        )
        .limit(limit)
        .offset(offset)
    )
    return list(db.scalars(statement).all()), total


def update_transaction(
    db: Session,
    user_id: UUID,
    transaction_id: UUID,
    changes: dict,
) -> Transaction:
    """Update an owned transaction after validating its final category/type."""
    transaction = db.scalar(
        select(Transaction).where(
            Transaction.id == transaction_id,
            Transaction.user_id == user_id,
        )
    )
    if transaction is None:
        raise ResourceNotFoundError("Transaction not found")

    for required_field in ("category_id", "amount", "type", "description", "transaction_date"):
        if required_field in changes and changes[required_field] is None:
            raise InvalidFinancialOperationError(
                f"{required_field} cannot be null"
            )

    final_category_id = changes.get("category_id", transaction.category_id)
    final_type = changes.get("type", transaction.type)

    _validate_category_for_transaction(
        db, user_id, final_category_id, final_type
    )

    for field, value in changes.items():
        setattr(transaction, field, value)

    db.commit()
    db.refresh(transaction)
    return transaction


def delete_transaction(
    db: Session,
    user_id: UUID,
    transaction_id: UUID,
) -> None:
    """Delete an owned transaction."""
    transaction = db.scalar(
        select(Transaction).where(
            Transaction.id == transaction_id,
            Transaction.user_id == user_id,
        )
    )
    if transaction is None:
        raise ResourceNotFoundError("Transaction not found")
    db.delete(transaction)
    db.commit()


def _budget_spent(
    db: Session,
    user_id: UUID,
    category_id: UUID,
    month_start: date,
) -> Decimal:
    """Calculate expense spending for one category and calendar month."""
    total = db.scalar(
        select(func.coalesce(func.sum(Transaction.amount), 0)).where(
            Transaction.user_id == user_id,
            Transaction.category_id == category_id,
            Transaction.type == FinancialType.EXPENSE,
            Transaction.transaction_date >= month_start,
            Transaction.transaction_date < _next_month(month_start),
        )
    )
    return Decimal(total or ZERO)


def _budget_to_read(db: Session, budget: Budget) -> dict:
    """Build a budget response with current utilization."""
    spent = _budget_spent(
        db, budget.user_id, budget.category_id, budget.month_start
    )
    remaining = budget.amount - spent
    utilization = (
        (spent / budget.amount * Decimal("100")).quantize(Decimal("0.01"))
        if budget.amount
        else ZERO
    )
    return {
        "id": budget.id,
        "category_id": budget.category_id,
        "category_name": budget.category.name,
        "amount": budget.amount,
        "spent": spent,
        "remaining": remaining,
        "utilization_percent": utilization,
        "month_start": budget.month_start,
        "created_at": budget.created_at,
        "updated_at": budget.updated_at,
    }


def list_budgets(
    db: Session,
    user_id: UUID,
    month_start: date | None = None,
) -> list[dict]:
    """Return budgets belonging to the user, optionally for one month."""
    statement = (
        select(Budget)
        .where(Budget.user_id == user_id)
        .order_by(Budget.month_start.desc(), Budget.created_at.desc())
    )
    if month_start is not None:
        statement = statement.where(Budget.month_start == month_start)

    budgets = db.scalars(statement).all()
    return [_budget_to_read(db, budget) for budget in budgets]


def create_budget(
    db: Session,
    user_id: UUID,
    *,
    category_id: UUID,
    amount: Decimal,
    month_start: date,
) -> dict:
    """Create a monthly budget for an active expense category."""
    category = _get_category(db, user_id, category_id)
    if category.type != FinancialType.EXPENSE:
        raise InvalidFinancialOperationError(
            "Budgets can only be assigned to expense categories"
        )
    if month_start.day != 1:
        raise InvalidFinancialOperationError(
            "month_start must be the first day of a month"
        )

    budget = Budget(
        user_id=user_id,
        category_id=category_id,
        amount=amount,
        month_start=month_start,
    )
    db.add(budget)
    try:
        db.commit()
        db.refresh(budget)
    except IntegrityError as exc:
        db.rollback()
        raise ResourceConflictError(
            "A budget already exists for this category and month"
        ) from exc
    return _budget_to_read(db, budget)


def update_budget(
    db: Session,
    user_id: UUID,
    budget_id: UUID,
    amount: Decimal,
) -> dict:
    """Update the amount of an owned monthly budget."""
    budget = db.scalar(
        select(Budget).where(
            Budget.id == budget_id,
            Budget.user_id == user_id,
        )
    )
    if budget is None:
        raise ResourceNotFoundError("Budget not found")

    budget.amount = amount
    db.commit()
    db.refresh(budget)
    return _budget_to_read(db, budget)


def delete_budget(
    db: Session,
    user_id: UUID,
    budget_id: UUID,
) -> None:
    """Delete an owned monthly budget."""
    budget = db.scalar(
        select(Budget).where(
            Budget.id == budget_id,
            Budget.user_id == user_id,
        )
    )
    if budget is None:
        raise ResourceNotFoundError("Budget not found")
    db.delete(budget)
    db.commit()


def dashboard_data(
    db: Session,
    user_id: UUID,
    month_start: date,
) -> dict:
    """Calculate monthly totals, category spending and six-month trends."""
    month_end = _next_month(month_start)

    def total_for(kind: FinancialType, start: date, end: date) -> Decimal:
        value = db.scalar(
            select(func.coalesce(func.sum(Transaction.amount), 0)).where(
                Transaction.user_id == user_id,
                Transaction.type == kind,
                Transaction.transaction_date >= start,
                Transaction.transaction_date < end,
            )
        )
        return Decimal(value or ZERO)

    income = total_for(FinancialType.INCOME, month_start, month_end)
    expenses = total_for(FinancialType.EXPENSE, month_start, month_end)
    balance = income - expenses
    savings_rate = (
        (balance / income * Decimal("100")).quantize(Decimal("0.01"))
        if income > ZERO
        else ZERO
    )

    category_rows = db.execute(
        select(
            Category.id,
            Category.name,
            Category.color,
            func.sum(Transaction.amount).label("amount"),
        )
        .join(Transaction, Transaction.category_id == Category.id)
        .where(
            Transaction.user_id == user_id,
            Transaction.type == FinancialType.EXPENSE,
            Transaction.transaction_date >= month_start,
            Transaction.transaction_date < month_end,
        )
        .group_by(Category.id, Category.name, Category.color)
        .order_by(func.sum(Transaction.amount).desc())
    ).all()

    category_spending = [
        {
            "category_id": row.id,
            "category_name": row.name,
            "color": row.color,
            "amount": Decimal(row.amount),
        }
        for row in category_rows
    ]

    trends = []
    trend_months = []
    cursor = month_start
    for _ in range(5):
        year = cursor.year
        month = cursor.month - 1
        if month == 0:
            year -= 1
            month = 12
        cursor = date(year, month, 1)
        trend_months.append(cursor)
    trend_months.reverse()
    trend_months.append(month_start)

    for period in trend_months:
        trends.append(
            {
                "month": period.strftime("%Y-%m"),
                "income": total_for(
                    FinancialType.INCOME, period, _next_month(period)
                ),
                "expenses": total_for(
                    FinancialType.EXPENSE, period, _next_month(period)
                ),
            }
        )

    recent = db.scalars(
        select(Transaction)
        .where(Transaction.user_id == user_id)
        .order_by(
            Transaction.transaction_date.desc(),
            Transaction.created_at.desc(),
        )
        .limit(8)
    ).all()

    return {
        "month_start": month_start,
        "income": income,
        "expenses": expenses,
        "balance": balance,
        "savings_rate": savings_rate,
        "category_spending": category_spending,
        "monthly_trends": trends,
        "recent_transactions": recent,
    }


def export_transactions_csv(
    db: Session,
    user_id: UUID,
    *,
    from_date: date | None = None,
    to_date: date | None = None,
) -> str:
    """Export the user's filtered transactions as CSV text."""
    statement = (
        select(Transaction, Category.name)
        .join(Category, Category.id == Transaction.category_id)
        .where(Transaction.user_id == user_id)
        .order_by(Transaction.transaction_date.desc())
    )
    if from_date is not None:
        statement = statement.where(Transaction.transaction_date >= from_date)
    if to_date is not None:
        statement = statement.where(Transaction.transaction_date <= to_date)

    rows = db.execute(statement).all()
    output = StringIO()
    writer = csv.writer(output)
    writer.writerow(
        [
            "date",
            "type",
            "category",
            "description",
            "amount",
            "payment_method",
            "notes",
        ]
    )
    def safe_cell(value: str) -> str:
        # Spreadsheet applications can interpret leading formula characters.
        # Prefix user-controlled text to prevent CSV formula injection.
        if value.startswith(("\t", "\r")) or value.lstrip().startswith(("=", "+", "-", "@")):
            return "'" + value
        return value

    for transaction, category_name in rows:
        writer.writerow(
            [
                transaction.transaction_date.isoformat(),
                transaction.type.value,
                safe_cell(category_name),
                safe_cell(transaction.description),
                str(transaction.amount),
                safe_cell(transaction.payment_method or ""),
                safe_cell(transaction.notes or ""),
            ]
        )
    return output.getvalue()
