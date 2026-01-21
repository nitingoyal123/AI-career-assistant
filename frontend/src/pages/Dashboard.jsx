import { useNavigate } from "react-router-dom";

export default function Dashboard() {
  const navigate = useNavigate();

  return (
    <div className="min-h-screen flex items-center justify-center px-6">
      <div className="max-w-5xl w-full">
        
        <h1 className="text-4xl font-bold text-white text-center mb-12">
          AI Career Assistant
        </h1>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
          
          {/* AI Interview Card */}
          <FeatureCard
            title="AI Interview"
            description="Resume-driven mock interviews powered by AI questions."
            action="Start Interview"
            onClick={() => navigate("/interview")}
          />

          {/* Resume Rating Card */}
          <FeatureCard
            title="Resume Rating"
            description="Get your resume scored against a job description."
            action="Rate Resume"
            onClick={() => navigate("/resume-rating")}
          />

        </div>
      </div>
    </div>
  );
}

function FeatureCard({ title, description, action, onClick }) {
  return (
    <div
      onClick={onClick}
      className="cursor-pointer bg-white/10 backdrop-blur-xl border border-white/20 
                 rounded-2xl p-8 shadow-2xl text-white 
                 hover:scale-[1.02] transition-transform"
    >
      <h2 className="text-2xl font-semibold mb-3">{title}</h2>
      <p className="text-gray-300 mb-6">{description}</p>
      <button className="px-5 py-2 rounded-xl bg-gradient-to-r from-violet-600 to-indigo-600 font-semibold">
        {action}
      </button>
    </div>
  );
}
