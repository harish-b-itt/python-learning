from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ...database import get_db
from ...services.task_service import TaskService
from ...schemas.task_schema import TaskCreate, TaskUpdate, TaskResponse
from ...models.db_user import UserDB

from employee_management.dependencies.auth import (
    get_current_user
)

from employee_management.dependencies.permissions import (
    require_roles,
    check_employee_access,
    check_task_access
)


router = APIRouter(tags=["Tasks"])
service = TaskService()


@router.post(
    "/employees/{employee_id}/tasks",
    response_model=TaskResponse,
    status_code=201
)
def assign_task(
    employee_id: int,
    task_data: TaskCreate,
    db: Session = Depends(get_db),
    current_user: UserDB = Depends(
        require_roles("admin", "manager")
    )
):
    check_employee_access(db, current_user, employee_id)

    try:
        return service.assign_task(
            db, employee_id, task_data.model_dump()
        )
    except ValueError as error:
        raise HTTPException(status_code=404, detail=str(error))


@router.get(
    "/employees/{employee_id}/tasks",
    response_model=list[TaskResponse]
)
def get_employee_tasks(
    employee_id: int,
    db: Session = Depends(get_db),
    current_user: UserDB = Depends(
        require_roles("admin", "manager", "developer", "tester")
    )
):
    check_employee_access(
        db, current_user, employee_id, allow_self=True
    )

    try:
        return service.get_employee_tasks(db, employee_id)
    except ValueError as error:
        raise HTTPException(status_code=404, detail=str(error))


@router.patch("/tasks/{task_id}", response_model=TaskResponse)
def update_task(
    task_id: int,
    task_data: TaskUpdate,
    db: Session = Depends(get_db),
    current_user: UserDB = Depends(
        require_roles("admin", "manager", "developer", "tester")
    )
):
    check_task_access(
        db, current_user, task_id, allow_self=True
    )

    try:
        return service.update_task_status(
            db, task_id, task_data.status
        )
    except ValueError as error:
        raise HTTPException(status_code=404, detail=str(error))


@router.delete("/tasks/{task_id}")
def delete_task(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: UserDB = Depends(
        require_roles("admin", "manager")
    )
):
    check_task_access(db, current_user, task_id)

    try:
        return service.delete_task(db, task_id)
    except ValueError as error:
        raise HTTPException(status_code=404, detail=str(error))