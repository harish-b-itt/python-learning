from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    status
)
from sqlalchemy.orm import Session
from ...models.db_user import UserDB
from ...database import get_db
from ...schemas.user_schema import UserCreate, UserResponse
from ...services.auth_service import AuthService
from ...core.exceptions import DuplicateUserError
from ...core.security import create_access_token
from ...core.config import settings
from ...schemas.user_schema import UserLogin, LoginResponse
from ...core.exceptions import InvalidCredentialsError
from ...services.token_service import TokenService
from ...schemas.user_schema import (
    TokenResponse,
    RefreshTokenRequest
)
from employee_management.dependencies.auth import (
    get_current_user
)

from employee_management.dependencies.permissions import (
    require_roles,
    check_employee_access,
    check_task_access
)

router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)

service = AuthService()
token_service = TokenService()

@router.post(
    "/register",
    response_model=UserResponse,
    status_code=201,
    dependencies=[Depends(require_roles("admin"))]
)
def register(
    user_data: UserCreate,
    db: Session = Depends(get_db)
):

    try:
        return service.register(db, user_data)

    except DuplicateUserError as exc:

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc)
        ) from exc


@router.post("/login", response_model=LoginResponse)
def login(
    user_data: UserLogin,
    db: Session = Depends(get_db)
):
    try:
        user = service.login(db, user_data)

        tokens = token_service.issue_tokens(db, user.id)

        return {
            **tokens,
            "user": user
        }

    except InvalidCredentialsError as exc:
        raise HTTPException(
            status_code=401,
            detail=str(exc)
        ) from exc

@router.get("/me", response_model=UserResponse)
def get_my_profile(
    current_user: UserDB = Depends(get_current_user)
):
    return current_user


@router.post("/refresh", response_model=TokenResponse)
def refresh(
    data: RefreshTokenRequest,
    db: Session = Depends(get_db)
):
    try:
        return token_service.refresh(
            db, data.refresh_token.get_secret_value()
        )

    except InvalidCredentialsError as exc:
        raise HTTPException(
            status_code=401,
            detail=str(exc)
        ) from exc


@router.post("/logout")
def logout(
    data: RefreshTokenRequest,
    db: Session = Depends(get_db)
):
    token_service.logout(
        db, data.refresh_token.get_secret_value()
    )

    return {"message": "Logged out successfully"}