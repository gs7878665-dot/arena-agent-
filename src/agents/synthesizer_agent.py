# src/agents/synthesizer_agent.py
"""
Synthesize a short human-friendly report using Gemini.
"""

from typing import Dict, Any, List
from src.tools.gemini_tool import ask_gemini

def synthesize_report(topic: str, verified_facts: List[Dict], plan_obj: Dict[str,Any]) -> Dict[str,Any]:
    """
    Create a simple report dictionary. Uses Gemini to generate an executive summary
    and a deep dive paragraph.
    """
    facts_text = "\n".join([f"- {f.get('fact')} ({f.get('verdict')})" for f in verified_facts])
    prompt = (
        f"Create a concise report about: {topic}\n\n"
        "Include:\n - executive_summary (1 short paragraph)\n - key_points (3 bullet points)\n - deep_dive (detailed paragraph)\n\n"
        "Facts (for reference):\n" + (facts_text or "No facts available") + "\n\n"
        "Return output as JSON with keys: executive_summary, key_points (array), deep_dive."
    )
    try:
        resp_text = ask_gemini(prompt)
        # Try to extract JSON
        import json, re
        m = re.search(r"(\{.*\})", resp_text, re.S)
        if m:
            out = json.loads(m.group(1))
        else:
            # fallback: put the whole text under executive_summary
            out = {
                "executive_summary": resp_text.strip(),
                "key_points": [],
                "deep_dive": resp_text.strip(),
            }
    except Exception as e:
        out = {
            "executive_summary": f"Error generating summary: {e}",
            "key_points": [],
            "deep_dive": "",
        }

    # Compose final report object
    report = {
        "topic": topic,
        "executive_summary": out.get("executive_summary", ""),
        "key_points": out.get("key_points", []),
        "deep_dive": out.get("deep_dive", ""),
        "levels": {
            "executive": out.get("executive_summary", ""),
            "expert": out.get("deep_dive", ""),
            "beginner": "Intro to " + topic,
        },
        "evidence_map": [],
    }
    return report
