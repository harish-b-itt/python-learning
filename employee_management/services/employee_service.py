import logging

import csv
import io
import time
import asyncio
from typing import Callable
from sqlalchemy.ext.asyncio import AsyncSession
from ..repositories.async_employee_repository import AsyncEmployeeRepository
from typing import BinaryIO
from ..models.db_user import UserDB
from sqlalchemy.orm import Session
from pydantic import ValidationError
from sqlalchemy.exc import IntegrityError
from ..repositories.user_repository import UserRepository
from ..repositories.employee_repository import EmployeeRepository
from ..schemas.employee_schema import EmployeeCreate
#Buisness logic of application lives here

logger = logging.getLogger(__name__)


class EmployeeService:

    BATCH_SIZE = 500
    MAX_ERRORS = 100

    def __init__(self):
        self.repository = EmployeeRepository()
        self.async_repository = AsyncEmployeeRepository()

    def get_employees(self, db: Session):
        return self.repository.get_all(db)

    def get_employee(self, db: Session, employee_id: int): # using this to check and validate before sending and getting the response. and allowing for insertion
        employee = self.repository.get_by_id(db, employee_id)

        if employee is None:
            raise ValueError("Employee not found") # because the schema and structure validation is done but buisness is not so we do it here and return the values

        return employee

    def add_employee(self, db: Session, employee_data: dict):
        employee = self.repository.create(db, employee_data)
        logger.info("Employee created | Employee ID=%s", employee.id)
        return employee

    def update_employee(self, db: Session, employee_id: int, employee_data: dict):
        employee = self.repository.update(db, employee_id, employee_data)

        if employee is None:
            raise ValueError("Employee not found")

        logger.info("Employee updated | Employee ID=%s", employee_id)
        return employee

    def delete_employee(self, db: Session, employee_id: int):
        deleted = self.repository.delete(db, employee_id)

        if not deleted:
            raise ValueError("Employee not found")

        logger.info("Employee deleted | Employee ID=%s", employee_id)
        return {"message": "Employee deleted successfully"}
    

    def link_user(
        self, db: Session, employee_id: int, user_id: int
    ):

        employee = self.repository.get_by_id(db, employee_id)

        if employee is None:
            raise ValueError("Employee not found")

        user = UserRepository().get_by_id(db, user_id)

        if user is None:
            raise ValueError("User not found")

        if not user.is_active:
            raise ValueError("User account is inactive")

        if employee.user_id == user_id:
            return employee

        if employee.user_id is not None:
            raise ValueError("Employee already has a linked account")

        existing_employee = self.repository.get_by_user_id(
            db, user_id
        )

        if existing_employee is not None:
            raise ValueError("User is already linked to another employee")

        employee.user_id = user_id

        try:
            db.commit()
        except IntegrityError as exc:
            db.rollback()
            raise ValueError("Account linking conflict") from exc

        db.refresh(employee)
        logger.info("Employee account linked | Employee ID=%s | User ID=%s", employee_id, user_id)

        return employee

    # async function which read the csv file concurrently usning the async keyword.
    async def upload_csv_async(
        self, db: AsyncSession, file: BinaryIO
    ):

        logger.info("CSV processing started | Mode=async")
        start_time = time.perf_counter()

        total_records = 0
        inserted_records = 0
        invalid_records = 0
        duplicate_records = 0
        batches_processed = 0

        errors = []

        try:

            with io.TextIOWrapper(
                file,
                encoding="utf-8-sig",
                newline=""
            ) as csv_file:

                reader = csv.DictReader(
                    csv_file,
                    strict=True
                )

                required_columns = {
                    "name", "salary", "phone"
                }

                headers = reader.fieldnames

                if not headers or not required_columns.issubset(headers):
                    raise ValueError(
                        "CSV must contain name, salary and phone columns"
                    )

                if len(headers) != len(set(headers)):
                    raise ValueError(
                        "CSV contains duplicate column names"
                    )

                batches = self._read_batches(reader)

                while True:

                    batch = await asyncio.to_thread(
                        next, batches, None
                    )

                    if batch is None:
                        break

                    batches_processed += 1
                    total_records += len(batch)

                    valid_records, invalid_count = (
                        await asyncio.to_thread(
                            self._validate_batch,
                            batch,
                            errors
                        )
                    )

                    invalid_records += invalid_count

                    unique_records, duplicate_count = (
                        await self._remove_duplicates_async(
                            db, valid_records, errors
                        )
                    )

                    duplicate_records += duplicate_count

                    inserted_records += (
                        await self.async_repository.bulk_create(
                            db, unique_records
                        )
                    )

                if total_records == 0:
                    raise ValueError(
                        "CSV contains no employee records"
                    )

            await db.commit()

        except UnicodeDecodeError:

            await db.rollback()

            raise ValueError(
                "CSV must use UTF-8 encoding"
            )

        except csv.Error as error:

            await db.rollback()

            raise ValueError(
                f"Invalid CSV format: {error}"
            )

        except BaseException:

            await db.rollback()
            raise

        execution_time = time.perf_counter() - start_time

        failed_records = invalid_records + duplicate_records

        if failed_records == 0:
            status = "success"

        elif inserted_records == 0:
            status = "failed"

        else:
            status = "partial_success"

        logger.info(
            "CSV processing finished | Mode=async | Status=%s | Total=%s | Inserted=%s | Invalid=%s | Duplicates=%s | Duration=%.4fs",
            status, total_records, inserted_records, invalid_records, duplicate_records, execution_time
        )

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
    # bathc processing core function for csv processing. callback function for receivinf the processed, invalid and duplicate reocrds
    def upload_csv(self, db: Session, file: BinaryIO,
        progress_callback: Callable[[int, int, int], None] | None = None
    ):

        logger.info("CSV processing started | Mode=sync")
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
                
                if progress_callback is not None:
                    progress_callback(
                        total_records,
                        invalid_records,
                        duplicate_records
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

        logger.info(
            "CSV processing finished | Mode=sync | Status=%s | Total=%s | Inserted=%s | Invalid=%s | Duplicates=%s | Duration=%.4fs",
            status, total_records, inserted_records, invalid_records, duplicate_records, execution_time
        )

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

        return self._filter_duplicates(
            valid_records, existing_phones, errors
        )


    async def _remove_duplicates_async(
        self, db, valid_records, errors
    ):

        phones = [
            employee["phone"]
            for _, employee in valid_records
        ]

        existing_phones = await self.async_repository.get_existing_phones(
            db, phones
        )

        return self._filter_duplicates(
            valid_records, existing_phones, errors
        )


    def _filter_duplicates(
        self, valid_records, existing_phones, errors
    ):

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

        return unique_records, duplicate_count

    def assign_manager(
        self, db: Session, employee_id: int, manager_id: int
        ):
        employee = self.repository.get_by_id(db, employee_id)
        manager = self.repository.get_by_id(db, manager_id)

        if employee is None:
            raise ValueError("Employee not found")

        if manager is None:
            raise ValueError("Manager not found")

        if employee_id == manager_id:
            raise ValueError("Employee cannot manage themselves")

        if manager.user is None or not manager.user.is_active:
            raise ValueError("Manager must have an active user account")

        roles = {role.name for role in manager.user.roles}

        if "manager" not in roles:
            raise ValueError("Selected employee does not have Manager role")

        # Prevent circular reporting relationships
        current = manager
        visited = set()

        while current is not None:
            if current.id == employee_id or current.id in visited:
                raise ValueError("Circular reporting relationship")

            visited.add(current.id)
            current = current.manager

        employee.manager_id = manager_id

        try:
            db.commit()
        except Exception:
            db.rollback()
            raise

        db.refresh(employee)
        logger.info("Manager assigned | Employee ID=%s | Manager ID=%s", employee_id, manager_id)

        return employee

    def get_visible_employees(
        self, db: Session, current_user: UserDB
    ):
        roles = {role.name for role in current_user.roles}

        if roles.intersection({"admin", "hr"}):
            return self.repository.get_all(db)

        employee = self.repository.get_by_user_id(
            db, current_user.id
        )

        if employee is None:
            return []

        if "manager" in roles:
            return self.repository.get_team_members(
                db, employee.id
            )

        if roles.intersection({"developer", "tester"}):
            return [employee]

        return []