# src/observability/metrics.py
import json
from pathlib import Path
import datetime

METRICS_DIR = Path(__file__).resolve().parents[1].parent / "logs"
METRICS_DIR.mkdir(parents=True, exist_ok=True)
METRICS_FILE = METRICS_DIR / "metrics.jsonl"

def record_metric(name: str, value, tags: dict = None):
    rec = {
        "ts": datetime.datetime.utcnow().isoformat() + "Z",
        "name": name,
        "value": value,
        "tags": tags or {}
    }
    try:
        with open(METRICS_FILE, "a", encoding="utf8") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    except Exception:
        pass
