# utils/youtube.py
"""
Light‑weight wrapper around the YouTube Data API v3
--------------------------------------------------
`fetch_youtube_links(query, max_results=2)`  
returns a list of dicts:  [{'title': str, 'url': str}, …]
If the API key is missing or any call fails it just returns an
empty list, so your app never crashes.
"""

from googleapiclient.discovery import build        # pip install google-api-python-client
from googleapiclient.errors import HttpError
from config.constants import YOUTUBE_API_KEY       # keep your key in constants.py

def fetch_youtube_links(query: str, max_results: int = 2):
    """Return ≤ `max_results` video links for the search `query`."""
    if not YOUTUBE_API_KEY:        # key not set – silent fallback
        return []

    try:
        yt = build("youtube", "v3", developerKey=YOUTUBE_API_KEY)
        req = yt.search().list(
            part="snippet",
            q=query,
            type="video",
            maxResults=max_results,
            safeSearch="strict"
        )
        resp = req.execute()
        vids = []
        for item in resp["items"]:
            vid_id = item["id"]["videoId"]
            title  = item["snippet"]["title"]
            vids.append({
                "title": title,
                "url": f"https://www.youtube.com/watch?v={vid_id}"
            })
        return vids

    except HttpError as e:
        # Quota exhausted or other API error – just log & return []
        print(f"[YouTube API] {e}")
        return []
    except Exception as e:
        print(f"[YouTube wrapper] {e}")
        return []
