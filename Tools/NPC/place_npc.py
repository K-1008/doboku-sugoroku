"""Place / update the town resident NPCs (ADoborokuResidentNPC). Runs in the editor.

Each resident is identified by its actor label (Resident_<name>), so re-running updates in place instead of
duplicating. Walk paths come from npc_plan.json (python plan_npc.py on the host).

    import place_npc as N; N.spawn("Resident_Test", "Man", "Stand", (x, y, z), yaw)
"""
import os

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
NPC = "/Game/Doboroku/NPC/"
ABP = "/Game/Doboroku/Characters/Result/ABP_ResultBlend.ABP_ResultBlend_C"
PIECE = "/Game/Doboroku/Blueprints/Board/BP_PlayerPiece.BP_PlayerPiece_C"
FOLDER = "Town/NPC"

# height in UU (the pieces are 990), stride speed from inplace_walk.py, optional extra idle animation
CHARS = {
    "Girl":      {"height": 700, "stride": 1.243, "sit": "Sit"},
    "Boy":       {"height": 730, "stride": 1.205},
    "Woman":     {"height": 940, "stride": 1.508},
    "Man":       {"height": 990, "stride": 1.476, "sit": "Sit"},
    "Man2":      {"height": 990, "stride": 1.504, "sit": "Sit"},
    "OldWoman":  {"height": 890, "stride": 1.386},
    "OldWoman2": {"height": 890, "stride": 1.484},
    "OldMan":    {"height": 940, "stride": 1.392, "sit": "Sit", "extra": "Secret"},
}


def _anim(cid, name):
    p = "%s%s/A_%s_%s" % (NPC, cid, cid, name)
    return unreal.load_asset(p) if unreal.EditorAssetLibrary.does_asset_exist(p) else None


def _find(label):
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    for a in eas.get_all_level_actors():
        if a.get_actor_label() == label:
            return a
    return None


def spawn(label, cid, mode, loc, yaw, waypoints=None, face=None, body_offset=(0, 0, 0), loop=False):
    info = CHARS[cid]
    a = _find(label)
    if a is None:
        cls = unreal.load_class(None, "/Script/doboroku_dev.DoborokuResidentNPC")
        a = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).spawn_actor_from_class(
            cls, unreal.Vector(*loc), unreal.Rotator(pitch=0, yaw=yaw, roll=0))
        a.set_actor_label(label)
        print("CREATED:", label)
    else:
        a.modify()
        a.set_actor_location_and_rotation(unreal.Vector(*loc), unreal.Rotator(pitch=0, yaw=yaw, roll=0), False, False)
        print("MODIFIED:", label)
    a.set_folder_path(FOLDER)
    a.set_editor_property("is_spatially_loaded", False)
    body = a.get_editor_property("body")
    body.set_editor_property("visibility_based_anim_tick_option", unreal.VisibilityBasedAnimTickOption.ALWAYS_TICK_POSE)
    body.set_skeletal_mesh_asset(unreal.load_asset("%s%s/SK_%s" % (NPC, cid, cid)))
    a.set_editor_property("height", float(info["height"]))
    a.set_editor_property("stride_speed", float(info["stride"]))
    a.set_editor_property("idle_anim", _anim(cid, "Idle"))
    a.set_editor_property("talk_anim", _anim(cid, "Talk"))
    a.set_editor_property("walk_anim", _anim(cid, "Walk"))
    a.set_editor_property("sit_anim", _anim(cid, info["sit"]) if "sit" in info else None)
    a.set_editor_property("extra_anim", _anim(cid, info["extra"]) if "extra" in info else None)
    a.set_editor_property("anim_class", unreal.load_class(None, ABP))
    a.set_editor_property("piece_class", unreal.load_class(None, PIECE))
    a.set_editor_property("mode", getattr(unreal.DoborokuResidentMode, mode.upper()))
    a.set_editor_property("body_offset", unreal.Vector(*body_offset))
    a.set_editor_property("body_yaw", -90.0)   # the Mixamo characters face mesh +Y
    a.set_editor_property("waypoints", [unreal.Vector(*p) for p in (waypoints or [])])
    a.set_editor_property("loop_path", loop)
    if face is not None:
        a.set_editor_property("face_target", face)
    if hasattr(a, "refresh_pose"):
        a.refresh_pose()   # editor preview of scale / pose (C++ CallInEditor)
    return a


def save_all():
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    acts = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith("Resident_")]
    unreal.EditorLoadingAndSavingUtils.save_packages([a.get_package() for a in acts], False)
    print("SAVED", len(acts))


