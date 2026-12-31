import logging
import jwt

from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from ..repositories.employee_repository import EmployeeRepository
from ..database import get_db
from ..core.security import decode_access_token
from ..repositories.user_repository import UserRepository
from ..models.db_user import UserDB
from ..models.db_task import TaskDB
from .auth import get_current_user
logger = logging.getLogger(__name__)

# bearer header from the request header
bearer_scheme = HTTPBearer(auto_error=False)
user_repository = UserRepository()


# variable length argument
def require_roles(*allowed_roles: str):

    def check_roles(
        current_user: UserDB = Depends(get_current_user)
    ) -> UserDB:

        user_roles = {role.name for role in current_user.roles}

        if not user_roles.intersection(allowed_roles):
            logger.warning("Permission denied | User ID=%s | Required roles=%s", current_user.id, allowed_roles)
            raise HTTPException(
                status_code=403,
                detail="Insufficient permissions"
            )

        return current_user

    return check_roles

def check_employee_access(
    db: Session,
    current_user: UserDB,
    employee_id: int,
    allow_self: bool = False # defines whether they can access their own record
) -> None:

    roles = {role.name for role in current_user.roles}

    repository = EmployeeRepository()

    employee = repository.get_by_id(db, employee_id)

    if employee is None:
        raise HTTPException(
            status_code=404,
            detail="Employee not found"
        )

    if "admin" in roles:
        return

    current_employee = repository.get_by_user_id(
        db, current_user.id
    )

    if current_employee is None:
        logger.warning("Employee access denied | No linked profile | User ID=%s", current_user.id)
        raise HTTPException(
            status_code=403,
            detail="No linked employee profile"
        )

    if (
        "manager" in roles
        and employee.manager_id == current_employee.id
    ):
        return

    if (
        allow_self
        and roles.intersection({"developer", "tester", "manager"})
        and employee.id == current_employee.id
    ):
        return

    logger.warning("Employee access denied | User ID=%s | Employee ID=%s", current_user.id, employee_id)
    raise HTTPException(
        status_code=403,
        detail="You cannot access this employee's resources"
    )

def check_task_access(
    db: Session,
    current_user: UserDB,
    task_id: int,
    allow_self: bool = False
) -> None:

    task = db.get(TaskDB, task_id)

    if task is None:
        raise HTTPException(
            status_code=404,
            detail="Task not found"
        )

    check_employee_access(
        db,
        current_user,
        task.employee_id,
        allow_self=allow_self
    )
