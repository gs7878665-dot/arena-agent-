# ARENA — Autonomous Research & Report-Generation Agent

Run a demo (uses canned pages for reproducibility):

1. Create virtualenv & install:
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

python src/orchestrator.py --topic-file examples/topic_carbon_capture.json


---

### `kaggle_submission.md`
```markdown
Title: ARENA — Autonomous Research & Report-Generation Agent

Short description: ARENA is a modular multi-agent system that autonomously performs web discovery, structured extraction, credibility evaluation, and multi-level report generation. For the Kaggle demo, the pipeline runs offline using predownloaded pages for reproducibility. Delivered artifacts: sample PDFs, JSON logs, evaluation metrics, and a demo notebook.

How to run demo (canned):
1. pip install -r requirements.txt
2. python src/orchestrator.py --topic-file examples/topic_carbon_capture.json
3. Inspect outputs and logs under outputs/

Notes:
- Full live web support is described in docs/ but disabled in the demo for Kaggle policy compliance.
- This submission demonstrates: multi-agent orchestration, tools usage, sessions & memory, context engineering, observability, and evaluation metrics.

