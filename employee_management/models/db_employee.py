
from sqlalchemy import String, Integer
from sqlalchemy.orm import Mapped, mapped_column

from ..database import Base

from sqlalchemy.orm import relationship

class EmployeeDB(Base):
    __tablename__ = "employees"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    salary: Mapped[int] = mapped_column(Integer, nullable=False)
    phone: Mapped[str] = mapped_column(String(15), nullable=False)

    tasks = relationship(
        "TaskDB",
        back_populates="employee",
        cascade="all, delete-orphan"
    ) # Defines how ORM models are related