
"""
Application health endpoints.

Separates process liveness from database readiness so container
orchestration can distinguish a running process from a ready service.
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.db.dependencies import get_db


router = APIRouter(tags=["Health"])


@router.get("/health/live")
def liveness_check():
    """Confirm that the API process is responding."""
    return {"status": "alive"}


@router.get("/health/ready")
def readiness_check(db: Session = Depends(get_db)):
    """Confirm that PostgreSQL is reachable and ready for requests."""
    try:
        db.execute(text("SELECT 1"))
        return {"status": "ready", "database": "connected"}
    except SQLAlchemyError as exc:
        raise HTTPException(
            status_code=503,
            detail={"status": "not_ready", "database": "disconnected"},
        ) from exc


@router.get("/health")
def health_check(db: Session = Depends(get_db)):
    """Backward-compatible combined application and database check."""
    try:
        db.execute(text("SELECT 1"))
        return {"status": "healthy", "database": "connected"}
    except SQLAlchemyError as exc:
        raise HTTPException(
            status_code=503,
            detail={"status": "unhealthy", "database": "disconnected"},
        ) from exc
