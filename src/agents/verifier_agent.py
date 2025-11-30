# src/agents/verifier_agent.py
"""
Verifier: naive implementation that sends candidate facts to Gemini for classification.
The function below is intentionally minimal: it uses Gemini to label fact as verified / unverified.
"""

from typing import List, Dict, Any
from src.tools.gemini_tool import ask_gemini

def verify_facts(candidate_facts: List[Dict]) -> List[Dict]:
    verified = []
    for f in candidate_facts:
        fact_text = f.get("fact") if isinstance(f, dict) else str(f)
        prompt = (
            "For the statement below, answer with JSON: {\"verdict\": \"verified\"|\"unverified\", \"notes\": \"...\"}\n\n"
            "Statement:\n" + fact_text + "\n\n"
            "If you can find a reliable widely-known source indicate 'verified'. Otherwise 'unverified'."
        )
        try:
            resp = ask_gemini(prompt)
            # try to parse JSON
            import json, re
            m = re.search(r"(\{.*\})", resp, re.S)
            if m:
                j = json.loads(m.group(1))
                verdict = j.get("verdict")
                notes = j.get("notes")
            else:
                # fallback simple heuristic
                verdict = "unverified"
                notes = resp[:400]
        except Exception as e:
            verdict = "unverified"
            notes = f"verification_error: {e}"
        verified.append({
            "fact": fact_text,
            "verdict": verdict,
            "notes": notes,
        })
    return verified
