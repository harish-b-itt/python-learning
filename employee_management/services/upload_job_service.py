import logging
from pathlib import Path
from datetime import datetime, timezone
from time import monotonic
from sqlalchemy.orm import Session

from ..database import SessionLocal
from ..repositories.upload_job_repository import UploadJobRepository
from .employee_service import EmployeeService


logger = logging.getLogger(__name__)


class UploadJobService:

    def __init__(self):
        self.repository = UploadJobRepository()
        self.employee_service = EmployeeService()

    def create_job(
        self,
        db: Session,
        user_id: int,
        filename: str
    ) -> int:

        try:
            job = self.repository.create(
                db, user_id, filename
            )

            job_id = job.id
            db.commit()

            logger.info("CSV job created | Job ID=%s | User ID=%s", job_id, user_id)
            return job_id

        except Exception:
            db.rollback()
            raise
    
    def get_job(self, db: Session, job_id: int):
        return self.repository.get_by_id(db, job_id)

    def process_csv(self, job_id: int, file_path: str):

        try:
            with SessionLocal() as db:

                job = self.repository.get_by_id(db, job_id)

                if job is None:
                    logger.warning("CSV job not found | Job ID=%s", job_id)
                    return

                job.status = "processing"
                job.started_at = datetime.now(timezone.utc)

                db.commit()

                logger.info("CSV job processing started | Job ID=%s", job_id)

                with open(file_path, "rb") as file:
                    result = self.employee_service.upload_csv(
                        db, file
                    )

                job.status = "completed"
                job.total_records = result["total_records"]
                job.processed_records = result["total_records"]
                job.inserted_records = result["inserted_records"]
                job.invalid_records = result["invalid_records"]
                job.duplicate_records = result["duplicate_records"]
                job.result = result
                job.completed_at = datetime.now(timezone.utc)

                db.commit()
                logger.info(
                    "CSV job completed | Job ID=%s | Result=%s | Inserted=%s | Duration=%.4fs",
                    job_id, result["status"], result["inserted_records"], result["execution_time_seconds"]
                )

        except Exception:
            logger.exception("CSV job %s failed", job_id)

            with SessionLocal() as db:
                job = self.repository.get_by_id(db, job_id)

                if job is not None:
                    job.status = "failed"
                    job.error_message = "CSV processing failed"
                    job.completed_at = datetime.now(timezone.utc)

                    db.commit()

        finally:
            Path(file_path).unlink(missing_ok=True)
    
    def update_progress(
        self,
        job_id: int,
        processed_records: int,
        invalid_records: int,
        duplicate_records: int
    ):
        with SessionLocal() as db:
            try:
                job = self.repository.get_by_id(db, job_id)

                if job is None or job.status != "processing":
                    return

                job.processed_records = processed_records
                job.invalid_records = invalid_records
                job.duplicate_records = duplicate_records

                db.commit()

            except Exception:
                db.rollback()
                logger.exception(
                    "Failed to update progress for job %s",
                    job_id
                )