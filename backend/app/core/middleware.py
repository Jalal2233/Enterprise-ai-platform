# Backend logs likhne ke liye logging module use kar rahe hain.
import logging

# Request ka response time measure karne ke liye time use kar rahe hain.
import time

# Har request ke liye unique ID banane ke liye uuid use kar rahe hain.
import uuid

# Request ki information parhne ke liye Request class chahiye.
from fastapi import Request

# Middleware banane ke liye BaseHTTPMiddleware use kar rahe hain.
from starlette.middleware.base import BaseHTTPMiddleware


# Is logger ka naam backend logs me nazar ayega.
logger = logging.getLogger("enterprise_ai_backend")


# Ye middleware har request ko ID dega aur us ka time log karega.
class RequestContextMiddleware(BaseHTTPMiddleware):
    # Ye function har request par chalega.
    async def dispatch(self, request: Request, call_next):
        # Agar frontend ne pehle se request ID bheji hai to wahi use karo.
        # Warna backend khud nayi unique ID banayega.
        request_id = request.headers.get("X-Request-ID") or str(uuid.uuid4())

        # Request ID ko request ke sath save kar rahe hain.
        # Error handler bhi yahi ID user ko wapas bhejega.
        request.state.request_id = request_id

        # Request start hone ka time note kar rahe hain.
        start_time = time.perf_counter()

        try:
            # Request ko asal endpoint tak bhej rahe hain.
            response = await call_next(request)
        except Exception:
            # Error ki surat me bhi request ka time calculate karenge.
            duration_ms = (time.perf_counter() - start_time) * 1000

            # Asal technical error sirf backend logs me jayega.
            # User ko safe error response error handler dega.
            logger.exception(
                "request_failed request_id=%s method=%s path=%s duration_ms=%.2f",
                request_id,
                request.method,
                request.url.path,
                duration_ms,
            )

            # Error ko aage bhej rahe hain taake error handler response bana sake.
            raise

        # Response milne ke baad total time calculate kar rahe hain.
        duration_ms = (time.perf_counter() - start_time) * 1000

        # Frontend ko bhi wahi request ID wapas bhej rahe hain.
        response.headers["X-Request-ID"] = request_id

        # Sirf safe monitoring information log kar rahe hain.
        # Password, token, body aur document content log nahi hoga.
        logger.info(
            "request_completed request_id=%s method=%s path=%s status_code=%s duration_ms=%.2f",
            request_id,
            request.method,
            request.url.path,
            response.status_code,
            duration_ms,
        )

        # Final response user ko wapas bhej rahe hain.
        return response