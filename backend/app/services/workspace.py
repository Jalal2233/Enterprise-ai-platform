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



def member_data(user: User, membership: WorkspaceMember) -> dict:
    """Member ka safe data banao."""
    return {
        "user_id": user.id,
        "full_name": user.full_name,
        "email": user.email,
        "role": membership.role,
    }


def list_workspace_members(
    db: Session,
    workspace_id: str,
    current_user: User,
) -> list[dict]:
    """Workspace ke members do, sirf member ko."""
    get_workspace_membership(db, workspace_id, current_user)

    rows = db.execute(
        select(User, WorkspaceMember)
        .join(
            WorkspaceMember,
            WorkspaceMember.user_id == User.id,
        )
        .where(WorkspaceMember.workspace_id == workspace_id)
        .order_by(WorkspaceMember.created_at.asc())
    ).all()

    return [
        member_data(member_user, membership)
        for member_user, membership in rows
    ]


def add_workspace_member(
    db: Session,
    workspace_id: str,
    current_user: User,
    email: str,
    role: str,
) -> dict:
    """Owner ya admin kisi user ko workspace me add kare."""
    get_workspace_membership(
        db,
        workspace_id,
        current_user,
        allowed_roles={"owner", "admin"},
    )

    member_user = db.scalar(
        select(User).where(User.email == email)
    )

    if member_user is None:
        raise AppError(
            status_code=404,
            code="USER_NOT_FOUND",
            message="No account exists with this email.",
        )

    existing_membership = db.scalar(
        select(WorkspaceMember).where(
            WorkspaceMember.workspace_id == workspace_id,
            WorkspaceMember.user_id == member_user.id,
        )
    )

    if existing_membership is not None:
        raise AppError(
            status_code=409,
            code="MEMBER_ALREADY_EXISTS",
            message="This user is already a member of the workspace.",
        )

    membership = WorkspaceMember(
        workspace_id=workspace_id,
        user_id=member_user.id,
        role=role,
    )
    db.add(membership)
    db.commit()

    return member_data(member_user, membership)