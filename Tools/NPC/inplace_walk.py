# Make the Mixamo walk animations "in place": their only root is "hips", and it travels ~1.2-1.6 m along +Y per
# cycle, so the mesh would run ahead and snap back every loop. Re-key hips with the linear drift removed and
# report the stride speed (m/s in mesh units) so the NPC can move its actor at the matching speed.
import unreal

AL = unreal.AnimationLibrary


def make_inplace(path, min_drift=0.3):
    an = unreal.load_asset(path)
    if an is None:
        return None
    L = an.get_editor_property("sequence_length")
    dm = an.get_editor_property("data_model_interface")
    n = dm.get_number_of_keys()
    fps = dm.get_frame_rate()
    step = float(fps.denominator) / float(fps.numerator)
    p0 = AL.get_bone_pose_for_time(an, "hips", 0.0, False).translation
    p1 = AL.get_bone_pose_for_time(an, "hips", (n - 1) * step, False).translation
    dx, dy = p1.x - p0.x, p1.y - p0.y
    if (dx * dx + dy * dy) ** 0.5 < min_drift:
        return {"path": path, "speed": 0.0, "note": "already in place"}
    span = (n - 1) * step
    pos, rot, scl = [], [], []
    for i in range(n):
        t = i * step
        tr = AL.get_bone_pose_for_time(an, "hips", t, False)
        f = t / span
        v = tr.translation
        pos.append(unreal.Vector(v.x - dx * f, v.y - dy * f, v.z))
        rot.append(tr.rotation)
        scl.append(tr.scale3d)
    ok = an.get_editor_property("controller").set_bone_track_keys("hips", pos, rot, scl, False)
    unreal.EditorAssetLibrary.save_asset(path, False)
    return {"path": path, "ok": ok, "speed": ((dx * dx + dy * dy) ** 0.5) / span, "keys": n}
