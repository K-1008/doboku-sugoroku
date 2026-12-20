# PV (紹介動画) 撮影用ヘルパー (2026-09-29)
#
# PIE を 1920x1080 の新規ウィンドウで起動し、ffmpeg (gdigrab) で画面を、Audio Mixer でゲーム音を録る。
#   import sys; sys.path.append(r".../Tools/PV"); import pv_shots as P
#   P.start_pie()            # 新規ウィンドウで PIE
#   P.rec_start("S1_rain")   # 提出用/動画素材/raw/S1_rain.mkv (+ .wav)
# 編集: python Tools/PV/build_pv.py 提出用/動画素材/edl.json  -> 提出用/動画/土木すごろく_PV.mp4
#   P.rec_stop()
import unreal, os, subprocess, time, glob

PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
RAW = os.path.join(PROJ, "提出用", "動画素材", "raw")   # 提出用/動画/ は ZIP に丸ごと入るので完成品だけ置く
FFMPEG = (glob.glob(os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\WinGet\Packages\Gyan.FFmpeg*\ffmpeg-*\bin\ffmpeg.exe")) or ["ffmpeg"])[0]
REC = globals().get("REC", {})   # kept across importlib.reload


def world():
    return unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()


def start_pie(w=1920, h=1080):
    """PIE in a floating window placed at the top-left so the client area covers the screen"""
    import vibeue
    s = unreal.find_object(None, "/Script/UnrealEd.Default__LevelEditorPlaySettings")   # class is not exposed
    for k, v in (("NewWindowWidth", str(w)), ("NewWindowHeight", str(h)), ("CenterNewWindow", "false"),
                 ("NewWindowPosition", "(X=0,Y=0)")):
        unreal.DoborokuDebugLibrary.set_property_by_name(s, k, v)
    unreal.PerformanceService.set_background_throttling(False)
    return vibeue.exec_tool("EditorToolset.EditorAppToolset", "StartPIE",
                            {"options": {"playMode": "PlayMode_InEditorFloating"}})


def front():
    """PIE window to the top (Tools/PV/win.ps1). Never wait for it: GetWindowText on the editor's own windows
    blocks until the game thread (= this Python call) returns."""
    subprocess.Popen(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File",
                      os.path.join(PROJ, "Tools", "PV", "win.ps1"), "-Front", "-Full"], creationflags=0x08000000)


# win.ps1 -Full pushes the PIE title bar above the screen: the game viewport is 1920x1064 at (0, 0) (the window
# height is capped at 1100). Record the centered 16:9 part. (Before 2026-09-29 20:00 the clips were x 77, y 35,
# 1766x994 = a 0.92 UI scale, which misplaced the quiz answer texts.)
def rec_start(name, x=14, y=0, w=1892, h=1064, fps=30, audio=True):
    rec_stop()
    front()
    os.makedirs(RAW, exist_ok=True)
    out = os.path.join(RAW, name + ".mkv")   # mkv stays readable even if ffmpeg is killed
    cmd = [FFMPEG, "-y", "-loglevel", "warning", "-f", "gdigrab", "-framerate", str(fps), "-draw_mouse", "0",
           "-offset_x", str(x), "-offset_y", str(y), "-video_size", f"{w}x{h}", "-i", "desktop",
           "-c:v", "libx264", "-preset", "ultrafast", "-crf", "16", "-pix_fmt", "yuv420p", out]   # nvenc: driver too old
    REC["log"] = open(os.path.join(RAW, name + ".log"), "w")
    REC["p"] = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=REC["log"], stderr=REC["log"], creationflags=0x08000000)
    REC["name"] = name
    REC["t0"] = time.time()
    REC["audio"] = False
    if audio and world():
        try:
            unreal.AudioMixerLibrary.start_recording_output(world(), 0.0)
            REC["audio"] = True
        except Exception as e:
            print("audio rec failed", e)
    return out


def rec_stop():
    p = REC.get("p")
    if not p:
        return None
    name = REC["name"]
    if REC.get("audio") and world():
        try:
            unreal.AudioMixerLibrary.stop_recording_output(world(), unreal.AudioRecordingExportType.WAV_FILE, name, RAW)
        except Exception as e:
            print("audio stop failed", e)
    try:
        p.stdin.write(b"q")
        p.stdin.flush()
        p.wait(timeout=15)
    except Exception:
        p.kill()
    REC["log"].close()
    dur = round(time.time() - REC["t0"], 1)
    REC.clear()
    return f"{name} {dur}s"


