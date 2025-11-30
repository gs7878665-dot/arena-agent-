# src/tools/google_search_tool.py
"""
Google Custom Search API wrapper.
Reads GOOGLE_API_KEY and GOOGLE_CX from environment (or .env).
"""

import os
import requests
from dotenv import load_dotenv

# load .env (if present)
load_dotenv()

API_URL = "https://www.googleapis.com/customsearch/v1"

GOOGLE_API_KEY = os.environ.get("GOOGLE_API_KEY")
GOOGLE_CX = os.environ.get("GOOGLE_CX")

def search(query: str, num: int = 8):
    """
    Return list of result dicts: {title, url, snippet}
    If API key or CX missing, returns [].
    """
    if not GOOGLE_API_KEY or not GOOGLE_CX:
        return []

    params = {
        "q": query,
        "key": GOOGLE_API_KEY,
        "cx": GOOGLE_CX,
        "num": min(num, 10),
    }
    try:
        resp = requests.get(API_URL, params=params, timeout=10)
        resp.raise_for_status()
        data = resp.json()
        items = data.get("items", []) or []
        results = []
        for it in items:
            results.append({
                "title": it.get("title", ""),
                "url": it.get("link", ""),
                "snippet": it.get("snippet", "")
            })
        return results
    except Exception:
        return []
