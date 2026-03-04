import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

api_key = os.getenv("OPENAI_API_KEY")

print(f"DEBUG: Read API Key: {api_key[:10]}... (length: {len(api_key) if api_key else 0})")

if not api_key:
    print("❌ Error: OPENAI_API_KEY is missing in .env file.")
    exit(1)

if api_key.startswith("your_api_key"):
    print("❌ Error: You haven't replaced the placeholder in the .env file.")
    exit(1)

try:
    client = OpenAI(api_key=api_key)
    print("Attempting to connect to OpenAI API...")
    
    response = client.chat.completions.create(
        model="gpt-3.5-turbo",
        messages=[{"role": "user", "content": "Hello, are you working?"}],
        max_tokens=10
    )
    
    print("\n✅ SUCCESS! The API key is working.")
    print("Response from AI:", response.choices[0].message.content)
    
except Exception as e:
    print("\n❌ API CONNECTION FAILED.")
    print(f"Error details: {e}")
