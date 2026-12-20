"""print one playtest result compactly: python Tools/Test/pt_res.py <index>"""
import json, sys
d = json.load(open("C:/UnrealEngineProject/Doboroku_dev/doboroku_dev/Saved/playtest_batch.json", encoding="utf-8"))
r = d["results"][int(sys.argv[1])]
for k in ("cfg", "finished", "secs", "stalls", "errors", "inject", "fallback", "cpu_driver", "minis", "forced", "panels", "flags", "log_tail"):
    if r.get(k) is not None:
        print(k, json.dumps(r.get(k), ensure_ascii=False)[:3000])
m = r["mini"][0] if isinstance(r["mini"], list) else []
for t in m:
    print(json.dumps({k: t.get(k) for k in ("level", "races", "pipe", "gi_order", "reward", "sounds", "points", "by_lot")}, ensure_ascii=False))
print(r["events"])
