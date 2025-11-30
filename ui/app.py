# ui/app.py
import streamlit as st
from pathlib import Path
import json
import subprocess
import sys
import time
import uuid

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / "examples"
OUTPUTS = ROOT / "outputs"
VENV_PY = sys.executable  # this is the python used to run streamlit (venv python)

st.set_page_config(page_title="ARENA — Minimal Live Research UI", layout="wide")

st.sidebar.title("ARENA")
st.sidebar.markdown("Enter a topic in the center and run live research.")
if st.sidebar.button("Refresh runs"):
    st.experimental_rerun()

# Input area (centered-ish)
st.title("ARENA — Live Research")
topic = st.text_input("Topic to research", value="", max_chars=200)
mode = st.selectbox("Mode", ["live", "canned"])
run_button = st.button("Run research")

def write_temp_topic_file(topic: str, mode: str) -> Path:
    # create a minimal topic payload your orchestrator expects
    t = {
        "topic": topic,
        "mode": mode,
        "user_id": "ui_user",
        # queries: you can expand planner later; keep a single query so orchestrator runs
        "queries": [topic]
    }
    fname = EXAMPLES / f"topic_ui_{uuid.uuid4().hex[:8]}.json"
    fname.parent.mkdir(parents=True, exist_ok=True)
    fname.write_text(json.dumps(t, indent=2, ensure_ascii=False), encoding="utf8")
    return fname

def run_orchestrator_cli(topic_file: Path):
    # call the orchestrator via CLI (same venv python)
    cmd = [VENV_PY, "-m", "src.orchestrator", "--topic-file", str(topic_file)]
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    return proc

def get_latest_run_dir():
    if not OUTPUTS.exists():
        return None
    runs = [p for p in OUTPUTS.iterdir() if p.is_dir()]
    if not runs:
        return None
    latest = sorted(runs, key=lambda p: p.stat().st_mtime, reverse=True)[0]
    return latest

def load_report_from_run(run_dir: Path):
    report_path = run_dir / "report.json"
    if not report_path.exists():
        return None
    try:
        return json.loads(report_path.read_text(encoding="utf8"))
    except Exception:
        return None

if run_button:
    if not topic.strip():
        st.warning("Please enter a topic first.")
    else:
        st.info(f"Starting run for: **{topic}** (mode={mode})")
        topic_file = write_temp_topic_file(topic, mode)
        st.write("Topic file:", topic_file)
        with st.spinner("Running ARENA pipeline (this may take a bit)..."):
            proc = run_orchestrator_cli(topic_file)
            # poll process and show live output lines if desired
            stdout_lines = []
            stderr_lines = []
            while True:
                out = proc.stdout.readline()
                if out:
                    stdout_lines.append(out)
                    # show the last few lines as status
                    st.write("CLI output:", out.strip())
                if proc.poll() is not None:
                    # read remaining output
                    remaining_out = proc.stdout.read()
                    remaining_err = proc.stderr.read()
                    if remaining_out:
                        stdout_lines.append(remaining_out)
                    if remaining_err:
                        stderr_lines.append(remaining_err)
                    break
                time.sleep(0.1)

            retcode = proc.returncode
            if retcode != 0:
                st.error(f"Orchestrator exited with code {retcode}. See logs below.")
                st.subheader("Orchestrator stdout (last 4000 chars)")
                st.code("".join(stdout_lines)[-4000:])
                st.subheader("Orchestrator stderr (last 4000 chars)")
                st.code("".join(stderr_lines)[-4000:])
            else:
                st.success("Pipeline finished. Loading latest outputs...")
                # find newest run and show report
                run_dir = get_latest_run_dir()
                if not run_dir:
                    st.warning("No outputs found under outputs/.")
                else:
                    st.write("Run folder:", run_dir)
                    report = load_report_from_run(run_dir)
                    if not report:
                        st.warning("report.json not found or not readable in the run folder.")
                    else:
                        # Present the report cleanly
                        st.subheader("Executive summary")
                        st.write(report.get("executive_summary") or report.get("levels", {}).get("executive") or "No executive summary.")

                        st.subheader("Key points")
                        key_points = report.get("key_points") or report.get("key points") or []
                        if key_points:
                            for kp in key_points:
                                st.markdown(f"- {kp}")
                        else:
                            st.info("No key points found.")

                        st.subheader("Deep dive")
                        dd = report.get("deep_dive") or report.get("deep dive") or report.get("levels", {}).get("expert") or "No deep dive."
                        with st.expander("Open deep dive", expanded=False):
                            st.write(dd)

                        st.subheader("Evidence & metadata")
                        evidence = report.get("evidence_map") or []
                        st.write(f"Number of evidence items: {len(evidence)}")
                        if evidence:
                            for ev in evidence[:30]:
                                st.markdown(f"- {ev.get('fact','?')[:180]}  \n  sources: {len(ev.get('sources',[]))}  \n  credibility: {ev.get('credibility')}")
                        st.subheader("Raw report.json (preview)")
                        st.code(json.dumps(report, indent=2)[:4000])

# Show latest saved run on the right or bottom for convenience
st.sidebar.markdown("---")
latest = get_latest_run_dir()
if latest:
    st.sidebar.write("Latest run:")
    st.sidebar.write(latest.name)
    if st.sidebar.button("Open latest report in UI"):
        st.experimental_set_query_params(run=str(latest.name))
        st.experimental_rerun()



st.markdown("Built with ❤️ — ARENA")
