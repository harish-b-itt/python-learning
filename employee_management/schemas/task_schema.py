
from pydantic import BaseModel, ConfigDict, Field

#setting ruls for creating tasks
class TaskCreate(BaseModel):
    title: str = Field(min_length=2, max_length=150)
    priority: str = Field(pattern="^(Low|Medium|High)$")

# Update a task with validation
class TaskUpdate(BaseModel):
    status: str = Field(pattern="^(Pending|In Progress|Completed)$")

# Response of API with a structure.
class TaskResponse(BaseModel):
    id: int
    title: str
    priority: str
    status: str
    employee_id: int

    model_config = ConfigDict(from_attributes=True)
