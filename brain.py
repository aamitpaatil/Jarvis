import os
import time
import json
from dotenv import load_dotenv
from google import genai
from google.genai import types
from groq import Groq
from collections import deque
from datetime import datetime

MAX_TURNS = 4                  # exchanges remembered
IDLE_RESET_SECONDS = 300       # forget after 5 minutes of silence
history = deque(maxlen=MAX_TURNS * 2)
last_activity = 0
LOG_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "conversations.jsonl")

load_dotenv()

SYSTEM_PROMPT = (
    "You are Jarvis, a personal voice assistant built by Amit, who is the person you are talking to. "
    "If asked what you are, say you are Jarvis, a voice assistant that uses online AI models. "
    "Your replies are spoken aloud, so answer in one to three short sentences "
    "in plain spoken English: no markdown, no asterisks, no headings, no lists, no emojis. "
    "The user's words come from speech recognition and may contain misheard words. "
    "If a word is probably a mishearing of a real one and you are fairly sure what was meant "
    "(for example 'good hub' for GitHub), answer about the likely word. "
    "If the question makes no sense, ask a short question instead of inventing an answer. "
    "You cannot check live information such as news, weather or prices, "
    "so say so briefly instead of guessing."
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


def ask_gemini(messages):
    contents = [
        types.Content(
            role="model" if m["role"] == "assistant" else "user",
            parts=[types.Part(text=m["text"])],
        )
        for m in messages
    ]
    response = gemini_client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=contents,
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_PROMPT,
            max_output_tokens=300,
        ),
    )
    return response.text


def ask_groq(messages):
    chat = [{"role": "system", "content": SYSTEM_PROMPT}]
    chat += [{"role": m["role"], "content": m["text"]} for m in messages]
    response = groq_client.chat.completions.create(
        model="openai/gpt-oss-20b",
        messages=chat,
        # ...keep your max_tokens and reasoning_effort lines as they are
    )
    return response.choices[0].message.content


providers = [("Gemini", ask_gemini), ("Groq", ask_groq)]
failed_at = {}


def should_switch(error):
    code = getattr(error, "code", None) or getattr(error, "status_code", None)
    if code in (400, 401, 403):
        return False          # our mistake (bad key / bad request): another brain won't fix it
    return True               # 429, 5xx, timeouts, connection errors, unknown

def log_exchange(question, answer, brain):
    entry = {
        "time": datetime.now().isoformat(timespec="seconds"),
        "question": question,
        "answer": answer,
        "brain": brain,
    }
    try:
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(json.dumps(entry, ensure_ascii=False) + "\n")
    except Exception as e:
        print(f"[log] could not write: {e}")

def think(text):
    global last_activity
    if time.time() - last_activity > IDLE_RESET_SECONDS:
        history.clear()
    messages = list(history) + [{"role": "user", "text": text}]
    for name, ask in providers:
        if name in failed_at and time.time() - failed_at[name] < COOLDOWN_SECONDS:
            print(f"[brain] skipping {name} (cooling down)")
            continue

        start = time.time()
        try:
                        answer = ask(messages)
        except Exception as e:
            print(f"[brain] {name} failed: {str(e)[:200]}")
            if should_switch(e):
                failed_at[name] = time.time()
                continue
            return f"There is a problem with my {name} setup. Check the terminal."

        if answer:
            print(f"[brain] {name} answered in {time.time() - start:.1f}s")
            history.append({"role": "user", "text": text})
            history.append({"role": "assistant", "text": answer})
            log_exchange(text, answer, name)
            last_activity = time.time()
            return answer

    return "All my brains are offline right now."


if __name__ == "__main__":
    print(think("Say hello in one sentence."))