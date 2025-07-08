# core/gpt_module.py
# ------------------------------------------------------------
# GPT‑powered study tips  +  (optional) YouTube video search
# ------------------------------------------------------------
import openai, random, os, json, time
from config.constants import (
    OPENAI_API_KEY,
    YOUTUBE_API_KEY,
    YOUTUBE_API_ENABLED,   # ← flip to True only when you want live calls
)
from utils.yt_cache import get_cached, set_cached

openai.api_key = OPENAI_API_KEY

# ---------------- Sample fallback tips -----------------------
STUDY_TIPS = [
    "Focus on understanding concepts, not just memorizing formulas.",
    "Use active recall and spaced repetition while revising.",
    "Teach the topic aloud to check your own understanding.",
    "Solve past‑year papers under timed conditions.",
    "Break long sessions into 25‑minute focused sprints.",
]

# ---------------- Study‑tip via OpenAI -----------------------
def generate_study_tip(subject: str, topic: str) -> str:
    prompt = (
        f"Give me ONE unique, concise, and actionable study tip (max 25 words) "
        f"to master the topic '{topic}' in the subject '{subject}'."
    )
    try:
        resp = openai.ChatCompletion.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=50,
            temperature=0.7,
        )
        return resp.choices[0].message.content.strip()
    except Exception:
        return random.choice(STUDY_TIPS)

# ---------------- YouTube search with cache ------------------
CACHE_FILE = "video_cache.json"
CACHE_TTL  = 24 * 3600        # seconds (24 h)

def _load_cache():
    if os.path.exists(CACHE_FILE):
        try:
            with open(CACHE_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return {}

def _save_cache(data: dict):
    with open(CACHE_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

def search_youtube_videos(subject, topic, max_results=3):
    """Return list[{'title','url'}] with shared disk cache."""
    cache_key = f"{subject}|{topic}|{max_results}"
    cached = get_cached(cache_key)
    if cached:
        return cached

    if not YOUTUBE_API_ENABLED:
        return []   # API disabled, no call + no cache write

    # ---------- live API call (100‑units each) ---------------------------
    try:
        youtube = build("youtube", "v3", developerKey=YOUTUBE_API_KEY)
        q = f"{subject} {topic} tutorial"
        resp = youtube.search().list(
            part="snippet", type="video",
            q=q, maxResults=max_results
        ).execute()

        videos = [{
            "title": item["snippet"]["title"],
            "url": f"https://www.youtube.com/watch?v={item['id']['videoId']}"
        } for item in resp["items"]]

        set_cached(cache_key, videos)
        return videos
    except Exception:
        return []