import sys
import uvicorn
print(f"Python version: {sys.version}")
print(f"Uvicorn version: {uvicorn.__version__}")
try:
    import google.generativeai as genai
    print(f"Google GenerativeAI version: {genai.__version__}")
    
    import jinja2
    print(f"Jinja2 version: {jinja2.__version__}")
except ImportError as e:
    print(f"ImportError: {e}")
except Exception as e:
    print(f"Error: {e}")

print("Sanity check passed.")
