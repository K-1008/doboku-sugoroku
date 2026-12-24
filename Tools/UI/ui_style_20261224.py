"""画面のテイストをそろえる（2026-12-24）: 絵の取り込みと、お知らせの箱・カウントダウン・おわり・ピカピカ・きれい度の差し替え。
コマンドレットで動かす（ゲームやエディタが動いていないとき、C++ をビルドしたあと）。何度動かしてもよい。"""
import unreal, os, sys
R='C:/Users/kinosita/Documents/Unreal Projects/doboroku_dev/'; sys.path.insert(0,R+'Tools/UI')
import mgui as G
WS=unreal.WidgetService; D='/Game/UI/Minigame/'; log=unreal.log_warning
def art():
    ts=[]
    for f in sorted(os.listdir(R+'SourceArt/UI/Pop')):
        if not f.endswith('.png'): continue
        t=unreal.AssetImportTask(); t.filename=R+'SourceArt/UI/Pop/'+f; t.destination_path=D[:-1]; t.destination_name=f[:-4]; t.replace_existing=True; t.automated=True; t.save=False; t.factory=unreal.TextureFactory(); ts.append(t)
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks(ts)
    for t in ts:
        o=unreal.load_asset(D+t.destination_name)
        o.set_editor_property('compression_settings',unreal.TextureCompressionSettings.TC_EDITOR_ICON); o.set_editor_property('lod_group',unreal.TextureGroup.TEXTUREGROUP_UI)
        o.set_editor_property('mip_gen_settings',unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS); o.set_editor_property('never_stream',True); o.set_editor_property('srgb',True)
        log('UISTYLE art %s %s'%(t.destination_name,unreal.EditorAssetLibrary.save_asset(D+t.destination_name,False)))
_obj=G.obj
def _loaded(w,n): unreal.load_asset(w); return _obj(w,n)
G.obj=_loaded
def lin(r,g,b,a=1.0): return G._lin((r/255,g/255,b/255,a))
def panel(w,name,prop):
    o=G.obj(w,name); b=o.get_editor_property(prop)
    b.set_editor_property('resource_object',unreal.load_asset(D+'T_Pop_Panel')); b.set_editor_property('draw_as',unreal.SlateBrushDrawType.BOX)
    b.set_editor_property('margin',unreal.Margin(74/400,74/240,74/400,74/240)); b.set_editor_property('image_size',_v2(400,240)); b.set_editor_property('tint_color',unreal.SlateColor(unreal.LinearColor(1,1,1,1)))
    o.set_editor_property(prop,b)
    if isinstance(o,unreal.Border): o.set_editor_property('brush_color',unreal.LinearColor(1,1,1,1)); o.set_editor_property('padding',unreal.Margin(48,46,48,44))
def tall(w,name,a,b):
    s=G.obj(w,name).get_editor_property('Slot'); l=s.get_editor_property('layout_data'); q=l.get_editor_property('anchors'); m,x=q.minimum,q.maximum
    l.set_editor_property('anchors',unreal.Anchors(minimum=unreal.Vector2D(m.x,a),maximum=unreal.Vector2D(x.x,b))); s.set_editor_property('layout_data',l)
def wide(w,name,a=0.15,b=0.85):
    s=G.obj(w,name).get_editor_property('Slot'); l=s.get_editor_property('layout_data'); q=l.get_editor_property('anchors'); m,x=q.minimum,q.maximum
    l.set_editor_property('anchors',unreal.Anchors(minimum=unreal.Vector2D(a,m.y),maximum=unreal.Vector2D(b,x.y))); s.set_editor_property('layout_data',l)
def rich(w,name,col,ol,size=None,olc=None):
    o=G.obj(w,name); s=o.get_editor_property('default_text_style_override'); f=s.font; f.typeface_font_name='Bold'
    if size: f.size=size
    q=f.outline_settings; q.outline_size=ol; q.outline_color=olc or col; f.outline_settings=q; s.font=f; s.set_editor_property('color_and_opacity',unreal.SlateColor(col)); o.set_editor_property('default_text_style_override',s)
def pop(w,name,scale):
    """TextBlock -> DoborokuPopText of the same name, slot and text (the graph keeps using it as a TextBlock)"""
    o=G.obj(w,name)
    if o.get_class().get_name()=='DoborokuPopText': o.set_editor_property('art_scale',scale); return
    par=o.get_parent().get_name(); sl=o.get_editor_property('Slot'); ld=sl.get_editor_property('layout_data'); au=sl.get_editor_property('auto_size'); z=sl.get_editor_property('z_order')
    keep={k:o.get_editor_property(k) for k in ('text','font','color_and_opacity','justification','visibility','render_opacity')}
    log('UISTYLE remove %s'%WS.remove_component(w,name,False)); n=G.add(w,'DoborokuPopText',name,par); n=G.obj(w,name)
    for k,v in keep.items(): n.set_editor_property(k,v)
    n.set_editor_property('art_scale',scale); s=n.get_editor_property('Slot'); s.set_editor_property('layout_data',ld); s.set_editor_property('auto_size',au); s.set_editor_property('z_order',z)
    try: n.set_editor_property('is_variable',True)
    except Exception: pass
    log('UISTYLE pop %s %s %s'%(name,n.get_class().get_name(),n.get_editor_property('text')))
