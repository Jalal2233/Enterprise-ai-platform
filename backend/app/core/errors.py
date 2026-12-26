# FastAPI app aur request ki type samajhne ke liye imports hain.
from fastapi import FastAPI, Request

# User ki galat input par FastAPI ye validation error deta hai.
from fastapi.exceptions import RequestValidationError

# JSON response bhejne ke liye JSONResponse use karenge.
from fastapi.responses import JSONResponse

# HTTP errors, jaise 404 Not Found, ke liye ye exception use hoti hai.
from starlette.exceptions import HTTPException as StarletteHTTPException


# Ye hamari apni application error hai.
# Jab business logic me koi known error ho, hum ye error raise karenge.
class AppError(Exception):
    # Har error ka HTTP status, code aur safe message hoga.
    def __init__(self, status_code: int, code: str, message: str):
        self.status_code = status_code
        self.code = code
        self.message = message

        # Parent Exception class ko bhi message de rahe hain.
        super().__init__(message)


# Ye function har error ko ek hi professional format me convert karega.
def error_response(
    request: Request,
    status_code: int,
    code: str,
    message: str,
) -> JSONResponse:
    # Request ID middleware se ayegi.
    # Agar kisi wajah se na mile to None bhej denge.
    request_id = getattr(request.state, "request_id", None)

    # User ko sirf safe information bhejni hai.
    return JSONResponse(
        status_code=status_code,
        content={
            "success": False,
            "error": {
                "code": code,
                "message": message,
            },
            "request_id": request_id,
        },
    )


# Ye function tamam error handlers ko FastAPI app ke sath connect karega.
def register_error_handlers(app: FastAPI) -> None:
    # Hamari apni AppError ko handle karne wala function.
    @app.exception_handler(AppError)
    async def app_error_handler(request: Request, exc: AppError):
        return error_response(
            request=request,
            status_code=exc.status_code,
            code=exc.code,
            message=exc.message,
        )

    # FastAPI aur Starlette ke HTTP errors ko handle karne wala function.
    @app.exception_handler(StarletteHTTPException)
    async def http_error_handler(
        request: Request,
        exc: StarletteHTTPException,
    ):
        # 404 ka matlab hai requested page ya resource nahi mila.
        if exc.status_code == 404:
            code = "NOT_FOUND"
            message = "The requested resource was not found."
        # 405 ka matlab hai is address par ye method allowed nahi.
        elif exc.status_code == 405:
            code = "METHOD_NOT_ALLOWED"
            message = "This method is not allowed for the requested resource."
        # Baqi HTTP errors ke liye general safe message denge.
        else:
            code = "HTTP_ERROR"
            message = "The request could not be completed."

        return error_response(
            request=request,
            status_code=exc.status_code,
            code=code,
            message=message,
        )

    # Galat ya missing input par validation error handle hoga.
    @app.exception_handler(RequestValidationError)
    async def validation_error_handler(
        request: Request,
        exc: RequestValidationError,
    ):
        return error_response(
            request=request,
            status_code=422,
            code="VALIDATION_ERROR",
            message="The submitted data is invalid. Please check your input.",
        )

    # Jo error hum ne pehle se expect nahi kiya, wo yahan handle hoga.
    # User ko asal technical error nahi dikhayenge.
    @app.exception_handler(Exception)
    async def unexpected_error_handler(request: Request, exc: Exception):
        return error_response(
            request=request,
            status_code=500,
            code="INTERNAL_SERVER_ERROR",
            message="Something went wrong. Please try again later.",
        )