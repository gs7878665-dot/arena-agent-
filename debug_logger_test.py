import traceback, importlib, sys
importlib.invalidate_caches()
print("PYTHON:", sys.executable)
try:
    import src.observability.logger as L
    print("IMPORT OK ->", getattr(L, "__file__", None))
    print("has log?:", hasattr(L, "log"))
except Exception:
    print("IMPORT FAILED:")
    traceback.print_exc()
