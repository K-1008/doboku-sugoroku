"""Imitation learning: validate the demonstration logs, split them BY MATCH and report situation coverage.

Host Python (no Unreal needed):
    python Tools/Imitation/validate_logs.py            # validate + write Saved/ImitationLearning/split.json
    python Tools/Imitation/validate_logs.py --eval 30  # percent of matches held out for evaluation (default 25)

Inputs  Saved/ImitationLearning/Logs/*.jsonl   (one file per match, written by UDoborokuImitationRecorder)
        Saved/ImitationLearning/quarantine.txt (optional: one match id or file name per line + optional "# reason";
                                                use it for logs recorded before a log / rule bug was fixed)
Output  Saved/ImitationLearning/split.json     {"train": [...files], "eval": [...files], "excluded": {...}, ...}

A match is excluded when it has no match_start, a schema / observation version the current build does not use,
duplicate or missing decision indexes, a decision whose chosen action is not in legal_actions or was not applied,
observation features that disagree with legal_actions, or no human_input decision at all. Test-driver (autoplay)
decisions are counted but never go into the split.
"""
import argparse
import hashlib
import json
import os
import sys
from collections import Counter, defaultdict
from datetime import datetime, timezone

LOG_SCHEMA_VERSION = 1          # DoborokuImitation::LogSchemaVersion
CONSTRUCTION_OBS_VERSION = 1    # DoborokuImitation::ConstructionObsVersion
FACILITIES = ["RoadPaving", "Levee", "Bridge", "SewageTreatmentPlant", "Dam"]
ACTIONS = [f"build_{f}" for f in FACILITIES] + [f"upgrade_{f}" for f in FACILITIES] + ["do_nothing"]

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
BASE = os.path.join(ROOT, "Saved", "ImitationLearning")
LOGS = os.path.join(BASE, "Logs")


def load_quarantine():
    q = {}
    path = os.path.join(BASE, "quarantine.txt")
    if os.path.exists(path):
        for line in open(path, encoding="utf-8"):
            key, _, why = line.partition("#")
            key = key.strip()
            if key:
                q[key.replace(".jsonl", "")] = why.strip() or "quarantined"
    return q


def check_match(path):
    """Returns (match_id, info dict, list of problems)."""
    problems, decisions = [], []
    start = end = None
    for n, line in enumerate(open(path, encoding="utf-8"), 1):
        line = line.strip()
        if not line:
            continue
        try:
            j = json.loads(line)
        except json.JSONDecodeError:
            problems.append(f"line {n}: bad json")
            continue
        t = j.get("type")
        if t == "match_start":
            if start:
                problems.append(f"line {n}: second match_start")
            start = j
        elif t == "decision":
            decisions.append((n, j))
        elif t == "match_end":
            end = j
    mid = os.path.basename(path)[:-len(".jsonl")]
    if not start:
        return mid, {}, ["no match_start"]
    if start.get("schema_version") != LOG_SCHEMA_VERSION:
        problems.append(f"schema_version {start.get('schema_version')} != {LOG_SCHEMA_VERSION}")
    names = start.get("construction_feature_names") or []
    seen_idx, seen_turn = set(), set()
    human = test = human_prev = 0
    for n, d in decisions:
        if d.get("match_id") != start.get("match_id"):
            problems.append(f"line {n}: match_id differs")
        if d.get("decision_type") == "prevention" and d.get("demo_source", "human_input") == "human_input":
            human_prev += 1
        if d.get("decision_type") != "construction":
            continue
        if d.get("obs_version") != CONSTRUCTION_OBS_VERSION:
            problems.append(f"line {n}: obs_version {d.get('obs_version')}")
        i = d.get("decision_index")
        if i in seen_idx:
            problems.append(f"line {n}: duplicate decision_index {i}")
        seen_idx.add(i)
        turn_key = (d.get("turn_number"), d.get("round_number"), d.get("player_id"))
        if turn_key in seen_turn:
            problems.append(f"line {n}: two construction decisions in one turn {turn_key}")
        seen_turn.add(turn_key)
        legal = d.get("legal_actions") or []
        chosen = d.get("chosen_action")
        if chosen not in ACTIONS:
            problems.append(f"line {n}: unknown action {chosen}")
        if chosen not in legal:
            problems.append(f"line {n}: chosen {chosen} not in legal_actions")
        if not d.get("applied"):
            problems.append(f"line {n}: chosen action was not applied by the rules")
        obs = d.get("observation") or {}
        missing = [k for k in names if k not in obs]
        if missing:
            problems.append(f"line {n}: {len(missing)} observation features missing")
        for a in ACTIONS:
            if obs.get(f"legal_{a}", 0) != (1 if a in legal else 0):
                problems.append(f"line {n}: observation legal_{a} disagrees with legal_actions")
                break
        if obs.get("self_coins") != d.get("coins"):
            problems.append(f"line {n}: self_coins != coins")
        if chosen == "do_nothing" and d.get("coins_after") != d.get("coins"):
            problems.append(f"line {n}: coins changed on do_nothing")
        if chosen != "do_nothing" and d.get("coins_after", 0) >= d.get("coins", 0):
            problems.append(f"line {n}: coins did not decrease")
        if d.get("demo_source", "human_input") == "human_input":
            human += 1
        else:
            test += 1
    if sorted(seen_idx) != list(range(len(seen_idx))):
        problems.append("decision_index has gaps")
    info = {"mode": start.get("mode"), "decisions": [d for _, d in decisions], "human": human, "test": test,
            "human_prev": human_prev,
            "complete": end is not None, "final": (end or {}).get("final")}
    return mid, info, problems


