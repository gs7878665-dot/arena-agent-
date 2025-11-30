# ARENA — Autonomous Research & Report-Generation Agent  

ARENA is a modular **multi-agent system** that autonomously performs:

- Web discovery (canned or live)  
- Information extraction  
- Fact aggregation & credibility scoring  
- Multi-level report generation (summary → deep dive)  
- PDF export  
- Evaluation metrics + observability logs  

The project architecture includes **Planner, Fetcher, Extractor, Verifier, Synthesizer, and Evaluator Agents**, coordinated by a central orchestrator.

This repository includes an **offline demo** using pre-downloaded HTML pages to meet Kaggle policy requirements.

---

## 🚀 Quickstart (Offline Demo)

Run the complete pipeline with canned pages:

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt

python src/orchestrator.py --topic-file examples/topic_carbon_capture.json
