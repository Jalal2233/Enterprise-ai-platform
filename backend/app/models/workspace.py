# uuid har workspace ke liye unique ID banata hai.
import uuid
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, String, func
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


# Ye class database ki workspaces table ko represent karti hai.
class Workspace(Base):
    __tablename__ = "workspaces"

    # Har workspace ki unique ID.
    id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4()),
    )

    # Workspace ka display name, maslan company ka naam.
    name: Mapped[str] = mapped_column(
        String(160),
        nullable=False,
    )

    # URL me use hone wala unique naam, maslan jalal-company.
    slug: Mapped[str] = mapped_column(
        String(180),
        unique=True,
        index=True,
        nullable=False,
    )

    # Workspace banane wala user is ka owner hai.
    # ForeignKey database ko batata hai ke ye ID users table se ayegi.
    owner_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("users.id", ondelete="RESTRICT"),
        index=True,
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