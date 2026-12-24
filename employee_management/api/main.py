from .auth_routes import router as auth_router
from .user_routes import router as user_router
# from fastapi import FastAPI, status
# from pydantic import BaseModel, Field # validation library used for validation of incoming request body

# # Used when creating an employee
# class EmployeeCreate(BaseModel):
#     name: str = Field(min_length=3, max_length=50)
#     department: str
#     salary: float = Field(gt=0)


# # Used when completely replacing employee details
# class EmployeeUpdate(BaseModel):
#     name: str = Field(min_length=3, max_length=50)
#     department: str
#     salary: float = Field(gt=0)


# # Used when updating selected employee details
# class EmployeePatch(BaseModel):
#     name: str | None = Field(default=None, min_length=3, max_length=50)
#     department: str | None = None
#     salary: float | None = Field(default=None, gt=0)

# # Create our FastAPI application
# app = FastAPI(
#     title="Employee Management API",
#     description="API for managing employees",
#     version="1.0.0"
# )

# # decorator for the get call when a get request comes from the home root then this will the handlesr for the request
# # Root endpoint
# # @app.get("/")
# # def home():
# #     return {"message": "Employee Management API is running!"}


# # # Get all employees
# # @app.get("/employees")
# # def get_employees():
# #     return {
# #         "employees": [
# #             {"id": 101, "name": "Harish", "salary": 30000},
# #             {"id": 102, "name": "Arun", "salary": 35000}
# #         ]
# #     }


# # # Get employee by ID
# # @app.get("/employees/{employee_id}") #path paramater
# # def get_employee(employee_id: int):
# #     return {
# #         "employee_id": 1,
# #         "message": "Employee details requested"
# #     }

# # # multiple path params
# # @app.get("/employees/{employee_id}/tasks/{task_id}")
# # def get_employee_task(employee_id: int, task_id: int):
# #     return {
# #         "employee_id": employee_id,
# #         "task_id": task_id
# #     }

# # @app.get("/employees")
# # def get_employees(name: str, department: str, min_salary: int = None):
# #     return {
# #         "message": "Employees fetched successfully",
# #         "name": name,
# #         "department": department,
# #         "minimum salary": min_salary
# #     }

# # @app.post("/employees")
# # def create_employee(employee: EmployeeCreate):

# #     return {
# #         "message": "Employee created successfully",
# #         "employee": employee
# #     }

# # @app.put("/employees/{employee_id}")
# # def update_employee(employee_id: int, employee: EmployeeUpdate):

# #     return {
# #         "message": "Employee details replaced successfully",
# #         "employee_id": employee_id,
# #         "updated_details": employee
# #     }

# # @app.patch("/employees/{employee_id}")
# # def patch_employee(employee_id: int, employee: EmployeePatch):

# #     updated_data = employee.model_dump(exclude_unset=True)

# #     return {
# #         "message": "Employee details updated successfully",
# #         "employee_id": employee_id,
# #         "updated_fields": updated_data
# #     }

# # @app.delete("/employees/{employee_id}")
# # def delete_employee(employee_id: int):
# #     return {
# #         "message": "Employee deleted successfully",
# #         "employee_id": employee_id
# #     }

# # @app.post("/employees", status_code=status.HTTP_201_CREATED)
# # def create_employee(employee: EmployeeCreate):
# #     return {
# #         "message": "Employee created successfully",
# #         "employee": employee
# #     }

# from fastapi import HTTPException

# @app.get("/employees/{employee_id}")
# def get_employee(employee_id: int):

#     if employee_id != 101:
#         raise HTTPException(
#             status_code=404,
#             detail="Employee not found"
#         )

#     return {"id": employee_id, "name": "Harish"}


from fastapi import FastAPI

from .employee_routes import router as employee_router
from .task_routes import router as task_router
# creates fast api app isntance
app = FastAPI(
    title="Employee Management API",
    version="1.0.0"
)

# registers the routers we defined for emp and tasks
app.include_router(employee_router)
app.include_router(task_router)
app.include_router(auth_router)
app.include_router(user_router)