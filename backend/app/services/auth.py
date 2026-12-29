# Register, login aur refresh token ki asal logic yahan hai.
import re
import uuid
from datetime import UTC, datetime, timedelta

from sqlalchemy import select, update
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.errors import AppError
from app.core.security import (
    create_access_token,
    create_refresh_token,
    hash_password,
    hash_refresh_token,
    verify_password,
)
from app.models.refresh_token import RefreshToken
from app.models.user import User
from app.models.workspace import Workspace
from app.models.workspace_member import WorkspaceMember
from app.schemas.auth import LoginRequest, RegisterRequest


def make_workspace_slug(full_name: str) -> str:
    """Naam se URL-friendly unique slug banao."""
    base_slug = re.sub(r"[^a-z0-9]+", "-", full_name.lower()).strip("-")
    if not base_slug:
        base_slug = "workspace"

    # Akhir me random hissa hai taake slug duplicate na ho.
    return f"{base_slug}-{uuid.uuid4().hex[:8]}"


def register_user(db: Session, data: RegisterRequest) -> User:
    """Naya user, us ka workspace aur owner membership banao."""
    existing_user = db.scalar(
        select(User).where(User.email == data.email)
    )
    if existing_user is not None:
        raise AppError(
            status_code=409,
            code="EMAIL_ALREADY_EXISTS",
            message="An account with this email already exists. Please log in.",
        )

    user = User(
        full_name=data.full_name,
        email=data.email,
        password_hash=hash_password(data.password),
    )
    db.add(user)
    db.flush()

    workspace = Workspace(
        name=f"{data.full_name}'s Workspace",
        slug=make_workspace_slug(data.full_name),
        owner_id=user.id,
    )
    db.add(workspace)
    db.flush()

    membership = WorkspaceMember(
        workspace_id=workspace.id,
        user_id=user.id,
        role="owner",
    )
    db.add(membership)

    # Teeno cheezen ek sath save hongi.
    db.commit()
    db.refresh(user)
    return user


def authenticate_user(db: Session, data: LoginRequest) -> User:
    """Email aur password check karke user wapas do."""
    user = db.scalar(select(User).where(User.email == data.email))

    # Email ghalat ho ya password, message ek hi rakhenge.
    if user is None or not verify_password(
        data.password, user.password_hash
    ):
        raise AppError(
            status_code=401,
            code="INVALID_CREDENTIALS",
            message="Invalid email or password.",
        )

    if not user.is_active:
        raise AppError(
            status_code=403,
            code="ACCOUNT_DISABLED",
            message="This account is disabled.",
        )

    return user


def create_login_tokens(
    db: Session, user: User
) -> tuple[str, str]:
    """Access token aur refresh token banao."""
    settings = get_settings()

    access_token = create_access_token(user.id)
    refresh_token = create_refresh_token()

    refresh_record = RefreshToken(
        user_id=user.id,
        # Database me asli refresh token nahi, sirf hash jayega.
        token_hash=hash_refresh_token(refresh_token),
        expires_at=datetime.now(UTC)
        + timedelta(days=settings.refresh_token_expire_days),
    )
    db.add(refresh_record)
    db.commit()

    return access_token, refresh_token


def refresh_login_tokens(
    db: Session, refresh_token: str
) -> tuple[User, str, str]:
    """Purana refresh token band karke naye tokens do."""
    token_hash = hash_refresh_token(refresh_token)
    record = db.scalar(
        select(RefreshToken).where(
            RefreshToken.token_hash == token_hash
        )
    )

    if record is None:
        raise AppError(
            status_code=401,
            code="INVALID_REFRESH_TOKEN",
            message="Your session has expired. Please log in again.",
        )

    now = datetime.now(UTC)
    expires_at = record.expires_at
    if expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=UTC)

    # Agar purana revoked token dobara use ho, saare sessions band karo.
    if record.revoked_at is not None:
        db.execute(
            update(RefreshToken)
            .where(
                RefreshToken.user_id == record.user_id,
                RefreshToken.revoked_at.is_(None),
            )
            .values(revoked_at=now)
        )
        db.commit()
        raise AppError(
            status_code=401,
            code="INVALID_REFRESH_TOKEN",
            message="Your session has expired. Please log in again.",
        )

    if expires_at <= now:
        raise AppError(
            status_code=401,
            code="INVALID_REFRESH_TOKEN",
            message="Your session has expired. Please log in again.",
        )

    user = db.get(User, record.user_id)
    if user is None or not user.is_active:
        raise AppError(
            status_code=401,
            code="INVALID_REFRESH_TOKEN",
            message="Your session has expired. Please log in again.",
        )

    # Purana token ab dobara use nahi hoga.
    record.revoked_at = now
    db.flush()

    access_token, new_refresh_token = create_login_tokens(db, user)
    return user, access_token, new_refresh_token


def revoke_refresh_token(db: Session, refresh_token: str) -> None:
    """Logout par refresh token band kar do."""
    record = db.scalar(
        select(RefreshToken).where(
            RefreshToken.token_hash == hash_refresh_token(refresh_token)
        )
    )

    if record is not None and record.revoked_at is None:
        record.revoked_at = datetime.now(UTC)
        db.commit()