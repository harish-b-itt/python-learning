
from pydantic import BaseModel, ConfigDict, Field
# Library used for validating and structuring the data
# BaseModel is a base class that provides the functionality of a Pydantic model.
# ConfigDict is used for configuring the model.
# Field is used for defining the field properties.

#Setting rules for creating an employee
class EmployeeCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    salary: int = Field(gt=0)
    phone: str = Field(min_length=10, max_length=15)

# rules for updating an existing employee data
class EmployeeUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=100)
    salary: int | None = Field(default=None, gt=0)
    phone: str | None = Field(default=None, min_length=10, max_length=15)

# decides what an API will responds as a structure
class EmployeeResponse(BaseModel):
    id: int
    name: str
    salary: int
    phone: str

    model_config = ConfigDict(from_attributes=True) # we get response as SQLAlchemy model so this will allow it to read the fields from object attributes and convert them
