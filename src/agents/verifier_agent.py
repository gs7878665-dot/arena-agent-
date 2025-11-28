from tools.credibility_tool import domain_boost
from observability.logger import log

def score_credibility(aggregated):
    for f in aggregated:
        base = 0.3 + 0.2 * f.get("support_count", 1)
        boost = 0.0
        for e in f.get("evidence", []):
            boost = max(boost, domain_boost(e.get("domain","")))
        score = min(1.0, base + boost)
        f["credibility"] = round(score, 3)
    log({"event":"verifier_scored","count":len(aggregated)})
    return aggregated
