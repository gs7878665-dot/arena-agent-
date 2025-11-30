# src/observability/logger.py
import json
from pathlib import Path
import datetime
import threading

_log_lock = threading.Lock()
LOG_DIR = Path(__file__).resolve().parents[1].parent / "logs"
LOG_DIR.mkdir(parents=True, exist_ok=True)
LOG_FILE = LOG_DIR / "arena_logs.jsonl"

def _write_record(rec: dict):
    with _log_lock:
        with open(LOG_FILE, "a", encoding="utf8") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")

def log(message: str, level: str = "INFO", **extra):
    rec = {
        "ts": datetime.datetime.utcnow().isoformat() + "Z",
        "level": level,
        "message": str(message),
        **extra,
    }
    try:
        _write_record(rec)
    except Exception:
        # fail-safe: never raise on logging
        pass

def debug(msg, **k): log(msg, level="DEBUG", **k)
def info(msg, **k): log(msg, level="INFO", **k)
def warn(msg, **k): log(msg, level="WARN", **k)
def error(msg, **k): log(msg, level="ERROR", **k)
