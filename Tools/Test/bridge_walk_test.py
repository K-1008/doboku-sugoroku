"""PIE: the bridge is built (and reinforced), piece 1 walks cell 6 -> 7, pictures of the middle (2026-12-23).
   import bridge_walk_test as B; B.go()   ... B.S  -> stage, files"""
import unreal, glob
import bridge_detour_test as T, pie_helpers as H
DBG = unreal.DoborokuDebugLibrary; GP = unreal.GameplayStatics
SH = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_saved_dir()) + "Screenshots/WindowsEditor/*.png"
S = {}


def go(reinforce=True, dil=1.0):
    S.update(st="start", t=0.0, log=[], files=[], had=set(glob.glob(SH)), rf=reinforce, k=0, h=None)
    T.setup()
    for p in H.players(): DBG.set_property_by_name(p, "IsCPUPlayer", "false")
    S["h"] = unreal.register_slate_post_tick_callback(_tick)


def _end(e=None):
    unreal.unregister_slate_post_tick_callback(S["h"]); S["st"] = "end"; S["err"] = e
    S["files"] = sorted(set(glob.glob(SH)) - S["had"])


def _tick(dt):
    try:
        S["t"] += dt; gs = H.gs(); br = H.by_label("Facility_Bridge"); st = S["st"]
        if st == "start":
            if S["t"] > 3: H.confirm_explanation(); S["st"] = "wait0"
        elif st == "wait0":
            if gs.get_editor_property("bGameStartExplanationActive"): H.confirm_explanation()
            elif not gs.call_method("IsTurnInputBlocked"): T.build(); S["st"] = "building"
        elif st == "building":
            if "NORMAL" in str(br.get_editor_property("shown_state")) and not gs.call_method("IsTurnInputBlocked"): S.update(st="walk", k=1); _walk()
        elif st == "walk":
            p = T.piece1(); l = p.get_actor_location(); off = (l.x - T.C6.x) * T.NX + (l.y - T.C6.y) * T.NY
            S["log"].append((S["k"], round(l.x), round(off), round(l.z)))
            for i, x in enumerate((8600, 4200, 1200)):
                if l.x < x and S["shots"] == i:
                    S["shots"] += 1; unreal.SystemLibrary.execute_console_command(H.world(), "Shot showui")
            if not p.get_editor_property("bIsMoving") and len(S["log"]) > 40 and l.x < 0:
                S["t2"] = S["t"]; S["st"] = "after"
        elif st == "after" and S["t"] > S["t2"] + 2:
            if S["k"] == 1 and S["rf"]:
                p = H.players()[0]; p.set_editor_property("Coins", 30)
                S["log"].append(("reinforce", str(gs.call_method("BuildDisasterPrevention", (p, 0, "BridgeSeismicReinforcement"))))); S["st"] = "rf"
            else: _end()
        elif st == "rf":
            if "REINFORCED" in str(br.get_editor_property("shown_state")) and not gs.call_method("IsTurnInputBlocked"): S.update(st="walk", k=2); _walk()
        if S["t"] > 150: _end("timeout " + st)
    except Exception as e:
        _end(repr(e))


def _walk():
    S["shots"] = 0
    w = H.world(); p1 = T.piece1()
    DBG.set_property_by_name(p1, "CurrentCellIndex", "6"); p1.set_actor_location(T.C6, False, True)
    p1.call_method("MoveToCellIndex", args=(7,))
