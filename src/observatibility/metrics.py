import json
from pathlib import Path

def write_metrics(out_dir, data: dict):
    Path(out_dir).mkdir(parents=True, exist_ok=True)
    with open(Path(out_dir) / "metrics.json", "w", encoding="utf8") as f:
        json.dump(data, f, indent=2)
