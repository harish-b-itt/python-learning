from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from ..models.db_user import UserDB, UserRole
from ..schemas.user_schema import UserCreate
from ..repositories.user_repository import UserRepository
from ..core.security import hash_password
from ..core.exceptions import DuplicateUserError
from ..schemas.user_schema import UserLogin
from ..core.security import verify_password, DUMMY_PASSWORD_HASH
from ..core.exceptions import InvalidCredentialsError

class AuthService:

    def __init__(self):
        self.repository = UserRepository()


    def register(
        self, db: Session, user_data: UserCreate
    ) -> UserDB:

        # duplicate validation if not exists it will be returning none
        if self.repository.get_by_username(
            db, user_data.username
        ):
            raise DuplicateUserError(
                "Username already exists"
            )

        if self.repository.get_by_email(
            db, user_data.email
        ):
            raise DuplicateUserError(
                "Email already exists"
            )

        # get the password which is hadhed by again rehashing it 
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
            # checks for postgrSQL unique contraint viaolation and handled by us using custom logic
            if getattr(exc.orig, "sqlstate", None) == "23505":
                raise DuplicateUserError(
                    "Username or email already exists"
                ) from exc # defines to use the exisitng execption as a cause 

            raise

        except Exception:
            db.rollback()
            raise

        db.refresh(user)

        return user


    def login(self, db: Session, user_data: UserLogin) -> UserDB:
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

        if not user or not password_valid or not user.is_active:
            raise InvalidCredentialsError(
                "Invalid username or password"
            )

        return user