SEQ = globals().get("SEQ", {})


def _seq_tick(dt):
    q = SEQ.get("q")
    if not q or time.time() < SEQ.get("next", 0):
        return
    wait, fn, label = q.pop(0)
    try:
        r = fn()
        SEQ.setdefault("log", []).append(f"{round(time.time() - SEQ['t0'], 1)}s {label} -> {r}")
    except Exception as e:
        SEQ.setdefault("log", []).append(f"{round(time.time() - SEQ['t0'], 1)}s {label} ERROR {e}")
    SEQ["next"] = time.time() + wait


def seq(steps):
    """run [(label, fn, wait_after_s), ...] from the Slate tick, so shows play in real time between MCP calls"""
    SEQ.clear()
    SEQ.update(q=[(w, f, l) for l, f, w in steps], t0=time.time(), next=0)
    return f"{len(steps)} steps"


def seq_status():
    return dict(left=len(SEQ.get("q", [])), log=SEQ.get("log", [])[-8:])


try:
    unreal.unregister_slate_post_tick_callback(_SEQ_H)   # noqa: F821 (reload)
except Exception:
    pass
_SEQ_H = unreal.register_slate_post_tick_callback(_seq_tick)


def gs():
    for a in unreal.GameplayStatics.get_all_actors_of_class(world(), unreal.Actor):
        if a.get_class().get_name() == "BP_DoborokuGameState_C":
            return a


def disaster(idx, major, rel_major, rel_prev, quake):
    """ProcessDisasterCandidate. idx: 0 川の氾濫(ダム) 1 市街地の浸水(堤防) 2 下水の逆流(水門) 3 土砂崩れ(擁壁)
    4 橋の損傷(橋の耐震補強) 5 建物の損傷(建物の耐震補強). quake picks the presentation (GOTCHAS: LastDisasterType)."""
    g = gs()
    unreal.DoborokuDebugLibrary.set_property_by_name(g, "LastDisasterType", "NewEnumerator1" if quake else "NewEnumerator0")
    g.call_method("ProcessDisasterCandidate", args=(idx, major, rel_major, rel_prev, 1 if quake else 0))
    return "disaster %d" % idx


DISASTERS = {  # name: (idx, major, rel_major, rel_prev, quake)
    "river": (0, True, 4, 0, False), "urban": (1, True, 1, 0, False), "sewer": (2, False, 0, 2, False),
    "landslide": (3, False, 0, 3, True), "bridge": (4, False, 0, 0, True), "building": (5, False, 0, 1, True)}


MINI = globals().get("MINI", {})


def _gp(o, k, d=None):
    try:
        return o.get_editor_property(k)
    except Exception:
        return d


def _mini_tick(dt):
    """minigames with every player a CPU: the board clamps the human count to >= 1 (GetBoardHumanPlayerCount),
    so P1 is switched to CPU here. Intro (rules) screens close after MINI['intro'] seconds."""
    if not MINI.get("on"):
        return
    w = world()
    if not w:
        return
    n = w.get_name()
    if MINI.get("level") != n:
        MINI.update(level=n, t=time.time(), intro_done=False, cfg=False)
    gs_ = unreal.GameplayStatics.get_game_state(w)
    gm_ = unreal.GameplayStatics.get_game_mode(w)
    if not gs_:
        return
    D = unreal.DoborokuDebugLibrary
    late = time.time() - MINI["t"] > MINI.get("intro", 4.0)
    try:
        if n.endswith("Lvl_RaceTest"):
            if _gp(gs_, "IntroActive") and late and not MINI["intro_done"]:
                gs_.call_method("CloseIntro"); MINI["intro_done"] = True
            if _gp(gs_, "DraftActive") and not MINI["cfg"]:
                for o in (gs_, gm_):
                    D.set_property_by_name(o, "NumHumanPlayers", "0")
                MINI["cfg"] = True
            pc = unreal.GameplayStatics.get_player_controller(w, 0)
            for v in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor):
                if _gp(v, "SteerGain") is None:
                    continue
                if _gp(v, "bIsCPU") is False:
                    try:
                        v.call_method("SetCPU", args=(True,))
                    except Exception:
                        D.set_property_by_name(v, "bIsCPU", "true")
                # the chase camera is a CameraComponent on each vehicle: once P1 is a CPU the controller stops
                # viewing it (2026-09-29: the PV race faced backwards), so keep viewing P1's vehicle
                if _gp(v, "PlayerIndex") == 0 and pc and pc.get_view_target() != v:
                    pc.set_view_target_with_blend(v, 0.0)
        elif n.endswith("Lvl_PipeCleaner") or n.endswith("Lvl_BridgeInspection"):
            if not MINI["cfg"] and _gp(gs_, "bIntroActive"):   # both GameStates: 0 humans = every robot / inspector AI
                D.set_property_by_name(gs_, "HumanPlayerCount", "0")
                MINI["cfg"] = True
            if _gp(gs_, "bIntroActive") and late and not MINI["intro_done"]:
                gs_.call_method("CloseIntro"); MINI["intro_done"] = True
            if n.endswith("Lvl_PipeCleaner") and MINI.get("pipe_view") is not None:
                # P1's robot is spawned as a human and never starts its AI, so film a CPU robot's chase view
                pc = unreal.GameplayStatics.get_player_controller(w, 0)
                for r in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor):
                    if (r.get_class().get_name() == "BP_CleanerRobot_C" and _gp(r, "PlayerIndex") == MINI["pipe_view"]
                            and pc and pc.get_view_target() != r):
                        pc.set_view_target_with_blend(r, 0.0)
            if n.endswith("Lvl_PipeCleaner"):   # before the game starts: a robot switched mid-game stays idle
                for r in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor):
                    if r.get_class().get_name() == "BP_CleanerRobot_C" and _gp(r, "bIsCPU") is False:
                        D.set_property_by_name(r, "bIsCPU", "true")
    except Exception as e:
        MINI["err"] = str(e)[:200]


