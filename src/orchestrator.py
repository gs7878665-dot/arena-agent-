import argparse
import uuid, os, json, time
from pathlib import Path
from memory.session_service import start_session, save_source, save_report, init_db
from agents.planner_agent import plan
from agents.fetcher_agent import parallel_fetch
from agents.extractor_agent import extract_from_fetch
from agents.deduper_agent import dedupe_and_aggregate
from agents.verifier_agent import score_credibility
from agents.synthesizer_agent import synthesize
from agents.evaluator_agent import evaluate
from tools.pdf_export_tool import generate_pdf
from observability.logger import log
from observability.metrics import write_metrics
from utils.file_utils import write_json, read_json
from config import OUTPUTS_BASE, COMPACTED_FACTS_K

def ensure_out_dir(base, topic):
    ts = time.strftime("%Y%m%d_%H%M%S")
    safe_topic = topic.replace(" ", "_")[:50]
    out = Path(base) / f"{ts}_{safe_topic}"
    out.mkdir(parents=True, exist_ok=True)
    return str(out)

def run_pipeline_from_config(topic_file):
    cfg = read_json(topic_file)
    topic = cfg.get("topic")
    mode = cfg.get("mode","canned")
    user_id = cfg.get("user_id","demo_user")
    return run_pipeline(user_id, topic, cfg, mode)

def run_pipeline(user_id, topic, cfg=None, mode="canned"):
    session_id = str(uuid.uuid4())
    init_db()
    start_session(session_id, user_id, topic)
    log({"event":"session_started","session_id":session_id,"topic":topic})

    out_dir = ensure_out_dir(OUTPUTS_BASE, topic)
    # Plan
    p = plan(topic)
    queries = []
    for s in p["subtopics"]:
        queries.extend(s["queries"][:1])  # simplify: take first query per subtopic

    # Fetch
    fetch_results = parallel_fetch(queries, mode=mode)
    # Extract
    records = []
    for f in fetch_results:
        rec = extract_from_fetch(f)
        if rec:
            records.append(rec)
            save_source(rec["source_id"], session_id, rec["url"], rec["domain"], rec["date"], 0.0, json.dumps(rec))
    # Dedup & verify
    aggregated = dedupe_and_aggregate(records)
    scored = score_credibility(aggregated)
    # Compact
    compacted = sorted(scored, key=lambda x: x["credibility"], reverse=True)[:COMPACTED_FACTS_K]
    # Synthesize
    report = synthesize(topic, compacted)
    # Export PDF
    pdf_path = generate_pdf(report, out_dir)
    save_report(report["report_id"], session_id, report["executive_summary"], pdf_path)
    # Evaluate
    metrics = evaluate(report, p, compacted)
    write_metrics(out_dir, metrics)
    # write logs and artifacts
    write_json(os.path.join(out_dir, "report.json"), report)
    # copy log file slice for this run into out_dir
    try:
        import shutil
        if Path("logs/arena_logs.jsonl").exists():
            shutil.copy("logs/arena_logs.jsonl", os.path.join(out_dir, "logs.jsonl"))
    except Exception:
        pass

    log({"event":"session_complete","session_id":session_id,"report_id":report["report_id"],"pdf":pdf_path,"out_dir":out_dir})
    print(f"Run complete. Outputs in: {out_dir}")
    return {"session_id":session_id,"report":report,"pdf":pdf_path,"out_dir":out_dir}

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--topic-file", type=str, required=True, help="Path to topic JSON file")
    args = parser.parse_args()
    run_pipeline_from_config(args.topic_file)

if __name__=="__main__":
    main()
