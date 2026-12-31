import logging

from sqlalchemy.orm import Session

from ..repositories.task_repository import TaskRepository
from ..repositories.employee_repository import EmployeeRepository


logger = logging.getLogger(__name__)


class TaskService:

    def __init__(self):
        self.repository = TaskRepository()
        self.employee_repository = EmployeeRepository()

    def assign_task(self, db: Session, employee_id: int, task_data: dict):
        employee = self.employee_repository.get_by_id(db, employee_id)

        if employee is None:
            raise ValueError("Employee not found")

        task = self.repository.create(db, employee_id, task_data)
        logger.info("Task assigned | Employee ID=%s | Task ID=%s", employee_id, task.id)
        return task

    def get_employee_tasks(self, db: Session, employee_id: int):
        employee = self.employee_repository.get_by_id(db, employee_id)

        if employee is None:
            raise ValueError("Employee not found")

        return self.repository.get_by_employee(db, employee_id)

    def update_task_status(self, db: Session, task_id: int, status: str):
        task = self.repository.update_status(db, task_id, status)

        if task is None:
            raise ValueError("Task not found")

        logger.info("Task status updated | Task ID=%s | Status=%s", task_id, status)
        return task

    def delete_task(self, db: Session, task_id: int):
        deleted = self.repository.delete(db, task_id)

        if not deleted:
            raise ValueError("Task not found")

        logger.info("Task deleted | Task ID=%s", task_id)
        return {"message": "Task deleted successfully"}
