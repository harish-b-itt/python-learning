import shutil
from pathlib import Path
from uuid import uuid4

from fastapi import BackgroundTasks
from ...schemas.upload_job_schema import UploadJobResponse
from ...services.upload_job_service import UploadJobService
from ...models.db_user import UserDB
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError
from fastapi import UploadFile, File
from ...database import get_db
from ...services.employee_service import EmployeeService
from ...schemas.employee_schema import (
    EmployeeCreate,
    EmployeeUpdate,
    EmployeeResponse
)
from ...schemas.employee_schema import (
    ManagerAssignment,
    ManagerAssignmentResponse
)
from ...schemas.employee_schema import (
    EmployeeUserLink,
    EmployeeLinkResponse
)
from ...models.db_user import UserDB
from ...schemas.employee_schema import EmployeePublicResponse
from sqlalchemy.ext.asyncio import AsyncSession
from ...database import get_async_db
from sqlalchemy.exc import SQLAlchemyError
from employee_management.dependencies.auth import (
    get_current_user
)

from employee_management.dependencies.permissions import (
    require_roles,
    check_employee_access,
    check_task_access
)

#used to organize the path operations for shared parameters and specific paths like employees, tasks.
#group related endpoints
router = APIRouter(prefix="/employees", tags=["Employees"])
service = EmployeeService()
MAX_FILE_SIZE = 10 * 1024 * 1024 # maximum csv file size should be uploaded not more than that
upload_job_service = UploadJobService()

UPLOAD_DIR = (
    Path(__file__).resolve().parents[1]
    / "temporary_uploads"
)

UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

# Query parameters are often used for filtering, sorting, searching and pagination. which comes after ?
# path parameter {employee_id} used bu the func definition and binded to the employee_id param.
# calls the get_db() and gets the session and supplies to the endpoint(Dependency injection)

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

# Async function for concurrent csv batches read and write
@router.post(
    "/upload-csv-async",
    dependencies=[Depends(require_roles("admin", "hr"))]
)
async def upload_employee_csv_async(
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_async_db)
):

    if not file.filename or not file.filename.lower().endswith(".csv"):
        raise HTTPException(
            status_code=400,
            detail="Only CSV files are allowed"
        )

    if file.size is not None and file.size > 10 * 1024 * 1024:
        raise HTTPException(
            status_code=413,
            detail="File size must not exceed 10 MB"
        )

    try:

        await file.seek(0)

        return await service.upload_csv_async(
            db, file.file
        )

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except SQLAlchemyError:

        raise HTTPException(
            status_code=500,
            detail="Database error during CSV upload"
        )
    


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

@router.post(
    "/upload-csv-background",
    status_code=202
)
def upload_csv_background(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: UserDB = Depends(
        require_roles("admin", "hr")
    )
):

    if not file.filename or not file.filename.lower().endswith(".csv"):
        raise HTTPException(
            status_code=400,
            detail="Only CSV files are allowed"
        )

    if file.size is not None and file.size > 10 * 1024 * 1024:
        raise HTTPException(
            status_code=413,
            detail="File size must not exceed 10 MB"
        )

    file_path = UPLOAD_DIR / f"{uuid4().hex}.csv"

    try:
        file.file.seek(0)

        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        job_id = upload_job_service.create_job(
            db,
            current_user.id,
            file.filename
        )

        background_tasks.add_task(
            upload_job_service.process_csv,
            job_id,
            str(file_path)
        )

        return {
            "message": "CSV upload accepted for processing",
            "job_id": job_id,
            "status": "pending"
        }

    except Exception:
        file_path.unlink(missing_ok=True)
        raise

@router.get(
    "/upload-jobs/{job_id}",
    response_model=UploadJobResponse
)
def get_upload_job(
    job_id: int,
    db: Session = Depends(get_db),
    current_user: UserDB = Depends(
        require_roles("admin", "hr")
    )
):

    job = upload_job_service.get_job(db, job_id)

    if job is None:
        raise HTTPException(
            status_code=404,
            detail="Upload job not found"
        )

    roles = {role.name for role in current_user.roles}

    if "admin" not in roles and job.user_id != current_user.id:
        raise HTTPException(
            status_code=403,
            detail="You cannot access this upload job"
        )

    return job

@router.patch(
    "/{employee_id}/link-user",
    response_model=EmployeeLinkResponse,
    dependencies=[Depends(require_roles("admin"))]
)
def link_user(
    employee_id: int,
    link_data: EmployeeUserLink,
    db: Session = Depends(get_db)
):
    try:
        return service.link_user(
            db,
            employee_id,
            link_data.user_id
        )

    except ValueError as exc:
        if str(exc) in ("Employee not found", "User not found"):
            status_code = 404
        else:
            status_code = 409

        raise HTTPException(
            status_code=status_code,
            detail=str(exc)
        ) from exc

@router.patch(
    "/{employee_id}/assign-manager",
    response_model=ManagerAssignmentResponse,
    dependencies=[Depends(require_roles("admin", "hr"))]
)
def assign_manager(
    employee_id: int,
    data: ManagerAssignment,
    db: Session = Depends(get_db)
):
    try:
        return service.assign_manager(
            db, employee_id, data.manager_id
        )

    except ValueError as exc:
        status_code = 404 if str(exc) in (
            "Employee not found",
            "Manager not found"
        ) else 400

        raise HTTPException(
            status_code=status_code,
            detail=str(exc)
        ) from exc


@router.get(
    "/",
    response_model=list[EmployeePublicResponse]
)
def get_employees(
    db: Session = Depends(get_db),
    current_user: UserDB = Depends(
        require_roles(
            "admin", "hr", "manager", "developer", "tester"
        )
    )
):
    return service.get_visible_employees(db, current_user)


@router.get(
    "/{employee_id}",
    response_model=EmployeePublicResponse
)
def get_employee(
    employee_id: int,
    db: Session = Depends(get_db),
    current_user: UserDB = Depends(
        require_roles(
            "admin", "hr", "manager", "developer", "tester"
        )
    )
):
    roles = {role.name for role in current_user.roles}

    if not roles.intersection({"admin", "hr"}):
        check_employee_access(
            db, current_user, employee_id, allow_self=True
        )

    employee = service.repository.get_by_id(db, employee_id)

    if employee is None:
        raise HTTPException(
            status_code=404,
            detail="Employee not found"
        )

    return employee


@router.get(
    "/{employee_id}/details",
    response_model=EmployeeResponse
)
def get_employee_details(
    employee_id: int,
    db: Session = Depends(get_db),
    current_user: UserDB = Depends(get_current_user)
):
    employee = service.repository.get_by_id(db, employee_id)

    if employee is None:
        raise HTTPException(status_code=404, detail="Employee not found")

    roles = {role.name for role in current_user.roles}

    if (
        roles.intersection({"admin", "hr"})
        or employee.user_id == current_user.id
    ):
        return employee

    raise HTTPException(
        status_code=403,
        detail="Insufficient permissions"
    )