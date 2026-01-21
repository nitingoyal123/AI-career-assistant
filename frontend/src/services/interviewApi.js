const API_BASE = "http://localhost:8000/api/v1";

export async function startInterview(resumeFile) {
  const formData = new FormData();
  formData.append("resume", resumeFile);

  const res = await fetch(`${API_BASE}/interview/start`, {
    method: "POST",
    body: formData,
  });

  if (!res.ok) throw new Error("Failed to start interview");
  return res.json();
}

export async function submitAnswer(interviewId, answer) {
  const res = await fetch(`${API_BASE}/interview/answer`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      interview_id: interviewId,
      answer: answer,
    }),
  });

  if (!res.ok) throw new Error("Failed to submit answer");
  return res.json();
}

export async function endInterview(interviewId) {
  const res = await fetch(
    `${API_BASE}/interview/end?interview_id=${interviewId}`,
    { method: "POST" }
  );

  if (!res.ok) throw new Error("Failed to end interview");
  return res.json();
}
