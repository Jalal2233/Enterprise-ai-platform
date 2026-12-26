# Backend logs ka format set karne ke liye logging import kar rahe hain.
import logging

# FastAPI class import kar rahe hain taake backend application bana saken.
from fastapi import FastAPI

# Backend settings load karne wala function import kar rahe hain.
from app.core.config import get_settings

# Central error handlers register karne wala function import kar rahe hain.
from app.core.errors import register_error_handlers

# Har request ko ID dene aur log karne wala middleware import kar rahe hain.
from app.core.middleware import RequestContextMiddleware


# Logs me time, level, logger ka naam aur message nazar ayega.
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)


# .env file se settings load aur validate kar rahe hain.
settings = get_settings()


# App ka naam aur version settings se ayenge, hardcode nahi honge.
app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
)


# Har request par request ID aur monitoring middleware chalega.
app.add_middleware(RequestContextMiddleware)


# Tamam errors ek hi safe format me user ko jayenge.
register_error_handlers(app)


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