
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError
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
MAX_FILE_SIZE = 10 * 1024 * 1024 # maximum csv file size should be uploaded not more than that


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

# uses the library for reading the file and then 
@router.post("/upload-csv")
def upload_employees_csv(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    # filename -> name, content_type -> report content type, size -> file size, file -> bin file
    if not file.filename or not file.filename.lower().endswith(".csv"):
        raise HTTPException(
            status_code=400,
            detail="Please upload a CSV file"
        )

    if file.size == 0:
        raise HTTPException(
            status_code=400,
            detail="CSV file is empty"
        )

    if file.size is not None and file.size > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413, # error code for 
            detail="File size must not exceed 10 MiB"
        )

    try:

        file.file.seek(0) # move pointer to the starting of the file

        return service.upload_csv(db, file.file) # decodes incrementally instead of a=passing complete file

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except SQLAlchemyError:

        raise HTTPException(
            status_code=500,
            detail="Database error. CSV import rolled back."
        )