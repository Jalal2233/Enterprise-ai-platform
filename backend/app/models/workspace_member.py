# uuid har membership record ke liye unique ID banata hai.
import uuid
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, String, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


# Ye table user aur workspace ko jodti hai.
class WorkspaceMember(Base):
    __tablename__ = "workspace_members"

    # Ek user ek workspace me sirf ek dafa member ban sakta hai.
    __table_args__ = (
        UniqueConstraint(
            "workspace_id",
            "user_id",
            name="uq_workspace_member_workspace_user",
        ),
    )

    # Har membership record ki unique ID.
    id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4()),
    )

    # Ye membership kis workspace ki hai.
    workspace_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("workspaces.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )

    # Ye membership kis user ki hai.
    user_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("users.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )

    # Role owner, admin, member ya viewer hoga.
    role: Mapped[str] = mapped_column(
        String(20),
        default="member",
        nullable=False,
    )

    # User kab workspace ka member bana.
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    # Membership update hone ka time.
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )