# src/agents/fetcher_agent.py
"""
Fetcher Agent (minimal, resilient).
Provides a single exported function `fetch_urls(query, num=5)` which returns
a list of dict-like result items with keys like: url, snippet, domain, date.

This implementation:
- tries to call src.tools.google_search_tool.search if present
- logs via src.observability.logger
- gracefully falls back to an empty list if search tool not available
"""

from typing import List, Dict

# Use package-qualified imports so python -m src.orchestrator works
try:
    from src.observability.logger import log
except Exception:
    # fallback no-op logger if observability can't be imported (extremely unlikely now)
    def log(*args, **kwargs):
        try:
            print("LOG:", *args, **kwargs)
        except Exception:
            pass

# Try to import the google_search tool (live search). If absent, we'll fallback.
try:
    from src.tools.google_search_tool import search as google_search
except Exception:
    google_search = None


def _normalize_hit(hit: Dict) -> Dict:
    """
    Normalize a raw hit from google_search to a small expected schema.
    Accepts either dict-like hits returned by your tool or raw strings.
    """
    if not isinstance(hit, dict):
        # if the tool returns just a URL string, convert
        return {"url": str(hit), "snippet": "", "domain": "", "date": None}
    # safe-get fields with defaults
    return {
        "url": hit.get("url") or hit.get("link") or hit.get("href") or hit.get("u"),
        "snippet": hit.get("snippet") or hit.get("desc") or hit.get("summary") or "",
        "domain": hit.get("domain") or hit.get("source") or "",
        "date": hit.get("date") or hit.get("published") or None,
    }


def fetch_urls(query: str, num: int = 5) -> List[Dict]:
    """
    Fetch top-N result records for `query`.

    Returns:
        list of dicts: each dict has at least a 'url' key. May include 'snippet', 'domain', 'date'.
    """
    log(f"[Fetcher] Query: {query} (num={num})")
    results = []

    if google_search is None:
        log("[Fetcher] google_search tool not available — returning empty results", level="WARN")
        return results

    try:
        raw_hits = google_search(query, num=num)
        if not raw_hits:
            return results
        for h in raw_hits:
            normalized = _normalize_hit(h)
            # only keep entries with URL
            if normalized.get("url"):
                results.append(normalized)
    except Exception as e:
        # don't crash the pipeline if search fails
        log(f"[Fetcher] Error calling google_search: {e}", level="ERROR")
    log(f"[Fetcher] Returning {len(results)} results for query={query}")
    return results


# make clear exports
__all__ = ["fetch_urls"]
