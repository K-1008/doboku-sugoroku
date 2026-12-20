"""PIE test for the damaged-bridge detour (ADoborokuBridge::UpdateDetour, 2026-09-26).
In PIE:  import bridge_detour_test as T
  T.setup()      # start game + build the bridge (then wait ~40 s for the build show)
  T.damage()     # earthquake damage to the bridge (wait ~40 s for the damage show)
  T.cross()      # piece 1 walks cell 6 -> 7, every frame logged
  T.report()     # prints the log: offset from the route line, swim / detour counters, ground vs piece z
  T.cross(freeze_x=4200) then T.shot()  # freeze mid-swim and view it from the camera side
"""
import unreal, sys, builtins, math
sys.path.insert(0, r"C:\Users\kinosita\Documents\Unreal Projects\doboroku_dev\Tools\TerrainGen")
import pie_helpers as H

C6 = unreal.Vector(16122, -7804, 15)
UX, UY = -0.9800016, 0.1989894      # cell 6 -> 7 direction (= bridge local X)
NX, NY = -0.1989894, -0.9800016     # bridge local +Y (the detour side, toward the camera)


def setup():
    H.start_game()


def build():
    H.confirm_explanation()
    p = H.players()[0]
    p.set_editor_property("Coins", 30)
    return H.gs().call_method("BuildMajorConstruction", (p, 2, "Bridge"))


def damage():
    gs = H.gs()
    unreal.DoborokuDebugLibrary.set_property_by_name(gs, "LastDisasterType", "NewEnumerator1")
    gs.call_method("ProcessDisasterCandidate", (4, False, 0, 0, 1))


def piece1():
    w = H.world()
    return [a for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor)
            if a.get_class().get_name() == "BP_PlayerPiece_C"
            and a.get_editor_property("OwningPlayer").get_editor_property("PlayerNumber") == 1][0]


def cross(freeze_x=None):
    w = H.world(); p1 = piece1(); br = H.by_label("Facility_Bridge")
    unreal.DoborokuDebugLibrary.set_property_by_name(p1, "CurrentCellIndex", "6")
    p1.set_actor_location(C6, False, True)
    builtins.BD_LOG = []
    LS = unreal.LandscapeService

    def cb(dt):
        try:
            l = p1.get_actor_location(); m = p1.get_editor_property("PieceSkeletalMesh")
            g = LS.get_height_at_location("Landscape", l.x, l.y)
            off = (l.x - C6.x) * NX + (l.y - C6.y) * NY
            sw = br.get_editor_property("num_swimming")
            builtins.BD_LOG.append((round(l.x), round(off), round(l.z), round(p1.get_actor_rotation().yaw),
                                    br.get_editor_property("num_detouring"), sw,
                                    round(g.height) if g.valid else None, round(m.get_socket_location("hips").z),
                                    p1.get_editor_property("bIsMoving")))
            if freeze_x is not None and sw > 0 and l.x < freeze_x:
                unreal.GameplayStatics.set_global_time_dilation(w, 0.0001)
                unreal.unregister_slate_post_tick_callback(builtins.BD_CB)
            elif not p1.get_editor_property("bIsMoving") and len(builtins.BD_LOG) > 30:
                unreal.unregister_slate_post_tick_callback(builtins.BD_CB)
        except Exception as e:
            builtins.BD_LOG.append(str(e)); unreal.unregister_slate_post_tick_callback(builtins.BD_CB)
    builtins.BD_CB = unreal.register_slate_post_tick_callback(cb)
    p1.call_method("MoveToCellIndex", args=(7,))


def report(every=25):
    L = builtins.BD_LOG; prev = None
    print("frames", len(L), "(x, offset, z, yaw, detour, swim, ground, hips, moving)")
    for i, r in enumerate(L):
        if isinstance(r, str): print(r); break
        k = (r[4], r[5], r[8])
        if k != prev or i % every == 0: print(i, r)
        prev = k
    # worst float on land: piece z above the ground where it is not swimming
    fl = [r[2] - r[6] for r in L if not isinstance(r, str) and r[5] == 0 and r[6] is not None and r[8]]
    print("max z above ground while walking:", max(fl) if fl else None)


def shot():
    l = piece1().get_actor_location()
    H.look(l.x + 800, l.y + 1500, h=4000, yaw=90, pitch=-35)
    H.shot_now()


def unfreeze():
    unreal.GameplayStatics.set_global_time_dilation(H.world(), 1.0)


def demo(times=3, speed=0.6, pause=3.0):
    """for watching in PIE: bridge built -> damaged -> piece 1 crosses cell 6 -> 7 `times` times, seen from the south.
    CPUs are switched to human so no turn starts in between. Call after setup(); runs by itself from a tick callback."""
    w = H.world(); gs = H.gs(); br = H.by_label("Facility_Bridge")
    for p in H.players(): unreal.DoborokuDebugLibrary.set_property_by_name(p, "IsCPUPlayer", "false")
    st = {"stage": 0, "t": 0.0, "n": 0}
    builtins.BD_DEMO = st

    def view():
        H.view_from(unreal.Vector(5200, -21000, 7200), unreal.Rotator(pitch=-26, yaw=96, roll=0))

    def tick(dt):
        try:
            s = str(br.get_editor_property("shown_state")); blocked = gs.call_method("IsTurnInputBlocked")
            if st["stage"] == 0:
                # the game-start explanation opens after a delay; confirm it only once it is up
                st["t"] += dt
                if st["t"] > 3.0: H.confirm_explanation(); st["stage"] = 0.5
            elif st["stage"] == 0.5 and not blocked:
                build(); st["stage"] = 1
            elif st["stage"] == 1 and "NORMAL" in s and not blocked:
                damage(); st["stage"] = 2
            elif st["stage"] == 2 and "DAMAGED" in s and not blocked:
                st["stage"] = 3; st["t"] = 0.0
                unreal.GameplayStatics.set_global_time_dilation(w, speed); view()
            elif st["stage"] == 3:
                st["t"] += dt
                if st["t"] > pause:
                    view(); cross(); st["n"] += 1; st["stage"] = 4
            elif st["stage"] == 4 and not piece1().get_editor_property("bIsMoving"):
                if st["n"] >= times:
                    unreal.GameplayStatics.set_global_time_dilation(w, 1.0)
                    unreal.unregister_slate_post_tick_callback(builtins.BD_DEMO_CB); st["stage"] = 9
                else:
                    st["stage"] = 3; st["t"] = 0.0
        except Exception as e:
            st["err"] = str(e); unreal.unregister_slate_post_tick_callback(builtins.BD_DEMO_CB)
    builtins.BD_DEMO_CB = unreal.register_slate_post_tick_callback(tick)
