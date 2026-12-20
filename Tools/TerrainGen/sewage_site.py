"""Sewage plant site dressing (2026-09-24): concrete plot, driveway to the car road, hedge border, and a staged
construction show (plot -> plant -> outfall -> driveway/hedges) via BuiltSwitch_SewagePlant.ShowWhenBuilt.

build()  : creates the Sewage_Site_* actors (idempotent: clear() first) and rewrites ShowWhenBuilt
clear()  : removes them and restores ShowWhenBuilt to [plant, outfall channel]
Park_00 props that stood inside the plant's footprint are moved north once (PARK_SHIFT)."""
import unreal
import street_furniture as SF

PLANT = (-34500.0, -11100.0)
HALF = (2025.0, 1863.0)          # plant bounds half extents at scale 0.45
MARGIN = 380.0
PARK_SHIFT = 900.0
ROAD_EAST_X = -36932.0           # east edge of Town_Road next to the plot (-38687 + 1755)
LOT = "/Game/Doboroku/Map/Materials/Lot/"


def _eas():
    return unreal.get_editor_subsystem(unreal.EditorActorSubsystem)


def _by_label():
    return {a.get_actor_label(): a for a in _eas().get_all_level_actors()}


def _spawn(mesh, x, y, z, yaw, label, scale, mat=None):
    a = _eas().spawn_actor_from_object(mesh, unreal.Vector(x, y, z), unreal.Rotator(pitch=0, yaw=yaw, roll=0))
    a.set_actor_scale3d(unreal.Vector(*scale))
    a.set_actor_label(label)
    a.set_folder_path("Facilities/SewageSite")
    a.set_editor_property("is_spatially_loaded", False)
    c = a.static_mesh_component
    c.set_mobility(unreal.ComponentMobility.MOVABLE)      # BuiltSwitch raises it at runtime
    if mat:
        for i in range(c.get_num_materials()):
            c.set_material(i, mat)
    return a


def clear():
    L = _by_label()
    n = 0
    for lb, a in L.items():
        if lb.startswith("Sewage_Site_"):
            _eas().destroy_actor(a)
            n += 1
    L = _by_label()
    bs = L["BuiltSwitch_SewagePlant"]
    bs.modify()
    bs.set_editor_property("show_when_built", [L["Facility_SewagePlant"], L["Sewage_Outfall_Channel"]])
    return n


def shift_park():
    L = _by_label()
    moved = []
    for lb, a in L.items():
        if lb.startswith("Park_00_"):
            o, e = a.get_actor_bounds(False)
            inside = abs(o.x - PLANT[0]) < HALF[0] + e.x + MARGIN and abs(o.y - PLANT[1]) < HALF[1] + e.y + MARGIN
            if inside:
                a.modify()
                l = a.get_actor_location()
                a.set_actor_location(unreal.Vector(l.x, l.y + PARK_SHIFT, l.z), False, False)
                moved.append(lb)
    return moved


def build():
    clear()
    al = unreal.EditorAssetLibrary
    plane = al.load_asset("/Engine/BasicShapes/Plane")
    concrete = al.load_asset(LOT + "MI_Lot_Concrete")
    L = _by_label()
    asphalt = L["Center_Parking"].static_mesh_component.get_material(0) if "Center_Parking" in L else concrete
    bush = al.load_asset("/Game/BluBlu/FreeLowpolyPack/Models/SM_Bush_01")
    leaves = al.load_asset("/Game/Doboroku/Map/Materials/MI_WW_Leaves")
    made = []
    px, py = PLANT
    hx, hy = HALF[0] + MARGIN, HALF[1] + MARGIN
    gz = max(SF._g(px + sx * hx, py + sy * hy) for sx in (-1, 0, 1) for sy in (-1, 0, 1))
    # darker than the (light grey) plant so the plant reads against its plot
    base = _spawn(plane, px, py, gz + 4, 0, "Sewage_Site_Base", (2 * hx / 100.0, 2 * hy / 100.0, 1), asphalt)
    base.static_mesh_component.set_cast_shadow(False)
    made.append(base)
    # driveway from the car road to the plot's west edge, at the plot's middle
    x0, x1 = ROAD_EAST_X - 150, px - hx + 50
    dw = _spawn(plane, (x0 + x1) / 2, py, gz + 3, 0, "Sewage_Site_Drive", ((x1 - x0) / 100.0, 9.0, 1), asphalt)
    dw.static_mesh_component.set_cast_shadow(False)
    made.append(dw)
    # hedge border on the west and north edges (the camera side stays open), leaving the drive gap
    hedges = []
    step = 520.0
    y = py - hy + 260
    while y < py + hy:
        if abs(y - py) > 650:
            hedges.append((px - hx + 180, y))
        y += step
    x = px - hx + 260
    while x < px + hx - 200:
        hedges.append((x, py + hy - 180))
        x += step
    for i, (x, y) in enumerate(hedges):
        z = SF._g(x, y)
        s = 5.5 + (i % 3) * 0.8
        made.append(_spawn(bush, x, y, z, (i * 47) % 360, "Sewage_Site_Hedge_%02d" % i, (s, s, s * 0.9), leaves))
    # staged show: plot -> plant -> outfall -> drive -> hedges
    bs = L["BuiltSwitch_SewagePlant"]
    bs.modify()
    bs.set_editor_property("show_when_built", [base, L["Facility_SewagePlant"], L["Sewage_Outfall_Channel"], dw] + made[2:])
    for a in made:
        a.set_actor_hidden_in_game(True)          # shown by the switch when the plant is built
    return [a.get_actor_label() for a in made]
