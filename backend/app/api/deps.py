# Protected API ke liye login user check karna hai.
from fastapi import Cookie, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.errors import AppError
from app.core.security import decode_access_token
from app.models.user import User


def get_current_user(
    access_token: str | None = Cookie(default=None),
    db: Session = Depends(get_db),
) -> User:
    """Cookie wala access token check karke login user do."""
    if not access_token:
        raise AppError(
            status_code=401,
            code="AUTHENTICATION_REQUIRED",
            message="Please log in to continue.",
        )

    payload = decode_access_token(access_token)
    if payload is None or not payload.get("sub"):
        raise AppError(
            status_code=401,
            code="INVALID_ACCESS_TOKEN",
            message="Your session has expired. Please log in again.",
        )

    user = db.get(User, payload["sub"])
    if user is None or not user.is_active:
        raise AppError(
            status_code=401,
            code="INVALID_ACCESS_TOKEN",
            message="Your session has expired. Please log in again.",
        )

    return user