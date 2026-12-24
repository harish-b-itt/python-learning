from .database import Base

from .models.db_employee import EmployeeDB
from .models.db_task import TaskDB

print(Base.metadata.tables.keys())