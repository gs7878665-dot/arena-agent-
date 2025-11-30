# src/agents/evaluator_agent.py
"""
Evaluator Agent (minimal, robust).

Exports:
- evaluate_report(report: dict, verified_facts: list) -> dict

The function returns a dict of evaluation metrics, e.g.:
{
  "coverage": 0-1,
  "precision_estimate": 0-1,
  "citation_completeness": 0-1,
  "readability": { ... },
  "counts": { "verified_facts": N, "claims_with_citations": M }
}
"""

from typing import Dict, Any, List
import math

# defensive imports
try:
    from src.observability.logger import log
except Exception:
    def log(*a, **k):
        try:
            print("LOG:", *a, **k)
        except Exception:
            pass

# Try to import the local text utils; if missing, provide a tiny fallback
try:
    from src.utils.text_utils import readability_score, flesch_reading_ease
except Exception:
    def readability_score(text: str) -> Dict[str, float]:
        return {"flesch_reading_ease": 0.0, "words": 0, "sentences": 0, "syllables": 0}
    try:
        # some versions expose flesch_reading_ease separately
        from src.utils.text_utils import flesch_reading_ease  # type: ignore
    except Exception:
        def flesch_reading_ease(text: str) -> float:
            return 0.0


def _compute_coverage(report: Dict[str, Any], plan_obj: Dict[str, Any]) -> float:
    """
    Coverage = fraction of planner subtasks (queries/subtopics) that have at least one verified fact.
    If planner info is absent, return 0.0.
    """
    try:
        subtasks = plan_obj.get("queries") or plan_obj.get("subtopics") or []
        if not subtasks:
            return 0.0
        # simple heuristic: check if any verified fact mentions any subtask token
        verified = report.get("evidence_map", []) or []
        if not verified:
            return 0.0
        matched = 0
        for s in subtasks:
            s_text = s.get("query", "") if isinstance(s, dict) else str(s)
            s_tokens = [t.lower() for t in s_text.split() if len(t) > 3]
            found = False
            for v in verified:
                claim = (v.get("claim") or "").lower()
                for tok in s_tokens:
                    if tok in claim:
                        found = True
                        break
                if found:
                    break
            if found:
                matched += 1
        return matched / max(1, len(subtasks))
    except Exception as e:
        log(f"[Evaluator] Coverage compute error: {e}")
        return 0.0


def _estimate_precision(verified_facts: List[Dict[str, Any]]) -> float:
    """
    A conservative precision estimate:
    - facts with credibility >= 0.7 count as likely-true
    - else considered uncertain
    Returns fraction of facts above credibility threshold (or 0 if none)
    """
    try:
        if not verified_facts:
            return 0.0
        good = 0
        total = 0
        for f in verified_facts:
            total += 1
            cred = float(f.get("credibility") or 0.0)
            if cred >= 0.7:
                good += 1
        return good / total if total else 0.0
    except Exception as e:
        log(f"[Evaluator] Precision estimate error: {e}")
        return 0.0


def _citation_completeness(verified_facts: List[Dict[str, Any]]) -> float:
    """
    Fraction of verified facts that have at least one evidence/source entry.
    """
    try:
        if not verified_facts:
            return 0.0
        with_cite = 0
        for f in verified_facts:
            ev = f.get("evidence") or f.get("sources") or []
            if ev and len(ev) > 0:
                with_cite += 1
        return with_cite / len(verified_facts)
    except Exception as e:
        log(f"[Evaluator] Citation completeness error: {e}")
        return 0.0


def evaluate_report(report: Dict[str, Any], verified_facts: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Produce evaluation metrics for the report.
    report: dict returned by synthesizer_agent.synthesize_report
    verified_facts: list returned by verifier_agent.verify_facts
    """
    log("[Evaluator] Starting evaluation")
    try:
        plan_obj = report.get("plan", {}) if isinstance(report, dict) else {}
        # coverage vs plan
        coverage = _compute_coverage(report, plan_obj)

        # precision-like estimate
        precision_est = _estimate_precision(verified_facts or report.get("evidence_map", []) or [])

        # citation completeness
        citation_comp = _citation_completeness(verified_facts or report.get("evidence_map", []) or [])

        # readability on deep_dive or executive_summary (prefer deep_dive)
        text_for_read = ""
        if isinstance(report, dict):
            text_for_read = report.get("deep_dive") or report.get("executive_summary") or ""
            # if deep_dive is wrapped text, use raw
            if isinstance(text_for_read, (list, dict)):
                text_for_read = str(text_for_read)

        read_stats = readability_score(text_for_read or "")
        flesch = read_stats.get("flesch_reading_ease", 0.0)

        metrics = {
            "coverage": round(float(coverage), 3),
            "precision_estimate": round(float(precision_est), 3),
            "citation_completeness": round(float(citation_comp), 3),
            "readability": {
                "flesch_reading_ease": float(flesch),
                **({k: read_stats[k] for k in ("words", "sentences", "syllables") if k in read_stats} if isinstance(read_stats, dict) else {})
            },
            "counts": {
                "verified_facts": len(verified_facts or []),
                "claims_with_citations": int((citation_comp or 0.0) * (len(verified_facts or [])))
            }
        }

        log(f"[Evaluator] Metrics computed: {metrics}")
        return metrics
    except Exception as e:
        log(f"[Evaluator] Exception while evaluating: {e}")
        return {
            "coverage": 0.0,
            "precision_estimate": 0.0,
            "citation_completeness": 0.0,
            "readability": {},
            "counts": {}
        }
