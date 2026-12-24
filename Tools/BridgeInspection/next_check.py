"""PIE check for the "next bridge" version (/Game/MiniGames/BridgeInspection/Next/), from bi_pie_check.py.

    import next_check as C
    C.setup_window(); C.start()          # separate calls: PIE begins on a later frame
    C.state(); C.press("SpaceBar")
    C.fast_cpu()                         # live PIE values only, nothing is saved
    C.record(mash=True, stop_at=None)    # per-frame recorder; stop_at="mid"/"closed"/"open" pauses the game there
    C.report(); C.stop()
Values are written to the PIE instances only. Works on the stock level too (gs() finds either class).
"""
import json
import math

import unreal

DBG = unreal.DoborokuDebugLibrary
GP = unreal.GameplayStatics


def world():
    return unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()


def _find(names):
    for a in GP.get_all_actors_of_class(world(), unreal.Actor):
        if a.get_class().get_name() in names:
            return a
    return None


def gs():
    return _find(("BP_GS_BridgeInspection_Next_C", "BP_GS_BridgeInspection_C"))


def gm():
    return _find(("BP_GM_BridgeInspection_Next_C", "BP_GM_BridgeInspection_C"))


def put(name, value):
    return DBG.set_property_by_name(gs(), name, value)


def setup_window():
    d = unreal.find_object(None, "/Script/UnrealEd.Default__LevelEditorPlaySettings")
    r = [DBG.set_property_by_name(d, "NewWindowWidth", "1920"), DBG.set_property_by_name(d, "NewWindowHeight", "1080"),
         DBG.set_property_by_name(d, "CenterNewWindow", "true")]
    unreal.PerformanceService.set_background_throttling(False)
    return r


def start():
    import vibeue
    return vibeue.exec_tool("EditorToolset.EditorAppToolset", "StartPIE", {"options": {"playMode": "PlayMode_InEditorFloating"}})


def stop():
    import vibeue
    global _h
    if _h is not None:
        unreal.unregister_slate_post_tick_callback(_h)
        _h = None
    return vibeue.exec_tool("EditorToolset.EditorAppToolset", "StopPIE")


def press(key):
    return unreal.InputService.inject_key(key)


KEYS = ("bIntroActive", "bCountdownActive", "bGameActive", "RemainingTime", "RemainingDefects", "TotalDefects", "bAllFound", "bTimeUp",
        "HumanPlayerCount", "bResultsFinalized", "LayoutIndex", "bBridgeSwitching", "BridgeCount", "SwitchTimer")


def state():
    g, out = gs(), {}
    for k in KEYS:
        try:
            v = g.get_editor_property(k)
            out[k] = round(v, 2) if isinstance(v, float) else v
        except Exception:  # noqa
            out[k] = "-"
    out["class"] = g.get_class().get_name()
    out["scores"] = list(g.get_editor_property("PlayerScores"))
    out["ranks"] = list(g.get_editor_property("FinalRanks"))
    return out


def fast_cpu(speed=3500, think=0.05):
    return [put("CPUSpeed", str(speed)), put("CPUThinkMin", str(think)), put("CPUThinkMax", str(think * 2)), put("CPUMissRate", "0.0"),
            put("CPUThink", "(0.0,0.0,0.0,0.0)")]


def layout():
    """what is on the bridge now: counts per type, material check, points, shown boards, closest pair"""
    g = gs()
    t, c = list(g.get_editor_property("DefType")), list(g.get_editor_property("DefCand"))
    mat, pts = g.get_editor_property("CandMat"), g.get_editor_property("TypePoints")
    ps = [(p.x, p.y) for p in g.get_editor_property("DefPos")]
    acts = list(g.get_editor_property("DefActors"))
    try:
        a = g.get_editor_property("ArtIndex")
    except Exception:  # noqa
        a = None
    return dict(art=a, n=len(t), types=[t.count(i) for i in range(4)], points=sum(pts[i] for i in t),
                wrong_side=sum(1 for i, k in zip(t, c) if (mat[k] == 1) != (i == 2)),
                shown=sum(1 for a in acts if not a.get_editor_property("hidden")), boards=len(acts), index=g.get_editor_property("LayoutIndex"),
                min_dist=round(min(math.dist(a, b) for i, a in enumerate(ps) for b in ps[:i])) if len(ps) > 1 else 0,
                found=sum(1 for f in g.get_editor_property("DefFoundBy") if f >= 0))


_h = None
_r = {}


def record(mash=False, stop_at=None, human=None):
    """mash: during a switch, player 0 presses every frame (TryInspect(0) and SpaceBar).
    human: this player index takes one unfound defect every human seconds (index, seconds)."""
    global _h, _r
    if _h is not None:
        unreal.unregister_slate_post_tick_callback(_h)
    _r = {"events": [], "bridges": [], "sw": [], "err": [], "frames": 0, "score_drop": 0, "score_in_switch": 0, "stun_in_switch": 0,
          "time_moved_in_switch": 0.0, "end_text_flags": 0, "max_dt": 0.0}
    st = {"sw": False, "n": None, "scores": None, "rt": None, "t": 0.0, "last": None}

    def cb(dt):
        try:
            if world() is None:
                return
            g = gs()
            if g is None:
                return
            now = GP.get_time_seconds(world())
            p = g.get_editor_property
            sw, sc, rt = p("bBridgeSwitching"), list(p("PlayerScores")), p("RemainingTime")
            _r["frames"] += 1
            if st["last"] is not None and sw:
                _r["max_dt"] = max(_r["max_dt"], round(now - st["last"], 3))
            st["last"] = now
            if p("bGameActive") and p("BridgeCount") != st["n"] and len(p("DefType")):
                st["n"] = p("BridgeCount")
                _r["bridges"].append(dict(t=round(now, 2), left=round(rt, 2), scores=sc, timer=round(p("SwitchTimer"), 2), **layout()))
            if sw and not st["sw"]:
                st.update(scores=sc, rt=rt)
                _r["events"].append(("switch", round(now, 2), round(rt, 2), sc))
            if sw and st["sw"]:
                _r["score_in_switch"] += int(sc != st["scores"])
                _r["time_moved_in_switch"] = max(_r["time_moved_in_switch"], abs(rt - st["rt"]))
                _r["stun_in_switch"] += int(max(p("MagStun")) > 0 and p("bBridgeSwapped"))
                _r["end_text_flags"] += int(p("bAllFound") or p("bTimeUp"))
            if not sw and st["sw"]:
                _r["events"].append(("resume", round(now, 2), round(rt, 2), sc, "stun", [round(x, 2) for x in p("MagStun")],
                                     "target", list(p("CPUTarget")), "last", list(p("LastFind"))))
            if sw and mash:
                g.call_method("TryInspect", (0,))
                press("SpaceBar")
            if sw and stop_at:
                e = p("SwitchTime") - p("SwitchTimer")
                if e >= {"mid": 0.2, "closed": 0.72, "open": 1.25}[stop_at]:
                    GP.set_game_paused(world(), True)
                    _r["events"].append(("paused", stop_at, round(e, 3)))
                    unreal.unregister_slate_post_tick_callback(_h)
                    return
            if human and p("bGameActive") and not sw and now - st["t"] > human[1]:
                st["t"] = now
                fb = list(p("DefFoundBy"))
                j = next((i for i, f in enumerate(fb) if f < 0), None)
                if j is not None:
                    aim(j, human[0])
                    g.call_method("TryInspect", (human[0],))
            st["sw"] = sw
            if (p("bTimeUp") or p("bAllFound")) and p("bResultsFinalized"):
                _r["events"].append(("end", round(now, 2), round(rt, 2), "timeup", p("bTimeUp"), "all", p("bAllFound"), sc,
                                     list(p("FinalRanks")), "bridge", p("BridgeCount"), "found", layout()["found"]))
                unreal.unregister_slate_post_tick_callback(_h)
        except Exception as e:  # noqa
            if len(_r["err"]) < 3:
                _r["err"].append(str(e)[:200])

    _h = unreal.register_slate_post_tick_callback(cb)
    return True


def report():
    return json.dumps(_r, ensure_ascii=False)


def aim(k, player=0, dx=0.0, dy=0.0):
    """put a magnifier on defect k (+ offset)"""
    g = gs()
    pos = [(p.x, p.y) for p in g.get_editor_property("MagPos")]
    d = g.get_editor_property("DefPos")[k]
    pos[player] = (d.x + dx, d.y + dy)
    return put("MagPos", "(%s)" % ",".join("(X=%.1f,Y=%.1f)" % q for q in pos)), pos[player]


