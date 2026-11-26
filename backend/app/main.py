
"""
SpendWise API application entry point.

Registers health, authentication, financial management, and
analytics routers and configures structured application logging.
"""

from fastapi import FastAPI

from app.api.auth import router as auth_router
from app.api.finance import (
    analytics_router,
    budgets_router,
    categories_router,
    transactions_router,
)
from app.api.health import router as health_router
from app.core.logging_config import configure_logging


configure_logging()

app = FastAPI(
    title="SpendWise API",
    description="Personal Finance and Expense Intelligence Platform",
    version="0.9.0",
)


@app.get("/", tags=["General"])
async def root():
    """Return basic application information."""
    return {
        "message": "Welcome to SpendWise API",
        "status": "running",
        "version": "0.9.0",
    }


for router in (
    health_router,
    auth_router,
    categories_router,
    transactions_router,
    budgets_router,
    analytics_router,
):
    app.include_router(router, prefix="/api/v1")
