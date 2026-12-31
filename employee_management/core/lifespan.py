import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from sqlalchemy import text
from starlette.concurrency import run_in_threadpool
from ..database import engine, async_engine

logger = logging.getLogger(__name__)


def check_sync_database():
    with engine.connect() as connection:
        connection.execute(text("SELECT 1"))


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Application starting")
    try:
        # Check both database engines before accepting requests.
        await run_in_threadpool(check_sync_database)
        async with async_engine.connect() as connection:
            await connection.execute(text("SELECT 1"))
        logger.info("Database connectivity verified")
        yield
    except Exception as exc:
        logger.error("Application lifespan failed | Type=%s", type(exc).__name__)
        raise
    finally:
        try:
            await async_engine.dispose()
        finally:
            await run_in_threadpool(engine.dispose)
        logger.info("Database connection pools disposed | Application stopped")
