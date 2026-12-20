"""Race affinity badge table (2026-09-27, MinigameUI spec 01 3.1). Run in the editor (PIE stopped).

    import race_affinity as R; R.apply()
Reads SpeedMul_<surface> from the CDOs of the 4 machines, and writes into WBP_RaceHUD's defaults:
    SurfaceNames = (Asphalt, Gravel, Mud, Snow), SurfaceBest[i] = fastest value on that surface, SurfaceWorst[i] = slowest.
WBP_RaceHUD.UpdateCorner shows Good when the vehicle's CurrentSpeedMul >= best - 0.001, Bad when <= worst + 0.001, else
Normal. Re-run after changing any SpeedMul_* value. Refuses (returns the table) if a surface has a tie at the top or
the bottom, because the spec asks for exactly one fastest / slowest machine.
"""
import unreal

MACHINES = ("BP_DumpTruck", "BP_RoadRoller", "BP_Bulldozer", "BP_WheelLoader")
SURF = ("Asphalt", "Gravel", "Mud", "Snow")
HUD = "/Game/UI/WBP_RaceHUD"


def table():
    t = {}
    for m in MACHINES:
        cdo = unreal.get_default_object(unreal.EditorAssetLibrary.load_blueprint_class("/Game/Blueprints/" + m))
        t[m] = {s: float(cdo.get_editor_property("SpeedMul_" + s)) for s in SURF}
    return t


def apply():
    t = table()
    best, worst, ties = [], [], []
    for s in SURF:
        vals = sorted(t[m][s] for m in MACHINES)
        if abs(vals[-1] - vals[-2]) < 1e-6 or abs(vals[0] - vals[1]) < 1e-6:
            ties.append(s)
        best.append(vals[-1])
        worst.append(vals[0])
    if ties:
        return {"ties": ties, "table": t}
    BS = unreal.BlueprintService
    BS.set_variable_default_value(HUD, "SurfaceNames", "(" + ",".join('"%s"' % s for s in SURF) + ")")
    BS.set_variable_default_value(HUD, "SurfaceBest", "(" + ",".join("%.6f" % v for v in best) + ")")
    BS.set_variable_default_value(HUD, "SurfaceWorst", "(" + ",".join("%.6f" % v for v in worst) + ")")
    bp = unreal.EditorAssetLibrary.load_asset(HUD)
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    unreal.EditorAssetLibrary.save_asset(HUD, False)
    return {"best": dict(zip(SURF, best)), "worst": dict(zip(SURF, worst)), "table": t}
