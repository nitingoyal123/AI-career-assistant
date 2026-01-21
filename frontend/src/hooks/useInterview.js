import { useState } from "react";
import { submitAnswer, endInterview } from "../services/interviewApi";

export function useInterview() {
  const [interviewId, setInterviewId] = useState(null);
  const [question, setQuestion] = useState("");
  const [answer, setAnswer] = useState("");
  const [ended, setEnded] = useState(false);
  const [loading, setLoading] = useState(false);
  const [feedback, setFeedback] = useState("");

  async function nextQuestion() {
    if (!answer.trim()) return;

    setLoading(true);
    try {
      const res = await submitAnswer(interviewId, answer);

      setFeedback(res.feedback || "");
      setAnswer("");

      if (res.completed) {
        setEnded(true);
      } else {
        setQuestion(res.question);
      }
    } catch (err) {
      console.error("Failed to submit answer:", err);
    } finally {
      setLoading(false);
    }
  }

  async function finishInterview() {
    await endInterview(interviewId);
    setEnded(true);
  }

  return {
    interviewId,
    setInterviewId,
    question,
    setQuestion,
    answer,
    setAnswer,
    feedback,
    nextQuestion,
    finishInterview,
    ended,
    loading,
  };
}
