import { useState } from "react";
import { rateResume } from "../services/resumeRatingApi";

export default function ResumeRating() {
  const [resume, setResume] = useState(null);
  const [jd, setJd] = useState("");
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);

  async function handleRating() {
    setLoading(true);
    try {
      const data = await rateResume(resume, jd);
      setResult(data);
    } catch (err) {
      console.error("Rating failed:", err);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="min-h-screen flex items-center justify-center px-6">
      <div className="w-full max-w-3xl bg-white/10 backdrop-blur-xl border border-white/20 rounded-2xl p-8 shadow-2xl text-white space-y-6">

        <h2 className="text-3xl font-bold text-center">Resume Rating</h2>
        <p className="text-center text-gray-300">
          Upload your resume and compare it against a Job Description
        </p>

        {/* Resume Upload */}
        <input
          type="file"
          accept=".pdf,.doc,.docx"
          onChange={(e) => setResume(e.target.files[0])}
          className="block w-full text-sm text-gray-300"
        />

        {/* JD Input (optional) */}
        <textarea
          className="w-full min-h-[140px] p-4 rounded-xl bg-black/40 border border-white/20 
                     focus:outline-none focus:ring-2 focus:ring-violet-500"
          placeholder="Paste Job Description here (optional)..."
          value={jd}
          onChange={(e) => setJd(e.target.value)}
        />

        {/* Action Button */}
        <button
          onClick={handleRating}
          disabled={!resume || loading}
          className="w-full py-3 rounded-xl bg-gradient-to-r from-emerald-500 to-teal-500 
                     font-semibold disabled:opacity-50"
        >
          {loading ? "Analyzing Resume..." : "Rate Resume"}
        </button>

        {/* Result */}
        {result && (
          <div className="mt-6 bg-black/30 rounded-xl p-6 border border-white/20 space-y-4">

            <h3 className="text-xl font-semibold">
              Overall Score:{" "}
              <span className="text-emerald-400">
                {result.overall_score}/10
              </span>
            </h3>

            {typeof result.match_percentage === "number" && (
              <p className="text-emerald-300">
                JD Match: {result.match_percentage}%
              </p>
            )}

            <ListSection title="Strengths" items={result.strengths} />
            <ListSection title="Weaknesses" items={result.weaknesses} />
            <ListSection title="Missing Skills" items={result.missing_skills} />
            <ListSection title="Recommendations" items={result.recommendations} />

            {result.detailed_analysis && (
              <div>
                <h4 className="font-semibold mb-1">Detailed Analysis</h4>
                <p className="text-gray-300 text-sm">
                  {result.detailed_analysis}
                </p>
              </div>
            )}

          </div>
        )}

      </div>
    </div>
  );
}

function ListSection({ title, items }) {
  if (!Array.isArray(items) || items.length === 0) return null;

  return (
    <div>
      <h4 className="font-semibold mb-1">{title}</h4>
      <ul className="list-disc list-inside text-gray-300 space-y-1 text-sm">
        {items.map((item, idx) => (
          <li key={idx}>{item}</li>
        ))}
      </ul>
    </div>
  );
}
