"""Do the feet slide, do figures snap round? Board PIE. 2026-12-23
    import motion_rec as M; M.go([(1,4),(1,7)])  # after the board is up: piece of player n walks to cell k (debug, PIE only)
    M.arm(); ... M.rep()
Per moving piece / walking resident: speed of the planted toe over the ground (0 = no sliding), largest seen turn per frame (deg/s)."""
import math
import unreal
R = {"h": None}


def _w():
    return unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()


def pieces():
    c = unreal.load_object(None, "/Game/Doboroku/Blueprints/Board/BP_PlayerPiece.BP_PlayerPiece_C")
    return list(unreal.GameplayStatics.get_all_actors_of_class(_w(), c))


def residents():
    return [a for a in unreal.GameplayStatics.get_all_actors_of_class(_w(), unreal.DoborokuResidentNPC)]


def arm(res=True):
    R.update(last={}, d={}, t=0.0)

    def cb(dt):
        w = _w()
        if not w:
            return
        gd = unreal.GameplayStatics.get_world_delta_seconds(w)
        if gd <= 0 or gd > 0.05:
            R["last"].clear()
            return
        todo = []
        for p in pieces():
            if p.get_editor_property("bIsMoving"):
                todo.append((p, [c for c in p.get_components_by_class(unreal.SkeletalMeshComponent) if c.get_name() == "PieceSkeletalMesh"][0], "piece " + p.get_name()[-3:]))
            else:
                R["last"].pop(p.get_name(), None)
        if res:
            todo += [(a, a.get_components_by_class(unreal.SkeletalMeshComponent)[0], "res " + a.get_actor_label()[:14]) for a in residents() if len(a.get_editor_property("waypoints")) > 1]
        for a, m, k in todo:
            toes = [m.get_socket_location(b) for b in ("LeftToeBase", "RightToeBase")]
            yaw, loc, gz = m.get_world_rotation().yaw, a.get_actor_location(), a.get_actor_location().z
            l = R["last"].get(a.get_name())
            R["last"][a.get_name()] = (toes, yaw, loc)
            if not l or a.get_actor_location().is_near_equal(l[2], 0.01):
                continue
            e = R["d"].setdefault(k, dict(slide=[], turn=0.0, sp=[], step=[]))
            e["sp"].append(math.hypot(loc.x - l[2].x, loc.y - l[2].y) / gd)
            i = 0 if toes[0].z < toes[1].z else 1
            e["slide"].append(math.hypot(toes[i].x - l[0][i].x, toes[i].y - l[0][i].y) / gd)
            e["turn"] = max(e["turn"], abs((yaw - l[1] + 180) % 360 - 180) / gd)
    R["h"] = unreal.register_slate_post_tick_callback(cb)


def rep():
    if R["h"] is not None:
        unreal.unregister_slate_post_tick_callback(R["h"]); R["h"] = None
    med = lambda v: round(sorted(v)[len(v) // 2]) if v else None
    return {k: dict(n=len(e["sp"]), speed=med(e["sp"]), low_toe_slide=med(e["slide"]), max_turn=round(e["turn"])) for k, e in R["d"].items()}
