from datetime import datetime

from pydantic import (
    BaseModel,
    Field,
    EmailStr,
    SecretStr,
    ConfigDict,
    field_validator
)

from ..models.db_user import UserRole


class UserCreate(BaseModel):

    # rejects unexpected fields
    model_config = ConfigDict(extra="forbid")

    username: str = Field(
        min_length=3,
        max_length=50,
        pattern=r"^[a-zA-Z0-9_]+$"
    )

    # validates the email format which will be sent as a string
    email: EmailStr
    # prevent accidental password exposure
    password: SecretStr = Field(
        min_length=15,
        max_length=128
    )

    @field_validator("username", "email", mode="before")
    @classmethod
    def normalize_text(cls, value):

        if isinstance(value, str):
            return value.strip().lower()

        return value


class UserLogin(BaseModel):

    username: str
    password: SecretStr

    @field_validator("username", mode="before")
    @classmethod
    def normalize_username(cls, value):

        if isinstance(value, str):
            return value.strip().lower()

        return value

class RoleResponse(BaseModel):

    id: int
    name: str

    model_config = ConfigDict(
        from_attributes=True
    )

# password should not be there while returnning it should always be encrypted and hidden.
class UserResponse(BaseModel):

    id: int
    username: str
    email: EmailStr
    roles: list[RoleResponse]
    is_active: bool
    created_at: datetime

    model_config = ConfigDict(
        from_attributes=True
    )


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int


class LoginResponse(TokenResponse):
    user: UserResponse


class RefreshTokenRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    refresh_token: SecretStr = Field(
        min_length=1,
        max_length=256
    )
    
class UserRoleUpdate(BaseModel):

    roles: list[UserRole] = Field(
        min_length=1,
        max_length=5
    )

    @field_validator("roles")
    @classmethod
    def validate_roles(cls, roles):

        if UserRole.EMPLOYEE in roles:
            raise ValueError(
                "Legacy employee role is not supported"
            )

        if len(roles) != len(set(roles)):
            raise ValueError(
                "Duplicate roles are not allowed"
            )

        return roles