# src/orchestrator.py
# Robust orchestrator that uses package-qualified imports (src.*)
# and ensures repo root is on sys.path so python -m src.orchestrator works.

import sys
from pathlib import Path
import json
import traceback
import datetime
import os

# --- Ensure repo root is on sys.path so imports like "import src..." work ---
# repo_root = parent of this file's parent if file is at <repo>/src/orchestrator.py
repo_root = Path(__file__).resolve().parents[1]
repo_root_str = str(repo_root.resolve())

# Put repo_root at sys.path[0] so package imports resolve predictably
if repo_root_str in sys.path:
    sys.path.remove(repo_root_str)
sys.path.insert(0, repo_root_str)
# --------------------------------------------------------------------------------

# Now import package-qualified modules (use src. prefix)
from src.agents.planner_agent import plan
from src.agents.fetcher_agent import fetch_urls
from src.agents.extractor_agent import extract_from_html
from src.agents.deduper_agent import dedupe_facts
from src.agents.verifier_agent import verify_facts
from src.agents.synthesizer_agent import synthesize_report
from src.agents.evaluator_agent import evaluate_report

from src.memory.session_service import start_session, save_source, save_report
from src.observability.logger import log
from src.observability.metrics import record_metric

from src.tools.google_search_tool import search as live_search
from src.tools.scraper_tool import fetch_html as live_fetch_html


# -------------------- Helpers --------------------
def load_topic_config(path):
    with open(path, "r", encoding="utf8") as f:
        return json.load(f)


def ensure_output_dir(topic):
    ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    safe_topic = topic.replace(" ", "_").replace("/", "_")
    out = repo_root / "outputs" / f"{ts}_{safe_topic}"
    out.mkdir(parents=True, exist_ok=True)
    return out


# -------------------- Main pipeline --------------------
def run_pipeline(user_id, topic, cfg, mode="canned"):
    log(f"Session start — user={user_id}, topic='{topic}', mode={mode}")
    session_id = start_session(user_id, topic)
    output_dir = ensure_output_dir(topic)

    # Planner
    plan_obj = plan(topic)
    queries = plan_obj.get("queries", [])

    all_extractions = []

    # Fetch & Extract
    if mode == "canned":
        # Look for predownloaded pages under examples/predownloaded_pages/<topic_id> if planner provided topic_id
        topic_id = plan_obj.get("topic_id", "_default")
        canned_dir = repo_root / "examples" / "predownloaded_pages" / topic_id
        if canned_dir.exists():
            for html_file in sorted(canned_dir.glob("*.html")):
                try:
                    html = html_file.read_text(encoding="utf8")
                    ext = extract_from_html(html, source=str(html_file))
                    all_extractions.append(ext)
                except Exception as e:
                    log(f"[CANNED EXTRACT ERROR] {html_file} -> {e}")
        else:
            log(f"[CANNED MODE] no canned pages at {canned_dir}")

    else:
        # Live mode -> search + fetch
        for q in queries:
            try:
                hits = live_search(q, num=6)
            except Exception as e:
                log(f"[SEARCH ERROR] query={q} -> {e}")
                hits = []
            for hit in hits:
                url = hit.get("url")
                if not url:
                    continue
                try:
                    page = live_fetch_html(url)
                    ext = extract_from_html(page.get("html", ""), source=url)
                    save_source(session_id, url, page)
                    all_extractions.append(ext)
                except Exception as e:
                    log(f"[FETCH/EXTRACT ERROR] {url} -> {e}")

    # Deduplicate and verify
    combined = dedupe_facts(all_extractions)
    verified = verify_facts(combined)

    # Synthesize
    report = synthesize_report(topic, verified, plan_obj)

    # Save outputs
    report_path = output_dir / "report.json"
    report_path.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf8")
    save_report(session_id, report, str(report_path))

    metrics = evaluate_report(report, verified)
    metrics_path = output_dir / "metrics.json"
    metrics_path.write_text(json.dumps(metrics, indent=2), encoding="utf8")

    log("Pipeline complete.")
    return {
        "session_id": session_id,
        "out_dir": str(output_dir),
        "report": report,
        "metrics": metrics,
        "pdf": None,
    }


# -------------------- CLI entry --------------------
if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("--topic-file", type=str, required=True)
    args = parser.parse_args()

    cfg = load_topic_config(args.topic_file)
    topic = cfg.get("topic", "untitled")
    mode = cfg.get("mode", "canned")
    user_id = cfg.get("user_id", "local_user")

    try:
        res = run_pipeline(user_id, topic, cfg, mode)
        print("PIPELINE FINISHED ->", res["out_dir"])
    except Exception:
        print("PIPELINE CRASHED")
        print(traceback.format_exc())
