import { useState } from "react";
import { startInterview } from "../services/interviewApi";

export default function ResumeUpload({ onSuccess }) {
  const [file, setFile] = useState(null);
  const [loading, setLoading] = useState(false);

  async function handleUpload() {
    setLoading(true);
    const data = await startInterview(file);
    // console.log("Interview started:", data);
    onSuccess(data);   // contains interview_id + first question
    setLoading(false);
  }

  return (
    <div className="w-full max-w-lg bg-white/10 backdrop-blur-xl border border-white/20 rounded-2xl p-8 shadow-2xl text-white">
      <h1 className="text-3xl font-bold mb-2 text-center">
        AI Interview
      </h1>
      <p className="text-center text-gray-300 mb-6">
        Upload your resume to begin the interview
      </p>

      <label className="flex flex-col items-center justify-center border-2 border-dashed border-violet-400/40 rounded-xl p-6 cursor-pointer hover:border-violet-400 transition">
        <input
          type="file"
          accept=".pdf,.doc,.docx"
          className="hidden"
          onChange={(e) => setFile(e.target.files[0])}
        />
        <span className="text-sm text-gray-300">
          {file ? file.name : "Click to upload PDF / DOCX"}
        </span>
      </label>

      <button
        onClick={handleUpload}
        disabled={!file || loading}
        className="mt-6 w-full py-3 rounded-xl bg-gradient-to-r from-violet-600 to-indigo-600 hover:opacity-90 disabled:opacity-50 transition font-semibold shadow-lg"
      >
        {loading ? "Uploading..." : "Start Interview"}
      </button>
    </div>
  );
}
