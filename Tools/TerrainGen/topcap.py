"""Top-down orthographic capture of a map region, oriented like the game camera
(screen up = +Y, screen left = +X). Works without PIE and with the editor minimized.

    import topcap; topcap.shot(cx, cy, width, "name")   -> PNG path under Saved/VibeUE/Captures
"""
import os

import unreal

# One capture actor, kept and reused: destroying a SceneCapture2D right after capture_scene() crashed the editor twice
# (render thread, Niagara + D3D12, a few seconds later).
LABEL = "Dev_TopCapture"


def _cap(loc, rot):
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    for a in eas.get_all_level_actors():
        if a.get_actor_label() == LABEL:
            a.set_actor_location_and_rotation(loc, rot, False, False)
            _fix_exposure(a.capture_component2d)
            return a
    a = eas.spawn_actor_from_class(unreal.SceneCapture2D, loc, rot)
    a.set_actor_label(LABEL)
    a.set_folder_path("Dev")
    a.set_editor_property("is_spatially_loaded", False)
    c = a.capture_component2d
    c.set_editor_property("capture_every_frame", False)
    c.set_editor_property("capture_on_movement", False)
    _fix_exposure(c)
    return a


def _fix_exposure(c):
    """a single capture_scene() has no eye-adaptation history: pin the exposure (the level's PPV range is 6-10)"""
    pp = c.get_editor_property("post_process_settings")
    pp.set_editor_property("override_auto_exposure_min_brightness", True)
    pp.set_editor_property("override_auto_exposure_max_brightness", True)
    pp.set_editor_property("auto_exposure_min_brightness", EV)
    pp.set_editor_property("auto_exposure_max_brightness", EV)
    c.set_editor_property("post_process_settings", pp)
    c.set_editor_property("post_process_blend_weight", 1.0)


EV = 8.0


def shot(cx, cy, width, name, res=1600, z=60000.0, base_color=False):
    """base_color=True: albedo only (no lighting / exposure) -- for checking coverage and seams"""
    w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    cap = _cap(unreal.Vector(cx, cy, z), unreal.Rotator(pitch=-90, yaw=90, roll=0))
    try:
        comp = cap.capture_component2d
        rt = unreal.RenderingLibrary.create_render_target2d(w, res, res, unreal.TextureRenderTargetFormat.RTF_RGBA8)
        comp.set_editor_property("texture_target", rt)
        comp.set_editor_property("capture_source", unreal.SceneCaptureSource.SCS_BASE_COLOR if base_color
                                 else unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR)
        comp.set_editor_property("projection_type", unreal.CameraProjectionMode.ORTHOGRAPHIC)
        comp.set_editor_property("ortho_width", float(width))
        comp.capture_scene()
        out = os.path.join(unreal.Paths.project_saved_dir(), "VibeUE", "Captures")
        unreal.RenderingLibrary.export_render_target(w, rt, out, name + ".png")
        return os.path.abspath(os.path.join(out, name + ".png"))
    finally:
        pass


def cam(loc, rot, name, fov=70.0, w=1280, h=720):
    """Perspective capture from an explicit camera (e.g. a show camera). loc/rot are unreal.Vector/Rotator."""
    wd = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    cap = _cap(loc, rot)
    try:
        comp = cap.capture_component2d
        rt = unreal.RenderingLibrary.create_render_target2d(wd, w, h, unreal.TextureRenderTargetFormat.RTF_RGBA8)
        comp.set_editor_property("texture_target", rt)
        comp.set_editor_property("capture_source", unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR)
        comp.set_editor_property("fov_angle", float(fov))
        comp.capture_scene()
        out = os.path.join(unreal.Paths.project_saved_dir(), "VibeUE", "Captures")
        unreal.RenderingLibrary.export_render_target(wd, rt, out, name + ".png")
        return os.path.abspath(os.path.join(out, name + ".png"))
    finally:
        pass
