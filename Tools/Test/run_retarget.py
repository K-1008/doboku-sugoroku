"""Copies the run cycle of the resident boy (same 41 Mixamo bones) onto the four player pieces. 2026-12-23
    import run_retarget as R; R.check(); R.make()   -> /Game/Characters/<color>/run/A_Run_<Color>
Every bone keeps its own bind pose: new rotation = (source rotation / source bind) applied to the target bind; hips move scaled by leg length."""
import unreal
AP, W, LO = unreal.AnimPoseExtensions, unreal.AnimPoseSpaces.WORLD, unreal.AnimPoseSpaces.LOCAL
SRC = "/Game/Doboroku/NPC/Boy/A_Boy_Run"
SRCMESH = "/Game/Doboroku/NPC/Boy/SK_Boy"
P = "/Game/Characters/"
TGT = {"red": P + "red/ConstructionWorker_v2/Walking__3__Anim", "blue": P + "blue/ConstructionWorker/Walking_Anim",
       "yellow": P + "yellow/ConstructionWorker/Standard_Walk_Anim", "green": P + "green/ConstructionWorker_v2/Walking__4__Anim"}


def bind(seq):
    pose = AP.get_reference_pose(seq.get_editor_property("skeleton"))
    n = [str(b) for b in AP.get_bone_names(pose)]
    return n, {b: AP.get_bone_pose(pose, b, W) for b in n}, {b: AP.get_bone_pose(pose, b, LO) for b in n}


def dirs(w):
    out = []
    for a, b in (("LeftArm", "LeftForeArm"), ("LeftForeArm", "LeftHand"), ("LeftUpLeg", "LeftLeg"), ("LeftLeg", "LeftFoot"), ("LeftFoot", "LeftToeBase")):
        d = w[b].translation - w[a].translation
        d = d.normal() if hasattr(d, "normal") else d
        out.append(tuple(round(v, 2) for v in (d.x, d.y, d.z)))
    return out


def check():
    s = unreal.load_asset(SRC)
    n, w, _ = bind(s)
    print("src", len(n), dirs(w), "hip", round(w["Hips"].translation.z, 3), w["Hips"].scale3d.x)
    for c, p in TGT.items():
        m, v, _ = bind(unreal.load_asset(p))
        print(c, m == n, [x for x in m if x not in n][:4], dirs(v), "hip", round(v["Hips"].translation.z, 3), v["Hips"].scale3d.x)


LIMB = [(s + a, s + b) for s in ("Left", "Right") for a, b in (("Arm", "ForeArm"), ("ForeArm", "Hand"), ("UpLeg", "Leg"), ("Leg", "Foot"))]


def straighten(sw, tw):
    """source bind rotations with the limbs swung onto the target's bind directions (the boy's left leg is bent in his bind pose)"""
    r = {b: sw[b].rotation for b in sw}
    for a, b in LIMB:
        A = unreal.MathLibrary.quat_find_between_vectors(sw[b].translation - sw[a].translation, tw[b].translation - tw[a].translation)
        r[a] = A * sw[a].rotation
    return r


def parents(seq):
    sk = seq.get_editor_property("skeleton")
    mesh = [unreal.load_asset(str(a.package_name)) for a in unreal.AssetRegistryHelpers.get_asset_registry().get_assets_by_path(
        seq.get_path_name().rsplit("/", 1)[0]) if str(a.asset_class_path.asset_name) == "SkeletalMesh"]
    mesh = [m for m in mesh if m.get_editor_property("skeleton") == sk][0]
    m = unreal.SkeletonModifier()
    m.set_skeletal_mesh(mesh)
    return {str(b): str(m.get_parent_name(b)) for b in m.get_all_bone_names()}


def make(colors=TGT):
    s = unreal.load_asset(SRC)
    L = s.get_play_length()
    N = max(2, int(round(L * 30)))
    opt = unreal.AnimPoseEvaluationOptions()
    poses = [AP.get_anim_pose_at_time(s, min(L * i / N, L), opt) for i in range(N + 1)]
    _, sw, _ = bind(s)
    for c in colors:
        t = unreal.load_asset(TGT[c])
        names, tw, tl = bind(t)
        par = parents(t)
        sr = straighten(sw, tw)
        k = tw["Hips"].translation.z / sw["Hips"].translation.z
        dst = P + c + "/run/A_Run_" + c.capitalize()
        if unreal.EditorAssetLibrary.does_asset_exist(dst):
            a = unreal.load_asset(dst)
        else:
            a = unreal.EditorAssetLibrary.duplicate_asset(TGT[c], dst)
        ctl = a.get_editor_property("controller") if "controller" in dir(a) else unreal.AnimationLibrary.get_animation_data_controller(a)
        ctl.open_bracket("run")
        ctl.remove_all_bone_tracks()
        ctl.set_frame_rate(unreal.FrameRate(30, 1))
        ctl.set_number_of_frames(unreal.FrameNumber(N))
        keys = {b: ([], [], []) for b in names}
        for p in poses:
            wr = {}
            for b in names:
                sb = AP.get_bone_pose(p, b, W)
                wr[b] = (sb.rotation * sr[b].inversed()) * tw[b].rotation
                q = par.get(b)
                lr = wr[q].inversed() * wr[b] if q in wr else wr[b]
                loc = tl[b].translation
                if b == "Hips":
                    d = (sb.translation - sw[b].translation) * k
                    loc = tw[b].translation + d
                keys[b][0].append(loc); keys[b][1].append(lr.normalized()); keys[b][2].append(tl[b].scale3d)
        for b in names:
            ctl.add_bone_curve(unreal.Name(b))
            ctl.set_bone_track_keys(unreal.Name(b), *keys[b])
        ctl.close_bracket()
        unreal.EditorAssetLibrary.save_loaded_asset(a, False)
        print("CREATED:", dst, round(a.get_play_length(), 3), "hip ratio", round(k, 3))
