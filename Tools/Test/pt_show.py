"""print the playtest batch status (host python): python Tools/Test/pt_show.py [full]"""
import json
import sys

d = json.load(open("C:/UnrealEngineProject/Doboroku_dev/doboroku_dev/Saved/playtest_batch.json", encoding="utf-8"))
print(d["phase"], d["cfg"], "left", d["left"], "done", d["done"], "minis", d["minis"])
print("inject", d["inject"], "fallback", d["fallback"])
print(json.dumps(d["now"], ensure_ascii=False)[:1400])
if len(sys.argv) > 1:
    for r in d["results"]:
        print("----", json.dumps(r, ensure_ascii=False)[:6000])
