"""Place / update BP_RaceCourse actors (2026-09-27, RaceCourse phase 3B).

    import course_place as P
    P.place_all()            # one BP_RaceCourse per course (actor at (0, C, 0), tag = surface), straight centre line
    P.make_s("Mud")          # S centre line + wall lines (s_design.py shape), builds the spline meshes
The S shape is the same formula as Tools/Race/s_design.py (duplicated here: UE Python has no numpy). Spline points are in actor-local space; the centre line has points at
uniform X spacing so GetCenterAtX can turn X into an input key without searching.
"""
import math
import os
import sys

import unreal

X0, X1, SHIFT = 2000.0, 10500.0, 5000.0        # S section and lateral shift (same as s_design.py)


def centre_y(x):
    t = min(max((x - X0) / (X1 - X0), 0.0), 1.0)
    return SHIFT / 2 * (1 - math.cos(math.pi * t))


def slope(x):
    if x <= X0 or x >= X1:
        return 0.0
    return SHIFT / 2 * math.pi / (X1 - X0) * math.sin(math.pi * (x - X0) / (X1 - X0))


def offset_pt(d, x):
    m = slope(x)
    k = math.sqrt(1 + m * m)
    return (x - d * m / k, centre_y(x) + d / k)

CENTRES = {"Asphalt": 0.0, "Snow": 7000.0, "Mud": 14000.0, "Gravel": 26000.0}
XS, XE = -1600.0, 13500.0
STEP = 302.0                  # 15100 / 50 -> 51 points
WALL = 2425.0                 # wall centre line (inner face 2400, 50 thick)
BP = "/Game/Blueprints/BP_RaceCourse"
EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
LOCAL = unreal.SplineCoordinateSpace.LOCAL


def course(surf):
    for a in EAS.get_all_level_actors():
        if a.get_actor_label() == "RaceCourse_" + surf:
            return a
    return None


def _spline(actor, name):
    for c in actor.get_components_by_class(unreal.SplineComponent):
        if c.get_name() == name:
            return c
    raise RuntimeError("no spline " + name)


def _set_points(comp, pts, tans):
    comp.modify()
    comp.set_editor_property("spline_has_been_edited", True)     # keep the instance points when the construction script re-runs
    comp.clear_spline_points(False)
    for p in pts:
        comp.add_spline_point(unreal.Vector(p[0], p[1], 0.0), LOCAL, False)
    for i, t in enumerate(tans):
        comp.set_tangents_at_spline_point(i, unreal.Vector(t[0], t[1], 0.0), unreal.Vector(t[0], t[1], 0.0), LOCAL, False)
    comp.update_spline()


def straight_points():
    return [(XS, 0.0), (XE, 0.0)], [(XE - XS, 0.0), (XE - XS, 0.0)]


def s_points():
    xs = [XS + STEP * i for i in range(int(round((XE - XS) / STEP)) + 1)]
    pts = [(x, centre_y(x)) for x in xs]
    tans = [(STEP, STEP * slope(x)) for x in xs]
    return pts, tans


def wall_points(d):
    """offset curve at perpendicular distance d, sampled at the centre line's x; tangent = d(point)/d(key)"""
    xs = [XS + STEP * i for i in range(int(round((XE - XS) / STEP)) + 1)]
    pts, tans = [], []
    for x in xs:
        p = offset_pt(d, x)
        a, b = offset_pt(d, x - 1.0), offset_pt(d, x + 1.0)
        pts.append(p)
        tans.append(((b[0] - a[0]) / 2 * STEP, (b[1] - a[1]) / 2 * STEP))
    return pts, tans


def place_all():
    cls = unreal.EditorAssetLibrary.load_blueprint_class(BP)
    made = []
    for surf, c in CENTRES.items():
        a = course(surf)
        if a is None:
            a = EAS.spawn_actor_from_class(cls, unreal.Vector(0, c, 0), unreal.Rotator(pitch=0, yaw=0, roll=0))
            a.set_actor_label("RaceCourse_" + surf)
            a.set_folder_path("RaceCourse")
            made.append(surf)
        a.modify()
        a.tags = [unreal.Name(surf)]
        pts, tans = straight_points()
        _set_points(_spline(a, "CenterLine"), pts, tans)
    unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
    return made


def make_s(surf, road_material):
    a = course(surf)
    a.modify()
    a.set_editor_property("RoadMaterial", road_material)      # property edits re-run the construction script,
    a.set_editor_property("bBuildMeshes", True)               # so set them BEFORE writing the spline points
    pts, tans = s_points()
    _set_points(_spline(a, "CenterLine"), pts, tans)
    for name, d in (("WallL", +WALL), ("WallR", -WALL)):
        p, t = wall_points(d)
        _set_points(_spline(a, name), p, t)
    a.set_editor_property("BuildVersion", a.get_editor_property("BuildVersion") + 1)   # re-runs the construction script
    # the first re-run resets the wall splines to the BP default (2 points) on a freshly edited actor; write them again
    # and re-run once more (seen on both Mud and Gravel)
    if _spline(a, "WallL").get_number_of_spline_points() != len(pts):
        for name, d in (("WallL", +WALL), ("WallR", -WALL)):
            p, t = wall_points(d)
            _set_points(_spline(a, name), p, t)
        a.set_editor_property("BuildVersion", a.get_editor_property("BuildVersion") + 1)
    unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
    return {c.get_name(): c.get_number_of_spline_points() for c in a.get_components_by_class(unreal.SplineComponent)},         len(a.get_components_by_class(unreal.SplineMeshComponent))
