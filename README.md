# AI Interview Agent

A CLI-based AI Interview Agent that conducts a structured interview, evaluates responses, and generates a scorecard.

## Features
- **Interactive Interview**: Asks 5 sequential questions (Fundamentals, Concepts, Problem Solving, Role-specific, Behavioral).
- **Simulated Evaluation Engine**: Analyzes responses for Clarity, Technical Accuracy, Completeness, and Confidence using heuristic algorithms (length, keywords, structure).
- **Automated Scorecard**: Generates a detailed report with scores and a final hiring verdict.

## How to Run

1. Ensure you have Python 3 installed.
2. Run the agent:
   ```bash
   python3 interview_agent.py
   ```
3. Follow the on-screen prompts.

## Configuration
The current version uses a simulated evaluation engine for demonstration purposes. To use a real LLM (like OpenAI or Anthropic), modify the `evaluate_response` method in `interview_agent.py` to call the respective API.
