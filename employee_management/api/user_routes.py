from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..database import get_db
from ..models.db_user import UserDB
from ..schemas.user_schema import UserRoleUpdate, UserResponse
from ..services.user_service import UserService
from .dependencies import require_roles


router = APIRouter(prefix="/users", tags=["Users"])
service = UserService()


@router.patch("/{user_id}/roles", response_model=UserResponse)
def assign_roles(
    user_id: int,
    role_data: UserRoleUpdate,
    db: Session = Depends(get_db),
    current_user: UserDB = Depends(require_roles("admin"))
):
    if current_user.id == user_id:
        raise HTTPException(
            status_code=403,
            detail="You cannot modify your own roles"
        )

    try:
        return service.assign_roles(db, user_id, role_data)

    except ValueError as exc:
        status_code = 404 if str(exc) == "User not found" else 400

        raise HTTPException(
            status_code=status_code,
            detail=str(exc)
        ) from exc