"""Summarise Saved/race_course/cpu_check_<prefix>_*.json (request 28 d). Host python.

    python Tools/Test/race_cpu_summary.py old new
Per course: races, timeouts (vehicle did not reach the goal area: max X < GOAL_REACHED), stops >= 3 s, obstacle contact
events, slowest real finish (seconds after the race timer started) and which machine.
"""
import glob
import json
import os
import sys

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "Saved", "race_course")
GOAL_REACHED = 11400.0
SURF = ("Asphalt", "Snow", "Mud", "Gravel")
EXCLUDED = []


def load(prefix):
    races = []
    for p in sorted(glob.glob(os.path.join(OUT, "cpu_check_%s_*.json" % prefix))):
        for c in json.load(open(p)):
            if c["surf"] in SURF:
                c["file"] = os.path.basename(p)
                if all(v["maxx"] < 3000 for v in c["v"].values()):
                    # all four CPUs stopped near the start for the whole race (Mud: old_3, new_4). First thought to be
                    # caused by this driver overriding the course mid-draft, but new_4 had no mid-draft override.
                    # Counted as a normal race (4 timeouts) and listed separately.
                    EXCLUDED.append((c["file"], c["surf"], c["round"]))
                races.append(c)
    return races


def summary(prefix):
    res = {}
    for s in SURF:
        rs = [c for c in load(prefix) if c["surf"] == s]
        to, stops, hits, fins, lst = 0, 0, 0, [], []
        for c in rs:
            for i, v in c["v"].items():
                real = v["finish"] is not None and v["maxx"] >= GOAL_REACHED
                if not real:
                    to += 1
                    lst.append((c["file"], v["machine"], v["maxx"]))
                else:
                    fins.append((v["finish"], v["machine"], c["file"]))
                stops += len(v["stops"])
                hits += len(v["hits"])
        slow = max(fins) if fins else None
        res[s] = dict(races=len(rs), vehicles=sum(len(c["v"]) for c in rs), timeouts=to, timeout_list=lst, stops=stops, hits=hits,
                      slowest=slow, fastest=min(fins) if fins else None)
    return res


if __name__ == "__main__":
    for pre in sys.argv[1:] or ["old", "new"]:
        EXCLUDED.clear()
        print("==", pre)
        for s, r in summary(pre).items():
            print("  %-8s races %d cars %d  timeouts %d  stops>=3s %d  hits %d  slowest %s  fastest %s" % (
                s, r["races"], r["vehicles"], r["timeouts"], r["stops"], r["hits"], r["slowest"], r["fastest"]))
            for t in r["timeout_list"]:
                print("      not finished:", t)
        print("  all 4 stuck near the start:", sorted(set(EXCLUDED)))
