from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from app.services.resume_rating_service import rate_resume

router = APIRouter(prefix="/resume-rating", tags=["Resume Rating"])

@router.post("/rate")
async def rate_resume_api(
    resume: UploadFile = File(...),
    job_description: str | None = Form(None)
):
    try:
        resume_bytes = await resume.read()
        return rate_resume(resume_bytes, job_description)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
