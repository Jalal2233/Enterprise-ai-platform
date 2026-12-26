# Settings ko cache karne ke liye lru_cache use kar rahe hain.
from functools import lru_cache

# File aur folder ke paths handle karne ke liye Path use kar rahe hain.
from pathlib import Path

# Literal se app environment ki allowed values fix kar rahe hain.
from typing import Literal

# Field validation rules dene ke liye hai.
# SecretStr secret value ko print hone se bachata hai.
# field_validator custom validation ke liye use hota hai.
from pydantic import Field, SecretStr, field_validator

# BaseSettings .env file se settings parhta hai.
# SettingsConfigDict us ki configuration deta hai.
from pydantic_settings import BaseSettings, SettingsConfigDict


# Ye file backend/app/core/config.py me hai.
# parents[2] humein backend folder tak le jata hai.
BACKEND_DIR = Path(__file__).resolve().parents[2]


# Ye class backend ki tamam settings ko ek jagah rakhti hai.
class Settings(BaseSettings):
    # Pydantic ko bata rahe hain ke settings backend/.env se parhni hain.
    model_config = SettingsConfigDict(
        env_file=BACKEND_DIR / ".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # App ki basic settings
    app_name: str = "Enterprise AI Platform API"
    app_env: Literal["development", "test", "production"] = "development"
    app_version: str = "0.1.0"

    # Database ka address .env se ayega.
    database_url: str = "sqlite:///./data/app.db"

    # JWT secret lazmi hai, is liye is ki koi default value nahi di.
    jwt_secret_key: SecretStr

    # Token expiry values positive number honi chahiye.
    access_token_expire_minutes: int = Field(default=15, gt=0)
    refresh_token_expire_days: int = Field(default=7, gt=0)

    # Local Ollama server ki settings
    ollama_base_url: str = "http://127.0.0.1:11434"
    ollama_model: str = "llama3.2:latest"

    # Sirf is frontend address ko backend se connect hone denge.
    frontend_origin: str = "http://localhost:3000"

    # Upload size 1 MB se 100 MB ke darmiyan honi chahiye.
    max_upload_size_mb: int = Field(default=20, gt=0, le=100)

    # Ye validator JWT secret ki quality check karta hai.
    @field_validator("jwt_secret_key")
    @classmethod
    def validate_jwt_secret(cls, value: SecretStr) -> SecretStr:
        # Secret ki asal value sirf validation ke liye nikaal rahe hain.
        secret = value.get_secret_value()

        # Example wala secret production ya development me use nahi hona chahiye.
        if secret == "replace-with-a-long-random-secret":
            raise ValueError("JWT_SECRET_KEY ko asal random secret se replace karo")

        # Chhota secret guess karna asaan hota hai.
        if len(secret) < 32:
            raise ValueError("JWT_SECRET_KEY kam az kam 32 characters ka hona chahiye")

        # Validation pass ho jaye to wahi secret wapas kar do.
        return value


# lru_cache settings ko bar bar file se parhne ke bajaye ek dafa bana kar reuse karega.
@lru_cache
def get_settings() -> Settings:
    # Settings object .env file parh kar aur validate karke banega.
    return Settings()
