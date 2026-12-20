"""Request 50 (2026-09-28): add the keys that exist only in an IMC's deprecated `Mappings` array to its
RUNTIME array `DefaultKeyMappings.Mappings` (UE 5.8 reads only the latter for assets saved in 5.8).

    import sys; sys.path.append(r"<project>/Tools/Input"); import imc_live_fix as F
    F.report()          # old / live counts and the keys missing from live
    F.apply()           # add them (existing live entries are kept as they are), save
"""
import unreal

IMCS = [
    "/Game/Input/IMC_Vehicle",
    "/Game/Input/IMC_Draft",
    "/Game/MiniGames/PipeCleaner/Input/IMC_Cleaner",
    "/Game/MiniGames/BridgeInspection/Input/IMC_BridgeInspect",
]

# keys to add to the live array: imc -> [(action path, key, negate?)]
ADD = {
    "/Game/Input/IMC_Draft": [
        ("/Game/Input/IA_Confirm", "Enter", False),
        ("/Game/Input/IA_NavLeft", "Left", False),
        ("/Game/Input/IA_NavRight", "Right", False),
    ],
    "/Game/MiniGames/PipeCleaner/Input/IMC_Cleaner": [
        ("/Game/MiniGames/PipeCleaner/Input/IA_Move_Forward", "Up", False),
        ("/Game/MiniGames/PipeCleaner/Input/IA_Move_Forward", "Down", True),
        ("/Game/MiniGames/PipeCleaner/Input/IA_Move_Right", "Right", False),
        ("/Game/MiniGames/PipeCleaner/Input/IA_Move_Right", "Left", True),
        ("/Game/MiniGames/PipeCleaner/Input/IA_Clean", "Enter", False),
    ],
}


def _live(imc):
    return list(imc.get_editor_property("default_key_mappings").get_editor_property("mappings"))


def _key(m):
    a = m.get_editor_property("action")
    return (a.get_path_name().split(".")[0] if a else None, str(m.get_editor_property("key").get_editor_property("key_name")))


def report():
    out = {}
    for p in IMCS:
        imc = unreal.load_asset(p)
        old = [_key(m) for m in imc.get_editor_property("mappings")]
        live = [_key(m) for m in _live(imc)]
        out[p] = dict(old=len(old), live=len(live), missing=[k for k in old if k not in live])
    return out


def apply():
    done = []
    for p, adds in ADD.items():
        imc = unreal.load_asset(p)
        dk = imc.get_editor_property("default_key_mappings")
        live = _live(imc)
        have = {_key(m) for m in live}
        for ia, key, neg in adds:
            if (ia, key) in have:
                continue
            m = unreal.EnhancedActionKeyMapping()
            m.set_editor_property("action", unreal.load_asset(ia))
            k = unreal.Key()
            k.set_editor_property("key_name", key)
            m.set_editor_property("key", k)
            if neg:
                m.set_editor_property("modifiers", [unreal.new_object(unreal.InputModifierNegate, outer=imc)])
            live.append(m)
            done.append((p, ia, key, neg))
        imc.modify()
        dk.set_editor_property("mappings", live)
        imc.set_editor_property("default_key_mappings", dk)
        unreal.EditorAssetLibrary.save_asset(p, only_if_is_dirty=False)
    return done
