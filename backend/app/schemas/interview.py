from pydantic import BaseModel

class InterviewStartResponse(BaseModel):
    interview_id: str
    question: str

class InterviewAnswerRequest(BaseModel):
    interview_id: str
    answer: str

class InterviewAnswerResponse(BaseModel):
    question: str | None
    feedback: str | None
    completed: bool
