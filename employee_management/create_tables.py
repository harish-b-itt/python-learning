from .database import Base, engine

from .models.db_employee import EmployeeDB
from .models.db_task import TaskDB
from .models.db_user import UserDB


Base.metadata.create_all(bind=engine)

print("Database tables created successfully")