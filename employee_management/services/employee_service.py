
import csv
import io
import time

from typing import BinaryIO

from sqlalchemy.orm import Session
from pydantic import ValidationError

from ..repositories.employee_repository import EmployeeRepository
from ..schemas.employee_schema import EmployeeCreate
#Buisness logic of application lives here

class EmployeeService:

    BATCH_SIZE = 500
    MAX_ERRORS = 100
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
    

    # bathc processing core function for csv processing.
    def upload_csv(self, db: Session, file: BinaryIO):

        start_time = time.perf_counter() # performance timer

        total_records = 0
        inserted_records = 0
        invalid_records = 0
        duplicate_records = 0
        batches_processed = 0

        errors = []

        try:

            with io.TextIOWrapper( #Wraps binary file system
                file,
                encoding="utf-8-sig",
                newline="" # correct handle for newline characters
            ) as csv_file: # converting csv 

                reader = csv.DictReader(
                    csv_file,
                    strict=True
                ) # reading the csv as dicts

                required_columns = {
                    "name", "salary", "phone"
                }

                headers = reader.fieldnames

                if not headers or not required_columns.issubset(headers):
                    raise ValueError(
                        "CSV must contain name, salary and phone columns"
                    ) # header count validatiomn

                if len(headers) != len(set(headers)):
                    raise ValueError(
                        "CSV contains duplicate column names"
                    )

                for batch in self._read_batches(reader):

                    batches_processed += 1
                    total_records += len(batch)

                    valid_records, invalid_count = (
                        self._validate_batch(batch, errors)
                    )

                    invalid_records += invalid_count

                    unique_records, duplicate_count = (
                        self._remove_duplicates(
                            db, valid_records, errors
                        )
                    )

                    duplicate_records += duplicate_count

                    inserted_records += (
                        self.repository.bulk_create(
                            db, unique_records
                        )
                    )

                if total_records == 0:
                    raise ValueError(
                        "CSV contains no employee records"
                    )

            db.commit()

        except UnicodeDecodeError:

            db.rollback()

            raise ValueError(
                "CSV must use UTF-8 encoding"
            )

        except csv.Error as error:

            db.rollback()

            raise ValueError(
                f"Invalid CSV format: {error}"
            )

        except Exception:

            db.rollback()
            raise

        execution_time = time.perf_counter() - start_time

        failed_records = invalid_records + duplicate_records

        if failed_records == 0:
            status = "success"

        elif inserted_records == 0:
            status = "failed"

        else:
            status = "partial_success"

        return {
            "status": status,
            "total_records": total_records,
            "inserted_records": inserted_records,
            "invalid_records": invalid_records,
            "duplicate_records": duplicate_records,
            "failed_records": failed_records,
            "batch_size": self.BATCH_SIZE,
            "batches_processed": batches_processed,
            "execution_time_seconds": round(execution_time, 4),
            "records_per_second": round(
                total_records / execution_time, 2
            ) if execution_time > 0 else 0,
            "errors_truncated": failed_records > len(errors),
            "errors": errors
        }

    def _read_batches(self, reader):

        batch = []

        for row_number, row in enumerate(reader, start=2):

            batch.append((row_number, row))

            if len(batch) == self.BATCH_SIZE:
                yield batch
                batch = []

        if batch:
            yield batch # using generators for incremental reading as batches
        
    # validating the records in the batch how many are corect and how many are wrong
    def _validate_batch(self, batch, errors):

        valid_records = []
        invalid_count = 0

        for row_number, row in batch:

            try:
                if None in row:
                    raise ValueError("Unexpected extra CSV values")

                employee = EmployeeCreate.model_validate(row) # uses pydantic advanced validation in one statment instead of suing custom logic 

                valid_records.append(
                    (row_number, employee.model_dump())
                )

            except ValidationError as error:

                invalid_count += 1

                if len(errors) < self.MAX_ERRORS:

                    errors.append({
                        "row": row_number,
                        "type": "validation_error",
                        "details": [
                            {
                                "field": ".".join(
                                    str(item) for item in err["loc"]
                                ),
                                "message": err["msg"]
                            }
                            for err in error.errors()
                        ]
                    })

            except ValueError as error:

                invalid_count += 1

                if len(errors) < self.MAX_ERRORS:
                    errors.append({
                        "row": row_number,
                        "type": "validation_error",
                        "message": str(error)
                    })

        return valid_records, invalid_count # returns valid and invalid counts and records 

    # removing the duplicates of the phone numbers and validating for repeated ones
    def _remove_duplicates(self, db, valid_records, errors):

        phones = [
            employee["phone"]
            for _, employee in valid_records
        ]

        existing_phones = self.repository.get_existing_phones(
            db, phones
        )

        unique_records = []
        duplicate_count = 0

        for row_number, employee in valid_records:

            phone = employee["phone"]

            if phone in existing_phones:

                duplicate_count += 1

                if len(errors) < self.MAX_ERRORS:

                    errors.append({
                        "row": row_number,
                        "type": "duplicate",
                        "field": "phone",
                        "message": "Phone number already exists"
                    })

                continue

            existing_phones.add(phone)

            unique_records.append(employee)

        return unique_records, duplicate_count # returns unique and duplicate counts