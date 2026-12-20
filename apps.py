import difflib
import json
import os
import urllib.parse
import webbrowser

from localbrain import normalize

FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "apps.json")

APP_VERBS = {"open", "launch", "start", "play", "run"}
WEB_VERBS = {"open", "visit", "browse"}
POLITE = {"can", "could", "would", "will", "you"}
SKIP = {"the", "app", "application", "game", "for", "me",
        "dot", "website", "site", "page"}
MEDIA_SKIP = {"me", "the", "song", "songs", "music", "video", "track"}
SOURCE_WORDS = {"in", "on", "from", "using", "with", "at"}
TLDS = {"com", "in", "org", "net", "io", "co", "edu", "gov"}
CUTOFF = 0.8
WEB_FALLBACK = True      # False = only open things from apps.json
LUCKY = True             # True = jump to the first search result

DEFAULTS = {
    "youtube": "https://www.youtube.com",
    "you tube": "https://www.youtube.com",
    "google": "https://www.google.com",
    "gmail": "https://mail.google.com",
    "github": "https://github.com",
    "gitlab": "https://gitlab.com",
    "notepad": "notepad.exe",
    "calculator": "calc.exe",
    "file explorer": "explorer.exe",
}


def load():
    try:
        with open(FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        with open(FILE, "w", encoding="utf-8") as f:
            json.dump(DEFAULTS, f, indent=2)
        return dict(DEFAULTS)
    except json.JSONDecodeError:
        print("[apps] apps.json is damaged, check it for a missing comma or quote")
        return {}


def split_glued(words):
    """Whisper sometimes glues the verb to the name: 'opennocry' -> 'open', 'nocry'."""
    if words:
        w = words[0]
        for v in ("open", "launch", "visit", "browse"):
            if w.startswith(v) and len(w) >= len(v) + 4:
                return [v, w[len(v):]] + words[1:]
    return words


def website_url(name):
    words = name.split()
    if len(words) >= 2 and words[-1] in TLDS:
        return "https://" + "".join(words[:-1]) + "." + words[-1]
    if LUCKY:
        return "https://duckduckgo.com/?q=" + urllib.parse.quote_plus("\\" + name)
    return "https://duckduckgo.com/?q=" + urllib.parse.quote_plus(name + " official site")


def launch(name, target):
    try:
        if target.startswith("http"):
            webbrowser.open(target)
        else:
            os.startfile(target)
    except Exception as e:
        print(f"[apps] could not open {target}: {e}")
        return f"I could not open {name}."
    return f"Opening {name}."


def media_query(words_after_verb):
    """'me thousand years in youtube' -> 'thousand years'"""
    w = [x for x in words_after_verb if x not in MEDIA_SKIP]
    if w and w[-1] == "youtube":
        w = w[:-1]
        if w and w[-1] in SOURCE_WORDS:
            w = w[:-1]
    return " ".join(w)


def youtube_first_video(query):
    try:
        from yt_dlp import YoutubeDL
        opts = {"quiet": True, "no_warnings": True, "extract_flat": True}
        with YoutubeDL(opts) as ydl:
            info = ydl.extract_info("ytsearch1:" + query, download=False)
        entries = info.get("entries") or []
        if entries:
            return entries[0]["id"], entries[0].get("title", "")
    except Exception as e:
        print(f"[apps] yt-dlp lookup failed: {e}")
    return None, ""


def play_on_youtube(query):
    video_id, title = youtube_first_video(query)
    if video_id:
        print(f"[apps] playing: {title} ({video_id})")
        webbrowser.open("https://www.youtube.com/watch?v=" + video_id)
        return "Playing it on YouTube."
    url = "https://www.youtube.com/results?search_query=" + urllib.parse.quote_plus(query)
    print(f"[apps] web: {url}")
    webbrowser.open(url)
    return "I opened the YouTube results for you."


def try_open(text):
    words = split_glued(normalize(text).split())
    start = next((i for i, w in enumerate(words) if w in APP_VERBS), None)
    if start is None:
        return None

    verb = words[start]
    name = " ".join(w for w in words[start + 1:] if w not in SKIP)
    if not name:
        return None

    parts = name.split()
    has_tld = len(parts) >= 2 and parts[-1] in TLDS
    base = " ".join(parts[:-1]) if has_tld else name
    polite_start = all(w in POLITE for w in words[:start])

    # 1. your saved list
    apps = load()
    match = difflib.get_close_matches(base, list(apps), n=1, cutoff=CUTOFF)
    if match:
        return launch(match[0], apps[match[0]])

    # 2. music: "play X (on youtube)"
    if verb == "play" and polite_start:
        query = media_query(words[start + 1:])
        if query:
            return play_on_youtube(query)

    # 3. websites, only for commands like "open X", never for questions
    if WEB_FALLBACK and verb in WEB_VERBS and polite_start and len(parts) <= 3:
        url = website_url(name)
        print(f"[apps] web: {url}")
        spoken = base + " dot " + parts[-1] if has_tld else name
        return launch(spoken, url)

    return None


if __name__ == "__main__":
    for s in ["Jarvis, play me a thousand years in YouTube",
              "what does play mean"]:
        print(s, "->", try_open(s))