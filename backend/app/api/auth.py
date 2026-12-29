# Register, login, refresh, logout aur current user ki API.
from fastapi import APIRouter, Cookie, Depends, Response, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.config import get_settings
from app.core.database import get_db
from app.core.errors import AppError
from app.models.user import User
from app.schemas.auth import LoginRequest, RegisterRequest, UserResponse
from app.services.auth import (
    authenticate_user,
    create_login_tokens,
    refresh_login_tokens,
    register_user,
    revoke_refresh_token,
)


router = APIRouter(prefix="/api/v1/auth", tags=["Authentication"])


def user_data(user: User) -> dict:
    """Frontend ko sirf safe user data bhejo."""
    return UserResponse(
        id=user.id,
        full_name=user.full_name,
        email=user.email,
        is_email_verified=user.is_email_verified,
    ).model_dump()


def set_login_cookies(
    response: Response,
    access_token: str,
    refresh_token: str,
) -> None:
    """Tokens ko secure httpOnly cookies me rakho."""
    settings = get_settings()
    secure_cookie = settings.app_env == "production"

    response.set_cookie(
        key="access_token",
        value=access_token,
        max_age=settings.access_token_expire_minutes * 60,
        httponly=True,
        secure=secure_cookie,
        samesite="lax",
        path="/",
    )
    response.set_cookie(
        key="refresh_token",
        value=refresh_token,
        max_age=settings.refresh_token_expire_days * 24 * 60 * 60,
        httponly=True,
        secure=secure_cookie,
        samesite="lax",
        # Refresh token sirf auth API par jayega.
        path="/api/v1/auth",
    )


def clear_login_cookies(response: Response) -> None:
    """Logout par dono cookies delete karo."""
    response.delete_cookie(key="access_token", path="/")
    response.delete_cookie(
        key="refresh_token",
        path="/api/v1/auth",
    )


@router.post("/register", status_code=status.HTTP_201_CREATED)
def register(
    data: RegisterRequest,
    response: Response,
    db: Session = Depends(get_db),
):
    """Naya account banao aur foran login kar do."""
    user = register_user(db, data)
    access_token, refresh_token = create_login_tokens(db, user)
    set_login_cookies(response, access_token, refresh_token)

    return {
        "success": True,
        "message": "Account created successfully.",
        "data": {"user": user_data(user)},
    }


@router.post("/login")
def login(
    data: LoginRequest,
    response: Response,
    db: Session = Depends(get_db),
):
    """Email aur password se login karo."""
    user = authenticate_user(db, data)
    access_token, refresh_token = create_login_tokens(db, user)
    set_login_cookies(response, access_token, refresh_token)

    return {
        "success": True,
        "message": "Logged in successfully.",
        "data": {"user": user_data(user)},
    }


@router.post("/refresh")
def refresh(
    response: Response,
    refresh_token: str | None = Cookie(default=None),
    db: Session = Depends(get_db),
):
    """Refresh token se naye login tokens banao."""
    if not refresh_token:
        raise AppError(
            status_code=401,
            code="INVALID_REFRESH_TOKEN",
            message="Your session has expired. Please log in again.",
        )

    user, access_token, new_refresh_token = refresh_login_tokens(
        db, refresh_token
    )
    set_login_cookies(response, access_token, new_refresh_token)

    return {
        "success": True,
        "message": "Session refreshed successfully.",
        "data": {"user": user_data(user)},
    }


@router.post("/logout")
def logout(
    response: Response,
    refresh_token: str | None = Cookie(default=None),
    db: Session = Depends(get_db),
):
    """Refresh token band karke cookies delete karo."""
    if refresh_token:
        revoke_refresh_token(db, refresh_token)

    clear_login_cookies(response)

    return {
        "success": True,
        "message": "Logged out successfully.",
    }


@router.get("/me")
def me(current_user: User = Depends(get_current_user)):
    """Login user ki safe information do."""
    return {
        "success": True,
        "data": {"user": user_data(current_user)},
    }