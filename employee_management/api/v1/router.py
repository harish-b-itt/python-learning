from fastapi import APIRouter

from .auth_routes import router as auth_router
from .employee_routes import router as employee_router
from .user_routes import router as user_router
from .task_routes import router as task_router


v1_router = APIRouter()

v1_router.include_router(auth_router)
v1_router.include_router(employee_router)
v1_router.include_router(user_router)
v1_router.include_router(task_router)