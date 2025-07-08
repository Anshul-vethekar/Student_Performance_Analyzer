# core/youtube_api.py

import random

# Simulated YouTube search result
def search_youtube(subject):
    sample_links = [
        f"https://www.youtube.com/results?search_query={subject}+tutorial",
        f"https://www.youtube.com/results?search_query={subject}+important+questions",
        f"https://www.youtube.com/results?search_query={subject}+exam+preparation",
    ]
    return random.choice(sample_links)
