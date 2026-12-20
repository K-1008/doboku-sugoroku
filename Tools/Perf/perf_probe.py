"""Frame-cost probe for PIE (2026-09-26).

Runs a list of conditions one after another from a Slate post-tick callback (so the editor keeps ticking
between them; never wait inside one execute_python_code call). For each condition it applies the "on"
commands, lets the frame settle, averages game / render / GPU / frame ms over N frames, then reverts.

    import sys; sys.path.append(r"C:/UnrealEngineProject/Doboroku_dev/doboroku_dev/Tools/Perf")
    import perf_probe as P
    P.run(P.RENDER_CONDITIONS)   # call 1
    P.report()                   # a later call, once P.done() is True (about 2-3 s per condition)

A condition is (name, on, off). on/off are lists of console command strings or Python callables.
"""
import json
import unreal

STATE = {"done": True, "results": []}


def world():
    return unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()


def cmd(c):
    w = world()
    unreal.SystemLibrary.execute_console_command(w, c, unreal.GameplayStatics.get_player_controller(w, 0))


def _apply(items):
    for it in items:
        if callable(it):
            it()
        else:
            cmd(it)


# ---- game-thread helpers ------------------------------------------------------------------------------

def _actors(cls_names):
    return [a for a in unreal.GameplayStatics.get_all_actors_of_class(world(), unreal.Actor)
            if a.get_class().get_name() in cls_names]


def set_tick(cls_names, enabled):
    def f():
        for a in _actors(cls_names):
            a.set_actor_tick_enabled(enabled)
            for c in a.get_components_by_class(unreal.ActorComponent):
                c.set_component_tick_enabled(enabled)
    return f


NPC = ["DoborokuResidentNPC"]
TRAFFIC = ["DoborokuAmbientTraffic", "DoborokuTrafficCar"]
SHOWS = ["DoborokuBuiltSwitch", "DoborokuBridge", "DoborokuRainDisaster", "DoborokuQuakeBuildings",
         "DoborokuInspectionShow", "DoborokuFacilityBubble"]

FOCUS_CONDITIONS = [   # the items the 2026-09-29 reduction targets (before / after comparison)
    ("no dynamic shadows", ["ShowFlag.DynamicShadows 0"], ["ShowFlag.DynamicShadows 2"]),
    ("no static meshes", ["ShowFlag.StaticMeshes 0"], ["ShowFlag.StaticMeshes 2"]),
    ("no skeletal meshes", ["ShowFlag.SkeletalMeshes 0"], ["ShowFlag.SkeletalMeshes 2"]),
    ("no NPC tick", [set_tick(NPC, False)], [set_tick(NPC, True)]),
    ("no traffic tick", [set_tick(TRAFFIC, False)], [set_tick(TRAFFIC, True)]),
]

# ---- A/B inside one PIE session: temporarily put back the pre-2026-09-29 behaviour -----------------------
# (separate PIE sessions differ by +-0.5 ms on their own, so savings are measured as "old behaviour" - "baseline")

def _pie_by_name():
    return {a.get_name(): a for a in unreal.GameplayStatics.get_all_actors_of_class(world(), unreal.Actor)}


def old_shadows(on):
    """shadow_trim.py turned these off; switch them back on (on=True) / off again on the live PIE components"""
    def f():
        import os
        rec = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "shadow_trim_backup.json"),
                             encoding="utf-8"))
        acts = _pie_by_name()
        for r in rec:
            a = acts.get(r["actor"].split(".")[-1])
            if not a:
                continue
            for c in a.get_components_by_class(unreal.StaticMeshComponent):
                if c.get_name() == r["component"]:
                    c.set_cast_shadow(on)
    return f


def old_npc_anim(on):
    def f():
        for a in _actors(NPC):
            b = a.get_editor_property("body")
            unreal.DoborokuDebugLibrary.set_property_by_name(b, "VisibilityBasedAnimTickOption",
                                                            "AlwaysTickPose" if on else "OnlyTickPoseWhenRendered")
            unreal.DoborokuDebugLibrary.set_property_by_name(b, "bUseScreenRenderStateForUpdate", "false" if on else "true")
            if on:
                a.set_actor_tick_interval(0.0)
    return f


def old_traffic(on):
    def f():
        for a in _actors(["DoborokuAmbientTraffic"]):
            unreal.DoborokuDebugLibrary.set_property_by_name(a, "OffscreenMoveInterval", "0" if on else "0.1")
    return f


AB_CONDITIONS = [
    ("OLD shadows", [old_shadows(True)], [old_shadows(False)]),
    ("OLD NPC anim", [old_npc_anim(True)], [old_npc_anim(False)]),
    ("OLD traffic move", [old_traffic(True)], [old_traffic(False)]),
]

