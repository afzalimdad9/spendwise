"""
SpendWise API application entry point.

Initializes FastAPI and registers application-level
routers for health monitoring and authentication.
"""

from fastapi import FastAPI

from app.api.auth import router as auth_router
from app.api.health import router as health_router


app = FastAPI(
    title="SpendWise API",
    description="Personal Finance and Expense Intelligence Platform",
    version="0.4.0",
)


@app.get("/", tags=["General"])
async def root():
    """Return basic application information."""

    return {
        "message": "Welcome to SpendWise API",
        "status": "running",
    }


app.include_router(
    health_router,
    prefix="/api/v1",
)

app.include_router(
    auth_router,
    prefix="/api/v1",
)
