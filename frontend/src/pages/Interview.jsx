import ResumeUpload from "../components/ResumeUpload";
import { useInterview } from "../hooks/useInterview";

export default function Interview() {
  const interview = useInterview();

  if (!interview.interviewId) {
    return (
      <ResumeUpload
        onSuccess={(data) => {
          interview.setInterviewId(data.interview_id);
          interview.setQuestion(data.question);
        }}
      />
    );
  }

  if (interview.ended) {
    return (
      <div className="text-white text-xl">
        Interview Completed 🎉
      </div>
    );
  }

  return (
    <div className="space-y-4 text-white">
      <h2 className="text-lg font-semibold">
        {interview.question}
      </h2>

      <textarea
        className="w-full p-3 rounded bg-black/40"
        value={interview.answer}
        onChange={(e) => interview.setAnswer(e.target.value)}
      />

      {interview.feedback && (
        <div className="text-sm text-emerald-300">
          {interview.feedback}
        </div>
      )}

      <div className="flex gap-3">
        <button
          onClick={interview.nextQuestion}
          disabled={interview.loading}
          className="px-4 py-2 bg-green-600 rounded"
        >
          {interview.loading ? "Thinking..." : "Next"}
        </button>

        <button
          onClick={interview.finishInterview}
          className="px-4 py-2 bg-red-600 rounded"
        >
          Submit
        </button>
      </div>
    </div>
  );
}
