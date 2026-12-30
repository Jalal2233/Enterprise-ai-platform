# Backend ki main entry file hai.
import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.auth import router as auth_router
from app.api.workspaces import router as workspaces_router
from app.core.config import get_settings
from app.core.errors import register_error_handlers
from app.core.middleware import RequestContextMiddleware


# Terminal logs ka format set karo.
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)

# .env se validated settings load karo.
settings = get_settings()

app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
)

# Frontend ko backend se baat karne ki permission do.
# Sirf hamara frontend allowed hai, har website nahi.
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_origin],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Har request ko ID do aur us ka time log karo.
app.add_middleware(RequestContextMiddleware)

# Saare errors ek hi format me bhejo.
register_error_handlers(app)

# Register/login wali API connect karo.
app.include_router(auth_router)

# Workspace wali API connect karo.
app.include_router(workspaces_router)


@app.get("/health")
def health_check():
    """Check karo ke backend chal raha hai ya nahi."""
    return {
        "success": True,
        "service": "enterprise-ai-backend",
        "status": "ok",
        "environment": settings.app_env,
        "version": settings.app_version,
    }