
from sqlalchemy.orm import Session

from ..models.db_task import TaskDB


class TaskRepository:

    def create(self, db: Session, employee_id: int, task_data: dict):
        task = TaskDB(
            **task_data,
            employee_id=employee_id
        )

        db.add(task)
        db.commit()
        db.refresh(task)

        return task

    def get_by_employee(self, db: Session, employee_id: int):
        return db.query(TaskDB).filter(
            TaskDB.employee_id == employee_id
        ).all()

    def get_by_id(self, db: Session, task_id: int):
        return db.query(TaskDB).filter(
            TaskDB.id == task_id
        ).first()

    def update_status(self, db: Session, task_id: int, status: str):
        task = self.get_by_id(db, task_id)

        if task is None:
            return None

        task.status = status
        db.commit()
        db.refresh(task)

        return task

    def delete(self, db: Session, task_id: int):
        task = self.get_by_id(db, task_id)

        if task is None:
            return False

        db.delete(task)
        db.commit()

        return True
