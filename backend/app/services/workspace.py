# Workspace banane, dekhne aur permission check karne ki logic hai.
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.errors import AppError
from app.models.user import User
from app.models.workspace import Workspace
from app.models.workspace_member import WorkspaceMember
from app.schemas.workspace import WorkspaceCreateRequest
from app.services.auth import make_workspace_slug


def workspace_data(
    workspace: Workspace, membership: WorkspaceMember
) -> dict:
    """Workspace aur user ka role ek sath wapas do."""
    return {
        "id": workspace.id,
        "name": workspace.name,
        "slug": workspace.slug,
        "owner_id": workspace.owner_id,
        "role": membership.role,
    }


def create_workspace(
    db: Session, user: User, data: WorkspaceCreateRequest
) -> dict:
    """Naya workspace banao aur user ko owner banao."""
    workspace = Workspace(
        name=data.name,
        slug=make_workspace_slug(data.name),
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
    db.commit()
    db.refresh(workspace)

    return workspace_data(workspace, membership)


def list_user_workspaces(db: Session, user: User) -> list[dict]:
    """Sirf woh workspaces do jin ka user member hai."""
    rows = db.execute(
        select(Workspace, WorkspaceMember)
        .join(
            WorkspaceMember,
            WorkspaceMember.workspace_id == Workspace.id,
        )
        .where(WorkspaceMember.user_id == user.id)
        .order_by(Workspace.created_at.desc())
    ).all()

    return [
        workspace_data(workspace, membership)
        for workspace, membership in rows
    ]


def get_workspace_membership(
    db: Session,
    workspace_id: str,
    user: User,
    allowed_roles: set[str] | None = None,
) -> tuple[Workspace, WorkspaceMember]:
    """Check karo user is workspace ka member hai ya nahi."""
    row = db.execute(
        select(Workspace, WorkspaceMember)
        .join(
            WorkspaceMember,
            WorkspaceMember.workspace_id == Workspace.id,
        )
        .where(
            Workspace.id == workspace_id,
            WorkspaceMember.user_id == user.id,
        )
    ).first()

    # Member na ho to workspace ka hona bhi confirm nahi karenge.
    if row is None:
        raise AppError(
            status_code=404,
            code="WORKSPACE_NOT_FOUND",
            message="Workspace not found.",
        )

    workspace, membership = row

    # Kuch kaam sirf khaas roles kar sakenge.
    if allowed_roles is not None and membership.role not in allowed_roles:
        raise AppError(
            status_code=403,
            code="INSUFFICIENT_PERMISSION",
            message="You do not have permission to perform this action.",
        )

    return workspace, membership