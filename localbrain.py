import json
import os
import re
import difflib
from datetime import date

FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "localbrain.json")
CUTOFF = 0.9

# questions containing these words can't be saved safely
CONTEXT_WORDS = {"he", "she", "it", "its", "his", "her", "him", "they", "them",
                 "their", "those", "these", "that", "this"}
STALE_WORDS = {"today", "now", "latest", "news", "weather", "price", "current",
               "currently", "tomorrow", "yesterday", "time"}


def normalize(text):
    t = text.lower().replace("'", "")
    t = re.sub(r"[^a-z0-9 ]", " ", t)
    words = [w for w in t.split() if w not in ("jarvis", "please")]
    return " ".join(words)


def load():
    try:
        with open(FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return {}
    except json.JSONDecodeError:
        print("[localbrain] file is damaged, moving it aside")
        os.replace(FILE, FILE + ".broken")
        return {}


def save(question, answer):
    key = normalize(question)
    words = set(key.split())
    if not key or not answer:
        return False, "I have nothing to save yet."
    if words & CONTEXT_WORDS:
        return False, "That question depends on our earlier chat, so I cannot save it on its own."
    if words & STALE_WORDS:
        return False, "That answer changes over time, so I will not save it."
    data = load()
    data[key] = {"question": question, "answer": answer,
                 "saved": date.today().isoformat()}
    with open(FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    return True, "Saved to my local brain."


def find(text):
    key = normalize(text)
    if not key:
        return None
    data = load()
    if key in data:
        return data[key]["answer"]
    match = difflib.get_close_matches(key, list(data), n=1, cutoff=CUTOFF)
    if match:
        return data[match[0]]["answer"]
    return None


if __name__ == "__main__":
    print(save("What is Terraform?", "Terraform is an infrastructure as code tool."))
    print(find("what's terraform"))
    print(find("what is terragrunt"))
    print(save("Who was his wife?", "Mandodari."))