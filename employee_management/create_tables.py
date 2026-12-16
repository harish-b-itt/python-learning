from .database import engine, Base
from .models.db_employee import EmployeeDB
from .models.db_task import TaskDB

Base.metadata.create_all(bind=engine)

print("Database tables created successfully")