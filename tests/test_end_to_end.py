import os
from src.orchestrator import run_pipeline_from_config

def test_e2e_demo():
    out = run_pipeline_from_config("examples/topic_carbon_capture.json")
    assert os.path.exists(out["pdf"])
    assert os.path.exists(os.path.join(out["out_dir"], "report.json"))
