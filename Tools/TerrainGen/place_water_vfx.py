"""Put spray along the waterfall and the cascade below the dam (_SplineVFX pack).

BP_SplineVFX_WaterSplash drives NS_Spline_WaterSplash from its own Spline component, and only emits
once its BeginPlay timeline has raised the Niagara float "Progress" - so it shows in PIE, never in the
editor viewport. Verify these with a PIE screenshot, not a SceneCapture.

    import importlib, sys
    sys.path.append(r"<project>/Tools/TerrainGen")
    import place_water_vfx; importlib.reload(place_water_vfx)
    place_water_vfx.clear(); place_water_vfx.run()
"""

import unreal

BP = "/Game/_SplineVFX/_GenericSource/BP/BP_SplineVFX_WaterSplash"
PREFIX = "WaterVFX_"
FOLDER = "Facilities/DamWater/Spray"

# (label, x0, x1, y, z, scale) - a straight line of spray across the falling water
LINES = [
    # the waterfall plunge pool, upstream of the dam
    ("Fall",     350.0, 3150.0, 37010.0,  -120.0, 1.6),
    # the three steps of the cascade below it
    ("Step0",  -2350.0, 5550.0, 31560.0,   780.0, 1.4),
    ("Step1",  -2350.0, 5550.0, 29760.0,  -540.0, 1.4),
    ("Step2",  -2550.0, 5750.0, 27640.0,  -540.0, 1.4),
]
POINTS = 5


def clear():
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    old = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(PREFIX)]
    for a in old:
        eas.destroy_actor(a)
    return len(old)


def run():
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    cls = unreal.EditorAssetLibrary.load_blueprint_class(BP)
    made = []
    for name, x0, x1, y, z, scale in LINES:
        cx = (x0 + x1) * 0.5
        a = eas.spawn_actor_from_class(cls, unreal.Vector(cx, y, z), unreal.Rotator(0, 0, 0))
        a.set_actor_label(PREFIX + name)
        a.set_folder_path(FOLDER)
        a.set_actor_scale3d(unreal.Vector(scale, scale, scale))
        a.set_editor_property("is_spatially_loaded", False)
        sp = a.get_component_by_class(unreal.SplineComponent)
        sp.clear_spline_points(False)
        for i in range(POINTS):
            t = i / float(POINTS - 1)
            sp.add_spline_point(unreal.Vector(x0 + (x1 - x0) * t, y, z),
                                unreal.SplineCoordinateSpace.WORLD, False)
        sp.set_closed_loop(False, False)
        sp.update_spline()
        made.append(a)
    if made:
        unreal.EditorLoadingAndSavingUtils.save_packages([a.get_package() for a in made], False)
    return [a.get_actor_label() for a in made]
