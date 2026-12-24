
from sqlalchemy import String, Integer
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import ForeignKey, UniqueConstraint
from ..database import Base

from sqlalchemy.orm import relationship

class EmployeeDB(Base):
    __tablename__ = "employees"

    __table_args__ = (
        UniqueConstraint(
            "user_id",
            name="uq_employees_user_id"
        ),
    )
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    salary: Mapped[int] = mapped_column(Integer, nullable=False)
    phone: Mapped[str] = mapped_column(String(15), nullable=False, index=True)

    tasks = relationship(
        "TaskDB",
        back_populates="employee",
        cascade="all, delete-orphan"
    ) # Defines how ORM models are related
    
    # user_id = Column(
    #     Integer,
    #     ForeignKey("users.id", ondelete="SET NULL"),
    #     unique=True,
    #     nullable=True
    # )

    # user = relationship(
    #     "UserDB",
    #     back_populates="employee"
    # )
    user_id: Mapped[int | None] = mapped_column(
        ForeignKey(
            "users.id",
            name="fk_employees_user_id",
            ondelete="SET NULL"
        ),
        nullable=True
    )

    user = relationship(
        "UserDB",
        back_populates="employee"
    )

    manager_id: Mapped[int | None] = mapped_column(
    ForeignKey(
        "employees.id",
        name="fk_employees_manager_id",
        ondelete="SET NULL"
    ),
    nullable=True,
    index=True
    )

    manager = relationship(
        "EmployeeDB",
        remote_side=[id],
        back_populates="team_members"
    )

    team_members = relationship(
        "EmployeeDB",
        back_populates="manager"
    )