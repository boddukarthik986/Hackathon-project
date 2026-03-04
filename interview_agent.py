#!/usr/bin/env python3
import time
import sys
import random
import textwrap

# Simple ANSI color codes for terminal output
class Colors:
    HEADER = '\033[95m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    GREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'

def type_writer(text, speed=0.02):
    """Simulates typing effect for the AI agent."""
    for char in text:
        sys.stdout.write(char)
        sys.stdout.flush()
        # Randomize speed slightly for realism
        time.sleep(speed + random.uniform(0, 0.01))
    print()

def simulate_thinking():
    """Simulates AI 'thinking' or processing."""
    sys.stdout.write(f"{Colors.CYAN}Processing response...{Colors.ENDC}")
    sys.stdout.flush()
    for _ in range(3):
        time.sleep(0.5)
        sys.stdout.write(f"{Colors.CYAN}.{Colors.ENDC}")
        sys.stdout.flush()
    print("\n")

class InterviewAgent:
    def __init__(self):
        self.candidate_name = ""
        self.candidate_role = ""
        self.responses = []
        self.scores = []
        
        self.questions = [
            "Explain what machine learning is in simple terms.",
            "What is the difference between supervised and unsupervised learning?",
            "If a dataset contains missing values, what steps would you take before training a model?",
            "How would you use machine learning to detect fraud in online transactions?",
            "Why should we hire you for this role?" # Behavioral
        ]

    def start_interview(self):
        """Main interview loop."""
        print(f"{Colors.HEADER}============================================{Colors.ENDC}")
        print(f"{Colors.HEADER}    AI INTERVIEW AGENT & EVALUATION ENGINE   {Colors.ENDC}")
        print(f"{Colors.HEADER}============================================{Colors.ENDC}\n")
        
        type_writer(f"{Colors.BOLD}Agent:{Colors.ENDC} Hello. I am your AI Interviewer today.")
        type_writer(f"{Colors.BOLD}Agent:{Colors.ENDC} Please enter your name and the role you are applying for.")
        
        print(f"{Colors.GREEN}--------------------------------------------{Colors.ENDC}")
        self.candidate_name = input(f"{Colors.BLUE}Name: {Colors.ENDC}").strip()
        self.candidate_role = input(f"{Colors.BLUE}Role: {Colors.ENDC}").strip()
        print(f"{Colors.GREEN}--------------------------------------------{Colors.ENDC}\n")

        type_writer(f"{Colors.BOLD}Agent:{Colors.ENDC} Thank you, {self.candidate_name}. Let's begin the interview for the {self.candidate_role} position.")
        type_writer(f"{Colors.BOLD}Agent:{Colors.ENDC} I will ask you 5 questions. Please answer as clearly and thoroughly as possible.\n")

        for i, question in enumerate(self.questions):
            self.ask_question(i + 1, question)

        self.generate_scorecard()

    def ask_question(self, q_num, question):
        """Asks a single question and handles the response."""
        type_writer(f"{Colors.BOLD}Q{q_num}: {question}{Colors.ENDC}")
        
        # Capture response
        print(f"{Colors.BLUE}Your Answer (press Enter when done):{Colors.ENDC}")
        response = input(f"{Colors.BLUE}> {Colors.ENDC}").strip()
        
        # Store response
        self.responses.append(response)
        
        # Evaluate response
        simulate_thinking()
        self.evaluate_response(question, response)

    def evaluate_response(self, question, response):
        """
        Evaluates the response. 
        NOTE: In a real production system, this would call an LLM API (e.g., OpenAI, Anthropic).
        For this standalone, "working" agent demo, we use a heuristic simulation based on 
        length, keyword matching, and structure to generate scores.
        """
        
        # Heuristic 1: Length (Completeness/Detail)
        word_count = len(response.split())
        score_completeness = min(10, max(2, word_count // 5))  # Rough estimate
        
        # Heuristic 2: Keywords (Technical Accuracy)
        # Simple keyword sets for demonstration
        keywords = {
            "machine learning": ["data", "train", "model", "algorithm", "learn", "predict"],
            "supervised": ["label", "target", "teacher", "classification", "regression", "cluster"],
            "missing": ["impute", "drop", "mean", "median", "visualization", "check"],
            "fraud": ["anomaly", "pattern", "real-time", "historical", "transaction"],
            "hire": ["skill", "experience", "passionate", "team", "contribute"]
        }
        
        # Find relevant keywords based on question content
        found_keywords = 0
        target_keys = []
        for key, val in keywords.items():
            if key in question.lower():
                target_keys = val
                break
        
        if not target_keys: # Fallback for questions not in map
            target_keys = ["I", "me", "my"] 

        for k in target_keys:
            if k in response.lower():
                found_keywords += 1
        
        score_accuracy = min(10, 4 + found_keywords * 2)

        # Heuristic 3: Structure/Filler words (Clarity & Confidence)
        fillers = ["um", "uh", "maybe", "like", "sort of"]
        filler_count = sum(1 for w in response.lower().split() if w in fillers)
        score_clarity = max(1, 10 - filler_count)
        score_confidence = max(1, 10 - filler_count - (1 if word_count < 10 else 0))

        # Randomize slightly to feel more organic/less robotic
        score_clarity = min(10, max(1, score_clarity + random.randint(-1, 1)))
        score_accuracy = min(10, max(1, score_accuracy + random.randint(-1, 1)))
        score_completeness = min(10, max(1, score_completeness + random.randint(-1, 1)))
        score_confidence = min(10, max(1, score_confidence + random.randint(-1, 1)))

        self.scores.append({
            "clarity": score_clarity,
            "accuracy": score_accuracy,
            "completeness": score_completeness,
            "confidence": score_confidence
        })

    def generate_scorecard(self):
        """Generates and prints the final scorecard."""
        type_writer(f"{Colors.BOLD}Agent:{Colors.ENDC} Thank you. I have analyzed your responses. Generating scorecard...\n")
        time.sleep(1.5)

        print(f"{Colors.HEADER}-----------------------------------{Colors.ENDC}")
        print(f"{Colors.HEADER}        INTERVIEW SCORECARD        {Colors.ENDC}")
        print(f"{Colors.HEADER}-----------------------------------{Colors.ENDC}")
        print(f"Candidate Name: {self.candidate_name}")
        print(f"Role: {self.candidate_role}\n")

        print(f"{Colors.UNDERLINE}Per-Question Scores:{Colors.ENDC}")
        avg_clarity = 0
        avg_accuracy = 0
        avg_completeness = 0
        avg_confidence = 0

        for i, score in enumerate(self.scores):
            print(f"Q{i+1}: Clarity {score['clarity']} | Accuracy {score['accuracy']} | Completeness {score['completeness']} | Confidence {score['confidence']}")
            avg_clarity += score['clarity']
            avg_accuracy += score['accuracy']
            avg_completeness += score['completeness']
            avg_confidence += score['confidence']

        # Calculate Averages
        avg_clarity /= 5
        avg_accuracy /= 5
        avg_completeness /= 5
        avg_confidence /= 5
        
        overall_score = (avg_clarity + avg_accuracy + avg_completeness + avg_confidence) / 4

        print(f"\n{Colors.UNDERLINE}Average Scores:{Colors.ENDC}")
        print(f"Clarity: {avg_clarity:.1f}")
        print(f"Technical Accuracy: {avg_accuracy:.1f}")
        print(f"Completeness: {avg_completeness:.1f}")
        print(f"Confidence: {avg_confidence:.1f}")
        
        print(f"\n{Colors.BOLD}Overall Interview Score (out of 10): {overall_score:.1f}{Colors.ENDC}")

        # Verdict Logic
        print(f"\n{Colors.UNDERLINE}Final Verdict:{Colors.ENDC}")
        verdict = ""
        color = Colors.ENDC
        if overall_score >= 8.5:
            verdict = "Strong Hire"
            color = Colors.GREEN
        elif overall_score >= 7.0:
            verdict = "Hire"
            color = Colors.CYAN
        elif overall_score >= 5.0:
            verdict = "Borderline"
            color = Colors.WARNING
        else:
            verdict = "Reject"
            color = Colors.FAIL
        
        print(f"{color}{Colors.BOLD}Verdict: {verdict}{Colors.ENDC}")

        # Justification generator (Mock)
        print(f"\n{Colors.UNDERLINE}Justification:{Colors.ENDC}")
        if verdict in ["Strong Hire", "Hire"]:
            print(f"The candidate demonstrated strong knowledge of core concepts and communicated effectively.")
            print(f"Responses were well-structured and demonstrated confidence appropriate for the role.")
        elif verdict == "Borderline":
            print(f"The candidate has some understanding but lacked depth in key areas.")
            print(f"Communication was efficient, but technical details were inconsistent.")
        else:
            print(f"The candidate struggled with fundamental concepts and lacked confidence.")
            print(f"Responses were significantly brief or off-topic.")

        # Strengths & Weaknesses (Mock logic based on relative sub-scores)
        print(f"\n{Colors.UNDERLINE}Top Strengths:{Colors.ENDC}")
        metrics = {"Clarity": avg_clarity, "Accuracy": avg_accuracy, "Completeness": avg_completeness, "Confidence": avg_confidence}
        sorted_metrics = sorted(metrics.items(), key=lambda x: x[1], reverse=True)
        for name, _ in sorted_metrics[:2]:
            print(f"• Consistently high {name}")
        
        print(f"\n{Colors.UNDERLINE}Areas for Improvement:{Colors.ENDC}")
        for name, val in sorted_metrics[-2:]:
            if val < 8: # Only mention if actually low
                print(f"• Could improve {name}")
            else:
                 print(f"• Maintain high standards in {name}")

        print(f"\n{Colors.HEADER}============================================{Colors.ENDC}")

if __name__ == "__main__":
    try:
        agent = InterviewAgent()
        agent.start_interview()
    except KeyboardInterrupt:
        print(f"\n\n{Colors.FAIL}Interview terminated by user.{Colors.ENDC}")
        sys.exit(0)
