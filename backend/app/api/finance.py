
"""
Financial API routes.

Exposes user-scoped category, transaction, budget, dashboard,
and CSV export endpoints. Ownership is always derived from the
verified access token, never from client-supplied user IDs.
"""

from datetime import date
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user
from app.db.dependencies import get_db
from app.models.enums import FinancialType
from app.models.user import User
from app.schemas.finance import (
    BudgetCreate,
    BudgetRead,
    BudgetUpdate,
    CategoryCreate,
    CategoryRead,
    CategoryUpdate,
    DashboardRead,
    TransactionCreate,
    TransactionPage,
    TransactionRead,
    TransactionUpdate,
)
from app.services import finance


categories_router = APIRouter(prefix="/categories", tags=["Categories"])
transactions_router = APIRouter(prefix="/transactions", tags=["Transactions"])
budgets_router = APIRouter(prefix="/budgets", tags=["Budgets"])
analytics_router = APIRouter(prefix="/analytics", tags=["Analytics"])


def _raise_service_error(exc: Exception) -> None:
    """Translate service-layer errors into stable HTTP responses."""
    if isinstance(exc, finance.ResourceNotFoundError):
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    if isinstance(exc, finance.ResourceConflictError):
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    if isinstance(exc, finance.InvalidFinancialOperationError):
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    raise exc


@categories_router.get("", response_model=list[CategoryRead])
def get_categories(
    include_archived: bool = False,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List categories belonging to the authenticated user."""
    return finance.list_categories(
        db, current_user.id, include_archived=include_archived
    )


@categories_router.post(
    "", response_model=CategoryRead, status_code=status.HTTP_201_CREATED
)
def post_category(
    payload: CategoryCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Create a category for the authenticated user."""
    try:
        return finance.create_category(
            db,
            current_user.id,
            name=payload.name,
            category_type=payload.type,
            color=payload.color,
            icon=payload.icon,
        )
    except (
        finance.ResourceConflictError,
        finance.ResourceNotFoundError,
        finance.InvalidFinancialOperationError,
    ) as exc:
        _raise_service_error(exc)


@categories_router.patch("/{category_id}", response_model=CategoryRead)
def patch_category(
    category_id: UUID,
    payload: CategoryUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Update an owned category's display properties."""
    try:
        return finance.update_category(
            db,
            current_user.id,
            category_id,
            payload.model_dump(exclude_unset=True),
        )
    except (
        finance.ResourceConflictError,
        finance.ResourceNotFoundError,
        finance.InvalidFinancialOperationError,
    ) as exc:
        _raise_service_error(exc)


@categories_router.delete(
    "/{category_id}", status_code=status.HTTP_204_NO_CONTENT
)
def delete_category(
    category_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Archive an owned category while preserving its history."""
    try:
        finance.archive_category(db, current_user.id, category_id)
    except finance.ResourceNotFoundError as exc:
        _raise_service_error(exc)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@transactions_router.get("", response_model=TransactionPage)
def get_transactions(
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    transaction_type: FinancialType | None = Query(default=None, alias="type"),
    category_id: UUID | None = None,
    from_date: date | None = None,
    to_date: date | None = None,
    search: str | None = Query(default=None, max_length=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List, filter, and paginate the authenticated user's transactions."""
    if from_date and to_date and from_date > to_date:
        raise HTTPException(
            status_code=422,
            detail="from_date cannot be later than to_date",
        )

    items, total = finance.list_transactions(
        db,
        current_user.id,
        limit=limit,
        offset=offset,
        transaction_type=transaction_type,
        category_id=category_id,
        from_date=from_date,
        to_date=to_date,
        search=search,
    )
    return {
        "items": items,
        "total": total,
        "limit": limit,
        "offset": offset,
    }


@transactions_router.post(
    "", response_model=TransactionRead, status_code=status.HTTP_201_CREATED
)
def post_transaction(
    payload: TransactionCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Record an income or expense for the authenticated user."""
    try:
        return finance.create_transaction(
            db, current_user.id, payload.model_dump()
        )
    except (
        finance.ResourceConflictError,
        finance.ResourceNotFoundError,
        finance.InvalidFinancialOperationError,
    ) as exc:
        _raise_service_error(exc)


@transactions_router.patch(
    "/{transaction_id}", response_model=TransactionRead
)
def patch_transaction(
    transaction_id: UUID,
    payload: TransactionUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Update an owned transaction."""
    try:
        return finance.update_transaction(
            db,
            current_user.id,
            transaction_id,
            payload.model_dump(exclude_unset=True),
        )
    except (
        finance.ResourceConflictError,
        finance.ResourceNotFoundError,
        finance.InvalidFinancialOperationError,
    ) as exc:
        _raise_service_error(exc)


@transactions_router.delete(
    "/{transaction_id}", status_code=status.HTTP_204_NO_CONTENT
)
def remove_transaction(
    transaction_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Delete an owned transaction."""
    try:
        finance.delete_transaction(db, current_user.id, transaction_id)
    except finance.ResourceNotFoundError as exc:
        _raise_service_error(exc)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@budgets_router.get("", response_model=list[BudgetRead])
def get_budgets(
    month_start: date | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List budgets, optionally filtered by month start."""
    if month_start is not None and month_start.day != 1:
        raise HTTPException(
            status_code=422,
            detail="month_start must be the first day of a month",
        )
    return finance.list_budgets(db, current_user.id, month_start)


@budgets_router.post(
    "", response_model=BudgetRead, status_code=status.HTTP_201_CREATED
)
def post_budget(
    payload: BudgetCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Create a monthly budget for an expense category."""
    try:
        return finance.create_budget(
            db,
            current_user.id,
            category_id=payload.category_id,
            amount=payload.amount,
            month_start=payload.month_start,
        )
    except (
        finance.ResourceConflictError,
        finance.ResourceNotFoundError,
        finance.InvalidFinancialOperationError,
    ) as exc:
        _raise_service_error(exc)


@budgets_router.patch("/{budget_id}", response_model=BudgetRead)
def patch_budget(
    budget_id: UUID,
    payload: BudgetUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Update an owned monthly budget's allocation."""
    try:
        return finance.update_budget(
            db, current_user.id, budget_id, payload.amount
        )
    except finance.ResourceNotFoundError as exc:
        _raise_service_error(exc)


@budgets_router.delete("/{budget_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_budget(
    budget_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Delete an owned monthly budget."""
    try:
        finance.delete_budget(db, current_user.id, budget_id)
    except finance.ResourceNotFoundError as exc:
        _raise_service_error(exc)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@analytics_router.get("/dashboard", response_model=DashboardRead)
def get_dashboard(
    month_start: date | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Return monthly financial totals and recent activity."""
    selected_month = month_start or date.today().replace(day=1)
    if selected_month.day != 1:
        raise HTTPException(
            status_code=422,
            detail="month_start must be the first day of a month",
        )
    return finance.dashboard_data(db, current_user.id, selected_month)


@analytics_router.get("/export.csv")
def export_csv(
    from_date: date | None = None,
    to_date: date | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Download the authenticated user's transactions as CSV."""
    if from_date and to_date and from_date > to_date:
        raise HTTPException(
            status_code=422,
            detail="from_date cannot be later than to_date",
        )
    content = finance.export_transactions_csv(
        db,
        current_user.id,
        from_date=from_date,
        to_date=to_date,
    )
    return Response(
        content=content,
        media_type="text/csv",
        headers={
            "Content-Disposition": 'attachment; filename="spendwise-transactions.csv"'
        },
    )
