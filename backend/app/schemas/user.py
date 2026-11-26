"""
Public user response schemas.

Defines the user information exposed by the API.
Authentication credentials and password hashes are excluded.
"""

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class UserRead(BaseModel):
    """Public representation of an authenticated SpendWise user."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    email: str
    currency_code: str
    is_active: bool
    created_at: datetime
    updated_at: datetime
