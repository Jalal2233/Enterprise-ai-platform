# uuid har user ke liye unique ID banata hai.
import uuid
from datetime import datetime

from sqlalchemy import Boolean, DateTime, String, func
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


# Ye class database ki users table ko represent karti hai.
class User(Base):
    __tablename__ = "users"

    # Har user ki unique ID.
    id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4()),
    )

    # Email login ke liye use hoga, is liye duplicate allowed nahi.
    email: Mapped[str] = mapped_column(
        String(320),
        unique=True,
        index=True,
        nullable=False,
    )

    # User ka display name.
    full_name: Mapped[str] = mapped_column(
        String(120),
        nullable=False,
    )

    # Yahan asli password nahi, sirf secure hash save hoga.
    password_hash: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    # False ho to user login nahi kar sakega.
    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False,
    )

    # Email verification complete hone par True hoga.
    is_email_verified: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        nullable=False,
    )

    # Record banne ka time database khud save karega.
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    # Record update hone par ye time update hoga.
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )