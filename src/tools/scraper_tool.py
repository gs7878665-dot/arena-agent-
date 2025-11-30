# src/tools/scraper_tool.py
"""
Minimal resilient scraper + extractor utilities.

Exports:
- fetch_html(url) -> dict with keys: url, status_code, html, headers
- extract_basic(html, source=None) -> dict with: source, title, publish_date, text, paragraphs, candidate_facts

This file uses requests + bs4 if available; otherwise falls back to simple text extraction.
It is intentionally defensive: import and runtime errors are caught and do not crash.
"""

from typing import Dict, Any, List
from pathlib import Path
import re
import datetime

# soft imports (don't fail if not installed)
try:
    import requests
except Exception:
    requests = None

try:
    from bs4 import BeautifulSoup
except Exception:
    BeautifulSoup = None

# helper: simple sentence splitter for candidate facts
_SENTENCE_SPLIT_RE = re.compile(r'(?<=[\.\?\!])\s+')

def fetch_html(url: str, timeout: int = 8) -> Dict[str, Any]:
    """
    Fetch the URL and return a small dict with html and metadata.
    If requests isn't available, return an empty html and status 0.
    """
    res = {"url": url, "status_code": 0, "html": "", "headers": {}}
    try:
        if requests is None:
            # requests not installed — return empty placeholder
            return res
        r = requests.get(url, timeout=timeout, headers={"User-Agent": "ARENA-Agent/1.0"})
        res["status_code"] = getattr(r, "status_code", 0)
        res["html"] = r.text or ""
        res["headers"] = dict(getattr(r, "headers", {}) or {})
    except Exception as e:
        # fail-safe: put exception message into html for debugging
        res["html"] = ""
        res["status_code"] = 0
        res["error"] = str(e)
    return res


def _extract_text_bs(soup) -> str:

    # remove script/style and get visible text
    for s in soup(["script", "style", "noscript"]):
        s.decompose()
    texts = [t.get_text(separator=" ", strip=True) for t in soup.find_all(["p", "li", "h1", "h2", "h3"])]
    # join by newline for easier splitting
    return "\n\n".join([t for t in texts if t])


def _first_n_sentences(text: str, n: int = 3) -> List[str]:
    parts = _SENTENCE_SPLIT_RE.split(text.strip())
    out = []
    for p in parts:
        p = p.strip()
        if p:
            out.append(p)
        if len(out) >= n:
            break
    return out


def extract_basic(html: str, source: str = None) -> Dict[str, Any]:
    """
    Basic extraction: title, publish_date (best-effort), main text, paragraphs, candidate facts.
    Returns a dictionary with standardized keys so extractor_agent can consume it.
    """
    out: Dict[str, Any] = {
        "source": source or "",
        "title": "",
        "publish_date": None,
        "text": "",
        "paragraphs": [],
        "candidate_facts": []
    }

    if not html:
        return out

    try:
        if BeautifulSoup is not None:
            soup = BeautifulSoup(html, "html.parser")
            # Title
            t = soup.title.string.strip() if soup.title and soup.title.string else ""
            if not t:
                # H1 fallback
                h1 = soup.find("h1")
                t = h1.get_text(strip=True) if h1 else t
            out["title"] = t

            # Try to find meta publish date
            # common meta names
            meta_date = None
            for name in ("pubdate", "publishdate", "date", "dc.date", "article:published_time"):
                tag = soup.find("meta", {"name": name}) or soup.find("meta", {"property": name})
                if tag and tag.get("content"):
                    meta_date = tag.get("content")
                    break
            # also try common attribute
            if not meta_date:
                tag = soup.find("meta", {"property": "article:published_time"})
                if tag and tag.get("content"):
                    meta_date = tag.get("content")
            if meta_date:
                out["publish_date"] = meta_date

            # main text
            text = _extract_text_bs(soup)
            out["text"] = text
            paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]
            out["paragraphs"] = paragraphs

            # candidate facts: first 3 sentences from top paragraphs
            facts = []
            for p in paragraphs[:6]:
                sents = _first_n_sentences(p, n=2)
                for s in sents:
                    if len(s) > 30:
                        facts.append(s)
                if len(facts) >= 8:
                    break
            out["candidate_facts"] = facts[:8]
            return out

        else:
            # No BeautifulSoup: fallback to naive extraction — strip tags
            # remove tags naively
            text = re.sub(r"<script.*?>.*?</script>", "", html, flags=re.S | re.I)
            text = re.sub(r"<style.*?>.*?</style>", "", text, flags=re.S | re.I)
            # strip tags
            text_only = re.sub(r"<[^>]+>", " ", text)
            # collapse whitespace
            text_only = re.sub(r"\s+", " ", text_only).strip()
            out["text"] = text_only
            out["paragraphs"] = [p.strip() for p in text_only.split(". ") if p.strip()][:10]
            out["candidate_facts"] = _first_n_sentences(text_only, n=6)
            return out
    except Exception as e:
        # fail-safe: put limited info
        out["text"] = ""
        out["paragraphs"] = []
        out["candidate_facts"] = []
        out["error"] = str(e)
        return out


# Export names
__all__ = ["fetch_html", "extract_basic"]
