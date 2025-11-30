# src/memory/session_service.py
"""
Simple file-backed session service for ARENA demo.

Provides:
- start_session(user_id: str, topic: str) -> session_id (str)
- save_source(session_id: str, url: str, page: dict) -> None
- save_report(session_id: str, report: dict, report_path: str) -> None
- init_db() -> None  (creates folders)

This is intentionally lightweight and safe for the Kaggle/demo notebook:
stores JSON files under <repo_root>/memory_store/<session_id>/
"""

from pathlib import Path
import json
import uuid
import datetime
from typing import Dict, Any

# repo root = two parents up from this file (src/memory/...)
REPO_ROOT = Path(__file__).resolve().parents[2]
MEMORY_ROOT = REPO_ROOT / "memory_store"
MEMORY_ROOT.mkdir(parents=True, exist_ok=True)


def init_db():
    """
    Ensure memory root exists. Called on import or startup to create directories.
    """
    MEMORY_ROOT.mkdir(parents=True, exist_ok=True)


def _session_dir(session_id: str) -> Path:
    d = MEMORY_ROOT / session_id
    d.mkdir(parents=True, exist_ok=True)
    return d


def start_session(user_id: str, topic: str) -> str:
    """
    Start a new session record.

    Args:
        user_id: identifier for the user (string)
        topic: the research topic string

    Returns:
        session_id (string)
    """
    sid = uuid.uuid4().hex[:12]
    now = datetime.datetime.utcnow().isoformat() + "Z"
    meta = {
        "session_id": sid,
        "user_id": user_id,
        "topic": topic,
        "started_at": now,
    }
    sd = _session_dir(sid)
    # write meta
    meta_path = sd / "session_meta.json"
    try:
        with open(meta_path, "w", encoding="utf8") as f:
            json.dump(meta, f, ensure_ascii=False, indent=2)
    except Exception:
        # best-effort write; do not crash
        pass
    return sid


def save_source(session_id: str, url: str, page: Dict[str, Any]) -> None:
    """
    Save a scraped source for this session.

    Args:
      session_id: session id returned by start_session
      url: source URL
      page: dict with page info (e.g. {"url":..., "html":..., "status_code":...})
    """
    if not session_id:
        return
    try:
        sd = _session_dir(session_id)
        # create safe filename from uuid + short hash of url
        safe_name = (url or "unknown").replace("://", "_").replace("/", "_").replace("?", "_")
        # truncate
        if len(safe_name) > 120:
            safe_name = safe_name[:120]
        i = 0
        # ensure unique filename
        fname = f"source_{i}_{safe_name}.json"
        while (sd / fname).exists():
            i += 1
            fname = f"source_{i}_{safe_name}.json"
        with open(sd / fname, "w", encoding="utf8") as f:
            json.dump({"url": url, "page": page, "saved_at": datetime.datetime.utcnow().isoformat() + "Z"}, f, ensure_ascii=False, indent=2)
    except Exception:
        # fail-safe: do not crash caller
        pass


def save_report(session_id: str, report: Dict[str, Any], report_path: str) -> None:
    """
    Save a copy of the final report in the memory store for this session.

    Args:
      session_id: session id
      report: the report dict (serializable)
      report_path: original path where report was written (optional)
    """
    if not session_id:
        return
    try:
        sd = _session_dir(session_id)
        rp = sd / "report_snapshot.json"
        # include a reference to original path
        out = {"saved_at": datetime.datetime.utcnow().isoformat() + "Z", "source_path": str(report_path), "report": report}
        with open(rp, "w", encoding="utf8") as f:
            json.dump(out, f, ensure_ascii=False, indent=2)
    except Exception:
        pass


# initialize on import
init_db()
