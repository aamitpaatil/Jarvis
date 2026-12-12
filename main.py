import brain
import speak
import listen
import localbrain
from datetime import datetime

USER_NAME = "Amit"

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
speak.speak(hello)

while True:
    word = listen.listen()
    if not word:
        continue
    print("You said:", word)

    if localbrain.normalize(word) in ["exit", "quit", "stop"]:
        break

    if len(word.split()) < 2:
        continue

    t = word.lower()
    if "save" in t and ("brain" in t or "answer" in t):
        ok, message = localbrain.save(last_q or "", last_a or "")
        print("Jarvis (local):", message)
        speak.speak(message)
        continue

    local = local_answer(word)
    if local:
        print("Jarvis (local):", local)
        speak.speak(local)
        continue

    known = localbrain.find(word)
    if known:
        print("Jarvis (local brain):", known)
        speak.speak(known)
        continue

    response = brain.think(word)
    if not response.startswith(("All my brains", "There is a problem")):
        last_q, last_a = word, response
    print(response)
    speak.speak(response)