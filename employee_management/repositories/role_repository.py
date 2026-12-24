from sqlalchemy import select
from sqlalchemy.orm import Session

from ..models.db_role import RoleDB


class RoleRepository:

    def get_all(self, db: Session) -> list[RoleDB]:

        statement = select(RoleDB)

        return list(db.scalars(statement).all())

    def get_by_name(
        self, db: Session, name: str
    ) -> RoleDB | None:

        statement = select(RoleDB).where(
            RoleDB.name == name
        )

        return db.scalars(statement).first()

    def get_by_names(
        self, db: Session, names: list[str]
    ) -> list[RoleDB]:

        statement = select(RoleDB).where(
            RoleDB.name.in_(names)
        )

        return list(db.scalars(statement).all())