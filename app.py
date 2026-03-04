import os
import uuid
import json
import random
from typing import List, Dict, Optional
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel
from dotenv import load_dotenv

# Use OpenAI SDK
from openai import OpenAI
import google.generativeai as genai

# Load environment variables
load_dotenv()

app = FastAPI()

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

# --- Client Initialization & Circuit Breaker ---

class AIClientManager:
    def __init__(self):
        self.openai_client = None
        self.gemini_model = None
        self.openai_disabled = False
        self.gemini_disabled = False

        # Init OpenAI
        api_key = os.getenv("OPENAI_API_KEY")
        if api_key and api_key.startswith("sk-"):
            try:
                self.openai_client = OpenAI(api_key=api_key)
                print("✅ OpenAI Client Initialized")
            except Exception as e:
                print(f"⚠️ OpenAI Init Failed: {e}")
                self.openai_disabled = True
        else:
            print("⚠️ OpenAI API Key missing or invalid.")
            self.openai_disabled = True

        # Init Gemini
        gemini_key = os.getenv("GEMINI_API_KEY")
        if gemini_key:
            try:
                genai.configure(api_key=gemini_key)
                self.gemini_model = genai.GenerativeModel('gemini-pro')
                print("✅ Gemini Client Initialized")
            except Exception as e:
                print(f"⚠️ Gemini Init Failed: {e}")
                self.gemini_disabled = True
        else:
            print("⚠️ Gemini API Key missing.")
            self.gemini_disabled = True

    def get_openai(self):
        if self.openai_disabled: return None
        return self.openai_client

    def get_gemini(self):
        if self.gemini_disabled: return None
        return self.gemini_model

    def disable_openai(self, reason):
        print(f"🚫 Disabling OpenAI Client: {reason}")
        self.openai_disabled = True

    def disable_gemini(self, reason):
        print(f"🚫 Disabling Gemini Client: {reason}")
        self.gemini_disabled = True

ai_manager = AIClientManager()

# In-memory storage
interview_sessions: Dict[str, Dict] = {}

class answerRequest(BaseModel):
    session_id: str
    answer: str

@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

# Static Fallback Questions
STATIC_QUESTIONS = [
    "Tell me about a challenging technical problem you solved recently.",
    "How do you handle tight deadlines or pressure in a project?",
    "Explain the concept of RESTful APIs to someone without a technical background.",
    "What is your preferred programming language and why?",
    "Describe a time you had a disagreement with a team member. How did you resolve it?"
]

@app.post("/start")
async def start_interview():
    session_id = str(uuid.uuid4())
    
    first_question = await _generate_dynamic_question("", is_first=True)

    interview_sessions[session_id] = {
        "current_question": first_question,
        "answers": [],
        "round": 1
    }
    
    return {
        "session_id": session_id,
        "message": "Interview started",
        "question": first_question,
        "total_questions": 5,
        "current_index": 0 
    }

@app.post("/answer")
async def submit_answer(request: answerRequest):
    session_id = request.session_id
    if session_id not in interview_sessions:
        raise HTTPException(status_code=404, detail="Session not found")
    
    session = interview_sessions[session_id]
    current_round = session.get("round", 1)
    current_question = session.get("current_question", "")
    
    # Store answer
    session["answers"].append({
        "question": current_question,
        "answer": request.answer
    })
    
    # Check limit
    next_round = current_round + 1
    session["round"] = next_round
    
    if next_round > 5:
        return {
            "status": "completed",
            "message": "All questions answered. Ready for scoring."
        }
    
    # Generate next question
    next_question = await _generate_dynamic_question(request.answer, is_first=False)
    session["current_question"] = next_question
    
    return {
        "status": "next",
        "question": next_question,
        "current_index": next_round - 1
    }

@app.post("/score")
async def generate_scorecard_endpoint(request: Request):
    data = await request.json()
    session_id = data.get("session_id")
    candidate_name = data.get("candidate_name", "Candidate")
    role = data.get("role", "Full Stack Developer")

    if session_id not in interview_sessions:
        raise HTTPException(status_code=404, detail="Session not found")
    
    session = interview_sessions[session_id]
    answers = session["answers"]
    
    if not answers:
        return {"error": "No answers to score"}

    # Proceed to scoring
    scorecard = await _evaluate_answers_real(answers, candidate_name, role)
    return scorecard

# --- Helpers ---

async def _generate_dynamic_question(previous_answer, is_first=False):
    # Prepare Prompts
    if is_first:
        prompt = (
            "You are an AI technical interviewer. "
            "Generate the first interview question for a software engineering/machine learning candidate. "
            "Ask only ONE question. Do not add explanations or numbering."
        )
    else:
        prompt = (
            "You are an AI technical interviewer. "
            f"Generate the next interview question based on the candidate's previous answer: \"{previous_answer}\". "
            "Ask only ONE question. Increase difficulty gradually. Do not add explanations or numbering."
        )

    # 1. Try OpenAI
    client = ai_manager.get_openai()
    if client:
        try:
            response = client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are a professional technical interviewer."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
                max_tokens=100
            )
            return response.choices[0].message.content.strip().replace('"', '').replace("Q: ", "")
        except Exception as e:
            error_msg = str(e)
            print(f"⚠️ OpenAI Question Generation Failed: {error_msg}")
            if "insufficient_quota" in error_msg or "429" in error_msg:
                ai_manager.disable_openai("Insufficient Quota")

    # 2. Try Gemini
    model = ai_manager.get_gemini()
    if model:
        try:
            response = model.generate_content(prompt)
            return response.text.strip().replace('"', '').replace("Q: ", "")
        except Exception as e:
            print(f"⚠️ Gemini Question Generation Failed: {e}")
            # Optional: Disable Gemini on specific errors if needed

    # 3. Fallback
    return random.choice(STATIC_QUESTIONS)

