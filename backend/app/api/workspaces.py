# Workspace aur members ki API hai.
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.user import User
from app.schemas.workspace import (
    WorkspaceCreateRequest,
    WorkspaceMemberAddRequest,
)
from app.services.workspace import (
    add_workspace_member,
    create_workspace,
    get_workspace_membership,
    list_user_workspaces,
    list_workspace_members,
    workspace_data,
)


router = APIRouter(
    prefix="/api/v1/workspaces",
    tags=["Workspaces"],
)


@router.post("", status_code=status.HTTP_201_CREATED)
def create_new_workspace(
    data: WorkspaceCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Login user ke liye naya workspace banao."""
    workspace = create_workspace(db, current_user, data)

    return {
        "success": True,
        "message": "Workspace created successfully.",
        "data": {"workspace": workspace},
    }


@router.get("")
def get_my_workspaces(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Login user ke saare workspaces do."""
    workspaces = list_user_workspaces(db, current_user)

    return {
        "success": True,
        "data": {"workspaces": workspaces},
    }


@router.get("/{workspace_id}")
def get_workspace(
    workspace_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Ek workspace do, lekin sirf member ko."""
    workspace, membership = get_workspace_membership(
        db, workspace_id, current_user
    )

    return {
        "success": True,
        "data": {
            "workspace": workspace_data(workspace, membership)
        },
    }


@router.get("/{workspace_id}/members")
def get_workspace_members(
    workspace_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Workspace ke members do."""
    members = list_workspace_members(
        db, workspace_id, current_user
    )

    return {
        "success": True,
        "data": {"members": members},
    }


@router.post(
    "/{workspace_id}/members",
    status_code=status.HTTP_201_CREATED,
)
def add_member(
    workspace_id: str,
    data: WorkspaceMemberAddRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Workspace me naya member add karo."""
    member = add_workspace_member(
        db,
        workspace_id,
        current_user,
        email=data.email,
        role=data.role,
    )

    return {
        "success": True,
        "message": "Member added successfully.",
        "data": {"member": member},
    }