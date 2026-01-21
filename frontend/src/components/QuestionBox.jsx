export default function QuestionBox({ question, loading }) {
  return (
    <div className="space-y-2">
      <div className="text-xs text-violet-300 uppercase tracking-wider">
        Interview Question
      </div>

      <div className="bg-black/30 border border-white/20 rounded-xl p-5 shadow-inner">
        <p className="text-lg leading-relaxed text-white">
          {loading ? "AI is thinking..." : question}
        </p>
      </div>
    </div>
  );
}
