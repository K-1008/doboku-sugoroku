"""Pipeline smoke test data: synthetic construction decisions from a fixed rule-based "persona".

    python Tools/Imitation/make_smoke_logs.py [--matches 40]
    python Tools/Imitation/validate_logs.py --logs SmokeLogs --include-test-driver

Written to Saved/ImitationLearning/SmokeLogs (never into Logs/), demo_source "synthetic", so it can only train a model
flagged bSmokeTestModel. The persona is learnable on purpose, so a working pipeline must beat the random-legal
baseline clearly:
    coins <= 3 and the build/upgrade cheapest is >= coins -> do_nothing 50 % of the time (saving up)
    otherwise: the most expensive legal build; if no build is legal, the first legal grade-up; else do_nothing
Feature names / order are copied from a real log (match_start.construction_feature_names).
"""
import argparse
import glob
import json
import os
import random

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
BASE = os.path.join(ROOT, "Saved", "ImitationLearning")
FAC = ["RoadPaving", "Levee", "Bridge", "SewageTreatmentPlant", "Dam"]
BUILD = [3, 3, 4, 4, 5]     # DT_MajorConstructions (copy for synthetic data only)
UP = [2, 2, 3, 3, 4]        # DT_GradeUps
ACTIONS = [f"build_{f}" for f in FAC] + [f"upgrade_{f}" for f in FAC] + ["do_nothing"]


def feature_names():
    for f in sorted(glob.glob(os.path.join(BASE, "Logs", "*.jsonl"))) + sorted(glob.glob(os.path.join(BASE, "DevTestLogs", "*.jsonl"))):
        for line in open(f, encoding="utf-8"):
            j = json.loads(line)
            if j.get("type") == "match_start" and j.get("construction_feature_names"):
                return j["construction_feature_names"]
    raise SystemExit("record one real match first (feature names are taken from its match_start)")


def persona(coins, legal, rng):
    costs = [BUILD[i] for i in range(5) if legal[i]] + [UP[i] for i in range(5) if legal[5 + i]]
    if coins <= 3 and rng.random() < 0.5:
        return 10
    builds = [i for i in range(5) if legal[i]]
    if builds:
        return max(builds, key=lambda i: (BUILD[i], i))
    ups = [5 + i for i in range(5) if legal[5 + i]]
    return ups[0] if ups else 10


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--matches", type=int, default=40)
    ap.add_argument("--seed", type=int, default=7)
    args = ap.parse_args()
    rng = random.Random(args.seed)
    names = feature_names()
    out_dir = os.path.join(BASE, "SmokeLogs")
    os.makedirs(out_dir, exist_ok=True)
    for old in glob.glob(os.path.join(out_dir, "*.jsonl")):
        os.remove(old)
    total = 0
    for m in range(args.matches):
        mid = f"smoke_{m:03d}"
        built, upgraded = [False] * 5, [False] * 5
        lines = [dict(type="match_start", schema_version=1, match_id=mid, rule_version="synthetic", mode="experience",
                      max_rounds=7, construction_feature_names=names,
                      seats=[dict(seat=s, is_cpu=s != 1) for s in range(1, 5)])]
        turn = 0
        for k in range(rng.randint(4, 9)):
            turn += rng.randint(2, 6)
            rnd = min(7, 1 + turn // 4)
            coins = rng.randint(0, 9)
            legal = [(not built[i]) and coins >= BUILD[i] for i in range(5)] + \
                    [built[i] and not upgraded[i] and coins >= UP[i] for i in range(5)] + [True]
            a = persona(coins, legal, rng)
            obs = {n: 0 for n in names}
            obs.update(self_coins=coins, self_position=min(27, 1 + turn), self_total=rng.randint(0, 25),
                       self_rank_by_total=rng.randint(1, 4), mode_experience=1, round=rnd, rounds_left=8 - rnd,
                       active_count=4)
            for i, f in enumerate(FAC):
                obs[f"{f}_built"] = int(built[i])
                obs[f"{f}_upgraded"] = int(upgraded[i])
            for d in range(6):
                obs[f"damage{d}_active"] = int(rng.random() < 0.15)
            for o in (1, 2, 3):
                obs[f"opp{o}_coins"] = rng.randint(0, 9)
                obs[f"opp{o}_position"] = rng.randint(1, 27)
                obs[f"opp{o}_total"] = rng.randint(0, 25)
            for j, act in enumerate(ACTIONS):
                obs[f"legal_{act}"] = int(legal[j])
            cost = 0 if a == 10 else (BUILD[a] if a < 5 else UP[a - 5])
            lines.append(dict(type="decision", schema_version=1, match_id=mid, decision_index=k, turn_number=turn,
                              round_number=rnd, player_id=1, mode="experience", decision_type="construction",
                              demo_source="synthetic", obs_version=1, coins=coins, observation=obs,
                              legal_actions=[ACTIONS[j] for j in range(11) if legal[j]], chosen_action=ACTIONS[a],
                              chosen_action_index=a, chosen_was_legal=True, applied=True, coins_after=coins - cost))
            if a < 5:
                built[a] = True
            elif a < 10:
                upgraded[a - 5] = True
            total += 1
        with open(os.path.join(out_dir, mid + ".jsonl"), "w", encoding="utf-8") as fp:
            for l in lines:
                fp.write(json.dumps(l, ensure_ascii=False) + "\n")
    print(f"{args.matches} synthetic matches, {total} decisions -> {out_dir}")


if __name__ == "__main__":
    main()
