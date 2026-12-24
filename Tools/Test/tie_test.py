"""Shared final ranks (2026-12-23): makes ties on a started board, checks the ranks and shoots L_Result for each case.

    import tie_test as T; T.start()      # ~90 s
    T.status()                           # rows: case, expected ranks by seat, got (seat, rank) by place, picture
"""
import glob
import os
import shutil
import time

import unreal

import autoplay as A
import ui_shots as U

# per seat: (points, goal order or None, board position, coins), expected rank per seat
CASES = [
    ("1134", [(20, 1, 27, 2), (20, 1, 27, 2), (15, None, 20, 1), (9, None, 11, 0)], [1, 1, 3, 4]),
    ("1224", [(20, 1, 27, 2), (12, None, 18, 3), (12, None, 18, 3), (9, None, 11, 0)], [1, 2, 2, 4]),
    ("1114", [(5, None, 9, 0), (12, None, 18, 3), (12, None, 18, 3), (12, None, 18, 3)], [4, 1, 1, 1]),
    ("1111", [(12, None, 18, 3)] * 4, [1, 1, 1, 1]),
    ("1133", [(8, None, 9, 1), (12, None, 18, 3), (8, None, 9, 1), (12, None, 18, 3)], [3, 1, 3, 1]),
    ("1233", [(8, None, 9, 1), (12, None, 18, 3), (8, None, 9, 1), (11, None, 18, 3)], [3, 1, 3, 2]),
    ("order", [(12, 3, 27, 9), (12, 1, 27, 0), (12, None, 25, 9), (12, 2, 27, 5)], [3, 1, 4, 2]),
]
T = globals().get("T", {})


def _tick(dt):
    if not T.get("on"):
        return
    try:
        _step()
    except Exception as e:
        T["rows"].append("ERROR %s" % e)
        T["on"] = False


def _fields(s):
    d = {}
    for k in dir(s):
        kl = k.lower()
        if kl.startswith(("rank", "player_number", "playernumber", "total")):
            d[kl.split("_")[0]] = getattr(s, k)
    return d


def _step():
    w = A._world()
    now = time.time()
    if not w or now < T["next"]:
        return
    n = w.get_name()
    if T["phase"] == "board":
        gs = A._find(w, "BP_DoborokuGameState_C")
        ps = sorted(list(A._gp(gs, "TurnOrderPlayers", []) or []), key=lambda p: A._gp(p, "PlayerNumber", 0)) if gs else []
        if len(ps) < 4:
            return
        A.disarm()
        gi = unreal.GameplayStatics.get_game_instance(w)
        for name, seats, want in CASES:
            for p, (pt, go, pos, co) in zip(ps, seats):
                for k in ("ConveniencePoints", "DevelopmentPoints", "KnowledgePoints", "MinigameBonusPoints", "RankBonusPoints", "CoinBonusPoints"):
                    A._set(p, k, "0")
                A._set(p, "SafetyPoints", str(pt))
                A._set(p, "HasGoaled", "true" if go else "false")
                A._set(p, "GoalOrder", str(go or 0))
                A._set(p, "BoardPosition", str(pos))
                A._set(p, "Coins", str(co))
            gs.call_method("SaveResultsToGameInstance")
            data = gi.get_editor_property("ResultData")
            got = []
            for s in data:
                t = s.export_text()
                d = {}
                for part in t.strip("()").split(","):
                    if "=" in part:
                        k, v = part.split("=", 1)
                        d[k.split("_")[0]] = v
                got.append((int(d.get("PlayerNumber", 0)), int(d.get("Rank", 0))))
            ok = sorted(got) == [(i + 1, r) for i, r in enumerate(want)]
            T["rows"].append((name, "OK" if ok else "NG", "place(seat,rank)", got))
            T["data"].append((name, "(" + ",".join(s.export_text() for s in data) + ")"))
        T["phase"], T["i"], T["next"] = "open", 0, now + 0.5
    elif T["phase"] == "open":
        if T["i"] >= len(T["data"]):
            T["on"] = False
            T["rows"].append("done")
            return
        gi = unreal.GameplayStatics.get_game_instance(w)
        A._set(gi, "ResultData", T["data"][T["i"]][1])
        unreal.GameplayStatics.open_level(w, "L_Result")
        T["phase"], T["next"] = "shot", now + 5.5
    elif T["phase"] == "shot":
        if not n.endswith("L_Result"):
            return
        T["before"] = set(glob.glob(U.SHOTS + "*.png"))
        unreal.SystemLibrary.execute_console_command(w, "Shot showui")
        T["phase"], T["next"] = "file", now + 1.2
    elif T["phase"] == "file":
        f = [x for x in glob.glob(U.SHOTS + "*.png") if x not in T["before"]]
        d = U.SAVED + "UIShots/tie/"
        os.makedirs(d, exist_ok=True)
        if f:
            shutil.move(f[0], d + T["data"][T["i"]][0] + ".png")
        T["i"] += 1
        T["phase"], T["next"] = "open", now + 0.2


def start(w=1600, h=900):
    import vibeue
    U._set_size(w, h)
    unreal.PerformanceService.set_background_throttling(False)
    vibeue.exec_tool("EditorToolset.EditorAppToolset", "StartPIE", {"options": {"playMode": "PlayMode_InEditorFloating"}})
    A.arm("seven", 0, True, 1.0, 1.0)
    A.AP["log0"] = A._log_size()
    T.clear()
    T.update(on=True, phase="board", next=time.time() + 8, rows=[], data=[], i=0)


def status():
    return T.get("rows"), T.get("phase"), T.get("i")


_H = unreal.register_slate_post_tick_callback(_tick)