def coverage(decisions):
    c = defaultdict(Counter)
    for d in decisions:
        o = d["observation"]
        a = d["chosen_action"]
        c["chosen"][a] += 1
        coins = d["coins"]
        c["coins"]["0-2" if coins <= 2 else "3-4" if coins <= 4 else "5-6" if coins <= 6 else "7+"] += 1
        pos = o.get("self_position", 0)
        c["board_phase"]["early(<10)" if pos < 10 else "mid(10-19)" if pos < 20 else "late(20+)"] += 1
        c["damage_active"]["yes" if any(o.get(f"damage{i}_active") for i in range(6)) else "no"] += 1
        built = sum(o.get(f"{f}_built", 0) for f in FACILITIES)
        c["facilities_built"][str(int(built))] += 1
        c["legal_count"][str(len(d["legal_actions"]))] += 1
        c["kind"]["build" if a.startswith("build_") else "upgrade" if a.startswith("upgrade_") else "do_nothing"] += 1
    return {k: dict(sorted(v.items())) for k, v in c.items()}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--eval", type=int, default=25, help="percent of matches held out for evaluation")
    ap.add_argument("--logs", default="Logs", help="log folder under Saved/ImitationLearning (SmokeLogs = synthetic test data)")
    ap.add_argument("--include-test-driver", action="store_true",
                    help="pipeline smoke test only: also use autoplay choices; writes split_smoke.json instead of split.json")
    args = ap.parse_args()
    global LOGS
    LOGS = os.path.join(BASE, args.logs)
    if args.logs != "Logs" and not args.include_test_driver:
        print("non-default log folders are test data: use --include-test-driver")
        return 1
    if not os.path.isdir(LOGS):
        print("no logs:", LOGS)
        return 1
    quarantine = load_quarantine()
    ok, excluded = {}, {}
    test_total = 0
    for f in sorted(os.listdir(LOGS)):
        if not f.endswith(".jsonl"):
            continue
        path = os.path.join(LOGS, f)
        mid, info, problems = check_match(path)
        test_total += info.get("test", 0)
        if mid in quarantine:
            excluded[f] = "quarantine: " + quarantine[mid]
        elif problems:
            excluded[f] = "; ".join(problems[:5]) + (f" (+{len(problems) - 5})" if len(problems) > 5 else "")
        elif info["human"] == 0 and info.get("human_prev", 0) == 0 and not args.include_test_driver:
            excluded[f] = "no human_input decisions (test driver only)"
        else:
            ok[f] = info
    # split by match, deterministically (a match never lands in both sets)
    def bucket(name):
        return int(hashlib.sha1(name.encode()).hexdigest(), 16) % 100
    names = sorted(ok)
    eval_set = [n for n in names if bucket(n) < args.eval]
    if len(names) >= 2 and not eval_set:
        eval_set = [min(names, key=bucket)]
    if len(eval_set) == len(names) and len(names) >= 2:
        eval_set = eval_set[:-1]
    train_set = [n for n in names if n not in eval_set]

    # decisions with a single legal action (only 何もしない) are skipped by the trainer too (2026-09-27);
    # construction and prevention decisions are counted separately (they train different models, 2026-09-28)
    def human(n, kind="construction"):
        return [d for d in ok[n]["decisions"]
                if d.get("decision_type") == kind
                and (args.include_test_driver or d.get("demo_source", "human_input") == "human_input")
                and len(d.get("legal_actions") or []) > 1]
    split = {
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "log_schema_version": LOG_SCHEMA_VERSION,
        "construction_obs_version": CONSTRUCTION_OBS_VERSION,
        "train": [os.path.join(LOGS, n) for n in train_set],
        "eval": [os.path.join(LOGS, n) for n in eval_set],
        "train_decisions": sum(len(human(n)) for n in train_set),
        "eval_decisions": sum(len(human(n)) for n in eval_set),
        "train_prevention_decisions": sum(len(human(n, "prevention")) for n in train_set),
        "eval_prevention_decisions": sum(len(human(n, "prevention")) for n in eval_set),
        "excluded": excluded,
        "coverage_train": coverage([d for n in train_set for d in human(n)]),
    }
    os.makedirs(BASE, exist_ok=True)
    split["includes_test_driver"] = args.include_test_driver
    with open(os.path.join(BASE, "split_smoke.json" if args.include_test_driver else "split.json"), "w", encoding="utf-8") as fp:
        json.dump(split, fp, ensure_ascii=False, indent=1)
    print(f"matches ok {len(ok)} (train {len(train_set)} / eval {len(eval_set)}), excluded {len(excluded)}")
    print(f"usable construction decisions: train {split['train_decisions']}, eval {split['eval_decisions']}; test-driver decisions ignored: {test_total}")
    print(f"usable prevention decisions: train {split['train_prevention_decisions']}, eval {split['eval_prevention_decisions']}")
    prev = Counter(d["chosen_action"] for n in train_set for d in human(n, "prevention"))
    print("  prevention chosen (train):", dict(sorted(prev.items())))
    for f, why in excluded.items():
        print("  EXCLUDED", f, "-", why)
    for k, v in split["coverage_train"].items():
        print(f"  {k}: {v}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
