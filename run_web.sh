#!/bin/bash
echo "Starting AI Interview Web Agent..."
echo "Open http://localhost:8000 in your browser."

# check if .env exists
if [ ! -f .env ]; then
    echo "WARNING: .env file not found. Please create one with your OPENAI_API_KEY."
    echo "cp .env.example .env"
fi

python3 -m uvicorn app:app --reload --host 0.0.0.0 --port 8000
