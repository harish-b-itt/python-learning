from fastapi import Request
from fastapi.responses import JSONResponse


class DuplicateUserError(Exception):
    pass

class InvalidCredentialsError(Exception):
    pass

# Central fallback handlers for domain errors not handled by individual routes.
async def duplicate_user_handler(request: Request, exc: DuplicateUserError):
    return JSONResponse(status_code=409, content={"detail": str(exc)})


async def invalid_credentials_handler(request: Request, exc: InvalidCredentialsError):
    return JSONResponse(status_code=401, content={"detail": "Invalid credentials"}, headers={"WWW-Authenticate": "Bearer"})
