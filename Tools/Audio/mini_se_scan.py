"""Where the minigames play sounds today (2026-09-27, 作業8, read only). Run in the editor, PIE stopped.

    import mini_se_scan as S; S.run()      # -> Saved/race_course/mini_se_scan.txt
Lists, for every Blueprint under the minigame folders: sound nodes (title + Sound pin), AudioComponents, and the
names of events / functions that look like scene hooks (countdown, start, goal, hit, finish, result ...).
"""
import os
import unreal

ROOTS = ("/Game/Blueprints", "/Game/UI", "/Game/MiniGames", "/Game/Maps")
HOOK = ("count", "start", "goal", "finish", "hit", "crash", "bump", "result", "timeout", "time", "round", "race",
        "clean", "dirt", "pick", "confirm", "draft", "intro", "caption", "celebr", "impact", "collide", "end")
SND = ("sound", "audio", "fade", "play2d", "spawnsound")
OUT = os.path.join(unreal.Paths.project_saved_dir(), "race_course", "mini_se_scan.txt")


def _sound_values(path, graph):
    try:
        import sys
        sys.path.append(os.path.dirname(__file__) if "__file__" in globals() else "")
        import board_se_insert as B
        return B.sounds_in(path, graph)
    except Exception as e:
        return [("err", str(e)[:80], False)]


def run():
    BS = unreal.BlueprintService
    ar = unreal.AssetRegistryHelpers.get_asset_registry()
    lines = []
    for root in ROOTS:
        for d in ar.get_assets_by_path(root, recursive=True):
            cls = str(d.asset_class_path.asset_name)
            path = str(d.package_name)
            if cls in ("SoundWave", "SoundCue", "MetaSoundSource"):
                lines.append("ASSET %s %s" % (cls, path))
                continue
            if cls not in ("Blueprint", "WidgetBlueprint"):
                continue
            info = BS.get_blueprint_info(path)
            graphs = ["EventGraph"]
            if info:
                for f in list(getattr(info, "functions", []) or []):
                    graphs.append(getattr(f, "name", None) or getattr(f, "function_name", None) or str(f))
                comps = [getattr(c, "component_class", "") for c in list(getattr(info, "components", []) or [])]
                if any("Audio" in str(c) for c in comps):
                    lines.append("COMP %s AudioComponent" % path)
            hooks, snds = [], []
            for g in graphs:
                try:
                    ns = BS.get_nodes_in_graph(path, g) or []
                except Exception:
                    continue
                for n in ns:
                    t = n.node_title
                    tl = t.lower().replace(" ", "")
                    if n.node_type in ("K2Node_CustomEvent", "K2Node_Event", "K2Node_ComponentBoundEvent", "K2Node_FunctionEntry") and any(h in tl for h in HOOK):
                        hooks.append("%s:%s" % (g, t))
                    if any(s in tl for s in SND):
                        snds.append("%s:%s" % (g, t))
                if any(s.startswith(g + ":") for s in snds):
                    for v in _sound_values(path, g):
                        lines.append("SOUNDPIN %s %s %s exec=%s" % (path, g, v[1], v[2]))
            if hooks or snds:
                lines.append("BP %s" % path)
                if snds:
                    lines.append("  sound: " + " | ".join(snds))
                if hooks:
                    lines.append("  hooks: " + " | ".join(sorted(set(hooks))))
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    open(OUT, "w", encoding="utf-8").write("\n".join(lines))
    return len(lines)
