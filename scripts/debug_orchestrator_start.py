# scripts/debug_orchestrator_start.py
# Debug helper: prints environment info, ensures repo root and src/ are on sys.path,
# then imports src.orchestrator so we can see the runtime traceback (if any).

import sys
from pathlib import Path
import json
import traceback

print(">>> DEBUG START (script running):", __file__)

# Compute repo root reliably (parent of scripts/)
this_file = Path(__file__).resolve()
repo_root = this_file.parents[1]   # D:\AI Agents
src_dir = repo_root / "src"

print("repo_root:", str(repo_root))
print("expected src_dir:", str(src_dir))
print("cwd:", str(Path.cwd()))

# Ensure repo_root and src_dir are on sys.path (put src_dir first)
src_dir_str = str(src_dir.resolve())
repo_root_str = str(repo_root.resolve())

# Remove any existing occurrences then insert
sys.path = [p for p in sys.path if p != src_dir_str and p != repo_root_str]
sys.path.insert(0, src_dir_str)
sys.path.insert(1, repo_root_str)

print("sys.path (head):", json.dumps(sys.path[:8], indent=2))

# Show observability folder contents
obs_dir = src_dir / "observability"
print("observability dir exists:", obs_dir.exists())
if obs_dir.exists():
    print("observability files:")
    for p in sorted(obs_dir.iterdir()):
        print(" -", p.name, "-", "file" if p.is_file() else "dir")

# Try importing observability directly
try:
    import observability
    print("import observability ->", getattr(observability, "__file__", str(observability)))
except Exception as e:
    print("import observability FAILED:", repr(e))

# Now import src.orchestrator (this will execute its top-level code / __main__)
try:
    print("\n>>> Importing src.orchestrator now ...")
    import src.orchestrator as orch  # import as module
    print("Imported src.orchestrator OK:", orch)
except Exception:
    print("IMPORT CRASHED: full traceback below")
    print(traceback.format_exc())
