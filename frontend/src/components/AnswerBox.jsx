export default function AnswerBox({ answer, setAnswer }) {
  return (
    <div className="space-y-2">
      <div className="text-xs text-violet-300 uppercase tracking-wider">
        Your Answer
      </div>

      <textarea
        className="w-full min-h-37.5 p-4 rounded-xl bg-black/40 border border-white/20 
                   focus:outline-none focus:ring-2 focus:ring-violet-500 
                   text-white placeholder-gray-400 resize-none"
        placeholder="Type your answer here..."
        value={answer}
        onChange={(e) => setAnswer(e.target.value)}
      />
    </div>
  );
}
