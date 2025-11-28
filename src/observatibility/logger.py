import json, time, os
from pathlib import Path
LOG_DIR = Path("logs")
LOG_DIR.mkdir(exist_ok=True)
LOG_PATH = LOG_DIR / "arena_logs.jsonl"

def log(event: dict):
    event.setdefault("ts", time.time())
    with open(LOG_PATH, "a", encoding="utf8") as f:
        f.write(json.dumps(event, default=str) + "\n")
