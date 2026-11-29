from fastapi import APIRouter
from .views import router as user_views

router = APIRouter()

# Include all user routes
router.include_router(user_views)