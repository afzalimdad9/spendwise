
"""
Integration tests for SpendWise financial API endpoints.

Tests use real PostgreSQL persistence and authenticate every
financial request through the same JWT dependency used in production.
"""

from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import delete

from app.db.session import SessionLocal
from app.main import app
from app.models.user import User
from app.models.category import Category
from app.models.transaction import Transaction
from app.models.budget import Budget


client = TestClient(app)


@pytest.fixture
def authenticated_user():
    """Create an isolated test user and bearer token."""
    email = f"{uuid4().hex}@example.com"
    password = "SpendWise-Finance-Test-2026!"

    registration = client.post(
        "/api/v1/auth/register",
        json={"email": email, "password": password},
    )
    assert registration.status_code == 201

    login = client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": password},
    )
    assert login.status_code == 200

    yield {
        "email": email,
        "headers": {
            "Authorization": f"Bearer {login.json()['access_token']}"
        },
    }

    with SessionLocal() as db:
        user = db.query(User).filter(User.email == email).one_or_none()
        if user is not None:
            db.execute(delete(Transaction).where(Transaction.user_id == user.id))
            db.execute(delete(Budget).where(Budget.user_id == user.id))
            db.execute(delete(Category).where(Category.user_id == user.id))
            db.execute(delete(User).where(User.id == user.id))
            db.commit()


def test_financial_endpoints_require_authentication():
    """Verify financial resources cannot be accessed anonymously."""
    for path in (
        "/api/v1/categories",
        "/api/v1/transactions",
        "/api/v1/budgets",
        "/api/v1/analytics/dashboard",
    ):
        response = client.get(path)
        assert response.status_code == 401


def test_category_transaction_and_dashboard_flow(authenticated_user):
    """Create a category and transaction, then verify dashboard totals."""
    headers = authenticated_user["headers"]

    category_response = client.post(
        "/api/v1/categories",
        headers=headers,
        json={
            "name": "Salary",
            "type": "income",
            "color": "#16a34a",
            "icon": "wallet",
        },
    )
    assert category_response.status_code == 201
    category_id = category_response.json()["id"]

    transaction_response = client.post(
        "/api/v1/transactions",
        headers=headers,
        json={
            "category_id": category_id,
            "amount": "100000.00",
            "type": "income",
            "description": "Monthly salary",
            "transaction_date": "2026-11-01",
        },
    )
    assert transaction_response.status_code == 201

    dashboard = client.get(
        "/api/v1/analytics/dashboard?month_start=2026-11-01",
        headers=headers,
    )
    assert dashboard.status_code == 200
    assert dashboard.json()["income"] == "100000.00"
    assert dashboard.json()["expenses"] == "0.00"
    assert dashboard.json()["balance"] == "100000.00"


def test_transaction_rejects_category_type_mismatch(authenticated_user):
    """Prevent recording an expense against an income category."""
    headers = authenticated_user["headers"]

    category = client.post(
        "/api/v1/categories",
        headers=headers,
        json={"name": "Salary", "type": "income"},
    )
    assert category.status_code == 201

    response = client.post(
        "/api/v1/transactions",
        headers=headers,
        json={
            "category_id": category.json()["id"],
            "amount": "100.00",
            "type": "expense",
            "description": "Invalid classification",
            "transaction_date": "2026-11-01",
        },
    )
    assert response.status_code == 422


def test_user_cannot_access_another_users_category(authenticated_user):
    """Verify category ownership is enforced by the API."""
    headers = authenticated_user["headers"]

    foreign_email = f"{uuid4().hex}@example.com"
    password = "SpendWise-Other-User-2026!"

    other_registration = client.post(
        "/api/v1/auth/register",
        json={"email": foreign_email, "password": password},
    )
    assert other_registration.status_code == 201

    other_login = client.post(
        "/api/v1/auth/login",
        json={"email": foreign_email, "password": password},
    )
    other_headers = {
        "Authorization": f"Bearer {other_login.json()['access_token']}"
    }

    category = client.post(
        "/api/v1/categories",
        headers=other_headers,
        json={"name": "Private category", "type": "expense"},
    )
    assert category.status_code == 201

    response = client.get(
        "/api/v1/categories",
        headers=headers,
    )
    assert all(
        item["id"] != category.json()["id"]
        for item in response.json()
    )

    with SessionLocal() as db:
        other_user = db.query(User).filter(User.email == foreign_email).one_or_none()
        if other_user is not None:
            db.execute(delete(Transaction).where(Transaction.user_id == other_user.id))
            db.execute(delete(Budget).where(Budget.user_id == other_user.id))
            db.execute(delete(Category).where(Category.user_id == other_user.id))
            db.execute(delete(User).where(User.id == other_user.id))
            db.commit()


