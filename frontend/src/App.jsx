import { Routes, Route } from "react-router-dom";
import Dashboard from "./pages/Dashboard";
import Interview from "./pages/Interview";
import ResumeRating from "./pages/ResumeRating";

export default function App() {
  return (
    <div className="min-h-screen bg-gradient-to-br from-[#0f0724] via-[#2b1055] to-[#3c1d6b]">
      <Routes>
        <Route path="/" element={<Dashboard />} />
        <Route path="/interview" element={<Interview />} />
        <Route path="/resume-rating" element={<ResumeRating />} />
      </Routes>
    </div>
  );
}
