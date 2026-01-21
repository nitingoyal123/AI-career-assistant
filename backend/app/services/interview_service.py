import uuid
from typing import Dict
from app.storage.sessions import interview_sessions
from app.core.config import settings
from resume_interview import ResumeInterviewSystem

interview_system = ResumeInterviewSystem(
    groq_api_key=settings.GROQ_API_KEY,
    model=settings.MODEL_NAME
)

class InterviewService:

    @staticmethod
    def start_interview(pdf_path: str) -> Dict:
        state = interview_system.start_interview(pdf_path)
        interview_id = str(uuid.uuid4())

        interview_sessions[interview_id] = state

        print("Interview started with question : ", state["current_question"])

        return {
            "interview_id": interview_id,
            "question": state["current_question"]
        }

    @staticmethod
    def submit_answer(interview_id: str, answer: str) -> Dict:
        state = interview_sessions.get(interview_id)
        if not state:
            raise ValueError("Invalid interview session")

        updated_state = interview_system.process_answer(state, answer)
        interview_sessions[interview_id] = updated_state

        print("Next question : ", updated_state.get("current_question"))

        return {
            "question": updated_state.get("current_question"),
            "feedback": updated_state.get("feedback"),
            "completed": updated_state.get("interview_complete")
        }

    @staticmethod
    def end_interview(interview_id: str):
        interview_sessions.pop(interview_id, None)
