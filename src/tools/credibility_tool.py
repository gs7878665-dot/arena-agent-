# simple rule-based credibility scorer helper
def domain_boost(domain):
    if not domain:
        return 0.0
    domain = domain.lower()
    if domain.endswith(".edu") or domain.endswith(".gov"):
        return 0.25
    if domain.endswith(".org"):
        return 0.1
    return 0.0
