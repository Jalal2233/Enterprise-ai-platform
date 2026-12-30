# Workspace API ke data rules hain.
from typing import Literal

from pydantic import BaseModel, EmailStr, Field, field_validator


class WorkspaceCreateRequest(BaseModel):
    """Naya workspace banane ka data."""

    name: str = Field(min_length=2, max_length=160)

    @field_validator("name")
    @classmethod
    def clean_name(cls, value: str) -> str:
        """Name ke extra spaces hatao."""
        return value.strip()


class WorkspaceResponse(BaseModel):
    """Frontend ko bhejne wala safe workspace data."""

    id: str
    name: str
    slug: str
    owner_id: str
    role: str


class WorkspaceMemberAddRequest(BaseModel):
    """Workspace me member add karne ka data."""

    email: EmailStr
    role: Literal["admin", "member", "viewer"] = "member"

    @field_validator("email")
    @classmethod
    def clean_email(cls, value: str) -> str:
        """Email ko chhoti letters me karo."""
        return value.strip().lower()


class WorkspaceMemberResponse(BaseModel):
    """Frontend ko bhejne wala safe member data."""

    user_id: str
    full_name: str
    email: EmailStr
    role: str