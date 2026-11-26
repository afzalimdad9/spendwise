
"""
FastAPI database dependencies.

Provides request-scoped SQLAlchemy sessions and ensures
that sessions are closed after request processing.
"""

from collections.abc import Generator

from sqlalchemy.orm import Session

from app.db.session import SessionLocal


def get_db() -> Generator[Session, None, None]:
    """
    Provide a database session to an API request.

    The session is always closed after the request finishes.
    Transaction commits and rollbacks are handled explicitly
    by the operation performing database modifications.
    """
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()
