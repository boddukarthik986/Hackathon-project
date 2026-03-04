import requests
import time

BASE_URL = "http://localhost:8000"

def test_interview_flow():
    print("Testing Interview Flow...")
    
    # 1. Start Interview
    try:
        resp = requests.post(f"{BASE_URL}/start")
        if resp.status_code != 200:
            print(f"❌ /start failed: {resp.text}")
            return
        data = resp.json()
        session_id = data["session_id"]
        print(f"✅ Started Session: {session_id}")
    except Exception as e:
        print(f"❌ Connection failed: {e}")
        return

    # 2. Answer Questions
    for i in range(5):
        answer_payload = {
            "session_id": session_id,
            "answer": f"This is a test answer for question {i+1}. ensuring it is long enough to pass heuristic check."
        }
        resp = requests.post(f"{BASE_URL}/answer", json=answer_payload)
        if resp.status_code != 200:
            print(f"❌ /answer failed at Q{i+1}: {resp.text}")
            return
        
        step_data = resp.json()
        print(f"✅ Answered Q{i+1}. Status: {step_data.get('status')}")
        
    # 3. Score
    score_payload = {
        "session_id": session_id,
        "candidate_name": "Test User",
        "role": "Tester"
    }
    resp = requests.post(f"{BASE_URL}/score", json=score_payload)
    if resp.status_code != 200:
        print(f"❌ /score failed: {resp.text}")
        return
        
    score_data = resp.json()
    print("✅ Scoring Complete.")
    print(f"Overall Score: {score_data.get('overall')}")
    print(f"Verdict: {score_data.get('verdict')}")
    
if __name__ == "__main__":
    test_interview_flow()
