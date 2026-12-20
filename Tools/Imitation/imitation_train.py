"""Imitation learning: train / evaluate the CPU policies inside the editor (NOT during PIE).

    import sys; sys.path.append(r"<project>/Tools/Imitation"); import imitation_train as T
    T.start()                     # construction policy; reads Saved/ImitationLearning/split.json (run validate_logs.py first)
    T.start(kind="prevention")    # disaster-prevention policy (2026-09-27), same logs / split
    T.status()                    # poll from separate calls (never wait inside one call: it would block the game thread)
    T.finish(kind=...)            # after status() says done: saves the model + the three network assets of that kind
    T.evaluate(kind=...)          # held-out matches: accuracy vs the random-legal baseline, illegal predictions (must be 0)

    T.start(..., use_all=True)    # train on the training AND evaluation matches (the model the game should use once
                                  # the held-out score has been looked at)

Smoke test of the pipeline with autoplay logs: validate_logs.py --include-test-driver, then T.start(smoke=True).
A smoke model is flagged (bSmokeTestModel) and the game ignores it unless doboroku.ImitationCPU is 2.
Training runs the engine's LearningAgents Python trainer (PyTorch, installed by the PythonMLPackages plugin).
"""
import json
import os
from datetime import datetime

import unreal

ROOT = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
BASE = os.path.join(ROOT, "Saved", "ImitationLearning")
FOLDER = "/Game/Doboroku/AI/Imitation"
KINDS = {
    "construction": (unreal.DoborokuDecisionKind.CONSTRUCTION, "Construction"),
    "prevention": (unreal.DoborokuDecisionKind.PREVENTION, "Prevention"),
}
L = unreal.DoborokuImitationLibrary


def _assets(kind):
    n = KINDS[kind][1]
    return [f"{FOLDER}/DA_{n}Model", f"{FOLDER}/NN_{n}_Encoder", f"{FOLDER}/NN_{n}_Policy", f"{FOLDER}/NN_{n}_Decoder"]


def _world():
    return unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()


def _split(smoke):
    path = os.path.join(BASE, "split_smoke.json" if smoke else "split.json")
    with open(path, encoding="utf-8") as fp:
        return json.load(fp)


def start(iterations=3000, smoke=False, gpu=False, kind="construction", use_all=False):
    sp = _split(smoke)
    files = sp["train"] + (sp["eval"] if use_all else [])
    if not files:
        print("no training matches in the split")
        return None
    unreal.PerformanceService.set_background_throttling(False)   # keep ticking the trainer while unfocused
    r = L.start_training(_world(), KINDS[kind][0], files, iterations, gpu, smoke)
    print(r)
    return json.loads(r)


def status():
    s = L.get_training_status(_world())
    print(s)
    return s


def finish(kind="construction"):
    assets = _assets(kind)
    for p in assets:
        ok = unreal.EditorAssetLibrary.save_asset(p, only_if_is_dirty=False)
        print("SAVED" if ok else "SAVE FAILED", p)
    L.release_brain(_world())
    unreal.PerformanceService.set_background_throttling(True)
    m = unreal.EditorAssetLibrary.load_asset(assets[0])
    print("trained", m.get_editor_property("trained"), "smoke", m.get_editor_property("smoke_test_model"),
          "samples", m.get_editor_property("train_sample_num"), "matches", m.get_editor_property("train_match_num"))


def evaluate(smoke=False, save=True, kind="construction"):
    sp = _split(smoke)
    files = sp["eval"] or []
    if not files:
        print("no evaluation matches in the split (record more matches)")
        return None
    r = json.loads(L.evaluate_model(_world(), KINDS[kind][0], files, smoke))
    L.release_brain(_world())
    print(json.dumps(r, ensure_ascii=False, indent=1))
    os.makedirs(os.path.join(BASE, "Eval"), exist_ok=True)
    out = os.path.join(BASE, "Eval", f"eval_{kind}_" + ("smoke_" if smoke else "") + datetime.now().strftime("%Y%m%d_%H%M%S") + ".json")
    with open(out, "w", encoding="utf-8") as fp:
        json.dump(r, fp, ensure_ascii=False, indent=1)
    if save:
        unreal.EditorAssetLibrary.save_asset(_assets(kind)[0], only_if_is_dirty=False)
    return r
