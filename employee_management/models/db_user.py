from enum import Enum

from sqlalchemy import (
    Column,
    Integer,
    String,
    Boolean,
    ForeignKey,
    DateTime,
    CheckConstraint,
    func,
    true
)

from sqlalchemy.orm import relationship

from ..database import Base

# Roles for different users
class UserRole(str, Enum):

    ADMIN = "admin"
    MANAGER = "manager"
    DEVELOPER = "developer"
    TESTER = "tester"
    HR = "hr"

    # Temporary legacy role for migration
    EMPLOYEE = "employee"

class UserDB(Base):

    __tablename__ = "users"

    #check constraint for checking other than enum values
    __table_args__ = (
        CheckConstraint(
            "role IN ('admin', 'manager', 'employee')",
            name="ck_users_role"
        ),
    )

    id = Column(
        Integer,
        primary_key=True
    )

    #unique constraint
    username = Column(
        String(50),
        unique=True,
        nullable=False
    )

    email = Column(
        String(254),
        unique=True,
        nullable=False
    )

    hashed_password = Column(
        String(255),
        nullable=False
    )

    # default suser will be employee always
    role = Column(
        String(20),
        nullable=False,
        server_default=UserRole.EMPLOYEE.value
    )

    is_active = Column(
        Boolean,
        nullable=False,
        server_default=true()
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    roles = relationship(
        "RoleDB",
        secondary="user_roles",
        back_populates="users"
    )
    # creates an attribute named employee where we can access using an user.employee.value
    employee = relationship(
        "EmployeeDB",
        back_populates="user",
        uselist=False  # one-to-one relationship
    )