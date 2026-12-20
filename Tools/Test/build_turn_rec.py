"""Per-frame recorder: does a CPU start rolling while a construction show runs? (2026-09-29)

PIE after pie_helpers.start_game() + >= 2 s:
    import build_turn_rec as R
    R.start()      # registers a slate post-tick callback
    R.rows()       # changed-state rows
    R.bad()        # frames where the dice started while a map show / score popup held the turn
    R.stop()
"""
import unreal
import pie_helpers as H

_h = None
_rows = []
_last = None
_bad = []
FLAGS = ["bDiceStopPending", "bConstructionEventBlocking", "bConstructionChoicePending", "bConstructionWidgetOpen",
         "bBridgeEventBlocking", "bQuakeEventBlocking", "bRainEventBlocking", "bScorePopupBlocking",
         "bCPUActionResultPending", "bTileExplanationPending", "bCellScreenConfirmPending", "bPieceMoveStartPending"]


def _num(p):
    return p.get_editor_property("PlayerNumber") if p else None


def _tick(dt):
    global _last
    try:
        w = H.world()
        if not w:
            return
        gs = H.gs()
        if not gs:
            return
        t = round(unreal.GameplayStatics.get_real_time_seconds(w), 2)
        s = [_num(gs.get_editor_property("DisplayedTurnPlayer")), _num(gs.call_method("GetCurrentPlayer")),
             bool(gs.call_method("IsTurnInputBlocked"))]
        s += [bool(gs.get_editor_property(f)) for f in FLAGS]
        moving = tuple(sorted(_num(p.get_editor_property("OwningPlayer")) or 0 for p in
                              unreal.GameplayStatics.get_all_actors_of_class(w, unreal.load_class(None, "/Game/Doboroku/Blueprints/Core/BP_PlayerPiece.BP_PlayerPiece_C"))
                              if p.get_editor_property("bIsMoving")))
        s.append(moving)
        if _last is not None and s != _last:
            _rows.append((t, s))
            # dice started (0 -> 1) while something that should hold the turn was up in the previous frame
            if s[3] and not _last[3]:
                held = [FLAGS[i] for i in range(1, len(FLAGS)) if _last[3 + i]]
                if held or _last[2]:
                    _bad.append((t, "dice started while", held, "prev blocked", _last[2]))
        _last = s
    except Exception as e:
        _rows.append(("err", str(e)))


def start():
    global _h, _rows, _last, _bad
    stop()
    _rows, _last, _bad = [], None, []
    _h = unreal.register_slate_post_tick_callback(_tick)
    return "rec"


def stop():
    global _h
    if _h:
        unreal.unregister_slate_post_tick_callback(_h)
        _h = None


def rows(n=60):
    head = "t disp cur blk " + " ".join(f[1:9] for f in FLAGS) + " moving"
    out = [head]
    for t, s in _rows[-n:]:
        if t == "err":
            out.append("ERR " + s)
            continue
        out.append("%s %s %s %d %s %s" % (t, s[0], s[1], s[2], " ".join(str(int(x)) for x in s[3:-1]), s[-1]))
    return "\n".join(out)


def bad():
    return _bad
