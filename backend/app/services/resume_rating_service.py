import tempfile
from resume_rating import ResumeRatingSystem
from app.core.config import settings

rating_system = ResumeRatingSystem(
    groq_api_key=settings.GROQ_API_KEY,
    model=settings.MODEL_NAME
)

def rate_resume(resume_file, job_description: str | None):
    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
        tmp.write(resume_file)
        resume_path = tmp.name

    if job_description:
        with tempfile.NamedTemporaryFile(delete=False, suffix=".txt") as jd_tmp:
            jd_tmp.write(job_description.encode("utf-8"))
            jd_path = jd_tmp.name
    else:
        jd_path = None

    result = rating_system.rate_resume(resume_path, jd_path)

    return {
        "overall_score": result.get("overall_score"),
        "match_percentage": result.get("match_percentage"),
        "individual_scores": result.get("individual_scores"),
        "strengths": result.get("strengths"),
        "weaknesses": result.get("weaknesses"),
        "missing_skills": result.get("missing_skills"),
        "recommendations": result.get("recommendations"),
        "detailed_analysis": result.get("detailed_analysis"),
    }