# construction speakers: plan role -> (bubble actor label, state array, index, before / after texture, piece range)
# The levee resident (cell 7) keeps a short range so its line does not overlap the bridge cars' line on the crossing.
SPEAKERS = {
    "LeveeSpeaker": ("Bubble_Levee", "MajorConstructionStates", 1,
                     "/Game/Doboroku/Map/Bridge/T_LeveeBubble_Before", "/Game/Doboroku/Map/Bridge/T_LeveeBubble_After", 3500.0),
    "WaterGateSpeaker": ("Bubble_WaterGate", "DisasterPreventionStates", 2,
                         "/Game/Doboroku/Map/Bridge/T_WaterGateBubble_Before", "/Game/Doboroku/Map/Bridge/T_WaterGateBubble_After", 4500.0),
    "RetainingWallSpeaker": ("Bubble_RetainingWall", "DisasterPreventionStates", 3,
                             "/Game/Doboroku/Map/Bridge/T_RetainingWallBubble_Before",
                             "/Game/Doboroku/Map/Bridge/T_RetainingWallBubble_After", 4500.0),
}
# tail tip of the bubble art (fraction of the image), measured on the 2026-09-28 water gate / retaining wall art
TAIL = {"WaterGateSpeaker": (0.01, 0.50), "RetainingWallSpeaker": (0.01, 0.50)}


def _bubble(label, speaker, loc, array, index, before, after, piece_range):
    """create / update the ADoborokuFacilityBubble that makes `speaker` talk about one facility"""
    bub = _find(label)
    if bub is None:
        cls = unreal.load_class(None, "/Script/doboroku_dev.DoborokuFacilityBubble")
        bub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).spawn_actor_from_class(cls, unreal.Vector(*loc))
        bub.set_actor_label(label)
        print("CREATED:", label)
    else:
        bub.modify()
        print("MODIFIED:", label)
    bub.set_folder_path("Facilities")
    bub.set_editor_property("is_spatially_loaded", False)
    bub.set_editor_property("state_array", array)
    bub.set_editor_property("major_index", index)
    bub.set_editor_property("before_texture", unreal.load_asset(before))
    bub.set_editor_property("after_texture", unreal.load_asset(after))
    bub.set_editor_property("speaker", speaker)
    bub.set_editor_property("piece_class", unreal.load_class(None, PIECE))
    bub.set_editor_property("speaker_offset", unreal.Vector(0, 0, 1150))
    bub.set_editor_property("bubble_width", 400.0)
    # shown while a piece walks within this range of the speaker
    bub.set_editor_property("piece_range", piece_range)
    # the "after" line is offered this long after the build show; 12 s (the default) is over before the next piece
    # walks by, so the player never saw it
    bub.set_editor_property("after_time", 90.0)
    bub.set_actor_location(unreal.Vector(*loc), False, False)
    unreal.EditorLoadingAndSavingUtils.save_packages([bub.get_package()], False)


def apply_plan():
    """Spawn / update every resident in npc_plan.json (deleting residents no longer planned), link chat partners and
    the construction speakers."""
    import json
    plan = json.load(open(os.path.join(HERE, "npc_plan.json"), encoding="utf-8"))
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    want = {e["label"] for e in plan}
    stale = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith("Resident_") and a.get_actor_label() not in want]
    for a in stale:
        print("DELETED:", a.get_actor_label())
        eas.destroy_actor(a)
    made = {}
    for e in plan:
        made[e["label"]] = spawn(e["label"], e["char"], e["mode"], e["loc"], e["yaw"],
                                 waypoints=e.get("waypoints"))
    for e in plan:
        if "face" in e:
            made[e["label"]].set_editor_property("face_target", made[e["face"]])
        if e.get("role") in SPEAKERS:
            _bubble(SPEAKERS[e["role"]][0], made[e["label"]], e["loc"], *SPEAKERS[e["role"]][1:])
            if e["role"] in TAIL:
                b = _find(SPEAKERS[e["role"]][0])
                b.set_editor_property("tail_alignment", unreal.Vector2D(*TAIL[e["role"]]))
    # the "after" line comes from a second resident standing behind the first (user request 2026-09-28)
    for e in plan:
        if e.get("after_of") in SPEAKERS:
            b = _find(SPEAKERS[e["after_of"]][0])
            b.modify()
            b.set_editor_property("after_speaker", made[e["label"]])
            unreal.EditorLoadingAndSavingUtils.save_packages([b.get_package()], False)
            print("AFTER SPEAKER:", b.get_actor_label(), "->", e["label"])
    save_all()
    if stale:
        # World Partition: deleted external actors are only cleaned up by a full level save
        unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
        unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
