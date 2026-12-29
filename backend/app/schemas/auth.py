# Schema matlab API me aane wale data ke rules.
from pydantic import BaseModel, EmailStr, Field, field_validator


class RegisterRequest(BaseModel):
    """Register ke time user ye data bhejega."""

    full_name: str = Field(min_length=2, max_length=120)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)

    @field_validator("full_name")
    @classmethod
    def clean_full_name(cls, value: str) -> str:
        # Naam ke start/end se extra spaces hata do.
        return value.strip()

    @field_validator("email")
    @classmethod
    def clean_email(cls, value: str) -> str:
        # Email hamesha small letters me save hoga.
        return value.strip().lower()


class LoginRequest(BaseModel):
    """Login ke time user ye data bhejega."""

    email: EmailStr
    password: str = Field(min_length=1, max_length=128)

    @field_validator("email")
    @classmethod
    def clean_email(cls, value: str) -> str:
        return value.strip().lower()


class UserResponse(BaseModel):
    """Frontend ko user ki sirf safe information bhejni hai."""

    id: str
    full_name: str
    email: EmailStr
    is_email_verified: bool