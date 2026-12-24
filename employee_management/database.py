
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from .core.config import settings
from sqlalchemy.ext.asyncio import (
    create_async_engine,
    AsyncSession,
    async_sessionmaker
)

# database_type+driver://username:password@host:port/database_name
# DATABASE_URL = "postgresql+psycopg://postgres:Harish#45@localhost:5432/employee_management_db"
DATABASE_URL = settings.database_url
# creates an connection with pool so whenever we need we can perform action manages the DB Connection
engine = create_engine(DATABASE_URL)

# creates session for the DB operations like avoids boiler plate instead of instances for every operation.
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

async_engine = create_async_engine(
    DATABASE_URL,
    pool_pre_ping=True
)

AsyncSessionLocal = async_sessionmaker(
    bind=async_engine,
    class_=AsyncSession,
    expire_on_commit=False, # keeps loaded ORM attributes available after commit
    autoflush=False 
)


async def get_async_db():
    async with AsyncSessionLocal() as db:
        yield db