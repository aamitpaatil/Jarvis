import os
from dotenv import load_dotenv
from google import genai
from groq import Groq

load_dotenv()

print("--- Gemini ---")
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
for m in client.models.list():
    print(m.name)

print("\n--- Groq ---")
for m in Groq(api_key=os.getenv("GROQ_API_KEY")).models.list().data:
    print(m.id)