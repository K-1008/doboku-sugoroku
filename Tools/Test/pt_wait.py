"""exit 0 when the playtest batch meets a condition (host python), else 1.
    python pt_wait.py level Lvl_RaceTest      # current game is in that level
    python pt_wait.py done 2                  # at least 2 games recorded (or the batch ended)
"""
import json
import sys

try:
    d = json.load(open("C:/UnrealEngineProject/Doboroku_dev/doboroku_dev/Saved/playtest_batch.json", encoding="utf-8"))
except Exception:
    sys.exit(1)
kind, arg = sys.argv[1], sys.argv[2]
if d["phase"] is None:
    sys.exit(0)
if kind == "level":
    sys.exit(0 if (d["now"].get("level") or "").endswith(arg) else 1)
if kind == "done":
    sys.exit(0 if d["done"] >= int(arg) else 1)
sys.exit(1)
