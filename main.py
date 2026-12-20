import time
import brain
import speak
import listen
import localbrain
import apps                                              # NEW
from datetime import datetime


USER_NAME = "Amit"
WAKE_WORDS = ("jarvis", "jarvish", "jarves", "jarvas")
FOLLOW_UP_SECONDS = 45

TIME_PHRASES = {
    "what time is it", "what is the time", "whats the time",
    "what time is it now", "what is the time now", "whats the time now",
    "tell me the time", "can you tell me the time", "current time", "time now",
}
DATE_PHRASES = {
    "what is the date", "whats the date", "what is the date today",
    "whats the date today", "what is todays date", "whats todays date",
    "todays date", "what day is it", "what day is it today", "which day is it",
}

awake_until = 0


def say(text):
    global awake_until
    speak.speak(text)
    awake_until = time.time() + FOLLOW_UP_SECONDS


def greeting():
    now = datetime.now()
    if now.hour < 12:
        part = "morning"
    elif now.hour < 17:
        part = "afternoon"
    else:
        part = "evening"
    time_text = now.strftime("%I:%M %p").lstrip("0")
    return f"Good {part}, {USER_NAME}. It is {time_text}. I am ready."


def local_answer(text):
    t = localbrain.normalize(text)
    now = datetime.now()
    if t in TIME_PHRASES:
        return "It is " + now.strftime("%I:%M %p").lstrip("0") + "."
    if t in DATE_PHRASES:
        return f"Today is {now:%A}, {now.day} {now:%B} {now.year}."
    return None


last_q = None
last_a = None

hello = greeting()
print("Jarvis:", hello)
say(hello)

while True:
    word = listen.listen()
    if not word:
        continue
    print("You said:", word)

    t = word.lower()
    heard_wake = any(w in t for w in WAKE_WORDS)
    if not heard_wake and time.time() > awake_until:
        print("(ignored: no wake word)")
        continue

    if localbrain.normalize(word) in ["exit", "quit", "stop"]:
        break

    if len(localbrain.normalize(word).split()) < 2:
        continue

    if "save" in t and ("brain" in t or "answer" in t):
        ok, message = localbrain.save(last_q or "", last_a or "")
        print("Jarvis (local):", message)
        say(message)
        continue

    local = local_answer(word)
    if local:
        print("Jarvis (local):", local)
        say(local)
        continue

    opened = apps.try_open(word)
    if opened:
        print("Jarvis (apps):", opened)
        speak.speak(opened)
        awake_until = 0
        continue                                         # NEW

    known = localbrain.find(word)
    if known:
        print("Jarvis (local brain):", known)
        say(known)
        continue

    response = brain.think(word)
    if not response.startswith(("All my brains", "There is a problem")):
        last_q, last_a = word, response
    print(response)
    say(response)