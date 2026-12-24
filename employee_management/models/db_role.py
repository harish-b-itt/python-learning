from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ..database import Base


class RoleDB(Base):

    __tablename__ = "roles"

    id: Mapped[int] = mapped_column(
        primary_key=True
    )

    name: Mapped[str] = mapped_column(
        String(20),
        unique=True,
        nullable=False
    )

    users = relationship(
        "UserDB",
        secondary="user_roles",
        back_populates="roles"
    )