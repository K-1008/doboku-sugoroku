"""T_Loading_Result.png（結果発表の前の準備中画面）を取り込み直す（コマンドレットで動かす。ゲームやエディタが動いていないとき）"""
import unreal
P='C:/Users/kinosita/Documents/Unreal Projects/doboroku_dev/Saved/ChatRoles/loading_tips/out/T_Loading_Result.png'
A='/Game/Doboroku/UI/LoadingTips/T_Loading_Result'
o=unreal.load_asset(A); keep={k:o.get_editor_property(k) for k in ('lod_group','compression_settings','mip_gen_settings','never_stream','srgb')}
t=unreal.AssetImportTask(); t.filename=P; t.destination_path='/Game/Doboroku/UI/LoadingTips'; t.destination_name='T_Loading_Result'; t.replace_existing=True; t.replace_existing_settings=False; t.automated=True; t.save=False
f=unreal.TextureFactory(); t.factory=f; unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
o=unreal.load_asset(A)
for k,v in keep.items(): o.set_editor_property(k,v)
unreal.log_warning('RESULTCARD %s %s %s'%(o.blueprint_get_size_x(),keep,unreal.EditorAssetLibrary.save_asset(A,False)))
