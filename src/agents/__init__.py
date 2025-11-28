"""
Agent modules for the ARENA system.
This package contains:
- planner_agent
- fetcher_agent
- extractor_agent
- deduper_agent
- verifier_agent
- synthesizer_agent
- evaluator_agent
"""

from .planner_agent import plan
from .fetcher_agent import parallel_fetch
from .extractor_agent import extract_from_fetch
from .deduper_agent import dedupe_and_aggregate
from .verifier_agent import score_credibility
from .synthesizer_agent import synthesize
from .evaluator_agent import evaluate

__all__ = [
    "plan",
    "parallel_fetch",
    "extract_from_fetch",
    "dedupe_and_aggregate",
    "score_credibility",
    "synthesize",
    "evaluate",
]
