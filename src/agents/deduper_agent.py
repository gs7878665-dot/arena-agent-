from collections import defaultdict
from observability.logger import log

def dedupe_and_aggregate(records):
    fact_map = defaultdict(list)
    for rec in records:
        for fact in rec.get("facts",[]):
            key = fact.lower().strip()[:200]
            fact_map[key].append({"source_id": rec["source_id"], "url": rec["url"], "domain": rec["domain"]})
    aggregated = []
    for k,v in fact_map.items():
        aggregated.append({"fact":k,"evidence":v,"support_count":len(v)})
    log({"event":"deduper_aggregated","facts_count":len(aggregated)})
    return aggregated
