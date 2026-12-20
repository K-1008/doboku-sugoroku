"""Creates the imitation-learning CPU model assets (run once inside the editor, idempotent).

    import sys; sys.path.append(r"<project>/Tools/Imitation"); import setup_assets; setup_assets.run()

/Game/Doboroku/AI/Imitation/
    DA_ConstructionModel      UDoborokuImitationModel (bTrained false until a training run finished)
    NN_Construction_Encoder   ULearningAgentsNeuralNetwork
    NN_Construction_Policy
    NN_Construction_Decoder
    DA_PreventionModel        (2026-09-27) the same four for the disaster-prevention cell
    NN_Prevention_Encoder / _Policy / _Decoder
"""
import unreal

FOLDER = "/Game/Doboroku/AI/Imitation"
KINDS = ["Construction", "Prevention"]


def _data_asset(name, cls):
    path = f"{FOLDER}/{name}"
    if unreal.EditorAssetLibrary.does_asset_exist(path):
        return unreal.EditorAssetLibrary.load_asset(path), False
    factory = unreal.DataAssetFactory()
    factory.set_editor_property("data_asset_class", cls)
    asset = unreal.AssetToolsHelpers.get_asset_tools().create_asset(name, FOLDER, cls, factory)
    return asset, True


def run():
    for kind in KINDS:
        nets = {"encoder_network": f"NN_{kind}_Encoder", "policy_network": f"NN_{kind}_Policy", "decoder_network": f"NN_{kind}_Decoder"}
        model, made = _data_asset(f"DA_{kind}Model", unreal.DoborokuImitationModel)
        print("MODEL", "CREATED" if made else "EXISTS", model.get_path_name())
        for prop, name in nets.items():
            net, made = _data_asset(name, unreal.LearningAgentsNeuralNetwork)
            print("NET", "CREATED" if made else "EXISTS", net.get_path_name())
            if model.get_editor_property(prop) != net:
                model.set_editor_property(prop, net)
                print("MODIFIED", prop)
        for p in [f"{FOLDER}/DA_{kind}Model"] + [f"{FOLDER}/{n}" for n in nets.values()]:
            unreal.EditorAssetLibrary.save_asset(p, only_if_is_dirty=False)
        print(kind, "bTrained", model.get_editor_property("trained"))
