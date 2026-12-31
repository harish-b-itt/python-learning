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

logger = logging.getLogger(__name__)

# bearer header from the request header
bearer_scheme = HTTPBearer(auto_error=False)
user_repository = UserRepository()


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    db: Session = Depends(get_db)
) -> UserDB:

    unauthorized = HTTPException(
        status_code=401,
        detail="Invalid or expired access token",
        headers={"WWW-Authenticate": "Bearer"}
    )

    if credentials is None:
        logger.warning("Authentication rejected | Missing bearer token")
        raise unauthorized

    try:
        user_id = decode_access_token(credentials.credentials)
    except jwt.InvalidTokenError as exc:
        logger.warning("Authentication rejected | Invalid access token")
        raise unauthorized from exc

    user = user_repository.get_by_id(db, user_id)

    if user is None or not user.is_active:
        logger.warning("Authentication rejected | Missing or inactive user | User ID=%s", user_id)
        raise unauthorized

    return user
