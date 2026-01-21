export async function rateResume(resumeFile, jobDescription) {
  const formData = new FormData();
  formData.append("resume", resumeFile);

  if (jobDescription) {
    formData.append("job_description", jobDescription);
  }

  const res = await fetch(
    "http://localhost:8000/api/v1/resume-rating/rate",
    {
      method: "POST",
      body: formData,
    }
  );

  if (!res.ok) {
    throw new Error("Resume rating failed");
  }

  return res.json();
}
