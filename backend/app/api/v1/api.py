from fastapi import APIRouter
from .routes import interview, resume_rating

api_router = APIRouter(prefix="/api/v1")
api_router.include_router(interview.router)
api_router.include_router(resume_rating.router)