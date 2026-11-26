
"""
Authentication business services.

Handles account registration and credential verification.
HTTP response formatting and status codes belong to API routers.
"""

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.security import hash_password, verify_password
from app.models.user import User


class EmailAlreadyRegisteredError(Exception):
    """Raised when an email address already belongs to an account."""


def register_user(
    db: Session,
    email: str,
    password: str,
) -> User:
    """
    Create a user account with a securely hashed password.

    The database unique constraint remains the final authority
    for preventing duplicate accounts under concurrent requests.
    """

    existing_user = db.scalar(
        select(User).where(User.email == email)
    )

    if existing_user is not None:
        raise EmailAlreadyRegisteredError

    user = User(
        email=email,
        password_hash=hash_password(password),
    )

    db.add(user)

    try:
        db.commit()
        db.refresh(user)
    except IntegrityError as exc:
        db.rollback()
        raise EmailAlreadyRegisteredError from exc

    return user


def authenticate_user(
    db: Session,
    email: str,
    password: str,
) -> User | None:
    """
    Verify account credentials.

    Returns the user only when the account exists, is active,
    and the supplied password matches its stored hash.
    """

    user = db.scalar(
        select(User).where(User.email == email)
    )

    if user is None:
        return None

    if not user.is_active:
        return None

    if not verify_password(password, user.password_hash):
        return None

    return user
