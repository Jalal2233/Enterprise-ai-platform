# FastAPI class import kar rahe hain taake backend application bana saken.
from fastapi import FastAPI


# Ye hamari main backend application hai.
# Title aur version API documentation me nazar ayenge.
app = FastAPI(
    title="Enterprise AI Platform API",
    version="0.1.0",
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
    }