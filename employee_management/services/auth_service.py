import logging

from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from ..models.db_user import UserDB, UserRole
from ..schemas.user_schema import UserCreate, UserLogin
from ..repositories.user_repository import UserRepository
from ..core.security import (
    hash_password,
    verify_password,
    DUMMY_PASSWORD_HASH
)
from ..core.exceptions import (
    DuplicateUserError,
    InvalidCredentialsError
)

logger = logging.getLogger(__name__)


class AuthService:

    def __init__(self):
        self.repository = UserRepository()

    def register(
        self, db: Session, user_data: UserCreate
    ) -> UserDB:

        if self.repository.get_by_username(
            db, user_data.username
        ):
            logger.warning(
                "Registration rejected | Duplicate username"
            )

            raise DuplicateUserError(
                "Username already exists"
            )

        if self.repository.get_by_email(
            db, user_data.email
        ):
            logger.warning(
                "Registration rejected | Duplicate email"
            )

            raise DuplicateUserError(
                "Email already exists"
            )

        hashed_password = hash_password(
            user_data.password.get_secret_value()
        )

        user = UserDB(
            username=user_data.username,
            email=user_data.email,
            hashed_password=hashed_password,
            role=UserRole.EMPLOYEE.value
        )

        try:
            self.repository.create(db, user)
            db.commit()

        except IntegrityError as exc:
            db.rollback()

            if getattr(exc.orig, "sqlstate", None) == "23505":

                logger.warning(
                    "Registration rejected | Unique constraint violation"
                )

                raise DuplicateUserError(
                    "Username or email already exists"
                ) from exc

            raise

        except Exception:
            db.rollback()
            raise

        db.refresh(user)

        logger.info(
            "User registered successfully | User ID=%s",
            user.id
        )

        return user

    def login(
        self, db: Session, user_data: UserLogin
    ) -> UserDB:

        user = self.repository.get_by_username(
            db, user_data.username
        )

        stored_hash = (
            user.hashed_password if user else DUMMY_PASSWORD_HASH
        )

        password_valid = verify_password(
            user_data.password.get_secret_value(),
            stored_hash
        )

        if not user:
            logger.warning(
                "Login failed | User not found"
            )

        elif not password_valid:
            logger.warning(
                "Login failed | Invalid password | User ID=%s",
                user.id
            )

        elif not user.is_active:
            logger.warning(
                "Login rejected | Inactive user | User ID=%s",
                user.id
            )

        if not user or not password_valid or not user.is_active:
            raise InvalidCredentialsError(
                "Invalid username or password"
            )

        logger.info(
            "Credentials validated | User ID=%s",
            user.id
        )

        return user