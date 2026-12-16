
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from fastapi import UploadFile, File

from ..database import get_db
from ..services.employee_service import EmployeeService
from ..schemas.employee_schema import (
    EmployeeCreate,
    EmployeeUpdate,
    EmployeeResponse
)

#used to organize the path operations for shared parameters and specific paths like employees, tasks.
#group related endpoints
router = APIRouter(prefix="/employees", tags=["Employees"])
service = EmployeeService()


@router.get("/", response_model=list[EmployeeResponse])
def get_employees(db: Session = Depends(get_db)):
    return service.get_employees(db)

# Query parameters are often used for filtering, sorting, searching and pagination. which comes after ?
# path parameter {employee_id} used bu the func definition and binded to the employee_id param.
# calls the get_db() and gets the session and supplies to the endpoint(Dependency injection)
@router.get("/{employee_id}", response_model=EmployeeResponse)
def get_employee(employee_id: int, db: Session = Depends(get_db)):
    try:
        return service.get_employee(db, employee_id)
    except ValueError as error:
        raise HTTPException(status_code=404, detail=str(error)) # Custom HTTP Exception used to tell the client or the user sie with proper msg.


@router.post("/", response_model=EmployeeResponse, status_code=201)
def create_employee(
    employee_data: EmployeeCreate,
    db: Session = Depends(get_db)
):
    return service.add_employee(db, employee_data.model_dump()) # converts pydantic model into normal python dict for passing to repository


@router.put("/{employee_id}", response_model=EmployeeResponse)
def update_employee(
    employee_id: int,
    employee_data: EmployeeUpdate,
    db: Session = Depends(get_db)
):
    try:
        data = employee_data.model_dump(exclude_unset=True) # converts pydantic model into normal python dict for passing to repository
        return service.update_employee(db, employee_id, data)
    except ValueError as error:
        raise HTTPException(status_code=404, detail=str(error))


@router.delete("/{employee_id}")
def delete_employee(employee_id: int, db: Session = Depends(get_db)):
    try:
        return service.delete_employee(db, employee_id)
    except ValueError as error:
        raise HTTPException(status_code=404, detail=str(error))


@router.post("/upload-csv")
async def upload_employees_csv(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    if not file.filename.lower().endswith(".csv"):
        raise HTTPException(
            status_code=400,
            detail="Please upload a CSV file"
        )

    content = await file.read()

    try:
        employees = service.upload_csv(db, content)
        return {
            "message": "Employees uploaded successfully",
            "total_inserted": len(employees)
        }
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))

