
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

# database_type+driver://username:password@host:port/database_name
DATABASE_URL = "postgresql+psycopg://postgres:Harish#45@localhost:5432/employee_management_db"

engine = create_engine(DATABASE_URL)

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