async def _evaluate_answers_real(answers, name, role):
    scores_map = {}
    
    avg_clarity = 0
    avg_accuracy = 0
    avg_completeness = 0
    avg_confidence = 0
    
    # 1. Score each answer
    for i, item in enumerate(answers):
        q_text = item["question"]
        a_text = item["answer"]
        qid = f"Q{i+1}"
        
        prompt = f"""
        You are an interview evaluation engine.
        Question: {q_text}
        Answer: {a_text}
        
        Score from 1–10 for:
        Clarity
        Technical Accuracy
        Completeness
        Confidence (heuristic)
        
        Return only valid JSON in this format:
        {{
            "clarity": number,
            "accuracy": number,
            "completeness": number,
            "confidence": number,
            "justification": "short justification"
        }}
        """

        data = None

        # Try OpenAI
        client = ai_manager.get_openai()
        if client:
            try:
                res = client.chat.completions.create(
                    model="gpt-3.5-turbo",
                    messages=[{"role": "system", "content": "You are an evaluation engine. Output valid JSON only."},
                              {"role": "user", "content": prompt}],
                    temperature=0.3
                )
                content = res.choices[0].message.content
                data = _parse_json_response(content)
            except Exception as e:
                print(f"⚠️ OpenAI Scoring Failed for {qid}: {e}")
                if "insufficient_quota" in str(e) or "429" in str(e):
                    ai_manager.disable_openai("Insufficient Quota")
        
        # Try Gemini if no data yet
        if not data:
            model = ai_manager.get_gemini()
            if model:
                try:
                    res = model.generate_content(prompt)
                    data = _parse_json_response(res.text)
                except Exception as e:
                    print(f"⚠️ Gemini Scoring Failed for {qid}: {e}")

        # Fallback
        if not data:
            data = _heuristic_score(a_text)

        scores_map[qid] = data
        
        avg_clarity += int(data.get("clarity", 0))
        avg_accuracy += int(data.get("accuracy", 0))
        avg_completeness += int(data.get("completeness", 0))
        avg_confidence += int(data.get("confidence", 0))
            

    num_q = len(answers)
    if num_q == 0: num_q = 1
    
    averages = {
        "clarity": round(avg_clarity / num_q, 1),
        "accuracy": round(avg_accuracy / num_q, 1),
        "completeness": round(avg_completeness / num_q, 1),
        "confidence": round(avg_confidence / num_q, 1)
    }
    
    overall = round(sum(averages.values()) / 4, 1)
    
    # Pass/Fail
    if overall >= 7:
        verdict = "PASS"
    else:
        verdict = "FAIL"
    
    # 2. Generate Strengths & Improvements
    strengths = ["Solid communication skills", "Relevant technical terminology", "Good confidence level"]
    improvements = ["Elaborate more on details", "Provide more specific examples", "Structure answers more clearly"]

    summary_for_ai = {
        "candidate": name,
        "role": role,
        "overall_score": overall
    }
    
    feedback_prompt = f"""
    Based on these interview scores:
    {json.dumps(summary_for_ai, indent=2)}
    
    Generate:
    • 3 strengths
    • 3 areas for improvement
    
    Return JSON only:
    {{
        "strengths": ["string", "string", "string"],
        "improvements": ["string", "string", "string"]
    }}
    """

    f_data = None

    # Try OpenAI
    client = ai_manager.get_openai()
    if client:
        try:
            f_res = client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[{"role": "system", "content": "You are a career coach. Output valid JSON only."},
                          {"role": "user", "content": feedback_prompt}],
                temperature=0.5
            )
            f_data = _parse_json_response(f_res.choices[0].message.content)
        except Exception as e:
            print(f"⚠️ OpenAI Feedback generation failed: {e}")
            if "insufficient_quota" in str(e) or "429" in str(e):
                ai_manager.disable_openai("Insufficient Quota")

    # Try Gemini
    if not f_data:
        model = ai_manager.get_gemini()
        if model:
            try:
                f_res = model.generate_content(feedback_prompt)
                f_data = _parse_json_response(f_res.text)
            except Exception as e:
                print(f"⚠️ Gemini Feedback generation failed: {e}")

    if f_data:
        strengths = f_data.get("strengths", strengths)
        improvements = f_data.get("improvements", improvements)

    return {
        "candidate_name": name,
        "role": role,
        "scores": scores_map,
        "averages": averages,
        "overall": overall,
        "verdict": verdict,
        "strengths": strengths,
        "improvements": improvements
    }

def _parse_json_response(content):
    try:
        if "```" in content:
            content = content.replace("```json", "").replace("```", "").strip()
        
        start = content.find('{')
        end = content.rfind('}') + 1
        if start != -1 and end != -1:
            content = content[start:end]
        
        return json.loads(content)
    except:
        return None

def _heuristic_score(text):
    """Fallback scoring logic based on length and keywords"""
    length = len(text.split())
    # Base score on length (cap at 8)
    if length > 50: base = 8
    elif length > 20: base = 6
    else: base = 4
    
    # Add random variance (0-2)
    final = min(10, base + random.randint(0, 2))
    
    return {
        "clarity": final,
        "accuracy": final,
        "completeness": final,
        "confidence": final,
        "justification": "Fallback evaluation (API unavailable)"
    }
