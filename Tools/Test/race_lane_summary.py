"""Per start lane summary of all-CPU races (request 53). Host python.

    python Tools/Test/race_lane_summary.py r53_mud_before r53_gravel_before
Reads Saved/race_course/cpu_check_<label>.json. Lane = PlayerIndex (0 = left -900 ... 3 = right +900 from the course
centre; checked in PIE 2026-09-28: Mud starts at y 13100 / 13700 / 14300 / 14900). A car counts as finished only if it
reached x >= 11400 (the same rule as race_cpu_summary.py); time = s after the race timer started.
"""
import json
import os
import sys

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "Saved", "race_course")
GOAL_REACHED = 11400.0


def lanes(labels, surf):
    res = {i: {"t": [], "dnf": 0, "n": 0, "detail": []} for i in range(4)}
    for lab in labels:
        for c in json.load(open(os.path.join(OUT, "cpu_check_%s.json" % lab))):
            if c["surf"] != surf:
                continue
            for k, v in c["v"].items():
                r = res[int(k)]
                r["n"] += 1
                ok = v["finish"] is not None and v["maxx"] >= GOAL_REACHED
                if ok:
                    r["t"].append(v["finish"])
                else:
                    r["dnf"] += 1
                r["detail"].append((lab, c["round"], v["machine"], v["finish"] if ok else "DNF(x %d)" % v["maxx"], len(v["hits"]), len(v["stops"])))
    return res


if __name__ == "__main__":
    labels = sys.argv[1:]
    for s in ("Mud", "Gravel"):
        res = lanes(labels, s)
        if not any(r["n"] for r in res.values()):
            continue
        avgs = {i: sum(r["t"]) / len(r["t"]) for i, r in res.items() if r["t"]}
        print("==", s)
        for i, r in res.items():
            print("  lane %d  runs %d  avg %s  dnf %d  %s" % (i, r["n"], "%.2f" % avgs[i] if i in avgs else "-", r["dnf"], r["detail"]))
        if avgs:
            print("  fastest-slowest gap %.2f s" % (max(avgs.values()) - min(avgs.values())))
