"""
Resume Rating System with/without Job Description
Uses LangGraph and GROQ to analyze and rate resumes
"""

import os
import json
from typing import TypedDict, Annotated, List, Dict, Optional
from langgraph.graph import StateGraph, END
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_core.prompts import ChatPromptTemplate
import PyPDF2
from datetime import datetime
from operator import add

# ============= STATE DEFINITION =============
class ResumeRatingState(TypedDict):
    """State for resume rating system"""
    resume_text: str
    jd_text: Optional[str]
    parsed_resume: Dict
    parsed_jd: Optional[Dict]
    rating_criteria: Dict
    individual_scores: Dict
    overall_score: float
    strengths: List[str]
    weaknesses: List[str]
    recommendations: List[str]
    detailed_analysis: str
    match_percentage: Optional[float]  # Only with JD
    missing_skills: Optional[List[str]]  # Only with JD

# ============= PDF PARSING =============
def parse_pdf(pdf_path: str) -> str:
    """Extract text from PDF file"""
    text = ""
    with open(pdf_path, 'rb') as file:
        pdf_reader = PyPDF2.PdfReader(file)
        for page in pdf_reader.pages:
            text += page.extract_text() + "\n"
    return text.strip()

# ============= RESUME RATING SYSTEM =============
class ResumeRatingSystem:
    def __init__(self, groq_api_key: str, model: str = "llama-3.3-70b-versatile"):
        self.llm = ChatGroq(
            groq_api_key=groq_api_key,
            model_name=model,
            temperature=0.3  # Lower temperature for consistent ratings
        )
    
    # ============= PARSING NODES =============
    def parse_resume_node(self, state: ResumeRatingState) -> ResumeRatingState:
        """Parse resume into structured format"""
        prompt = ChatPromptTemplate.from_messages([
            SystemMessage(content="""You are an expert resume parser. Extract detailed information.
            Return JSON with:
            - name, email, phone, location
            - summary/objective
            - skills (categorized: technical, soft, tools, languages)
            - experience (array with: company, role, duration, responsibilities, achievements)
            - education (array with: degree, institution, year, gpa if present)
            - projects (array with: name, description, technologies)
            - certifications (array)
            - total_experience_years (calculated)
            """),
            HumanMessage(content=f"Parse this resume:\n\n{state['resume_text']}")
        ])
        
        response = self.llm.invoke(prompt.format_messages())
        
        try:
            content = response.content
            if "```json" in content:
                content = content.split("```json")[1].split("```")[0].strip()
            elif "```" in content:
                content = content.split("```")[1].split("```")[0].strip()
            parsed = json.loads(content)
        except:
            parsed = {"raw_text": state['resume_text'], "parsing_error": True}
        
        state['parsed_resume'] = parsed
        return state
    
    def parse_jd_node(self, state: ResumeRatingState) -> ResumeRatingState:
        """Parse job description into structured format"""
        if not state.get('jd_text'):
            state['parsed_jd'] = None
            return state
        
        prompt = ChatPromptTemplate.from_messages([
            SystemMessage(content="""You are an expert JD parser. Extract key information.
            Return JSON with:
            - job_title
            - company
            - required_skills (array)
            - preferred_skills (array)
            - required_experience_years
            - education_requirements
            - key_responsibilities (array)
            - nice_to_have (array)
            """),
            HumanMessage(content=f"Parse this job description:\n\n{state['jd_text']}")
        ])
        
        response = self.llm.invoke(prompt.format_messages())
        
        try:
            content = response.content
            if "```json" in content:
                content = content.split("```json")[1].split("```")[0].strip()
            elif "```" in content:
                content = content.split("```")[1].split("```")[0].strip()
            parsed = json.loads(content)
        except:
            parsed = {"raw_text": state['jd_text'], "parsing_error": True}
        
        state['parsed_jd'] = parsed
        return state
    
    # ============= RATING NODES (WITHOUT JD) =============
    def rate_resume_general_node(self, state: ResumeRatingState) -> ResumeRatingState:
        """Rate resume based on general best practices (no JD)"""
        resume_data = json.dumps(state['parsed_resume'], indent=2)
        
        prompt = ChatPromptTemplate.from_messages([
            SystemMessage(content="""You are an expert resume reviewer. Rate the resume on these criteria (0-10 each):
            
            1. **Formatting & Structure** (10 points): Layout, readability, organization, length
            2. **Content Quality** (10 points): Clarity, specificity, action verbs, quantifiable achievements
            3. **Experience Relevance** (10 points): Career progression, role descriptions, impact demonstrated
            4. **Skills Presentation** (10 points): Skill variety, technical depth, relevance to career level
            5. **Education & Certifications** (10 points): Qualifications, additional learning, relevance
            6. **Projects & Achievements** (10 points): Innovation, complexity, measurable results
            7. **Professional Summary** (10 points): Compelling, concise, value proposition clear
            8. **Overall Impression** (10 points): Professionalism, attention to detail, marketability
            
            Return JSON with:
            - individual_scores: {criterion: score}
            - overall_score: average (0-10)
            - strengths: [array of 3-5 key strengths]
            - weaknesses: [array of 3-5 areas for improvement]
            - recommendations: [array of 5-7 specific actionable suggestions]
            - detailed_analysis: comprehensive paragraph explaining the rating
            """),
            HumanMessage(content=f"Rate this resume:\n\n{resume_data}")
        ])
        
        response = self.llm.invoke(prompt.format_messages())
        
        try:
            content = response.content
            if "```json" in content:
                content = content.split("```json")[1].split("```")[0].strip()
            elif "```" in content:
                content = content.split("```")[1].split("```")[0].strip()
            rating_data = json.loads(content)
            
            state['individual_scores'] = rating_data.get('individual_scores', {})
            state['overall_score'] = rating_data.get('overall_score', 0)
            state['strengths'] = rating_data.get('strengths', [])
            state['weaknesses'] = rating_data.get('weaknesses', [])
            state['recommendations'] = rating_data.get('recommendations', [])
            state['detailed_analysis'] = rating_data.get('detailed_analysis', '')
            
        except Exception as e:
            # Fallback rating
            state['overall_score'] = 5.0
            state['detailed_analysis'] = f"Error in detailed analysis: {str(e)}"
            state['strengths'] = ["Resume received"]
            state['weaknesses'] = ["Unable to analyze fully"]
            state['recommendations'] = ["Please review resume format"]
        
        return state
    
    # ============= RATING NODES (WITH JD) =============
    def rate_resume_with_jd_node(self, state: ResumeRatingState) -> ResumeRatingState:
        """Rate resume against job description"""
        resume_data = json.dumps(state['parsed_resume'], indent=2)
        jd_data = json.dumps(state['parsed_jd'], indent=2)
        
        prompt = ChatPromptTemplate.from_messages([
            SystemMessage(content="""You are an expert ATS system and recruiter. Rate how well this resume matches the job description.
            
            Rate on these criteria (0-10 each):
            1. **Skills Match** (10 points): Required vs possessed skills
            2. **Experience Match** (10 points): Years and type of experience alignment
            3. **Education Match** (10 points): Degree and qualifications alignment
            4. **Responsibilities Alignment** (10 points): Past work vs JD requirements
            5. **Technical Stack Match** (10 points): Tools, technologies, frameworks
            6. **Domain Knowledge** (10 points): Industry/domain experience relevance
            7. **Achievement Relevance** (10 points): Past achievements applicable to role
            8. **Cultural Fit Indicators** (10 points): Soft skills, values, work style
            
            Also calculate:
            - match_percentage: 0-100% overall fit
            - missing_skills: critical skills from JD not in resume
            
            Return JSON with:
            - individual_scores: {criterion: score}
            - overall_score: average (0-10)
            - match_percentage: 0-100
            - strengths: [array of match strengths]
            - weaknesses: [array of gaps/mismatches]
            - missing_skills: [critical skills to develop]
            - recommendations: [specific suggestions to improve match]
            - detailed_analysis: comprehensive paragraph
            """),
            HumanMessage(content=f"Resume:\n{resume_data}\n\nJob Description:\n{jd_data}")
        ])
        
        response = self.llm.invoke(prompt.format_messages())
        
        try:
            content = response.content
            if "```json" in content:
                content = content.split("```json")[1].split("```")[0].strip()
            elif "```" in content:
                content = content.split("```")[1].split("```")[0].strip()
            rating_data = json.loads(content)
            
            state['individual_scores'] = rating_data.get('individual_scores', {})
            state['overall_score'] = rating_data.get('overall_score', 0)
            state['match_percentage'] = rating_data.get('match_percentage', 0)
            state['strengths'] = rating_data.get('strengths', [])
            state['weaknesses'] = rating_data.get('weaknesses', [])
            state['missing_skills'] = rating_data.get('missing_skills', [])
            state['recommendations'] = rating_data.get('recommendations', [])
            state['detailed_analysis'] = rating_data.get('detailed_analysis', '')
            
        except Exception as e:
            state['overall_score'] = 5.0
            state['match_percentage'] = 50.0
            state['detailed_analysis'] = f"Error in detailed analysis: {str(e)}"
        
        return state
    
    # ============= BUILD GRAPHS =============
    def _build_graph_without_jd(self) -> StateGraph:
        """Build workflow for rating resume without JD"""
        workflow = StateGraph(ResumeRatingState)
        
        workflow.add_node("parse_resume", self.parse_resume_node)
        workflow.add_node("rate_general", self.rate_resume_general_node)
        
        workflow.set_entry_point("parse_resume")
        workflow.add_edge("parse_resume", "rate_general")
        workflow.add_edge("rate_general", END)
        
        return workflow.compile()
    
    def _build_graph_with_jd(self) -> StateGraph:
        """Build workflow for rating resume with JD"""
        workflow = StateGraph(ResumeRatingState)
        
        workflow.add_node("parse_resume", self.parse_resume_node)
        workflow.add_node("parse_jd", self.parse_jd_node)
        workflow.add_node("rate_with_jd", self.rate_resume_with_jd_node)
        
        workflow.set_entry_point("parse_resume")
        workflow.add_edge("parse_resume", "parse_jd")
        workflow.add_edge("parse_jd", "rate_with_jd")
        workflow.add_edge("rate_with_jd", END)
        
        return workflow.compile()
    
    # ============= MAIN RATING FUNCTIONS =============
    def rate_resume(self, resume_path: str, jd_path: Optional[str] = None) -> Dict:
        """
        Rate a resume with or without job description
        
        Args:
            resume_path: Path to resume PDF
            jd_path: Optional path to job description PDF or text file
        
        Returns:
            Dictionary with rating results
        """
        # Parse resume
        resume_text = parse_pdf(resume_path)
        
        # Initialize state
        initial_state = {
            "resume_text": resume_text,
            "jd_text": None,
            "parsed_resume": {},
            "parsed_jd": None,
            "rating_criteria": {},
            "individual_scores": {},
            "overall_score": 0.0,
            "strengths": [],
            "weaknesses": [],
            "recommendations": [],
            "detailed_analysis": "",
            "match_percentage": None,
            "missing_skills": None
        }
        
        # Check if JD provided
        if jd_path:
            if jd_path.endswith('.pdf'):
                initial_state['jd_text'] = parse_pdf(jd_path)
            else:
                with open(jd_path, 'r', encoding='utf-8') as f:
                    initial_state['jd_text'] = f.read()
            
            # Use JD-aware graph
            graph = self._build_graph_with_jd()
        else:
            # Use general rating graph
            graph = self._build_graph_without_jd()
        
        # Execute rating
        result = graph.invoke(initial_state)
        
        return result
    
    def rate_multiple_resumes(self, resume_paths: List[str], jd_path: Optional[str] = None) -> List[Dict]:
        """
        Rate multiple resumes and rank them
        
        Args:
            resume_paths: List of paths to resume PDFs
            jd_path: Optional path to job description
        
        Returns:
            List of rating results sorted by score
        """
        results = []
        
        for resume_path in resume_paths:
            try:
                print(f"Rating: {resume_path}...")
                result = self.rate_resume(resume_path, jd_path)
                result['resume_file'] = os.path.basename(resume_path)
                results.append(result)
            except Exception as e:
                print(f"Error rating {resume_path}: {str(e)}")
                continue
        
        # Sort by overall score (descending)
        results.sort(key=lambda x: x.get('overall_score', 0), reverse=True)
        
        return results

