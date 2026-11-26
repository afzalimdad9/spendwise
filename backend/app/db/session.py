
"""
SQLAlchemy database infrastructure.

This module creates the database engine and provides
a reusable session factory for application services.
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core.config import get_settings

settings = get_settings()

# The engine manages the application's database connection pool.
engine = create_engine(
    settings.database_url,
    pool_pre_ping=True,
    echo=settings.app_env == "development",
)

# Each request or independent operation should use its own session.
SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False,
)
