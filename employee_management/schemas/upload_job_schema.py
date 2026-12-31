from datetime import datetime
from pydantic import BaseModel, ConfigDict


class UploadJobResponse(BaseModel):

    id: int
    filename: str
    status: str

    total_records: int
    processed_records: int
    inserted_records: int
    invalid_records: int
    duplicate_records: int

    error_message: str | None
    result: dict | None

    created_at: datetime
    started_at: datetime | None
    completed_at: datetime | None

    model_config = ConfigDict(from_attributes=True)