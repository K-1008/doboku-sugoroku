"""Summary of Saved/race_course/hitrec_<label>.json (request 63). Plain Python, runs outside the editor too.
    python Tools/Test/race_hit_summary.py before_2 before_3 after_1 after_2
RaceCourse spline-mesh index -> part (BP_RaceCourse builds 50 of each, in this order):
    0-49 floor (Cube, z -20..0), 50-99 ceiling arch, 100-149 wall +Y, 150-199 wall -Y.
"""
import json
import os
import re
import sys
from collections import Counter

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "Saved", "race_course")


def part(other, comp):
    if other and other.startswith("RaceCourse_") and comp:
        m = re.match(r"SplineMeshComponent_(\d+)$", comp)
        if m:
            i = int(m.group(1))
            return ("floor", "arch", "wall+Y", "wall-Y")[min(i // 50, 3)]
    if other and other.startswith("BP_"):
        return "vehicle:" + (comp or "?")
    return comp or "?"


def summary(label, surfaces=("Mud", "Gravel")):
    d = json.load(open(os.path.join(ROOT, "hitrec_%s.json" % label), encoding="utf-8"))
    out = []
    for r in d["races"]:
        if r["surf"] not in surfaces:
            continue
        hu = str(r["human"])
        hits_h = [h for h in r["hits"] if str(h["p"]) == hu]
        hits_c = [h for h in r["hits"] if str(h["p"]) != hu]
        drops_h = [x for x in r["drops"] if str(x["p"]) == hu]
        drops_c = [x for x in r["drops"] if str(x["p"]) != hu]
        kinds_h = Counter("%s/%s(%s)" % (h["other"], part(h["other"], h["ocomp"]["comp"] if h["ocomp"] else None),
                                         "vis" if (h["ocomp"] or {}).get("vis") else "HIDDEN") for h in hits_h)
        kinds_c = Counter("%s/%s(%s)" % (h["other"], part(h["other"], h["ocomp"]["comp"] if h["ocomp"] else None),
                                         "vis" if (h["ocomp"] or {}).get("vis") else "HIDDEN") for h in hits_c)
        drop_cause_h = Counter(("+".join(sorted({"%s/%s" % (a[1], part(a[1], a[2])) for a in x["hits_now"]})) or "no hit this frame") for x in drops_h)
        drop_cause_c = Counter(("+".join(sorted({"%s/%s" % (a[1], part(a[1], a[2])) for a in x["hits_now"]})) or "no hit this frame") for x in drops_c)
        spawn = r.get("spawn", {})
        out.append({
            "label": label, "surf": r["surf"], "human": hu, "machine": r["machines"].get(hu),
            "finish_human": r["finish"].get(hu), "finish_all": r["finish"],
            "human_z": sorted({round(t[3], 2) for t in r["trace"] if len(t) > 3 and isinstance(t[3], float)})[:5],
            "spawn_z": {k: v[2] for k, v in spawn.items()},
            "human_hits": len(hits_h), "human_hit_kinds": dict(kinds_h),
            "human_drops": len(drops_h), "human_drop_causes": dict(drop_cause_h),
            "cpu_hits": len(hits_c), "cpu_hit_kinds": dict(kinds_c),
            "cpu_drops": len(drops_c), "cpu_drop_causes": dict(drop_cause_c),
            "min_speed_after_1s": min((t[5] for t in r["trace"] if t[0] and t[0] > 1.0 and len(t) > 5), default=None),
        })
    return out


if __name__ == "__main__":
    for lab in sys.argv[1:]:
        for s in summary(lab):
            print(json.dumps(s, ensure_ascii=False))
