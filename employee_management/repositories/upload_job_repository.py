from sqlalchemy.orm import Session

from ..models.db_upload_job import UploadJobDB


class UploadJobRepository:

    def create(
        self,
        db: Session,
        user_id: int,
        filename: str
    ) -> UploadJobDB:

        job = UploadJobDB(
            user_id=user_id,
            filename=filename,
            status="pending"
        )

        db.add(job)
        db.flush()

        return job

    def get_by_id(
        self,
        db: Session,
        job_id: int
    ) -> UploadJobDB | None:

        return db.get(UploadJobDB, job_id)