# ============= REPORTING UTILITIES =============
def generate_text_report(rating_result: Dict, has_jd: bool = False) -> str:
    """Generate a formatted text report"""
    report = []
    report.append("=" * 80)
    report.append("RESUME RATING REPORT")
    report.append("=" * 80)
    report.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    report.append(f"Candidate: {rating_result.get('parsed_resume', {}).get('name', 'N/A')}")
    report.append("")
    
    # Overall Score
    overall = rating_result.get('overall_score', 0)
    report.append(f"OVERALL SCORE: {overall:.1f}/10.0 ⭐")
    
    if has_jd and rating_result.get('match_percentage'):
        match = rating_result.get('match_percentage', 0)
        report.append(f"JD MATCH: {match:.1f}% 🎯")
    
    report.append("")
    report.append("-" * 80)
    
    # Individual Scores
    report.append("DETAILED SCORES:")
    report.append("-" * 80)
    for criterion, score in rating_result.get('individual_scores', {}).items():
        bars = "█" * int(score) + "░" * (10 - int(score))
        report.append(f"{criterion:.<40} {score:.1f}/10 {bars}")
    
    report.append("")
    report.append("-" * 80)
    
    # Strengths
    report.append("✅ STRENGTHS:")
    report.append("-" * 80)
    for i, strength in enumerate(rating_result.get('strengths', []), 1):
        report.append(f"{i}. {strength}")
    
    report.append("")
    report.append("-" * 80)
    
    # Weaknesses
    report.append("⚠️  AREAS FOR IMPROVEMENT:")
    report.append("-" * 80)
    for i, weakness in enumerate(rating_result.get('weaknesses', []), 1):
        report.append(f"{i}. {weakness}")
    
    # Missing Skills (if JD provided)
    if has_jd and rating_result.get('missing_skills'):
        report.append("")
        report.append("-" * 80)
        report.append("🎯 MISSING SKILLS (from JD):")
        report.append("-" * 80)
        for i, skill in enumerate(rating_result.get('missing_skills', []), 1):
            report.append(f"{i}. {skill}")
    
    report.append("")
    report.append("-" * 80)
    
    # Recommendations
    report.append("💡 RECOMMENDATIONS:")
    report.append("-" * 80)
    for i, rec in enumerate(rating_result.get('recommendations', []), 1):
        report.append(f"{i}. {rec}")
    
    report.append("")
    report.append("-" * 80)
    
    # Detailed Analysis
    report.append("📊 DETAILED ANALYSIS:")
    report.append("-" * 80)
    report.append(rating_result.get('detailed_analysis', 'N/A'))
    
    report.append("")
    report.append("=" * 80)
    
    return "\n".join(report)

def save_report_to_file(rating_result: Dict, output_path: str, has_jd: bool = False):
    """Save rating report to file"""
    report = generate_text_report(rating_result, has_jd)
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(report)
    print(f"Report saved to: {output_path}")

def generate_comparison_report(results: List[Dict], has_jd: bool = False) -> str:
    """Generate comparison report for multiple resumes"""
    report = []
    report.append("=" * 80)
    report.append("RESUME COMPARISON REPORT")
    report.append("=" * 80)
    report.append(f"Total Resumes Analyzed: {len(results)}")
    report.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    report.append("")
    report.append("-" * 80)
    report.append("RANKING:")
    report.append("-" * 80)
    
    for i, result in enumerate(results, 1):
        name = result.get('parsed_resume', {}).get('name', 'Unknown')
        score = result.get('overall_score', 0)
        file = result.get('resume_file', 'N/A')
        
        if has_jd and result.get('match_percentage'):
            match = result.get('match_percentage', 0)
            report.append(f"{i}. {name:.<40} Score: {score:.1f}/10 | Match: {match:.1f}%")
        else:
            report.append(f"{i}. {name:.<40} Score: {score:.1f}/10")
        
        report.append(f"   File: {file}")
        report.append("")
    
    report.append("=" * 80)
    
    return "\n".join(report)