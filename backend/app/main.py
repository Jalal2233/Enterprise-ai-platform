# FastAPI class import kar rahe hain taake backend application bana saken.
from fastapi import FastAPI

# Backend settings load karne wala function import kar rahe hain.
from app.core.config import get_settings


# .env file se settings load aur validate kar rahe hain.
settings = get_settings()


# App ka naam aur version ab settings se ayenge, hardcode nahi honge.
app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
)


# Ye health endpoint batata hai ke backend server chal raha hai.
# Browser ya monitoring tool isay check kar sakta hai.
@app.get("/health")
def health_check():
    # Python dictionary FastAPI khud JSON response me convert kar dega.
    return {
        "success": True,
        "service": "enterprise-ai-backend",
        "status": "ok",
        "environment": settings.app_env,
        "version": settings.app_version,
    }