def refresh(w,names):
    B=unreal.BlueprintService      # the variable nodes still remember the old TextBlock type
    for n in B.get_nodes_in_graph(w,'EventGraph',0,'',False):
        t=str(n.node_title).replace(' ','').replace('_','')
        if any(x.replace('_','').lower() in t.lower() for x in names) or 'VariableGet' in str(n.node_type): B.refresh_node(w,'EventGraph',n.node_id,False)
def done(w): log('UISTYLE done %s %s'%(w.split('/')[-1],G.finish(w)))
def _v2(x,y):
    v=unreal.DeprecateSlateVector2D(); v.set_editor_property('x',x); v.set_editor_property('y',y); return v
BROWN=lin(58,30,12); ORANGE=lin(206,74,0)
def boxes():
    w='/Game/Doboroku/Blueprints/UI/WBP_BridgeMessage'; panel(w,'Panel','background'); wide(w,'Panel'); rich(w,'Txt_Main',BROWN,1); rich(w,'Txt_Sub',ORANGE,1,34); done(w)
    w='/Game/Doboroku/Blueprints/UI/WBP_CPUActionResult'; panel(w,'PanelBorder','background'); wide(w,'PanelBorder'); rich(w,'Txt_Message',BROWN,1); done(w)
    for w in ('/Game/Doboroku/Blueprints/UI/WBP_Quiz','/Game/Doboroku/Blueprints/UI/WBP_PostGoalQuiz2'):
        panel(w,'NoteBorder','background'); n=G.obj(w,'NoteBorder'); n.set_editor_property('padding',unreal.Margin(44,22,44,20)); n.set_editor_property('vertical_alignment',unreal.VerticalAlignment.V_ALIGN_CENTER); tall(w,'NoteBorder',0.150,0.303); rich(w,'TXT_Note',BROWN,1); done(w)
    P='/Game/MiniGames/PipeCleaner/Next/'
    w=P+'WBP_ManholeLine'; panel(w,'Back','brush'); G.canvas(w,'Panel',0,-60,940,140,(0.5,1.0),(0.5,1.0)); G.canvas(w,'Back',0,0,940,140); G.canvas(w,'Txt',0,34,940,90); G.text(w,'Txt',46,(58/255,30/255,12/255,1))
    t=G.obj(w,'Txt'); f=t.get_editor_property('font'); q=f.outline_settings; q.outline_size=1; q.outline_color=BROWN; f.outline_settings=q; t.set_editor_property('font',f); done(w)
    w=P+'WBP_PipeCleanGauge'; G.image(w,'Img_Back',D+'T_Pop_GaugePlate',660,78); b=G.obj(w,'Img_Back').get_editor_property('brush'); b.set_editor_property('tint_color',unreal.SlateColor(unreal.LinearColor(1,1,1,1))); G.obj(w,'Img_Back').set_editor_property('brush',b); G.obj(w,'Img_Back').set_editor_property('color_and_opacity',unreal.LinearColor(1,1,1,1))
    rich(w,'Txt_Label',unreal.LinearColor(1,1,1,1),4,28,lin(10,22,60)); t=G.obj(w,'Txt_Label'); t.set_editor_property('text','きれいさ'); t.set_editor_property('justification',unreal.TextJustify.CENTER); G.canvas(w,'Txt_Label',18,22,152,50); done(w)
def pops():
    w='/Game/MiniGames/PipeCleaner/Next/WBP_FlowBanner'; G.canvas(w,'Panel',0,-40,1200,480,(0.5,0.5),(0.5,0.5)); o=G.obj(w,'Img_Back'); o.set_editor_property('render_opacity',0.0)
    b=o.get_editor_property('brush'); b.set_editor_property('draw_as',unreal.SlateBrushDrawType.NO_DRAW_TYPE); o.set_editor_property('brush',b)   # the outline of a rounded box ignores the opacity
    pop(w,'Txt_1',1.0); pop(w,'Txt_2',1.0); G.canvas(w,'Txt_1',0,0,1200,310); G.canvas(w,'Txt_2',0,300,1200,160); refresh(w,('Txt_1','Txt_2')); done(w)
    w='/Game/MiniGames/BridgeInspection/Next/WBP_NextBridge'; pop(w,'Txt_1',1.0); pop(w,'Txt_2',1.0); G.canvas(w,'Txt_1',160,340,1600,270); G.canvas(w,'Txt_2',160,585,1600,160); refresh(w,('Txt_1','Txt_2')); done(w)
    w='/Game/MiniGames/BridgeInspection/UI/WBP_BridgeInspectHUD'; pop(w,'Txt_End',1.15); G.canvas(w,'Txt_End',360,300,1200,380); refresh(w,('Txt_End',)); done(w)
    for w in ('/Game/MiniGames/BridgeInspection/UI/WBP_BridgeInspectCountdown','/Game/MiniGames/PipeCleaner/UI/WBP_PipeCleanerCountdown'): pop(w,'Txt_Number',0.85); refresh(w,('Txt_Number',)); done(w)
    w='/Game/UI/WBP_Countdown'; pop(w,'CountdownText',0.85); done(w)
if '-skipart' not in unreal.SystemLibrary.get_command_line(): art()
boxes(); pops(); log('UISTYLE ALL')
