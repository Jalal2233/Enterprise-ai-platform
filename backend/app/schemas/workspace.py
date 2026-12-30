# Workspace API me ane aur jane wale data ke rules hain.
from pydantic import BaseModel, Field, field_validator


class WorkspaceCreateRequest(BaseModel):
    """Naya workspace banane ke liye sirf naam chahiye."""

    name: str = Field(min_length=2, max_length=160)

    @field_validator("name")
    @classmethod
    def clean_name(cls, value: str) -> str:
        # Naam ke start/end se extra spaces hata do.
        return value.strip()


class WorkspaceResponse(BaseModel):
    """Frontend ko workspace ki safe information bhejo."""

    id: str
    name: str
    slug: str
    owner_id: str
    role: str