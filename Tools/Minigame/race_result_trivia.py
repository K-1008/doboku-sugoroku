# 2026-12-24: a proper trivia line on the race result (one line only). Safe to run again.
import unreal
P = lambda *a: unreal.log_warning(' '.join(map(str, a)))
W = '/Game/UI/WBP_RaceResult'
w = unreal.EditorAssetLibrary.load_asset(W)
t = unreal.find_object(None, W + '.WBP_RaceResult:WidgetTree.TxtMsg')
t.modify()
t.set_editor_property('text', unreal.Text('工事の<ruby text="じゅうき">重機</>は、それぞれ<ruby text="とくい">得意</>な仕事がちがいます。場所に合わせて使い分けます。'))
unreal.BlueprintEditorLibrary.compile_blueprint(w)
P('TRIVIA', t.get_editor_property('text'), unreal.EditorAssetLibrary.save_asset(W, False))
