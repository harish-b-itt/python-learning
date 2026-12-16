
from sqlalchemy.orm import Session

from ..repositories.employee_repository import EmployeeRepository

import csv
import io

#Buisness logic of application lives here

class EmployeeService:

    def __init__(self):
        self.repository = EmployeeRepository()

    def get_employees(self, db: Session):
        return self.repository.get_all(db)

    def get_employee(self, db: Session, employee_id: int): # using this to check and validate before sending and getting the response. and allowing for insertion
        employee = self.repository.get_by_id(db, employee_id)

        if employee is None:
            raise ValueError("Employee not found") # because the schema and structure validation is done but buisness is not so we do it here and return the values

        return employee

    def add_employee(self, db: Session, employee_data: dict):
        return self.repository.create(db, employee_data)

    def update_employee(self, db: Session, employee_id: int, employee_data: dict):
        employee = self.repository.update(db, employee_id, employee_data)

        if employee is None:
            raise ValueError("Employee not found")

        return employee

    def delete_employee(self, db: Session, employee_id: int):
        deleted = self.repository.delete(db, employee_id)

        if not deleted:
            raise ValueError("Employee not found")

        return {"message": "Employee deleted successfully"}
    

    # uses multipart from python libraries for files like csv and text files
    def upload_csv(self, db: Session, file_content: bytes):
        try:
            content = file_content.decode("utf-8-sig")
            reader = csv.DictReader(io.StringIO(content))

            required_columns = {"name", "salary", "phone"}

            if not reader.fieldnames or not required_columns.issubset(reader.fieldnames):
                raise ValueError("CSV must contain name, salary and phone columns")

            employees = []

            for row in reader:
                name = row["name"].strip()
                phone = row["phone"].strip()
                salary = int(row["salary"])

                if len(name) < 2 or not phone or salary <= 0:
                    raise ValueError("Invalid employee data in CSV")

                employees.append({
                    "name": name,
                    "salary": salary,
                    "phone": phone
                })

            if not employees:
                raise ValueError("CSV contains no employee records")

            return self.repository.bulk_create(db, employees)

        except (ValueError, KeyError) as error:
            db.rollback()
            raise ValueError(str(error))
        except Exception:
            db.rollback()
            raise
