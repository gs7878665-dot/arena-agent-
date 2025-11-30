# src/agents/deduper_agent.py
"""
Deduper / Aggregator Agent (simple, resilient).

Exposes:
- dedupe_facts(extractions: list) -> list

Input `extractions` is expected to be a list of dicts like:
{
  "source": "url or filename",
  "title": "...",
  "publish_date": "...",
  "text": "...",
  "paragraphs": [...],
  "candidate_facts": [...]
}

Output is a list of "fact" records:
{
  "fact_id": "<hash>",
  "claim": "<short normalized claim text>",
  "sources": [ { "source": <url>, "snippet": <small text> }, ... ],
  "support_count": int
}
"""

from typing import List, Dict, Any
import hashlib
import re

try:
    from src.observability.logger import log
except Exception:
    def log(*a, **k):
        try:
            print("LOG:", *a, **k)
        except Exception:
            pass


def _normalize_text(t: str) -> str:
    if not t:
        return ""
    # lowercase, strip, collapse whitespace, remove punctuation except basic
    t2 = t.lower().strip()
    t2 = re.sub(r"\s+", " ", t2)
    # remove trailing punctuation
    t2 = re.sub(r"[\"'“”‘’\(\)\[\]\{\}:;]", "", t2)
    # trim to reasonable length
    return t2[:400]


def _claim_hash(claim: str) -> str:
    h = hashlib.sha1(claim.encode("utf8")).hexdigest()
    return h[:12]


def dedupe_facts(extractions: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Very simple deduper:
    - collects all candidate_facts from every extraction
    - normalizes them
    - groups identical normalized strings into one fact
    - records supporting sources and a short snippet (first 120 chars)
    """
    log(f"[Deduper] Running dedupe on {len(extractions)} extraction(s)")
    fact_map = {}  # claim_norm -> {claim, hash, sources}
    try:
        for ext in extractions or []:
            src = ext.get("source") or ext.get("url") or ""
            cand_facts = ext.get("candidate_facts") or []
            # if there are no candidate facts, try short paragraphs
            if not cand_facts:
                cand_facts = ext.get("paragraphs", [])[:3]

            for f in cand_facts:
                if not f or not isinstance(f, str):
                    continue
                norm = _normalize_text(f)
                if not norm:
                    continue
                # For extremely long text, reduce to first meaningful clause
                if len(norm) > 300:
                    norm = norm[:300].rsplit(".", 1)[0]
                key = norm
                if key not in fact_map:
                    fact_map[key] = {
                        "claim": norm if len(norm) <= 400 else norm[:400],
                        "fact_id": _claim_hash(norm),
                        "sources": []
                    }
                # add source evidence
                snippet = (f.strip()[:200]) if isinstance(f, str) else ""
                fact_map[key]["sources"].append({"source": src, "snippet": snippet})

        # convert to list and compute support_count
        out = []
        for k, v in fact_map.items():
            # collapse duplicate sources
            seen = set()
            uniq_sources = []
            for s in v["sources"]:
                key_s = (s.get("source") or "") + "|" + (s.get("snippet") or "")[:80]
                if key_s in seen:
                    continue
                seen.add(key_s)
                uniq_sources.append(s)
            v["sources"] = uniq_sources
            v["support_count"] = len(uniq_sources)
            out.append(v)

        # sort by support_count desc (most-supported facts first)
        out.sort(key=lambda x: x.get("support_count", 0), reverse=True)
        log(f"[Deduper] Produced {len(out)} deduped fact(s)")
        return out
    except Exception as e:
        log(f"[Deduper] Exception during dedupe: {e}", level="ERROR")
        # fail safe: return empty list
        return []

# expose API
__all__ = ["dedupe_facts"]
