
from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator
# Library used for validating and structuring the data
# BaseModel is a base class that provides the functionality of a Pydantic model.
# ConfigDict is used for configuring the model.
# Field is used for defining the field properties.
# Baseclass because we need to reuse the logic and validators for creating and updating 
class EmployeeBase(BaseModel):

    # Used for custom logic for the validation instead of using predefined logic
    # mode before refers to validating raw data and afer refers to validating after the internal validation
    # check fields is for not allowing the validator to check the field in the base class as we use this for validation only.
    @field_validator("name", "phone", mode="before",
                     check_fields=False)
    @classmethod
    def clean_text(cls, value):
        if isinstance(value, str):
            return value.strip()

        return value

    @field_validator("phone", mode="after",
                     check_fields=False)
    @classmethod
    def validate_phone(cls, value):
        if value is None:
            return value

        if not value.isascii() or not value.isdigit():
            raise ValueError("Phone must contain only digits")

        return value

#Setting rules for creating an employee
class EmployeeCreate(EmployeeBase):

    name: str = Field(min_length=2, max_length=100)
    salary: int = Field(gt=0)
    phone: str = Field(min_length=10, max_length=10)


class EmployeeUserLink(BaseModel):
    model_config = ConfigDict(extra="forbid")

    user_id: int = Field(gt=0)



# updating an exisiting employee
class EmployeeUpdate(EmployeeBase):

    name: str | None = Field(
        default=None, min_length=2, max_length=100
    )

    salary: int | None = Field(
        default=None, gt=0
    )

    phone: str | None = Field(
        default=None, min_length=10, max_length=10
    )

    # This is a Pydantic property that tells us which fields were explicitly provided when creating the model.
    @model_validator(mode="after")
    def validate_update(self):

        if not self.model_fields_set:
            raise ValueError(
                "At least one field must be provided"
            )

        # Getting the attribute dynamically to validate after pydanctic internal validation
        for field in self.model_fields_set:
            if getattr(self, field) is None:
                raise ValueError(
                    f"{field} cannot be null"
                )

        return self


# decides what an API will responds as a structure
class EmployeeResponse(BaseModel):
    id: int
    name: str
    salary: int
    phone: str

    model_config = ConfigDict(from_attributes=True) # we get response as SQLAlchemy model so this will allow it to read the fields from object attributes and convert them


class EmployeeLinkResponse(EmployeeResponse):
    user_id: int

class ManagerAssignment(BaseModel):
    model_config = ConfigDict(extra="forbid")

    manager_id: int = Field(gt=0)


class ManagerAssignmentResponse(EmployeeResponse):
    manager_id: int

class EmployeePublicResponse(BaseModel):
    id: int
    name: str
    phone: str

    model_config = ConfigDict(from_attributes=True)