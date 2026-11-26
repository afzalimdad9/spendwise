"""
Authentication request and response schemas.

These schemas validate incoming credentials and define
the public structure of authentication responses.
"""

from pydantic import BaseModel, EmailStr, Field, field_validator


class RegisterRequest(BaseModel):
    """Credentials required to create a new account."""

    email: EmailStr
    password: str = Field(min_length=12, max_length=128)

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value: str) -> str:
        """Normalize email addresses before database lookup."""

        return value.strip().lower()


class LoginRequest(BaseModel):
    """Credentials required to authenticate an account."""

    email: EmailStr
    password: str = Field(min_length=1, max_length=128)

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value: str) -> str:
        """Ensure login uses the same email normalization as registration."""

        return value.strip().lower()


class TokenResponse(BaseModel):
    """Access token returned after successful authentication."""

    access_token: str
    token_type: str = "bearer"
    expires_in: int
