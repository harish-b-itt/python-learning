from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from ..models.db_user import UserDB


class UserRepository:

    def get_by_username(
        self, db: Session, username: str
    ) -> UserDB | None:

        statement = (
            select(UserDB)
            .options(selectinload(UserDB.roles))
            .where(UserDB.username == username)
        )

        return db.scalars(statement).first()

    def get_by_email(
        self, db: Session, email: str
    ) -> UserDB | None:

        statement = select(UserDB).where(
            UserDB.email == email
        )

        return db.scalars(statement).first()

    def get_by_id(
        self, db: Session, user_id: int
    ) -> UserDB | None:

        statement = (
            select(UserDB)
            .options(selectinload(UserDB.roles))
            .where(UserDB.id == user_id)
        )

        return db.scalars(statement).first()

    def create(
        self, db: Session, user: UserDB
    ) -> UserDB:

        db.add(user)
        db.flush()

        return user