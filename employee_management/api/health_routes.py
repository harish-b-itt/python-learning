import logging

from fastapi import APIRouter, HTTPException
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from employee_management.database import SessionLocal


router = APIRouter(prefix="/health", tags=["Health"])

logger = logging.getLogger(__name__)


@router.get("")
def health_check():
    return {"status": "healthy"}


@router.get("/ready")
def readiness_check():
    try:
        with SessionLocal() as db:
            db.execute(text("SELECT 1"))

        return {
            "status": "ready",
            "database": "connected"
        }

    except SQLAlchemyError:
        logger.exception("Database connectivity check failed")

        raise HTTPException(
            status_code=503,
            detail="Database unavailable"
        )