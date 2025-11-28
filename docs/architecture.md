# ARENA Architecture (summary)

- Orchestrator: coordinates agents and tools
- Agents: Planner, Fetcher, Extractor, Deduper, Verifier, Synthesizer, Evaluator
- Tools: Search (canned), Scraper, CodeExec (sandbox stub), PDF Exporter
- Memory: session DB (sqlite) + embeddings placeholder
- Observability: JSONL logs + basic metrics per run

Refer to agent_prompts.md for system prompt templates and security_and_ethics.md for scraping guidelines.
