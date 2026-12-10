from fastapi import APIRouter
from app.api.v1.routes.auth import router as auth_router
from app.api.v1.routes.users import router as users_router
from app.api.v1.routes.curriculum import router as curriculum_router
from app.api.v1.routes.learning import router as learning_router
from app.api.v1.routes.admin import router as admin_router

api_router = APIRouter()
api_router.include_router(auth_router)
api_router.include_router(users_router)
api_router.include_router(curriculum_router)
api_router.include_router(learning_router)
api_router.include_router(admin_router)
