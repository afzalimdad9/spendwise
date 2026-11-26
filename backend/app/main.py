
"""
SpendWise API application entry point.

This module initializes the FastAPI application
and defines the root API endpoints.
"""

from fastapi import FastAPI

app = FastAPI(
    title="SpendWise API",
    description=(
        "Personal Finance and Expense "
        "Intelligence Platform"
    ),
    version="0.1.0",
)


@app.get("/", tags=["General"])
async def root():
    """
    Return basic application information.

    Returns:
        A welcome message and application status.
    """
    return {
        "message": "Welcome to SpendWise API",
        "status": "running",
    }
