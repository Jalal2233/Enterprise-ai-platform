# Password aur login token ki security yahan handle hogi.
import hashlib
import secrets
import uuid
from datetime import UTC, datetime, timedelta
from typing import Any

import jwt
from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerifyMismatchError
from jwt.exceptions import InvalidTokenError

from app.core.config import get_settings


# Ek hi hasher poori application me use hoga.
password_hasher = PasswordHasher()

# JWT sign karne ka algorithm.
JWT_ALGORITHM = "HS256"


def hash_password(password: str) -> str:
    """Asli password ko secure hash me badlo."""
    return password_hasher.hash(password)


def verify_password(password: str, password_hash: str) -> bool:
    """Login par password check karo."""
    try:
        return password_hasher.verify(password_hash, password)
    except (VerifyMismatchError, InvalidHashError):
        return False


def create_access_token(user_id: str) -> str:
    """User ke liye short-time JWT access token banao."""
    settings = get_settings()
    now = datetime.now(UTC)
    expires_at = now + timedelta(
        minutes=settings.access_token_expire_minutes
    )

    payload = {
        # sub matlab ye token kis user ka hai.
        "sub": user_id,
        # type se pata chalta hai ye access token hai.
        "type": "access",
        # iat matlab token kab banaya gaya.
        "iat": now,
        # exp matlab token kab expire hoga.
        "exp": expires_at,
        # jti har token ki unique ID hai.
        "jti": str(uuid.uuid4()),
    }

    return jwt.encode(
        payload,
        settings.jwt_secret_key.get_secret_value(),
        algorithm=JWT_ALGORITHM,
    )


def decode_access_token(token: str) -> dict[str, Any] | None:
    """Access token check karo; ghalat ho to None do."""
    settings = get_settings()

    try:
        payload = jwt.decode(
            token,
            settings.jwt_secret_key.get_secret_value(),
            algorithms=[JWT_ALGORITHM],
        )
    except InvalidTokenError:
        return None

    if payload.get("type") != "access":
        return None

    return payload


def create_refresh_token() -> str:
    """Lamba random refresh token banao."""
    return secrets.token_urlsafe(48)


def hash_refresh_token(token: str) -> str:
    """Database me refresh token ka hash save hoga, asli token nahi."""
    return hashlib.sha256(token.encode("utf-8")).hexdigest()