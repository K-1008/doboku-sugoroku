# PV: 1920x1064 (UI 倍率ほぼ 1.0) での撮り直し手順 (2026-09-29)
#   import reshoot as RS
#   P.start_pie()                      # 1 回目 (タイトル画面が出るまで待つ)
#   P.seq(RS.phase_title())            # タイトル -> 人数設定 -> 遊び方 -> ゲーム開始 (全員人間にして止める)
#   P.seq(RS.phase_before())           # 建設前の全景
#   P.seq(RS.phase_damage())           # 未整備の町の災害 5 種
#   P.seq(RS.phase_dice())             # 被害を消して 1P のサイコロ -> 建設マス (メニューが開くまで)
#   P.seq(RS.phase_bridge())           # メニューで橋を選ぶ -> 橋の演出
#   P.seq(RS.phase_build())            # 道路/堤防/下水処理場/ダム, 擁壁/建物耐震, 防御 4 種
#   P.seq(angles.steps(P, "W_after"))  # 完成後の全景
#   P.seq(RS.phase_minis())            # ミニゲーム 3 種 (全員 CPU)
import unreal
import pv_shots as P
import angles

D = unreal.DoborokuDebugLibrary


def _gm():
    return unreal.GameplayStatics.get_game_mode(P.world())


def _A():
    return D.simulate_user_key(0, "Gamepad_FaceButton_Bottom")


def _setup_buttons():
    w = _gm().get_editor_property("PlayerSetupWidgetRef")
    out = {}
    for b in unreal.ObjectIterator(unreal.Button):
        try:
            if b.get_typed_outer(unreal.UserWidget) == w:
                out[b.get_name()] = b
        except Exception:
            pass
    return out


def _click(name):
    _setup_buttons()[name].on_clicked.broadcast()
    return name


def _title_to_setup():
    t = _gm().get_editor_property("TitleScreenWidgetRef")
    t.call_method("BndEvt__WBP_TitleScreen_Btn_Start_K2Node_ComponentBoundEvent_0_OnButtonClickedEvent__DelegateSignature")
    t.call_method("BndEvt__WBP_TitleScreen_Btn_ModeNormal_K2Node_ComponentBoundEvent_6_OnButtonClickedEvent__DelegateSignature")
    return "setup"


def _confirm_start():
    _gm().get_editor_property("PlayerSetupWidgetRef").call_method(
        "BndEvt__WBP_PlayerSetup_Btn_ConfirmStart_K2Node_ComponentBoundEvent_12_OnButtonClickedEvent__DelegateSignature")
    return "start"


def _all_human():
    _gm().call_method("OnGameStartExplanationConfirmed")
    g = P.gs()
    for p in list(g.get_editor_property("TurnOrderPlayers")):
        D.set_property_by_name(p, "IsCPUPlayer", "false")
        D.set_property_by_name(p, "Coins", "40")
    return "all human"


def phase_title():
    s = [("rec title", lambda: P.rec_start("S0_title"), 7.0), ("stop", P.rec_stop, 0.5),
         ("to setup", _title_to_setup, 1.5), ("rec setup", lambda: P.rec_start("S8_setup2"), 2.0)]
    for n in ["Btn_PCountRight", "Btn_PCountRight", "Btn_PCountRight", "Btn_PCountLeft", "Btn_PCountLeft",
              "Btn_CPUHard2", "Btn_CPUEasy2", "Btn_CPUNormal2"]:
        s.append((n, (lambda nn=n: _click(nn)), 1.3))
    s += [("hold", lambda: "h", 1.5), ("stop", P.rec_stop, 0.5), ("start", _confirm_start, 3.5),
          ("rec rules", lambda: P.rec_start("W_rules"), 6.0), ("stop", P.rec_stop, 0.5), ("close rules", _all_human, 2.0)]
    return s


def phase_before():
    return angles.steps(P, "W_before")


def _disaster_clips(prefix, names):
    s = []
    for n in names:
        s += [("rec " + n, (lambda nn=n: P.rec_start(prefix + nn)), 1.5),
              ("hit " + n, (lambda nn=n: P.disaster(*P.DISASTERS[nn])), 14.0), ("stop", P.rec_stop, 1.5)]
    return s


def phase_damage():
    s = _disaster_clips("D_", ["river", "urban", "sewer", "landslide", "building"])
    return s + [("clear", lambda: P.gs().call_method("DebugClearAllDamage"), 3.0)]


def phase_dice():
    def fix():
        D.set_property_by_name(P.gs(), "DebugFixedDice", "5")
        return "dice 5"
    return [("fix", fix, 0.5), ("rec", lambda: P.rec_start("S3_dice_move"), 2.0),
            ("A roll", _A, 3.0), ("A stop", _A, 3.0), ("A move", _A, 8.0), ("A tile", _A, 5.0)]


def phase_bridge(ups=1):
    s = [("up", lambda: D.simulate_user_key(0, "Gamepad_DPad_Up"), 1.2)] * ups
    return s + [("A", _A, 14.0), ("stop", P.rec_stop, 1.0)]


def _build(i, row, prevention=False):
    def f():
        g = P.gs()
        p1 = [p for p in g.get_editor_property("TurnOrderPlayers") if p.get_editor_property("PlayerNumber") == 1][0]
        D.set_property_by_name(p1, "Coins", "40")
        return g.call_method("BuildDisasterPrevention" if prevention else "BuildMajorConstruction", args=(p1, i, row))
    return f


def phase_build():
    s = []
    for i, row, nm in ((0, "RoadPaving", "road"), (1, "Levee", "levee"), (3, "SewageTreatmentPlant", "sewage"), (4, "Dam", "dam")):
        s += [("rec " + nm, (lambda n=nm: P.rec_start("B_" + n)), 1.5), ("build " + nm, _build(i, row), 14.0), ("stop", P.rec_stop, 1.5)]
    s += _disaster_clips("G_", ["river", "urban"])
    for i, row, nm in ((3, "RetainingWall", "wall"), (1, "BuildingSeismicReinforcement", "seismic")):
        s += [("rec " + nm, (lambda n=nm: P.rec_start("BP_" + n)), 1.5), ("build " + nm, _build(i, row, True), 14.0), ("stop", P.rec_stop, 1.5)]
    s += _disaster_clips("G_", ["landslide", "building"])
    return s


def phase_minis():
    return [("arm", lambda: P.mini_arm(intro=5.0), 0.2),
            ("rec race", lambda: P.rec_start("M_race"), 0.5), ("open race", lambda: P.open_mini("Lvl_RaceTest"), 60.0),
            ("stop", P.rec_stop, 1.0),
            ("rec pipe", lambda: P.rec_start("M_pipe2"), 0.5), ("open pipe", lambda: P.open_mini("Lvl_PipeCleaner"), 55.0),
            ("stop", P.rec_stop, 1.0),
            ("rec bridge", lambda: P.rec_start("M_bridge"), 0.5), ("open bridge", lambda: P.open_mini("Lvl_BridgeInspection"), 50.0),
            ("stop", P.rec_stop, 0.5)]
