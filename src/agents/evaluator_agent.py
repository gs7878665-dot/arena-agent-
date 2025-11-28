from utils.text_utils import readability_score
from observability.logger import log

def evaluate(report, plan, aggregated):
    # Coverage: how many plan subtopics have at least one fact matching (naive: any fact exists)
    coverage = None
    try:
        subtopic_count = len(plan.get("subtopics", []))
        # naive: count non-empty facts groups
        covered = sum(1 for f in aggregated if f.get("support_count",0) > 0)
        coverage = min(1.0, covered / max(1, subtopic_count))
    except Exception:
        coverage = 0.0

    precision_proxy = None
    try:
        total = len(aggregated)
        if total == 0:
            precision_proxy = 0.0
        else:
            precision_proxy = sum(1 for f in aggregated if f.get("support_count",0) >= 2) / total
    except Exception:
        precision_proxy = 0.0

    readability = readability_score(report.get("executive_summary","") or "")
    metrics = {
        "coverage": coverage,
        "precision_proxy": precision_proxy,
        "avg_credibility": sum(f.get("credibility",0) for f in aggregated)/max(1,len(aggregated)),
        "readability_flesch": readability
    }
    log({"event":"evaluator_metrics","metrics":metrics})
    return metrics
