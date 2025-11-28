"""
Observability for ARENA:
- logger: writes structured JSONL logs
- metrics: writes metrics.json per run
"""

from .logger import log
from .metrics import write_metrics

__all__ = [
    "log",
    "write_metrics",
]