# ---- three pictures (2026-12-23, next_art.py)
def art(i, layout_too=True):
    """live only: show picture i (0 day, 1 evening, 2 night) with a new draw"""
    g = gs()
    put("ArtIndex", str(i))
    g.call_method("ApplyArt")
    if layout_too:
        g.call_method("LayoutFromTable")
    return layout(), [round(p.x) for p in g.get_editor_property("DefPos")]


def hold_cpu():
    """live only: the CPU magnifiers stay where they are put"""
    return [put("CPUSpeed", "0.0"), put("CPUThinkMin", "9999"), put("CPUThinkMax", "9999"), put("CPUThink", "(9999.0,9999.0,9999.0,9999.0)")]


def stay():
    """live only: do not travel to the board after the result"""
    return DBG.set_property_by_name(gm(), "bReturnToBoard", "false")


def put_mags(pts):
    return put("MagPos", "(%s)" % ",".join("(X=%.1f,Y=%.1f)" % q for q in pts))


def show4(kinds=(2, 0, 3, 1)):
    """magnifiers 1..4 on the first unfound defect of these types (night has one spalling)"""
    g = gs()
    t, ps = list(g.get_editor_property("DefType")), list(g.get_editor_property("DefPos"))
    return put_mags([(ps[t.index(k)].x, ps[t.index(k)].y) for k in kinds])



def places():
    """[(x, y, size, type, found)] of the defects shown now"""
    g = gs()
    sz = g.get_editor_property("CandSize")
    return [(round(p.x), round(p.y), round(sz[c]), t, f) for p, c, t, f in zip(*[list(g.get_editor_property(k)) for k in (
        "DefPos", "DefCand", "DefType", "DefFoundBy")])]


def tour(games, sec=0.45):
    """plays the level len(games) times in one PIE session (open_level after each result). games: humans per game, 1 or 4.
    1 = fast CPUs, 4 = the four humans take one defect every sec seconds in turn. Results: tour_out (list of games)."""
    global _h, tour_out
    if _h is not None:
        unreal.unregister_slate_post_tick_callback(_h)
    tour_out = []
    st = {"k": -1, "ph": "wait", "t": 0.0, "n": None, "turn": 0, "real": 0.0}

    def cb(dt):
        global _h
        try:
            st["real"] += dt
            g = gs() if world() else None
            if g is None:
                return
            p = g.get_editor_property
            if st["ph"] == "wait" and p("bIntroActive") and st["real"] > 1.0:
                st["k"] += 1
                stay()
                put("HumanPlayerCount", str(games[st["k"]]))
                tour_out.append({"humans": games[st["k"]], "start_art": p("ArtIndex"), "bridges": []})
                press("SpaceBar")
                st.update(ph="count", n=None, t=0.0)
            elif st["ph"] == "count" and p("bGameActive"):
                if games[st["k"]] == 1:
                    fast_cpu()
                st["ph"] = "play"
            elif st["ph"] == "play":
                if p("bResultsFinalized"):
                    tour_out[-1].update(left=round(p("RemainingTime"), 2), timeup=p("bTimeUp"), all=p("bAllFound"),
                                        scores=list(p("PlayerScores")), ranks=list(p("FinalRanks")))
                    st.update(ph="result", real=0.0)
                    return
                if p("bGameActive") and not p("bBridgeSwitching") and p("BridgeCount") != st["n"]:
                    st["n"] = p("BridgeCount")
                    l = layout()
                    tour_out[-1]["bridges"].append([l[k] for k in ("art", "n", "types", "points", "wrong_side", "shown", "min_dist")])
                st["t"] += dt
                if games[st["k"]] == 4 and p("bGameActive") and not p("bBridgeSwitching") and st["t"] > sec:
                    j = next((i for i, f in enumerate(p("DefFoundBy")) if f < 0), None)
                    if j is not None:
                        st["t"] = 0.0
                        aim(j, st["turn"] % 4)
                        g.call_method("TryInspect", (st["turn"] % 4,))
                        st["turn"] += 1
            elif st["ph"] == "result" and st["real"] > 2.5:
                if st["k"] + 1 >= len(games):
                    unreal.unregister_slate_post_tick_callback(_h)
                    _h = None
                    tour_out.append("DONE")
                    return
                GP.open_level(world(), world().get_path_name().split(".")[0].replace("UEDPIE_0_", ""))
                st.update(ph="wait", real=0.0)
        except Exception as e:  # noqa
            if len(tour_out) < 60:
                tour_out.append("ERR " + str(e)[:200])

    _h = unreal.register_slate_post_tick_callback(cb)


tour_out = []
