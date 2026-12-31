
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from ..core.lifespan import lifespan
from ..core.exceptions import (
    DuplicateUserError, InvalidCredentialsError,
    duplicate_user_handler, invalid_credentials_handler
)
from .v1.router import v1_router
from .health_routes import router as health_router
from employee_management.core.config import settings
from employee_management.core.logging import setup_logging
from employee_management.middleware.logging_middleware import (
    request_logging_middleware
)


setup_logging(settings.log_level)

# creates fast api app isntance
app = FastAPI(
    title="Employee Management API",
    version="1.0.0",
    lifespan=lifespan
)
app.include_router(health_router)
app.middleware("http")(request_logging_middleware)
# CORS wraps request logging so even generated error responses have CORS headers.
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type"],
    expose_headers=["X-Request-ID"]
)
app.add_exception_handler(DuplicateUserError, duplicate_user_handler)
app.add_exception_handler(InvalidCredentialsError, invalid_credentials_handler)
app.include_router(v1_router, prefix="/api/v1")
