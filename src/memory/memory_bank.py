# placeholder memory bank; minimal interface for storing embeddings or text
import json
from pathlib import Path

MEMORY_DIR = Path("memory_store")
MEMORY_DIR.mkdir(exist_ok=True)

def store_report(report_id, report_json):
    p = MEMORY_DIR / f"{report_id}.json"
    with open(p, "w", encoding="utf8") as f:
        json.dump(report_json, f, indent=2)

def load_report(report_id):
    p = MEMORY_DIR / f"{report_id}.json"
    if not p.exists():
        return None
    with open(p, "r", encoding="utf8") as f:
        return json.load(f)
