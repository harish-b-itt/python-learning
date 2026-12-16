
from sqlalchemy.orm import Session

from ..models.db_employee import EmployeeDB

# contains all the actual database operations using the ALChemy
class EmployeeRepository:

    def get_all(self, db: Session):
        return db.query(EmployeeDB).all() # query all the employee table with all() records

    def get_by_id(self, db: Session, employee_id: int):
        return db.query(EmployeeDB).filter(
            EmployeeDB.id == employee_id
        ).first() # gets employee by id and then filters the top most one with first()

    def create(self, db: Session, employee_data: dict):
        employee = EmployeeDB(**employee_data) # unpacks the dict into kwargs

        db.add(employee) # places object in the sqlalchemy session and marks for insert
        db.commit() # Commit the transaction pending changes are done when this is called
        db.refresh(employee) # after insertion then refresh with db values like ids and types

        return employee

    def update(self, db: Session, employee_id: int, employee_data: dict):
        employee = self.get_by_id(db, employee_id)

        if employee is None:
            return None

        for key, value in employee_data.items():
            setattr(employee, key, value)  # setting specific attribute instead of seperate assignemnt statements

        db.commit()
        db.refresh(employee)

        return employee

    def delete(self, db: Session, employee_id: int):
        employee = self.get_by_id(db, employee_id)

        if employee is None:
            return False

        db.delete(employee)
        db.commit()

        return True
    
    def bulk_create(self, db: Session, employees_data: list[dict]):
        employees = [
            EmployeeDB(**item) for item in employees_data
        ]

        db.add_all(employees)
        db.commit()

        for employee in employees:
            db.refresh(employee)

        return employees