RENDER_CONDITIONS = [
    ("baseline", [], []),
    ("no dynamic shadows", ["ShowFlag.DynamicShadows 0"], ["ShowFlag.DynamicShadows 2"]),
    ("no static meshes", ["ShowFlag.StaticMeshes 0"], ["ShowFlag.StaticMeshes 2"]),
    ("no instanced SM", ["ShowFlag.InstancedStaticMeshes 0"], ["ShowFlag.InstancedStaticMeshes 2"]),
    ("no foliage", ["ShowFlag.InstancedFoliage 0"], ["ShowFlag.InstancedFoliage 2"]),
    ("no landscape", ["ShowFlag.Landscape 0"], ["ShowFlag.Landscape 2"]),
    ("no skeletal meshes", ["ShowFlag.SkeletalMeshes 0"], ["ShowFlag.SkeletalMeshes 2"]),
    ("no translucency", ["ShowFlag.Translucency 0"], ["ShowFlag.Translucency 2"]),
    ("no clouds", ["ShowFlag.Cloud 0"], ["ShowFlag.Cloud 2"]),
    ("no Lumen GI/refl", ["r.DynamicGlobalIlluminationMethod 0", "r.ReflectionMethod 0"],
     ["r.DynamicGlobalIlluminationMethod 1", "r.ReflectionMethod 1"]),
    ("no NPC tick", [set_tick(NPC, False)], [set_tick(NPC, True)]),
    ("no traffic tick", [set_tick(TRAFFIC, False)], [set_tick(TRAFFIC, True)]),
    ("no show-actor tick", [set_tick(SHOWS, False)], [set_tick(SHOWS, True)]),
    ("baseline (end)", [], []),
]


# ---- runner ------------------------------------------------------------------------------------------

def run(conditions, settle=45, frames=90, interleave=True):
    """interleave: measure a fresh baseline right before every condition, so report() can show deltas that
    survive slow drift (the PIE game thread drifted 7.8 -> 12 ms over one title-screen run)"""
    stop()
    if interleave:
        seq = []
        for c in conditions:
            if c[0].startswith("baseline"):
                continue
            seq += [("baseline", [], []), c]
        seq.append(("baseline", [], []))
        conditions = seq
    _clear_marker()
    STATE.update(conds=conditions, i=0, phase="apply", n=0, acc=None, results=[], settle=settle,
                 frames=frames, done=False)
    STATE["h"] = unreal.register_slate_post_tick_callback(_tick)
    return "running %d conditions" % len(conditions)


def stop():
    h = STATE.pop("h", None)
    if h is not None:
        unreal.unregister_slate_post_tick_callback(h)


def done():
    return STATE.get("done", True)


def _tick(dt):
    s = STATE
    if s["done"]:
        return
    try:
        if world() is None:          # PIE stopped
            s["done"] = True
            stop()
            return
        name, on, off = s["conds"][s["i"]]
        if s["phase"] == "apply":
            _apply(on)
            s.update(phase="settle", n=0, acc=[0.0] * 5)
        elif s["phase"] == "settle":
            s["n"] += 1
            if s["n"] >= s["settle"]:
                s.update(phase="record", n=0)
        elif s["phase"] == "record":
            ft = json.loads(unreal.PerformanceService.frame_timing(60))
            a = s["acc"]
            for k, key in enumerate(["game_thread_ms", "render_thread_ms", "gpu_ms", "rhi_thread_ms"]):
                a[k] += float(ft.get(key, 0.0))
            a[4] += dt * 1000.0
            s["n"] += 1
            if s["n"] >= s["frames"]:
                n = float(s["n"])
                s["results"].append((name, [round(v / n, 2) for v in a]))
                _apply(off)
                s["i"] += 1
                s["phase"] = "apply"
                if s["i"] >= len(s["conds"]):
                    s["done"] = True
                    stop()
                    _write_marker()
    except Exception as e:  # never leave a broken callback registered
        s["results"].append(("ERROR " + str(e), [0] * 5))
        s["done"] = True
        stop()


MARKER = unreal.Paths.project_saved_dir() + "Perf/probe_done.txt"


def _write_marker():
    """lets the host wait with `until [ -f Saved/Perf/probe_done.txt ]` instead of polling MCP"""
    import os
    os.makedirs(os.path.dirname(MARKER), exist_ok=True)
    with open(MARKER, "w", encoding="utf-8") as f:
        f.write(report())


def _clear_marker():
    import os
    if os.path.exists(MARKER):
        os.remove(MARKER)


def report():
    """absolute ms for each condition, and (when interleaved) the change against the mean of the baselines
    measured right before and after it: negative = that item costs this much"""
    res = STATE.get("results", [])
    lines = ["%-22s %6s %6s %6s %6s | %6s %6s %6s" % ("condition", "game", "render", "gpu", "frame",
                                                       "dGame", "dRend", "dGPU")]
    base = [v for n, v in res if n == "baseline"]
    if base:
        avg = [sum(v[k] for v in base) / len(base) for k in range(5)]
        lines.append("%-22s %6.2f %6.2f %6.2f %6.2f |  (mean of %d)" % ("baseline", avg[0], avg[1], avg[2],
                                                                        avg[4], len(base)))
    for i, (name, v) in enumerate(res):
        if name == "baseline":
            continue
        nb = [res[j][1] for j in (i - 1, i + 1) if 0 <= j < len(res) and res[j][0] == "baseline"]
        if nb:
            b = [sum(x[k] for x in nb) / len(nb) for k in range(5)]
            d = "%6.2f %6.2f %6.2f" % (v[0] - b[0], v[1] - b[1], v[2] - b[2])
        else:
            d = ""
        lines.append("%-22s %6.2f %6.2f %6.2f %6.2f | %s" % (name, v[0], v[1], v[2], v[4], d))
    return "\n".join(lines)
