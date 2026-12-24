from sqlalchemy.orm import Session

from ..repositories.user_repository import UserRepository
from ..repositories.role_repository import RoleRepository
from ..schemas.user_schema import UserRoleUpdate
from ..models.db_user import UserDB


class UserService:

    def __init__(self):
        self.user_repository = UserRepository()
        self.role_repository = RoleRepository()

    def assign_roles(
        self,
        db: Session,
        user_id: int,
        role_data: UserRoleUpdate
    ) -> UserDB:

        user = self.user_repository.get_by_id(db, user_id)

        if user is None:
            raise ValueError("User not found")

        role_names = [role.value for role in role_data.roles]

        roles = self.role_repository.get_by_names(db, role_names)

        if len(roles) != len(role_names):
            raise ValueError("Invalid roles")

        user.roles = roles

        try:
            db.commit()
        except Exception:
            db.rollback()
            raise

        db.refresh(user)

        return user