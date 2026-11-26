"""
Reusable SQLAlchemy model mixins.

Mixins provide common database columns without duplicating
their definitions across individual model classes.
"""

import uuid
from datetime import datetime

from sqlalchemy import DateTime, Uuid, func
from sqlalchemy.orm import Mapped, mapped_column


class UUIDPrimaryKeyMixin:
    """
    Provides a UUID primary key for database models.

    UUIDs allow records to have globally unique identifiers
    without depending on sequential database-generated IDs.
    """

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )


class TimestampMixin:
    """
    Provides creation and modification timestamps.

    Database-side defaults ensure timestamps are generated
    consistently when records are created.
    """

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )
