from datetime import datetime

from sqlalchemy import (
    String, Integer, ForeignKey,
    DateTime, Text, func
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from ..database import Base


class UploadJobDB(Base):
    __tablename__ = "upload_jobs"

    id: Mapped[int] = mapped_column(primary_key=True)

    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id"),
        nullable=False,
        index=True
    )

    filename: Mapped[str] = mapped_column(
        String(255), nullable=False
    )

    status: Mapped[str] = mapped_column(
        String(20), default="pending", nullable=False
    )

    total_records: Mapped[int] = mapped_column(
        Integer, default=0
    )

    processed_records: Mapped[int] = mapped_column(
        Integer, default=0
    )

    inserted_records: Mapped[int] = mapped_column(
        Integer, default=0
    )

    invalid_records: Mapped[int] = mapped_column(
        Integer, default=0
    )

    duplicate_records: Mapped[int] = mapped_column(
        Integer, default=0
    )

    error_message: Mapped[str | None] = mapped_column(
        Text, nullable=True
    )

    result: Mapped[dict | None] = mapped_column(
        JSONB, nullable=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    started_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    completed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )