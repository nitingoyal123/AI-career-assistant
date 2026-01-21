"""
Resume-Based Interview System using LangGraph and GROQ
Parses resume, asks relevant questions, provides feedback, and conducts follow-ups
"""

import os
from typing import TypedDict, Annotated, List, Dict
from langgraph.graph import StateGraph, END
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
from langchain_core.prompts import ChatPromptTemplate
from langchain_text_splitters import RecursiveCharacterTextSplitter
import PyPDF2
import json
from operator import add

# ============= STATE DEFINITION =============
class InterviewState(TypedDict):
    """State for the interview system"""
    resume_text: str
    parsed_resume: Dict
    conversation_history: Annotated[List[dict], add]
    current_question: str
    user_answer: str
    feedback: str
    questions_asked: List[str]
    topics_covered: List[str]
    interview_complete: bool
    question_count: int
    
# ============= PDF PARSING =============
def parse_pdf_resume(pdf_path: str) -> str:
    """Extract text from PDF resume"""
    text = ""
    with open(pdf_path, 'rb') as file:
        pdf_reader = PyPDF2.PdfReader(file)
        for page in pdf_reader.pages:
            text += page.extract_text()
    return text

# ============= GRAPH NODES =============
class ResumeInterviewSystem:
    def __init__(self, groq_api_key: str, model: str = "llama-3.3-70b-versatile"):
        self.llm = ChatGroq(
            groq_api_key=groq_api_key,
            model_name=model,
            temperature=0.7
        )
        self.graph = self._build_graph()
    
    def parse_resume_node(self, state: InterviewState) -> InterviewState:
        """Parse resume into structured format"""
        prompt = ChatPromptTemplate.from_messages([
            SystemMessage(content="""You are an expert resume parser. Extract and structure information from resumes.
            Return a JSON with: name, email, phone, summary, skills (list), experience (list of dicts with company, role, duration, responsibilities), 
            education (list of dicts with degree, institution, year), projects (list), certifications (list)."""),
            HumanMessage(content=f"Parse this resume:\n\n{state['resume_text']}")
        ])
        
        response = self.llm.invoke(prompt.format_messages())
        
        try:
            # Try to extract JSON from response
            content = response.content
            if "```json" in content:
                content = content.split("```json")[1].split("```")[0].strip()
            elif "```" in content:
                content = content.split("```")[1].split("```")[0].strip()
            
            parsed = json.loads(content)
        except:
            # Fallback to basic parsing
            parsed = {
                "raw_text": state['resume_text'],
                "parsing_note": "Structured parsing failed, using raw text"
            }
        
        state['parsed_resume'] = parsed
        return state
    
    def generate_first_question_node(self, state: InterviewState) -> InterviewState:
        """Generate the first interview question based on resume"""
        resume_summary = json.dumps(state['parsed_resume'], indent=2)
        
        prompt = ChatPromptTemplate.from_messages([
            SystemMessage(content="""You are an experienced technical interviewer. Based on the candidate's resume, 
            ask a relevant opening question. Focus on their most recent or significant experience. 
            Keep it conversational and specific to their background."""),
            HumanMessage(content=f"Resume:\n{resume_summary}\n\nGenerate the first interview question.")
        ])
        
        response = self.llm.invoke(prompt.format_messages())
        question = response.content
        
        state['current_question'] = question
        state['questions_asked'].append(question)
        state['question_count'] = 1
        
        # Extract topic from resume
        if 'experience' in state['parsed_resume'] and state['parsed_resume']['experience']:
            state['topics_covered'].append(state['parsed_resume']['experience'][0].get('company', 'experience'))

        return state
    
    def evaluate_answer_node(self, state: InterviewState) -> InterviewState:
        """Evaluate user's answer and provide feedback"""
        if not state.get('user_answer'):
            state['feedback'] = "No answer provided."
            return state
        
        resume_context = json.dumps(state['parsed_resume'], indent=2)
        conversation = "\n".join([
            f"{'Q' if i % 2 == 0 else 'A'}: {msg.get('content', '')}" 
            for i, msg in enumerate(state['conversation_history'][-6:])  # Last 3 Q&A pairs
        ])
        
        prompt = ChatPromptTemplate.from_messages([
            SystemMessage(content="""You are an interviewer evaluating a candidate's answer. Provide:
            1. Brief feedback on their answer (quality, completeness, technical accuracy)
            2. One specific aspect they could improve or expand on
            Keep feedback constructive and encouraging."""),
            HumanMessage(content=f"""Resume Context:\n{resume_context}\n\n
            Recent Conversation:\n{conversation}\n\n
            Question: {state['current_question']}\n
            Answer: {state['user_answer']}\n\n
            Provide feedback:""")
        ])
        
        response = self.llm.invoke(prompt.format_messages())
        state['feedback'] = response.content

        # print (f"Evaluated answer. Feedback: {state['feedback']}")
        
        return state
    
    def generate_followup_question_node(self, state: InterviewState) -> InterviewState:
        """Generate follow-up question based on conversation"""
        resume_context = json.dumps(state['parsed_resume'], indent=2)
        conversation = "\n".join([
            f"{'Q' if i % 2 == 0 else 'A'}: {msg.get('content', '')}" 
            for i, msg in enumerate(state['conversation_history'][-8:])
        ])
        
        prompt = ChatPromptTemplate.from_messages([
            SystemMessage(content="""You are conducting a technical interview. Based on the conversation and resume:
            1. Generate a relevant follow-up question that either:
               - Dives deeper into their previous answer
               - Explores another aspect from their resume
               - Tests their technical knowledge related to their experience
            2. Cover different topics from the resume progressively
            3. Keep questions specific and relevant to their actual experience"""),
            HumanMessage(content=f"""Resume:\n{resume_context}\n\n
            Conversation so far:\n{conversation}\n\n
            Topics covered: {', '.join(state['topics_covered'])}\n
            Questions asked: {state['question_count']}\n\n
            Generate the next question:""")
        ])
        
        response = self.llm.invoke(prompt.format_messages())
        question = response.content
        
        state['current_question'] = question
        state['questions_asked'].append(question)
        state['question_count'] += 1
        
        # print(f"Generated follow-up question: {question}")

        return state
    
    def check_completion_node(self, state: InterviewState) -> InterviewState:
        """Check if interview should continue"""
        # Interview completes after 8-10 questions or if explicitly requested
        if state['question_count'] >= 10:
            state['interview_complete'] = True
        
        return state
    
    def _should_continue(self, state: InterviewState) -> str:
        """Routing function to determine next step"""
        if state.get('interview_complete', False):
            return "end"
        return "continue"
    
    def _build_graph(self) -> StateGraph:
        """Build the LangGraph workflow"""
        workflow = StateGraph(InterviewState)
        
        # Add nodes
        workflow.add_node("parse_resume", self.parse_resume_node)
        workflow.add_node("first_question", self.generate_first_question_node)
        workflow.add_node("evaluate_answer", self.evaluate_answer_node)
        workflow.add_node("followup_question", self.generate_followup_question_node)
        workflow.add_node("check_completion", self.check_completion_node)
        
        # Define edges
        workflow.set_entry_point("parse_resume")
        workflow.add_edge("parse_resume", "first_question")
        workflow.add_edge("evaluate_answer", "check_completion")
        
        # Conditional edges
        workflow.add_conditional_edges(
            "check_completion",
            self._should_continue,
            {
                "continue": "followup_question",
                "end": END
            }
        )
        workflow.add_edge("followup_question", END)
        workflow.add_edge("first_question", END)
        
        return workflow.compile()
    
    def start_interview(self, pdf_path: str) -> Dict:
        """Initialize interview with resume"""
        resume_text = parse_pdf_resume(pdf_path)
        
        initial_state = {
            "resume_text": resume_text,
            "parsed_resume": {},
            "conversation_history": [],
            "current_question": "",
            "user_answer": "",
            "feedback": "",
            "questions_asked": [],
            "topics_covered": [],
            "interview_complete": False,
            "question_count": 0
        }
        
        # Run through parse and first question generation
        result = self.graph.invoke(initial_state)
        return result
    
    def process_answer(self, state: InterviewState, user_answer: str) -> Dict:
        """Process user answer and generate next question"""
        # Update state with user answer
        state['user_answer'] = user_answer
        state['conversation_history'].append({
            "role": "assistant",
            "content": state['current_question']
        })
        state['conversation_history'].append({
            "role": "user", 
            "content": user_answer
        })
        
        # Run evaluation and generate next question
        state = self.evaluate_answer_node(state)
        state = self.check_completion_node(state)
        
        if not state['interview_complete']:
            state = self.generate_followup_question_node(state)
        
        return state