def mini_arm(intro=4.0):
    MINI.clear()
    MINI.update(on=True, intro=intro)


def mini_disarm():
    MINI["on"] = False


try:
    unreal.unregister_slate_post_tick_callback(_MINI_H)   # noqa: F821 (reload)
except Exception:
    pass
_MINI_H = unreal.register_slate_post_tick_callback(_mini_tick)


def open_mini(level):
    """save the board state (so the minigame can return) and open a minigame level"""
    g = gs()
    if g:
        try:
            g.call_method("SaveStateForMinigame")
        except Exception as e:
            print("save failed", e)
    unreal.GameplayStatics.open_level(world(), level)
    return level


def cam(loc, rot, blend=0.0):
    """borrow an idle plain CameraActor and view through it"""
    w = world()
    cams = [a for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.CameraActor)
            if a.get_class().get_name() == "CameraActor"]
    c = cams[-1]
    c.set_actor_location_and_rotation(unreal.Vector(*loc), unreal.Rotator(roll=0, pitch=rot[0], yaw=rot[1]), False, False)
    c.camera_component.set_editor_property("constrain_aspect_ratio", False)
    unreal.GameplayStatics.get_player_controller(w, 0).set_view_target_with_blend(c, blend)
    return c


MOVE = globals().get("MOVE", {})


def _move_tick(dt):
    if not MOVE.get("on"):
        return
    a = min(1.0, (time.time() - MOVE["t0"]) / MOVE["dur"])
    s = a * a * (3 - 2 * a)   # smoothstep
    l0, r0, l1, r1 = MOVE["k"]
    loc = [l0[i] + (l1[i] - l0[i]) * s for i in range(3)]
    rot = [r0[i] + (r1[i] - r0[i]) * s for i in range(2)]
    try:
        MOVE["cam"].set_actor_location_and_rotation(unreal.Vector(*loc), unreal.Rotator(roll=0, pitch=rot[0], yaw=rot[1]), False, False)
    except Exception:
        MOVE["on"] = False
    if a >= 1.0:
        MOVE["on"] = False


try:
    unreal.unregister_slate_post_tick_callback(_MOVE_H)   # noqa: F821 (reload)
except Exception:
    pass
_MOVE_H = unreal.register_slate_post_tick_callback(_move_tick)


def cam_move(l0, r0, l1, r1, dur):
    """dolly the borrowed camera from (l0, r0) to (l1, r1) over dur seconds (r = (pitch, yaw))"""
    c = cam(l0, r0)
    MOVE.update(on=True, t0=time.time(), dur=dur, k=(l0, r0, l1, r1), cam=c)
    return "move"


def cam_release(blend=0.0):
    """back to the board camera (the disaster / build shows return to whatever was viewed before them)"""
    w = world()
    pc = unreal.GameplayStatics.get_player_controller(w, 0)
    bc = [a for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor)
          if a.get_class().get_name().startswith("BP_BoardCamera")]
    if bc:
        pc.set_view_target_with_blend(bc[0], blend)
    return "board camera"
