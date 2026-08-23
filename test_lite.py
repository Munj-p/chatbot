import os
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")
genai.configure(api_key=api_key)

try:
    model = genai.GenerativeModel("models/gemini-flash-lite-latest")
    response = model.generate_content("Hi")
    print("✅ Lite model worked!")
except Exception as e:
    print(f"❌ Lite model failed: {e}")
