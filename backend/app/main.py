
"""
SpendWise API application entry point.

Initializes the FastAPI application and registers
application-level API routers.
"""

from fastapi import FastAPI

from app.api.health import router as health_router

app = FastAPI(
    title="SpendWise API",
    description=(
        "Personal Finance and Expense "
        "Intelligence Platform"
    ),
    version="0.2.0",
)


@app.get("/", tags=["General"])
async def root():
    """
    Return basic application information.

    Returns:
        Application welcome message and status.
    """
    return {
        "message": "Welcome to SpendWise API",
        "status": "running",
    }


app.include_router(
    health_router,
    prefix="/api/v1",
)
