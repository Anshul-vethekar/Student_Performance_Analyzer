from pathlib import Path
import json, threading

_CACHE_FILE = Path("cache/yt_links.json")
_CACHE_FILE.parent.mkdir(exist_ok=True)

_lock = threading.Lock()
_cache = {}

# load once
if _CACHE_FILE.exists():
    try:
        _cache = json.loads(_CACHE_FILE.read_text())
    except Exception:
        _cache = {}

def get_cached(key: str):
    return _cache.get(key)

def set_cached(key: str, data):
    with _lock:
        _cache[key] = data
        _CACHE_FILE.write_text(json.dumps(_cache, indent=2, ensure_ascii=False))
