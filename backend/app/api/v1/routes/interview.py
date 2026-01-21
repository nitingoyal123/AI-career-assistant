from fastapi import APIRouter, UploadFile, File, HTTPException
from app.services.interview_service import InterviewService
from app.schemas.interview import *
import os
import tempfile
from app.schemas.interview import (
    InterviewAnswerRequest,
    InterviewAnswerResponse
)

router = APIRouter(prefix="/interview", tags=["Interview"])

@router.post("/start", response_model=InterviewStartResponse)
async def start_interview(resume: UploadFile = File(...)):
    try:
        # Create OS-safe temp file
        suffix = os.path.splitext(resume.filename)[1]
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            tmp.write(await resume.read())
            resume_path = tmp.name

        return InterviewService.start_interview(resume_path)

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    
@router.post("/answer", response_model=InterviewAnswerResponse)
async def submit_answer(payload: InterviewAnswerRequest):
    try:
        return InterviewService.submit_answer(
            interview_id=payload.interview_id,
            answer=payload.answer
        )
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/end")
async def end_interview(interview_id: str):
    InterviewService.end_interview(interview_id)
    return {"success": True}
