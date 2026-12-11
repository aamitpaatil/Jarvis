import os
import time
from dotenv import load_dotenv
from google import genai
from google.genai import types
from groq import Groq

load_dotenv()

SYSTEM_PROMPT = (
    "You are Jarvis, a voice assistant. Your replies are spoken aloud. "
    "Answer in one to three short sentences. Use plain spoken English only: "
    "no markdown, no asterisks, no headings, no bullet lists, no emojis."
)

GEMINI_MODEL = "your-working-gemini-model-name"   # keep the exact name that already works for you
GROQ_MODEL = "llama-3.3-70b-versatile"            # check console.groq.com for current model names
COOLDOWN_SECONDS = 300

gemini_client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY"),
    http_options=types.HttpOptions(
        timeout=15000,
        retry_options=types.HttpRetryOptions(attempts=1),
    ),
)
groq_client = Groq(api_key=os.getenv("GROQ_API_KEY"), timeout=15, max_retries=0)


def ask_gemini(text):
    response = gemini_client.models.generate_content(
        model=GEMINI_MODEL,
        contents=text,
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_PROMPT,