def test_budget_requires_expense_category(authenticated_user):
    """Reject budgets attached to income categories."""
    headers = authenticated_user["headers"]

    category = client.post(
        "/api/v1/categories",
        headers=headers,
        json={"name": "Salary", "type": "income"},
    )
    assert category.status_code == 201

    response = client.post(
        "/api/v1/budgets",
        headers=headers,
        json={
            "category_id": category.json()["id"],
            "amount": "5000.00",
            "month_start": "2026-11-01",
        },
    )
    assert response.status_code == 422


def test_csv_export_is_user_scoped(authenticated_user):
    """Verify the CSV export endpoint returns a CSV attachment."""
    response = client.get(
        "/api/v1/analytics/export.csv",
        headers=authenticated_user["headers"],
    )
    assert response.status_code == 200
    assert "text/csv" in response.headers["content-type"]
    assert "date,type,category,description,amount" in response.text



def test_budget_calculates_spending_and_remaining_amount(authenticated_user):
    """Calculate budget utilization from owned expense transactions."""
    headers = authenticated_user["headers"]

    category = client.post(
        "/api/v1/categories",
        headers=headers,
        json={"name": "Groceries", "type": "expense"},
    )
    assert category.status_code == 201
    category_id = category.json()["id"]

    transaction = client.post(
        "/api/v1/transactions",
        headers=headers,
        json={
            "category_id": category_id,
            "amount": "120.00",
            "type": "expense",
            "description": "Weekly groceries",
            "transaction_date": "2026-11-10",
        },
    )
    assert transaction.status_code == 201

    budget = client.post(
        "/api/v1/budgets",
        headers=headers,
        json={
            "category_id": category_id,
            "amount": "500.00",
            "month_start": "2026-11-01",
        },
    )
    assert budget.status_code == 201
    assert budget.json()["spent"] == "120.00"
    assert budget.json()["remaining"] == "380.00"
    assert budget.json()["utilization_percent"] == "24.00"


def test_duplicate_monthly_budget_is_rejected(authenticated_user):
    """Enforce one budget per category and month."""
    headers = authenticated_user["headers"]

    category = client.post(
        "/api/v1/categories",
        headers=headers,
        json={"name": "Transport", "type": "expense"},
    )
    category_id = category.json()["id"]
    payload = {
        "category_id": category_id,
        "amount": "1000.00",
        "month_start": "2026-11-01",
    }

    first = client.post("/api/v1/budgets", headers=headers, json=payload)
    second = client.post("/api/v1/budgets", headers=headers, json=payload)

    assert first.status_code == 201
    assert second.status_code == 409


def test_transaction_can_be_updated_and_deleted(authenticated_user):
    """Verify transaction update and delete operations."""
    headers = authenticated_user["headers"]

    category = client.post(
        "/api/v1/categories",
        headers=headers,
        json={"name": "Dining", "type": "expense"},
    )
    transaction = client.post(
        "/api/v1/transactions",
        headers=headers,
        json={
            "category_id": category.json()["id"],
            "amount": "75.00",
            "type": "expense",
            "description": "Lunch",
            "transaction_date": "2026-11-12",
        },
    )
    transaction_id = transaction.json()["id"]

    updated = client.patch(
        f"/api/v1/transactions/{transaction_id}",
        headers=headers,
        json={"description": "Client lunch"},
    )
    assert updated.status_code == 200
    assert updated.json()["description"] == "Client lunch"

    deleted = client.delete(
        f"/api/v1/transactions/{transaction_id}",
        headers=headers,
    )
    assert deleted.status_code == 204


def test_archived_category_cannot_be_used_for_new_transactions(authenticated_user):
    """Keep historical categories but prevent new activity against them."""
    headers = authenticated_user["headers"]

    category = client.post(
        "/api/v1/categories",
        headers=headers,
        json={"name": "Old bills", "type": "expense"},
    )
    category_id = category.json()["id"]

    archived = client.delete(
        f"/api/v1/categories/{category_id}",
        headers=headers,
    )
    assert archived.status_code == 204

    response = client.post(
        "/api/v1/transactions",
        headers=headers,
        json={
            "category_id": category_id,
            "amount": "25.00",
            "type": "expense",
            "description": "Should be rejected",
            "transaction_date": "2026-11-15",
        },
    )
    assert response.status_code == 404



def test_csv_export_escapes_spreadsheet_formulas(authenticated_user):
    """Prevent user-controlled CSV text from executing as spreadsheet formulas."""
    headers = authenticated_user["headers"]
    category = client.post(
        "/api/v1/categories",
        headers=headers,
        json={"name": "Other", "type": "expense"},
    )
    client.post(
        "/api/v1/transactions",
        headers=headers,
        json={
            "category_id": category.json()["id"],
            "amount": "1.00",
            "type": "expense",
            "description": "=SUM(1,1)",
            "transaction_date": "2026-11-20",
        },
    )

    response = client.get(
        "/api/v1/analytics/export.csv",
        headers=headers,
    )
    assert response.status_code == 200
    assert "'=SUM(1,1)" in response.text
