# src/agents/extractor_agent.py
"""
Extractor: uses the scraper tool to fetch HTML and simple heuristics to find candidate facts,
then optionally asks Gemini (via src.tools.gemini_tool) to extract facts in JSON.
"""

from typing import Dict, Any, List
from src.tools.scraper_tool import fetch_html, extract_basic
from src.tools.gemini_tool import extract_facts as gemini_extract_facts

def fetch_urls(topic: str) -> List[str]:
    # placeholder; real planner gives URLs. Keep simple for canned/live flow.
    return []

def extract_from_html(html: str, source: str = None) -> Dict[str, Any]:
    """
    Return an extraction dict containing:
      - paragraphs: list
      - candidate_facts: list
      - source: provided source
    """
    basic = extract_basic(html, source=source)
    # run Gemini-based extraction on the full HTML text or joined paragraphs
    text = basic.get("text", "") or "\n\n".join(basic.get("paragraphs", []))
    try:
        facts = gemini_extract_facts(text, max_facts=8)
    except Exception:
        facts = []
    return {
        "source": source,
        "paragraphs": basic.get("paragraphs", []),
        "candidate_facts": facts,
    }
