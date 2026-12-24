## 1.32 直近の作業（2026-12-24 昼）: ミニゲームの設定・丸ゴシック・いただいた絵

- 4つのミニゲームの難しさと時間を「プロジェクト設定 → ゲーム」で変えられるようにした（`DoborokuMinigameSettings`、`DoborokuTunnelSettings`）。始めの値は今までの遊びと同じ。
- 文字を M PLUS Rounded 1c の太字に変えた（`Tools/UI/round_font.py`・`round_font_widgets.py`）。行の高さはゲームの始めに `DoborokuUIFit.cpp` で直す。
- レース：依頼者の Gemini の絵（舗装・雪道・看板の台紙・4つの地面の絵・旗）と、組み立てた物（雪の木・水たまり・柵・ゲート・土管・雪玉）を入れた。台本は `Tools/Minigame/gemini_art_1224.py`・`race_pictures.py`・`race_props.py`。
- 町：工事用フェンス・矢印板・点滅灯の柵・段ボール・ごみ袋を置いた（`Tools/Minigame/town_props.py`、ラベル `TP_`、走らせるたびに作り直す）。工事の所の物は、その建物ができると消える。
- 下水道の始まりのマンホールを作り直した（`manhole_art.py`・`manhole_build.py`）。
- トンネルほり：遊んでいる間の順位の表示をなくした（位置は上の帯だけ。順位は結果で初めて分かる）。
- 防災メニューの「しゅうふくが先」、グレードアップの丸いアイコンの位置を直した。
- 音：依頼者の音（効果音33個とトンネルほりの曲「2_Low」）を組み込んだ。元は `SourceArt/Audio/Minigame1224`（出どころは中の README）、取り込みは `Tools/Audio/import_1224.py`。
  - トンネルほり＝ほる・わく・くずれる・加速、下水道＝ヘドロ、レース＝当たった物ごとの音（`WatchRaceHits`。BP_RaceMachine の CutSpeed の足音は音量0にした）、建設＝施設ごとの工事の音（`UDoborokuAudioDirector::WorkSite` の表）。
  - 曲がなかった2つの場面に自作の曲を足した（`Tools/Audio/make_bgm.py`、素材なしの計算だけ）：災害の演出＝BGM_Board_Disaster、町の振り返り＝BGM_Town_Finale。
- **1P のコントローラーのA：配布用の exe だけサイコロが振れなかったのを直した**（Debug Key ノードは Shipping で消える。`DoborokuDiceTurnWidget`）。配る exe は `Packaged_1224f`。1223b〜1224e は配らない。
- 設定画面の下の操作案内を、左右のボタンに重ならない大きさにした。録画用に `-DoborokuMenuHold=<秒>`（メニューを開いたままにする）を足した。
- 変える前の控え：`C:\doboroku_backup\before_settings_20261224`・`before_font_20261224`・`before_props_20261224`・`before_manhole_20261224`・`before_pictures_20261224`。

## 1.31 直近の作業（2026-12-24）: ノートPCで動かした後の指摘

- 7ターンの最後が変だった原因は2つ。(1) ラウンドの最後の人が動いている間に、上の表示と曲が次のラウンドのものになっていた → `GetShownRound` で直した。(2) 振り返りの最初のせりふが、ゴールしていない人がいても「ぜんいん ゴールだ！」だった。
- 最後の人がミニゲームに止まると「第Nターン スタート！」が出なかったのも直した（`WatchTurnCutin`）。
- レース：回るダンプと転がる土管を追加（障害物10種類）。遊び方の絵の②に「すすむ・まがる」の操作を入れ、走り始め15秒の案内の字を大きくした。結果は8秒で自動で進む。
- 操作の案内：始めと、しばらく押していないときだけ出る。十字ボタン・スティック・矢印キーは絵。Xbox のときは LB・RB・RT（実物は未確認）。
- 準備中：次の画面の曲は、準備中の画面が外れてから鳴る。結果発表の前だけ専用の絵。曲の大きさをそろえた。
- 町の振り返り：「つぎへ」「スキップ」を吹き出しの中に入れ、見出しを「ふりかえり」にした。
- 操作の案内の見た目を、ゲームの札と同じクリーム色・オレンジの枠・太い紺の字に作り直した。レースは1つの動きにボタン1つだけ。キーボードの人にはキー、コントローラーの人にはボタンだけが出る。
- レース：反対に走ると、その人の画面に「ぎゃくむきだよ！　もどろう」が出る（`UDoborokuMinigameExtras::TickWrongWay`）。
- 橋の点検の遊び方の絵に操作を入れ、後付けの黒い箱をやめた。クイズの案内は1行にし、問題文を箱の端から離した。
- 16:10 の画面（1280×800）で、ミニゲームの結果の下が鏡のように折り返していたのと、準備中の上下の帯の色を直した。
- 軽い画質で、最終結果の台と人の右側が真っ黒だったのを、補助の光 `ResultFillLight` で直した。
- 橋の点検の点の字を、白い字＋その人の色のふちにした。下水道の始まりの札と操作の案内の重なりを直した。
- レース：残り時間が急に15秒になったとき、まだ走っている人に「もうすぐ おわり！　いそいで！」が出る。
- 配る exe は `Packaged_1224a`（zip は `C:\doboroku_backup\exe\doboroku_1224.zip` と Box の `20261223_exe`）。人数・モード・CPUの強さ・画面の大きさ・画質を変えた通しプレイの記録は `Saved/ChatRoles/log_lead.md`。
- 橋：渡る駒を 350 右へずらし、アーチの柱と重ならないようにした。
- 変える前の控え：`Saved/Backup_docs/race_moving_20261223/`、`Saved/Backup_docs/round_shown_20261224/`。

## 1.30 直近の作業（2026-12-23）: ミニゲーム3種の新しい版と、依頼者の9点の直し

- 詳しい記録は `Saved/ChatRoles/log_lead.md`（役ごとの記録は同じフォルダの `log_*.md`）、確認用の画像は `Saved/ChatRoles/確認用/`、控えの場所は `Saved/ChatRoles/backup.md`。2026-12-23 の夜に、このPCの中だけへコミット（プッシュはしていない）。
- ①橋の点検・下水道・重機レースの新しい版（`*_Next`、`Lvl_RaceSwap`）を本番に入れた。古い版は残してある。
- ②下水道：45秒。ヘドロ3体（C++ `DoborokuSewerSlime`、当たると −2点と1.5秒停止、水が流れている間と後4秒は止まる）。
- ③操作の案内：C++ `DoborokuKeyGuide`。最後に使った機器に合わせて、コントローラーかキーボードの操作を出す。決定はスペースとエンターのどちらでも可。
- ④建設の音：せり上がる間も鳴るようにした（`DoborokuBuiltSwitch`・`DoborokuBridge`）。
- ⑤つよいCPU：防災は擁壁→水門→耐震住宅→橋の耐震、建設はダム→橋→下水処理場→堤防→道路の順。ルールに断られたら次の候補を試す（`DoborokuGameLibrary`）。
- ⑥橋と両岸の道の中心をそろえた。マスのルートと車道が交わる所に横断歩道（`RouteCross_*`）。壊れた橋の床を上げ、マス2の近くの車道のコーンを歩道へ移した。
- ⑦準備中の豆知識カード16枚：`/Game/Doboroku/UI/LoadingTips/T_Tip_01`〜`16`、作る台本は `Saved/ChatRoles/loading_tips/make_tips.py`。足すときは T_Tip_17〜30 の名前で入れるだけ。
- ⑧人数選択：絵を押しても選べる（矢印も残した）。CPU の強さの初期値は「やさしい」。
- 重さ（内蔵GPU、1280×720、かるい）：盤面81・レース154・下水道173・橋の点検329コマ。
- 影は「とてもかるい」でも残す（依頼者の決定）。
- 併用：設定「1P の そうさ」を「キーボード」にすると、人が2人以上のゲーム中だけ、コントローラーの1台目が2P、2台目が3Pになる（C++ `DoborokuPadSeat`。初期値は「コントローラー」＝今までと同じ）。実物のコントローラーではまだ確かめていない。
- 操作の案内（ミニゲーム中）：前は画面の下の真ん中に1つだけで、2P（3〜4人なら3Pと4P）の画面にかぶっていた。1人ずつの画面の左下に、その人の機器の分だけを出すようにした（C++ `DoborokuKeyGuide` の `ShowPanes`）。橋の点検は左下にコントローラー、右下にキーボード。
- 下水道：カメラのすぐ前の小物はその人の画面でだけ消し、壁ぎわでも車が画面に残るようにした（C++ `DoborokuSewerSlime`）。
- 起動直後を軽くした：説明画面で引く距離 98,772→55,000（`BP_BoardCamera.ExplanationZoomDistance`）、準備中のカードは引っかかりが収まるまで出す、内蔵GPUの初回は「とてもかるい」から始めて余裕があれば上げる。
- レース開始の直前に、使っていない「重機を選ぶ」画面（`WBP_Draft`）が一瞬見えていた → `BP_GM_RaceSwap` の BeginPlay で透明にした（前の版のレースはそのまま）。
- マニュアル（企業の方・会場の係の方向け、A4 8ページ）：`Docs/マニュアル/土木すごろく_マニュアル.pdf`。文は同じフォルダの `manual.html`、作り直しは `python Docs/マニュアル/build_manual.py`。Xbox を実物で確かめたら、`<!--XBOX-->` の「実物での確認を進めています。」を消す。
- 新しい exe：`Packaged_1223b`（配る用）と `PackagedDev_1223b`（確認用）。zip は `C:\doboroku_backup\exe\doboroku_1223b.zip` と Box の `20261223_exe`。内蔵GPUで人間2人・7ターンを完走（盤面 約75～87、レース 約135、下水道 約190、橋の点検 約340コマ）。初回起動の始まってすぐの一番長い止まりは 227→43ミリ秒。
- コミットに入れていない物：`Content/Prototype/RaceSwap/RS_*`（外部素材の材質の写し。.gitignore に追加）、exe のフォルダ、直下の空ファイル `mxs.py`（出どころ不明）。
- 未確認：Xbox コントローラーの実物（2026-12-27 に依頼者と確かめる予定）、学校のノートPCでの今日の直し。

## 1.29 直近の作業（2026-09-29 16:15）: 実行ファイル版（exe）の作成とパッケージ版だけで起きる不具合の修正

- exe：`Tools/Package/package_game.ps1` → `Packaged/Windows/doboroku_dev.exe`（Shipping、1.9 GB）。手順と注意は `提出用/引継ぎ_提出用作業.md` 9章、罠は `Docs/GOTCHAS.md` の末尾2項目。
- ①**exe が起動直後に必ず落ちていた**：`BP_BoardCamera.GetCameraSettings` に同名の入力と出力（OutPitch 等×2）。PIE では動くがパッケージでは `execLocalOutVariable` で null。新関数 `ReadCameraSettings`（出力 Pitch/Yaw/Distance/FollowSpeed、中身は同じ）を作り、呼び出し2か所（BP_BoardCamera EventGraph、WBP_DebugSettings Construct）を付け替え、旧関数を削除。全103 BP を走査し、同じ壊れ方は他に無し。
- ②`DoborokuHouseLot.cpp` の `RerunConstructionScripts()` を `#if WITH_EDITOR` で囲んだ（ゲーム用ビルドのコンパイルエラー）。
- ③**Nanite 用の設定が無いマテリアル5つ**（MM_MasterSimple、BluBlu の MM_Atlas、CC/M_Roads_Dark、Cartoon の M_Emissive、M_RockSolid）に `used_with_nanite` を入れた。1.26 ④の Nanite 化で使われ始めたもの。エディタでは自動で補われるが、パッケージ版では灰色の既定マテリアルで描かれていた。**今後メッシュを Nanite 化したら、パッケージ版のログの `missing usage flag Nanite` を確認すること。**
- ④`Config/DefaultGame.ini` に、C++ が文字列パスで読む素材のフォルダを `DirectoriesToAlwaysCook` として18件追加。
- 確認：5マップを Development 版で単独起動して落ちない・Nanite 警告なし。Shipping 版は60秒落ちない。**通しプレイと見た目は未確認**（PC ロック中）。

## 1.26 直近の作業（2026-09-29）: 負荷軽減（見た目を変えない処理の削減／初回のカクつき対策）

- 計測：`Tools/Perf/perf_probe.py`（PIE の Tick で、条件を1つずつ切り替えて Game/描画/GPU の ms を平均し、直前直後の基準との差を出す。`run(P.FOCUS_CONDITIONS)` / `run(P.AB_CONDITIONS)` → `Saved/Perf/probe_done.txt`）。RTX 4070 SUPER・盤面の画面で約105fps。重い順に Lumen（描画4.4ms）、動的な影（2.9ms）、通常メッシュ（1.2〜2.5ms）、人型メッシュ（1.0〜1.8ms）。
- ①住民 NPC（C++ `DoborokuResidentNPC`）：画面外ではアニメーションを計算しない（`OnlyTickPoseWhenRendered` ＋ `bUseScreenRenderStateForUpdate`）。T ポーズ対策に BeginPlay で1回だけポーズを計算。歩かない住民は画面外で Tick を0.2秒おき（`OffscreenTickInterval`）。PIE で画面外10人の骨が止まっていること、手の高さが T ポーズでないことを確認。
- ②町の車（C++ `DoborokuAmbientTraffic`）：走行の計算は毎フレーム、画面外の車の位置の反映だけ0.1秒おき（`OffscreenMoveInterval`）。盤面ルートの車 `DoborokuRouteTraffic` は触っていない。
- ③影：`Tools/Perf/shadow_trim.py` で、地面に敷いた物（タイル・道路・舗装・マンホール等）1,322個と小物（高さ330以下・幅900以下）201個の影を切った。災害で転がる岩（Landslide_/Quake_Rubble）は残した。控え `Tools/Perf/shadow_trim_backup.json`、`restore()` で戻る。
- ④Nanite：`Tools/Perf/nanite_dupes.py` で、8個以上置かれた不透明・WPO なしのメッシュ21種（SM_road_009、ベンチ、茂み、消火栓、ポスト、ゴミ箱、小石、マンホール等）を Nanite 化。建設グレードアップの光るふち（オーバーレイ）は Nanite では描かれないので、その対象（歩道タイル Tiles_09/01、マスの台座、Plane、Cube、施設）は外した。控え `nanite_dupes_backup.json`、`restore()` で戻る。
- 効果（同じ PIE 内で元の動作に戻して比較）：影 描画0.2ms、車 Game0.45ms、住民 Game0.1ms 程度。このPCの盤面の画面では計測のばらつき（±0.3ms）と同程度で、効いてくるのは低性能PCや町が広く映る場面。
- ⑤初回のカクつき（PSO）：C++ `ADoborokuPSOWarmup`（レベルの `PSO_Warmup`、System フォルダ）＋ ini（`r.PSOPrecaching` 等、パッケージ設定の共有シェーダーライブラリ）。中身は `Tools/Perf/pso_warmup.py` の `build()`。**エディタでは動かない仕組みなので、効果はパッケージ版でのみ確認可能（未確認）**。手順と任意の PSO キャッシュ記録は `Docs/負荷軽減_PSOキャッシュ手順.md`。

## 1.28 直近の作業（2026-09-29 夕方）: 【74】右のマスルートの色をそろえる／CPU の再学習

- ①右のマスルートの色：`M_Tile_Route` を、`Route_Walk_14〜27` だけでなく、**`Route_Walk_06〜13` と、セルの下の台 `CellPad_14/15/19/20/21/22`（どれも x が -3000 より小さい）にも適用**して、途中から色が変わらないようにした（合計 28 アクターが `M_Tile_Route`、保存済み）。`Route_Walk_00〜05`（`left` の側）と `CellPad_01/05`（スタート側）、砂利の道は、元のまま。元に戻すなら、その28個を `M_Tile_1_Dark` に戻す。エディタの表示で、右から中央のルートが一続きの砂色になっているのを確認した。
- ②CPU の再学習（`Docs/模倣学習CPU_運用手順.md` の手順どおり）：
  - データ：`Saved/ImitationLearning/Logs/` の8局（人間1人＋CPU3人。`validate_logs.py` は 8局とも異常なし、除外0）。学習に使える判断は、**建設 13件（5局）・防災 12件（7局）**（選べる手が1つだけの判断は読み飛ばした）。
  - 学習：`T.start(iterations=3000, use_all=True)` → `T.finish()` → `T.evaluate()` を建設・防災で実行し、`DA_ConstructionModel`・`DA_PreventionModel` と `NN_*`（6つ）を上書き保存した。学習は約30秒ずつ。
  - **最初の2回は `Error sending policy to trainer: Communication timeout` で始まらなかった**（PyTorch の初回読み込みの時間切れ。原因の特定はしていない）。3回目から始まり、防災も1回で始まった。
  - 評価：**学習に使った対局で採点しただけ**（建設は1判断で一致1/1、ランダムの期待値 0.17。防災は3判断で3/3、期待値 0.44。違法手 0、推論失敗 0）。データが少なすぎて、評価用に分けた採点は意味がないので、していない。
  - 動作確認（PIE、`doboroku.ImitationCPUNoise 0` で一番選びそうな手を毎回選ぶ状態、CPU に毎回コイン8）：8回のうち、最初の2回は建設（下水処理場、ダム）、残りの6回は「何もしない」だった。**「つよい」は、数回建てたあとは何もしなくなる傾向がある。**（元のデータの、人間が建てた回数が少ないため。）
  - `Config/DefaultEngine.ini` の `doboroku.ImitationCPU=0` の行を消した（控えは `Saved/Backup_req73/DefaultEngine.ini`）。**次にエディタを起動すると、学習済み CPU が既定（1）で使われる。**現在動いているエディタは、テストで `doboroku.ImitationCPU 1` にしたままなので、すでに学習済み CPU。
  - 未確認：通しで遊んだときの CPU の強さ・自然さ、防災マスの CPU の動き、データが少ないことによる偏り（同じ建設を続ける／何もしない）。人間の対局を増やして、同じ手順で作り直すのがよい。

## 1.27 直近の作業（2026-09-29 午後）: 【73】グレードアップの道路舗装の音／マスルートの色／ゴール後クイズの開始をコイン・ポイントの反映のあとにする

- 控え：`Saved/Backup_req73/`（`DoborokuScorePopupWidget.cpp`、`DoborokuBuiltSwitch.cpp/.h`）。C++ のビルド成功。
- ①グレードアップの道路舗装：ローラーがもう一度走る間（`TickUpgrade` の case 1、動き出しは 0.3 秒後、走行は建設の 1.4 倍の速さ）、建設と同じ `RoadPaving` の音を鳴らし、走り終わりで 0.5 秒で消す（`UpgradeRollerSE`）。PIE のログ：鳴り始めから止まるまで 4.7 秒（ゲーム内の2倍速のとき）、止まった直後に既存のグレードアップ音。走行が 16.7 秒の音より短いので、音は途中で薄れて切れる。
- ②マスルートの色：マスルートの下地は `Gravel_*`（49枚、`MI_GravelRoad`）。`Route_Walk_*`（28枚）は歩道と同じ `M_Tile_1_Dark` の別物だった（最初にこちらを変えたが、元に戻した）。`MI_GravelRoad` は舗装前の土の道（`Town_DirtRoad_*` など）とも共有なので、専用の `/Game/Doboroku/Map/Materials/MI_GravelRoad_Route`（親 `MI_GravelRoad`、`ColorLight` (0.150, 0.078, 0.040)、`ColorDark` (0.048, 0.021, 0.010) = 元の薄茶より赤みのある茶色）を作り、`Gravel_*` 49枚、`CellPad_01_Dirt`、`CellPad_05_Dirt`、`Patch_GravelFill` の、元の素材の枠だけ差し替えた（合計 52 アクター、保存済み）。元に戻すなら、この52個の素材を `MI_GravelRoad` に戻す。色は `MI_GravelRoad_Route` の2つの値で調整できる。
- ②の直し（ユーザーの指摘「変えてほしかったのは右のマップ」）：**上の②（砂利の道を変えた）は場所が違っていた。元に戻した**（52個を `MI_GravelRoad` に戻し、`MI_GravelRoad_Route` は削除）。
  - このレベルの町は、名前で `left`（x が +15000〜+46000。スタートの側、砂利の道がある）・`center`・`right`（x が -36000〜-24000）に分かれている。**「右のマップ」＝ `right` ＝ x が負の側**（カメラが +Y を向くと、画面の右が -X になる）。
  - その側のマスルートは `Route_Walk_*`（1600×4400 ほどの帯状のタイルが、セルの下を通って続く。一時的に強い色を付けて、これがルートの帯だと確かめた）で、素材が周りの歩道（`Town_Sidewalk_*`）と同じ `M_Tile_1_Dark` だったので、冷たい灰色の周りに埋もれていた。
  - 直し：`M_Tile_1_Dark` を複製した `/Game/Doboroku/Map/Materials/CC/M_Tile_Route`（Nanite 対応の設定つき）を作り、`RouteTint` を（R 1.8, G 1.2, B 0.6）にした。この素材は `Route_Walk_14`〜`27`（x が -15000 より小さい14枚）だけに適用（保存済み）。**色を掛ける量が1より大きいのは、この素材の基本の色が暗く（明るさ 0.062）、1より小さい値ではほとんど変わらなかったため。**
  - 元に戻すなら、この14枚の素材を `M_Tile_1_Dark` に戻す。範囲を広げるなら `Route_Walk_00`〜`13`（`center`〜`left`側）にも同じ素材を付ける。色は `RouteTint` の値で調整できる。
- ③ゴール後クイズがコイン・ポイントの反映より先に始まる：
  - 原因：`BP_DoborokuGameState.TryStartPostGoalQuiz` は、`bPostGoalQuizQueued` を立てて 0.4 秒待ち、一瞬だけ下げて `IsTurnInputBlocked` を見て、空いていれば開始する。一方、得点のポップアップ（`DoborokuScorePopupWidget`）は、手番が空いている（`IsTurnBusy` = `IsTurnInputBlocked` から自分の旗を除いたもの）ときにしか始まらない。`bPostGoalQuizQueued` が `IsTurnInputBlocked` に入っているので、待っている間は「手番が忙しい」と見なされ、ポップアップが始まれない。旗が下がる一瞬に、開始判定が先に通ってクイズが開き、その間ずっとポップアップは待たされていた。
  - 直し（C++ のみ）：`IsTurnBusy()` で `bPostGoalQuizQueued` も一時的に外して判定する（表示中の旗 `bScorePopupBlocking` は元から外していた）。ポップアップが先に始まり、その間 `bScorePopupBlocking` が立つので、開始判定は待ち続け、終わってからクイズが始まる。Blueprint は変えていない。
  - 確認（PIE）：`TryStartPostGoalQuiz` を呼び、コインを +3 した。記録の時系列は、`queued`=真のまま `popup`=真（ポップアップが先に始まった）→ 約3.3秒後に `popup`=偽 → 0.3秒後に `queued`=偽（クイズ開始の判定）。
  - 未確認：実際に「ゴール済みが出たラウンドの、ゴールしていない最後の1人の手番」を通した遊び（ゴール済みの状態を Python から作れなかったので、待ちの仕組みだけ確かめた）、クイズの参加者がいる場合の実際の画面。

## 1.26 直近の作業（2026-09-29 午後）: 【72】道路舗装の音（ローラーが走る間）／結果画面の拍手の音

- 素材（ユーザーが用意）：`SourceArt/Audio/BGM_mp3/道路舗装.mp3`、`Applause02-mp3.zip`（Long／Mid／Short／Far の6種）。
- 取り込み先（SoundWave、`SC_SE`）：`/Game/Audio/SE/Board/SE_Board_RoadPaving`（16.69秒）、`/Game/Audio/SE/Result/SE_Result_Applause`（Applause02-1(Long)、18.49秒）。拍手は、結果画面の駒の拍手が**止まらずに繰り返す**（`PlayResultAnimation` が `Clap` を無限ループにする）ので、一番長い Long を選んだ。Mid・Short は取り込んだあと削除した。Far の3つは取り込んでいない。
- C++（ビルド成功）：`DoborokuAudioDirector` に `EDoborokuSE::RoadPaving`（鳴らし続けて `StopPavingSE` で止める。地震の音と同じ作り）と `ResultApplause` を足した。`DoborokuBuiltSwitch` の、ローラーで舗装する場面（`TickShow` の case 1）で、ローラーが動き出す瞬間に鳴らし、走り終わったら 0.5 秒で消す（`DestroyRoller` の呼び出し側でも止める）。フィナーレの道路舗装の場面（ローラーは走らない）と、グレードアップのローラーには付けていない。
- Blueprint：`BP_ResultGameMode.StartClapping` の先頭に `DoborokuAudioDirector::PlaySE(Kind=ResultApplause)` を足した（コンパイル済み・保存済み。控えは `Saved/Backup_sfx/`）。**Blueprint の `PlaySound2D` の `Sound` ピンにアセットを Python から直接入れることはできなかった**（`set_node_pin_value` は True を返すが空のまま）ので、C++ 側の種類を足す方式にした。
- 確認（PIE、ログ）：道路舗装は 03:58:25.3 に鳴り始め、03:58:39.7 に止まった（走行 14.4秒。音は16.7秒なので、終わりの約2秒は薄れて切れる）。拍手は、結果画面が出て 12秒後（`RankAnimHoldTime`）の `StartClapping` で鳴った（`SE_Result_Applause`）。
- 未確認：耳で聞いた音量・つながり（ログで鳴る時刻だけ確認）、走行が音より長くなるとき（音は最後まで鳴って止まる）。
- 罠：この C++ のファイルは改行が CRLF のため、複数行の `old_string`（改行をまたぐ置換）は一致しない。1行で置換するか、1行の目印の前後に足す。

## 1.25 直近の作業（2026-09-29 午後）: 【71】建設音の位置／道路舗装は無音／重機レースのゴール時の順位表示

- 変えたもの：C++（`DoborokuTownFinale.*`、`DoborokuBuiltSwitch.cpp`、ビルド成功）、Blueprint `/Game/Blueprints/BP_GoalTrigger`（コンパイル済み・保存済み）。控えは `Saved/Backup_finale/`（`BP_GoalTrigger.uasset`、`DoborokuBuiltSwitch.v2.cpp`）。
- ①フィナーレの建設音：施設が立ち上がり始めた瞬間ではなく、カメラが着いてから `BuildSEDelay`（0.9秒、`ADoborokuTownFinale` のプロパティ）あとに鳴らす。
- ②道路舗装は建物ではないので、建設音を鳴らさない（無音）。フィナーレと、通常の建設演出（`DoborokuBuiltSwitch` のローラー舗装の完了）の両方。ほかの施設は変えていない。別の効果音に替えるなら、音のファイルが要る。
- ③重機レースの重機の選び方（調べただけ、変更なし）：第1ラウンドの順番はランダム。第2ラウンド以降は、前のラウンドの着順の**下位から**（最下位 → … → 1位）。C++ `OrderRaceDraftByLastRound` が `PickOrder` を並べ替える。1人ずつ順番に選び、同じラウンド内で同じ重機は選べない。1人の制限時間は `BP_GS_Race.StartTurn` の `PickTimeRemaining` = **7秒**（仕様書 v1.1 の「5秒」とは違う）。時間内に選ばないと残りからランダム。CPU は自分の番で即座に選ぶ（強さで、ランダム／50%で最速／必ず最速）。
- ④重機レースで、ゴールした瞬間に2台とも「2位」と出た：
  - 原因（推定。画面では再現できていない）：`BP_GoalTrigger` が、ゴール枠に重なるたびに `ShowGoalCelebration(Rank = FinishOrder の長さ)` を呼んでいた。登録は1回だけ（`RegisterFinish` が登録済みを弾く）だが、表示は毎回呼ばれ、しかも順位を「その時点のゴール済みの人数」で決めていた。重機が複数の部品で枠に重なる／出入りして再び重なると、1位の車の表示が、あとから入った車の数を含んだ「2位」に上書きされる。
  - 直し：(1) `Contains(FinishOrder, PlayerIndex)` が true（登録済み）なら何もしない分岐を、`Cast To BP_GS_Race` の直後に足した。(2) `Rank` を、`Find(FinishOrder, PlayerIndex) + 1`（自分の着順）にした。時間切れ側（`ForceFinishRemaining`）は、登録の直後に長さを読むので順位は合っており、変えていない。
  - 順位は `FinishOrder` に1人ずつ入るので、**同率は起きない**（同時にゴールしても、枠の処理が先の車が上）。結果画面の順位は、合計点が同じなら同順位で表示され（1位・2位・2位・4位）、盤面に返す順位は 最後のレースの着順 → くじ の順で決まる（`ComputeFinalRanks`）。
  - 確認：PIE で2台を同時にゴール枠へ移した。`FinishOrder` に1人ずつ入り、表示の順位も合った。**二重に重なる場面そのものは再現できていない**（ラウンドが進んでしまう）。

## 1.24 直近の作業（2026-09-29 昼）: 【70】全員ゴールのあとの「まちのふりかえり」演出

- 依頼：全員ゴールから結果発表への遷移が簡素なので、建てた建物で災害を防げたこと・町のビフォーアフターを見せたい。ナレーターは、マス説明の現場監督UI（`WBP_TileExplanation`）を使う。
- 遷移の流れ：`RunRoundEndSequence` → `FinalizeGameResults` → `OnGameEnd` → `BP_DoborokuGameMode.OnGameEndHandler` → `WaitGameEndPresentation`（他の演出が終わるまで0.3秒ごとに待つ）→ `bGameEndPending` → `SaveResultsToGameInstance` → 1.5秒 → `L_Result`。
- 作ったもの（C++、ビルド成功）：
  - `DoborokuTownFinale.h/.cpp`：`UDoborokuTownLog`（防いだ災害の記録。GameInstance のサブシステム。GameState の `DisasterEventCount` が増えたとき `LastDisasterDamageType` / `DisasterDefendedScratch` / `DisasterDefenderPlayerNumScratch` を読んで数える）、`ADoborokuTownFinale`（演出本体。実行時に生成）、`UDoborokuTownFinaleLibrary::TownFinaleShouldHold(bTurnBlocked)`。
  - `DoborokuBuiltSwitch`：`FinaleHold` / `FinaleShowBefore` / `FinaleReveal` / `GetFinaleCamera` を足した（建設演出の中身は変えていない）。
- Blueprint：`BP_DoborokuGameMode.WaitGameEndPresentation` の、`IsTurnInputBlocked` とブランチの間に `TownFinaleShouldHold`（入力は既存の「Blocked AND 60秒未満」）を差し込み、ブランチの条件をその戻り値にした。コンパイル済み・保存済み。控えは `Saved/Backup_finale/`。
- 演出の流れ：導入 → 建てた施設ごと（道路舗装・堤防・橋・下水処理場・ダム・水門・擁壁・建物の耐震補強・橋の耐震補強。カメラが寄る、町は「はじめ」の姿から施設がせり上がる、建てた人の名前と効果の文）→ 防いだ災害（多い順に最大3つ）または防げなかったときの前向きな一言 → 町全体 → 結果画面。A・Enter・Space・クリックで次の場面へ。
- 罠：**盤面のレベルはミニゲームのたびに読み直され、`DisasterEventCount` は復元されない**（GameInstance の Saved* に入っていない）。防いだ災害の記録を GameState に持たせず GameInstance に持たせたのはこのため。新しいゲームの始まりは「建てた施設が1つもなくなった」ことで見分けて記録を消す。
- 罠：ゲームの高速モード（`DoborokuDiceTurnWidget::UpdateCPUFastMode`、CPU の番は2倍）が、ゲーム終了時にかかっていることがある。演出の最初に `SetGlobalTimeDilation(1)` を入れた（入れる前は演出が半分の長さで進んだ）。
- 罠：PIE で盤面のルールを触るテストは、`gs.call_method("BuildMajorConstruction", (player, index, row))` / `BuildDisasterPrevention` / `TriggerDisaster` が使える（GameState の配列は Python から直接は書けない）。
- 確認したこと（PIE、ビルド2回目）：全施設を建て、災害を3回起こして演出を通した（吹き出し・ふりがな・カメラ・せり上がり・防いだ災害の場面）。`OnGameEndHandler` を呼んで、災害の演出 → フィナーレ → 結果画面の遷移も確認した。
- 未確認（最初の版）：A ボタン（Pro コントローラー）で場面を飛ばせるか。実際にゴールして終わるまで通した遊び。施設が少ないとき。最長（施設9つ＋防いだ災害3つ）で約45秒かかる（`ADoborokuTownFinale` の時間の値で短くできる）。

### 【70】の直し（ユーザーの指摘、同じ日の午後、ビルド3回目）
- **吹き出しが3行になり3行目がはみ出た** → 原因：「誰が建てた」の1行に、効果の文を2行（`\n` 入り）で足していたため。全ての文を2行（1行目＝誰が何を、2行目＝効果）に作り直した。吹き出しの幅は約35字なので、各行は 25 字ほどまでにした。
- **ふりがなを全ての漢字に振っていた** → 小4以降で習う漢字（と学校で習わない漢字）だけに振る。1〜3年の漢字（道・車・走・大雨・水・川・通・橋・下水・水門・回・発表 など）は振らない。例：街・堤防・道路舗装・下水処理場・擁壁・耐震補強・建物・地震・氾濫・逆流・崩・損傷・施設・防災・成果・結果・便利・変 には振る。**文を足すときも同じ決まり。**（表は `DoborokuTownFinale.cpp` の `GFacilityName` / `GFacilityEffect` / `GDisasterName`。`RB("漢字","よみ")` で振る。）
- **画面左下の「1Pのばん／サイコロを振る」が写る** → 演出の間、`UDoborokuDiceTurnWidget` と `WBP_TurnHUD_C` を Collapsed にする（0.5秒ごとにもう一度隠す）。
- **スキップ**：A・Enter・Space・クリック＝次の場面へ、**X（Xボタン／Xキー）＝演出全体をスキップ**（町は全施設が建った姿のまま、結果画面へ）。画面右上に「Aボタン：つぎへ　Xボタン：スキップ」を出す（Slate を `GameViewport` に直接足している）。キーは「押しっぱなし」を見て、こちらで「押した瞬間」を判定している（`WasInputKeyJustPressed` はやめた）。
- 確認したこと（PIE）：2行に収まる（擁壁・建物の耐震補強・防いだ災害で確認）、ふりがなの付き方、サイコロUIが消える、右上のヒント、Space で場面が進む、演出のあと結果画面へ遷移。
- 未確認：X によるスキップ（PIE では押していない。Space と同じ作りなので動く見込み）、Pro コントローラーの A・X（HID から `Gamepad_FaceButton_Bottom` / `_Left` が来る作りなので動く見込み）、右上ヒントの文字の大きさ（24。実機の解像度で読めるか）、`WBP_TurnStart_C`（「◯Pのばん」の帯）が演出中に出ないか。

## 1.23 直近の作業（2026-09-29 昼前）: 【69】レース 2レース目以降のスタート位置を、直前のレースの順位で決める

- 盤面側（/Game/Doboroku/）と C++ は変えていない。Diversion の操作はしていない。
- 変えたアセット（保存済み）: `/Game/Blueprints/BP_GS_Race`、`/Game/Blueprints/BP_GM_RaceTest`。控えは `Saved/Backup_req69/`。

### 調べたこと
1. **レースの数とコースの順番**
   - 1つのミニゲームで 4 レース（`BP_GS_Race.NextRound` で `Round` が 4 以上になると `GameOver`）。
   - コースは `StartGame` で `FieldOrder` = [Asphalt, Gravel, Mud, Snow] に決まる。
     - シャッフルのノード（`Array_Shuffle_3`）はあるが、実行の線がつながっていないので動かない。**決まった順番**：アスファルト → 砂利 → 泥 → 雪。
2. **スタート位置**
   - `BP_GM_RaceTest` の EventGraph が、ドラフトの後に番号 0〜3 で `SpawnVehicleForPlayer(PlayerIndex, BaseLocation=StartBaseLocation)` を呼ぶ。
     - `StartBaseLocation` は `UpdateStartLocation` がコースごとの PlayerStart から決める。
   - 横位置 Y = BaseLocation.Y + (番号 × 600 − 900) → 0番 −900、1番 −300、2番 +300、3番 +900。
   - 同じ値が `SetCameraLaneOffset`（カメラの横ずれ）にも渡る。重機は `PickOfPlayer[番号]` の車種で出る。
3. **レースごとの順位**
   - `BP_GS_Race.FinishOrder`（整数の配列、ゴールした順のプレイヤー番号）。`RegisterFinish` で足される。
   - 時間切れのときは、`BP_GM_RaceTest.ForceFinishRemaining` が残りの全員を足す。順番は、進んだ X が大きい順。X の差が 0.5 以内なら、くじの番号 `LotNumbers` の小さい方が先。
   - ラウンドが終わる（`EndRound`）のは `FinishOrder` が 4 人になったときだけ。**全員が1通りの順で入り、同じ順位や順位のない人は出ない**。
   - `FinishOrder` は、次のラウンドの `StartRound` で、ドラフトを始めた直後に空にされる。重機が出るドラフトの後には、もう残っていない。
   - C++ の `OrderRaceDraftByLastRound`（ドラフトの選ぶ順を下位から）は、空にされる前の `StartDraft` の中で読んでいる。
4. **右と左**
   - 重機は +X を向いて走り、カメラは重機の後ろから +X を見る。UE では、+X を見たときに +Y が右。よって Y が大きいほど右（0番 −900 が一番左、3番 +900 が一番右）。【45】の記録（0番＝いちばん左）とも合う。
   - PIE の画面でも確かめた（下の表）。
5. **CPU**
   - 4 台とも同じ `SpawnVehicleForPlayer` で出る（CPU かどうかは、出した後に `SetCPU` で決める）。CPU も人間と同じように並べられる。

### 作り
- `BP_GS_Race` に変数 `StartSlotOfPlayer`（整数の配列、既定 [0,1,2,3]）を足した。スタートの枠で、0＝一番左 … 3＝一番右。
- `BP_GS_Race.StartRound` の最初（`StartDraft` と `FinishOrder` を空にする前）に足した処理：
  - `Round <= 0`（1レース目）：何もしない。既定の [0,1,2,3] のまま＝今までと同じ並び。
  - それ以外で `FinishOrder` が 4 人そろっている：ForEachLoop で、k 番目（0 始まり）の人の枠を `3 − k` にする（`Array_Set(StartSlotOfPlayer, FinishOrder[k], 3−k)`）。1位 → 3（一番右）、最下位 → 0（一番左）。
  - そろっていない（今の作りでは起きない）：前の並びのまま。
  - 3レース目は、2レース目の `FinishOrder` だけで決まる（合計点は使わない）。
- `BP_GM_RaceTest.SpawnVehicleForPlayer`：横位置の掛け算（`int * int`、×600）の入力を、`PlayerIndex` から `GS.StartSlotOfPlayer[PlayerIndex]` に変えた。
  - カメラの横ずれも同じ値を使うので、いっしょに変わる。
- どちらもコンパイルは最新の状態（エラーなし）。
- 注意：新しいノードを並べ直すときに、もともとあった `Print String`（CastFailed の表示）と `Get GS` の2つの置き場所も動かしてしまった。つながりと動きは変わっていない（見た目の配置だけ）。

### PIE での確認（1回、`Lvl_RaceTest`、1P＝人間は操作なし、2P〜4P＝CPU）
- 1レース目（アスファルト）の着順 `FinishOrder` = [2, 1, 3, 0] → 1位 3P、2位 2P、3位 4P、4位 1P。
- 2レース目（砂利）の重機が出た瞬間に一時停止し、位置を読み、撮影した（`Saved/VibeUE/Captures/capture-game-20260929-112302.png`）。

| プレイヤー | 1レース目の順位 | 1レース目の位置（Y） | 2レース目の枠 | 2レース目の位置（基準 26000 からの Y） | 期待 |
|---|---|---|---|---|---|
| 3P（ホイールローダー） | 1位 | +300 | 3 | +900（一番右） | 一番右 ✔ |
| 2P（ブルドーザー） | 2位 | −300 | 2 | +300 | 右から2番目 ✔ |
| 4P（ダンプ） | 3位 | +900 | 1 | −300 | 右から3番目 ✔ |
| 1P（ロードローラー） | 4位 | −900 | 0 | −900（一番左） | 一番左 ✔ |

- 1レース目の並びは今までどおり（1P −900、2P −300、3P +300、4P +900）。
- 画面（1P のカメラ）でも、1P が一番左（左に壁）、そのすぐ右に 4P のダンプ、さらに右に 2P のブルドーザーが見え、表と合う。
- 確認のあと、エディタで開くレベルを元の `Doboroku_Main` に戻した。

### 未確認
- 3レース目・4レース目の並び（走らせたのは2レース目のスタートまで）。
- 人間が複数いるとき（画面分割はしない作りだが、カメラの横ずれの見え方）。
- 時間切れで順位が決まったレースの次の並び（今回の1レース目で `ForceFinishRemaining` が使われたかは記録していない）。
- 盤面から入ったときの動き。

## 1.22 直近の作業（2026-09-29 午前）: 【68】下水道管の豆知識の文 — 今の文が指示の「前」と違うので止めた

- アセットは変えていない。盤面側・C++ も変えていない。Diversion の操作はしていない。PIE は走らせていない。
- 念のため、`WBP_PipeCleanerResult.uasset` を `Saved/Backup_req68/` に写した（変えていないので、今のものと同じ中身）。

### (a) 今の豆知識の文
- 場所: `/Game/MiniGames/PipeCleaner/UI/WBP_PipeCleanerResult` の `Txt_Trivia`（RichTextBlock、表示）。枠は `Pnl_Trivia`（Border）。
- 中身（そのまま）:
  ```
  <ruby text=\"げすいどうかん\">下水道管</>の中は、<ruby text=\"ゆうどく\">有毒</>なガスがたまって、人が入るのはとても<ruby text=\"きけん\">危険</>です。\n今はロボットが中に入って、そうじをしています。
  ```
  - 1行目: 下水道管の中は、有毒なガスがたまって、人が入るのはとても危険です。（ふりがな: 下水道管＝げすいどうかん、有毒＝ゆうどく、危険＝きけん）
  - 2行目: **今はロボットが中に入って、そうじをしています。**（ふりがななし）
- ふりがなの付け方:
  - 文字の上に別の部品を置く作りではない。RichTextBlock のタグ `<ruby text="よみ">漢字</>` を使っている。
  - 装飾のクラスは C++ の `DoborokuRubyTextDecorator`（`DecoratorClasses` に設定）。漢字の上にふりがなを描く。
  - 文字の設定: Roboto Bold 24、こげ茶、白の縁取り 3。中央ぞろえ、自動の折り返しなし。改行は文の中の `\n`。
- ゲーム中に文を差し替える所は無かった。
  - 結果画面・`BP_GM_PipeCleaner`・`BP_GS_PipeCleaner` のグラフに、この文や `Txt_Trivia` を使う所は無い。
  - C++ にもソースの文字列にも「ロボットが中に入って」は無い。
  - よって、表示されるのは上の既定の文（推測ではなく、読み取った範囲では）。

### (b) 止めた理由
- 指示の「前」の文は「今はロボットが中に入って、調査やそうじをするようになってきています。」。
- 今の文は「今はロボットが中に入って、そうじをしています。」で、違う。指示どおり、変えずに止めた。

### 未確認
- 実際の結果画面での表示（PIE を走らせていない）。
- 全部の画面（Widget Blueprint）の文字の既定値を検索したが、「ロボット」「調査」を含むのは `Txt_Trivia` と説明画面の題だけで、指示の「前」の文はどこにも無かった。
  - 検索していないのは、画面以外のアセット（データテーブル、文字列テーブルなど）。

### 【68】の続き（2026-09-29 午前）: 2行目を変えた
- 変えたアセット: `/Game/MiniGames/PipeCleaner/UI/WBP_PipeCleanerResult` だけ（保存済み）。
  - 控えは `Saved/Backup_req68/WBP_PipeCleanerResult.uasset`（変える直前のものと同じ中身であることを `cmp` で確認）。
- `Txt_Trivia` の文の「そうじをしています。」だけを「そうじをするときもあります。」に置き換えた。読み直して、ほかの部分は1文字も変わっていないことを確かめた。
  - 前: `…<ruby text=\"きけん\">危険</>です。\n今はロボットが中に入って、そうじをしています。`
  - 後: `…<ruby text=\"きけん\">危険</>です。\n今はロボットが中に入って、そうじをするときもあります。`
  - 2行目にふりがなは付けていない。
  - 1行目、`\n` の位置、文字の設定（Roboto Bold 24・こげ茶・白の縁取り 3・中央ぞろえ）、位置の部品は変えていない。
- 確認（PIE 1回、`Lvl_PipeCleaner`）:
  - 結果画面が出て 1.2 秒後に、Python で一時停止して撮影した（`Saved/VibeUE/Captures/capture-game-20260929-105836.png`、1885×862）。
  - 2行目は「今はロボットが中に入って、そうじをするときもあります。」になっている。
  - 1行目のふりがな（げすいどうかん・ゆうどく・きけん）は漢字の上に合っている。
  - 文は画面の中に収まっている。
- 枠について:
  - `Pnl_Trivia` は見えない設定（Collapsed）で、置き場所も画面の右側（横 78.5〜98.5%、縦 30.6〜65.7%）。豆知識の文を囲む枠ではない。
  - 文 `Txt_Trivia` の範囲は、横が画面いっぱい、縦が 85.2% から高さ 156（1920×1080 なら y 920〜1076）。
  - 文に必要な大きさは幅 1107・高さ 108 なので、この範囲と画面に収まる。2行目は1行目より短い。
- 確認のあと、エディタで開いているレベルを、作業の前と同じ `Doboroku_Main` に戻した。
  - 作業の途中で一度、盤面のまま PIE を始めてしまい、数秒で止めた。変更は残っていない。

### 未確認（続き）
- 16:9（1920×1080）の画面での実際の見え方。撮影は 1885×862 の PIE の画面だけ。
- 盤面から入ったときの結果画面の見え方。

## 1.21 直近の作業（2026-09-29 午前）: 【66】下水道管の説明画面の絵を取り込み、【67】下水道管の VSM の警告を直す（案1）

- 盤面側（/Game/Doboroku/）、C++、設定ファイル（DefaultEngine.ini など）は変えていない。Diversion の操作はしていない。

### 【66】T_PipeCleanerBG の取り込み直し
- 控え: `Saved/Backup_req66/`（`T_PipeCleanerBG.uasset`、前の絵を書き出した `T_PipeCleanerBG_before.png`、設定 `settings_before.json`）。
- `/Game/MiniGames/PipeCleaner/UI/T_PipeCleanerBG` に、`SourceArt/UI/MinigameUI/2_Import/Textures_FullScreen/T_PipeCleanerBG.png` を上書きで取り込んだ（`replace_existing_settings=False`）。保存済み。
  - 取り込みの前後で、テクスチャの設定 18 項目がすべて同じことを確かめた（UI グループ、EditorIcon 圧縮、ミップなし、sRGB、NeverStream など）。
- 大きさ: 1659×948 → **1660×948**。元のファイルの形式は BGRA8 のまま。
- アルファ:
  - 新しい PNG はアルファなし（RGB）。取り込むと、アルファは全面 255（不透明）として入る。
  - 前の絵も、書き出して調べるとアルファは全面 255 だった。
  - **表示への影響は無い。**
- 使われている所:
  - `WBP_PipeCleanerIntro` の `Img_BG`：表示される。
    - 貼り方は、横がアンカー 0.0078〜0.9922、縦 0〜1 に引き伸ばす（1920×1080 では 1890×1080、比 1.750）。新しい絵の比は 1.751 なので、ずれは 0.06%。
    - 後ろに灰色の `Img_BGFill` がある。
  - `WBP_PipeCleanerResult` と `WBP_BridgeInspectResult` の `Img_BG`：Collapsed（見えない）なので、表示に関係しない。
- PIE で説明画面を撮影した（`Saved/VibeUE/Captures/capture-game-20260929-103726.png`、`-103949.png`）。新しい絵が、伸びや切れなく出ている。
- 気づいたこと: 新しい絵は「制限時間 30びょう」。ゲームの残り時間は 40 から始まる（カウントダウンの間から 40 と表示）。
  - どちらに合わせるかは未決。

### 【67】下水道管の VSM の警告（影を出すライトの数）
- 控え: `Saved/Backup_req67/Lvl_PipeCleaner.umap`、ライトの一覧 `lights_before.json`。
- ライトの作り: `Lvl_PipeCleaner` のポイントライト 82 個は、すべて置いた Blueprint の部品。すべて動く（Movable）ライト。
  - 直管 `MainSeg_A〜D`（`BP_PipeStraight`、1本に 16 個、z 767、届く範囲 2500、間隔 141 または 84）。影ありは各 Light_8〜15 の 8 個。
  - 分岐 `Branch_1〜3`（4 個ずつ、範囲 2250）、マンホール `Manhole_1〜3`（Chamber z 1200・Shaft z 2600、範囲 3000）。どちらも全部影あり。
  - 影ありは合計 50 個。
- 重なりの計算:
  - 床・壁・天井に線を飛ばして当たった 6647 点で、その点が届く範囲に入る影ありライトを数えた。
  - 変える前: 最大 **22**。16 を超える点が 830。いちばん多いのは分岐2・マンホール2 の付近（x 6300〜6900）。
  - エンジンは画素ではなく小さな区画ごとにライトを数えるので、実際は少し多くなりうる（推測）。そのため 12 以下を目標にした。
- **切ったもの: 20 個**。直管 4 本それぞれの Light_9・10・12・13・15。いずれも天井 z 766、y 0。
  - MainSeg_A: x 1339・1480・1762・1902・2184
  - MainSeg_B: x 4850・4934・5103・5187・5356
  - MainSeg_C: x 8000・8084・8253・8337・8506
  - MainSeg_D: x 11689・11830・12112・12252・12534
  - 「影を出す」だけを false にした。ライト、明るさ、範囲、色、位置は変えていない（開き直して比べ、違いは影の 20 個だけ）。
  - 影ありは各直管で Light_8・11・14 の 3 個が残り、合計 30 個。変えた後の最大の重なりは **12**（16 を超える点も 12 を超える点も 0）。
- 選んだ理由:
  - 直管の影ありライトは、141（B・C は 84）おきに 8 個並んでいる。どれも届く範囲が 2500 と長く、隣どうしの影はほとんど同じ形。
  - 3 個に間引いても（約 420 おき）、区間のどこにも影を落とすライトが残る。
  - 分岐とマンホールのライトは、その場所だけの影（横穴・縦穴）を作るので残した。
  - ほかの組み合わせも計算した。直管を 1 つおき（16 個）では最大 14 で 12 を超える点が残る。1 つおき＋マンホールの縦穴（19 個）でも最大 12 になる。縦穴の影を残すほうを選んだ。
- 置き方: レベルのアクターの部品の設定（インスタンスの上書き）。Blueprint の `BP_PipeStraight` は変えていない。
  - 注意: 1 つ変えると組み立て処理が走り直して部品が作り直されるので、1 個ずつ部品を取り直して変えた。

### 確認（説明画面から結果画面まで、それぞれ1回）
- VSM の警告は、ログでは **1 回の PIE（1つのワールド）で最初に起きたときだけ**出る作り（`VirtualShadowMapCacheManager.cpp`、`LoggedOverflowFlags` が消されない）。画面の表示は、起きるたびに約 10 秒出る。
  - そのため、ログで比べられるのは「起きたかどうか」だけ。起きた回数は数えられない。
- 変える前: 下水道管にいる間に `[VSM] ワンパス投影最大ライト オーバーフロー` が **2 行**。PIE 開始の 0.4 秒後で、説明画面が出ている間。
- 変えた後: **0 行**（盤面に移る `LoadMap` まで）。
- 見た目: カウントダウン中の同じ視点で撮影した。変える前 `capture-game-20260929-103733.png`、変えた後 `-103953.png`。
  - 壁・床・水面の明るさや影に、目で分かる違いは無い。汚れの置き場所は毎回ランダム。

### 未確認
- 実際の区画ごとの数え方で 16 を超える所が本当に無いか（ログに 1 回も出なかった、という 1 回分の確認だけ）。
- 画面の黄色い文字が消えたことの、目での確認（スクリーンショットには画面メッセージが写らない）。
- 走っている最中の、影が減った所の見え方（撮ったのはカウントダウンの1場面だけ）。
- 説明の絵の「30びょう」と、ゲームの残り時間 40 のどちらが正しいか。
- アルファなしで取り込んだことによる違い（前もアルファは全面 255 だったので、影響は無いと考える）。

## 1.20 直近の作業（2026-09-29 朝）: 【65】画面に出るログの文字を消す、【66】下水道管の説明画面の絵（取り込む前に止めた）

- 盤面側（/Game/Doboroku/）と C++ は変えていない。Diversion の操作はしていない。
- 変えたアセット（保存済み。控えは `Saved/Backup_req65/`）:
  - `/Game/Blueprints/`：`BP_VehicleBase`・`BP_GM_RaceTest`・`BP_GoalTrigger`・`BP_RacePC`
  - `/Game/UI/WBP_RaceIntro`
  - `/Game/MiniGames/PipeCleaner/Blueprints/`：`BP_CleanerRobot`・`BP_Dirt_Base`・`BP_GM_PipeCleaner`

### 【65】(a) PIE で撮った画面
- 3つとも PIE で1回ずつ走らせ、説明画面・ドラフト・走行中・結果を撮った（`Saved/VibeUE/Captures/capture-*-20260929-1018〜1025*.png`）。**スクリーンショットには、ゲームの UI 以外の文字は1つも写らなかった。**
- ただし、テスト用に Python で画面に出した文字（`print_string`、20 秒表示）も写らなかった。`EnableAllScreenMessages` を送っても同じ。
  - **このエディタの撮り方では、エンジンの画面メッセージは写らない。** そのため、スクリーンショットでは「出ていない」ことを確かめられない。
  - 代わりに、ログ（`LogBlueprintUserMessages`、`LogRenderer: Warning`）と、Blueprint の「画面に出す」設定を突き合わせて特定した。
  - 画面いっぱいの UI（説明・結果）が出ている間は、UI の後ろに描かれるので見えない。

### 【65】(b) 出どころ
| ミニゲーム | 文字 | 出どころ | 色・長さ |
|---|---|---|---|
| レース | `[CastFailed] BP_VehicleBase / EventGraph : Cast To PlayerController` | `BP_VehicleBase` の `ReceivePossessed` → PlayerController へのキャスト失敗 → Print String（画面に出す＝true）。CPU の重機（AI が操作）が出るたびに失敗する。1ラウンドで4台分、4ラウンドで 16 回 | 赤、10 秒 |
| 下水道管 | `[VSM] One Pass Projection max lights overflow…`（ログでは日本語「ワンパス投影最大ライト オーバーフロー」） | エンジンの描画の警告（仮想シャドウマップ）。Shipping 以外で、最後に起きてから約 10 秒、画面に出る（`VirtualShadowMapCacheManager.cpp`） | 黄（Warning） |
| 橋の点検 | なし | — | — |

- ログで見たところ、そのほかの記録用の Print String（`GOAL P0`、`DRAFT_END`、数字など）は、もともと画面に出さない設定だった。
- **C++**：`Source/` に画面へ出す処理（`AddOnScreenDebugMessage` など）は無い。
- **盤面側の Blueprint**：`/Game/` の Blueprint 174 個を全部調べた。`/Game/Doboroku/` に「画面に出す」Print String は無い。
- **そのほか（変えていない）**：`/Game/ProceduralBuildingGenerator/`（建物を作るエディタ用の道具）に「画面に出す」Print String が 40 個ほどある。ゲーム中には動かないので、そのままにした。
- **エンジンの警告**：
  - ライティングの作り直し：`r.AllowStaticLighting` が 0（静的なライティングを使わない設定）なので出ない。
  - テクスチャのメモリの超過：ログには出ていない。確かめられていない。

### 【65】(c) 直したこと
- ミニゲームの Print String で「画面に出す」が true のもの **17 個**を、false にした（消していない。ログへの書き出しは true のまま）。
  - 内訳：`BP_VehicleBase` 1、`BP_GM_RaceTest` 6、`BP_GoalTrigger` 1、`BP_RacePC` 3、`WBP_RaceIntro` 1、`BP_CleanerRobot` 2、`BP_Dirt_Base` 1、`BP_GM_PipeCleaner` 2。
  - どれも `[CastFailed]` の文字で、キャストに失敗したときだけ動く。今の作りでふだん動くのは `BP_VehicleBase` の1つだけ。
- 直した後、`/Game/` 全体を調べ直した。ミニゲームと盤面側に「画面に出す」Print String は残っていない（残っているのは上のエディタ用の道具だけ）。8 個ともコンパイルは最新の状態。

### VSM の警告の直し方の案（まだ直していない）
- 原因：`Lvl_PipeCleaner` に、影を出す動くポイントライトが 50 個ある（影なしは 32 個）。1画素に重なって影を出せるライトの上限（`r.Shadow.Virtual.OnePassProjection.MaxLightsPerPixel`、今 16）を超える所がある。
1. 下水道管の一部のライトで「影を出す（Cast Shadows）」を切る。見た目への影響は小さい見込み（推測）。重なりが多い所から切る。いちばん根本的。
2. `DefaultEngine.ini` の `[/Script/Engine.RendererSettings]` に `r.Shadow.Virtual.OnePassProjection.MaxLightsPerPixel=32` を足す。上限を上げる。描画のときの GPU のメモリが少し増える。
3. `r.Shadow.Virtual.AllowScreenOverflowMessages=0` にする。画面の文字を消すだけで、影の乱れはそのまま。
- パッケージした Shipping のゲームでは、もともと画面に出ない。

### 【65】(d) 直した後の確認
- 3つとも1回ずつ走らせた。
  - レース：重機が出た 3 秒後に撮影（`capture-game-20260929-102438.png`）。
  - 下水道管：`102453`。橋の点検：`102516`。
  - 3枚とも、ゲームの UI 以外の文字は無い。
- ただし上に書いたとおり、スクリーンショットにはもともと画面メッセージが写らないので、これだけでは証拠にならない。
  - 根拠は「画面に出す設定が残っていない」ことと、次のログ。
  - レースのログには `[CastFailed] BP_VehicleBase …` が今も記録される（ログへの書き出しは残した）。
  - 下水道管のログには VSM の警告が今も出る（直していない）。

### 【66】下水道管の説明画面の絵 — 取り込む前に止めた
- アセット：`/Game/MiniGames/PipeCleaner/UI/T_PipeCleanerBG`（元のファイルは `SourceArt/UI/MinigameUI/2_Import/Textures_FullScreen/T_PipeCleanerBG.png`）。
- 大きさ：前のアセット **1659×948**（BGRA8、アルファあり）、新しい PNG **1660×948**（RGB、アルファなし）。
  - 横が 1 画素違い、縦横の比が 1.7500 → 1.7511（0.06% の差）になる。指示どおり、取り込まずに止めた。
- 気づいたこと：今の説明画面の絵には「制限時間 60びょう」とあるが、ゲームの残り時間は 40 秒から始まる。

### 未確認
- ユーザーの画面で、赤・黄の文字が本当に消えたか（このエディタのスクリーンショットでは画面メッセージが写らないため）。
- 盤面から入ったときに、別の文字が出るか（今回はレベルを直接開いて PIE）。
- テクスチャのメモリの超過などの、ログに残らないエンジンの警告。
- 【66】の取り込みと、説明画面の見た目。

## 1.19 直近の作業（2026-09-29 朝）: 【64】床の直し（【63】）の影響の確認

- アセットは何も変えていない。盤面側・C++ も変えていない。Diversion の操作はしていない。制限時間は変えていない。重機の見えない古い部品の当たり判定も、そのまま（通しで遊んでおかしければ直す）。
- 記録の道具 `Tools/Test/race_hit_rec.py` に `arm(..., allcpu=True)` を足した（ドラフト中に GS/GM の `NumHumanPlayers` を 0 にする。`race_cpu_check` と同じやり方）。

### (a) 雪とアスファルトの床
- `RaceCourse_Snow` / `RaceCourse_Asphalt` は `bBuildMeshes` が False で、スプラインメッシュは 0 個。**`BuildAlong` では作られていない**（今回の直しは関係しない）。
- 床はどちらも、1個の箱の StaticMeshActor（Cube、BlockAll、上面 z 0、x 0〜13500）。
  - アスファルト: `Road`（y −2400〜2400）。雪: `Road_Snow`（y 4600〜9400）。
  - 継ぎ目は無い。重機の箱の底（z 0）は上面に接しているが、区間の側面が無いので引っかからない。
  - 車線やスタート・ゴールの線（`LaneLine_*`、`StartLine*`、`GoalLine*`）は当たり判定なし。
  - その下に、テンプレートの大きな床 `Floor`（上面 z −0.5）がある。
- 【63】で調べたとおり、アスファルトでは道の箱の始まり（x −380、スタート位置より後ろ）でだけ、箱を滑らせたときに当たりが出る。重機は x 200 から前に進むので、走行中には通らない。

### (b) 全員 CPU（ふつう＝`CPULevel` 1、PIE から直接なので難易度は既定の「ふつう」）で1回ずつ
- 記録: `Saved/race_course/hitrec_allcpu_r64.json`（1回の PIE で 4 レース。順番はアスファルト・雪・泥・砂利）。

| コース | 制限時間 | ゴール（秒、速い順） | 時間切れ | 床への当たり | 急な減速 | そのほかの当たり |
|---|---|---|---|---|---|---|
| アスファルト | 15.3 | 7.09 / 7.10 / 8.50 / 9.99 | 0 | 0 | 0 | 車どうし 2 |
| 雪 | 17.5 | 6.36 / 10.75 / 11.19 / 13.38 | 0 | 0 | 0 | 岩 `Obstacle_Snow_00/01` に 1 回ずつ |
| 泥 | 22.3 | 10.20 / 10.98 / 15.82 / 15.83 | 0 | 0 | 2（どちらも車どうし） | 車どうし 50 |
| 砂利 | 24.4 | 9.23 / 11.31 / 14.22 / 16.06 | 0 | 0 | 0 | 車どうし 2 |

- 泥の急な減速 2 回は、どちらもロードローラー（1番）。
  - 2.45 秒、(1993, 12656)、1367 → 0。関門A の手前で、ブルドーザーとぶつかった。
  - 7.85 秒、(6322, 15043)、1555 → 446。
  - 記録に出た部品名は Track_L・BladeMesh・Wheel_RR（見えない古い部品）。ただし、相手の部品か自分の部品かは記録から決められない（【63】と同じ）。
- 泥の車どうしの当たり 50 回は、4台が近くを走った区間の接触が続いたもの。止まったり、時間切れになったりした車は無い。

### 直す前との比べ（雪・アスファルト。どちらも今回の直しの対象外）
- 比べた記録: 全員 CPU の古い記録（`race_cpu_check`）。床への当たり・急な減速は記録していないので、比べられるのはゴールの時間と時間切れだけ。
  - アスファルト: `cpu_check_new_1〜6`（9/27、今の速さ、7 レース）。1位の平均 6.34、4位の平均 10.18、全体の平均 7.88、最も遅い 13.04、時間切れ 0。
    - 今回は 1位 7.09、4位 9.99、平均 7.92。同じくらい。
  - 雪: `cpu_check_r46_snow`（9/28、雪だるまを大きくした後、3 レース）。1位の平均 6.19、4位の平均 11.11、全体の平均 8.50、最も遅い 12.88、時間切れ 0。
    - 今回は 1位 6.36、4位 13.38、平均 10.42。
    - 4位はこれまでで最も遅いが、1回だけなので、ばらつきの範囲か変化かは言えない。雪の床は今回変えていない。
- 重機の組み合わせはそろえていない。

### 未確認
- 雪の 4位 13.38 秒（前の 3 レースの最も遅いものより 0.5 秒遅い）が、ばらつきかどうか（1回だけ）。
- 雪とアスファルトの床への当たり・急な減速の、直す前の記録（前の道具では取っていない）。
- 人間が遊んだときの 4 コースの感じ。
- 泥の車どうしの接触に、見えない古い部品がどれだけ関わっているか。

## 1.18 直近の作業（2026-09-29 朝）: 【63】レースの泥と砂利で、ぶつかっていないのに遅くなる・透明な何かにぶつかる

- 盤面側（/Game/Doboroku/）と C++ は変えていない。Diversion の操作はしていない。
- 変えたアセットは `BP_RaceCourse` だけ（保存済み）。レベル `Lvl_RaceTest` は変えていない（未保存の変更もなし）。
- 変える前の控え: `Saved/Backup_req63/`（`Maps/Lvl_RaceTest.umap`、`Blueprints/BP_RaceCourse` ほか）。
  - このフォルダには、この作業の前（09:30）に写された Blueprint がすでにあった。今のアセットと中身が同じことを `cmp` で確かめて、そのまま控えとした。
  - 当たり判定の一覧（変える前）: `Saved/Backup_req63/collision_dump_before.json`、床の上面の高さ調べ: `floor_top_scan_before.json`。

### (a) 当たり判定を持つもの（泥・砂利。どちらも同じ作り）
| もの | 見える？ | 当たり判定 | 反応 |
|---|---|---|---|
| `BP_RaceCourse` の床 50 区間（`SplineMeshComponent_0〜49`、Cube、z −20〜0） | 見える | **BlockAll**（変える前） | 全チャンネル Block |
| 同 天井のアーチ 50（z 800〜2050）、左右の壁 50＋50（z 0〜800） | 見える | BlockAll | Block |
| 岩 `Obstacle_*_00〜08`（`BP_RaceObstacle_Rock`） | 当たり判定は見えない箱 `CollisionBox`、見た目は `ObstacleMesh`（当たり判定なし） | Custom | Block |
| `BP_AvoidHint` ×6（各コース）、`BP_Field`（`FieldBox`）、`BP_GoalTrigger` | 見えない（メッシュなし） | QueryOnly・OverlapAllDynamic | Overlap のみ |
| スタート・ゴールの壁、アーチの端、ゴールの柱 | 見える | BlockAll | Block |
| 大きな床 `Floor`（テンプレート、x −10500〜25500、y −3500〜35000、上面 z −0.5） | 見える | BlockAllDynamic | Block |
| 重機の根元の箱 `CollisionBox`（半分 350×150×160、Pawn） | 見えない | Custom | Block |
| 重機の見えない部品 BodyMesh・CabMesh・Bucket/Drum/Bed/Blade・Wheel・Track・Arm（WorldDynamic） | **見えない** | Custom | Block |

- 見た目の重機は `TripoMesh`（当たり判定なし）。
- 試験のために置いたものは、泥・砂利の範囲には無かった。
- 岩（【45】で動かしたものを含む）: 当たり判定の箱と見た目のメッシュの中心・向きは一致（ずれなし）。箱は見た目の外形の内側の大きさだが、角は四角いので、丸い岩の縁の外に少し出る（今回の記録で人間が岩に当たったことは無い）。
- `BP_Field`: 泥 y 11550〜21450、砂利 23550〜33450、雪 4600〜9400。**重ならない**。記録でも、走行中の路面と最高速度は1レースの中で一定だった。
- `BP_AvoidHint`: 重機が入ると `SetTargetOffset` で目標の横位置を書くだけ。人間/CPU の区別はしないが、`BP_VehicleBase` の Tick で `TargetOffset` を使うのは **CPU の枝だけ**。人間の重機の速さ・向きには影響しない（Blueprint を読んで確認）。

### (b) 記録（`Tools/Test/race_hit_rec.py`、Python だけ・アセットには何も足していない）
- 人間（0番）を、`IA_Throttle`＝1 と `IA_Steer` を毎フレーム注入して走らせた（CPU と同じハンドルの式）。「真ん中の道筋」＝`TargetOffset` を 0（コースの中心）にし、関門ではヒントが与えるすき間の真ん中（関門A は −1575）。
- 4台の Hit（相手・部品・位置）、新しく重なった相手（毎フレーム調べる）、1フレームで 3 割以上の減速（路面・倍率・重なっているもの・そのフレームの Hit）を記録。
- 記録: `Saved/race_course/hitrec_{before_2,before_3,after_1,after_2}.json`、まとめ `Tools/Test/race_hit_summary.py`。
  - `hitrec_before_1.json` は道具の調整中の1回（人間は車線の目標 −2025 を走り、当たりは人間だけ記録）。`hitrec_debug_0.json` は失敗した1回目。
  - 重機の部品の大きさ: `hitrec_parts_before_2.json`。

### 原因
- **床の区間の継ぎ目。** 重機の根元の箱の底（z=0）が、床のスプラインメッシュの上面（z=0）にちょうど接している。
  - 床は 302 ごとの区間（凸包）の並び。重機が次の区間に入るたびに、その区間の側面に当たる（当たった点 z=0、向きはほぼ水平）。
  - 見た目は平らな床なので、透明な何かに当たったように見える。
- 根拠（変える前・人間）:
  - before_2 泥（ロードローラー）: 床に 8 回、急な減速 7 回（すべて床）。
  - before_2 砂利（ダンプ）: 床に 18 回、急な減速 23 回（すべて床）。
  - before_3 泥: 床に 8 回、急な減速 9 回（すべて床と同じフレーム）。
  - before_3 砂利: 床に 2 回、減速 1 回（床）。
  - before_1 泥: 床の `SplineMeshComponent_12〜25` に区間ごとに1回ずつ当たり、速さ 1000 前後 → 0〜500。
  - CPU も床に当たっていた（before_2・3 で床 3〜19 回）。
- エディタで同じ大きさの箱を滑らせると、中心 z=160 ではコースの床と「最初から重なっている」判定が全区間で出て、z=160.5 では何にも触れない。アスファルトでも、道のメッシュの始まり（x −380）の1か所だけ同じ当たりが出る。

### (c) 直したこと
- `BP_RaceCourse.BuildAlong` に入力 `CollisionProfile`（Name、既定 BlockAll）を足し、`SetCollisionProfileName` につないだ。
- 組み立て処理で、床（CenterLine、Scale 48×0.2）の呼び出しだけ `NoCollision`。アーチ・左右の壁は `BlockAll` のまま。
- 重機は Z を毎フレーム固定して動くので、床に支えてもらう必要は無い。真下の大きな `Floor`（1枚、上面 z −0.5）が線の調べものに答える。
- コースの形は変えていない（200 部品の範囲が変える前と一致）。雪・アスファルトの `RaceCourse` は部品を作らない設定なので影響なし。

### 変える前と後（人間、各 Mud/Gravel）
| 記録 | コース | 重機 | ゴール | 床への当たり | 急な減速（うち床） | 1秒以降の最低速度 |
|---|---|---|---|---|---|---|
| before_2 | 泥 | ロードローラー | 12.29 | 8 | 7（7） | 0 |
| before_2 | 砂利 | ダンプ | 15.79 | 18 | 23（23） | 31 |
| before_3 | 泥 | ロードローラー | 13.04 | 8 | 9（9） | 35 |
| before_3 | 砂利 | ダンプ | 8.47 | 2 | 1（1） | 1172 |
| after_1 | 泥 | ロードローラー | 9.25 | **0** | **0** | 1239 |
| after_1 | 砂利 | ホイールローダー | 8.57 | **0** | **0** | 1910 |
| after_2 | 泥 | ロードローラー | 9.82 | **0** | 1（0。ホイールローダーとロードローラーの根元の箱との接触） | 808 |
| after_2 | 砂利 | ダンプ | 8.37 | **0** | **0** | 1466 |

- CPU の床への当たりも 0 回になった（after_1・2）。
- ゴール時間は重機の組み合わせが回ごとに違う（砂利の after_1 はホイールローダー）ので、そのまま比べられるのは泥のロードローラー（12.29・13.04 → 9.25・9.82）だけ。

### (d) 記録の処理
- アセットには何も足していない。`race_hit_rec.arm()` を呼ばない限り動かない。最後に `disarm()` した。バックグラウンドの間引きは元に戻した。

### そのほか気づいたこと（直していない）
- 重機の見えない部品（Wheel・Bucket など、WorldDynamic で Block）は、他の重機の箱を止める。一部は見た目より外に出ている（ホイールローダーの車輪 横 +25〜28、バケット 前 +22、ダンプの車輪 +14〜20）。
  - 車どうしの接触の記録には、この部品の名前が多く出る。ただし相手の部品と自分の部品のどちらかは、記録からは決められない。
  - 直すなら各重機の Blueprint で、見えない部品の当たり判定を切る（根元の箱が車体を覆っている）。全コースの走りに関わるので、やっていない。

### 未確認
- 人間が実際にパッドで遊んだときの感じ（記録はすべて入力の注入）。
- 壁に沿ってこすったときの、壁の区間の継ぎ目での引っかかり（今回の記録では人間の壁への当たりは 0）。
- 岩の四角い当たり判定の角による、見た目との差の当たり（今回は人間の当たり 0）。
- 見えない部品が、車どうしの接触をどれだけ増やしているか。
- 雪・アスファルトは、床の変更の対象外として走行の比較をしていない。

## 1.06 直近の作業（2026-09-29）: 緑屋根の建物とパン屋／タイルの色／建設音／橋点検CPU／コイン・ポイント音／外部アクターの読み込みエラー

- 右マップ、マス8〜9の間：緑屋根の建物 `Town_Bld_00` が46°傾いていて、敷地の台座 `Lot_Base_Bld_00` の角がパン屋の舗装に食い込んでいた（`Tools/TerrainGen/bld00_fix.py`）。
  - 建物と台座をパン屋と同じ向き（yaw 0）にし、東へ約1000ずらした（台座 x −7640..−4700 / y −465..5100、パン屋の舗装とは約850あく）。
  - 元の斜めの台座の下は Fill タイルに穴があるので、同じ形の平らなタイル `Patch_OldLot_Bld00`（MI_Tile_Block、UV 375、接線再計算）で埋めた。
  - 通路 `RM_Path_Bld00` は通りから台座までまっすぐ（y 1150）、`Town_Tree_15` はパン屋側のすき間 (−8050,4600) へ、`Resident_LeveeAfter` は y −800 へ。
  - 元に戻す: `import bld00_fix as B; B.undo()`（`bld00_fix_backup.json`）。
- タイルの色違い：歩道など `M_Tile_1_Dark`（明るさ 0.10）と街区の舗装 `MI_Tile_Block`（0.062）で明るさが違っていた。`M_Tile_1_Dark` の Brightness の既定値を 0.062 にして全部同じにした（戻すなら 0.10）。
- 建設音を少し早く：完成メッセージより 0.5 秒前に鳴らす（`ADoborokuBuiltSwitch.BuildSELead`、橋の完成・橋の耐震補強・家の耐震補強も同じ）。ローラー舗装は終わりが決まっていないので従来どおり完成時。
- 橋点検ミニゲーム：CPUの最初の待ち時間が「次を探す時間」と同じ（ふつう3〜5秒）だった。`BP_GS_BridgeInspection.PlaceDefects` の初期値だけ 0.5〜1.2 秒に固定（強さの差は2つ目以降の待ち時間に残る）。
- コイン・ポイントの効果音：`SE_Board_Coin` を `SourceArt/Audio/BGM_mp3/コイン増加音.mp3` で上書き取り込み（SC_SE）。
  `UDoborokuScorePopupWidget` がポイント増加で `EDoborokuSE::BoardPoint`（SE_Board_Point.wav）、ポイントが増えずコインだけ増えたとき `BoardCoin` を鳴らす（両方増えたらポイント音だけ）。以前は全部ミニゲームの得点音だった。
- 読み込みエラー `Failed import for StaticMeshActor …` の原因は `Town_AmbientTraffic` の `StreetTiles` に削除済みタイルが1件残っていたこと。その1件だけ除いて保存（197件）。全外部アクターを走査し、存在しないパッケージへの参照が残っていないことを確認。
- `Tools/Test/autoplay.py` のログ・結果ファイルのパスが別のPC（C:/UnrealEngineProject/...）だったので、`unreal.Paths` から求めるように直した。橋点検ミニゲーム（`Lvl_BridgeInspection`）にも対応（パイプと同じフラグで説明・結果を進める）。
- 通しプレイで見つけて直したもの:
  - **7ターンモードの最終ラウンドの最後の人がミニゲームに止まると止まる（既知の未修正バグ）**：戻った後 `CurrentTurnIndex` が `ActiveTurnOrder` の長さに達したまま、`GetCurrentPlayer()` が None でゲーム終了も呼ばれなかった。
    `UDoborokuDiceTurnWidget::UpdateRoundEndRescue` が「ラウンドの手番を使い切った・ゲーム未終了・入力ブロックなし」が1.5秒続いたら `RunRoundEndSequence` を1回呼ぶ（ログ `DiceTurn: turn index past the round's end ...`）。`repro_final_minigame.go(minigame=True)` で結果画面まで進むことを確認。
  - `UDoborokuCPUStrengthLock::NativeConstruct` でスロットの ZOrder を変えて ensure（SConstraintCanvas.cpp 95行、「スロットがまだ親に入っていない」）→ スロットの設定を最初の Tick に移した。
- 橋点検ミニゲームでCPUが動き出すまでの時間を実測：0.55〜1.05 秒（変更前は3〜5秒）。
- 修正後の通しプレイ（`autoplay.batch`、5本）：7ターン/人間0（494秒）・通常/人間0（553秒）・7ターン/人間1（393秒）・通常/人間1（687秒）・7ターン/人間0（333秒）。全部が結果画面まで到達し、止まり・エラーなし。ログに `turn index past`・SConstraintCanvas・Failed import は0件（＝救済処理は今回は出番なし）。判断保留の項目なし。

## 1.05 直近の作業（2026-09-29）: マス16南の脇道の入口／擁壁の吹き出しを右マップへ

- 右マップ、マス16の南で脇道（`RM_Street_C_*`）がルート沿いの車道（`Town_Road_176..180`）にT字でつながる所（`Tools/TerrainGen/mouth_fix_c16.py`）:
  - つなぎタイル `Link_11_0` と入口の舗装 `Patch_Mouth_Link_11_0_2` を消し、脇道の端から車道の車線の端までを1枚の舗装 `Patch_Mouth_C16`（`SM_Patch_Mouth_C16`、アスファルト、車道の斜めの線に合わせて両側300広げた形）にした。
  - 両側の歩道 `RM_Walk_64/65` を車道の歩道帯の外側の線まで延ばした（三角形の地面が見えていた）。
  - 元に戻す: `import mouth_fix_c16 as C; C.undo()`（`mouth_fix_c16_backup.json`）。PIEで見た目を確認済み（エディタには消したタイルの跡の線がしばらく残る）。
- 擁壁の吹き出し（`Bubble_RetainingWall`）の話し手を右マップに移した: 建設前 `Resident_C11_ChatA`、建設後 `Resident_C11_ChatB`（マス11〜12の間で立ち話をしている2人）。
  前の話し手 `Resident_RetainingWall` / `Resident_RetainingWallAfter` は話さない住民として左マップに残した。元の設定は `Tools/TerrainGen/bubble_retainingwall_backup.json`。
  - これで左マップで出る吹き出しは道路舗装（`Town_Car_3`）と橋の車だけ。右マップは水門（マス9の手前）と擁壁（マス10→12）。PIEで駒をマス1→13まで歩かせて確認。

## 1.04 直近の作業（2026-09-29）: 右マップの横断歩道の乱れ／擁壁の吹き出しの位置確認

- 横断歩道（`Tools/TerrainGen/road_markings.py`、`Mark_Cross_*`）の置き方を修正し、`rebuild_crossings()`（横断歩道だけ作り直す。駐車場の白線はそのまま）で作り直した。
  - 縞の向き：交差点タイル→隣のタイルの中心を結ぶ向き だったのを、**隣のタイル自身の軸**（その向きに近いほう）にそろえた。
    縮めて置いたタイルが交差点の格子からずれている所（`RM_Street_S1_07`/`S2_08` で10°、`RM_Street_IslandA/B` で32°）で縞が傾いていた。
  - 置く位置：タイルの実寸（スケール込み）で計算。脇道の歩道（`RM_Walk_*` / `Town_Sidewalk_*` の、道の横に沿う幅600以下のもの）がタイルより奥から始まる場合は、手前の端をその歩道の角にそろえる（S1_07/S2_08 の2か所だけ 920 外へ動いた。ほかの16か所は位置が変わらない）。
  - 残り：川沿いの斜めの交差点（`RM_Street_IslandA/B`、x −14500 付近）は道路の合わさり方が不規則で、縞は真っすぐになったが1本は歩道の帯に一部重なり、1本は広場の中にある。消すか手で置くかは未決。
- 擁壁の吹き出し（`Bubble_RetainingWall`、話し手 `Resident_RetainingWall` (30107,−209)）：マス2〜4を歩く間に、マス2の北の住民の所から出ることをPIEで撮影して確認。
- 吹き出しを撮るには、表示された瞬間にコールバックで `set_global_time_dilation(world, 0.05)` にしてから `capture_image`。

## 1.03 直近の作業（2026-09-29）: 堤防の吹き出しを止める／橋の吹き出しを差し替え

- `ADoborokuFacilityBubble` に `bEnabled`（既定オン）を追加。`Bubble_Levee` だけオフ（アクターと話し手 `Resident_Levee` は残してある。戻すときは `enabled` を True にして保存）。
- 橋の吹き出し：`Docs/マップ/建設マス/橋/橋建設前差し替え.png`・`橋建設後_差し替え.png`・`橋_災害後_差し替え.png` を
  `T_BridgeBubble_Before/Completed/Damaged` に上書き取り込み（UI・ミップなし・TC_DEFAULT・sRGB、1774×887）。元画像は `SourceArt/UI/Bubbles/`、
  前の .uasset は `Saved/Backup_bubbles_20260929/`。
  - 3枚とも**アルファの無いRGB（市松模様が焼き込み）**。`Tools/UI/key_checker_bubble.py` で切り抜いた後、
    ①本体とつながらない点を除去、②外側から薄い色（RGBの最小値>70）の画素を剥がす、の2段で下端の青いにじみを消した。
  - ホストの Python には numpy が無い。**`Intermediate/PipInstall/Scripts/python.exe`（UE の pip 環境）には numpy/scipy/Pillow がある。**
  - しっぽの先は (0.01〜0.02, 0.51) で、既定の TailAlignment (0.03, 0.53) のままで合う。
- PIE確認：マス1→9を歩かせ、橋の区間（6→7）と橋の車のそばで吹き出しが出ること、堤防の住民に1800まで近づいても出ないことを記録で確認。
  橋の吹き出しの見た目はゲーム画面では撮れていない（吹き出しは Slate 直描きで Python から画像名を読めず、撮影の間合いも合わなかった）。
- 確認中にエディタが描画スレッド（D3D12）のアクセス違反で1回落ちた（毎フレーム ObjectIterator＋時間をほぼ止めた直後）。原因は未特定。

## 1.17 直近の作業（2026-09-29 未明）: 建設・グレードアップ・地震・防御・レース開始の効果音

- 素材: `SourceArt/Audio/BGM_mp3/` の「アップグレード音」→ `/Game/Audio/SE/Board/SE_Board_Upgrade`（2.32 秒）、「レース開始音」→ `/Game/Audio/SE/Minigame/SE_Race_Start`（3.66 秒）を新しく取り込んだ（どちらも `SC_SE`、ループなし）。地震音は既存の `SE_Board_Earthquake`（10.8 秒、地震音.wav と同じ）、建設音・防御音は既存の `SE_Board_Build` / `SE_Board_Defend`。
- 鳴らす場所はすべて C++ の演出（Blueprint のルール関数には入れていない。CPU はサイコロを振った瞬間にルールが進むので、画面と音がずれるため）。`UDoborokuAudioDirector::PlaySE` に種類 `BoardBuild / BoardUpgrade / BoardQuake / BoardDefend / RaceStart` を追加し、音量は `BoardSEVolume`（1.0）。鳴らすたびに `AudioDirector: SE <パス>` をログに出す。
  - 建設音: `ADoborokuBuiltSwitch` の完成（道路舗装・堤防・下水処理場・ダム・水門・擁壁）、橋の完成、橋の耐震補強の完成、家の耐震補強（`ADoborokuQuakeBuildings`）。
  - グレードアップ音: `ADoborokuBuiltSwitch` の「グレードアップ完了！」（橋も `BuiltSwitch_Bridge` で鳴る）。
  - 地震音: 3つの地震演出（橋・家・がけ崩れ）の「地震が来た！」。長いので `StopQuakeSE` で揺れが終わったところで 1 秒かけて消す（家: 余震の終わり、橋: 橋のゆれの終わり、がけ: 崩れ終わり／防いだとき）。各演出の終了時にも念のため止める。
  - 防御音: 被害を防いだ演出（橋の「大丈夫！」、家の「大丈夫！」、豪雨・がけの Defended）。グレードアップで防いだ場合も同じ。
  - レース開始音: `BP_GM_RaceTest.CountdownWidget` が新しく作られた瞬間（各ラウンドの 3・2・1 の開始）。音の中のピッ・ピッ・ピッ・ポーンが 3 秒のカウントダウンと合う。今までの「開始ボタン」の音（説明画面を閉じたとき）はそのまま。
- PIE で確認（ログ）: 堤防の建設 → 建設音、グレードアップ → グレードアップ音、家の地震被害 → 地震音 → 揺れの終わりで停止、橋の建設・耐震補強 → 建設音×2、橋の地震防御 → 地震音 → 停止 → 防御音、水門を建てて豪雨防御 → 建設音・防御音、レース → 開始ボタン音、カウントダウンで開始音 1 回。
- 注意: PIE 中に時間の流れが 2 倍になっていた（ポーズ画面の「人間の倍速」が保存設定で ON）。演出の秒数を測るときは `get_global_time_dilation` を確認すること。

### 未確認
- 実際に耳で聞いた音量・つながり（ログでしか確認していない）。
- がけ崩れ（地震）での地震音の止まり方、家の地震で防いだ場合の防御音（コードは同じ作り）。

## 1.16 直近の作業（2026-09-29 未明）: 建設中にCPUがサイコロを振る不具合／ゴール後クイズで2Pの回答を1Pのパッドで操作していた不具合

### ① 人間が建設している最中に次のCPUがサイコロを振る
- 原因（PIEで毎フレーム記録して確認）: 建設メニューで決定すると、同じフレームで「選択中」フラグが消える。建設演出のブロック（`bConstructionEventBlocking`）は演出アクター（`ADoborokuBuiltSwitch`）が自分の Tick で変化に気づいてから立てるが、GameState の方が先に Tick していた。その1フレームだけ `IsTurnInputBlocked` が false になり、表示中の手番が次のCPUへ進んだ（記録では決定と同じフレームで 1P→2P）。CPUの振り出し判定（`ScheduleNextTurn`、3.5秒ごと）がこのフレームに当たると、建設演出中にCPUがサイコロを振る。
- 修正（C++）:
  - `DoborokuShows::TickBeforeGameState(this)` を追加。建設・橋・地震・豪雨・点検の演出アクターの Tick から呼び、GameState がそれらより後に Tick するようにした（`AddTickPrerequisiteActor`）。
  - `ADoborokuBuiltSwitch::SetBlocking(false)` は、ほかの建設演出が待機中・再生中なら共有フラグを下ろさない。
  - 演出が終わってスロットを放した瞬間（`DoborokuShows::Release`）に、ポイント表示の開始判定（`UDoborokuScorePopupWidget::StartIfReady`）を同じフレームで行う。以前は演出の終わりとポイント表示の間にも1フレームの隙間があり、そこで手番が進んでいた。
- PIEで確認: 1P人間・CPU3人、1Pがマス6で道路舗装を建設。決定（94.93秒）→ 建設演出（〜101.80秒、手番表示は1Pのまま）→ ポイント表示（〜105.09秒）→ その後に2Pへ手番が移り、105.74秒にCPUがサイコロを振った。記録用スクリプトは `Tools/Test/build_turn_rec.py`。

### ② ゴール後クイズで2Pの回答を1Pのパッドでしか入力できない
- 原因: `UDoborokuQuizTurnWidget::HandleQuizKey` が「パッド N 本目 → 回答者リストの N 番目」で対応付けていた。ゴール後クイズの回答者はゴールした人だけなので、2Pだけが回答者だとリストの0番目＝2Pに1Pのパッドが当たっていた（通常クイズでも、ゴール済みの人が抜けると同じずれが起きる）。
- 修正: パッド N 本目（Slate user N-1）とキーボードの N 番目の組は「座席 N」に対応付けるようにした。回答者でない人のパッドは無視する。
- PIEで確認（`Tools/Test/postgoal_pad_test.py`）: 1P・2P人間、2Pだけゴール済み。1Pのパッドで右→右→A を押しても回答数0のまま。2Pのパッドで同じ操作をすると2Pの回答（B）として受け付けられた。

### 未確認
- 実機のコントローラー2本でのゴール後クイズ。
- ポイント表示が無い演出（例: 何も建てない）の後に、別の画面を閉じた直後の1フレームの隙間は今回の修正の対象外（ウィジェットを閉じるのは Slate 側なので、今回の記録では問題は出ていない）。

## 1.15 直近の作業（2026-09-28 夜）: 擁壁の吹き出し追加・水門の吹き出し差し替え・「建設後」を別の住民に

- 素材: `Docs/マップ/建設マス/擁壁/doboroku_youheki_bubbles_UE_ready_updated.zip`、`水門/doboroku_watergate_ue_ready_ruby_fixed2.zip`（どちらも本物の透過 PNG）。元画像は `SourceArt/UI/Bubbles/` に置いた。
- 水門: `/Game/Doboroku/Map/Bridge/T_WaterGateBubble_Before/After` に上書きで取り込み（設定は前と同じ UI・ミップなし）。前の .uasset は `Saved/Backup_bubbles_20260928/`。
- 擁壁: 新しく `T_RetainingWallBubble_Before/After` と `Bubble_RetainingWall`（`DisasterPreventionStates` 3、PieceRange 4500）。
- C++ `ADoborokuFacilityBubble` に `AfterSpeaker` を追加。建設済みなら「建設後」の吹き出しは `AfterSpeaker` の位置から出て、その人が話す（未設定なら今までどおり `Speaker`）。話す人が入れ替わると前の人は話すのをやめる。
- 住民（`Tools/NPC/plan_npc.py` を `KEEP=1` で実行 → 既存の住民はそのまま、足りない分だけ追加。`place_npc.apply_plan()` で配置）:
  - `Resident_RetainingWall`（おばあさん、マス3の北西）/ `Resident_RetainingWallAfter`（男の子、その奥）
  - `Resident_LeveeAfter`（女性、`Resident_Levee` の奥）/ `Resident_WaterGateAfter`（男性、`Resident_WaterGate` の奥）
  - 「奥」＝カメラから遠い側（+Y）に300以上、前の人から600〜1800。前の人の場所は、奥に空きがある所だけから選ぶ。
  - 変更前の計画は `Tools/NPC/npc_plan_backup_20260928.json`。`obstacle_dump.json` と `ring_dump.json` はこのとき取り直した。
- 吹き出しの尾の先は画像の (0.01, 0.50)（水門・擁壁の `TailAlignment`）。
- PIE で確認（住民の `IsSpeaking` を毎フレーム記録）: 駒がマス3付近を歩くと `Resident_RetainingWall` だけが話し、擁壁を建てた後は `Resident_RetainingWallAfter` だけが話した。水門の新しい「建設前」の画像が表示されることも画面で確認。
- 道路舗装の吹き出し（話し手は車 `Town_Car_3`）は変えていない。

### 未確認
- 堤防・水門の「建設後」の吹き出しを、実際に建てた状態で画面で見ていない（仕組みは擁壁と同じ）。
- 奥の住民が建物の陰に隠れないか（マス9は北がパン屋の裏になる）。

## 1.14 直近の作業（2026-09-28 夜）: クイズの出題音とシンキングタイムの BGM

- ユーザーが `SourceArt/Audio/BGM_mp3/` に `クイズ出題音.mp3` と `シンキングタイム.mp3` を追加した（23:06〜23:08）。
- **シンキングタイム** → 今のクイズ BGM `/Game/Audio/BGM/BGM_Board_Quiz` に取り込み直した（差し替え。名前と置き場所は同じ）。設定は前と同じ（`SC_BGM`、Volume 1.0、ループ）。長さ 103.43 秒 → **14.77 秒**（ループする）。前の .uasset と mp3 は `Saved/Backup_quizbgm/`。
- **クイズ出題音** → 新しいアセット `/Game/Audio/SE/Quiz/SE_Quiz_Question`（`SC_SE`、Volume 1.0、ループなし、1.83 秒）。
- C++（`DoborokuAudioDirector.*`）: クイズの画面が出た瞬間に出題音を鳴らし、盤面の BGM を一時停止する。出題音が終わってから（最大 4 秒）シンキングタイムを流す（無音の間は `ETrack::BoardQuizIntro`）。クイズが終わると盤面の BGM を続きから再開する。
- ゴール後クイズ（`bPostGoalQuizPending`）でも同じように鳴るようにした（前はゴール後クイズでは BGM が変わらなかった）。
- PIE で確認（ログの時刻）: クイズの画面が出てから 1.85 秒後にシンキングタイムに切り替わった（出題音の長さと一致）。閉じると盤面の BGM が再開。ゴール後クイズのフラグでも同じく切り替わった。

### パッド（1.13 の続き）
- ユーザーが盤面で 3 本試したログ（23:06 ごろ）を `Saved/PadLogs/` に残した。盤面ではローカルプレイヤーが 1 人なので、2P・3P の押下は `NO local player` と出るのが正しい（盤面では 2P 以降は手番のときだけ中継される）。ミニゲームのログはまだない。

### 未確認
- 出題音とシンキングタイムを耳で聞いたときの音量・つながり。出題音は `SEVolume` 0.8 で鳴らしている。
- シンキングタイム 14.8 秒は、20 秒の制限時間の途中でループする。継ぎ目が自然か。

## 1.13 直近の作業（2026-09-28 夜）: BGM 4曲を鳴らす C++ ／ 2P・3P のパッドの調査の続き

### BGM（【61】の続き）
- 聞こえなかった原因: 1.05〜1.06 で取り込んだだけで、どこからも鳴らしていなかった。
- `UDoborokuAudioDirector`（`Source/doboroku_dev/DoborokuAudioDirector.*`）に追加:
  - 盤面でクイズ画面が出ている間（GameState `bQuizWidgetVisible`）は `BGM_Board_Quiz`。盤面の曲は一時停止し、クイズが終わると続きから再開する。
  - 7ターンモード（`CurrentGameMode` = 0、`NewEnumerator0`）の最後のラウンド（`CurrentRound >= MaxRounds`）は `BGM_Board_FinalTurn`。
  - `Lvl_PipeCleaner` は `BGM_Pipe`、`Lvl_BridgeInspection` は `BGM_Bridge`（結果のジングルは今までどおり）。
  - `DoborokuReflection.h` に `GetByte`（byte / enum プロパティ）を追加。
- PIE で確認（ログ `AudioDirector: BGM -> ...`）: タイトル → 盤面 → クイズ → 盤面の再開（`BGM resumed`）→ パイプ → 橋 → 盤面 → 7ターン目。7ターンモードが `CurrentGameMode` 0 になることは、タイトルの「7ターンモード」ボタンから始めて確かめた。
- 音そのものは聞いていない（MCP では音が聞けない）。音量は今までの BGM と同じ `BGMVolume` 0.5。

### 2P・3P のパッド（1.12 の続き）
- ゲーム側の割り当ては PIE で正しい（ミニゲームで PC 4つ、cid 0〜3、Slate ユーザー 0〜3、IMC のキーあり、フォーカスはゲーム画面）。
- USB の Pro Controller の MAC は、サブコマンド 0x02（デバイス情報）の返事（0x21、[19..24]）で取れる。0x80 0x01 の返事は、既に USB モードのパッドでは返ってこない。Bluetooth の MAC は親デバイスの ID（`BTHENUM\..._<MAC>_C00000000`）から取る。
- 今この PC にある 4 本の MAC はすべて違った（USB: ED5B / 0960、Bluetooth: D3FA / E76B）。そのため「1本のパッドが USB と Bluetooth の2本に見えていた」という 1.12 の仮説では、12:55 のプレイは説明できない。同じ MAC のリンクは同じプレイヤーにまとめる処理は入れたままにしてある（安全策）。
- 原因を特定するための記録を `LogDoborokuHidPad` に追加した:
  - 参加したとき: `pad <USB/BT ラベル> (MAC ...) joined as player N (buttons 0x..)`
  - ボタンを押したとき（マップが変わった最初の1回と、その後は5秒に1回）: `[マップ名] player N (...) pressed <キー> -> local player cid X (PC 名), N local players; slate user U focus <ウィジェット>`
  - 2P・3P の行が「NO local player」なら割り当てのずれ、ローカルプレイヤーはあるのに動かないならミニゲーム側、行そのものが出ないならパッドの読み取り側。
- **ログはビルド／起動のたびに消える。** 2P・3P が動かなかったら、エディタを閉じる前にログを読むこと。

### 未確認
- 実機のコントローラー4本でのミニゲーム（押した記録が出るか、2P・3P がどこで止まるか）。
- BGM を実際に耳で聞いたときの音量と切り替わり。
- 盤面の効果音（建設・地震・コイン・ポイント・防御、HANDOFF_MainPC 5.2 の案）は未実装。

## 1.12 直近の作業（2026-09-28 夜・本体担当の PC）: 修正3件 ①4人のときCPUの強さを選べなくする ②2P・3Pのパッド ③重機レースの選ぶ順番

- ユーザーの指示で C++ と Blueprint を変えてビルドした（成功、`lastBuild.status == "succeeded"`）。Diversion の操作はしていない。
- 控え：`SourceArt/BridgeInspection/Backup_Cpp_req61/`（DoborokuGameLibrary.cpp/.h、DoborokuHidGamepad.cpp、WBP_PlayerSetup.uasset、BP_GS_Race.uasset）。

### 変えた場所
| 種類 | ファイル／アセット | 中身 |
|---|---|---|
| C++ 新規 | `Source/doboroku_dev/DoborokuCPUStrengthLock.h/.cpp` | プレイヤー設定画面に置くウィジェット。毎フレーム画面の `SelectedHumanCount` を読み、4人なら CPU の強さの欄を暗く（不透明度 0.3）して、ボタン5つ（◀▶・やさしい・ふつう・つよい）を押せなくする。欄の中央に「4人で あそぶときは CPUは いません」を出す。3人以下に戻すと元に戻る |
| Blueprint | `WBP_PlayerSetup` | Canvas に上のウィジェット `CPULock` を追加（全面、クリックを取らない）。グラフは変えていない |
| C++ | `DoborokuGameLibrary` | `OrderRaceDraftByLastRound(RaceGameState)` を追加。2ラウンド目からは、前のラウンドの着順（`FinishOrder`）の下から順に `PickOrder` を並べる。1ラウンド目はシャッフルのまま |
| Blueprint | `BP_GS_Race` | `StartDraft`：`Shuffle` の直後に上の関数を入れた。`StartRound`：`FinishOrder` を消すのを `Start Draft` の後に移した（前は先に消していたので、前のラウンドの着順が使えなかった） |
| C++ | `DoborokuHidGamepad.cpp` | ②の対策（下を参照） |

### ③ 仕様（重機レース仕様書 v1.1 §3.1）と違っていた点
- 仕様：1ラウンド目はランダム、2ラウンド目からは前のラウンドの順位の下位から（最下位 → 3位 → 2位 → 1位）。
- 変更前：4ラウンドとも毎回シャッフルしていた。

### ② わかったこと・したこと
- この PC のログには、ユーザーが遊んだときの記録が無かった（ビルドのたびにログが消える。残っていたのは私が PIE を動かした分だけで、パッドのボタンは1回も押されていない）。そのため原因は特定できていない。
- コードを読んで見つけた、起こりうる原因は2つ。
  1. **Pro Controller を USB と Bluetooth の両方でつないでいると、1台が2つのパッドに見える。** これまでは「同じフレームに同じボタン」のときだけ1台とみなしていたので、2つの報告の届く時間がずれると、1台が 2P と 3P の2人分として参加してしまう。→ 0.35 秒以内に同じボタンで参加したものは1台とみなすように変えた。本当に別の2台だった場合は、片方が違うボタンを 0.35 秒以上押し続けると別のパッドとして参加し直す。
  2. **XInput のパッド（Xbox のコントローラーや、Steam の仮想パッド）が1つでもつながっていると、Pro Controller と DualShock 4 は全部止まる**（Steam Input で二重に入力されないための、前からの仕様）。1P が Xbox 系で 2P・3P が Pro Controller だと、2P・3P は動かない。→ 仕様は変えず、止まったとき・戻ったときにログに警告を出すようにした（`LogDoborokuHidPad`）。
- レースのプレイヤー作り（`EnsurePlayer`：ローカルプレイヤーを作ってすぐ入力の割り当て）には問題は見つからなかった。IMC 4つのキー割り当ても実行時のデータに入っていた。

### 確かめたこと（PIE）
- ①：人数を4人にすると CPU 欄のボタン5つが押せなくなり（`GetIsEnabled` = False）、不透明度 0.3、案内が出る（スクリーンショットで確認）。3人に戻すと全部元に戻り、「つよい」を押すと強さが 2 になる。
- ③：レースのレベルで `Round = 1`、`FinishOrder = (2,0,3,1)` にして `StartRound` を呼ぶと、`PickOrder` が `(1,3,0,2)`（最下位から）になり、そのあと `FinishOrder` は空になった。`Round = 0` ではシャッフルのまま。`FinishOrder` の中身がプレイヤー番号（0 始まり）であることは `RegisterFinish` のグラフで確認した。
- `LogBlueprint` のエラーは無し。

### 未確認
1. ②：実物のパッド（2〜3台）で遊んで直ったかどうか。まだ動かない場合は、そのとき遊んだ PC の `Saved/Logs/doboroku_dev.log` の `LogDoborokuHidPad` の行（`joined as player`、`ignored`、`PAUSED` など）で原因がわかる。
2. ③：本物のレースを4ラウンド通して、2〜4ラウンド目の選ぶ順番が画面でも下位からになること（関数を直接呼んだ確認だけ）。
3. ①：パッドの十字キーで CPU 欄に移れないこと（押せないボタンは PadNav が飛ばす作りだが、実物では試していない）。

## 1.11 直近の作業（2026-09-28 夜・本体担当の PC）: 音の C++ の案（HANDOFF_MainPC 5.2）を今のソースと照らし合わせた

- C++ と Blueprint は変えていない。Diversion の操作はしていない。
- 結果は `SourceArt/Audio/Proposal_Audio_Cpp.md` の最後に「5. 本体担当の PC での確認結果」として足した（案の本文は変えていない）。
- PIE で7ターンモードを始め、`CurrentGameMode = 0`、`MaxRounds = 7` を確かめた（PIE は止めた）。

### まとめ
- 案の「変更前」は今のファイルと一致。そのまま入れられる。
- 水門・擁壁の建設は `ADoborokuBuiltSwitch`（`BuiltSwitch_WaterGate` / `BuiltSwitch_RetainingWall`）。`BuiltSwitch_Bridge` は建設の演出を出さないので、橋の建設の音は2回鳴らない。
- 直した方がよい点：地震の音と建設の音を `StartSequence` / `StartShow` で鳴らすと、カメラ移動（1.0〜1.2 秒）の前に音が出る。地震は「{地震|じしん}が来た！」を出す所で鳴らす方がよい。建設は「作り始め」か「完成」かを決める。

### 未確認
1. 効果音と BGM を聞いていない（建設の音をどの瞬間に合わせるかは、聞いて決める）。
2. 案の C++ はコンパイルしていない。

## 1.10 直近の作業（2026-09-28 夜・本体担当の PC）: 【60】の続き — ビルドして PIE で順番を確かめた

- ユーザーの指示（「ビルドしてください」）で、`Plugins/VibeUE/BuildAndLaunchGame.ps1 -Map /Game/Maps/Doboroku_Main` でビルドした。
  - 結果：成功（`lastBuild.status == "succeeded"`）。出た警告はエンジンのヘッダーの C4996 だけ。
  - エディタは同じスクリプトで起動し直した。
- ほかのファイルは変えていない（§1.09 の変更をビルドしただけ）。Diversion の操作はしていない。

### (e) の確認（PIE、タイトル画面のまま）
1. `unreal.DoborokuGameLibrary.pick_minigame_level()` を 7 回呼んだ。
   - 結果：レース → 下水道管 → 橋の点検 → レース → 下水道管 → 橋の点検 → レース（指示どおり）。回数は 0 → 7。
2. 新しいゲームを1回始めた（`pie_helpers.start_game()`：タイトルの「はじめる」→通常モード→プレイヤー設定の「はじめる」の実ハンドラ）。
   - 結果：回数 7 → **0**。そのあと1回呼ぶと **レース**（回数 1）。
3. 追加で、ミニゲームからの復帰を確かめた（`SaveStateForMinigame` → `open_level("Doboroku_Main")`、`bWasRestoringGame` が True になる本物の復帰の流れ）。
   - 結果：回数は **1 のまま**残り、次に呼ぶと **下水道管**（回数 2）。
- `LogBlueprint` のエラーは無し。ログ `PickMinigameLevel #n -> ...` も順番どおり。PIE は止め、背景での間引きは元に戻した。

### 未確認
1. 実際にサイコロでミニゲームのマスに止まり、3つのミニゲームを順に遊んで盤面に戻る、通しの確認（関数を直接呼んだ確認だけ）。
2. 「もういちど」（結果画面から新しいゲーム）を通ったときに 0 に戻ること。同じ `StartGameEvent` の新しいゲームの枝を通るはずだが、その流れでは走らせていない。

## 1.09 直近の作業（2026-09-28 夜・本体担当の PC）: 【60】ミニゲームを決まった順番で出す — C++ を書き換えてビルド待ちで止めた

### 変えた場所（本体担当に伝える用）
| 種類 | ファイル／アセット | 関数・グラフ | 中身 |
|---|---|---|---|
| C++ | `Source/doboroku_dev/DoborokuGameLibrary.cpp` | `UDoborokuGameLibrary::PickMinigameLevel()` | ランダムをやめ、回数 % 3 で レース → 下水道管 → 橋の点検。呼ばれたら回数 +1 |
| C++ | `Source/doboroku_dev/DoborokuGameLibrary.h` | 同じ関数の説明コメントだけ | 関数の形（引数・戻り値）は変えていない |
| Blueprint | `/Game/Doboroku/Blueprints/Core/BP_DoborokuGameInstance` | 変数 | 整数 **`MinigamePickCount`**（既定 0）を足した |
| Blueprint | `/Game/Doboroku/Blueprints/Core/BP_DoborokuGameMode` | EventGraph | `Initialize Game`（新しいゲームの枝）の直後に `Set MinigamePickCount = 0` を挟んだ |

- 盤面側と C++ は、【60】で許された3つ以外は変えていない。Diversion の操作はしていない。**ビルドはしていない**（指示(d)）。
- 控え（変える前）：`SourceArt/BridgeInspection/Backup_Cpp_req60/`（`DoborokuGameLibrary.cpp/.h`、`BP_DoborokuGameInstance.uasset`、`BP_DoborokuGameMode.uasset`）

### (a) 調べた結果
- **新しいゲームを始める処理**：`BP_DoborokuGameMode` のカスタムイベント `StartGameEvent`（プレイヤー設定の「はじめる」や「もういちど」から呼ばれる）。
  - 中で `Cast To BP_DoborokuGameInstance` → `Set bWasRestoringGame` → `Branch(bHasSavedGame)`。
  - false（新しいゲーム）の枝が `GameState.InitializeGame` → `Set bGameStartExplanationActive` … と進む。true（ミニゲームからの復帰）の枝は `RestoreStateFromMinigame` で、`InitializeGame` は通らない。
  - だから 0 に戻す所は `InitializeGame` の直後にした。ミニゲームからの復帰では通らない。
- **ミニゲームから戻るときに値が消えないか**：消えない（作りからの判断）。
  - GameInstance は `OpenLevel` でレベルを開き直しても同じものが残る（GameMode・GameState は作り直される）。
  - 盤面に戻ったときの `RestoreStateFromMinigame` は `bHasSavedGame` を false にするだけで、`MinigamePickCount` には触れない。
  - PIE を始め直すと GameInstance が新しくなるので、0 から始まる。
- GameInstance に前からある `LastMinigameType`（整数）は、別の用途のものなので使っていない。

### (b) C++ の中身
- 関数の形を変えないため、ワールドの引数は足していない。`GEngine->GetWorldContexts()` から PIE か Game のワールドの GameInstance を探し、`MinigamePickCount` を反射で読み書きする。
  - Blueprint の呼び出しノード（`Delay` → `Pick Minigame Level` → `Open Level`）は、そのまま使える。
- GameInstance が見つからないとき（エディタで PIE をしていないときなど）は、警告を出して1つ目（レース）を返す。回数は増えない。
- static の `Last` は残し、使っていない（`(void)Last;`）。
- ログ：`PickMinigameLevel #<回数> -> <レベル>`。
- エンジンのヘッダーで `FWorldContext::OwningGameInstance` と `UEngine::GetWorldContexts()` があることは確かめた。コンパイルはしていない。

### Blueprint の確認
- `BP_DoborokuGameInstance`、`BP_DoborokuGameMode` とも `BS_UP_TO_DATE`、保存済み。
- つなぎを読み直した：`Initialize Game.then` → `Set MinigamePickCount`（値 0、self は同じ流れの `Cast To BP_DoborokuGameInstance`）→ `Set bGameStartExplanationActive`。`Set bGameStartExplanationActive` の入力は1本だけ（古い線は残っていない）。

### 次にすること（人から「続けて」が来たら）
- (e) の確認：GameInstance はエディタの PIE でしか作られないので、**PIE をタイトル画面のまま始めて**（ゲームは進めない）、Python から `unreal.DoborokuGameLibrary.pick_minigame_level()` を 7 回呼ぶ → レース→下水道管→橋→レース→下水道管→橋→レース。
  - そのあと、新しいゲームを始める処理を1回（プレイヤー設定の「はじめる」のボタンの実ハンドラ）通して、もう一度呼び、レースに戻ることを見る。

### 未確認
1. C++ のビルド（していない）。
2. (e) の 7 回の順番と、新しいゲームで 0 に戻ること。
3. 実際にミニゲームへ行って戻ったあとも、回数が残っていること（作りからの判断だけ）。
4. 5.2 の音の C++ は手を付けていない（人とチャットの Claude が確かめてから入れる決まり）。
5. `HANDOFF_MainPC.md` 2章のプロジェクトの場所は、ミニゲーム担当の PC のもの。この PC は `C:\Users\kinosita\Documents\Unreal Projects\doboroku_dev`。

## 1.08 直近の作業（2026-09-28 夜）: 【62】の続き — HANDOFF_MainPC.md に【60】の指示文を入れた

- 盤面側（/Game/Doboroku/）と C++ は変えていない。Diversion の操作はしていない。
- 【60】は、まだ一度も送られていなかった指示だった（見つからなかったのは正しかった）。ユーザーから指示文を受け取った。
- `HANDOFF_MainPC.md` の 5.1 だけを変えた。ほかの章は変えていない。
  - 空けてあった欄に、【60】の指示文をそのまま入れた（引用の形）。
  - 「見つからなかった」「分かっている条件だけを書いた」という断り書きを消した。
  - 回数を GameInstance に置く理由と、`static FName Last` の注意は、補足として残した。
- 追記：1章の「【60】の元の指示文は、この PC の記録からは見つからなかった。」の一文を消した（5.1 と食い違っていたため）。5.1 の2つの補足とほかの章は変えていない。

### 未確認
1. 1章の「【60】の元の指示文は見つからなかった」という一文は、ほかの章を変えない指示のため、そのまま残っている。5.1 と食い違う。
2. 【60】そのものは、まだ始めていない（本体担当の PC で行う）。

## 1.07 直近の作業（2026-09-28 夜）: 【62】本体担当の PC への引き継ぎファイル

- 盤面側（/Game/Doboroku/）と C++ は変えていない。Diversion の操作はしていない。走らせる確認はしていない。
- ミニゲーム担当の PC での作業は、ここまで。残りは、本体担当の PC の Claude Code が `HANDOFF_MainPC.md` を読んで続ける。

### 作ったもの
- `HANDOFF_MainPC.md`（リポジトリ直下、新規）。章は次のとおり。
  - 1〜7章：目的と読み方、環境、3つのミニゲームの今の状態、盤面側と共通のアセットを変えたもの、残っている作業、未確認の一覧、決まり
  - 8章：受け渡しで届くもの・届かないもの
  - 9章：コミットしてほしいもの
- 4章（変えたもの）の範囲は、ミニゲーム担当の節（§0.74 重機レースのコース改修 〜 §1.07）とした。それより前の盤面・マップの作業は、この文書の各節にある。
- **【60】の元の指示文は、この PC の会話の記録・HANDOFF.md・Chat2.md・仕様書のどこにも見つからなかった。**
  - `HANDOFF_MainPC.md` の 5.1 に、今回の依頼文から分かる条件だけを書いた。
  - 元の文を貼る欄を空けてある。

### 届くもの・届かないもの（`.dvignore` の中身から判断）
- 届かないもの
  - `SourceArt/**/*.png`
  - `*.obj`
  - `Saved/*`
  - `*.sln`
- `!Content/**` があるので、Content の下は全部届く。
- 表は `HANDOFF_MainPC.md` の8章。

### コピーしたもの（元は消していない・動かしていない）
- `Saved/Backup_req56`、`Backup_req57`、`Backup_req58`、`Backup_req59`、`Backup_req61`
  - コピー先：`SourceArt/Handoff_Backup/Saved_Backup/`
- `Saved/BridgeInspection/*.json`、`Saved/race_course/*.json`・`*.txt`・`DefaultEngine.ini.bak_fixedrate`、`Saved/bridge_look_*.json`
  - コピー先：`SourceArt/Handoff_Backup/Saved_Data/`
- `SourceArt/` の下の .png 78枚と .obj 1つ
  - まとめた先：`SourceArt/Handoff_Backup/SourceArt_png_obj.zip`（約 63 MB）
  - `SourceArt/` の下に置くと .png と .obj は届かないので、zip にした。
- 合計で 101 ファイルと zip 1つ。スクリーンショットはコピーしていない。

### 未確認
1. 実際に Diversion で届くかどうか（`.dvignore` を読んで判断しただけ）。
2. zip を別の PC で開けるか。中の区切りは `\`（PowerShell 5.1 の Compress-Archive で作った）。
3. 【60】の元の指示文の中身（見つからなかった）。
4. `HANDOFF_MainPC.md` の6章は、各節の「未確認」から、あとで済んだものを外して集めた。
   - 外したものが、本当に全部済んでいるかは確かめていない。
   - HANDOFF §0.85 の不具合の表（ゴール音・下水道管の HUD の重なりなど）が、その後に直ったかどうかも確かめていない。

## 1.06 直近の作業（2026-09-28 夜）: クイズ中と7ターン目の BGM を、終わりの無音を切ったものに取り込み直した

- 盤面側（/Game/Doboroku/）と C++ は変えていない。Diversion の操作はしていない。
- ユーザーが `SourceArt/Audio/BGM_mp3/BGM_Board_Quiz.mp3` と `BGM_Board_FinalTurn.mp3` を、終わりの無音を切ったものに差し替えた（19:04）。
- 同じアセットに取り込み直した（名前と置き場所は変えていない）。取り込む前の Sound Class・Volume・ループを控えておき、取り込んだ後に同じ値を書き戻して保存した。

| アセット | 前 | 後 |
|---|---|---|
| `/Game/Audio/BGM/BGM_Board_Quiz` | 105.90 秒 | **103.43 秒** |
| `/Game/Audio/BGM/BGM_Board_FinalTurn` | 213.37 秒 | **209.89 秒** |

- 設定は前と同じ（読み直して確認）：Sound Class `SC_BGM`、Volume 1.0、ループ有効、ステレオ。
- `BGM_Pipe` と `BGM_Bridge` は触っていない（無音は残ったまま）。
- 4曲とも、まだどこからも鳴らしていない（C++ が要る）。

### 未確認
1. 2曲とも聞いていない。切った後の終わり方と、ループの継ぎ目が自然か。
2. `BGM_Pipe` と `BGM_Bridge` の終わりの無音は残っている（ミニゲームの時間より長いので、ループはほぼ起きない）。

## 1.05 直近の作業（2026-09-28 夜）: 【61】の続き — BGM 4曲を取り込んだ

- 盤面側（/Game/Doboroku/）と C++ は変えていない。Diversion の操作はしていない。
- 今鳴っている BGM は変えていない。新しい BGM は、取り込んだだけで、どこからも鳴らしていない（鳴らすには C++ が要る。`SourceArt/Audio/Proposal_Audio_Cpp.md`）。

### 取り込んだもの
- 元のファイル：`SourceArt/Audio/BGM_mp3/*.mp3`。MP3 のまま取り込んだ（変換はしていない）。
- 取り込み先：`/Game/Audio/BGM/`。アセット名はファイル名と同じ。前は同じ名前のアセットは無かった。
- 設定は、今ある BGM（`/Game/Doboroku/Audio/BGM/T_BGM_Map`）と同じ：Sound Class `SC_BGM`、Volume 1.0、ループ有効。4曲ともステレオ。

| アセット | 長さ |
|---|---|
| `/Game/Audio/BGM/BGM_Board_Quiz` | 105.90 秒 |
| `/Game/Audio/BGM/BGM_Board_FinalTurn` | 213.37 秒 |
| `/Game/Audio/BGM/BGM_Pipe` | 432.04 秒 |
| `/Game/Audio/BGM/BGM_Bridge` | 301.92 秒 |

- 長さは、仕様書の表（106 / 213 / 432 / 302 秒）と合っている。
- 道具：`Tools/Audio/import_add5.py` に `bgms()`（取り込みと設定）と `bgm_report()`（読み直し）を足した。
- `SourceArt/Audio/Proposal_Audio_Cpp.md` の「BGM はまだ取り込んでいない」の項を、取り込み済みと長さに書き直した。

### 未確認
1. 4曲とも、聞いていない（音が出るか、音量）。
2. 終わりの 1〜3 秒の無音は切っていない（MP3 のまま取り込む指示のため）。ループしたときに無音の間ができる。
3. MP3 は、パッケージ化（ゲームの書き出し）の後も同じように鳴るか。

## 1.04 直近の作業（2026-09-28 夜）: 【59】橋の点検の制限時間を 60 秒から 30 秒に

- 盤面側（/Game/Doboroku/）と C++ は変えていない。Diversion の操作はしていない。走らせての確認はしていない（指示どおり、Blueprint の読み取りだけ）。
- 変える前の `BP_GS_BridgeInspection` の .uasset：`Saved/Backup_req59/`（HUD はバックアップを取っていない。変えたのは文字の仮の値「60」だけ）

### 制限時間はどこで決まっているか
- **1か所だけ：GameState の変数 `RemainingTime` の既定値。** 60 → **30** にした（`BlueprintService.set_variable_default_value`）。
  - GameState は下水道管のものを写して作ったので、60 はそこから来ていた。組み立て用の道具のスクリプトには、この値を書いた所は無い。
  - `RemainingTime` に値を入れるノードは2つだけ：Tick で `RemainingTime - DeltaSeconds`、0 以下になったときの `0`。ゲームの始めに入れ直す処理は無いので、既定値がそのまま制限時間になる。
  - GameState はレベルに置かれておらず、GameMode（`BP_GM_BridgeInspection`）の `GameStateClass` から実行時に作られる。だから既定値がそのまま使われる。
  - 変数を別に作ってまとめ直すことはしなかった（もとから1か所だったため）。
- HUD の Tick にある「×60」は、見つけたときの点数の文字が上へ流れる速さ（1秒に 60px）で、制限時間とは関係ない。そのままにした。

### 読み取りで確かめたこと
- **時間を減らす**：GameState の Tick → `Branch(bGameActive)` → `Set RemainingTime = RemainingTime - DeltaSeconds` → `Branch(RemainingTime <= 0)` → `Set RemainingTime = 0` → `Set bTimeUp = true`。
  - `bGameActive` はカウントダウンが終わった所で true になる。だから 30 秒は、カウントダウンの後から数える。
- **時間切れで終わる**：GameMode の EventGraph が `NOT bResultsFinalized AND (bTimeUp OR bAllFound)` で `FinalizeRanks` を呼ぶ。`FinalizeRanks` が `bResultsFinalized` を立て、`bGameActive` を false にする。
- **20個全部見つけたとき**：`HitDefect` が残りの数を減らし、0 以下で `bAllFound = true`・`bGameActive = false`。上と同じ GameMode の判定で終わる。**変えていない。**
- **見つける操作**：`TryInspect` は `bGameActive AND NOT bTimeUp AND NOT bAllFound` のときだけ受け付ける（変えていない）。
- **残り時間の表示**：HUD の Tick で `FCeil(RemainingTime)` を整数の文字にして `Txt_Time` に入れる。30 から 1 秒ずつ減り、0 で止まる。
- `Txt_Time` の仮の文字（デザイナーで入っている値）が「60」だったので、「30」にした。Tick が毎フレーム書き換えるので、見えるのは HUD が出た最初の一瞬だけ。
- 説明画面の絵（`T_BridgeInspectBG`）には、秒数は書かれていない。
- コンパイル：`BP_GS_BridgeInspection`、`WBP_BridgeInspectHUD` とも `BS_UP_TO_DATE`。保存した。
  - 既定値を読み直すと `RemainingTime` は 30.0 だった（`HitRadius` の 60 は当たりの半径で、別のもの）。

### 変えたアセット
- `/Game/MiniGames/BridgeInspection/Blueprints/BP_GS_BridgeInspection`（`RemainingTime` の既定値 60 → 30）
- `/Game/MiniGames/BridgeInspection/UI/WBP_BridgeInspectHUD`（`Txt_Time` の仮の文字 60 → 30）

### 気になる点
- CPU の強さの値（【56】）は 60 秒で決めた。「ふつう」では、CPU 3人で約 13 秒に 10 か所見つけていたので、30 秒でも 20 個全部が見つかって早く終わることがある。人間が見つけられる数は減る。

### 未確認
1. 走らせての確認（30 から数え始めること、0 で終わること、結果画面へ進むこと）。
2. 30 秒で、人間とCPU がどのくらい見つけられるか（CPU の強さとのつり合い）。

## 1.03 直近の作業（2026-09-28 夜）: 【61】効果音と BGM（追加仕様書5）

- 仕様書は `SourceArt/Audio/BGM_mp3/Audio_Spec_Add5.md` にあった（指示の `SourceArt/Audio/Audio_Spec_Add5.md` ではない）。
- 盤面の Blueprint は変えていない（下の (b) の理由）。C++ は変えていない。Diversion の操作はしていない。
- 取り込みの道具：`Tools/Audio/import_add5.py`（`sounds()` / `swap_start()` / `report()`）

### (a) 調べた結果
**今ある音の設定**
- 効果音の SoundWave の Volume は 1.0。Sound Class は、場面の音が `SC_SE`、ボタンの音が `SC_UI`。
- BGM の SoundWave の Volume は 1.0、Sound Class は `SC_BGM`（親 `SC_Master`）。ループする。
- C++ `UDoborokuAudioDirector` が鳴らすときの音量：
  - BGM は `BGMVolume` = 0.5（1.5 秒でフェードイン）
  - 効果音は `SEVolume` = 0.8
  - 雨の音は `RainVolume` = 0.6
- 盤面の Blueprint で足した効果音（サイコロ・足音・クイズの正解・不正解）は、音量の引数 1.0。

**場面ごとの場所**
- 建設、地震、防いだ：
  - ルールは Blueprint（`BP_DoborokuGameState` の `BuildMajorConstruction` / `BuildDisasterPrevention` / `ProcessDisasterCandidate` など）。
  - 画面の演出は C++ が出している。
    - 建設：`ADoborokuBuiltSwitch::StartShow`、橋の `ADoborokuBridge`、建物の耐震補強の `ADoborokuQuakeBuildings`
    - 地震・豪雨・防いだ：`ADoborokuBridge` / `ADoborokuQuakeBuildings` / `ADoborokuRainDisaster` の `StartSequence` と `TickSequence`
  - どれも、今は音を鳴らしていない。豪雨の雨の音だけ `SetRainAmbient` で鳴っている。
- コインとポイント：
  - 数値はルールの Blueprint が変える。画面の「+N コイン」「+N ポイント」の表示は、C++ の `UDoborokuScorePopupWidget` が出す。
  - 今は、得点が増えたときに、ミニゲームの得点の音（`/Game/MiniGames/PipeCleaner/sound/得点音`）を1回鳴らしている（C++）。
- クイズ中の BGM、7ターン目の BGM：
  - 盤面の BGM は、C++ `UDoborokuAudioDirector::Tick` がレベル名で決めている。`Doboroku_Main` でゲーム中なら `T_BGM_Map`、ゲーム前なら `T_BGM_Title`。
  - クイズ中・7ターン目の切り替えは、どこにも無い。
- ミニゲームの BGM：
  - 同じ `Tick` がレベル名で決めている。`Lvl_RaceTest` はレース、`Lvl_PipeCleaner` と `Lvl_BridgeInspection` は同じ扱い。
  - 3つとも `レースゲームBGM` で、結果は `ミニゲーム結果発表_BGM`。橋の点検は下水道管と同じ BGM・同じ音。
- ミニゲームの開始の音：
  - アセットは1つだけ：`/Game/MiniGames/racegame/sound/start/レースゲーム_開始ボタン`。
  - C++ `WatchMinigame` が、説明画面が閉じた瞬間（`bIntroActive` / `IntroActive` が true → false）に `PlaySE(Start)` で鳴らす。3つのミニゲームで共通。

### MP3 について
- UE 5.8 の SoundFactory は `.mp3` を取り込める（確かめた）。ffmpeg はこのパソコンに無い。
- **BGM の MP3 4つ（クイズマス_BGM.mp3 など）は、`SourceArt/Audio/BGM_mp3/` にも `SourceArt/Audio/` にも無かった。** 仕様書どおり、BGM はここで止まった。

### (b) 今入れたもの
**効果音6つを取り込んだ**
- 設定は6つとも同じ：Sound Class `SC_SE`、Volume 1.0、ループなし。

| アセット | 長さ |
|---|---|
| `/Game/Audio/SE/Board/SE_Board_Build` | 1.26 秒 |
| `/Game/Audio/SE/Board/SE_Board_Earthquake` | 10.79 秒 |
| `/Game/Audio/SE/Board/SE_Board_Coin` | 1.38 秒 |
| `/Game/Audio/SE/Board/SE_Board_Point` | 1.06 秒 |
| `/Game/Audio/SE/Board/SE_Board_Defend` | 2.26 秒 |
| `/Game/Audio/SE/Minigame/SE_Minigame_Start` | 1.64 秒 |

**ミニゲームの開始の音を差し替えた**
- `レースゲーム_開始ボタン` の中身を `SE_Minigame_Start.wav` から取り込み直した。長さは 0.71 秒 → 1.64 秒になった。
- アセットの名前・Sound Class（`SC_SE`）・Volume（1.0）はそのまま。C++ はこのアセットをそのまま鳴らすので、3つのミニゲームとも新しい音になる（`SEVolume` 0.8 で鳴る）。
- 前のアセットは `Saved/Backup_req61/レースゲーム_開始ボタン.uasset`。同じフォルダに元の WAV（`レースゲーム_開始ボタン.wav`）も残っている。

**決めた音量**
- 効果音のアセットの Volume は 1.0（今の効果音と同じ）。
- BGM を取り込むときは、アセットの Volume 1.0、`SC_BGM`、ループ有効にする。鳴らす音量は、C++ の `BGMVolume` 0.5 がかかる（仕様書の「BGM 0.5」と同じ）。
- 盤面の新しい効果音は、音量の引数 1.0 で鳴らす案にした（`BoardSEVolume`）。仕様書のとおり効果音が小さめ（平均 -19〜-32dB）なので、ミニゲームの 0.8 より上げている。

**盤面の効果音を Blueprint に入れなかった理由**
- 建設・地震・コイン・ポイント・防いだ、の5つの場面は、どれも C++ の演出が画面に見せている。
- ルールの Blueprint 関数は、CPU の番ではサイコロを振った瞬間に同期で走る。駒が歩く前なので、そこで鳴らすと絵より何秒も先に音が出る。
- 人間の番でも、演出はルールの後に順番待ちで始まる。
- 演出の側で鳴らすと、Blueprint で鳴らした分と2回鳴ってしまう。
- だから、5つとも C++ の演出の始まりで鳴らす案にして、Blueprint には足さなかった。コインとポイントも同じで、今ある得点の音（C++）を、コインとポイントの音に分ける案にした。
- そのため、コンパイルした Blueprint は無い。

### (c) C++ が要るので後回しにしたもの（`SourceArt/Audio/Proposal_Audio_Cpp.md`）
1. 盤面の効果音5つを、演出の始まりで鳴らす。
   - `BuiltSwitch::StartShow`、`Bridge` / `QuakeBuildings` / `RainDisaster` の `StartSequence` と、防いだときのメッセージを出す所。
   - 地震の音（10.8 秒）は、演出が終わったらフェードアウトする。
2. 得点の表示の音を、コインの音とポイントの音に分ける（`DoborokuScorePopupWidget.cpp`）。
3. 盤面の BGM の切り替え（`AudioDirector::Tick`）。
   - クイズの画面が出ている間（`bQuizWidgetVisible`）はクイズの BGM。
   - 7ターンモード（`CurrentGameMode` == 0）で `CurrentRound >= MaxRounds` なら7ターン目の BGM。
4. 下水道管と橋の点検の BGM を、レベル名で分ける。
5. `DoborokuReflection.h` に `GetByte` を足す（`CurrentGameMode` を読むため）。
- BGM のアセットが取り込まれてから、【60】と一緒にビルドする。

### 未確認
1. 音は1つも聞いていない（取り込んだ効果音、差し替えた開始の音）。
2. 開始の音が 1.64 秒になって、カウントダウンの音と重ならないか。
3. BGM 4曲の取り込み（MP3 が無いため、していない）。終わりの無音の長さ。
4. C++ の案は、コンパイルしていない。書いた行番号は、今のファイルでの目安。
5. 盤面の新しい効果音と BGM の大きさのつり合い。
6. 水門・擁壁の建設の演出がどのクラスか（案の中で「ビルドの前に確かめる」とした）。

## 1.02 直近の作業（2026-09-28 夕方）: 【58】橋の点検の虫めがねの始めの位置と、動ける範囲を上げる

- 盤面側（/Game/Doboroku/）と C++ は変えていない。Diversion の操作はしていない。CLAUDE.md の重複は直していない（指示どおり）。
- 変える前の `BP_GS_BridgeInspection` の .uasset：`Saved/Backup_req58/`

### (a) いちばん下の変状
- 100通りの並べ方（`Saved/BridgeInspection/grid_layouts.json`）で使われる候補のうち、いちばん下の変状の中心は **y=810**。コンクリートで、橋脚の下の段。
  - 候補全体（748）でも、いちばん下は 810。
  - 810 の候補を含む並べ方は、100通りのうち 49。

### (b)(d) 動ける範囲の下の端：950 → **850**
- 810 + 20 = 830 は 850 以下なので、850 にした。上の端 150 は変えていない。
- GameState に変数 **`MagMaxY`**（float、850）を足した。縦の範囲を決める `FClamp` の Max 3か所を、この変数につないだ（前は 950 が直接書いてあった）。
  - `UpdatePlayers`：人間の虫めがねの動き
  - `CPUStep`：CPU の虫めがねの動き
  - `CPUChoose`：CPU が狙う位置（外すときにずらした位置を含む）
- 組み立て用の道具 `Tools/BridgeInspection/gs_graphs.py` の `clamp_mag` も `MagMaxY` を使うように直した（作り直したときも同じになる）。

### (c) 始めの位置：y 880 → **830**
- `MagPos` の既定値を (540,830)・(820,830)・(1100,830)・(1380,830) にした。横は変えていない。830 は下の端 850 より上。

### 確認（PIE 1回、1600×902）
- エディタ本体の窓が最小化されていないことを、ctypes の `IsIconic` で確かめてから始めた。
- 説明画面をパッドの A で閉じたあと、CPU を止めて（`CPUThink`=999）、始めの位置のまま撮った。
  - `MagPos` は 4つとも y 830、`MagMaxY` は 850 だった。
- スクリーンショット：`Saved/VibeUE/Captures/capture-game-20260928-174707.png`
  - 4つの虫めがねの持ち手の先は、画面で y 約 785px（設計座標で約 942）。一覧の絵の上端（画面 800px、設計座標 960。絵の見えている部分は約 964 から）にはかかっていない。
  - 計算では、持ち手の下端は 830 + (480 − 256) ÷ 2 = 942 で、一覧の絵まで約 22px あく。
- コンパイル：`BP_GS_BridgeInspection` は `BS_UP_TO_DATE`。

### 引き継ぎファイル
- `SourceArt/BridgeInspection/HANDOFF_BridgeInspection_Chat2.md`
  - 4章の最後に【58】の行を足した。
  - 6章の「1.（【55】【56】は終わった。）」の行の先頭に「（済）」を付けた。
  - すでにある文は変えていない。
- これからは、作業が終わるたびに、このファイルの4章に1行足す（6章で終わったものには「（済）」を付ける）。

### 変えたアセットとファイル
- `/Game/MiniGames/BridgeInspection/Blueprints/BP_GS_BridgeInspection`（`MagMaxY`、`MagPos` の既定値、3つの `FClamp`）
- `Tools/BridgeInspection/gs_graphs.py`（`clamp_mag`）
- `SourceArt/BridgeInspection/HANDOFF_BridgeInspection_Chat2.md`（追記のみ）

### 決めたこと
1. 下の端の値は、1か所で変えられるように変数 `MagMaxY` にした。
2. CPU が外すときにずらした狙いの位置も、同じ範囲に収めた（`CPUChoose` の範囲も `MagMaxY`）。

### 未確認
1. 人間が虫めがねを下の端（y 850）まで動かしたときの見え方（持ち手の先は y 約 962 で、一覧の絵の上端にわずかにかかる計算）。
2. CPU が y 810 の変状を狙って動くところ（今回は CPU を止めて撮った）。
3. 16:9 でない窓での見え方（【49】の箱の中なので、同じはず）。
## 1.01 直近の作業（2026-09-28 夕方）: 橋の点検 追加仕様書4（変状の一覧の絵・変状の材料）と【57】候補と並べ方の作り直し

- 盤面側（/Game/Doboroku/）と C++ は変えていない。Diversion の操作はしていない。
- 変える前の `BP_GS_BridgeInspection` と `WBP_BridgeInspectHUD` の .uasset の控え：`Saved/Backup_req57/`

### 追加仕様書4 の1：変状の一覧の絵（`Tools/BridgeInspection/legend_add4.py`）
- `T_BI_DefectLegend`（2800×200、本物の透過）を `/Game/MiniGames/BridgeInspection/UI/` に取り込んだ（UserInterface2D、UI、ミップなし、sRGB）。
- HUD の `Design`（【49】の 1920×1080 の箱）の中に `Img_Legend` を足した。
  - 位置は x 260・y 960、大きさ 1400×100。Draw As=Image、No Tile。
  - 描く順番は、前の `Txt_List` の位置。
- 前の一覧の文字 `Txt_List` と暗い帯 `ListBand` は隠した（消していない）。
- コンパイルは `BS_UP_TO_DATE`。

### 追加仕様書4 の2：変状が正しい材料の上に出ているか（途中まで。【57】で置き換えた）
- 道具 `Tools/BridgeInspection/cand_filter.py`（ホスト側の Python と PIL）。
- 画面の四角を、2D の絵の板の画素に写して数えた。
  - 板は `RefBoard`：X 0 / Z 772、6433×2804cm。カメラは S 2.654cm/px、中心の高さ 634.5。
  - そのため、板は画面の x −252.0 から幅 2424.0px、y −40.1 から高さ 1056.6px に映る。
- 前の格子の 178か所のうち 44か所が外れ、134か所（コンクリート 72・鋼 62）が残った。
  - 外れた場所：PC 桁の下の段 20（桁の下の青みにかかる）、鋼桁の上の段と右端 22（床版にかかる）、支承 2（空が 7〜8%）。
- しかし、「コンクリート 15・鋼 5 を 100px 以上離して」選べる確率は、ゲームと同じ選び方で1回あたり約 0.28% だった（50000回の試算）。選び直しの上限は 100回（`MaxLayoutAttempts`）なので、1回の並べ直しで配置できるのは約 25%。
- PIE で確かめようとしたが、エディタ本体の窓が最小化されていて、ゲームの時間が進まず、確かめられなかった。
- この途中の結果は、次の【57】で置き換えた。

### 【57】候補と並べ方の作り直し
#### (a) 候補（`Tools/BridgeInspection/cand_grid.py`、ホスト側の Python）
- 画面上の 20px おきの格子（x 0〜1920、y 150〜950）の全部の点を調べた。決まりは追加仕様書4の 2(a)(b) と同じ。
- 四角の大きさ：コンクリート 110px。鋼は、基本形の橋の支承の上（±20px の余裕）なら 58px（支承）、それ以外は 100px（鋼桁）。
- 画素の数え方は、積分画像で1つの四角を一度に数える。画素の分け方は、アルファ 128 未満＝空、青−赤 > 12＝鋼、それ以外＝コンクリート。
- **候補 748か所**：コンクリート 494、鋼 254（鋼桁 240・支承 14）。
- 部材ごとの内訳：PC 桁 左 127・右 126、橋脚 左 106・右 110、橋台 左 12・右 13、鋼桁 240、支承 14。
- GameState に入れる値：`CandSize` は、コンクリート 100（遊離石灰は 1.1 倍の 110 で描かれる）、鋼桁 100、支承 58。`CandY` はすべて 390。

#### (b) 並べ方 100通り
- 乱数で「鋼 5 → コンクリート 15、どの2つも 100px 以上」を選ぶ試行を繰り返した。
- **100回試して 100通り**が見つかった（20個を置けなかった試行 0、重なりで捨てたもの 0）。
- どの2つの並べ方も、重なるのは最大 4か所（平均 0.62）。どの並べ方でも、いちばん近い2つの間隔は 100.0px 以上。
- 使われた候補は 748 のうち 671。使われなかった 77 の内訳：鋼桁 36、PC 桁 左 10・右 12、橋脚 左 10・右 7、支承 2、橋台 0。
  - 鋼桁に多いのは、1通りに鋼が 5か所しかない（100通りで 500 枠）ため。
- 出力：`Saved/BridgeInspection/grid_cands.json`、`grid_layouts.json`。

#### (c) ゲームの始め（`Tools/BridgeInspection/layout_table.py`、`BP_GS_BridgeInspection`）
- GameState に書いたもの
  - `CandPos` / `CandMat` / `CandSize` / `CandY`（748か所）
  - `LayoutCands`（int 2000個＝100通り×20。各通りは鋼 5 → コンクリート 15）
  - `LayoutCount`（100）、`LayoutIndex`（選ばれた番号。既定 −1）
- 新しい関数 `LayoutFromTable`
  1. `ClearDefs`
  2. `LayoutIndex` = RandomInteger(`LayoutCount`)
  3. 鋼 5 を `AddDef(Mat 1)` で入れる（腐食）
  4. コンクリート 15 を `ScratchList` に入れて `Array_Shuffle` し、K 0〜14 で `AddDef(Mat 0)`（K 0〜4 鉄筋露出、5〜9 剥離、10〜14 遊離石灰）
  5. `bLayoutOK` = true
  6. `PlaceDefects`
- `CloseIntro`：`ApplyCPULevel` → **`LayoutFromTable`**。前の `LayoutDefects`（選び直しの処理）は、ノードも関数も残し、呼ばないようにした。
- コンパイルは `BS_UP_TO_DATE`。配線は読み戻して確かめた。

#### (e) 確認用の画像（背景の絵と橋の絵を画面どおりに重ね、その上に描いたもの）
- `Saved/BridgeInspection_Candidates.png`：748か所の候補の点（コンクリート＝オレンジ、鋼＝水色、支承は小さい点）。
- `Saved/BridgeInspection_Layout_1.png`〜`3.png`：並べ方の1〜3番目。四角で描いた（コンクリート 110px オレンジ、鋼 100px／支承 58px 水色）。

#### 走らせた確認（PIE 1回、1600×902、エディタ本体の窓の最小化を解いてもらってから）
- パッドの A で説明画面を閉じ、そのあと CPU を止めた（`CPUThink`=999）。
- 選ばれたのは 100通りのうち 51番。`bLayoutOK` は true、`LayoutAttempts` は 0（選び直しの処理が動いていない）。
- **変状 20個**。種類は鉄筋露出・剥離・腐食・遊離石灰が 5個ずつ。
  - 腐食は5つとも鋼の候補、ほかは15とも コンクリートの候補。
  - いちばん近い2つの間隔は 100.0px。変状のアクターは 20 すべて表示。
- スクリーンショット：`Saved/VibeUE/Captures/capture-game-20260928-163417.png`
  - 下の一覧の絵（4枚の札）と変状 20個が写っている。
  - 腐食は鋼桁の上、ほかの3種類は PC 桁・橋脚・橋台の上に出ている。
  - CPU を止める前に 4P が1つ見つけている（4点）。

### 気づいたこと（直していない）
- ゲームの始めの虫めがねの位置（y 880）が、一覧の絵（y 960〜1060）の上に一部重なる。スクリーンショットで、1P〜3P の持ち手が札にかかっている。
- CLAUDE.md には、同じ案内の本文が2回入っている（見出し「# VibeUE — AI agent guide」が2か所）。

### CLAUDE.md
- 「エディタ本体の窓が最小化されていると、新しく始めた PIE のワールドが動かない」は、すでに書いてあった（6374 行目あたり）。
- 見分け方（ワールドの時間が 0 のまま、ctypes の `IsIconic` で読むだけで確かめる）を1行書き足した。

### 変えたアセットとファイル
- 新規：`/Game/MiniGames/BridgeInspection/UI/T_BI_DefectLegend`
- `/Game/MiniGames/BridgeInspection/UI/WBP_BridgeInspectHUD`（`Img_Legend` を追加、`Txt_List`・`ListBand` を隠した）
- `/Game/MiniGames/BridgeInspection/Blueprints/BP_GS_BridgeInspection`（候補、並べ方の表、`LayoutFromTable`、`CloseIntro`）
- ツール（新規）：`Tools/BridgeInspection/legend_add4.py`、`cand_filter.py`、`cand_grid.py`、`layout_table.py`
- 記録：`Saved/BridgeInspection/cands_before_add4.json`（前の 178か所）、`cands_after_add4.json`、`cands_dropped_add4.json`、`grid_cands.json`、`grid_layouts.json`
- `CLAUDE.md`

### 決めたこと
1. 鋼の四角の大きさ（支承 58px か鋼桁 100px か）は、基本形の橋の支承の位置（±20px）で分けた。
2. 変状の奥行き `CandY` は、すべて 390 にした（2D の絵の板 Y 240 より手前）。
3. 並べ方の中は、鋼 5 → コンクリート 15 の順に保存し、コンクリートの種類はゲームの始めにシャッフルして決める（今の `AddDef` の割り当て方をそのまま使った）。
4. 追加仕様書4の 2(c)（並べ直し 20回）は、【57】で選び直しの処理自体を使わなくなったので、行っていない。

### 未確認
1. 51番以外の並べ方を、ゲーム画面で見ていない（画像での確認のみ。1〜3番目は画像あり）。
2. 支承の 58px の候補に腐食が出た場面（今回の 51番では、鋼の 5つとも鋼桁の上だった。100通り全体では、鋼 500 枠のうち 25 が支承）。
3. 人間2〜4人のとき、および盤面から来たときの並べ方（同じ関数を通るが走らせていない）。
4. 虫めがねの始めの位置が一覧の絵に重なることを、どうするか（直していない）。

## 1.00 直近の作業（2026-09-28 午後）: 【55】橋の点検の説明画面を絵に差し替え、【56】「ふつう」での走る確認

- 盤面側（/Game/Doboroku/）と C++ は変えていない。Diversion の操作はしていない。
- PIE は1回（下の「走らせた確認」）。

### 【55】説明画面（仕様書 `SourceArt/BridgeInspection/BridgeInspection_Spec_Add3_Intro.md`、道具 `Tools/BridgeInspection/intro_add3.py`）
- 絵 `T_BridgeInspectBG`（1920×1080）を **`/Game/UI/Minigame/`** に取り込んだ。
  - 取り込みの設定は `T_PipeCleanerBG` と同じにした：UserInterface2D（TC_EDITOR_ICON）、UI、ミップなし、常に読み込み、sRGB、フィルタ既定、2のべき乗にしない。
  - **仕様書とのずれ①**：仕様書は「`T_PipeCleanerBG` と同じ場所 `/Game/UI/Minigame`」としているが、`T_PipeCleanerBG` の実際の場所は `/Game/MiniGames/PipeCleaner/UI/`。仕様書に書かれたパス `/Game/UI/Minigame` の方にした。
- `WBP_BridgeInspectIntro` の作りを、下水道管の説明画面 `WBP_PipeCleanerIntro` にそろえた。
  - `Img_BGFill`（全画面）の上に `Img_BG`（新しい絵、アンカー 0〜1＝画面いっぱいに伸ばす、Draw As=Image、No Tile）。
  - 仮の `Pnl_Dim`・`Txt_Title`・`Txt_Body`・`Txt_Prompt`・`Txt_Table`・`Txt_Foot` は隠した（消していない）。下水道管と同じ扱い。
  - 16:9 でない画面の扱いも下水道管と同じ：絵を画面に合わせて伸ばす。【49】の ScaleBox の箱には入れていない。
- 閉じるボタン `Btn_Start` は残した（押すと `bIntroActive` のとき `CloseIntro` を呼ぶ。前と同じ）。
  - 見た目は4つの状態すべてを NoDrawType にして、見えなくした。
  - 位置は、帯「ボタンをおしてスタート！」の x 70〜1850 / y 930〜1055 を画面に対する比率のアンカー（0.0365〜0.9635 × 0.8611〜0.9769）で置いた。絵が伸びても帯に重なる。
  - フォーカスを取らない設定（【35】）はそのまま。
  - **仕様書とのずれ②**：下水道管の説明画面にはボタンが無い（A／スペースだけで閉じる）ので、「下水道管と同じ置き方」は使えなかった。
- A／スペースで閉じる処理は、PC の入力（IMC の `IA_Confirm`）のまま変えていない。
- コンパイル：`WBP_BridgeInspectIntro` は `BS_UP_TO_DATE`。
- スクリーンショット：`Saved/VibeUE/Captures/capture-game-20260928-153526.png`（PIE、1600×902）。絵が画面いっぱいに出て、仮の文字は出ていない。

### 走らせた確認（PIE 1回。【55】と【56】の「ふつう」を一緒に）
- 1600×900 の窓で `Lvl_BridgeInspection` から始め、同じ PIE のまま `open_level` で下水道管、レースへ移った。
- どれもレベルを直接開いたので、難易度は「読めないとき＝ふつう」の経路になる（GameInstance の `bHasSavedGame` は false）。
- 橋の点検
  - 説明画面を撮ったあと、パッドの A（ユーザー0への注入）で閉じた。
  - `CPULevel` 1、`CPUSpeed` 700、`CPUMissRate` 0.1、`CPUThinkMin/Max` 3.0/5.0 になった。
  - 考える時間の初期値は 3〜5 の範囲に入った。
  - 約 13 秒で CPU 3人が 10か所を見つけた（点数 16 / 30 / 22）。
- 下水道管
  - A で説明画面を閉じた。`CPULevel` 1、`CPUFarGoalChance` 0.15、`CPUPauseChance` 0.15、`CPUPauseTime` 0.8 になった。
  - 約 20 秒で CPU の点数は 0 / 22 / 17。3台の狙いの変化は 7回だった。
  - 止まる処理は、この 20 秒では1回も起きなかった（毎フレームの記録で `CPUPauseUntil` が変わらなかった）。
- レース
  - A で説明画面を閉じ、ドラフトから走行まで進んだ。`CPULevel` 1、`CPUBestPickChance` 0.5 になった。
  - アスファルトで、選んだ重機は次のとおり。
    - 2P（CPU）：ダンプ（最速）
    - 3P（CPU）：ホイールローダー（残りの最速）
    - 1P（人間）：ロードローラー
    - 4P（CPU）：ブルドーザー（最後の1台）
  - CPU 3台は x 9071〜12403 まで走った。1P は操作していないので止まったまま。
- ログの LogBlueprint の Error は 0件。LogScript に、新しい関数（`ApplyCPULevel`・`CPUAutoPick`・`CPUPickGoal`）と説明画面についての警告は無かった。

### 変えたアセットとファイル
- 新規：`/Game/UI/Minigame/T_BridgeInspectBG`
- `/Game/MiniGames/BridgeInspection/UI/WBP_BridgeInspectIntro`
- ツール（新規）：`Tools/BridgeInspection/intro_add3.py`

### 決めたこと
1. 絵の取り込み先は、仕様書に書かれたパス `/Game/UI/Minigame` にした（`T_PipeCleanerBG` の実際の場所とは違う）。
2. 閉じるボタンは、今の `Btn_Start` を使い、見えなくして帯の位置に置いた。下水道管にはボタンが無いため。
3. 【56】の走る確認は、3つともレベルを直接開いて（＝ふつう）、1回の PIE でレベルを移って行った。

### 未確認
1. 【55】実際のマウスで、見えないボタン（帯）をクリックして始まること（クリックはしていない）。
2. 【55】16:9 でない画面での説明画面（下水道管と同じく伸びる作り。見ていない）。
3. 【55】人間2〜4人のときに、2P〜4P のパッドで閉じられること。
4. 【56】盤面から来たとき（`bHasSavedGame` true）に保存された難易度が読まれること。やさしい・むずかしいで走らせてはいない。
5. 【56】下水道管の「少し止まる」が実際に起きること（今回の 20 秒では起きなかった。ふつうは1回の選び直しで 15%）。
6. 【56】レースの CPU がランダムに選ぶ場面（今回のドラフトでは、CPU の選んだ重機はどれも最速か最後の1台で、ランダムに選んだかは区別できない）。
7. 【56】下水道管の 2P の CPU が 20 秒で 0点だったこと。直す前の同じ場面と比べていないので、変えたことによるものかどうかは分からない。

## 0.99 直近の作業（2026-09-28 午後）: 【55】橋の点検の説明画面（止めた）、【56】ミニゲームの CPU の強さを盤面の難易度に合わせる

- 盤面側（/Game/Doboroku/）と C++ は変えていない（盤面は読んだだけ）。Diversion の操作はしていない。PIE は走らせていない。

### 【55】止めた
- 仕様書 `SourceArt/BridgeInspection/BridgeInspection_Spec_Add3_Intro.md` が見つからない。
  - プロジェクト全体を名前で探しても無かった。
  - `Downloads/MinigameUI_Add3.zip` は下水道管の別の仕様（07_pipe_dirt_warning）で、関係なかった。
- 説明画面には手を付けていない。

### 【56】(a) 盤面の難易度の置き場所（読んだだけ）
- 選ぶ画面：`WBP_PlayerSetup` の `SelectedCPUStrength`（int）。
  - `Btn_CPUEasy2` = 0、`Btn_CPUNormal2` = 1、`Btn_CPUHard2` = 2（左右の矢印でも変わる）。
- ゲーム中：`BP_DoborokuGameState.CPUStrengthLevel`（int、既定 1）。`BP_DoborokuGameMode` がゲーム開始時に入れる。
  - 盤面のクイズの正解率は、0 → 0.3、1 → 0.6、それ以外 → 0.9。
- ミニゲームへ行くとき：`SaveStateForMinigame` が `BP_DoborokuGameInstance.SavedCPUStrengthLevel`（int、**既定 0**）に写す。戻るときは `RestoreStateFromMinigame` が GameState に戻す。
  - 同じ GameInstance に `bHasSavedGame`（ミニゲーム中は true）と `ReplayCPUStrength`（「もういちど」用）もある。
- SaveGame（ファイルへの保存）には入っていない（SaveGame のクラスはプロジェクトに無い）。
- 3段階ちょうどなので、当てはめは要らなかった：0＝やさしい、1＝ふつう、2＝むずかしい。
  - 範囲外の値は Clamp(0〜2) で近い段階にする。

### 【56】(b)(c) 作り（`Tools/Minigame/cpu_level.py`）
#### 3つに共通
- 各ミニゲームの GameState に、次のものを足した。
  - `CPULevel`（int、既定 1＝ふつう）
  - 値ごとの表 `Level<名前>`（float の配列、[やさしい, ふつう, むずかしい]）。**値を変えるのはこの表だけ**（ミニゲームごとに GameState の既定値1か所）。
  - 関数 `ApplyCPULevel()`
- `ApplyCPULevel()` がすること
  - GameInstance を `BP_DoborokuGameInstance` にキャストする。
  - 成功し、かつ `bHasSavedGame` が true なら、`CPULevel` = Clamp(`SavedCPUStrengthLevel`, 0, 2)。
  - キャストに失敗したとき、または `bHasSavedGame` が false のとき（レベルを直接開いたときなど）は `CPULevel` = 1（ふつう）。
  - `bHasSavedGame` を見るのは、GameInstance の既定値が 0（やさしい）なので、直接開くとやさしいになってしまうため。
  - そのあと、各表の `[CPULevel]` を使う変数に入れる。
- ゲームの始めに1回だけ呼ぶ。
  - 橋の点検：`CloseIntro` の中、`Set CountdownRemaining` と `LayoutDefects` の間（最初の考える時間が `PlaceDefects` で決まるため）。
  - レース：`StartGame` の最初（最初のドラフトより前）。
  - 下水道管：`CloseIntro` の最初。

#### レース（`BP_GS_Race`）
- 表 `LevelCPUBestPickChance` = [0.0, 0.5, 1.0] → `CPUBestPickChance`
- 新しい関数 `CPUAutoPick`
  - `BestFreeMachine`（コースごとの優先順位で空いている最速の重機）を選ぶ。
  - 乱数 < `CPUBestPickChance` ならそれにする。そうでなければ、空いている重機（`TakenByPlayer` が −1）からランダムに選ぶ（最速の重機が当たることもある）。
  - 最後に `ApplyPick` を呼ぶ。
- `StartTurn` の CPU の分岐は、`AutoPickForCurrent` の代わりに `CPUAutoPick` を呼ぶようにした。
  - 人間が時間切れになったときの `TickDraft` → `AutoPickForCurrent` は、そのまま（最速を選ぶ）。
  - 前の `AutoPickForCurrent` のノードは、実行線が外れたまま残っている。
- 走り方は変えていない。

#### 下水道管（`BP_GS_PipeCleaner`、`BP_CleanerRobot`）
- CPU は 2.5 秒ごと（`CPUThinkDelay`）に `CPUPickGoal` で狙う汚れを選び直す。今までは「距離 ÷ 汚れの点数」がいちばん小さい汚れを選んでいた。
- 無駄な動きを2つ足した。
  1. 遠い汚れ：選び直すたびに、確率 `CPUFarGoalChance` で、ほかの CPU が狙っていない汚れの中から**ランダム**に選ぶ（いちばん良い汚れの代わり）。
     - 候補は同じループで `ScratchGoals` に集めている。
  2. 少し止まる：選び直すたびに、確率 `CPUPauseChance` で、`CPUPauseTime` 秒止まる。
     - `CPUPauseUntil` = 今の時刻 + `CPUPauseTime`。Tick で前進と回転の入力に掛けている `CPUSpeedScale` が、その時刻までは 0 になる（`SelectFloat`）。
- 値

  | | やさしい | ふつう | むずかしい |
  |---|---|---|---|
  | `CPUFarGoalChance`（ランダムな汚れを狙う確率、1回の選び直しごと） | 0.35 | 0.15 | 0 |
  | `CPUPauseChance`（止まる確率、1回の選び直しごと） | 0.35 | 0.15 | 0 |
  | `CPUPauseTime`（止まる秒数） | 1.2 | 0.8 | 0 |

  - 止まっている時間の割合の目安（2.5 秒ごとに選び直すので）：やさしい 約17%、ふつう 約5%、むずかしい 0%。
- むずかしいは、今までと同じ動き。
- **ふつうも前より少し弱くなる。**指示が「ふつう・やさしいで無駄な動きを増やす」だったため。

#### 橋の点検（`BP_GS_BridgeInspection`）
- 表 → 変数
  - `LevelCPUSpeed` = [500, 700, 850] → `CPUSpeed`（px/秒）
  - `LevelCPUMissRate` = [0.25, 0.10, 0.05] → `CPUMissRate`
  - `LevelCPUThinkMin` = [4.0, 3.0, 2.0] → `CPUThinkMin`
  - `LevelCPUThinkMax` = [6.0, 5.0, 3.5] → `CPUThinkMax`
- 今まで数字が直接書いてあったピンを、変数につないだ。
  - `CPUChoose` の「外す確率」0.1 → `CPUMissRate`
  - `PlaceDefects` と `CPUStep` の `RandomFloatInRange(3.0, 5.0)` → `CPUThinkMin` / `CPUThinkMax`
  - `CPUSpeed` は前から変数で、`CPUStep` が使っている。

### 【56】(d) 読み取りでの確認（走らせていない）
- 3つの GameState と `BP_CleanerRobot` は、すべて `BS_UP_TO_DATE`。
- 表の中身と既定値（`CPULevel` 1、変数の既定値＝ふつうの値）を CDO から読み戻して、上の表と一致した。
- 配線をたどって、次のことを確かめた。
  - 3つとも：`ApplyCPULevel` の中で、キャスト失敗 → `CPULevel`=1、`bHasSavedGame` false → 1、true → Clamp(保存値, 0, 2)。そのあと、表の `[CPULevel]` を変数に入れていく。
  - 呼ぶ場所が上のとおりになっている。
  - 橋の点検：`CPUChoose` の比較の B、`PlaceDefects` と `CPUStep` の RandomFloatInRange の Min/Max が、それぞれの変数から来ている。
  - レース：`StartTurn` の CPU の分岐 → `CPUAutoPick`。中身は上のとおり。
  - 下水道管：`CPUPickGoal` の候補集め → ランダム選び → 止まる、の順。確率と秒数は `GSRef` から読む。Tick の2つの掛け算の B が、止まる時間を見る `SelectFloat` から来ている。
- 変える前の4つの .uasset の控えは `Saved/Backup_req56/`。

### 変えたアセットとファイル
- `/Game/MiniGames/BridgeInspection/Blueprints/BP_GS_BridgeInspection`
- `/Game/Blueprints/BP_GS_Race`
- `/Game/MiniGames/PipeCleaner/Blueprints/BP_GS_PipeCleaner`
- `/Game/MiniGames/PipeCleaner/Blueprints/BP_CleanerRobot`
- ツール（新規）: `Tools/Minigame/cpu_level.py`
- `CLAUDE.md`（注意書き1つ）

### 決めたこと
1. 難易度は GameInstance の `SavedCPUStrengthLevel` を、`bHasSavedGame` が true のときだけ読む（既定値 0 で「やさしい」になるのを避けるため）。
2. レースの「ランダム」は、空いている重機すべてからランダム（最速の重機も含む）。
3. 下水道管の「遠い汚れ」は、ほかの CPU が狙っていない汚れからランダムに選ぶ方法にした。いちばん遠いものを選ぶ方法にはしていない。
4. 下水道管の値は、上の表のとおり（やさしいを、ふつうの2倍強にした）。
5. 【55】の仕様書が無いので、走らせる確認はしなかった（【55】と一緒に1回、という指示のため）。

### 未確認
1. 【55】すべて（仕様書が無い）。
2. 【56】走らせての確認（「ふつう」で3つとも動くこと）。
3. 【56】盤面から実際にミニゲームへ行ったとき、`bHasSavedGame` が true で `SavedCPUStrengthLevel` が読めること（配線は、盤面側の保存・復元の作りから判断した）。
4. 【56】下水道管のやさしい・ふつうで、CPU の点数が実際にどれだけ下がるか。
5. 【56】レースのやさしい・ふつうで、ドラフトの画面の表示（CPU が選んだ重機）が正しく出ること。

## 0.98 直近の作業（2026-09-28 午後）: 橋の点検の見た目の差し替え（追加仕様書2：虫めがね・背景・橋の絵・変状の絵・カメラ）

- 仕様書: `SourceArt/BridgeInspection/BridgeInspection_Spec_Add2_UI.md`（書き直した版）。
- 仕様書で「`SourceArt/BridgeInspection/UI/`」と書かれたファイル（虫めがね5枚・背景・見本）は、`SourceArt/BridgeInspection/` に直接置いてあるものを使った（UI/ にある古いものは使っていない）。
- 盤面側（/Game/Doboroku/）と C++ は変えていない。Diversion の操作はしていない。PIE は1回。

### 大事な注意：開始の音は、わざと説明画面を閉じたときに鳴らしている
- **下水道管と橋の点検で、開始の音が説明画面を閉じたときに鳴る（「スタート！」より約3秒早い）のは、わざとそうしている。不具合ではない。**
- §0.95 第5部 (e) と `SourceArt/BridgeInspection/Proposal_BoardConnection.md` に書いた「修正案」は使わないこと（md にも追記した）。

### 取り込み（`Tools/BridgeInspection/ui_add2.py` の `imports()`）
- 虫めがね5枚 `T_BI_Magnifier_1P/2P/3P/4P/Miss` → `/Game/MiniGames/BridgeInspection/UI/`（512×512）
  - 設定は UserInterface2D（TC_EDITOR_ICON）、TEXTUREGROUP_UI、ミップなし、sRGB。
  - 画像の中心がレンズの中心。レンズの内側の半径は、画像で約 120px（右 122・上 119 を実測）。
- 背景 `T_BI_Background` → `/Game/MiniGames/BridgeInspection/Textures/`（1920×1080）
  - 設定は既定の圧縮、sRGB、World、ミップなし。
- 同じアセットに取り込み直したもの（元の設定を残した）
  - 橋の絵 `T_BI_RefBridgeSide_Real` ← `SourceArt/BridgeInspection/Ref_BridgeSide_Real.png`（1900×828。橋脚の下まで描かれ、不透明部分は y 718 まで）
  - 変状4枚 `T_Defect_*` ← `SourceArt/BridgeInspection/Defects/`
  - 2D の絵の板（`BP_BI_BridgeLook` の `RefBoard`：位置 (0, 240, 772)、大きさ 64.33×28.04）は変えていない。

### カメラ（`camera()`）
- `BI_Camera` の Z：801.5 → **634.5**。GameState の `CamZ` も 634.5 にした。横の位置とカメラの幅（5095.4）は変えていない。
  - `Tools/BridgeInspection/build_level.py` の `CAM_Z` も 634.5 にした。
- PIE で測った画面の位置（1600×902 の窓を設計座標に直した値）
  - 地面の高さ 0 → y **779.6**（仕様 780）
  - 防護柵の上（Z 1550） → y **194.3**（仕様 194 前後）
- 変状の候補を計算し直した（決まりは変えていない：画面の外や y 150〜950 の外に出ない、40px 間隔）。
  - 数は **178 のまま**（コンクリート 92・鋼 86）で、変わらなかった。位置は、画面の上へ約 63px ずれた。
  - `CandPos` などは GameState に書き直して保存した。

### 背景（`background()`）
- マテリアル `M_BI_Background`（Unlit・不透明・両面、色 = テクスチャ × `Brightness` 1）と `MI_BI_Background` を作った。
- `BI_Background`：`/Engine/BasicShapes/Plane` の板。
  - 位置 (0, **−1000**, 634.5)、2D の絵の板と同じ向き（roll 90）。
  - 大きさ 50.954 × 28.662（= 1920×1080 px × 2.654cm）で、カメラの映す範囲にちょうど合う。
  - 当たり判定なし、影なし。
- 仮の地面・川・空 `BI_GroundL/R`、`BI_GrassL/R`、`BI_RiverBed`、`BI_River`、`BI_Sky` は、ゲーム中は見えないようにした（消していない）。
- 手前の護岸 `T_BI_Foreground` は、作られていなかった。
- 前後の順番（奥から）：背景 Y −1000（不透明）→ 2D の絵の板 Y 240（半透明）→ 変状 Y 250〜385（半透明、並べ替えの優先順位 10）→ HUD。

### 虫めがね（`Tools/BridgeInspection/hud_add2.py`、`WBP_BridgeInspectHUD`）
- `MagRing_0..3`（Image）
  - 画像を `T_BI_Magnifier_1P..4P` に替え、表示 256×256、Draw As=Image、No Tile、色は白にした。
  - Tick での位置は `MagPos − (128,128)`（前は −60）で、画像の中心が当たりの判定の点に来る。
- 色を灰色にする処理は外した（リングの `SetColorAndOpacity` は白の固定値）。代わりに、空振りで止まっている間の分岐の最後で、画像を差し替えるようにした。
  - 止まっている間：`SetBrushFromTexture(MagMissTexture)`
  - それ以外：`SetBrushFromTexture(MagTextures[i])`
  - 変数 `MagTextures`（4枚）と `MagMissTexture` を足した。
- 大きな「×」と残りの秒数は、今までどおり。
- 前の持ち手 `MagHandle_0..3` は隠した（消していない。Tick の位置の計算は残っている）。
- 前の輪の画像 `T_BI_Ring` は、使わなくなったが残してある。
- 一覧の文字の後ろに `ListBand`（黒、不透明度 0.4、y 960〜1060、全幅）を足した。`Txt_List` のすぐ下の順番。
- 【49】の「1920×1080 の箱」（`Design`）の中に置いてある。

### 確認
- コンパイル：`WBP_BridgeInspectHUD`・`BP_GS_BridgeInspection`・`BP_GM_BridgeInspection`・`BP_BI_BridgeLook`・`BP_BridgeInspectionPC` がすべて `BS_UP_TO_DATE`。`M_BI_Background` も PIE で描画された。
- PIE 1回（1600×902 の窓、人間4人）。
  - 人間4人にするため、GM の `GetHumanPlayerCount` の `Fallback` を一時的に 4 にした（保存せず、確認のあと 1 に戻して保存した）。
  - PC は4つとも入力の準備ができた（`bInputReady`）。
  - 虫めがねの位置は強制した：1P を左の鉄筋露出、4P を右の変状、2P を川の上。3P は空振りで止まった状態（`MagStun`=999）にした。
- スクリーンショット：`Saved/VibeUE/Captures/capture-game-20260928-150602.png`
  - 4色の虫めがねと、灰色の虫めがね（3P、「×」と秒数つき。秒数は強制した 999 から数えた値）が写っている。
  - 変状、橋脚の基礎が水面に立つところ、暗い帯の上の一覧の文字も写っている。
  - 見本 `mock_bridge_game.png` とほぼ同じ見た目。

### 変えたアセットとファイル
- 新規：`UI/T_BI_Magnifier_1P..4P, _Miss`、`Textures/T_BI_Background`、`Materials/M_BI_Background`、`MI_BI_Background`
- 取り込み直し：`Textures/T_BI_RefBridgeSide_Real`、`Textures/T_Defect_*`（4枚）
- `Blueprints/BP_GS_BridgeInspection`（`CamZ`、`CandPos`・`CandMat`・`CandSize`・`CandY`）
- `UI/WBP_BridgeInspectHUD`（虫めがね、変数2つ、`ListBand`、Tick のノード）
- `Blueprints/BP_GM_BridgeInspection`：`Fallback` を 4 にして 1 に戻した（中身は元どおり）。
- `Maps/Lvl_BridgeInspection`（`BI_Camera` の Z、`BI_Background` を追加、仮の7つを隠した）
- ツール
  - 新規: `Tools/BridgeInspection/ui_add2.py`、`hud_add2.py`
  - 変更: `build_level.py`（`CAM_Z`）
- `SourceArt/BridgeInspection/Proposal_BoardConnection.md`（開始の音の追記）

### 決めたこと
1. ファイルは `SourceArt/BridgeInspection/` 直下のものを使った（指示どおり）。
2. 一覧の後ろの暗い帯は、川の明るい波の上に白い文字が乗るので、入れた（PIE は1回なので、入れた状態で確かめた）。
3. 灰色への差し替えは、今ある「止まっているか」の分岐の最後に足した（新しい判定は作っていない）。
4. 前の持ち手と輪の画像は、消さずに隠した・残した。
5. 背景の板の奥行き Y は −1000 にした（2D の絵の板より奥、隠した空より手前）。
6. 人間4人の確認は、GM の `Fallback` を一時的に 4 にして行い、元に戻した。

### 未確認
1. 実際に空振りしたときに、灰色へ替わってから3秒後にその人の色へ戻ること（止まった状態は強制して撮った）。
2. 虫めがねを実際に動かしたときの見た目と、見つけた印（`Mark_*`）が新しい画像と重ならずに見えるか。
3. 16:9 でない窓での見え方（背景と HUD は【49】と同じ箱なので、黒い帯の内側に入るはず）。
4. 変状の絵の色が、新しい橋の絵と合っているか（数値では測っていない。見た目は写真のとおり）。
5. 見た目「基本形」「Rodin の模型」を選んだときは、背景の絵の前に基本形・模型が出て、仮の地面や川は隠れたまま（確かめていない）。
6. 盤面から遊んだときの人間2〜4人（今回は `Fallback` を変えて確かめた）。
7. 見つけた変状の上の印と点数の表示（今回のスクリーンショットでは、まだ誰も見つけていない）。

## 0.97 直近の作業（2026-09-28 昼）: レースのスタート位置だけの差【53】、盤面の選び方の確認【54】

- 盤面側（/Game/Doboroku/）と C++ は変えていない。Diversion の操作はしていない。
- 関門A を一度動かしたが、差が小さくならなかったので、【45】の位置に戻した。いまのレベルは、この節の作業の前と同じ配置。

### 【53】スタート位置だけの差
#### やり方
- 4台とも同じ重機にする方法は、PIE の中だけで動く Python の毎フレームの処理（`Tools/Test/race_same_machine.py`）。
  - CPU のドラフトはいつもどおり行わせる。選ばれた番号 `BP_GS_Race.PickOfPlayer` を、毎フレーム 1（ホイールローダー）に書き換える。
  - 重機は `DraftActive` が false になった次のフレームに、`PickOfPlayer` から出てくる。そのため、最後の選択も書き換えが間に合う。
  - アセットには何も保存していない。
  - 重機の番号は PIE で調べた：0 ダンプ、1 ホイールローダー、2 ブルドーザー、3 ロードローラー。
- 走らせ方は、全員 CPU の道具 `Tools/Test/race_cpu_check.py`（泥×3、砂利×3、1回目からコースを指定）。
  - 各回とも、4台すべてがホイールローダーだったことを記録で確かめた。
  - 番号 0〜3 のスタートの y は、泥で 13100 / 13700 / 14300 / 14900（0 が左）。
- まとめる道具は `Tools/Test/race_lane_summary.py`。数える決まりは【51】と同じで、x 11400 以上に届いた車だけをゴールとし、時間はレースの時計が動き出してからの秒。
- 記録: `Saved/race_course/cpu_check_r53_{mud,gravel}_{before,after}.json`

#### (a) 今の配置（【45】の後）
| コース | 0（左） | 1 | 2 | 3（右） | 最速と最遅の差 |
|---|---|---|---|---|---|
| 泥 | 11.68 秒・0台 | 12.95 秒・0台 | 9.74 秒・0台 | 9.16 秒（2台）・1台 | 3.79 秒 |
| 砂利 | 17.08 秒・0台 | 13.39 秒・0台 | 12.94 秒・0台 | 12.76 秒・0台 | 4.31 秒 |

- ゴールできなかった1台（泥、1回目、3番、x 7765）は、止まっても岩に当たってもいない。3台目がゴールした後の猶予時間で打ち切られた4位の車。そのため、その位置の平均は、速かった2台だけの平均になっている。
- 1回ごとの時間（泥）：[12.56, 9.02, 10.54, 打ち切り]、[11.90, 14.25, 9.53, 8.63]、[10.58, 15.58, 9.15, 9.68]
- 1回ごとの時間（砂利）：[18.59, 10.27, 19.19, 10.97]、[15.19, 17.28, 9.60, 10.27]、[17.45, 12.61, 10.02, 17.05]
- 同じ重機でも、1台ごとのゴール時間の標準偏差は、泥 2.28 秒、砂利 3.76 秒ある。3回の平均だけで ±1.3〜2.2 秒ほどぶれるので、1 秒の差はこの回数では見分けられない。

#### (b) 動かしたものと、その結果
- 泥・砂利とも差が 1 秒を超えたので、【45】と同じ決まりで関門A を動かした。
  - 動かしたもの: 岩 `Obstacle_*_00/01/02` と、関門B へのヒント `AvoidHint_*_2/_5`。道具は `Tools/Race/gateA_shift.apply`。
  - どちらのコースも左側が遅かったので、関門A を道なりに **−150**（上流、【45】の前から数えて +150）動かした。右の道のりを少し長くする向き。
- 動かした後の同じ走行

| コース | 0（左） | 1 | 2 | 3（右） | 最速と最遅の差 |
|---|---|---|---|---|---|
| 泥 | 9.28 秒・0台 | 13.04 秒（2台）・1台 | 13.00 秒・0台 | 10.12 秒・0台 | 3.77 秒 |
| 砂利 | 12.17 秒・0台 | 17.06 秒・0台 | 9.50 秒（2台）・1台 | 12.23 秒・0台 | 7.56 秒 |

- どちらも差は小さくならなかった（泥は同じくらい、砂利は大きくなった）。遅いレーンも、回ごとに入れ替わった。
  - 1回ごとの時間（泥）：[9.22, 10.26, 11.43, 12.13]、[9.60, 打ち切り, 13.04, 8.60]、[9.02, 15.83, 14.54, 9.64]
  - 1回ごとの時間（砂利）：[9.17, 21.06, 10.06, 17.39]、[13.46, 17.13, 8.94, 9.87]、[13.87, 12.99, 打ち切り, 9.43]
- いちばん短い道の差も悪くなった。そのため、**関門A は【45】の位置に戻した**（決めたこと）。
  - 戻した後の位置を書き出し、【53】の前の書き出し（`s_obstacles_before53.json`）と比べて、差は最大 0.03。
  - `gateA_before53.json` は、この節の前の位置（戻した先）。

#### (c) いちばん短い道の長さ（`Tools/Race/s_shortest.py`、スタート −900 / −300 / +300 / +900）
| 配置 | 泥 | 砂利 |
|---|---|---|
| 動かす前（今の配置、【45】の +300） | 14640 / 14520 / 14520 / 14640（差 0.83%） | 14640 / 14520 / 14520 / 14640（差 0.83%）※ |
| 動かした後（−150） | 14640 / 14520 / 14640 / 14760（差 1.65%） | 14640 / 14520 / 14640 / 14760（差 1.65%） |
| 戻した後 | 動かす前と同じ | 動かす前と同じ |

- 泥の「動かす前」と、両方の「動かした後」は、今日計算し直した。
- ※砂利の「動かす前」は、今日は計算し直していない（昨夜の【45】の値。配置は昨夜のまま）。
- 動かした後の値は、動かさずに計算した予測（`Tools/Race/gateA_what_if.py`）とも一致した。

### 【54】盤面の選び方
- 【52】で `PickMinigameLevel` を30回呼んだ順番が、ログ（`PickMinigameLevel -> …`、`Saved/Logs/doboroku_dev.log`）に残っていた。
  - 橋→レース→橋→レース→橋→下水→橋→レース→下水→レース→橋→下水→橋→下水→レース→下水→レース→橋→レース→橋→下水→レース→橋→下水→レース→橋→レース→下水→橋→レース
  - **同じものが2回続いたことは一度もない**（29回の切り替えすべてで違うもの）。
  - 回数は、橋 11・レース 11・下水 8。
- 直前のミニゲームを覚えている場所: `DoborokuGameLibrary.cpp` の `PickMinigameLevel()` の中の `static FName Last`（関数の中の static 変数）。
  - 選ぶたびに、選んだものを入れる。
  - ゲームの保存（GameInstance のセーブ）には入っていないので、エディタやゲームを起動し直すと空に戻る。
  - 同じ起動の間は、PIE を止めても、新しいゲームを始めても残る。
  - 「直前に遊んだもの」ではなく「直前に選ばれたもの」を覚えている。今日の30回のテストの呼び出しも、この値を変えている（いまは最後の「レース」が入っている）。

### 変えたアセットとファイル
- `/Game/Maps/Lvl_RaceTest`：関門A を −150 動かして保存し、そのあと元の位置に戻して保存した（結果は変わっていない）。
- ツール（新規）: `Tools/Test/race_same_machine.py`、`Tools/Test/race_lane_summary.py`、`Tools/Race/gateA_what_if.py`
- 記録: `Saved/race_course/cpu_check_r53_*.json`、`gateA_before53.json`、`s_obstacles_before53.json`、`whatif_*.txt`、`short_after53_*.txt`
- `CLAUDE.md`（注意書き2つ）

### 決めたこと
1. 4台を同じ重機にするのは、PIE の中で `PickOfPlayer` を書き換えるテスト用の方法にした（ゲームのアセットは変えない）。
2. 打ち切られた車は「ゴールできなかった」に数え、平均からは外した（【51】と同じ）。
3. 動かす向きは、両コースとも左が遅かったので、右の道のりを長くする向き（−150）にした。量は【45】の半分。
4. 動かしても差が小さくならず、最短の道の差も悪くなったので、【45】の位置に戻した。

### 未確認
1. 3回ずつでは、平均のぶれ（±1.3〜2.2 秒）が 1 秒より大きい。本当にスタート位置による差があるかは、もっと多く走らせないと分からない。
2. 遅くなる原因。岩への接触と3秒以上の停止は、全員 0 回だった。重機どうしのぶつかり合い、またはスタート直後のヒント（`LaneScale`）での寄り方が怪しいが、記録していない。
3. 砂利の「動かす前」のいちばん短い道は、今日は計算し直していない（昨夜の値）。
4. ホイールローダー以外の重機での、スタート位置の差。
5. 【54】実際の盤面プレイで、ミニゲームマスに続けて止まったときの選ばれ方（ログの30回は関数を直接呼んだもの）。

## 0.96 直近の作業（2026-09-28 朝）: 橋の点検【41】【49】、入力の割り当て【50】、レース【51】、盤面への接続の確認【52】

- 盤面側（/Game/Doboroku/）と C++ は変えていない。Diversion の操作はしていない。
- PIE は【49】で4回走らせた（直す前の再現2回、(d) の確認2回）。

### 【41】写実的な橋の絵に入れ替えた
- `SourceArt/BridgeInspection/Ref_BridgeSide_Real.png`（1900×828、本物の透過あり）を `/Game/MiniGames/BridgeInspection/Textures/T_BI_RefBridgeSide_Real` に取り込んだ。
  - テクスチャの設定は前の絵 `T_BI_RefBridgeSide` と同じにした（TC_DEFAULT・sRGB・UI グループ・ミップなし・常に読み込み）。
- 2D の絵の板は `MI_BI_RefImage` を使っている。その `BaseTex` 引数だけを新しい絵に替えた。板の大きさ・位置、親マテリアル `M_BI_RefImage` は変えていない。
- 前の絵 `T_BI_RefBridgeSide` は消していない（親マテリアルの既定値として残っている）。元に戻すときは `MI_BI_RefImage.BaseTex` を前の絵に戻す。
- 2枚の絵の不透明な部分（アルファ > 128）の重なりは IoU 0.928、外接矩形はほぼ同じ（前 14,183〜1887,643、新 9,183〜1891,643）。
- 【49】の PIE の画面で、新しい絵が映っていることを確かめた。

### 【49】画面の形が違うと丸印が変状からずれる
- **(a) 座標の出どころ**
  - 変状の画面での位置（3D）：GameState の `DefPos`（設計座標 1920×1080 の px）から、`PxToCm`・`CamZ` でワールド位置に直して置く。カメラは正投影で、縦横比 16:9 に固定（`constrain_aspect_ratio`）。そのため 16:9 でない画面では、絵が画面に収まるように縮められ、左右（または上下）に黒い帯が付く。
  - 丸印（虫めがねの輪 `MagRing_*`、見つけた印 `Mark_*`）：HUD（`WBP_BridgeInspectHUD`）の中で、同じ設計座標の `MagPos`・`DefPos` をそのまま使う。HUD は画面全体に広がった CanvasPanel で、左上が基準。大きさは DPI の倍率（画面の短い辺 ÷ 1080）だけで変わり、黒い帯のことは知らない。
  - 当たりの判定：GameState の `HitDefect` が、設計座標で `MagPos` と `DefPos` の距離を測り、`HitRadius`（60）以内なら当たり。
  - 1914×994 の窓での実測：
    - 絵は x 74.0〜1841.0、y 0〜994（1 設計 px ＝ 0.9204 px）。
    - HUD は x 0 から始まる（DPI の倍率 0.9202）。
    - そのため、丸印は変状から **73.4 px（設計座標で約 80 px）左**にずれていた。夜の報告の「約 70px」はこれ。
    - 縦は、短い辺が同じ 994 なので、ずれない。
- **(b) 当たりの判定もずれていた**（直す前の PIE、1914×994、CPU は `CPUThink`=999 で止めた）
  - 画面の上で輪の真ん中を変状4の真ん中に合わせた（`capture-game-20260928-094027.png`）。設計座標では変状から 80.5 離れていて、**空振り**になり、止まる時間が付いた。
  - 逆に、輪を `DefPos` に置く（画面では変状より 74 px 左）と**当たった**（`-094056.png`）。
  - 判定そのものは輪（HUD）と同じ座標なので、輪とは合っている。ずれているのは、3D の変状だけ。
- **(c) 直したこと**（`Tools/BridgeInspection/hud_fit.py`）
  - HUD の木を「Root（全画面）→ `FitBox`（ScaleBox、ScaleToFit、全画面に広げる）→ `DesignBox`（SizeBox 1920×1080）→ `Design`（CanvasPanel）」にした。
  - 48個の部品は元の配置（位置・大きさ・Z）のまま `Design` の下に移した。前の配置の控えは `Saved/BridgeInspection/hud_slots_before49.json`。
  - これで HUD はカメラの絵と同じく、1920×1080 のまま画面に合わせて縮み、真ん中に置かれる。GameState・当たりの判定・HUD のグラフは変えていない。
  - コンパイル `BS_UP_TO_DATE`、保存済み。
  - `hud_build.tree()` をまた使うときは、そのあとに `hud_fit.apply()` を実行する（docstring に書いた）。
- **(d) 確認**（直した後の PIE 2回。CPU は止め、虫めがね0を変状の `DefPos` に置いてスペース）
  - 16:9：1280×720 を指定し、1280×722 になった。
    - 3D の変状の位置と、HUD の配置計算による位置の差は最大 0.50 px（20か所）。
    - 変状4・3 で当たった（得点 0→6→12）。
    - `capture-game-20260928-094229.png`：輪が変状3の真ん中、見つけた印が変状4の真ん中に重なる。
  - 16:9 でない窓：1920×1080 を指定し、1914×994 になった（夜と同じ）。
    - 差は最大 0.55 px。
    - 変状0・1 で当たった（得点 0→6→12）。
    - `capture-game-20260928-094320.png`：HUD も黒い帯の内側に入り、輪と印が変状に重なる。
  - HUD の位置は、Python から部品の位置（cached geometry）を読めなかった（大きさ 0 が返る）。そのため、配置の計算とスクリーンショットで確かめた。

### 【50】IMC の実行時の割り当て
- **(a)** 対象の IMC は4つ。
  - `IMC_Vehicle`（レース走行）
  - `IMC_Draft`（`BP_RacePC`：レースの説明・重機選択・結果から盤面へ戻る決定）
  - `IMC_Cleaner`（下水道管）
  - `IMC_BridgeInspect`（参考）
- 実行時に読まれる割り当て（`DefaultKeyMappings`）に入っていなかったキーは、次のとおり。

  | IMC | アクション | 入っていなかったキー |
  |---|---|---|
  | IMC_Vehicle | — | なし（古い 7件＝実行時 7件） |
  | IMC_Draft | IA_Confirm | Enter |
  | IMC_Draft | IA_NavLeft | ← |
  | IMC_Draft | IA_NavRight | → |
  | IMC_Cleaner | IA_Move_Forward | ↑、↓ |
  | IMC_Cleaner | IA_Move_Right | →、← |
  | IMC_Cleaner | IA_Clean | Enter |
  | IMC_BridgeInspect | — | なし（【35】で直し済み） |

  - `IMC_Draft` の実行時の割り当てには、古い配列に無い A・D（左右）が入っていた。これはそのまま残した。
- **(b) 直したこと**（`Tools/Input/imc_live_fix.py`）
  - 上の8件を実行時の割り当ての末尾に足した。今ある割り当ては変えていない。
  - 向きの修飾
    - `IA_Move_Forward`（1軸）: W・↑・スティック上下は修飾なし、S・↓は Negate。
    - `IA_Move_Right`（1軸）: D・→・スティック左右は修飾なし、A・←は Negate。
    - Draft の左右と決定は bool なので修飾なし。
- **(c)** 読み戻した数（古い配列 / 実行時）: Vehicle 7/7、Draft 9/11、Cleaner 13/13、BridgeInspect 11/11。どれも、古い配列にだけあるキーは 0件。
  - 走らせての確認はしていない。
  - 元に戻すときは、足した8件を実行時の配列から消す。

### 【51】レースの確認
- **(a)** カウントダウン中にスタート位置を入れ替える処理は、`Tools/Test/race_start_rec.py` の `arm_swap` だけ。
  - エディタの Python から、PIE の間だけ毎フレームの呼び出しとして登録する作りで、アセット・レベル・C++ には入っていない。
  - 起動時の Python（Tools・Content/Python）にも読み込まれていない。
  - エディタを再起動したので、登録も残っていない。
  - 本番には残っていないので、消したものは無い（テスト用の道具として残した）。
- **(b)** 【45】の後の走行（`cpu_check_r45_A/B/C`）。ゴール＝x 11400 以上に届いた車、時間はレースの時計が動き出してからの秒。
  - r45_C の1レース目は、`arm_swap` でブルドーザー（0番）とホイールローダー（3番）の位置を入れ替えた。そのため、この2台は入れ替えた後の位置で数えた。

  | コース | 位置 | 走った台数 | 平均ゴール時間（秒） | ゴールできなかった台数 |
  |---|---|---|---|---|
  | 泥 | 0（左） | 6 | 14.14 | 0 |
  | 泥 | 1 | 6 | 16.09（5台） | 1 |
  | 泥 | 2 | 6 | 13.37 | 0 |
  | 泥 | 3（右） | 6 | 11.02 | 0 |
  | 砂利 | 0（左） | 3 | 14.28 | 0 |
  | 砂利 | 1 | 3 | 12.14 | 0 |
  | 砂利 | 2 | 3 | 13.05 | 0 |
  | 砂利 | 3（右） | 3 | 11.18 | 0 |

  - ゴールできなかった1台は、r45_C の3レース目、1番のブルドーザー（x 9278）。

### 【52】盤面につなぐ変更がエディタに入っているか
- `Binaries/Win64/UnrealEditor-doboroku_dev.dll` は 09:08 にビルドされ、エディタは 09:19 に起動してこれを読み込んだ（`doboroku_dev.log`）。
- DLL の中に `/Game/MiniGames/BridgeInspection/Maps/Lvl_BridgeInspection` の文字列が入っている（`Lvl_BridgeInspection` は2か所：PickMinigameLevel のパスと、AudioDirector の比較）。
- ソースは控え（`SourceArt/BridgeInspection/Backup_Cpp/`）と比べて、変えた2か所だけが違う。
- エディタで `DoborokuGameLibrary.pick_minigame_level()` を30回呼んだ結果は、橋の点検 11・レース 11・下水道管 8。前は2つしか出なかった。
- AudioDirector は、コードと DLL の文字列で確かめた。音は鳴らしていない。

### 変えたアセットとファイル
- `/Game/MiniGames/BridgeInspection/Textures/T_BI_RefBridgeSide_Real`（新規）、`Materials/MI_BI_RefImage`（BaseTex）
- `/Game/MiniGames/BridgeInspection/UI/WBP_BridgeInspectHUD`（木の形。控え `Saved/BridgeInspection/hud_slots_before49.json`）
- `/Game/Input/IMC_Draft`、`/Game/MiniGames/PipeCleaner/Input/IMC_Cleaner`（実行時の割り当てに足した）
- ツール
  - 新規: `Tools/Input/imc_live_fix.py`、`Tools/BridgeInspection/hud_fit.py`、`bi_align_check.py`
  - 変更: `hud_build.py`（docstring のみ）
- `CLAUDE.md`（注意書き2つ）

### 決めたこと
1. 【41】板の絵は、マテリアルインスタンスの `BaseTex` だけを替えた（親マテリアルの既定値は前の絵のまま）。
2. 【49】直し方は、HUD を 1920×1080 の箱に入れて、絵と同じく画面に合わせて縮めるやり方にした。GameState の座標系（設計 px）と当たりの判定は変えていない。16:9 でない画面では、HUD（プレイヤー札など）も黒い帯の内側に入る。
3. 【49】直す前の再現に、PIE を2回使った（1回目は CPU が先に全部見つけたので、2回目は CPU の考える時間を 999 にした）。(d) の2回とも、CPU は同じ方法で止めた（PIE の中だけ）。
4. 【49】(d) の 16:9 でない窓は、夜にずれが出たのと同じ 1914×994 にした。
5. 【49】スクリーンショットは1回につき1枚にするため、1つ目の変状を見つけてから輪を2つ目に動かして撮った（印と輪の両方が写るように）。
6. 【50】古い配列の `Mappings` は消さずに残した。`IMC_Draft` の A・D は、古い配列に無いが残した。
7. 【51】(a) のテスト用の道具 `race_start_rec.py` は消さずに残した。

### 未確認
1. 【41】新しい絵と、変状の絵の色合わせ（【36】は前の絵で合わせた）。
2. 【41】見た目「基本形」「Rodin の模型」への影響は見ていない（変えていないはず）。
3. 【49】16:9 より縦長の窓（4:3・16:10。上下に帯が付く側）は走らせていない（同じ ScaleBox の仕組み）。
4. 【49】HUD の部品の画面位置は、配置の計算とスクリーンショットで確かめた。部品から直接は読めていない。
5. 【49】説明・カウントダウン・結果の画面（変えていない）の、16:9 でない画面での見え方。
6. 【49】人間 2〜4人のときの2P〜4P の輪（同じ HUD の部品だが、走らせていない）。
7. 【50】キーを実際に押しての確認（指示どおり走らせていない）。下水道管の ←→ でロボットが回る向きは、A・D と同じ向きになるように合わせただけ。
8. 【50】`IMC_Vehicle` には、どちらの配列にも矢印キーが無い（今回は足していない）。
9. 【51】r45_C の1レース目の入れ替えは、`arm_swap` に渡した計画（ブルドーザーを3番へ）とスクリプトの作りから判断した。そのレースのスタート位置の記録ファイルは無い。
10. 【52】盤面から実際に橋の点検が選ばれることと、その BGM・開始音・得点音（指示どおり確かめていない）。

## 0.95 直近の作業（2026-09-28 夜・無人）: 橋の点検【35】【36】【37】【39】【40】【43】、レース【33】【45】【46】、下水道管【48】【34】、盤面への接続【47】、【44】

- 盤面側（/Game/Doboroku/）は変えていない。
- C++ は第5部の2ファイルだけ変えた（残した。まだ動いているエディタには入っていない）。
- Diversion の操作はしていない。エディタは閉じていない。
- 止めた作業: 【41】（`Ref_BridgeSide_Real.png` が見つからない）。

### 第1部 橋の点検

#### 【35】パッドの A・スペースが効かない（最優先）
- **原因（PIE の中で確かめた）**: `IMC_BridgeInspect` のキーの割り当てが、古い配列 `Mappings` にしか入っていなかった。UE 5.8 が実行時に読む `DefaultKeyMappings.Mappings` は 0 件だった。
  - 証拠: PIE 中に `EnhancedInputLocalPlayerSubsystem.query_keys_mapped_to_action(IA_BI_Inspect)` が空。`inject_key` のスペースを2回、`simulate_user_key(0, SpaceBar)` を1回送っても、説明画面は閉じなかった。
  - エンジンのソース `InputMappingContext.cpp` の `PostLoad`: `Mappings` から `DefaultKeyMappings` への移し替えは、古いバージョンで保存されたアセットを読むときだけ行われる。5.8 で作ったこの IMC では、`Mappings` は無視される。レース・パイプの IMC は古いバージョンで作られたので、両方の配列に値が入っている。
- **盤面の C++ が決定キーを取っていないか（調べた結果、取っていない）**
  - `UDoborokuPauseMenu`（PreGame の入力プロセッサー）: `CanOpen` がレベル名 `Doboroku_Main` のときだけ真。ほかのキーを取るのは、メニューが開いているときだけ。
  - `UDoborokuPadMenuWidget`: PadNav が埋め込まれた画面だけにある。`WBP_BridgeInspectIntro` の部品は Root/Img/Img/Pnl_Dim/Txt/Txt/Btn_Start/Txt/Txt/Txt で、PadNav は無い。
  - サイコロ・マス・クイズ・建設メニューの入力プロセッサーは、盤面の画面の部品。このレベルには作られない。
  - PC の `AddMappingContext` の IMC ピンには、正しく `IMC_BridgeInspect` が入っていた（`get_node_infos` で確認）。
  - フォーカス: PIE 中のユーザー0のフォーカスはビューポートだった。
- **ついでに見つけたこと（コードを読んで確認）**
  - 移動（`IA_BI_Move`）のキーに、修飾が1つも無かった。
    - このままだと、WASD と矢印はどれも右に動く（1次元のキーの値が X=+1 になる）。スティックの上下は逆になる。
    - 直したあとも、走らせて向きを確かめてはいない（未確認）。
- **直したこと（C++ は変えていない）**
  - `IMC_BridgeInspect.DefaultKeyMappings` に11件を入れた。
    - A と Left: `InputModifierNegate`
    - S と Down: `InputModifierSwizzleAxis`（YXZ）
    - W と Up: Swizzle と Negate
    - `Gamepad_Left2D`: Y だけ Negate（画面の y は下向き）
    - D と Right、決定の2キーは、修飾なし
  - `BP_BridgeInspectionPC`: プレイヤー番号の決定と `AddMappingContext` を BeginPlay から Tick に移した。
    - Tick で、`bInputReady` が false かつ `GetPlayerControllerID >= 0` のときに1回だけ行う。
    - 続けて `SetInputMode_GameOnly` を呼ぶ（【43】と共通）。
  - `WBP_BridgeInspectIntro.Btn_Start`: `is_focusable` を false にした。マウスでクリックしてもフォーカスを取らないので、画面を閉じたあとにキーが迷子にならない。
- **確認（1回の PIE の中）**
  - スペース: 説明画面が閉じた（`IntroWidget` が None、`bIntroActive` が false）。このときの配置の引き直しは12回。
  - もう一度説明画面を出して（`bIntroActive=true`、`bSetupComplete=false`）、A: 閉じた。引き直しは5回。
  - ゲーム中:
    - A で当たり（腐食、1P +6点）
    - A で空振り（1P に3秒のスタン）
    - スペースで当たり（腐食 +6点）
    - スペースで空振り（スタン）
  - キーは `InputService.inject_key`（ユーザー0）で送った。

#### 【43】人間2〜4人のとき、どのパッドがどの虫めがねを動かすか（コードで確認し、直した）
- `BP_GM_BridgeInspection.EnsureLocalPlayer` は、`GetPlayerController(i)` が無い番号 i に `CreatePlayer(ControllerId=i)` を作る（パイプと同じ作り）。そのため、パッド i は PC i につながる。
- `UpdatePlayers` は、番号が `HumanPlayerCount` より小さいものを人間として扱い、`MagInput[i]` で虫めがね i を動かす。
- **不具合（エンジンのソースで確認）**: 途中で作られた PC（2P〜4P）は、ローカルプレイヤーが付く前に BeginPlay が走る。
  - `LevelActor.cpp` の `UWorld::SpawnPlayActor` では、`GameMode->Login` の中で `FinishSpawning`（BeginPlay）が済んでから、`SetPlayer` が呼ばれる。
  - そのため前の作りでは、2P〜4P の PlayerIndex が −1 になり、`GetSubsystemFromPC` が None で IMC も付かなかった。人間が2人以上だと、2P 以降は動かなかったはず。
  - パイプの PC は、Tick で ID が 0 以上になるのを待っている。こちらも同じ作りに直した（上の `bInputReady`）。
- キーボードはユーザー0（1P）だけ。
- 人間2人以上では走らせていない（未確認）。

#### 【39】`BI_BridgeLook.Look` = 2Dの絵（保存済み）

#### 【41】実写の橋の絵（止めた）
- `Ref_BridgeSide_Real.png` が見つからなかった。探した場所は SourceArt 全体、Downloads、Desktop。
- 2D の板は、今の `T_BI_RefBridgeSide`（イラストの絵）のまま。

#### 【40】カメラ
- `BI_Camera`: ortho 6624 → **5095.38**（÷1.3、2.654cm/px）、位置 Z 759 → **801.5**。
  - 高欄の上（Z 1550）は y≈258、地面（Z 0）は y≈842。
- GS: `PxToCm` 3.45 → **2.653846**、`CamZ` 759 → **801.5**。
- 候補は `build_level.candidates()` で作り直した（100px の間隔は変えていない）。
  - 画面の外にはみ出す候補と、中心が虫めがねの届かない所（y 150〜950 の外）の候補は外した。
  - はみ出しの判定は、絵の**見えている部分**で行った。絵は幅の94%・高さの64%しか使っていないため。
  - 候補の数: 104（コンクリート70・鋼34）→ **178（コンクリート92・鋼86）**。
    - 外したのは80か所: 橋台50、胸壁20、桁の画面の外の端12、支承（橋台）2、など。
    - 残った部材: 鋼桁80、左右の PC 桁 各30、左右の橋脚 各16、支承（橋脚）各2、支承（橋台）各1。
  - 配置の引き直し:
    - 計算上、1回で決まる割合は約13%（平均約8回）。100回で決まらない確率は約 1e-6。
    - PIE では12回と5回だった。

#### 【36】変状の絵
- 取り込み: `/Game/MiniGames/BridgeInspection/Textures/T_Defect_RebarExposure / Spalling / Corrosion / Efflorescence`。
  - 圧縮 Default、sRGB、ミップはテクスチャグループから作る、グループは World。
- `M_BI_DefectTex`（Unlit、半透明、両面）: 色＝RGB、不透明度＝A。
  - `MI_BI_Defect_0..3` の親をこれに付け替えた（0 鉄筋露出、1 剥離、2 腐食、3 遊離石灰）。GS の `DefectMIs` はそのまま。
- 大きさ:
  - 候補ごとの `CandSize` を、コンクリート・鋼桁 100px、支承 58px にした。
  - 遊離石灰は、GS の新しい変数 `TypeSizeDiv`（100,100,100,90.909）で 1.1 倍（110px）にした。
  - `PlaceDefects` の割り算の B ピンにつないだ。
- 回転・反転は無し。エディタで試しに撮った画像 `Saved/BridgeInspection/editor_defect_test.png` で、遊離石灰が下に垂れる向きを確かめた。
- **2D の絵の後ろに変状が隠れる不具合を直した**
  - 原因: 半透明どうしの前後は、カメラから部品の中心までの距離で決まる。そのため、左右の変状が板より奥と判定されていた。
  - 直し方: `BI_Defect00〜19` の `translucency_sort_priority` を 10 にした（レベルに保存）。PIE で、全部見えるようになったことを確かめた。
- **白っぽさの原因と直し方**
  - 原因1: ポストプロセスのフィルム調のトーンカーブ（`tone_curve_amount` 1）が、明るい色の彩度を落としていた。
  - 原因2: 平らな色のマテリアルに、sRGB の数字をそのまま線形の値として入れていた（0.62 → 画面で約 206 になる）。
  - 証拠（PIE の同じ場面）: 空（目標 170,210,240）は、トーンカーブ有りで 165,191,205、無しで 152,189,215。
  - 直したこと:
    - `BI_PostProcess`: `tone_curve_amount` 0、`blue_correction` 0、`expand_gamut` 0、`auto_exposure_bias` 0 → **0.33**（バイアスが無いと画面が約0.9倍に暗かった）。
    - 平らな色の MI（Sky・Ground・River・Grass・Concrete…）を、見本 `mock_defects_game.png` と仕様の色の線形の値にした（`build_level.COLORS_SRGB`）。
- 色の比べ（2D の絵、PIE の画面、バイアス 0.33）。
  - 実写の絵 `Ref_BridgeSide_Real.png` が無いので、代わりに画面に出している `Ref_BridgeSide.png` の同じ場所と比べた。

  | 場所 | 画面 | 元の絵 |
  |---|---|---|
  | コンクリート（床版の側面） | 188,188,188 | 190,189,188 |
  | コンクリート（左の橋脚） | 138,136,136 | 138,136,135 |
  | 鋼桁 | 154,166,175 | 150,167,180 |
  | 空（目標 170,210,240） | 165,205,233 | — |

  - 仕様の目安（コンクリート 184,181,177、塗装 151,169,181）と比べると、コンクリートは今のイラストの絵のほうが無彩色で少し明るい。

#### 【37】CPU の考える時間
- 1.2〜2.5秒 → **3.0〜5.0秒**。`PlaceDefects`（最初の値）と `CPUStep`（1回ごと）の `RandomFloatInRange`。

#### 走らせた確認（1回の PIE）
- 浮いた窓で起動。1920×1080 を指定したが、画面に収まらず 1914×994 になった。
- 20か所が全部見つかるまで: ゲーム開始から **35.98秒**。
  - 1P（テストで入れた当たり）が2か所、CPU が18か所。
  - 残り時間の表示は 20.1 秒だった（1回目に閉じたときから時間が減っていたため）。
- スクリーンショット（`Saved/VibeUE/Captures/`）
  - 4種類すべてと HUD: `capture-game-20260928-013547.png`（時間を止め、結果画面を一時的に隠して撮影。並べ替えの直しを入れた状態）
  - 白っぽさの比べ: トーンカーブ有り `-013628.png`、最終 `-013655.png`
  - 結果画面: `-013504.png`
- 気づいたこと（直していない）: 画面が 16:9 でないと、3D が左右に黒帯付きで縮む。一方で UMG（丸印・虫めがね）は画面の幅いっぱいに出る。1914×994 では、両者が横に約70px ずれた。

### 第2部 【33】泥で CPU がスタートの少し先で止まる

#### (a) 原因
- CPU の運転（`BP_VehicleBase` の Tick）の仕組み:
  - ハンドル = clamp((目標Y − Y)×`SteerGain` 0.002 − (向き − 道の向き)×`YawDamp` 0.045)。目標Y = 道の中心 + `TargetOffset`。
  - アクセル = `CpuThrottle`。いちばん後ろの車からの距離で 1.0〜0.88 倍に落とす追い付き調整（キャッチアップ）で、0.88 より下がらない。**アクセルがゼロになる経路は無い**（全員が止まる原因ではない）。
  - `BP_AvoidHint` は、箱に車が入ると、`SetTargetOffset(SafeOffset)` で目標を置き換える。
- レベルを調べた結果:
  - 泥（砂利も同じ）のスタート直後、x 600〜2600 に、道幅いっぱいのヒントが2つ重なっている（`AvoidHint_Mud_4`・`_1`、どちらも SafeOffset −1500）。
  - これは関門A（大きな岩3個が +Y の壁から斜めに並ぶ）の −Y 側のすき間へ車を寄せるためのもの。
  - **4台全員に同じ目標（−1500）を与えている**ので、スタートで横に並んだ4台が、同じ1本の線へ向かって一斉に横切る。右側のレーンの車ほど長く横切る。
- 実際の記録（`Tools/Test/race_start_rec.py` で毎フレーム記録、`Saved/race_course/start_diag_1.json`）:
  - 動き出して 0.3 秒で、全員の目標が −1500 になった。ハンドルを最大（−1.0）まで切り、向きは最大 −67° になった。
  - ブルドーザー（0番、いちばん左のレーン）:
    - t=1.907秒: 右のレーンから横切ってきたホイールローダーに追突し、速さが 1290 から 273 に落ちた（x 差 408、y 差 256 で箱が重なる）。
    - t=2.79秒: 斜めに入ってきたダンプに当たり、879 から 135 に落ちた。
  - ロードローラーも、t=1.22秒で 860 から 103 に落ちた。
- 過去の「全員が止まった」2レース（old_3、new_4）:
  - 2回とも並びは 0番＝ブルドーザー（加速がいちばん弱い 1050）、3番＝ロードローラー。
  - 止まった位置もほぼ同じ（x 800〜1413、y 12829〜14200。目標の線 y 12500 へ向かって横に並んだ位置）。
  - **推測**: 同じ線へ向かって斜めに押し合った4台が、互いに前をふさいだまま抜け出せなくなった。全員が止まる瞬間そのものは再現していない（修正前の3レースでは起きなかった）。
- 起きなかったこと: 天井のアーチは当たり判定が高さ 800 から上。重機の当たり判定の箱は 0〜320 なので当たらない。

#### (b) ブルドーザーが泥でいちばん遅かった（17.18 秒）理由
- 同じ原因と考える。
  - 泥の倍率はいちばん高い（1.0）が、加速はいちばん弱い（1050。ほかは 1275〜1950）。
  - 最初のドラフトでは、泥で最初に選ばれて、目標の線にいちばん近い 0番（左）のレーンに入ることが多い。
  - そのため、右から横切ってくる速い車に何度も前をふさがれ、そのたびに加速し直しになる（上の t=1.907・2.79 の記録）。
- 過去のログの 0番以外でも、泥のブルドーザーは 14.8〜21.7 秒と遅い。

#### (c) 直したこと
- `BP_AvoidHint` に `LaneScale`（float、インスタンスで編集可、既定 0）を足した。
  - 目標 = `SafeOffset` + `LaneScale` × その車の今の `TargetOffset`。**既定の 0 なら前と同じ動き。**
- `BP_AvoidHint` が、車の**ルートの当たり判定の箱**が入ったときだけ反応するようにした（`OtherComp == GetRootComponent(車)` の Branch）。
  - 重なりのイベントは車の部品（箱・車体・車輪など 7〜10 個）ごとに起きる。そのため、`LaneScale` があると何回も重ねがけされ、目標が −3150（壁の外）まで行ってしまった。
    - この状態の1回目の試し（`fix33_1`）では、6台が壁に向かって止まった。
  - 前の作り（固定の値）は、何回かかっても同じ値だったので問題が出なかった。
  - ほかのヒントは、反応が「いちばん前の部品が入ったとき」から「箱が入ったとき」に変わる。差は最大 27。
- レベル（`Lvl_RaceTest`、保存済み。変える前の値は `Saved/race_course/hints_backup_20260928.json`）:
  - `AvoidHint_Mud_4` / `AvoidHint_Gravel_4`: SafeOffset −1500 → **−1575**、LaneScale **0.5**。
    - 4台の目標は −2025 / −1725 / −1425 / −1125 になる（並び順のまま、横切りなし）。
    - 関門Aの通れる幅（壁 −2400 から岩 `Obstacle_Mud_02` の角 −752 まで、1648）に収まる。壁まで 225、岩まで 223 の余裕。
  - `AvoidHint_Mud_1` / `AvoidHint_Gravel_1`: SafeOffset 0、LaneScale 1.0（今の目標をそのまま返す、何もしないヒント）。消していない。
- 制限時間（泥 22.3）は変えていない。

#### (c) 確認（全員 CPU、泥3レース、`cpu_check_fix33_2.json`）
- 3レースとも、1.5 秒の時点の目標は −2025 / −1725 / −1425 / −1125。
- **スタート付近で止まった・全員止まった: 0回**（3秒以上止まったのは、関門Bの1台だけ）。

  | レース | 0 | 1 | 2 | 3 |
  |---|---|---|---|---|
  | 1 | ブルドーザー ゴールできず（x 10773） | ロードローラー 9.72 | ダンプ 15.31 | ホイールローダー 12.18 |
  | 2 | ブルドーザー 18.83 | ロードローラー ゴールできず（関門Bの岩 `Obstacle_Mud_05` に当たり 10.2 秒止まる、x 7565） | ホイールローダー 9.57 | ダンプ 10.67 |
  | 3 | ダンプ 14.46 | ロードローラー ゴールできず（x 10150） | ホイールローダー 8.90 | ブルドーザー 11.17 |

- 直す前の同じ試し（`cpu_check_diag_1.json`、3レース）:
  - ゴールできず 2台（ブルドーザー x 8512、ロードローラー x 8008・`Obstacle_Mud_02` に接触）。
  - 時間ぎりぎり 2台（21.66、22.22）。
- 残ったゴールできない車は、関門B（`Obstacle_Mud_03〜05` の手前で全員に +800 → +1500 を与えるヒント）と、制限時間の厳しさによるもの。関門B側のヒントは変えていない。

### 第3部

#### 【45】泥・砂利で右側のスタートが不利
- **(a) スタートの番号と画面の右左**
  - 車の `PlayerIndex` 0〜3 が、スタートの横位置 −900 / −300 / +300 / +900（コースの中心から）に並ぶ。
    - 泥の記録: 0番 y 13100、1番 13700、2番 14300、3番 14900。
  - 車は +X 向きに走り、カメラは車の後ろから +X を見る。UE では、+X を見たとき +Y が右になる。
  - よって **0番＝いちばん左、3番＝いちばん右**。
- **(b) スタートの位置ごとのゴールタイム**
  - 変える前（過去のログ `cpu_check_old_*`・`new_*`・`diag_1`。全員が止まった2レースは除く）

    | コース | 0（左） | 1 | 2 | 3（右） |
    |---|---|---|---|---|
    | 泥（9レース） | 平均 12.85・ゴールできず 0 | 15.83・1 | 15.24・3 | 13.00・2 |
    | 砂利（6レース） | 16.98・1 | 17.39・0 | 14.98・1 | 16.37・0 |

    - 泥は、右の2レーンでゴールできなかった車が 18走中5台、左の2レーンでは 18走中1台。
    - 重機の組み合わせは、そろえていない。
  - 変えた後（`cpu_check_r45_A/B/C`。泥6レース・砂利3レース）

    | コース | 0（左） | 1 | 2 | 3（右） |
    |---|---|---|---|---|
    | 泥 | 平均 14.14・ゴールできず 0 | 16.09・1 | 13.37・0 | 11.02・0 |
    | 砂利 | 14.28・0 | 12.14・0 | 13.05・0 | 11.18・0 |

  - 重機の入れ替え:
    - 砂利は、ドラフトで各レースの組み合わせが変わった。
    - 泥は、ドラフトで毎回ブルドーザーが0番になった。そこで `r45_C` の1レース目で、カウントダウン中にブルドーザーとホイールローダーの位置を入れ替えた（`race_start_rec.arm_swap`）。
    - 2・3レース目は、ドラフトの時点でブルドーザーが2番・1番だった。
- **(c) 原因と、動かしたもの**
  - 不利の大きな原因は、スタートのヒントが全員を同じ線（−1500）へ寄せていたこと（第2部）。右のレーンほど長く横切り、ほかの車とぶつかる。
  - 障害物では、**関門A（`Obstacle_Mud_00/01/02`、砂利は `Obstacle_Gravel_00/01/02`）** が、+Y 側の壁から道の中央まで斜めにふさいでいる。そのため全員が −Y 側（左）のすき間を通ることになり、右のスタートほど道のりが長い。
  - 関門Aの岩3個を、**道なりに +300 下流へ**動かした（X +300、Y は道の中心の変化分）。
    - 泥・砂利とも、道具は `Tools/Race/gateA_shift.py`。変える前の位置は `Saved/race_course/gateA_shift_backup.json`、元に戻すときは `restore()`。
  - あわせて、関門Bへ向かうヒント `AvoidHint_*_2`・`_5` も、同じだけ下流へ動かした。
  - 関門Aのすき間（壁から岩の角まで）: 1648 → 1615。重機2台分（402×2＝804）より広い。
  - 関門Aの最後の岩と関門Bの最初の岩の間は、約 4300 → 4000。急な切り返しにはならない（レースで岩への接触が増えていない）。
  - 砂利のスタートのヒントも、泥と同じにした（第2部の直し）。
- **(d) 全員 CPU の走行**
  - 変えた後の泥6レース・砂利3レース（`r45_A`: 泥・砂利・泥、`r45_B`: 砂利・泥・砂利、`r45_C`: 泥×3）。
    - ゴールできなかったのは泥の1台だけ（`r45_C` の3レース目、1番のブルドーザー、x 9278、止まってもおらず接触もなし）。
    - 岩への接触は、泥で1回（`r45_C` の2レース目、ホイールローダーが `Obstacle_Mud_05` に接触して 21.7 秒でゴール）。
  - いちばん短い道のり（`Tools/Race/s_shortest.py`、スタート −900 / −300 / +300 / +900）
    - 泥の変える前: 14640 / 14520 / 14640 / **14760**（差 1.65%）
    - 泥の変えた後: 14640 / 14520 / 14520 / 14640（差 **0.83%**）
    - 砂利の変える前: 14640 / 14520 / 14640 / 14760（1.65%）
    - 砂利の変えた後: 14640 / 14520 / 14520 / 14640（0.83%）
  - +600 まで動かすと、泥の道のりは 14640 / 14520 / 14520 / 14520 で、今度は右が短くなるので、+300 にした。

#### 【46】雪だるまを 1.5 倍・2 倍の速さに
- `Snowman_00` / `Snowman_01` のアクターの大きさを **1.5**（見た目と当たり判定の両方）にした。
  - 当たり判定の半分の大きさ: 101×61×109 → 151.5×91.5×163.5。
  - 足元が基準なので、高さは 0〜327（地面に埋まらない）。
- `BP_MovingObstacle_Snowman.MoveSpeed`（Blueprint の既定値）: 200 → **400**。
- 変える前の値は `Saved/race_course/snowman_backup_20260928.json`。
- すき間（重機2台分＝804 と比べる）
  - 横の動く範囲は ±1200 のまま（`OscillationRange` は変えていない）。
  - 雪だるまの端は ±1291.5 で、壁までのすき間は両側とも **1108.5**。
  - 車の長さの範囲（前後 700）で、障害物の列と雪だるまが同時にかかる場所を保守的に見ても、804 以上の通り道が必ず1本残る（最も狭い組み合わせで 1109）。道がふさがることはない。
  - 道に沿った方向の、雪だるまと障害物の列のすき間は 243〜479（前は 294〜530）。これは車が通り抜けるすき間ではなく、動く範囲を縮めても変わらないので、動く範囲は縮めなかった（決めたこと）。
- 全員 CPU の雪3レース（`cpu_check_r46_snow.json`、1フレーム 0.01 秒）
  - 時間切れ: 0台。ゴール 5.80〜12.88 秒。
  - 雪だるまに当たった: 2回（いずれも `Snowman_00`）。
  - いちばん遅い 12.88 秒の 1.3 倍は 16.7 秒なので、**17.5 秒で足りる**。制限時間は変えていない。

### 第4部 下水道管

#### 【48】回る速さとカメラ
- `BP_CleanerRobot` の既定値
  - `HumanTurnRateDeg`: 270 → **120**
  - `CameraYawSpeed`: 2.5 → **14**
  - レベルに置いた4体も、この値になっていることを確かめた。
- 理由: カメラの向きは `RInterpTo`（指数的に追う）なので、一定の速さで回るときの遅れは「回る速さ ÷ CameraYawSpeed」。
  - 120°/s ÷ 2.5 だと 48° 遅れる。10° 以内にするには 12 以上が必要。14 で計算上 8.6°。
- PIE での測定（`Tools/Test/pipe_turn_test.py`）
  - 入力: 2秒間、ロボットの `MoveRight` を毎フレーム 1.0 に書いた。スティックの IA_Move_Right がロボットに入れる値と同じ。
    - Enhanced Input への入力の注入では、ロボットの値が変わらなかったため、こちらにした（決めたこと）。
  - 結果: 回る速さ **120.0°/s**（2秒で 238.9°）、カメラとロボットの向きの差 **最大 7.13°**、入力をやめてから差が 1° 以内になるまで **0.132 秒**。
  - 差は 0 → 6 → 7° となめらかに増え、止まったあとも 7 → 1.4 → 0.24° となめらかに減った。
  - 記録は `Saved/race_course/pipe_turn_rows.json`。

#### 【34】スクリーンショット（PIE、浮いた窓 1914×994。1920×1080 は画面に収まらなかった）
- 【26】重機を選ぶ画面: `Saved/VibeUE/Captures/capture-game-20260928-020512.png`
- 【31】【32】下水道管（人間2人の上下分割、カメラはロボットの後ろ、上の2つの札「のこり 116 こ」「のこり 37 びょう」）: `capture-game-20260928-020440.png`

### 第5部 【47】盤面につなぐ（C++）
- **C++ の変更は残した。**
  - エディタを閉じずに Live Coding でビルドでき、`Result: Succeeded`、エラー・警告は0件だった。
  - **ただし、動いているエディタにはまだ入っていない**（Live Coding が2回とも「no code changes detected」と言い、差し替えなかった）。次にエディタを起動したときから効く。
- 変えたところ（前後のコードと行は `SourceArt/BridgeInspection/Proposal_BoardConnection.md`）
  - `DoborokuGameLibrary.cpp` の `PickMinigameLevel()`: 候補に `/Game/MiniGames/BridgeInspection/Maps/Lvl_BridgeInspection` を足した。前回と同じレベルを除いて、3つから選ぶ。
  - `DoborokuAudioDirector.cpp` の `Tick`: `Lvl_BridgeInspection` を、パイプと同じ扱いにした（BGM、開始音、得点音、結果のジングル）。
- 控え: `SourceArt/BridgeInspection/Backup_Cpp/`（変える前の4ファイル。md5 で同じことを確かめた）。
- 全ブループリントのコンパイル: `/Game` の 173 個すべてが `BS_UP_TO_DATE`（保存はしていない。一覧 `Saved/bp_compile_result_20260928.json`）。
- (e) 下水道管の開始音が3秒早い件
  - 原因: `DoborokuAudioDirector.cpp` の `WatchMinigame`（129〜131 行目）が、説明画面が閉じた瞬間（`bIntroActive` が false になったとき）に開始音を鳴らしている。そのあと3秒のカウントダウンがある。
  - 修正案は同じ md に書いた。直していない。橋の点検も同じ作りなので、同じく3秒早く鳴る。

### 第6部 【44】これまでの依頼の状態（HANDOFF.md から）

| 依頼 | 状態 |
|---|---|
| 【18】S字のコースの壁と床のマテリアル | 済み（§「【18】S字のコースの壁と床のマテリアル」）。床・壁・天井をスプラインメッシュ用のマテリアルにして、見た目が同じことを確かめた。未確認: スタート直後以外の場所と分割画面での見え方、パッケージしたゲーム |
| 【19】動く雪だるまと雪の障害物（寸法での確認） | 済み（寸法で確かめただけ。`OscillationRange` は変えていない）。当時は走らせていなかった。今夜の【46】の雪3レースで、時間切れ0・雪だるまに当たったのは2回 |
| 【21】 | **記録なし** |
| 【23】Niagara で波のエフェクトを作れるか | 調べただけで、作っていない。人が Niagara エディタでシステムを1つ作り、あとを自動にする案を勧めている。【25】で試した水しぶきは描画されず戻した（§0.91） |
| 【24】「のこり N こ」と「下水がくるぞ！」 | 済み（コンパイルとスクリーンショット2枚）。未確認: 出るときの弾む動き、実際の流れでの出るタイミング、数が減ること、人間1〜3人のときの位置。今夜の【34】の画面で、人間2人のとき「のこり 116 こ」が出ていることは見えた |

### 変えたアセットとファイル
- 橋の点検（`/Game/MiniGames/BridgeInspection/`）
  - `Input/IMC_BridgeInspect`（DefaultKeyMappings・移動の修飾）
  - `Blueprints/BP_BridgeInspectionPC`（Tick で入力の準備、変数 `bInputReady`、SetInputMode_GameOnly）
  - `Blueprints/BP_GS_BridgeInspection`（考える時間 3.0〜5.0、変数 `TypeSizeDiv`、既定値 `PxToCm`・`CamZ`・`CandPos`・`CandMat`・`CandSize`・`CandY`）
  - `UI/WBP_BridgeInspectIntro`（`Btn_Start` はフォーカスを取らない）
  - 新規 `Textures/T_Defect_*` 4枚、新規 `Materials/M_BI_DefectTex`、`MI_BI_Defect_0..3`（親の付け替え）
  - `MI_BI_Sky/Ground/River/Grass/Concrete/ConcreteDark/Deck/Steel/SteelDark/Rail`（色を線形の値に）
  - `Maps/Lvl_BridgeInspection`（`BI_BridgeLook.Look`=2Dの絵、`BI_Camera`、`BI_PostProcess`、`BI_Defect00..19` の並べ替えの優先順位）
- レース
  - `/Game/Blueprints/BP_AvoidHint`（`LaneScale`、ルートの箱だけに反応）
  - `/Game/Blueprints/BP_MovingObstacle_Snowman`（`MoveSpeed` 400）
  - `/Game/Maps/Lvl_RaceTest`（`AvoidHint_Mud/Gravel_1/4` の値、`AvoidHint_Mud/Gravel_2/5` と `Obstacle_Mud/Gravel_00/01/02` の位置、`Snowman_00/01` の大きさ）
- 下水道管: `/Game/MiniGames/PipeCleaner/Blueprints/BP_CleanerRobot`（`HumanTurnRateDeg` 120、`CameraYawSpeed` 14）
- C++: `Source/doboroku_dev/DoborokuGameLibrary.cpp`、`DoborokuAudioDirector.cpp`
- ツール
  - 新規: `Tools/BridgeInspection/defect_art.py`、`bi_pie_check.py`、`Tools/Race/gateA_shift.py`、`Tools/Test/race_start_rec.py`、`Tools/Test/pipe_turn_test.py`
  - 変更: `Tools/BridgeInspection/build_level.py`（カメラ・候補・色）、`gs_graphs.py`（考える時間・TypeSizeDiv）、`pc_graphs.py`（Tick で入力の準備）
- 文書: `SourceArt/BridgeInspection/Proposal_BoardConnection.md`（新規）、`CLAUDE.md`（注意書き4つ）
- 控え: `Saved/race_course/hints_backup_20260928.json`・`gateA_shift_backup.json`・`snowman_backup_20260928.json`・`s_obstacles_before45.json`、`SourceArt/BridgeInspection/Backup_Cpp/`

### 決めたこと
1. 【35】の直し方: C++ を使わず、IMC の実行時のデータ（`DefaultKeyMappings`）を直した。PC は Tick で入力を準備し、説明のボタンはフォーカスを取らないようにした。
2. 【35】の確認で、A の確認のために説明画面をもう一度出した（`bIntroActive=true`、`bSetupComplete=false`）。そのため配置は2回行われた（引き直し 12回・5回）。
3. 【41】は、画像が無いので板のテクスチャを変えていない。【36】の色は、代わりに今の `Ref_BridgeSide.png` と、仕様の目安の色と比べた。
4. 【40】候補の「画面からはみ出す」は、絵の見えている部分（幅94%・高さ64%）で判定した。遊離石灰は 1.1 倍なので、コンクリートの面は 110px の絵で判定した。
5. 【36】変状と 2D の絵の板の前後を、並べ替えの優先順位で直した（これが無いと左右の変状が隠れる）。
6. 【36】白っぽさは、トーンカーブを切り、露出を +0.33 にして直した。平らな色は、見本の色の線形の値にした。
7. 【33】ヒントは消さず、`LaneScale` で並び順を保つ目標にした（SafeOffset −1575、LaneScale 0.5）。重なっているもう1つのヒントは「何もしない」値にした。砂利にも同じ直しを入れた。
8. 【45】関門Aを道なりに +300 動かした（最短経路の差がいちばん小さく、左右がそろう値）。
9. 【45】泥の重機の入れ替えは、カウントダウン中に位置を入れ替えて行った（ドラフトでは毎回ブルドーザーが0番になるため）。
10. 【46】雪だるまの動く範囲は縮めなかった（横のすき間は 1108.5 で 804 以上）。
11. 【48】カメラの追う速さは 14（計算上の遅れ 8.6°、実測 7.13°）。測定の入力は、ロボットの `MoveRight` を直接書く方法にした。
12. 【47】ビルドが成功したので、C++ の変更は残した（第5部）。

### 未確認
1. 【35】実物のパッド（XInput・Pro Controller の HID）での A。確認はキーの注入（ユーザー0）だけ。
2. 【35】移動の向き（WASD・矢印・スティックの上下左右）を走らせて確かめていない。修飾の値を読み戻しただけ。
3. 【43】人間2〜4人のときの、2P〜4P の入力（走らせていない。コードとエンジンのソースで確認しただけ）。
4. 【40】【36】1920×1080 の画面そのもの（撮影は 1914×994。HUD の丸印が3Dから約70px 横にずれて見えるのは、16:9 でない窓のためと考えているが、16:9 では見ていない）。
5. 【36】Rodin の模型の見た目（`MI_BI_Model` の色はトーンカーブが有るときに合わせたので、今は明るさが変わっているはず）。
6. 【36】変状の絵の大きさを、画面で測っていない（計算上の値）。
7. 【33】全員が止まる瞬間そのもの（修正前の3レースでも再現しなかった）。原因は記録と配置からの推測を含む。
8. 【33】【45】ヒントの判定を「ルートの箱」に変えたことによる、アスファルト・雪のヒントへの影響（最大 27 遅れて反応する）。アスファルトは今夜走らせていない。
9. 【46】人間が雪のコースを走ったときの感じ（全員 CPU の3レースだけ）。
10. 【47】実際に盤面から橋の点検が選ばれ、BGM・開始音・得点音が鳴ること（動いているエディタにまだ入っていないため）。
11. 【48】実物のスティックでの回り方（`MoveRight` を直接書いて測った）。
12. パイプと Draft の IMC（`IMC_Cleaner` 13件中8件、`IMC_Draft` 9件中8件）で、古い配列にしか無いキーがあり、効いていない可能性がある（直していない。CLAUDE.md に書いた）。
13. HANDOFF.md に、同じ番号の節が2系統ある（先頭の 0.94〜0.90 と、3299 行目からの 0.92〜0.90）。直していない。

## 0.94 直近の作業（2026-09-28）: 橋の点検【38】橋の見た目を3通りに切り替える（基本形 / Rodin の模型 / 2D の絵）

盤面側（/Game/Doboroku/）と C++ は変えていない。変状の候補の場所（`BP_GS_BridgeInspection` の `CandPos` など）は変えていない。

### 切り替え方
- レベル `Lvl_BridgeInspection` のアクター `BI_BridgeLook`（`BP_BI_BridgeLook`）の `Look`（列挙型 `E_BI_BridgeLook`）を選ぶ: `基本形` / `Rodinの模型` / `2Dの絵`。いまは `基本形`。
- 仕組み: 自分の部品（`RodinModel` / `RefBoard`）の表示を、コンストラクションスクリプト（エディタで値を変えたとき）と BeginPlay の両方で切り替える。BeginPlay では、タグ `BIBaseBridge` の付いたアクター（基本形の橋の45部材: 床版・桁・鋼桁・橋脚・胸壁・支承・高欄・橋台）を `Look ≠ 基本形` のとき `SetActorHiddenInGame(true)` にする。当たり判定は `SetActorEnableCollision(false)`。
- 基本形の部材は消していない。候補の場所は今までどおり基本形の部材から決めたもの。
- 基本形はゲーム中だけ隠れる（エディタのビューポートでは、選んだ見た目と基本形が重なって見える）。
- BeginPlay でも部品の表示を決めているのは、Python などで `Look` を変えるとコンストラクションスクリプトが走らず、部品の表示が古いまま PIE に持ち込まれたため（実際に起きた）。

### 作ったもの（`/Game/MiniGames/BridgeInspection/` の下）
| 種類 | アセット | 内容 |
|---|---|---|
| Meshes | `SM_BI_RodinBridge`, `T_BI_RodinBridge_Diffuse` | `SourceArt/BridgeInspection/3Dmodel/base.fbx` から取り込み（依頼文の `Model/` ではなく実在する `3Dmodel/` を使った）。Nanite オフ、マテリアル1枠 |
| Textures | `T_BI_RefBridgeSide` | `Ref_BridgeSide.png`（1900×828、透明あり）。UI グループ、ストリーミングなし |
| Materials | `M_BI_Model` / `MI_BI_Model` | Unlit・両面。`BaseTex` の色を `lerp(輝度, 色, Saturation) × Tint × Brightness` で出す |
| | `M_BI_RefImage` / `MI_BI_RefImage` | Unlit・半透明・両面。色 = `BaseTex`×`Brightness`、不透明度 = テクスチャのアルファ |
| Blueprints | `E_BI_BridgeLook`, `BP_BI_BridgeLook` | 上の切り替え。部品: `Root`（ルート）→ `RodinModel`, `RefBoard` |
| レベル | `Lvl_BridgeInspection` | `BI_BridgeLook` を原点に配置。基本形45部材にタグ `BIBaseBridge` |

ツール: `Tools/BridgeInspection/bridge_look.py`（列挙型・マテリアル・色の設定 `set_model_look`・模型の正面の光線調べ `raycast_front`）、`align_model.py`（模型の輪郭を基本形に合わせる。ホストの Python）、`look_compare.py`（部材ごとのずれと候補の判定、比較図 `overlay()`。ホストの Python）。

### 置き方
- Rodin の模型: 位置 (0, 136.36, −60)、大きさ (34.29, 5, 34.19)、回転なし。正面から見た輪郭が基本形といちばんよく重なる値を `align_model.py` で探した（重なり IoU 0.840。縦横同じ倍率なら 34.15 で 0.839）。奥行き方向の倍率5は、模型の手前の面を Y=240 にそろえるため（変状の板は Y 255 以上なので、模型より手前に出る）。
- 2D の絵: 板 `/Engine/BasicShapes/Plane`、位置 (0, 240, 772)、回転 Roll 90、大きさ (64.33, 28.04, 1)（依頼の 6433×2804cm）。変状の板より奥。

### 模型の色（調整した値）
- `MI_BI_Model`: **Saturation 0.30、Tint (0.99, 1.02, 1.01)、Brightness 1.34**。
- 合わせ方: PIE の同じ場面で、2D の絵と模型のコンクリート4か所（左右の橋脚の柱、左右の桁の側面）の画面の色を測って比べた。
  - 参考の絵: 平均 (165, 165, 164)。
  - 模型（調整前）: (148, 144, 143)。暗く、少し黄〜赤み。
  - 模型（調整後）: (164, 165, 163)。
- 調整は PIE 中に `create_dynamic_material_instance` で作った動的インスタンスで行い、決めた値を MI に書いた。
- 彩度を下げたので、鋼桁の青も少し灰色寄りになる（参考の絵の鋼桁より少しくすむ）。

### スクリーンショット（`Saved/VibeUE/Captures/`、1280×720 の浮き窓 PIE、4人とも CPU、同じ場面で時間を止めて表示だけ切り替え）
- ① 基本形 `capture-game-20260928-000814.png`
- ② Rodin の模型 `capture-game-20260928-000801.png`
- ③ 2D の絵 `capture-game-20260928-000820.png`
- 時間は 0.0001 倍で止めたが完全には止まらないので、虫めがねが1〜3px 動いている。
- 比較図: `Saved/bridge_look_compare.png`
  - 模型の正面の奥行きを灰色で描いた（手前ほど明るい）。
  - 赤は基本形の部材、緑と黄は変状の候補104か所（黄は模型の部材から出るもの）。
  - 左半分の拡大は `bridge_look_compare_left.png`。

### 部材ごとの画面でのずれ（模型 − 基本形、1920×1080 の画面の px。＋は右・下）
- 測り方: 光線の結果（`raycast_front`、1px ごと）で、基本形の辺の近くにある模型の輪郭か奥行きの段差（12cm 以上）を探した。部材の30/50/70%の3本の線で測り、中央値を取った。
- 「なし」は、模型のその位置に境目が無いもの（隣の部材と一続きの面になっている）。

| 部材 | 左 | 右 | 上 | 下 |
|---|---|---|---|---|
| 床版 | +2 | −2 | −2 | なし |
| 鋼桁 | なし | なし | なし | **−14**（模型の鋼桁の下端が14px高い） |
| コンクリート桁（左右とも） | なし | なし | なし | +2 |
| 橋脚の柱 左 / 右 | **+28 / −28** | **+28 / −28** | なし | （地面） |
| 橋脚の梁 左 / 右 | **+40 / −18** | **+18 / −40** | なし | なし |
| 胸壁 左 / 右 | +10 / なし | なし / −10 | （床版） | なし |
| 橋台の下の部分 左 / 右（外側の辺, Z 175/350/525） | −22,−18,−16 / +22,+18,+16 | 内側の辺: 0,−2,−10 / 0,+2,+10 | 沓座の面 +20（内側の端だけ。外側は胸壁と一続き） | |
| 支承(橋台) 左 / 右 | なし / +22 | −22 / なし | +29 | +16 |
| 支承(橋脚・コンクリート桁) 左 / 右 | +30 / なし | なし / −30 | +2 | +14 |
| 支承(橋脚・鋼桁) 左 / 右 | なし / −10 | +10 / なし | なし | なし |
| 高欄の上の横棒 | なし | なし | +2 | 0 |

- まとめ:
  - 床版・コンクリート桁・高欄は ±2px で重なる。
  - 両方の橋脚は、柱の幅は同じまま、28px（約97cm）橋の中央寄りにずれている。
  - 橋脚の梁は模型の方が 58px 細い。模型には幅の広い梁が無い。
  - 鋼桁の下端は14px 高い。
  - 橋台は外側の辺が 16〜22px 外に出て、斜めの面が胸壁の上まで続く一体の形。
  - 支承は、くびれた細い形になっている。

### 変状の候補の場所が模型の部材から出ているか（104か所。直していない）
- 候補の中心が模型の外（空）に出ているものは **0か所**。
- 変状の円（半径の85%の8点と中心）の一部が模型の外に出るか、50cm 以上の段差にかかるものが **29か所**:
  - 鋼桁の下の段 #90〜#102（13か所）: 円の下の1〜3/8が、模型の鋼桁の下の空に出る（鋼桁の下端が14px 高いため）。
  - 橋脚の柱の外側の列 #29, #32（左）、#68, #71（右）: 円の3/8が柱の外（空）。柱が中央寄りにずれているため。
  - 支承 #35, #36（左）、#72, #73（右）: 円の3/8が、くびれた支承の外。
  - 橋台の上の段の内側 #12（左）、#46（右）: 円の3/8が、橋台の上の欠き込み（空）に出る。
  - 橋台の内側の列 #16, #20（左）、#50, #54（右）: 橋台の内側の角の面取り（奥行き75〜88cmの段差）にかかる。#16, #50 は1/8が外にも出る。
  - 胸壁の上の列 #25（左）、#62（右）: 円の上が床版の端の高い部分（奥行き195cmの段差）と空にかかる。別の部材の上に出るのはこの2か所だけ。
- 同じ部材の凹凸（13〜25cm）にかかるだけの候補は、問題なしとした。
  - 鋼桁の上の段 #74〜#88: パネルの枠。
  - 橋台の #10, #11, #47, #48: 橋台の段。

### 確認したこと
- `BP_BI_BridgeLook` は `BS_UP_TO_DATE` でコンパイルできた（エラー・警告なし）。
- `M_BI_Model` / `M_BI_RefImage` は PIE で正しく描画された。
- `Look` を3通りに変えてレベルから PIE を始め、表示を確認した。
  - `基本形`: 模型と絵が非表示、基本形の45部材が表示。
  - `Rodinの模型`: 模型だけが表示、基本形の45部材が非表示。
  - `2Dの絵`: 絵の板だけが表示、基本形の45部材が非表示。
  - 確認後、`基本形` に戻して保存した。
- 3枚のスクリーンショットは同じ場面にするため、1回の PIE の中で表示を Python で切り替えて撮った（`SetActorHiddenInGame`・`SetVisibility`）。

### 途中でつまずいたこと
- 新しい Actor BP に `BlueprintService.add_component` で部品を足した。
  - 最初の部品（模型）が DefaultSceneRoot と置き換わってルートになった。
  - 2つ目（板）はその子になり、大きさが掛け算された（板が 2206 倍）。
  - レベルに置いたアクターには、ルートだった模型の位置 (0,0,0) と大きさ (34.29,5,34.19) がアクターの値として残った。
  - 直し方:
    1. `SceneComponent` の `Root` を足して `set_root_component("Root")` にした。
    2. 板を `reparent_component` で `Root` の下に移した。
    3. 置いたアクターの大きさを1に戻した。

### 未確認
- 詳細パネルで `Look` を変えたときに、エディタのビューポートの表示がすぐ切り替わるか（コンストラクションスクリプト）は、手で操作して見ていない。
- 3つの見た目でゲームを最後まで通していない（依頼どおり）。
- 1920×1080 の画面では見ていない（撮影は 1280×720）。ずれの px は計算値（3.45cm/px）。
- 模型の材質の違い（鋼桁の青・支承の暗い色）が参考の絵とどれだけ合っているかは、コンクリートしか合わせていない。
- 2D の絵の板の色の明るさ（`Brightness` 1）は調整していない。画面で見た明るさが元の絵とどれだけ違うかは測っていない。
- 模型の手前の面を Y=240 にするため奥行きを5倍にしたので、模型の奥行きは実際より浅い。真正面の固定カメラなので見た目には出ないはず。斜めから見る場面は確認していない。
- エディタのビューポートでは3つの見た目が重なって見える（ゲーム中だけ切り替わる）。

## 0.93 直近の作業（2026-09-27 深夜）: 3つ目のミニゲーム「橋の点検」第1段階（仮の見た目で最初から最後まで通す）

仕様書: `SourceArt/BridgeInspection/BridgeInspection_Spec.md`（第2版）。今回は「第1段階」だけ。盤面側（/Game/Doboroku/）と C++ は変えていない。下水道管とレースのアセットも変えていない（下水道管のものを複製して作り、共通部品 `WBP_PlayerPlate`・`T_HUD_TimeRemain`・効果音だけ直接参照）。7つの BP はすべて `BS_UP_TO_DATE` で保存した。

### 作ったもの（すべて `/Game/MiniGames/BridgeInspection/` の下）

| 場所 | アセット | 中身 |
|---|---|---|
| Maps | `Lvl_BridgeInspection` | 橋（エンジンの基本形状の Cube と、橋台だけ GeometryScript の台形）、傷み用の板20枚（`BI_Defect00..19`、タグ `BIDefect`）、固定の正投影カメラ `BI_Camera`、露出固定の `BI_PostProcess`。ワールド設定の GameMode は `BP_GM_BridgeInspection` |
| Blueprints | `BP_GS_BridgeInspection` | 下水道管の GS を複製して作り直し。傷みの配置（`LayoutDefects`/`PlaceDefects`）、判定（`TryInspect`/`HitDefect`）、CPU（`CPUChoose`/`CPUStep`）、虫めがねの移動と停止（`UpdatePlayers`） |
| | `BP_GM_BridgeInspection` | 流れ（説明→カウントダウン→60秒→「おわり！」→1.5秒→結果→盤面）。下水道管の GM と同じ作り（1フレーム目に準備、`MinigameFinalOrder`、`ReturnDelay`、`OpenLevel /Game/Maps/Doboroku_Main`） |
| | `BP_BridgeInspectionPC` | 入力（`IA_BI_Move` → `MagInput`、`IA_BI_Inspect` → 説明中なら `CloseIntro`、ゲーム中なら `TryInspect`）、固定カメラを見る |
| Input | `IA_BI_Move`（Axis2D）、`IA_BI_Inspect`、`IMC_BridgeInspect` | 左スティック・WASD・矢印キー／A・スペース |
| Materials | `M_BI_Flat` と `MI_BI_*`（橋・地面・川・空の色）、`M_BI_Defect` と `MI_BI_Defect_0..3` | どれも Unlit。傷みの絵は Custom HLSL で描く仮の絵 |
| Meshes | `SM_BI_AbutmentL/R` | 橋台の台形 |
| UI | `WBP_BridgeInspectIntro` / `WBP_BridgeInspectCountdown` / `WBP_BridgeInspectResult` | 下水道管のものを複製。説明は文字だけの仮の画面（下水道管の説明の絵は隠した）、結果の豆知識は仕様書 5.3 の文（ルビつき） |
| | `WBP_BridgeInspectHUD`、`T_BI_Ring` | プレート4枚・残り時間・傷みの一覧・虫めがね4つ（輪＋持ち手、止まっている間は灰色と「×」と秒数）・見つけた印20個・得点の文字4つ・「おわり！」 |

スクリプト: `Tools/BridgeInspection/`（`bi_util.py` 共通、`gb.py` は build_graph を書きやすくする道具、`build_level.py` レベルと候補、`gs_graphs.py` / `pc_graphs.py` / `gm_graphs.py` / `hud_build.py`（部品）/ `hud_graph.py`（HUD の処理））。

### 仕様書 6 の確認の結果

- コンパイル: 7つとも `BS_UP_TO_DATE`。
- 全員 CPU の通し1回: 20個すべてが見つかった時点（ゲーム開始から約20秒）で終わり、1.5秒後に結果、`ReturnDelay` 後に `Doboroku_Main` へ戻った。空振りの停止は1回（3秒で戻った）。`LogScript` のエラーなし。
  - 開き方: `Lvl_BridgeInspection` を直接開いて PIE（人間は1人になる）→ `DoborokuDebugLibrary.set_property_by_name(gs,"HumanPlayerCount","0")` → 説明画面のボタン本来の処理 `BndEvt__WBP_BridgeInspectIntro_Btn_Start_K2Node_ComponentBoundEvent_0_…` を呼んで閉じた。
- 部材の画面での大きさ（px、仕様書 2.2 の表 → 作ったもの）: 鋼桁の側面 680×150 → 678×148、左右の桁 440×115 → 438×113、橋台の下の部分 230×200 → 206×203、胸壁 110×200 → 113×200、橋脚の柱 185×145 → 186×145、橋脚の梁 215×60 → 214×58、床版の側面 1740×35 → 1739×35、支承（コンクリートの桁の下）80×50 → 81×52、支承（鋼桁の下）75×17 → 72×17。
- 候補の数: コンクリート 70、鋼 34（合計104）。
- 選び直し: 0回（ログ `[BridgeInspection] layout attempts=1 ok=true defects=20 candidates=104`）。
- スクリーンショット（`Saved/VibeUE/Captures/`）: 説明 `capture-game-20260927-234342.png`、ゲーム中（4人とも人間にして、1P が鉄筋露出を見つけた表示と、2P が空振りで止まった虫めがね）`capture-game-20260927-234626.png`、結果 `capture-game-20260927-234646.png`。ゲーム中と結果は強制的に表示した（仕様書で可）。

### 決めたこと（仕様書に書いていない所）

- カメラは正投影（幅 6624cm で 1px ≒ 3.45cm）。画面の px と世界の座標は `X = (x−960)×3.45`、`Z = 759 − (y−540)×3.45`。
- 仮の見た目のマテリアルはすべて Unlit（このレベルは露出を固定しても Lit だと色が変わりやすいため）。
- 傷みは、レベルに置いた20枚の板を毎回動かして使う（出し入れしない）。
- 説明画面は、ボタンでも A／スペースでも閉じる（下水道管と同じ）。
- 得点の文字は、1人につき最後に見つけた1つだけを出す。
- 20個すべてが見つかったら、60秒を待たずに終わる（下水道管と同じ）。その時点で残り時間も止める。
- レベルを直接開いたときの人間の人数は1人（下水道管は2人）。
- CPU の最初の考える時間も 1.2〜2.5秒のランダム。点数がいちばん高い傷みが複数あるときはランダムに1つ。

### 未確認

- 本物のキーボード・パッドで説明画面を閉じること、虫めがねを動かして調べること。通しでは `InputService.inject_key`（パッド A・スペース）では説明画面が閉じなかった。PC の `Add Mapping Context` の `IMC_BridgeInspect` 指定を入れ直して保存したが、そのあと動かしていない。
- 人間が2〜4人いるとき（コントローラーごとのプレイヤーの割り当て、`EnsureLocalPlayer`）。
- 盤面のミニゲームマスから入ること（`PickMinigameLevel` にはまだ入れていない）と、盤面に戻ったあとの報酬。
- 全員 CPU だと20個が約20秒で見つかり、60秒の半分も使わずに終わった。難しさの調整は第2段階以降。
- 画面が全体に白っぽく、薄く見える（仮の見た目。PIE での露出・フォグは調整していない）。

---

## 0.92 直近の作業（2026-09-27 夜）: レース・下水道管【26】〜【32】

盤面側（/Game/Doboroku/）と C++ は変えていない。変えた Blueprint はすべて `BS_UP_TO_DATE` で保存した。
（途中でエディタのメインウィンドウが最小化され、PIE のワールドが止まっていた。元に戻してもらってから続きをした。）

### 【26】重機選択画面に次のコースを出す（`WBP_Draft`）
- `Img_DraftCourse`：x338 y70、328×120。上中央アンカー（ほかの部品と同じく 16:9 の画面に合わせる）。
- `Txt_DraftCourseNo`：x451 y105、48×54。
  - レースの HUD の `Img_Course`（615,24）と `Txt_CourseNo`（728,59）の位置関係（+113, +35）と同じにした。
  - フォント・色・中央ぞろえ・影は `WBP_RaceCommonHUD.Txt_CourseNo` からコピーした。
- 新しい変数 `CourseTextures` に `T_Race_Course_Asphalt/Mud/Snow/Gravel` を、`SurfIdx` の順（相性のバッジと同じ順）で入れた。
- `UpdateTopUI` の最後で、`CourseTextures[SurfIdx]` を貼り、数字を `GS.Round + 1` にする。
  - `NextRound` は Set Round → StartRound → StartDraft の順なので、ドラフト中の `Round` は、これから走るレースの番号になっている。
- スクリーンショット：`Saved/race_course/shot26_draft_course.png`（4人とも人間、1コースめ・アスファルト）。PIE の窓が 4:3 なので左右が切れている。

### 【27】1人あたりの選ぶ時間
- `BP_GS_Race.StartTurn` の `Set PickTimeRemaining` を **4.0 → 7.0** にした。依頼では「5秒から」だったが、実際の値は 4.0 だった。PIE で 7.0 から始まることを確かめた。
- CPU と時間切れの自動選択（`AutoPickForCurrent` / `BestFreeMachine`）は変えていない。

### 【28】重機の速さ 1.5 倍
- (a) CDO の値を変えた。
  - 子の Blueprint の、親から受け継いだ値は `set_variable_default_value` では変えられなかった（False）。
  - そのため、`DoborokuDebugLibrary.set_property_by_name` で CDO に書き、コンパイルして保存した。コンパイル後も値が残ることを確かめた。

    | 重機 | 最高速度 `MaxSpeed` | 加速 `Acceleration` | 曲がる速さ `TurnRateDegPerSec` |
    |---|---|---|---|
    | `BP_VehicleBase` | 1600 → 2400 | 1000 → 1500 | 70 → 105 |
    | `BP_DumpTruck` | 1600 → 2400 | 1000 → 1500 | 70 → 105 |
    | `BP_RoadRoller` | 1600 → 2400 | 850 → 1275 | 70 → 105 |
    | `BP_Bulldozer` | 1600 → 2400 | 700 → 1050 | 70 → 105 |
    | `BP_WheelLoader` | 1600 → 2400 | 1300 → 1950 | 70 → 105 |

  - 路面ごとの速度倍率（`SpeedMul_*`）と減速（`Deceleration` 1800）は変えていない。
  - レベルに置いた重機は無い（重機は `SpawnVehicleForPlayer` で出す）。`BP_GM_RaceTest` も、これらの値を上書きしていない。
- (b) 制限時間
  - コースごとに決められるようにした。`BP_GS_Race` に `RaceTimeSurfaces`（Asphalt, Mud, Snow, Gravel）と `RaceTimeLimits` を追加し、`BeginRaceTimer` が `FieldSurface` に合う値を使う（見つからないときは元の `RaceTimeLimit` 35）。
  - **制限時間が減り始めるのはカウントダウンの後。** `BP_GM_RaceTest` の Tick は `HandleCountdownTick` → `Branch(IsValid(CountdownWidget))` の else（カウントダウンの部品が無くなってから）で `TickRace` を呼ぶ。実測でも、時間が減り始めてから 0.19〜0.25 秒で CPU が動き出す。**3.2 秒は足していない。**（前に書いた「カウントダウンの前から減る」は誤り。CLAUDE.md の罠も直した。）
  - 値＝(d) の実測で、コースごとに「いちばん遅かったゴールの時間 × 1.3」（小数1けた）。

    | コース | 前 | 今 | いちばん遅いゴール |
    |---|---|---|---|
    | アスファルト | 35 | **15.3** | 11.76 秒（ロードローラー） |
    | 泥 | 35 | **22.3** | 17.18 秒（ブルドーザー） |
    | 雪 | 35 | **17.5** | 13.45 秒（ロードローラー） |
    | 砂利 | 35 | **24.4** | 18.76 秒（ダンプ） |

    - PIE で、アスファルトのレースが 15.3 秒から始まることを確かめた。
    - (d) は、アスファルト 7 回・泥 5 回・雪 3 回・砂利 3 回を走らせた。「4台×3回」より多いコースは、全部の中でいちばん遅い値を使った。
  - いちばん遅い組み合わせ（路面の倍率がいちばん低い重機）の、計算値と実測値の比（計算＝最高速まで加速して【29】のいちばん短い道を走る。カウントダウンは入れない）

    | コース | 重機（倍率） | 計算 | その重機の実測でいちばん遅い | 比 | コース全体でいちばん遅い | 比 |
    |---|---|---|---|---|---|---|
    | アスファルト | ブルドーザー（0.76） | 7.23 | 10.08 | 1.39 | 11.76 | 1.63 |
    | 雪 | ロードローラー（0.78） | 6.93 | 13.45 | 1.94 | 13.45 | 1.94 |
    | 泥 | ダンプ（0.72） | 9.05 | 13.11 | 1.45 | 17.18 | 1.90 |
    | 砂利 | ホイールローダー（0.82） | 7.94 | 17.81 | 2.24 | 18.76 | 2.36 |

    - 泥のダンプは、ゴールできたのが 5 回中 2 回だけ（残りは下の「ゴールできなかった重機」）。
- (c) カメラ
  - `SpringArm` は、アームの長さ 1200、カメラの遅れ（位置・回転とも）無し、壁の当たり判定（`bDoCollisionTest`）有り。
  - PIE のアスファルトのレースで、速さが 1000 を超えている間（最高 2213）、カメラとアームの根元の距離を毎フレーム測った。1031 回とも 1200 で変わらなかった。
- (d) 全員 CPU の走行テスト
  - `Tools/Test/race_cpu_check.py`（毎フレーム記録）と `Tools/Test/race_cpu_summary.py`（集計）。結果は `Saved/race_course/cpu_check_old_1..4.json`（前の速さ）、`cpu_check_new_1..6.json`（1.5 倍）。
  - 「ゴールできなかった」＝ゴールの線の手前（x < 11400）で終わった重機。3台目がゴールしてから 5 秒（`GraceSeconds`）で打ち切られた重機も `FinishOrder` に入るので、位置で見分けている。
  - 「止まった」＝ 3 秒以上動かなかった。「ぶつかった」＝障害物の箱と重なり始めた回数。

    | コース | 速さ | レース | 台 | ゴールできなかった | 止まった | ぶつかった |
    |---|---|---|---|---|---|---|
    | アスファルト | 前 | 3 | 12 | 1（ブルドーザー） | 0 | 0 |
    | | 1.5倍 | 7 | 28 | 1（ロードローラー） | 0 | 0 |
    | 雪 | 前 | 3 | 12 | 0 | 0 | 10 |
    | | 1.5倍 | 3 | 12 | 0 | 0 | 12 |
    | 泥 | 前 | 3 | 12 | 5（うち4台は下の「全員止まった」） | 7 | 0 |
    | | 1.5倍 | 5 | 20 | 7（うち4台は下の「全員止まった」） | 4 | 3 |
    | 砂利 | 前 | 3 | 12 | 2（ロードローラー2回） | 0 | 2 |
    | | 1.5倍 | 3 | 12 | 0 | 0 | 0 |

  - 1.5 倍でゴールできなかった重機（数字は最後に届いた x）
    - アスファルト：ロードローラー 11187（new_2）
    - 泥：ダンプ 8095（new_1、`Obstacle_Mud_02` に3回ぶつかった）、ロードローラー 6882（new_5）、ダンプ 10977（new_6）、全員止まったレースの4台（new_4）
  - **泥で、4台全員がスタートの少し先（x 900〜1400）で止まり、そのまま時間切れになるレースがあった。** 前の速さ（old_3）でも 1.5 倍（new_4）でも1回ずつ。
    - 前は、テスト側がドラフト中にコースを書き換えたせいだと考えて集計から外していたが、new_4 はそうしていないレースでも起きたので、ふつうのレースとして数えた。
    - 原因は調べていない（依頼で、調べなくてよいとされた範囲）。近くには、泥の AvoidHint（x 1500〜2050、道の幅いっぱいの箱）がある。
  - 判断：アスファルト・砂利は前よりよく、雪は同じくらい。泥は、全員止まったレースを除くと「ゴールできなかった」が 1/8 台 → 3/16 台、ぶつかったが 0 → 3（1台・1レース）で、少し悪い。ただし、ゴールできなかった3台はどれも泥の倍率が低い重機が、3台目のゴールから 5 秒で打ち切られたもの（途中で止まったのではない）で、差は1台分。回数が少なくはっきりしないため、**CPU の値と AvoidHint は変えていない。** 直すかどうかは相談したい。
  - 注意：テストでは `FieldOrder` を書き換えている。泥を2回続けた new_6 では、3 レースのあとに `FieldSurface` が None の4レース目が始まった（テストのせいと思われる。集計には入れていない）。

### 【29】S字の不公平（いちばん短い道）
- `Tools/Race/s_shortest.py`（新規、ホスト側の numpy）
  - 車の向きを含めた探索（Hybrid A*）で、4つのスタート（x=200、y=−900 / −300 / +300 / +900、前向き）からゴールの線（x=11800）までの、いちばん短い道のりを求める。
  - 入れた条件
    - 重機の幅：いちばん広い 402 の半分 201 だけ、壁を内側へ寄せ、岩の当たり判定の箱を広げる。壁は中心線からの垂直の距離で扱う。
    - 曲がれる最小の半径：【28】のあとの 2400 ÷ 105°/秒 ＝ 1309（速さと曲がる速さが両方 1.5 倍なので、前と同じ）。
    - 前にしか進まない。
  - 岩の位置は、エディタから書き出した `Saved/race_course/s_obstacles_now.json`。
- 今の配置の長さ（ステップ 120）
  - 泥：14640 / 14520 / 14640 / 14760
  - 砂利：同じ（岩はどちらのコースも、コースの中での位置が同じ）
  - **差は 1.65% で、すでに 3% 以内。障害物と AvoidHint は動かしていない。**
- 確かめとして、障害物が無いときは 12360（y=−900）/ 11880（y=+900）で、中心線の長さ 13195 より短い、もっともらしい値になった。
- 状態のまとめ方を細かくして（位置 30、向き 2.5°）計算し直すと、泥は 14520 / 14520 / 14520 / 14760 で、差は同じ 1.65% だった。
  - ステップを 60 にすると、どのスタートからも「行けない」になった。細かい1歩では向きの変わり方が小さすぎ、状態のまとめ方と合わなくなるためと思われる。この結果は使っていない。

### 【30】下水道管の制限時間
- `BP_GS_PipeCleaner` の既定値を変えた。
  - `RemainingTime` 60 → 40
  - `WaveStartRemaining` 30 → 10（波は、残り時間が減り始めてから 30 秒後）
  - `WaveWarnLead` は 3 のまま（予告は残り 13 秒）
- `RemainingTime` を書いているのは、このゲームステートだけ（減らす処理と 0 に戻す処理）。汚れの数と配置は変えていない。

### 【31】下水道管の操作とカメラ（`BP_CleanerRobot`）
- 前の作り：スティックの（上, 右）を `CameraWorldYaw` で回した向きに進み、ロボットはその向きへ `TurnInterpSpeed`（10）で向きを変えていた。カメラがロボットの向きを追うと、横に倒し続けると回り続け、下に倒すと向きが定まらなかった。
- **操作を変えた（人間だけ）。** 入力アクション（`IA_Move_Forward` → `MoveForward`、`IA_Move_Right` → `MoveRight`）とキーの割り当ては変えていない。Tick の中の分かれ道を変えた。
  - 移動の Branch（`D1CC801B`）の then の先に `Branch(bIsCPU)` を入れた。
    - CPU（then）：前のまま（`AddMovementInput` → 進む向きへ `SetActorRotation`）。CPU は今も前の作りで動く。
    - 人間（else）：
      - `AddMovementInput(GetActorForwardVector, Scale = MoveForward)`：上下＝前進・後退（後ろへ下がるときも、向きは変わらない）。
      - `K2_SetActorRotation(Yaw = 今の Yaw + MoveRight × HumanTurnRateDeg × DeltaSeconds)`：左右＝その場で回る。
  - **回る速さ `HumanTurnRateDeg` = 270°/秒**（新しい変数）。前の作りは `RInterpTo`（速さ 10）で、90° 向きを変えるのにおよそ 0.3 秒（平均 300°/秒くらい）だったので、それに近い決まった値にした。
  - PIE で確かめた：右に倒した状態のロボットは、位置が変わらずに 0.5 秒で約 136° 回った（270°/秒）。上に倒したロボットは向いている方へ、下に倒したロボットは向きを変えずに後ろへ動いた。
- カメラ：回転の目標を、今いる管の向き（`CurrentPipeYaw`）から、ロボット自身の向き（`K2_GetActorRotation` の Yaw）に変えた。遅れは今までの `RInterpTo`、`CameraYawSpeed` 4.0 → 2.5。レベルに置いた4体も、この値を使っている。
- SpringArm の当たり判定は元から有効（`bDoCollisionTest` = True、ProbeSize 60、`ECC_Camera`）。
- スクリーンショット（【32】と同じ1枚）：`Saved/race_course/shot31_32_pipe.png`。4人とも人間で、4台を 30° / 120° / 210° / 300° に向けた。どの画面もカメラがロボットの後ろから、そのロボットの向きを見ている。

### 【32】下水道管の上の2つの札（`WBP_PipeCleanerCommonHUD`）
- 位置を変えた（上中央アンカー、1920×1080 での値）。
  - `Img_DirtRemain`：x612 y24、339×120
  - `SB_DirtRemain`（中に `Txt_DirtRemain`）：x775 y54、76×55
  - `Img_Time`：x967 y24、339×120
  - `Txt_TimeRemain`：x1130 y54、76×55
- **仕様書 03 と 07 に書かれた、この4つの位置は、上の値に置き換わった。**
- スクリーンショット：上の【31】と同じ1枚。PIE の窓が 4:3 なので、札と 1P / 2P の札の間が狭く見える。

### 変えたアセット
- `/Game/UI/WBP_Draft`
- `/Game/Blueprints/BP_GS_Race`（StartTurn、BeginRaceTimer、変数 `RaceTimeSurfaces`・`RaceTimeLimits`）
- `/Game/Blueprints/BP_VehicleBase`・`BP_DumpTruck`・`BP_RoadRoller`・`BP_Bulldozer`・`BP_WheelLoader`（CDO の値）
- `/Game/MiniGames/PipeCleaner/Blueprints/BP_GS_PipeCleaner`
- `/Game/MiniGames/PipeCleaner/Blueprints/BP_CleanerRobot`（Tick の人間の操作、変数 `HumanTurnRateDeg`、`CameraYawSpeed`）
- `/Game/MiniGames/PipeCleaner/UI/WBP_PipeCleanerCommonHUD`
- `Tools/Race/s_shortest.py`、`Tools/Test/race_cpu_check.py`、`Tools/Test/race_cpu_summary.py`（新規）

### 未確認
1. 泥で CPU が全員スタートの少し先で止まるレースの原因（前の速さでも起きる。調べていない）。
2. 泥の「ゴールできなかった」「ぶつかった」が少し増えたことへの対応（CPU の値と AvoidHint は変えていない）。
3. 新しい制限時間で、人間が遊んだときに短すぎないか（全員 CPU の実測だけで決めた）。
4. 【31】の新しい操作を、実際のコントローラーで動かしたときの感じ（変数に値を入れて確かめただけ）。後ろに下がる操作と、回る速さ 270°/秒が遊びやすいか。
5. 【26】【32】を 16:9 の画面で見たときの見た目（PIE の窓が 4:3 だった）。
6. 【29】の計算で使った車の動き（速さ一定で前にしか進まない、など）と、実際の CPU の走り方が合っているか。

## 0.91 直近の作業（2026-09-27 夜）: 【25】下水道管の波に Niagara の水しぶきを付けてみた → 描画されないので戻した

**結果：取り付けを外して元の状態に戻した。** 変更は何も残っていない。盤面側と C++ は触っていない。

### したこと
1. `/Game/_SplineVFX/NS/NS_Spline_WaterSplash` を `/Game/MiniGames/PipeCleaner/FX/NS_PipeWaveSplash` にコピーした（元は変えていない）。
   - 中身：エミッター6つ（Splash / Steam / Spark / Spark002 は GPU、Decal / Decal_DOT は CPU）。
   - 外から変えられる値は、パックの `BP_SplineVFX_WaterSplash` がタイムラインで 0 → 1 にしている User パラメータ `Progress` だけだった。
   - スプラインは、同じアクターの SplineComponent を読む作り。
2. `BP_PipeWave` に次を付けた。
   - `SplashLine`（SplineComponent）：BeginPlay でローカル (−400, ±1200, 30) の2点にした。管の幅いっぱいで、盛り上がりの先頭（波は −X へ進む）。
   - `Splash`（NiagaraComponent、自動で開始しない）
   - Tick：`WavePhase == 2` の間は Activate して `Progress = 1`、それ以外は Deactivate。
   - コンパイルは `BS_UP_TO_DATE`。
3. 人間4人の下水道管の PIE で確かめた。
   - 波を2回通した（`WavePhase` を 2 に書き換え、時間を 0.25 倍にした）。
   - コンポーネントは Active、アセットも設定済み。スプラインの2点はワールドの (波の先頭の x, ±1200, 30) に正しくあった。
   - それでも、しぶきは画面にまったく出なかった：`25_wave_passing_no_splash_4p.png`（1P・3P の上を盛り上がりが通っている途中）。

### 止めた理由
- CLAUDE.md の手順どおり、エンジン標準の `FountainLightweight` を、1P のカメラの 1200 前に10倍の大きさで出して確かめた。
  - 1回目：出してすぐ非アクティブになった（初回のコンパイル待ちと思われる）。
  - 2回目：アクティブのままだったが、画面には何も描かれなかった：`25_fountain_test_not_drawn_4p.png`
- つまり、このプロジェクトの PIE では Niagara の粒そのものが描画されていない。2026-09-23 に盤面で見つかった環境側の問題と同じもので、コピーしたしぶきの設定・位置・スプラインの作りの問題ではない。
- 画面で見えないので、明るさ・大きさ・色（下水の青緑）の調整も確かめられない。依頼の条件（見た目が良くならない場合は止めて戻す）に当たるので、止めた。

### 元に戻したもの
- `BP_PipeWave`：足したノード13個と、コンポーネント `Splash`・`SplashLine` を削除した。
  - ノード数（19）とコンポーネント（Root / Hump / Trail）は元どおり。
  - 元の Tick の終わり（`Set Actor Location`・`Set Actor Hidden In Game`）と BeginPlay の終わりから、外へのつながりは無い。
  - `BS_UP_TO_DATE` で保存した。
- `/Game/MiniGames/PipeCleaner/FX/NS_PipeWaveSplash`：参照が無いことを確かめてから削除した。空の `FX` フォルダは残った。

### 今後の案
- Niagara で波のしぶきを作るなら、まず「PIE で Niagara が描画されない」問題を人がエディタで直す必要がある。
  - Fountain を置いて見え方を確かめる。ビューポートの表示フラグ・Scalability（Effects）・GPU パーティクルの設定・プロジェクト設定の Niagara の項目などを見る。
- それまでは、今のメッシュ（`Hump` / `Trail` ＋ `M_PipeWave`）で、白い泡のマテリアル（しぶきの模様をマテリアルで動かす）を足す方が確実。盤面の豪雨・土ぼこりも、同じ理由でメッシュとマテリアルで作っている。

### 未確認
1. PIE ではなくパッケージしたゲームやスタンドアロンで、Niagara が描画されるかどうか（確かめていない）。
2. Niagara が描画される状態になったときの、このしぶきの見た目（管の幅いっぱいのスプラインで、うまく出るかどうか）。

## 0.90 直近の作業（2026-09-27 夜）: 下水道管【24】仕様書 07 の実装、【23】Niagara の調査

確認はコンパイル（`WBP_PipeCleanerCommonHUD` は `BS_UP_TO_DATE`）と、スクリーンショット2枚だけ。画像は `Saved/MinigameUI_Screens/0927_b5/`。盤面側（/Game/Doboroku/）と C++ は変えていない。

### 【24】「のこり N こ」と「下水がくるぞ！」（`WBP_PipeCleanerCommonHUD`）
- 取り込み：`2_Import/Import_MinigameUITextures_v3.py` だけを実行した（v1・v2 は実行していない）。
  - `/Game/UI/Minigame/T_Pipe_DirtRemain`（678×240）と `T_Pipe_SewageWarning`（1422×616）。大きさは registry と一致した。
- 置いたもの（1920×1080 での値）
  - `Img_DirtRemain`：上中央アンカー、x790 y152、339×120、`T_Pipe_DirtRemain`
  - `SB_DirtRemain`：ScaleBox（ScaleToFit・DownOnly＝大きすぎるときだけ縮める）、x953 y182、76×55
    - 中に `Txt_DirtRemain` を置いた。フォント・色・中央ぞろえ・影は `Txt_TimeRemain` からコピーした。ScaleBox の中では上ぞろえにして、残り時間の数字と同じ高さに出るようにした。
  - `Img_SewageWarning`：アンカー (0.5, 0.5)・Alignment (0.5, 0.5)・位置 (0, 0)、711×308、`T_Pipe_SewageWarning`。最初の不透明度は 0。
  - 古い `Txt_Dirt`（「よごれ N こ」）と `Txt_WaveWarn`（「なみがくるぞ！」）は Collapsed にした。Tick の中の古い処理は残したが、画面には出ない。
- Tick の最後（`Txt_WaveWarn` の不透明度を設定した後）に次を足した。
  - `WavePhase == 1` になった瞬間と、1 でなくなった瞬間（`UpdateWave` が 2＝波が動き出す、にしたとき）のゲーム時間を、`WarnShowT` と `WarnHideT` に記録する。どちらも既定値は −100。
  - 前のフレームの状態は `bWarnPrev` に持つ。
  - 出ている間の大きさ：0〜0.2 秒で 0 → 1.1、0.2〜0.3 秒で 1.1 → 1.0（MapRangeClamped）。不透明度は 1。
  - 消すとき：大きさは 1 のまま、0.3 秒で不透明度 1 → 0。
  - 残りのよごれの数（`RemainingDirtCount`）を数字だけで `Txt_DirtRemain` に入れる。
- 確認
  - 人間4人の下水道管で、開始直後の「のこり 117 こ」（3けた）：`24_pipe_dirt_remain_117_4p.png`。3けたでも白い枠に収まり、縮めずに出ている。
  - `WavePhase` を 1 にして強制表示した「下水がくるぞ！」：`24_pipe_sewage_warning_4p.png`
  - 消える動き：`WavePhase` を 0 に戻したあと、画像の不透明度が 1.0 → 0.0 になったことを、ウィジェットの値を読んで確かめた。
  - 出るときの弾む動き（0 → 1.1 → 1.0）は確かめられなかった。2回目に `WavePhase` を 1 にしたとき、同じフレームで `UpdateWave` が 2 に進めてしまい、ウィジェットが 1 を見なかったため。

### 【23】Niagara で波のエフェクトを作れるかの調査（調べただけ。作っていない）
- **(a) プラグイン**
  - `.uproject` には書かれていないが、エンジンの既定で有効。Water プラグインも Niagara を使っている。
  - エディタで有効なもの：`Niagara`、`NiagaraSimCaching`、`NiagaraInsights`、`NiagaraPreviewContent`、`ChaosNiagara`。
- **(b) プロジェクトの中の Niagara システム**（`/Game` に 15 個。盤面側 `/Game/Doboroku/` には1つも無い）
  - 水に使えそうなもの
    - `/Game/_SplineVFX/NS/NS_Spline_WaterSplash`（水しぶき）
      - スプラインに沿って出すパック用のもので、`BP_SplineVFX_WaterSplash` のタイムラインが `Progress` を 0 → 1 にして初めて出る（CLAUDE.md の既知の注意）。
  - 煙・土ぼこり（濁流の飛沫の代わりに使える可能性はある）
    - `/Game/Downwash_Dust_FX/Niagara/NS_Downwash_Dust`、`NS_Ground_Dust`、`NS_Thruster_SmokeTrail`
  - そのほか（水には向かない）
    - `NS_Spline_ElectricLightning`・`EnergyLoop`・`Fire`・`Frost`・`Holy`・`Magic`・`MiasmaBoil`・`ParticleFollow`・`Wind`
    - `/Game/BluBlu/FreeLowpolyPack/FX/NS_Fire`・`NS_Firefly`
  - 雨に使えるものは無い（盤面の豪雨も、Niagara ではなくメッシュとマテリアルで作っている）。
  - エンジン・Water プラグインのテンプレート
    - システム：`/Niagara/DefaultAssets/Templates/Systems/` の FountainLightweight・DirectionalBurst(Lightweight)・RadialBurst・SimpleExplosion・MinimalLightweight など、`/Water/Effects/Niagara/Shoreline/NiagaraShore_System`（岸の波しぶき）
    - エミッター：`/Niagara/DefaultAssets/Templates/Emitters/` の Fountain・DirectionalBurst・OmnidirectionalBurst・SimpleSpriteBurst・UpwardMeshBurst・BlowingParticles など 42 個、`/Water/Effects/Niagara/Shoreline/NiagaraShore`
- **(c) 今の道具でできること**（関数があるかを調べただけ。実際には試していない）

  | すること | できるか | 手段 |
  |---|---|---|
  | テンプレートから新しいシステムを作る | できない | `NiagaraSystemFactoryNew` を Python から使えるが、テンプレートやエミッターを指定する設定が出ていない（空のシステムしか作れない）。VibeUE の `NiagaraService` の説明では、システム作成・エミッター追加・コンパイルは Epic の `NiagaraToolsets.NiagaraToolset_System` の役目だが、この環境には登録されていない（`vibeue.list_toolset_names()` に無い）。 |
  | 値（出す数・速さ・色・大きさ・寿命）を変える | 条件つきでできる | `NiagaraService.list_rapid_iteration_params` / `set_rapid_iteration_param(_by_stage)`：モジュールの入力が定数（rapid iteration parameter）になっているものだけ。`NiagaraEmitterService.set_color_tint` / `shift_color_hue` / `set_color_curve_keys`：色。システムの User パラメータなら、実行中に `NiagaraComponent.set_variable_float` / `linear_color` / `vec3` などで変えられる。Lightweight（stateless）のテンプレートは、以前このやり方で値が一覧に出なかった（CLAUDE.md の既知の注意）。 |
  | システムをコピーしてミニゲームのフォルダに置く | できる | `EditorAssetLibrary.duplicate_asset`（アセットの種類を問わない一般の複製）。盤面側や他のパックのものも、コピー元として見るだけで使える。 |
  | Blueprint から決まった位置・向きに出して動かす | できる | `build_graph` で `NiagaraFunctionLibrary.SpawnSystemAtLocation` / `SpawnSystemAttached` を呼ぶ。または `BlueprintService.add_component` で `NiagaraComponent` を付けて Asset を設定し、`Activate` / `Deactivate`、`SetWorldLocation` / `SetRelativeLocation`、`SetVariable*` を呼ぶ。 |

  - `NiagaraScratchPadService` は、既存のシステムの中にある自作モジュールのグラフ（Custom HLSL など）を編集するためのもので、システムを作ったり、エミッターを足したりはできない。
- **(d) 今の「水の盛り上がり」（`BP_PipeWave`：`Hump` と `Trail` の2枚のメッシュ ＋ `M_PipeWave`。`WavePhase` と `WaveTimer` で位置を動かし、表示を切り替える）を作り変える案**
  - **案1：人が手でシステムを1つ作り、あとを自動にする（おすすめ）**
    - 人が作るもの：`/Game/MiniGames/PipeCleaner/FX/NS_PipeWaveSplash`
      - Niagara エディタで Fountain と DirectionalBurst のエミッター（ステートフル）から作る。目安 10〜20 分。
      - 波の前に沿って横長の箱からしぶきを上と前へ飛ばす。泡のスプライトを少し残す。
      - 幅・出す数・色は User パラメータ（例 `User.Width`、`User.SpawnRate`、`User.Color`）として外に出しておく。
      - 見た目の判断（大きさ・明るさ・この場所の露出）も人がする。
    - 自動でできること
      - `BP_PipeWave` に `NiagaraComponent` を付け、アセットを設定し、`Hump` の前側に置く。
      - `WavePhase == 2` の間だけ Activate し、それ以外は Deactivate する。
      - 管の幅に合わせて `SetVariableFloat(User.Width)` を設定する。
      - rapid iteration parameter と User パラメータを、Python から調整する。
      - `Hump`（盛り上がり）は残すか、薄くして重ねる。
    - コピー元は、エンジンの `/Niagara/DefaultAssets/Templates/Emitters/Fountain`・`DirectionalBurst`。見た目の参考に `/Water/Effects/Niagara/Shoreline/NiagaraShore_System`。
  - **案2：今あるシステムをコピーして使う（人の作業が少ない代わりに、見た目の保証が弱い）**
    - 自動でできること
      - `NS_Spline_WaterSplash`（水しぶき）または `NiagaraShore_System` を `duplicate_asset` でミニゲームのフォルダへコピーする。
      - `BP_PipeWave` に `NiagaraComponent` で付けて、位置・オン／オフを制御する。
      - 定数と色を `NiagaraService` / `NiagaraEmitterService` で変える。
    - 人が手ですること
      - `NS_Spline_WaterSplash` はスプラインと `Progress` を前提にしているので、スプライン無しで出るように Niagara エディタでエミッターの設定を直す必要がありそう。
      - `NiagaraShore_System` は岸の形に合わせる作りなので、横長の波の前に合うかは見てみないと分からない。
      - どちらも、このプロジェクトでは粒が暗く小さく見えやすい（CLAUDE.md の既知の注意：露出・粒の大きさ・初回のコンパイル待ち）。そのため、明るさと大きさの調整は人が画面を見て行う必要がある。

### 変えたアセット
- 取り込み：`/Game/UI/Minigame/T_Pipe_DirtRemain`、`/Game/UI/Minigame/T_Pipe_SewageWarning`
- `/Game/MiniGames/PipeCleaner/UI/WBP_PipeCleanerCommonHUD`
  - 部品：`Img_DirtRemain`、`SB_DirtRemain`、`Txt_DirtRemain`、`Img_SewageWarning`
  - 変数：`bWarnPrev`、`WarnShowT`、`WarnHideT`
  - Tick に処理を追加。`Txt_Dirt` と `Txt_WaveWarn` は Collapsed

### 未確認
1. 「下水がくるぞ！」が出るときの弾む動き（0 → 1.1 → 1.0、0.3 秒）。消える動きは値で確かめた。
2. 実際のゲームの流れで、波の3秒前に出て、波が動き出す瞬間に消えること（今回は `WavePhase` を手で書き換えた）。
3. 「のこり N こ」が、よごれを取ったときに減ること、波で置き直す間に数が変わらないこと（走らせていない）。
4. 人間1〜3人のときの「のこり N こ」と「下水がくるぞ！」の位置（撮ったのは人間4人だけ）。
5. 【23】(c) で「できる」とした手段は、関数があることを確かめただけで、実際には試していない。

## 0.89 直近の作業（2026-09-27 夜）: 依頼【20】ほかのプレイヤーが選んだ重機も選べるようにする

確認はコンパイル（`BP_GS_Race`・`WBP_Draft` とも `BS_UP_TO_DATE`）と、スクリーンショット1枚だけ。画像は `Saved/MinigameUI_Screens/0927_b4/`。盤面側（/Game/Doboroku/）と C++ は変えていない。**§0.86 の【1】(b)（取られた重機を選べない・暗くする）と §0.87 の【13】（名前プレートを揺らす）は取り消した。**

### (a) 選び方（`BP_GS_Race`）
- `ConfirmPick` から「その重機がまだ取られていないか」の分岐（`TakenByPlayer[CursorIndex] == -1`）と、その else 側の `Set RejectMachine`・`Set RejectTime` を削除した。
  - 今の流れは「ドラフト中か → 自分の番か → `ApplyPick`」だけ。
  - 変数 `RejectMachine`・`RejectTime` も削除した（ほかに参照は無い）。
- `ApplyPick` は元のまま。`PickOfPlayer[プレイヤー] = 重機` と `TakenByPlayer[重機] = プレイヤー` を書く。
  - 同じ重機を何人かが選ぶと、`TakenByPlayer` には最後に選んだ人が入る。
  - 「−1＝空いている」という意味は保たれるので、CPU と時間切れの自動選択（`BestFreeMachine`）は元のまま、空いている重機から選ぶ。
- レースで重機を出す処理（`BP_GM_RaceTest.SpawnVehicleForPlayer`）は `PickOfPlayer` を読んでいるので、同じ重機が何台あっても変更は要らない。

### (b) 見た目（`WBP_Draft.UpdateMachine`）
- 名前プレートを暗くする処理（`Select Color` → `Set Color and Opacity`）を削除した。
- 名前プレートを揺らす処理（`Set Render Translation` と、その計算のノード14個）を削除した。

### (c) 「取った人」の札を全員分出す
- 1台につき4枚：`Img_DraftTaken<i>`（元の1枚）と、新しく追加した `Img_DraftTaken<i>_1`〜`_3`。作成・配置は `Tools/UI/draft_ui.py` の `taken_slots(w, h)`。
- 並べ方
  - 2列×2段。選んだ順に、上段の左 → 上段の右 → 下段の左 → 下段の右。
  - 列の間 8px、段の間 4px。2列の横の中心は重機の中心（258 / 752 / 1202 / 1667）。上段の上端は y=416。
- **札の大きさを 146×56 から 91×35 に小さくした**（同じ縦横比。下段の下端は y=490）。
  - 146×56 のままだと下段の下端が y=532 になる。重機の上端は、ダンプトラックの荷台が約 y=494、ロードローラーの運転席の屋根が約 y=495 なので、約40px 重なった（ホイールローダーとブルドーザーは約 y=532 で、ほぼ接する）。
  - 重機の上端は、レースのカメラの画面に y=470〜520 の線を引いて読んだ。そこから 4px あけて y=490 以内に収まる最大の大きさにした。
  - 146×56 のときの画像：`20_draft_4p_size146x56_overlap.png`。右上に数字などが写っているのは、テストのためにドラフトを途中から始め直した影響。
- `UpdateMachine` の処理
  - 引数に `Taken1`〜`Taken3`（Image）を追加し、4つの呼び出し（EventGraph）にそれぞれの画像をつないだ。
  - 最初に4枚とも不透明度 0 にし、`TakenSlotCount`（新しいメンバ変数）を 0 にする。
  - `GS.PickOrder` を ForEach で回す。そのプレイヤーの `PickOfPlayer` がこの重機なら、`TakenSlotCount` 番目の札に `NameTextures[プレイヤー]` を貼って不透明度 1 にし、`TakenSlotCount` を 1 増やす。
  - 何番目の札かは、Branch を3段つないで選ぶ（0 / 1 / 2 / それ以外）。
  - `PickOrder` はピックの順番なので、札も選んだ順に並ぶ。
- 確認画像：`20_draft_4p_same_machine.png`
  - 人間4人。3人は `ConfirmPick` で、すでに取られたダンプトラックを選んだ。4人目は `PickOfPlayer` を直接書いた（4人目の決定でドラフトが終わり、画面が閉じるため）。
  - ピック順 1P → 4P → 2P → 3P のとおりに並んだ。
  - 名前プレートは暗くなっていない。
  - 下段と荷台のあいだにすき間がある。

### 変えたアセット
- `/Game/Blueprints/BP_GS_Race`（`ConfirmPick`、変数 `RejectMachine`・`RejectTime` を削除）
- `/Game/UI/WBP_Draft`（`UpdateMachine`、`Img_DraftTaken<i>_1`〜`_3` を追加、`Img_DraftTaken<i>` の位置と大きさ、変数 `TakenSlotCount`）
- `Tools/UI/draft_ui.py`（`taken_slots` を追加）

### 未確認
1. 実際のキーボード・パッドの決定ボタンで、取られた重機を選んで確定する流れ（今回は `ConfirmPick` を直接呼んだ）。
2. 同じ重機を何人かが選んだまま始まったレースで、その重機が人数分出て、正しく走ること。
3. 人間の決定と CPU・時間切れの自動選択が混ざったときの札の並び。
4. 旧テキスト表示用の関数 `WBP_Draft.RefreshSlot` は、まだ `TakenByPlayer` を読んでいる。表示（`MainBox`）は Collapsed なので見た目には出ないが、中身は確かめていない。
5. 16:9 以外の画面の比率での、札と重機の位置関係。

## 0.88 直近の作業（2026-09-27 夕方）: 依頼【15】〜【17】（S字の天井・雪の障害物・テスト素材の削除）

確認は、変えた Blueprint のコンパイル（`BS_UP_TO_DATE`）と、下のスクリーンショットだけ。画像は `Saved/MinigameUI_Screens/0927_b3/`。盤面側（/Game/Doboroku/）と C++ は変えていない。

### 【15】S字の天井を灰色にした
- **§0.87 の「S字の天井は直線と同じ見た目で、空が映り込んでいるだけ」という結論は誤りだった。** エディタのビューポートでは直線もS字も同じ暗い紺色に見えたので、そう判断した。PIE では見え方が違った。
- 修正前の見え方（人間1人、スタート直後のレースのカメラ。重機を各コースのスタート位置 (200, 中心−900) に移して撮った）
  - 砂利：天井がほぼ黒い（`15_before_gravel.png`）
  - 泥：天井がほぼ黒い（`15_before_mud.png`）
  - 雪：天井は灰色（`15_before_snow.png`）
- 原因は2つ。
  1. **マテリアルが使われていなかった。** S字の天井は、`BP_RaceCourse` が Nanite のメッシュ `SM_RaceArch_1000` を並べたスプラインメッシュで、`MI_Wall` を使っていた。その親 `/Engine/BasicShapes/BasicShapeMaterial` は「スプラインメッシュで使用」が無効なので、エンジンの既定のマテリアル（暗い市松模様）で描かれていた。
     - PIE で、つやを消した MI（Roughness 1.0）や自発光を強めたものに差し替えても、見た目がまったく変わらなかったことで分かった。
     - 同じ `MI_Wall` でも、壁（Nanite ではない `Cube` のスプラインメッシュ）は正しく描かれていた。
  2. **マテリアルを直しても暗い。** 直線の天井（静的メッシュ `Arch_*`）には明るい床からの照り返しが当たっているが、S字の天井には当たらない。
- したこと
  - `/Game/Materials/M_RaceCeilingMatte`（新規）
    - Base Color = `Color`、Specular 0、Roughness 1、Emissive = `Color × EmissiveBoost`
    - 「スプラインメッシュで使用」と「Nanite で使用」を有効にした
  - `/Game/Materials/MI_Wall_SCeiling`（新規、上の子）：`Color` (0.33, 0.33, 0.31)＝`MI_Wall` と同じ色、`EmissiveBoost` 0.25
    - 0.25 は、PIE で 0 / 0.25 / 0.4 / 1 / 3 を比べて決めた。天井の4点の明るさ（sRGB）は 166 / 156 / 153 / 184 で、雪の天井の 160 / 142 / 149 / 183 とほぼ同じ。
  - `BP_RaceCourse` の UserConstructionScript で、天井の `BuildAlong`（ノード `E4004379…`、Scale 1,1、CenterLine）の Material を `MI_Wall_SCeiling` にした。
    - このブループリントのメッシュは泥と砂利のコースだけが作るので、変わるのはこの2コースの天井（各50個）だけ。
    - 直線のコースの天井（`Arch_*` と両端のふた）と、S字の両端のふた（`ArchStartCap/EndCap_Mud/Gravel`）は `MI_Wall` のまま。
- 修正後（同じ位置から）：`15_after_gravel.png`、`15_after_mud.png`。どちらも灰色になった。

### 【16】雪の障害物を 2.0 倍にした
- `Tools/Race/obstacle_scale_snow_v3.py` で計算し、`Saved/race_course/obstacle_scale_snow_v3.json` に書き出した。それを `Lvl_RaceTest` に反映して保存した。
- 計算のしかた
  - 大きさは元の大きさ（`obstacles_0927.json`）の k 倍。横方向にだけ動かし、道に沿った位置・向き・各列の左右の順番は変えない。
  - 壁とのすき間が 804 未満になるものは、壁につける。
  - 隣どうしのすき間が 804 未満なら、両方を半分ずつ外へ動かす（壁につけたものは動かさず、相手が全部動く）。余裕として 806 にした。
- **倍率は 2.0**（アスファルトと同じ。以前は 1.12）。
- 動かした量（横方向。障害物と、その AvoidHint は同じだけ動かした）

  | 障害物 | 道に沿った位置 x | 中心からの横位置（前→後） | 移動量 | AvoidHint |
  |---|---|---|---|---|
  | `Obstacle_Snow_00` | 3000 | −600 → −733.5 | −133.5 | `AvoidHint_Snow_1` |
  | `Obstacle_Snow_01` | 3000 | +600 → +733.5 | +133.5 | `AvoidHint_Snow_2` |
  | `Obstacle_Snow_02` | 5200 | −600 | 0 | `AvoidHint_Snow_3`（動かしていない） |
  | `Obstacle_Snow_03` | 5800 | +2184.5 → +2015.2（右の壁につけたまま） | −169.3 | `AvoidHint_Snow_7` |
  | `Obstacle_Snow_04` | 7400 | +600 | 0 | `AvoidHint_Snow_4`（動かしていない） |
  | `Obstacle_Snow_05` | 7800 | −2177.5 → −2002.6（左の壁につけたまま） | +174.8 | `AvoidHint_Snow_8` |
  | `Obstacle_Snow_06` | 9600 | −600 → −753.6 | −153.6 | `AvoidHint_Snow_5` |
  | `Obstacle_Snow_07` | 9600 | +600 → +753.6 | +153.6 | `AvoidHint_Snow_6` |

  - 壁につけた2つが壁から離れる向きに動いているのは、大きくなった分だけ中心を内側へ寄せて、壁についたままにするため。
- 列ごとのすき間（左の壁から順）
  - [1388.0, 806.0, 1283.9]、[1475.0, 1905.4, 0]、[0, 1796.5, 1391.2]、[1261.2, 806.0, 1330.5]
  - レベルに置いたあとの当たり判定の箱から計算し直した値。
  - 2.0 倍では x 5200 と 5800、x 7400 と 7800 がそれぞれ同じ列になるので、列は4つ。
- 動く雪だるま（`BP_MovingObstacle_Snowman`）は、前回と同じく大きさも位置も変えていない。

### 【17】片付け
- `/Game/Materials/Test/MI_Wall_TwoSidedTest` を削除した。
  - 削除の前に、アセットレジストリで参照しているパッケージが無いことを確かめた。
  - 以前、泥の天井に一時的に貼っていたが、マップを読み直したときと `BP_RaceCourse` を再コンパイルしたときに天井が作り直されたので、残っていなかった。
- 空になった `/Game/Materials/Test` フォルダは残した。

### 変えたアセット
- 新規：`/Game/Materials/M_RaceCeilingMatte`、`/Game/Materials/MI_Wall_SCeiling`
- `/Game/Blueprints/BP_RaceCourse`（天井の Material ピン）
- `/Game/Maps/Lvl_RaceTest`（`Obstacle_Snow_00`〜`07` の大きさと位置、`AvoidHint_Snow_1/2/5/6/7/8` の位置）
- 削除：`/Game/Materials/Test/MI_Wall_TwoSidedTest`
- `Tools/Race/obstacle_scale_snow_v3.py`（新規）

### 【18】S字のコースの壁と床のマテリアル（追加の依頼）
- `BP_RaceCourse` が作るメッシュは4種類。天井以外の3種類も、元のマテリアルがスプラインメッシュ用に設定されていなかった。

  | 部品 | メッシュ | 元の MI | 元の親マテリアル | スプラインメッシュで使用 |
  |---|---|---|---|---|
  | 床 | `Cube` | `MI_Mud` / `MI_Gravel`（コースの `RoadMaterial`） | `/Game/Materials/M_Surface` | 無効 |
  | 左右の壁 | `Cube` | `MI_Wall` | `/Engine/BasicShapes/BasicShapeMaterial` | 無効 |
  | 天井 | `SM_RaceArch_1000` | `MI_Wall_SCeiling`（【15】で作ったもの） | `M_RaceCeilingMatte` | 有効 |

  - つなぎ目用のメッシュは無かった。
  - 床と壁は Nanite ではない `Cube` なので、PIE では描かれていた（直す前の画像で色が出ている）。ただし、スプラインメッシュ用の設定が無いマテリアルは、描かれる保証がない。そのため、天井と同じやり方で直した。
- したこと（元のマテリアルとエンジン標準のマテリアルは変えていない）
  - 複製して「スプラインメッシュで使用」を有効にした：`/Game/Materials/M_BasicShape_Spline`（エンジン標準の `BasicShapeMaterial` の複製）、`/Game/Materials/M_Surface_Spline`（`M_Surface` の複製）
  - 複製して親だけ付け替えた：`MI_Wall_Spline`（親 `M_BasicShape_Spline`）、`MI_Mud_Spline`・`MI_Gravel_Spline`（親 `M_Surface_Spline`）
    - パラメータ（色・Roughness・ノイズ）は元の MI と同じ値。読み戻して確かめた。
  - `BP_RaceCourse`：壁の `BuildAlong` 2つ（ノード `CE04CCFE…`・`F3D41DC0…`）の Material を `MI_Wall_Spline` にした。コンパイルは `BS_UP_TO_DATE`。
  - `Lvl_RaceTest`：`RaceCourse_Mud.RoadMaterial` を `MI_Mud_Spline`、`RaceCourse_Gravel.RoadMaterial` を `MI_Gravel_Spline` にした。レベルは保存済み。
- 確認
  - 作り直された部品のマテリアル：泥・砂利とも、床50個 = `MI_*_Spline`、壁100個 = `MI_Wall_Spline`、天井50個 = `MI_Wall_SCeiling`。
  - スプラインの点の数（各51）は変わっていない。
  - 見た目は、直す前と後で同じ色。
    - 直す前：`18_before_gravel.png`、`18_before_mud.png`
    - 直した後：`18_after_gravel.png`、`18_after_mud.png`
- 直線のコース（アスファルト・雪）は `BP_RaceCourse` がメッシュを作らないので、影響しない。

### 【19】動く雪だるまと雪の障害物（寸法での確認）
- `BP_MovingObstacle_Snowman` の動き方
  - 置いた位置の Y（`CenterY`）を中心に、`CurrentOffset` を ±`OscillationRange` のあいだで往復させ、Y だけを動かす。
  - 速さは `MoveSpeed` 200。
  - `OscillationRange` は既定値の 1200 で、2体とも同じ。
- 当たり判定は `CollisionBox` で、半分の大きさが x 101・y 61（道に沿って ±101、横に ±61）。
- 寸法での計算

  | 雪だるま | 置いた位置 | 道に沿った範囲 x | 横に動く範囲（中心から） |
  |---|---|---|---|
  | `Snowman_00` | (4300, 7000) | 4199〜4401 | −1261〜+1261 |
  | `Snowman_01` | (8600, 7000) | 8499〜8701 | −1261〜+1261 |

  - 2.0 倍にした障害物の列は、道に沿って x 2691〜3395・4851〜6197・6991〜8205・9231〜9968 にある。
  - 雪だるまと、道に沿って重なる列は無い。いちばん近い列とのすき間は、`Snowman_00` が 450（x 4851 の列まで）、`Snowman_01` が 294（x 8205 の列まで）と 530（x 9231 の列まで）。
  - 横にどこまで動いても、障害物の当たり判定とは重ならない。壁（±2400）にも届かない。
  - **`OscillationRange` は変えていない。**
- 雪のコースのスクリーンショット（人間1人、スタート直後のレースのカメラ）：`19_snow.png`

### 未確認
1. S字の天井の、スタート直後以外の場所（S字の曲がりの途中・ゴール付近）と、人間2〜4人の分割画面での見え方。
   - 【18】の床・壁も、スタート直後以外の場所の見え方は確かめていない。
2. パッケージしたゲームでの、S字のコースの床・壁・天井の見え方。
3. 雪の障害物を大きくして動かしたあとの、CPU の走り方と当たり判定（走らせていない）。
4. 雪だるまと障害物の間の、道に沿ったすき間（294〜530）を重機が通るときの動き（走らせていない）。重なりは寸法で確かめた（【19】）。
5. 雪だるまが見える向き・位置での見た目（`19_snow.png` では奥の障害物に隠れて一部しか写っていない）。

## 0.87 直近の作業（2026-09-27 午後）: 追加の依頼【11】〜【13】（名前と順位の画像・朝の確認への回答・取られた重機の名札を揺らす）

確認はコンパイル（すべて `BS_UP_TO_DATE`）と、変えた画面ごとのスクリーンショット1枚だけ。画像は `Saved/MinigameUI_Screens/0927_b2/`。盤面側（/Game/Doboroku/）と C++ は変えていない。

### 【11】仕様書 06（名前と順位の画像）
- 取り込み：`2_Import/Import_MinigameUITextures_v2.py` だけを実行した（古い `Import_MinigameUITextures.py` は実行していない）。`/Game/UI/Minigame/` に9枚。
  - `T_Result_Name_1P`〜`4P`（468×180）
  - `T_Result_Name_CPU`（296×112）
  - `T_Race_GoalRank_1`〜`4`（616×360）
  - 大きさは取り込み後に読み戻して確認した。
- **1. 結果画面のプレイヤー名と CPU マーク**（`WBP_RaceResult`・`WBP_PipeCleanerResult`）
  - 元の名前の表示 `Ov_Player0`〜`3` は Collapsed にした。
  - 各行に `Img_Name0`〜`3`（x 600〜834、行の中心 ±45）と `Img_CPU0`〜`3`（x 846〜994、行の中心 ±28、最初は不透明度 0）を置いた。
  - 行の中心の Y
    - レース：366 / 538 / 713 / 892
    - 下水道管：344.0 / 505.6 / 670.1 / 838.3（背景を縦 0.94 倍にした分を合わせた値）
  - 関数 `UpdateNameRow(Row, NameImg, CpuImg)` を Tick の最初で4回呼ぶ。
    - その行の順位のプレイヤー p を `FinalRanks` から探し、`NameTextures[p]` を貼る。
    - p が人間の人数以上なら CPU マークを出す。
    - 人間の人数は、レースは `NumHumanPlayers`、下水道管は `HumanPlayerCount`。
    - `FinalRanks` の数え方は、レースは 0 始まり、下水道管は 1 始まり。
  - 画像：`11-1_race_result_names_1p.png`、`11-1_pipe_result_names_1p.png`（どちらも人間1人）
- **2. ゴールしたときの順位**（`WBP_GoalCelebration`）
  - `Text_Rank` は Collapsed にした。
  - `SB_Rank`（ScaleBox、ScaleToFit・Both）と、その子の `Img_Rank`（308×180）を置いた。
  - `ShowGoalCelebration` の最初で `RankTextures[Clamp(Rank-1, 0, 3)]` を貼る（変数 `RankTextures` = `T_Race_GoalRank_1`〜`4`）。
  - **範囲を変えた：アンカーの最大 Y を 0.42 → 0.38 にした。** 最小 (0.35, 0.25)、最大 (0.65, 0.38)。
    - ゴールの表示（`Image_Logo`）の「GOAL!」の文字の上端が、区画の高さの約 0.395 にあった（4人の分割画面で実測）。
    - そこから 8px 上（区画の高さ 540px で約 0.015）なので 0.38。
    - 表示の後ろの放射状の光は、区画の約 0.20 から描かれるので、指定の範囲全体と重なる。そのため、光ではなく「GOAL!」の文字の上端を基準にした。
    - 最初はテクスチャの不透明な部分の上端から計算して 0.355 にしたが、画面では小さすぎたので、画面での実測に合わせて直した。
  - 出し方・消し方のアニメーションは、`Text_Rank` 単独ではなくウィジェット全体（`RootCanvas`）にかかっていた。そのため `SB_Rank` も同じように出て消え、付け替えは必要なかった。
  - 結果画面が出ている間の隠す処理（前回の【8】）は、ウィジェットごと Collapsed にするので、`SB_Rank` にも効く。
  - 画像：`11-2_goal_rank_4p.png`（人間4人）
    - 撮影のため、ゴールしていない状態で `ShowGoalCelebration` を直接呼び、表示を強制した。
- **3. 重機選択画面の「取った人」**（`WBP_Draft`）
  - `Txt_DraftTaken0`〜`3` は Collapsed にした。
  - `Img_DraftTaken0`〜`3`（146×56、上端 y416、各重機の中心 X 258 / 752 / 1202 / 1667 に中央揃え）を置いた。
  - `UpdateMachine` の最後で、次の2つを行う。
    - `NameTextures[max(取った人, 0)]` を貼る。
    - 取った人がいれば不透明度 1、いなければ 0 にする。
  - 画像：`11-3_draft_taken_4p.png`（人間4人。4P・1P・3P が取った状態）

### 【12】朝に確認への回答
- (17)（泥のロードローラーを「ふつう」）と (19)（結果画面の縦 0.94 倍）は、前回の変更のまま。
- **(18) 直線コースの障害物**（`Tools/Race/obstacle_scale_v2.py` → `Saved/race_course/obstacle_scale_v2.json`、`Lvl_RaceTest` に反映して保存）
  - 決め方
    - 元の大きさ（`obstacles_0927.json`）で壁とのすき間が 804 未満のものを、壁につけた（すき間 0）。
    - そのうえで、どの列でも、すき間が 0 か 804 以上になる最大の倍率 k（2 まで）を求めた。列は、道に沿って重なる障害物をひとまとめにしたもの。
    - 当たり判定の箱の相対位置も計算に入れた。
    - 大きさは、元の大きさ × k で設定した。
  - アスファルト：**k = 1.76 → 2.0**
    - `Crack_5800_900` を +428.8 動かした（中心からの横位置 2228.8）。対応する `AvoidHint_Asphalt_5800_900` も 2228.8 に合わせた。
    - `Crack_7800_-900` を −428.8 動かした（−2228.8）。`AvoidHint_Asphalt_7800_-900` も合わせた。
  - 雪：**k = 1.12（変わらず）**
    - x 3000 と x 9600 の列の障害物どうしのすき間（829.8・807.4）で、これ以上大きくできない。
    - `Obstacle_Snow_03` を +384.5 動かした（2184.5）。`AvoidHint_Snow_7` も合わせた。
    - `Obstacle_Snow_05` を −377.5 動かした（−2177.5）。`AvoidHint_Snow_8` も合わせた。
  - 列ごとのすき間（左の壁から順）
    - アスファルト：[1628.8, 857.6, 1628.8]、[1628.8, 2828.8]、[4457.6, 0]、[0, 2486.4, 1628.8]、[1628.8, 857.6, 1628.8]
    - 雪：[1644.1, 829.8, 1585.7]、[1618, 2818]、[4369, 0]、[0, 2326, 1571.1]、[1584.3, 807.4, 1623.1]
- **(20) S字の天井**
  - **前回の報告（「内側の面が描かれず、空が見えている」）は誤りだった。** S字の天井は描かれていて、直線コースの天井と同じ見た目になっている。直す必要は無かったので、変更していない。
  - 確かめ方：エディタで、同じ位置・同じ向きから、天井のスプラインメッシュを表示したときと隠したときを比べた。
    - 表示：暗い紺色に、雲の形のぼやけた模様（`12-20_ceiling_S_mud_inside.png`）
    - 隠す：明るい空と白い雲（`12-20_ceiling_S_mud_hidden.png`）
  - 直線コースの天井 `Arch_Asphalt` も中から見ると同じ暗い紺色と雲の模様だった（`12-20_ceiling_straight.png`、砂利の S字は `12-20_ceiling_S_gravel.png`）。
    - `MI_Wall` の内側に空が映り込んでいるため、空のように見えていた。前回はこれを空そのものと見誤った。
    - PIE のデバッグカメラでも、天井の面（法線は下向き＝内向き）に当たることを確認した。
  - 直線コースとの違い（見た目には影響していない）

    | | 直線コース | S字 |
    |---|---|---|
    | 作り | StaticMeshComponent 1個（Static、X スケール 15.1） | `BP_RaceCourse` の SplineMeshComponent 50個（Movable） |
    | 共通 | メッシュ `SM_RaceArch_1000`（Nanite 有効）、マテリアル `MI_Wall`（片面）、影を落とさない | 同左 |

  - Nanite を使わない経路（`r.Nanite.AllowSplineMeshes 0`）で黒くなる件
    - 今回エディタで切り替えたところ、黒い表示は出なかった（リアルタイム描画でないビューポートなので、確かではない）。
    - 原因は確かめられていない。考えられるのは、スプラインメッシュの変形が距離フィールドに反映されず、Lumen の影が変形前の形で計算されること。
    - 今の設定（Nanite のスプラインメッシュ有効、プロジェクトの既定値）では関係しない。Nanite が使えない環境で問題になった場合の案は2つ。
      - 天井を、曲線に沿って回した静的メッシュの区間で作る。
      - 天井の部品だけ距離フィールドの影響を切る（`affect_distance_field_lighting` を false）。
  - 両面表示を試すために `/Game/Materials/Test/MI_Wall_TwoSidedTest` を作った。どこにも使っていないので、消してよい。
  - 天井を空の映り込みの無い灰色にしたい場合は、`MI_Wall` の反射を弱めることになる。見た目の判断が要るので、変えていない。

### 【13】取られた重機で決定を押したときに名札を揺らす
- `BP_GS_Race` に変数 `RejectMachine`（int、既定 −1）と `RejectTime`（float、既定 −100）を追加した。
- `ConfirmPick` の「その重機がまだ取られていないか」の分岐の else に、次を追加した。
  - `RejectMachine = CursorIndex`
  - `RejectTime = GetRealTimeSeconds`
- `WBP_Draft.UpdateMachine` の最後で、次を行う。
  - 経過時間 e = 今 − `RejectTime` を求める。
  - この重機が `RejectMachine` で、かつ e < 0.3 秒のあいだ、名札（`NameImg`）を横に `sin(e·62.83)·(0.3−e)·26.67` px 動かす（`SetRenderTranslation`）。10Hz で、最初は ±8px、0.3 秒で 0 になる。
  - それ以外のときは 0。
  - 音は鳴らさない。
  - 時間は実時間（GetRealTimeSeconds）なので、時間の遅れや速さの影響を受けない。
- 確認（PIE、人間4人）
  - 取られた重機にカーソルを置き、手番のプレイヤーで `ConfirmPick` を直接呼んだ。
  - `RejectMachine` が入り、選択は変わらなかった。
  - 名札の横位置を毎フレーム記録した結果、+7.3 → −6.0 → +4.7 → … と揺れ、0.30 秒で 0 に戻った。
  - 手番でないプレイヤーの決定では揺れない（最初の分岐で止まる）。

### 変えたアセット
- `/Game/UI/WBP_RaceResult`
- `/Game/MiniGames/PipeCleaner/UI/WBP_PipeCleanerResult`
- `/Game/UI/WBP_GoalCelebration`
- `/Game/UI/WBP_Draft`
- `/Game/Blueprints/BP_GS_Race`
- `/Game/Maps/Lvl_RaceTest`（障害物4個とその AvoidHint、アスファルトの障害物の大きさ）
- テクスチャ9枚（上記）
- テスト用 `/Game/Materials/Test/MI_Wall_TwoSidedTest`（未使用）
- `Tools/Race/obstacle_scale_v2.py`（新規）

### 未確認
1. 名札の揺れを、実際のキーボード・パッドの決定ボタンで押したとき（`ConfirmPick` を直接呼んで確かめた）。
2. ゴール順位の画像が、実際にゴールしたときの流れで出て消えること（`ShowGoalCelebration` を直接呼び、表示を強制して撮った）。人間2〜3人の分割画面での大きさ。
3. 結果画面の名前と CPU マークが、実際のレース・下水道管の終わりから出た画面で正しいこと（ウィジェットを直接出し、順位は手で入れた）。人間2〜3人のときの CPU マーク。
4. 大きくした障害物（アスファルト k=2.0）と壁につけた4個で、CPU の走り方と当たり判定に問題が無いこと（走らせていない）。
5. S字の天井の、レース中のカメラからの見え方（エディタと PIE のデバッグカメラで確認）。Nanite が使えない環境での見え方。

## 0.86 直近の作業（2026-09-27 昼）: 朝の依頼【1】〜【10】（重機選択 UI・分割画面・合計点・下水道管のカウントダウンと共通 HUD・障害物・豆知識・ゴール順位の文字・調査・汚れの配置と波）

確認はコンパイルと、各画面のスクリーンショット1枚だけ（依頼のとおり）。動作は「未確認」の節にまとめた。画像は `Saved/MinigameUI_Screens/`。

### 【1】重機選択画面（`WBP_Draft`）
- 旧表示 `MainBox`（`TxtHeader`・`Txt0`〜`Txt3`）を Collapsed。
- 置いたもの（位置は 1920×1080 の設計値。アンカーは上中央 (0.5, 0) なので、16:9 の3D画面に合わせて左右の黒帯の内側に来る）

| 部品 | 位置・大きさ | 内容 |
|---|---|---|
| `Img_TurnBanner` | x690 y40 540×180 | `T_Draft_Turn_1P`〜`4P`（`PickOrder[CurrentTurn]` で切り替え） |
| `Img_DraftName0`〜`3` | 各重機の中心 X（258 / 752 / 1202 / 1667）に中央揃え、y230、350×80 | `T_Draft_Name_*`（0 ダンプ、1 ホイールローダー、2 ブルドーザー、3 ロードローラー） |
| `Img_DraftAff0`〜`3` | プレートの下 8px、横中央、119×100 | 相性のバッジ（`T_Race_Affinity_Good/Normal/Bad`） |
| `Txt_DraftTaken0`〜`3` | バッジの下 4px（y422）、中心 ±80、高さ 44、30pt、縁取り3 | 取った人「1P」〜「4P」をプレイヤーの色で（取られていなければ空） |
| `Img_DraftCursor` | 選択中のプレートの左 8px、64×64 | `T_Draft_Cursor`。振れ幅 ±6.5px（計13px）、周期1秒で左右に揺れる |
| `Img_DraftTime` / `Txt_DraftTime` | x1250 y70 339×120 / x1413 y100 76×55 | `T_HUD_TimeRemain` と残り秒 |

- 表示の更新：新しい関数 `UpdateMachine(Index, NameImg, AffImg, TakenTxt)`（1台分）と `UpdateTopUI`（帯・カーソル・時間・【3】の合計点）を、既存の Tick の `RefreshSlot`×4 の後に呼ぶ。取られた重機のプレートは色を 0.25 倍に暗くする。
- **◎○△ と相性の対応**：`RefreshSlot` の固定の表（路面ごとの4文字）で、◎ = いちばん速い（Good）、○ = ふつう（Normal）、△ = いちばん遅い（Bad）。
- **相性はどのコースに対するものか**：`BP_GS_Race.FieldSurface`＝これから走るレースのコース（`StartDraft` で次のレースのコースが入る）。
- **表と実際の速さの食い違い（1か所）**：泥のロードローラーは表では △ だが、`SpeedMul` は 0.78 で、いちばん遅いのはダンプトラック（0.72）。レース中の HUD の相性バッジ（`SpeedMul` の最速・最遅で決まる）と食い違うので、**バッジはレースの HUD と同じ決め方にした**（新しい変数 `AffinityCodes`、`Tools/UI/draft_ui.py` の `codes()` が `SpeedMul` から作る）。泥のロードローラーは「ふつう」と出る。
- **取られた重機は選べなくする**：「決定しても確定しない」方式にした。`BP_GS_Race.ConfirmPick` の最後の分岐と `ApplyPick` の間に `Branch(TakenByPlayer[CursorIndex] == -1)` を入れた。
  - 理由：今の選び方は、カーソルを %4 で回すだけ（`MoveCursor`）なので、飛ばす処理を入れるとループが要る。決定のときに1か所で確かめる方が変更が小さく、時間切れの自動選択と CPU は、もともと空きだけを選ぶ `BestFreeMachine` を使っている（CPU は変更不要だった）。
- 画像：`draft_h4_images.png`（人間4人。3P・4P が取った重機は暗くなり、下に「3P」「4P」）

### 【2】分割画面
- `BP_GS_Race.StartDraft` の先頭で `SetForceDisableSplitscreen(true)`、`EndDraft` の先頭で `false`。`EndDraft` は最後の人が選んだ直後（`ApplyPick` の中、レースが始まる前）に呼ばれる。
- ゲームパッドの入力はプレイヤーごとの `BP_RacePC`（Enhanced Input）が受けるので、分割をやめても変わらない（変更なし）。
- 画像：`draft_h4_images.png`（人間4人でも1画面）

### 【3】レースとレースの間の合計点
- 調べた結果：4台がゴールした（または時間切れ）フレームに `EndRound` → `NextRound` → `StartRound` → `StartDraft` と進み、次のレースの**重機選択画面**になる。ほかの画面は無い。
- 重機選択画面の下に `Pnl_Totals` と `WBP_PlayerPlate`×4（`DraftPlate0`〜`3`、x327 から 324 間隔、y950）。`UpdateTopUI` で `SetPlate(i, Points[i])`。2戦目以降（`Round > 0`）だけ表示（1戦目は透明）。CPU の点数も出る。
- 画像：`draft_h4_totals.png`（`Round` と `Points` を仮に書き換えて撮影）

### 【4】下水道管のカウントダウン
- **前回（§0.83）の報告の訂正**：`CloseIntro` の `bGameActive=true` のノードは実行の線につながっていない孤立ノードで、実際は `bIntroActive=false` → `bCountdownActive=true` → `CountdownRemaining=3` の順。Tick が 0 になったら `bCountdownActive=false`・`bGameActive=true`。**フラグは初めから仕様書 03 のとおりで、変更は不要だった**。ロボットは `bRoundActive = GS.bGameActive` のときだけ動き、残り時間も `bGameActive` の間だけ減る。
- **本当の問題**：カウントダウンのウィジェット `WBP_PipeCleanerCountdown` は、ゲーム開始時（イントロと同時）に作られる。GameMode は「ウィジェットがある かつ `bCountdownActive` が false」の間に `StartFlashTime`（0.8秒）を減らして消していたので、**イントロ中に消えていて、一度も見えていなかった**。
- 直したこと
  - `BP_GM_PipeCleaner`：消す条件に `NOT bIntroActive` を足した。`StartFlashTime` 0.8 → 2.0（レースのスタート表示 1.5秒＋フェード 0.5秒に合わせた）。
  - `WBP_PipeCleanerCountdown`：イントロ中は透明。数字をレースの `WBP_Countdown` と同じ（Roboto 180pt、縁取り12、中央より80上）に。「スタート！」の文字（`Txt_Go`、Collapsed）をレースと同じ画像 `T_Race_Start`（`Img_Start`、480×127）に替えた。長さ（3秒）はもともとレースと同じ。
- **音（`DoborokuAudioDirector`、コードを読んだだけ）**：スタート音は `bIntroActive` が false になった瞬間（イントロを閉じたとき）に鳴る。これは前から同じで、カウントダウンの始まり。つまり「スタート！」の表示より3秒早く鳴る（前もカウントダウンが見えなかっただけで、同じ3秒前だった）。得点音・結果の曲の切り替えのタイミングは変わらない。

### 【5】下水道管の右上の文字
- 新しい `WBP_PipeCleanerCommonHUD`（全員共通、`BP_GM_PipeCleaner` がカウントダウンのウィジェットの直後に作って AddToViewport、ZOrder 5）
  - `Img_Time` x790 y24、`Txt_TimeRemain` x953 y54（仕様書 03）
  - `Txt_Dirt`「よごれ N こ」x790 y152 339×44（時間の札と横の中心をそろえた）
  - イントロ中と結果が出たあとは透明。
- `WBP_PipeCleanerHUD`：`Txt_Time`・`Txt_Dirt`・順位表 `Txt_P1`〜`Txt_P4` を Collapsed。結果画面の順位は今までどおり。
- 画像：`pipe_h4_start_commonhud.png`（人間4人、「スタート！」と共通の残り時間・よごれの数）

### 【6】障害物
- (a) 直線コース。障害物の位置と数はそのまま、アクターの大きさを倍率で変えた。
  - **倍率：アスファルト 1.76、雪 1.12**。
  - いちばん幅の広い重機はブルドーザー（見た目の幅 402。当たり判定の箱は4台とも幅 300）で、その2台分 804 を条件にした。
  - **もともと 804 未満の壁ぎわのすき間がある**：アスファルト 514×2 か所、雪 408・401。位置を変えないと広げられないので、ここは除いて「もともと 804 以上あるすき間が 804 未満にならない」範囲で最大の倍率にした。
  - 上限の理由：アスファルトは前後 400 しか離れていない2列（x=7287 / 7687）が、1.76 を超えると前後で重なる。雪はもともと大きい障害物（幅約 400）どうしのすき間 849 / 869 が 804 に達する。
  - 倍率を掛けたあとのすき間：アスファルトは 1649 / 899 / 2849 / 4049 と、壁ぎわ 449。雪は 830 / 807 など、壁ぎわ 385 / 377。
  - 計算：`Tools/Race/obstacle_scale.py`。変更前の値：`Saved/race_course/obstacles_0927.json`。
- (b) S字（泥・砂利）。道具は `Tools/Race/s_obstacles_v2.py`、変更前の値は `Saved/race_course/s_obst_v2_backup.json`。
  - 2か所の列：作業3の案 C（岩3個×4.21、外側のすき間 1800、ヒントは車の中心 X=800 で −1500、5300 で +800、7200 で +1500）。
  - 足した岩：3個（×2.5）。どれも壁にぴったりつけた（すき間なし）。
    - x=1600：+Y の壁。CPU の目標は −1500。
    - x=6500：−Y の壁。CPU の目標は +800。
    - x=10500：−Y の壁。CPU の目標は +1500。
    - どれも、そのとき CPU が向かっている側の反対側なので、進路を変えずに通れる。
  - 足した岩のヒント：それぞれの手前に、そのときと同じ目標値のヒントを置いた（中心 x=1500 で −1500、6250 で +800、10200 で +1500）。
  - 岩は各コース14個 → 9個（5個削除）、ヒントは3個 → 6個（3個複製）。
  - `Tools/Race/course_s_items.py` の `HINTS` は古い値のまま。今の配置の元は `s_obstacles_v2.py`。

### 【7】下水道管の結果画面の豆知識
- 右側の札 `Pnl_Trivia` を Collapsed。`Txt_Trivia` をレースの `TxtMsg` と同じ文字の設定にし、画面の下の中央に置いた（24pt、濃い茶色、中央揃え、y920〜1076）。
- 文章は指示の2行。ふりがなは今と同じく、下水道管・有毒・危険に付けた。
- 2行（約157px）が入らなかったので、背景 `Img_ResultBG` を縦に 0.94 倍（高さ 1015、上端はそのまま）にして、順位の行を約 58px 上に詰めた。
  - 行の部品（`Ov_*`・`Img_Lot*`）のアンカーも 0.94 倍。
  - 下にできた帯は、同じ画像を全画面で後ろに敷いた `Img_BGBottom` の地面の部分で埋めた。
  - 看板のふりがなは切れていない。
- 画像：`pipe_result_trivia.png`（1回目の `pipe_result_trivia_v1.png` は看板が切れていたので直した）

### 【8】レースの結果画面に残るゴール順位の文字
- 部品：`WBP_GoalCelebration` の `Text_Rank`（「1い」〜「4い」、64pt、アンカー (0.40, 0.20)〜(0.60, 0.30)。その人の分割画面の中の、上中央）。
- 表示時間：ポップイン 0.2秒 → 保持 1.5秒 → フェード 0.5秒。ゴールした車ごと・プレイヤーの画面ごとに出る。
- 同じ場所に出るほかの文字：`Text_Timeout`「じかんぎれ」（48pt、(0.25, 0.38)〜(0.75, 0.56)）。ほかに画像 `Image_Light`・`Image_FlagL/R`・`Image_Logo` も同じウィジェットにある。
- 直したこと：`WBP_RaceResult` の Tick の最後で、`GetAllWidgetsOfClass(WBP_GoalCelebration)` をすべて Collapsed にする。
- 画像：`race_result_after.png`（ゴール演出が残っている状態は作っていない）

### 【9】調査（直していない）
- (a) 同点でもくじが使われなかった理由：`BP_GS_Race.ComputeFinalRanks` の順番が、合計点 → **最後のレースの着順** → くじ だから（仕様書 04 §4.4 のとおり）。最後のレースで全員に着順が付けば（時間切れでも着順は付く）くじは使われず、バッジも出ない。3P・1P・4P の順は、最後のレースの着順。
- (b) 天井が黒い
  - 泥も同じ状態。S字の天井は `BP_RaceCourse` がアーチのメッシュ `SM_RaceArch_1000`（Nanite 有効）をスプラインメッシュとして 50 個並べたもので、**内側の面が描かれない**。そのため空（上の方は暗い紺色）が見えている。
  - エディタでも PIE でも、泥・砂利とも中から見ると空が見える。上から見ると天井はある。
  - `r.Nanite.AllowSplineMeshes 0` にすると天井は描かれるが、真っ黒で縞模様になる（光の当たり方もおかしい）。
  - 直線コースは同じメッシュを普通の形で置いているので、灰色に見える。
  - 画像：`ceiling_mud_pie.png`・`ceiling_gravel_pie.png`・`ceiling_mud_nanite_spline_off.png`・`ceiling_mud_from_above.png`
  - 直すなら：Nanite を切ったアーチの複製を S字用にし、法線／向きを確かめる。または両面のマテリアルにする。

### 【10】下水道管の汚れと波
- 制限時間：60秒（`RemainingTime` の既定値）。30秒を超えるので波を作った。30秒はカウントダウンのあとから数える（`RemainingTime` が 30 になったとき）。
- 区間の分け方（`BP_GS_PipeCleaner` の `SecX0/X1/Y0/Y1/SecCols/SecRows`）
  - 本管：x700〜12500 を6等分（1区間 1967）、y −950〜950、升目 4×2。
  - 枝管：x=3150（+Y）・6300（−Y）・9450（+Y）の3本。各 x±600、y 1750〜4450（長さ 2700）、升目 2×12。
- 汚れの数と点数

| | 前 | 後 |
|---|---|---|
| 全体 | 122個・252点 | 117個（−4%）・252点（±0%） |
| 種類 | 油44・土砂40・ごみ26・木の根12 | 油45・土砂42・ごみ15・木の根15 |
| 本管 | 東西で26点差 | 各区間 17点（木の根1・油3・土砂3・ごみ1）、東西 51点ずつ |
| 枝管 | 各 32点 | 各 50点（木の根3・油9・土砂8・ごみ3） |

  - 枝管の長さあたりの点数は本管の 2.14 倍。種類の割合（点数）の本管と枝管の差は最大 1.6 ポイント。
  - レベルでは、木の根 +3・油 +1・土砂 +2 を複製し、ごみ 11 個を削除した。汚れに `SectionIndex`・`CellIndex`（インスタンスで編集可能）を振った。
- 置き方（毎ゲーム）
  - `CloseIntro` の最後で `LayoutAllDirt`。区間ごとに升目の割り当てをランダムにずらし（`SecShift`）、`PlaceDirt` が升目の中でランダムな点を選ぶ（余白 80）。
  - ロボットから 600 以上離れた点が出るまで、20回ランダム＋升目の四隅4点を試し、いちばん遠い点を使う。
  - スタートのロボットが区間 0・5 の升目の境目に乗っているので、形の上で 700 は無理だった（届く最大が約 660）。そのため 600 にした。300回の試算で最短 598。
  - 壁の中・ロボットが入れない所には置かない（すべて床の上、z=0）。油の「壁に貼り付いた」置き方は無くなった。
- スタート位置から、いちばん近い枝管の入口（本管の壁 y=±1250）までの距離
  - 1P (1200, −600)：2688（x=3150 の枝管）
  - 2P (11400, −600)：2688（x=9450）
  - 3P (1200, 600)：2055（x=3150）
  - 4P (11400, 600)：2055（x=9450）
  - 3P・4P の方が 633 近い。
- 上から見た図：`Saved/race_course/pipe_dirt_v2.png`（レベルに置いた最初の配置＝この図。作成は `Tools/Race/pipe_dirt_v2.py`）
- 波（`BP_GS_PipeCleaner.UpdateWave`、Tick で残り時間が 0 より大きい間）
  - 残り 33秒：`WavePhase=1`。共通 HUD に「なみがくるぞ！」（`Txt_WaveWarn`、72pt）。
  - 残り 30秒：`WavePhase=2`。残っている汚れをすべて `bRelocating=true`（`TryRemove` で取れない）。
  - 3秒後：`WavePhase=3`。`LayoutAllDirt`（新しい升目の割り当てと点）で置き直し、`bRelocating=false`。`ResetCPUGoals`（`CPUGoal` を空、`CPUThinkTimer=0`）。
  - 数と点数は変えない（`RemainingDirtCount`・`PlayerScores` には触れていない）。
- 波の見た目：新しい `/Game/MiniGames/PipeCleaner/Wave/BP_PipeWave`（盛り上がり＝球 800×2500×500、後ろの水面＝箱 3000×2400）と `M_PipeWave`（半透明・Unlit・水色、Brightness 2、Opacity 0.45＋フレネル）。
  - `WavePhase=2` の間だけ表示し、x=12700 → 500 へ3秒で通る。
  - BeginPlay で当たり判定を切るので、ロボットは押されない。レベルに1個（`PipeWave`）置いた。
- 音：付けていない。付けるなら `UpdateWave` で `WavePhase` が 1 になるとき（予告）と 2 になるとき（波）。または `BP_PipeWave` が表示された瞬間。
- CPU：`CPUPickGoal` の比較を「距離」から「距離 ÷ 汚れの点数」に変えた。木の根（6点）の多い枝管にも向かう。移動は今までどおりナビメッシュの経路（`FindPathToLocationSynchronously`）。波のあとは `ResetCPUGoals` で選び直す。
- 画像（波のあとまで進めた PIE）：波は `WavePhase=3` まで進んだ（データで確認）。波が通る様子は撮っていない。

### 未確認（あとで本体担当と一緒に確かめること）
1. 【1】人間が実際に取られた重機でボタンを押したとき、何も起きないことが分かるか（音や表示の反応は無い）。カーソルの揺れの見た目。
2. 【2】分割をやめている間の、2〜4P のゲームパッドでの選択。
3. 【3】実際に2戦目以降に入ったときの合計点の表示（今回は値を書き換えて撮った）。
4. 【4】カウントダウンの 3・2・1 の数字の見た目（撮れたのは「スタート！」だけ）。
5. 【6】大きくした障害物で、CPU が詰まらないか（直線コースのヒントは変えていない）。S字の新しい列と足した岩での CPU の走り。
6. 【8】ゴール演出が出ている最中に結果画面が開いたとき、本当に消えるか。
7. 【10】波の見た目（明るさ・大きさ）。予告の文字。波のあとの汚れの位置、CPU の向かい直し、波の間に取れないこと。
8. 【10】CPU が枝管の奥まで入れるか（ナビメッシュが枝管の床にあるか）。
9. 【10】時間の倍率を 12 倍にすると CPU が1つも取れなかった（4倍では取れた）。テストで早回しするときは 4 倍以下にすること。

### 朝に確認してほしいこと（追加分）
17. 【1】泥のロードローラーの相性を、レースの HUD に合わせて「ふつう」にした（元の表は △）。これでよいか。
18. 【6】直線コースの壁ぎわのすき間（アスファルト 514→449、雪 408→385・401→377）は、重機2台分より狭い。位置を動かして壁につけるか、今のままでよいか。
19. 【7】結果画面の背景を縦に 0.94 倍にした（少しつぶれて見える）。この方法でよいか。
20. 【9b】S字の天井の直し方（Nanite を切った複製にする／両面マテリアルにする、など）。

### 変更したアセット
- 【1】【3】`/Game/UI/WBP_Draft`（部品の追加、`MainBox` の Collapsed、関数 `UpdateMachine`・`UpdateTopUI`、変数 `AffinityCodes`・`PlayerColors`・`CursorOffsetX`・`AffinityTextures`・`TurnTextures`）、`/Game/Blueprints/BP_GS_Race`（`ConfirmPick`・`StartDraft`・`EndDraft`）
- 【4】`WBP_PipeCleanerCountdown`、`BP_GM_PipeCleaner`
- 【5】新規 `WBP_PipeCleanerCommonHUD`、`WBP_PipeCleanerHUD`、`BP_GM_PipeCleaner`
- 【6】`/Game/Maps/Lvl_RaceTest`（障害物の倍率、S字の岩・ヒント）
- 【7】`WBP_PipeCleanerResult`
- 【8】`/Game/UI/WBP_RaceResult`
- 【10】`BP_GS_PipeCleaner`（変数・関数 `MinRobotDist`・`PlaceDirt`・`LayoutAllDirt`・`SetDirtRelocating`・`UpdateWave`・`ResetCPUGoals`、`CloseIntro`・Tick）、`BP_Dirt_Base`（変数、`TryRemove`）、`BP_CleanerRobot`（`CPUPickGoal`）、新規 `Wave/BP_PipeWave`・`Wave/M_PipeWave`、`WBP_PipeCleanerCommonHUD`（`Txt_WaveWarn`）、`/Game/MiniGames/PipeCleaner/Maps/Lvl_PipeCleaner`（汚れ・`PipeWave`）
- 道具：`Tools/UI/draft_ui.py`、`Tools/Race/obstacle_scale.py`、`s_obstacles_v2.py`、`pipe_dirt_v2.py`

## 0.85 直近の作業（2026-09-27 夜・8）: 作業9 通しプレイ5回（何も直していない）

### やり方
- 道具：`Tools/Test/playtest.py`（`autoplay.py` を土台にした自動プレイ）。状況は `Saved/playtest_batch.json`、表示は `python Tools/Test/pt_show.py` / `pt_res.py <番号>`。
- **入力の方法**
  - 盤面で人間がする操作（ゲーム開始の説明、サイコロを振る・止める、移動の確定、マスの説明、建設・防災メニュー、クイズ）は、`InputService.inject_key` でゲームパッドの A ボタン（クイズは十字キーでずらしてから A）を押した。
  - 押して 3秒たっても進まないときだけ、そのボタンが呼ぶ関数を直接呼んだ（「直接呼び出し」として数えた）。
  - タイトル・モード選択・人数設定：ボタンのクリック処理を直接呼び、人数は開始後に `IsCPUPlayer` で設定した（autoplay と同じ）。
  - ミニゲームのイントロと結果：A ボタンの注入。
  - 重機選択：人間の番に十字キーと A を注入。
  - レースの人間の車と、下水道管の人間のロボット：CPU の運転に切り替えた（`bIsCPU` を true）。注入したキーは P1 にしか届かず、ハンドル操作もできないため。
- 速さ：盤面は時間 5倍、ミニゲームは 2倍。
- 7ターンモードで、4ラウンド目までに両方のミニゲームに入っていないときは、その番の人のサイコロの目を固定して、ミニゲームのマスに止めた（`DebugFixedDice`）。最後の2ラウンドでは固定しない（既知の停止を避けるため）。
- 60秒進まなければ「止まった」として記録する設定にした。

### 結果
| 試合 | モード・人間 | 結果画面まで | 時間 | ミニゲーム | 止まった | ログのエラー | ボタン注入 / 直接呼び出し |
|---|---|---|---|---|---|---|---|
| 1 | 7ターン・1人 | 到達 | 455秒 | 下水道管→レース→下水道管 | なし | なし | 49 / 0 |
| 2 | 7ターン・2人 | 到達 | 451秒 | レース→下水道管→レース（2回とも目を固定） | なし | なし | 84 / 2（メニュー1、重機選択1） |
| 3 | 7ターン・3人 | 到達 | 390秒 | 下水道管→レース（レースは目を固定） | なし | なし | 102 / 0 |
| 4 | 7ターン・4人 | 到達 | 539秒 | 下水道管→レース→下水道管→レース（2回は目を固定） | なし | なし | 147 / 18（メニュー3、重機選択15） |
| 5 | 通常・2人 | 到達 | 681秒 | 下水道管→レース を3回 | なし | なし | 109 / 10（メニュー1、重機選択9） |

- **既知の停止（7ターンの最終ラウンドで最後の人がミニゲームのマス）**：5試合とも起きなかった（最終ラウンドの最後の人がミニゲームのマスに止まらなかった）。
- **ミニゲームの報酬**（往復18回、1位 3点＋2コイン … 4位 なし）
  - ポイント（`MinigameBonusPoints`）：18回すべて正しかった。
  - コイン：6回、期待と違った（−3、−2、−2、+3、+3、−1）。この計測は「出る直前」と「戻って 2.5秒後（時間 5倍なので盤面の 12.5秒後）」の差なので、戻った直後の建設や防災でコインが動いた分が混ざる。ポイントが正しい上に差が建設の費用などと合うので、報酬の誤りとは判断していないが、確かめきれていない。
- **同点の決め方**：下水道管で 21点の2人が並んだ回は「先に届いた順」で、レースで 11点の3人が並んだ回は「最後のレースの着順」で決まり、どちらも仕様どおりだった（くじは使われなかった）。
- **結果画面の点数**：5試合 × 4人、全員「各行の和（安全・便利・発展・知識・ミニゲーム・のこりコイン）＋じゅんい」が合計と一致した。
- **止まらない音**：盤面で「駒が歩いていないのに足音が 2秒以上鳴っている」を毎秒調べた（試合4・5）。1回も無かった。ミニゲームから戻った 4秒後に足音が鳴っていたこと（試合2・3・5）は、その駒が実際に歩いていたため。
- **UIの重複・欠け**：通しプレイの中では見つからなかった（作業7で直した下水道管の結果画面を除く）。
- 結果画面のスクリーンショット：`Saved/Screenshots/WindowsEditor/playtest_2_result.png`（3Dのみ）、`ScreenShot00000.png`（試合3）、`ScreenShot00001.png`（試合4）、`ScreenShot00002.png`（試合5）

### 不具合の表
| 番号 | 場所 | 重さ(A/B/C) | 症状 | 何回中何回 | 再現手順 | 原因と思われる場所 |
|---|---|---|---|---|---|---|
| 1 | 最終結果画面（盤面側） | B | 各カードの上の「じゅんい +N」が、プレイヤー名（1P など）の文字に重なっている | UI付きで撮れた3回中3回（試合3・4・5） | 7ターンモードを最後まで遊ぶ → 結果画面 | `UDoborokuResultPanelExtras` の RankBonus の文字の位置（ヘッダーの名前と同じ高さ） |
| 2 | 最終結果画面の3Dの表彰台（盤面側） | B | 3位の台のキャラクターが背中を向けている（緑・青・黄、色によらない） | はっきり写った3回中3回（試合2 緑、試合4 緑、試合5 黄。試合3 の青もたぶん同じ） | 同上 | 3位用の結果アニメーション（`PlayResultAnimation` に渡す3位のアニメ）か、3位の台のキャラクターの向き。`L_Result` |
| 3 | 下水道管 | C | 全員 CPU だと、毎回ほぼ同じ点数・同じ順位になる（[16,21,13,23]、4P 1位・3P 最下位） | 9回中8回（残り1回も順位は同じ） | 人間のロボットを CPU にして遊ぶ | CPU の動きに乱数が無いことと、スタート位置による汚れの偏り（作業6：西113点・東139点） |
| 4 | 盤面の建設・防災メニュー | C | A ボタンを押しても決まらず、3秒たっても開いたままのことがある | 27回中5回 | 人間の番に建設・防災のマスに止まり、A を押す | 未確認。最初に選ばれている項目が、コイン不足などで選べないものの可能性 |
| 5 | レース（効果音） | C | 時間切れのとき、ゴール音が鳴る | コードを読んで確認（作業8） | レースで時間切れにする | `UDoborokuAudioDirector::WatchMinigame` が `FinishOrder` の増加をゴールと見なす。時間切れの `ForceFinishRemaining` も `FinishOrder` を増やす |
| 6 | 下水道管の HUD | B | 右上の「のこり N びょう」「よごれ N こ」が、右側のプレート（人間4人のときの 2P・4P）に重なる | 4人のとき毎回 | 人間4人で下水道管 | `WBP_PipeCleanerHUD` の `Txt_Time` / `Txt_Dirt`（作業7の朝に確認 14） |
| 7 | 下水道管 | C | カウントダウンが無く、イントロを閉じた瞬間に始まる | 毎回 | 下水道管のイントロを閉じる | `BP_GS_PipeCleaner.CloseIntro` が `bGameActive` と `bCountdownActive` を同時に true にする（作業7の朝に確認 13） |

- テスト側の制約（不具合ではない）：P2〜P4 の重機選択は、注入したキー（P1 のパッド）では選べず、選択の制限時間による自動選択で決まった。

### 変更したアセット（作業9）
- なし（ゲームには手を入れていない）
- テスト用の道具（新規）：`Tools/Test/playtest.py`, `pt_show.py`, `pt_wait.py`, `pt_res.py`

## 0.84 直近の作業（2026-09-27 夜・7）: 作業8 ミニゲームの効果音を入れる場所の調査（変更なし）

### いま音を鳴らしている仕組み
- ミニゲームの Blueprint は**音を1つも鳴らしていない**（音のノードも、音のアセットへの参照も無い）。
- 鳴っている音はすべて C++ の `UDoborokuAudioDirector`（`Source/doboroku_dev/DoborokuAudioDirector.cpp`、GameInstanceSubsystem）が、毎フレーム GameState を読んで鳴らしている。すべて 2D の音（`PlaySound2D` と BGM 用の AudioComponent 1つ）。
  - BGM：`レースゲームBGM`（レースと下水道管の両方で同じ曲）。結果が出たら `ミニゲーム結果発表_BGM` に切り替え（レース `ResultActive`、下水道管 `bResultsFinalized`）。
  - スタート音 `レースゲーム_開始ボタン`：イントロが閉じたとき（レース `IntroActive`、下水道管 `bIntroActive` が false になった瞬間）。
  - ゴール音 `レースゴール`：レースの `FinishOrder` の人数が増えたとき。
  - 得点音 `得点音`：下水道管の `PlayerScores` の合計が増えたとき（盤面の得点ポップアップも同じ音を使う）。
  - 同じ種類の音は 0.25秒に1回まで（`PlaySE` の間引き）。
- 使われていない音：`/Game/MiniGames/racegame/sound/gorl/下水道_最低得点`（どこからも参照されていない）。

### 場面ごとの一覧
| ミニゲーム | 場面 | 処理の場所 | 全員共通/プレイヤーごと | 今鳴っている音 |
|---|---|---|---|---|
| レース | カウントダウン（3・2・1） | `BP_GM_RaceTest.HandleCountdownTick`（毎フレーム。`Ceil` した数字が変わった所で `SetText`） | 全員共通 | なし |
| レース | スタート | 同じ関数の終わり（`SetAllVehiclesInputEnabled` → 全車両の `ShowCaption("スタート")`） | 全員共通（表示はプレイヤーごと） | なし（※下の注意1） |
| レース | ゴール | `BP_GoalTrigger` の GoalBox の重なり → `BP_GS_Race.RegisterFinish`、車両の `ShowGoalCelebration` | プレイヤーごと（1台ずつ） | `レースゴール`（C++、FinishOrder の増加） |
| レース | 障害物・壁への衝突 | **処理が無い**。車両 `BP_VehicleBase` に Event Hit / OnComponentHit が無い。`BP_RaceObstacle` の ActorBeginOverlap は空 | プレイヤーごと | なし |
| レース | 車両どうしの衝突 | 同上（処理が無い） | プレイヤーごと（2台） | なし |
| レース | 時間切れ | `BP_GS_Race.TickRace`（残り 0）→ `BP_GM_RaceTest.ForceFinishRemaining`（残った車を順に `RegisterFinish`） | 全員共通 | `レースゴール`が1回鳴る（※注意2） |
| レース | レースの切り替え | `BP_GM_RaceTest.EndRound` → `BP_GS_Race.NextRound` → `StartRound` | 全員共通 | なし |
| レース | 重機を選ぶ | カーソル `BP_GS_Race.MoveCursor`、決定 `ConfirmPick`（人間）／`AutoPickForCurrent`（CPU）→ `ApplyPick` | 全員共通（選ぶのは順番に1人ずつ） | なし |
| レース | リザルト | `BP_GS_Race.ShowResult`（`ResultActive`） | 全員共通 | `ミニゲーム結果発表_BGM`（C++） |
| 下水道管 | カウントダウン | **無い**。`BP_GS_PipeCleaner.CloseIntro` が `bGameActive` と `bCountdownActive` を同時に true にし、すぐに残り時間が減り始める（作業7の朝に確認 13） | 全員共通 | なし |
| 下水道管 | スタート | `BP_GS_PipeCleaner.CloseIntro`（ロボットの入力から呼ばれる） | 全員共通 | `レースゲーム_開始ボタン`（C++） |
| 下水道管 | そうじ中（押しっぱなし） | `BP_CleanerRobot` の Tick（`bCleaning` → `CleanProgress` を増やす → `BP_Dirt_Base.ReportProgress`）。人間は `IA_Clean` で、CPU は Tick で `bCleanHeld` を立て、どちらもこの同じ処理を通る | プレイヤーごと | なし |
| 下水道管 | よごれを取った（種類別） | `BP_Dirt_Base.TryRemove(PlayerIndex)` → `AddScore` → `NotifyDirtRemoved`。種類は子クラス（`BP_Dirt_Sediment` / `Grease` / `Debris` / `Root`）で分かる | プレイヤーごと | `得点音`（C++、種類に関係なく同じ音） |
| 下水道管 | 時間切れ | `BP_GS_PipeCleaner` の Tick（`RemainingTime` が 0）→ `FinalizeRanks` | 全員共通 | なし（すぐ結果の BGM になる） |
| 下水道管 | リザルト | `bResultsFinalized` が true → `WBP_PipeCleanerResult` | 全員共通 | `ミニゲーム結果発表_BGM`（C++） |

### 分割画面で音が重なるおそれがある所
- 2D の音は画面の数に関係なく、呼んだ回数だけ鳴る。重なるのは「プレイヤーごとの物が、同じ瞬間にそろって同じ処理を呼ぶ」場合。
- **注意1：レースの「スタート」**。`ShowCaption` は全車両（CPU も含めて4台）に対して呼ばれる。ここ（車両や `WBP_RaceCaption`）にスタート音を付けると4回鳴る。音はカウントダウンの終わり（`HandleCountdownTick`、1回だけ通る）に付けること。
- **注意2：時間切れ**。`ForceFinishRemaining` が残った車を1フレームでまとめてゴールにするので、C++ はこれを「ゴール」と見て `レースゴール` を1回鳴らす（間引きで1回になる）。時間切れの音を別に作るなら、C++ のゴール判定から時間切れの分を外す必要がある。
- 注意3：プレイヤーごとの HUD（`WBP_RaceHUD`、`WBP_PipeCleanerHUD`）の Tick に音を付けると、人間の人数分だけ鳴る。HUD に付けてよいのは「その人だけの音」だが、2D の音は全員に聞こえる（左右や上下の画面ごとに聞き分けられない）。
- 3D の音（`PlaySoundAtLocation`、車両に付けた AudioComponent）は、分割画面では一番近いプレイヤーの位置で1回だけ聞こえるので、重ならない。

### ループの音（エンジン音・ロボットの走行音）を始める所と止める所
- **レースのエンジン音**：車両ごとに AudioComponent を付けるのがよい（3D）。
  - 始める：車両ができたとき（`BP_GM_RaceTest.SpawnVehicleForPlayer` の後、または `BP_VehicleBase` の BeginPlay）。音量と高さは Tick で速度に合わせる。
  - 止める：ゴールしたとき（`ShowGoalCelebration`、時間切れの `ForceFinishRemaining` もここを通る）。車両は `EndRound` で `Destroy` されるので、付けた AudioComponent も一緒に消える（止め忘れが起きない）。
- **下水道管のロボットの走行音**：ロボットごとに AudioComponent（3D）。
  - 始める：ロボットの Tick で速さがしきい値を超えたとき。
  - 止める：速さがしきい値を下回ったときと、`bGameActive` が false になったとき（ロボットはレベルに残るので、ここで止めないと結果画面の間も鳴り続ける）。
- **そうじ中の音**：ロボットの Tick で `bCleaning` が true の間。`TryRemove` の後と、`bGameActive` が false になったときに止める。

### 変更したアセット（作業8）
- なし（調査のみ）
- 調査用のスクリプト：`Tools/Audio/mini_se_scan.py`（新規、読むだけ）

## 0.83 直近の作業（2026-09-27 夜・6）: 作業7 下水道管の UI（仕様書 03・04の4章）

### 先に調べたこと
- **3つのフラグ**：`BP_GS_PipeCleaner.CloseIntro` は `bGameActive` と `bCountdownActive` を**両方** true にする。Tick は `bGameActive` の間ずっと `RemainingTime` を減らすので、カウントダウン用の分岐は通らない。仕様書の前提（カウントダウン中は bCountdownActive だけ true、終わってから bGameActive）と違う。
  → 指示どおり、**全員共通の残り時間の表示は作らなかった**（朝に確認 13）。プレイヤーごとの残り時間 `Txt_Time` は、そのまま表示している（いちど Collapsed にしたが、代わりの表示が無く残り時間がどこにも出なくなったので、元に戻した）。
- **ロボットの色**：`MI_RobotBody_P1〜P4` の TintColor は 赤・青・黄・緑。仕様どおりなので、プレートを作った。

### 作ったもの
- **ポイントプレート**（`WBP_PipeCleanerHUD`）：`Plate_L`（左上 24,24）と `Plate_R`（右上 −24,24）。中身はレースと同じ `WBP_PlayerPlate`。関数 `UpdatePlate` を Event Tick の先頭に入れ、自分の番号と `PlayerScores[自分]` を出す。左右は、自分の画面が全体の右半分にあるかで決める（レースと同じ）。
- **リザルト画面**（`WBP_PipeCleanerResult`）：背景 `T_MinigameResultBG`、4行（順位・プレイヤー表記・「N てん」）、くじバッジ。中身は `FinalRanks`（1始まりの順位）・`PlayerScores`・`DecidedByLot`・`HumanPlayerCount` から Tick で入れる。C++ の `ResultBoard` は Tick のたびに Collapsed にする（レースと同じ理由：自分で表示に戻るため）。
- **豆知識**（`Txt_Trivia`）：仕様書に決まりが無い。元の位置では1位〜4位の行に重なり、4位の下の余白（123px）にはルビ付き3行（約150px）が入らないので、行の右側（x 1508〜1892、y 330〜710）に白い半透明の札 `Pnl_Trivia` を敷き、その上に折り返して表示した（朝に確認 16）。

### 直した不具合（今回の作業中に見つけたもの）
- リザルトの1位の行が「0P 0てん」になり、2〜4位が1行ずつずれていた。`FinalRanks` は 1始まりなのに、行 r の検索に 0〜3 を渡していた。1〜4 に直した。

### 確かめたこと（PIE、盤面から `SaveStateForMinigame` → `Lvl_PipeCleaner`。道具 `Tools/Test/pipe_ui_test.py`）
| 人間 | プレート | リザルト |
|---|---|---|
| 1人 | 1P 赤、左上 | 修正前に行ずれを発見（上記）。修正後は2人・4人で確認 |
| 2人 | 上下の分割なので、1P・2P とも左上。色は赤・青 | 4P（CPU）21 / 3P（CPU）19 / 1P 0 くじ / 2P 0 くじ。`FinalRanks` [3,4,2,1] と一致。くじは同点の2人だけ |
| 4人 | 1P・3P 左上、2P・4P 右上。色は赤・青・黄・緑 | 全員 0点 → 4人ともくじ。順位は `FinalRanks` [4,1,3,2] と一致 |

画像：`Saved/MinigameUI_Screens/pipe_h1_play.png`, `pipe_h1_result_before_fix.png`, `pipe_h2_play.png`, `pipe_h2_result.png`, `pipe_h4_play.png`, `pipe_h4_result_lottery.png`

### Collapsed にしたもの（仕様書 04 §4.4）
- `WBP_PipeCleanerHUD`：`Txt_MyScore`（プレートと同じ内容）
- `WBP_PipeCleanerResult`：`ResultBoard`（C++ の旧結果）、`Img_BG`、`Pnl_Dim`、`Txt_Title`、`Txt_R1`〜`Txt_R4`
- 残した（指示どおり触っていない）：残りのよごれの数 `Txt_Dirt`、画面左下の 1P〜4P の順位表

### 朝に確認してほしいこと（追加分）
13. 下水道管のフラグの意味が仕様書と違う（上記）。全員共通の残り時間は作っていない。`CloseIntro` と Tick を仕様書に合わせて直すか、今の作りに合わせて共通の時間表示を作るか、決めてほしい。
14. 右上の `Txt_Time`「のこり N びょう」と `Txt_Dirt`「よごれ N こ」が、右側のプレート（人間4人のときの 2P・4P）に重なる。指示どおり触っていない。どこへ動かすか。
15. `Txt_MyScore`（自分の点数）はプレートと同じ内容なので Collapsed にした。これでよいか。
16. 豆知識をリザルトの右側の札に移した。この置き方でよいか（元の位置は行に重なっていた）。

### 変更したアセット（作業7）
- `/Game/MiniGames/PipeCleaner/UI/WBP_PipeCleanerHUD`（`Plate_L`・`Plate_R` を追加、関数 `UpdatePlate`、Event Tick の先頭に `UpdatePlate` を挿入、`Txt_MyScore` を Collapsed）
- `/Game/MiniGames/PipeCleaner/UI/WBP_PipeCleanerResult`（`Img_ResultBG`、`Ov_Rank0〜3`・`Ov_Player0〜3`・`Ov_Score0〜3`・`Img_Lot0〜3`・`Pnl_Trivia` を追加、`Txt_Trivia` の位置・大きさ・折り返し、Tick の表示処理、上記の Collapsed）
- `Tools/Test/pipe_ui_test.py`（新規・テスト用）

## 0.82 直近の作業（2026-09-27 夜・5）: 作業6 下水道管の改修の設計案（変更なし）

- 計算は `Tools/Race/pipe_plan.py`（ホスト側）。
- 上面図は `Saved/race_course/pipe_top.png`、断面図は `pipe_section.png`、汚れの一覧は `pipe_dirt.json`。

### 1. 管の天井を下げる
- **今のレベルを実測した値：**
  - 本管：内側の半径 1250（壁の板22枚の中心は 1300、板の厚さ 100）、管の中心の高さ 350、天井 1600。床は z=0 で、床の幅は ±1200。
  - 枝管：内側の半径 1000、中心の高さ 600、天井 1600、床の幅は ±800。
  - **以前に試算した値（本管 1250・350、枝管 1000・600）は、今のレベルとすでに同じ。** その値で作り直しても、変わるところは無い（→ 朝に確認 11）。
- 天井を実際に下げる場合の例として、床の幅を変えない最も低い形を計算した。床の端を通る半円で、本管は半径 1200・中心 0（天井 1200）、枝管は半径 800・中心 0（天井 800）。断面図の赤い線。
- **管の形を変えるときに直す必要があるもの（どの値にしても共通）：**
  1. `BP_PipeStraight`（Wall_00〜21）・`BP_PipeBranch`（Wall_00〜23）の壁の板の並び。板の位置・回転・幅を、新しい円周に合わせて置き直す。床 `Floor` の幅も合わせる。
  2. `BP_PipeJoint`（Seg_00〜13）の継ぎ目の輪。今は半径約1240に置いてある。
  3. `BP_Manhole` の開口部：
     - 本管側：`WallMainNeg/Pos_L/R/Top`。今は幅 ±1200・高さ 700 の四角い口で、その上の z 700〜1650 は壁。
     - 枝管側：`WallBranch_L/R/Top`。幅 ±850・高さ 1200。
     - 室の天井 `Ceil_*` は z 1650。管の天井を下げるなら、口の高さと室の天井も合わせる。
  4. 壁に付いた汚れ：油14個が z≈240 にあり、継ぎ目の横の壁面に置いてある。壁が内側へ寄ると、壁に埋まるか浮くので、置き直す。床の汚れ108個は z=0 なので影響しない。
  5. `BlockingWall_StartMargin`（x 550、高さ 2800、幅 2800）。天井より上に出るだけなので、実害は無い。
  6. NavMesh（`NavBounds_PipeCleaner`、z −100〜2500）。形を変えたら作り直す（CPU が `Find Path to Location Synchronously` を使っている）。
  7. PipeVolume（管の中にいるかを判定する箱）という名前の部品は、今のレベルには無い。ロボットの `CurrentPipeYaw` による管の切り替えは、別の方法で行っている。管の形を変えるなら、その判定で使う位置が変わらないかを確かめる。
  8. カメラ（下の計算）。
- **カメラ（SpringArm）の計算：**
  - 設定：支点はロボットの上 350（ロボットの中心 z 70 → 支点 z 420）、腕の長さ 700、下向き 28°、衝突あり（プローブ 60、Camera チャンネル）、遅れ（Lag）あり。
  - カメラの位置：後ろへ 618、上へ 329 で、z≈749。
  - **今の形**：天井 1600 まで 851 空く。壁ぎわ（ロボットが y=±1000）でも、その位置の天井は z 1100 なので当たらない。
  - **半円の例（本管 天井1200）**：
    - 道の中央では 1200−749 = 451 空く。
    - ロボットが壁ぎわ（y=±1000）にいると、その位置の天井は z 663 で、カメラ（749）より低い。プローブが当たって腕が縮む（カメラが支点の方へ寄り、真上に近い低い視点になる）。
  - **半円の例（枝管 天井800）**：中央でも 800−749 = 51 しか空かず、プローブ 60 より狭い。枝管にいる間、腕はずっと縮んだままになる。支点の高さを下げる（例 350 → 200）か、腕の角度を浅くする必要がある。

### 2. ロボットが管の壁を駆け上がる問題
- **再現を試みた（PIE、Lvl_PipeCleaner を直接起動、1秒ごとではなく毎フレーム記録）：**
  - 1P を真横へ押し続けた：y −1040（壁に接した位置）で止まった。z は 70 のまま。
  - 前と横へ斜めに押し続けた（継ぎ目・マンホールを通過）：z は 70 のまま。
  - 4台すべて（CPU を含む）を約20秒記録した：z はずっと 70.0。
  - **いまのビルドでは再現できなかった。**
- **理由：**
  - `BP_CleanerRobot` の Tick の最初で、`SetActorLocation(X, Y, Z=70)`（Teleport、Sweep なし）を毎フレーム行っている。
  - 動きは `FloatingPawnMovement`（重力なし、面の制約なし）。これだけだと、曲がった壁に押し付けたときに斜面に沿って上へ滑る（駆け上がる）作りになっている。それを、Tick で z を戻すことで止めている。
  - 以前の報告は、この z を戻す処理が入る前のものだった可能性がある（→ 朝に確認 12）。
- **対策の案**（今の「毎フレーム z を戻す」を、より確かな方法に置き換える場合）：
  - **A. 見えない壁（BlockingVolume）を、床の端（管の縦の壁）に沿って置く。**
    - 良い点：ロボットの処理を変えずに済む。曲がった壁に触れなくなるので、上に滑ることが起きない。
    - 心配な点：管の数だけ置く必要がある（本管4区間、枝管3本、マンホール）。マンホールの口や枝管の分かれ目で、すき間やでっぱりが出やすい。壁に付いた油（z 240）に届かなくなることがある。
  - **B. `FloatingPawnMovement` の面の制約（`bConstrainToPlane`、法線 Z、高さ 70）を使う。**
    - 良い点：動かす処理の中で高さが固定される。Teleport と違い、Sweep で当たりが正しく解決される。
    - 心配な点：地面の高さが違う場所（将来、段差や坂を作った場合）に対応できない。今は床がすべて z 0 なので問題ない。
  - **C. 今の Tick の z を戻す処理を残し、Teleport をやめて Sweep にする。**
    - 良い点：変更が小さい。
    - 心配な点：動いた後に位置を戻すので、1フレームの間は高い位置で描かれうる。当たった壁の中に押し戻されることがある。
  - **D. `CharacterMovement` に替え、重力をかけて、歩ける斜面の角度を小さく（例 30°）する。**
    - 良い点：曲がった壁は「歩けない斜面」になり、自然に止まる。
    - 心配な点：作り替えが大きい。CPU の動き・カメラ・当たり判定の調整がやり直しになる。
  - 私の案は B（変更が小さく、Sweep で正しく止まる）。

### 3. 汚れの配置の見直し
- **今の汚れ：** 122個、全部取ると 252点。そうじの時間の合計は 181秒。

| 種類 | 数 | 点数 | 時間 |
|---|---|---|---|
| 土砂（Sediment） | 40 | 1 | 1.0秒 |
| 油（Grease） | 44（うち14個は壁 z≈240） | 2 | 1.5秒 |
| ゴミ（Debris） | 26 | 2 | 1.5秒 |
| 木の根（Root） | 12 | 6 | 3.0秒 |

  - 本管に 98個。枝管3本に 8個ずつ。木の根は枝管に多い。
- **出発位置から見た偏り：**
  - 出発位置は、P1 (1200,−600)、P3 (1200,600)、P2 (11400,−600)、P4 (11400,600)。西の端に2人、東の端に2人。
  - 管を4つに分けた点数は、東+Y 81点、西+Y 65点、東−Y 58点、西−Y 48点。
    - 東側（P2・P4）が 139点、西側（P1・P3）が 113点。
    - 一番多い区域と少ない区域で 1.7倍の差がある。
  - 真ん中の枝管（x 6300、−Y、木の根3本）は、P1 と P2 から同じ距離にある。
- **60秒で1人が取れる点数（シミュレーション）：**
  - 速さ 600、汚れから 150 以内でそうじできる、点数÷（移動＋そうじの時間）が大きい順に取る。
  - 1人だけのとき：49〜52点（19〜27個）。
- **4人で取り合ったとき：**
  - 1人 40〜49点（「点数÷時間」の順に取る場合）、または 36〜43点（近い順に取る場合。ゲームの CPU はこちら）。
  - 残るのは 24〜51個（78〜92点）。**取り尽くされない**（そうじの時間の合計 181秒 に移動が加わり、4人×60秒 では足りない）。
- **改善の案：**
  1. 東西・±Y で対称に置く。各区域の点数を同じにする（例：4区域×約50点）。真ん中の枝管の木の根は、2人から同じ距離にあるので、1本ずつ両側の枝管に分ける。
  2. 総量を、4人で8割ほど取れる量に減らす（例：総そうじ時間を 181秒 → 120秒ほど。土砂と油を減らす）。最後まで取り合いが続き、終盤に取り尽くして引き分けになるのも防げる。
  3. 壁の油14個（z 240）を床に下ろすか、届く範囲かを確かめる（1 の対策 A にすると届かなくなる）。
  4. 木の根（6点）は、各プレイヤーから同じ距離に1本ずつ置く（今は西の +Y の枝管に4本が集まっている）。

### 朝に確認してほしいこと（追加分）
11. 管の天井を下げる試算値（本管 1250・350、枝管 1000・600）は、今のレベルと同じ値だった。別の値（もっと低くする）を意図していたか。
12. ロボットの壁の駆け上がりは、いまのビルドでは再現できなかった（Tick で z を 70 に戻している）。まだ起きる状況があれば、どの場面かを教えてほしい。

### 変更したアセット（作業6）
- なし（調査のみ。PIE で一時的に入力を書き換えたが、保存していない）

## 0.81 直近の作業（2026-09-27 夜・4）: 作業5 重機選択画面の調査（変更なし）

### 仕様書 02 の「2. 実装前の確認」6項目
1. **PadNav**：`WBP_Draft` には付いていない。
   - 構成：RootCanvas → MainBox(VerticalBox) → TxtHeader、Row(HorizontalBox) → Txt0〜Txt3。
2. **重機の名前を表示している部品**：`Txt0`〜`Txt3`（TextBlock、26pt、中央揃え、HorizontalBox の Automatic のスロット、Padding 14）。
   - `MainBox` の位置は、アンカー (0.5, 0)、Alignment (0.5, 0)、y=60、Size To Content オン。上部の中央に、4つが横に並ぶ。
   - 中身は `RefreshSlot` が毎フレーム書き換える。
     - 1行目：重機名
     - 2行目：路面との相性の記号（◎○△）
     - 3行目：選んだ人がいれば「Pn も選んだ」
     - カーソルが合っている重機は、文字の色を変えている。
   - `TxtHeader` には「PLAYER n の番　残り n 秒」と出る。
3. **選択の入力の経路**：
   - `BP_RacePC` の Enhanced Input（`IMC_Draft`）：
     - `IA_NavLeft`：Left、Gamepad_DPad_Left、Gamepad_LeftStick_Left
     - `IA_NavRight`：Right、Gamepad_DPad_Right、Gamepad_LeftStick_Right
     - `IA_Confirm`：Enter、SpaceBar、Gamepad_FaceButton_Bottom
   - NavLeft / NavRight は `GS.MoveCursor(±1)`、Confirm は `GS.ConfirmPick` → `ApplyPick(CursorIndex)`。
   - どちらも「今の手番 `PickOrder[CurrentTurn]` が自分か」を確かめてから動く。
4. **4台の重機の画面上の位置**：下の「座標」の節。
5. **ほかのプレイヤーが選んだ重機を選べなくする処理**：無い。
   - `ApplyPick` は `TakenByPlayer[重機]` を上書きするだけなので、同じ重機を何人でも選べる。
   - 表示は、名前の下の「Pn も選んだ」だけ（実際に 1人のときに「P3 も選んだ」「P4 も選んだ」が出ていた。`Saved/MinigameUI_Screens/race_h1_draft.png`）。
   - CPU は `BestFreeMachine` で、空いている重機のうち路面に強いものを選ぶ。
6. **CPU の手番**：演出は無く、すぐに決まる。
   - `StartTurn` で `PickOrder[CurrentTurn] >= NumHumanPlayers`（CPU）なら、その場で `AutoPickForCurrent` を呼ぶ。
   - 人間の手番は `PickTimeRemaining` が 0 になると、自動で選ばれる（`TickDraft`）。
   - 手番の順は `StartDraft` でシャッフルされ、重機選択はレースごとに行われる。

### 座標（1920×1080、ShowroomCam からの投影）
- カメラ：`Cam_Showroom`（タグ ShowroomCam）。位置 (1800, −6000, 470)、pitch −6°、yaw 180°。FOV 90（水平）、アスペクト 16:9 に固定（Constrain Aspect Ratio オン）。
- 重機のメッシュのローカルの境界を、アクターの変換で回してから投影した値（画面の左上が原点、単位 px）：

| 重機（アクター） | 左 | 上 | 右 | 下 | 中心 X | 上端 Y |
|---|---|---|---|---|---|---|
| ダンプトラック（Showroom_DumpTruck、×7） | 126 | 482 | 391 | 750 | 258 | 482 |
| ホイールローダー（Showroom_WheelLoader、×7） | 617 | 507 | 887 | 749 | 752 | 507 |
| ブルドーザー（Showroom_Bulldozer、×6） | 1009 | 517 | 1396 | 745 | 1202 | 517 |
| ロードローラー（Showroom_RoadRoller、×7） | 1407 | 486 | 1926 | 751 | 1667 | 486 |

- 境界の箱の中心を投影すると、X は 287 / 736 / 1184 / 1632 になる。人間1人のときのスクリーンショットでも、ほぼこの位置に映っていた。
- 名前プレート（350×80）を各重機の「真上」に置く場合、プレートの中心 X を上の「中心 X」に合わせ、下端を「上端 Y」より少し上（例：上端 Y − 20）にすると、上の段は y=380〜400 あたりになる。
  - 今の名前の Txt は y≈60〜220 にあり、重機からかなり離れている。
- **ロードローラーの右端は 1926 で、画面の外へ 6px はみ出す。**
- **注意（人間が2人以上のとき）**
  - 重機選択の3D画面は、プレイヤーごとの分割画面それぞれに映る。しかもアスペクト固定のため、左右に黒い帯が入る。例：2人のとき、上下に 960×540 の絵が2つ並ぶ（`race_h2_draft.png`）。
  - 一方、`WBP_Draft` は全員共通の1枚（AddToViewport）。そのため、画面全体の座標に置いた名前プレートは、2人以上のときは重機の上に来ない。
  - 分割画面の中の座標は、表の値を「倍率 s = min(分割画面の幅/1920, 高さ/1080)」で縮めて、分割画面の中央に寄せたものになる。

| 人数 | 分割画面 | 絵の位置と倍率 |
|---|---|---|
| 1人 | そのまま | 表の値のまま |
| 2人 | 上下（1920×540） | 各画面の x=480〜1440、s=0.5 |
| 3人 | 上が1P の全幅、下の段が左右に2つ | 上の段：x=480〜1440、s=0.5。下の段：各 960×540、s=0.5 |
| 4人 | 4分割 | 各 960×540、s=0.5 |

### 朝に確認してほしいこと（追加分）
9. 重機選択で同じ重機を何人でも選べる（選べなくする処理が無い）。仕様書 02 の 5番の決定に使ってほしい。
10. 人間が2人以上のとき、重機選択の3D画面が分割され、全員共通の名前プレートと位置が合わない。重機選択の間だけ分割画面をやめる（1画面にする）か、プレートをプレイヤーごとにするか、決めてほしい。

### 変更したアセット（作業5）
- なし（調査のみ）

## 0.80 直近の作業（2026-09-27 夜・3）: 作業4 レースの UI（仕様書 SourceArt/UI/MinigameUI の 01・04の4章・05）

### 結果：完了
- スクリーンショットは `Saved/MinigameUI_Screens/`（PIE の別ウィンドウ 1914×994 で撮影。タイトルバーの分だけ 1920×1080 より小さい）。

### 実装前に調べたこと
- テクスチャ：`Import_MinigameUITextures.py` で26枚を取り込んだ。サイズはすべて registry と一致した。
  - `T_PipeCleanerBG` は既存のものを上書きした。`T_RaceIntroBG` と `T_MinigameResultBG` は新規。
- `FieldOrder`：StartGame で設定される。実際に走った順は アスファルト → じゃり → どろ → ゆき で、仕様どおり。
- `SpeedMul` の実測値（CDO）。◎＝その路面で最も速い、×＝最も遅い。どの路面も、最速と最遅が1台ずつに決まった。

| 重機 | アスファルト | じゃり | どろ | ゆき |
|---|---|---|---|---|
| ダンプ | 1.00 ◎ | 0.88 | 0.72 × | 0.84 |
| ロードローラー | 0.84 | 1.00 ◎ | 0.78 | 0.78 × |
| ブルドーザー | 0.76 × | 0.86 | 1.00 ◎ | 0.92 |
| ホイールローダー | 0.88 | 0.82 × | 0.84 | 0.96 ◎ |

- 仕様 01 の 2.3 の各場面に当たる処理（`GM` は BP_GM_RaceTest、`GS` は BP_GS_Race）：
  - 説明画面：`GS.IntroActive`
  - 重機選択：`GS.DraftActive`（重機選択はレースごとにある）
  - カウントダウン：`GM.StartRace` から `CountdownWidget` が有効な間
  - レース中：`GM.RaceStarted`
  - 終了：`GM.EndRound` で `RaceStarted` が false になる
  - リザルト：`GS.ResultActive`
- スタートの文字を出す仕組み（仕様 05 の第0段階）：
  - 表示の流れ：`GM.HandleCountdownTick` → `BP_VehicleBase.ShowCaption` → `WBP_RaceCaption.ShowCaption(Message)`
  - `WBP_RaceCaption` の構成：RootCanvas → CaptionOverlay（画面いっぱい）→ CaptionText
  - `BP_GoalTrigger` も、同じ `ShowCaption` で順位（例「2い」）を出している。つまり、スタート以外の表示にも使われている。
  - 透け具合と消え方：不透明度 0.7。1.5秒たったら、Tick の中で 0.5秒かけて薄くし、最後に Collapsed にする。
  - プレイヤーごとに1つずつ（`AddToPlayerScreen`）。PadNav は付いていない。

### 作ったもの・変えたもの
- **全員共通の HUD `/Game/UI/WBP_RaceCommonHUD`（新規）**
  - 構成：RootCanvas → Content → Img_Course / Txt_CourseNo / Img_Time / Txt_TimeRemain（位置は仕様書の表どおり）。
  - Tick で次をする：
    - 表示する条件：RaceStarted かつ、ResultActive・DraftActive・IntroActive のどれでもない。それ以外は Content を Collapsed にする（ウィジェット本体は隠さない）。
    - コースの画像：FieldSurface で選ぶ。
    - 数字：Round＋1。
    - 残り時間：Ceil(RaceTimeRemaining) を整数で出す。
  - `BP_GM_RaceTest.StartGameFlow` の中で、InfoWidget の直後に1回だけ `AddToViewport`（ZOrder 5）で追加する。
- **ポイントプレート `/Game/UI/WBP_PlayerPlate`（新規・両ミニゲーム共通）**
  - 構成：SizeBox(294×100) → Canvas → Img_Plate / Txt_Score（189, 54, 80×28）。
  - 関数 `SetPlate(PlayerIndex, Score)`：配列 `PlateTextures` からそのプレイヤーの色を選ぶ。
- **`WBP_RaceHUD`（既存、プレイヤーごと）**
  - `TxtRating`（相性の文字）と `TxtCount`（残り時間）を Collapsed にした。
  - `CornerCanvas` を追加し、その中に、左上用の組（Plate_L / Img_Affinity_L）と右上用の組（Plate_R / Img_Affinity_R）を置いた。
  - 関数 `UpdateCorner` を Tick の最後で呼ぶ。中身は次のとおり。
    - プレートには、`GS.Points[PlayerIndex]` を出す。
    - 相性バッジは、車の CurrentSpeedMul が「その路面の最速値−0.001」以上なら とくい、「最遅値＋0.001」以下なら にがて、それ以外は ふつう。
      - 最速値・最遅値は `SurfaceBest` / `SurfaceWorst`（値は `Tools/UI/race_affinity.py` が CDO から書き込む。SpeedMul を変えたら再実行する）。
      - 同じ重機を複数のプレイヤーが選べるので、場にいる車だけでは比べられない。そのため、4台の値の表を使う。
    - 左右の判定：分割画面の左上の点を画面の座標（LocalToViewport の PixelPosition）に直し、X が画面の幅の半分以上なら右側とする。右側なら右上の組を、左側なら左上の組を見せる。
- **`WBP_RaceInfo`**：`TxtRound`（「3回戦中 N回目」）、`TxtField`（路面の名前）、`PointsRow`（全員の点数）を Collapsed にした（削除はしていない）。
- **`WBP_RaceCaption`（スタートの表示）**
  - `Img_Start`（T_Race_Start、480×127、中央、初期値は Collapsed）を CaptionOverlay に追加した。
  - `ShowCaption` の中で、Message が「スタート」のときだけ `Img_Start` を出して文字を隠す。それ以外（順位の字幕など）は、今までどおり文字を出して画像を隠す。
  - 表示・不透明度・消え方のノードの対象を CaptionText から CaptionOverlay に替えた。仕組みと値は変えていない。
- **`BP_GS_Race`**：関数 `ComputeFinalRanks` を追加した（`FinalRanks` にプレイヤーごとの最終順位 0〜3 を入れる）。
  - 決め方は `FinishMiniGame` と同じ：合計点 → 最後のレースの着順 → くじ。
- **`WBP_RaceResult`**
  - `ResultBoard`（C++ の旧ボード）と、旧 BgImage・TxtTitle・TxtP1〜4 を Collapsed にした。
    - ResultBoard は、実行中に自分を HitTestInvisible に戻して、順位の文字「4い」が透けて見えていた。そのため Tick でも毎フレーム Collapsed にしている。
  - `Img_ResultBG`（T_MinigameResultBG）を画面いっぱいに置き、各行に Ov_Rank / Ov_Player / Ov_Score / Img_Lot を置いた。
    - 位置は背景に対する割合（アンカー）で指定したので、16:9 でない画面でも背景とずれない。
  - Construct の流れ：`ComputeFinalRanks` → `MarkLotTies` → 各行に「NP」（CPU なら「（CPU）」を付ける）、「N てん」、くじバッジ（DecidedByLot）を入れる。
- **`BP_GM_RaceTest`**
  - (a) の Branch（§0.79）。
  - WBP_RaceCommonHUD の追加。
  - リザルト画面の AddToViewport の ZOrder を 0 → 100 にした。
- **使ったツール**：`Tools/UI/mgui.py`（UMG の配置）、`Tools/UI/race_affinity.py`。

### 確かめたこと（人間1人・2人・3人・4人）
- 全員共通の HUD：
  - 1つだけ出る。重機選択とリザルトでは出ない。
  - カウントダウン中は 35 のまま止まる（コース表示は次の路面になっている）。
  - コースの数字と路面は、4レースとも正しかった。
- プレートと相性バッジ：各プレイヤーの画面に1つずつ、プレイヤーの色で出た。4人のときは、右側の2画面では右上に出た。
  - 相性バッジは、1人のときの2レース（ブルドーザー×アスファルト＝にがて、ロードローラー×じゃり＝とくい）で表と一致した。
  - 2〜4人のとき（アスファルト）も、4種の重機すべてで一致した。
- 人間3人のときの分かれ方：1P が上の段いっぱい、2P が左下、3P が右下。
  - 右上の角にプレートを置いたのは 3P だけ（右下の画面の右上）。
  - 画面全体の右上の角には、何も置かれない（1P の画面が全幅なので、左上に置かれる）。
- スタートの画像：画面の中央に1つ出る。文字は同時に出ない。透け具合 0.7 と、1.5秒＋0.5秒で消える点は今までどおり。消えたあとは Collapsed になる。
  - 順位の字幕（例「2い」）は、今までどおり文字で出る。
  - スタートの瞬間の画面は、1人のときだけ撮った。2〜4人のときも、同じウィジェットが各画面に1つずつ出る仕組み（撮影はしていない）。
- リザルト：
  - 行・順位・プレイヤー表記・てん が背景の枠に収まった（`race_h4_result.png`）。
  - 同点で最後のレースの着順もない状態を作ると、くじバッジが同点の3行に出た（`race_result_lottery_badges.png`）。
- 数字が枠からはみ出していないこと、画像の角に四角い枠が出ていないことを、スクリーンショットで確認した。

### 気づいたこと（朝に確認してほしいこと・追加分）
6. 人間の数より少ない人数分しかプレートが出ないため、CPU の点数はレース中どこにも表示されなくなった（`WBP_RaceInfo` の全員の点数を Collapsed にしたため）。これでよいか。
7. レースのくじバッジが出るのは、最後のレースで着順が付かなかった場合だけ。レースは時間切れでも全員に着順が付くので、実際のプレイではまず出ない。
8. 3人のときの右上の角：画面全体の右上の角にはプレートが来ない（上の画面は 1P の全幅）。この置き方でよいか。

### 変更したアセット（作業4）
- 新規：`/Game/UI/WBP_RaceCommonHUD`、`/Game/UI/WBP_PlayerPlate`
- 新規（取り込み）：`/Game/UI/Minigame/` の T_* 23枚、`/Game/UI/T_RaceIntroBG`、`/Game/UI/T_MinigameResultBG`
- 上書き（取り込み）：`/Game/MiniGames/PipeCleaner/UI/T_PipeCleanerBG`
- 変更：`/Game/UI/WBP_RaceHUD`、`WBP_RaceInfo`、`WBP_RaceCaption`、`WBP_RaceResult`、`/Game/Blueprints/BP_GS_Race`（ComputeFinalRanks・FinalRanks・ScratchRank）、`BP_GM_RaceTest`（CommonHUD の追加・リザルトの ZOrder）

## 0.79 直近の作業（2026-09-27 夜・2）: CPU の時間切れの修正（(a)＋(c)）、ヒントの数値照合、作業3（障害物を大きくする案）

### 修正1：CPU の時間切れ（(a) と (c)。(b)(d) はしていない）
- (a) 残り時間はカウントダウンが終わってから減らし始める（4コース共通）。
  - 変更は `BP_GM_RaceTest` の EventGraph。`Tick → HandleCountdownTick → TickRace` の間に `Branch(IsValid(CountdownWidget))` を入れ、false のときだけ `TickRace` を呼ぶ。
  - `CountdownWidget` は、カウントダウン中だけ有効になる。`StartRace` から、同じフレームの中で作られる。そしてカウントダウンが 0 になったら、`HandleCountdownTick` が外して None にする。
  - カウントダウン中は `RaceTimeRemaining` が 35 のまま止まる（仕様書 01 の 2.3 と一致）。
  - 実測では、タイマーが減り始めてから CPU が動き出すまでが 3.2秒 から 0.23秒 に縮んだ。
- (c) 関門Bの手前で CPU を早めに左へ寄せる（泥・砂利）。
  - `AvoidHint_*_2`：(6650, C+2868, yaw 42.4, SafeOffset 0) → (6250, C+2500, yaw 42.74, SafeOffset +1400)。車の中心 X 5000 で発動する。
  - `AvoidHint_*_3`：SafeOffset を +1400 → +1600。
  - `Tools/Race/course_s_items.py` の HINTS も更新した。
- 修正後の確認：人間1人・CPU3人で5シリーズ。泥・砂利の S字は計10レース（CPU 30走）。
  - 時間切れは 1回（シリーズ5の砂利の P4。X 9553 までで時間切れ）。途中で3秒以上止まった場面は 0回。
  - ほかの29走はすべて時間内。遅い走りは 29.0 / 29.2 / 31.1 / 32.0 / 33.9 / 34.3秒（タイマー開始から。カウントダウンは含まない）。
  - 結果は `Saved/race_course/s_check_fix_1..5.json`。
  - 修正前（§0.78）は27走中3回が時間切れで、うち1回は関門Bでの詰まりだった。

### 修正2：ヒントの数値の照合
- アスファルト・雪の16個：「SafeOffset＋中心 Y」が SafeY と一致した（16/16）。
- 泥・砂利の元の16個（S字にする前）：
  - 泥は `mud_before_s.json` の SafeY と、8/8 一致した。
  - 砂利は `widen_backup.json` の拡幅前の SafeY を拡幅の式（26000＋(SafeY−9000)×2）で換算した値と、8/8 一致した。
- いまの泥・砂利の6個は S字用に置き直したもので、SafeY は使っていない（古い値のまま残っている）。

### 岩の向き
- S字の岩14個は 0° のまま（指示どおり）。

### 作業3：障害物を大きくする案（レベルとアセットは変更していない）
- 計算は `Tools/Race/obstacle_plan.py`、結果は `Saved/race_course/obst_plans.json`。
- 上面図は `Saved/race_course/obst_A.png` / `obst_B.png` / `obst_C.png`（今のレベルは `obst_now.png`）。
- 車の幅は300（当たり判定 700×300）。「比」は、そのすき間の幅を車の幅で割った値。
- 難しさは「各列で通れるすき間の幅」で比べた。

**道幅を広げる前と今（直線コース、各列の通れるすき間）**

| 列 X | 広げる前 | 今 |
|---|---|---|
| 3000 / 9600 | 814・429・814（最大 2.71倍） | 1714・1029・1714（5.71倍） |
| 5200 / 7400 | 814・1414（4.71倍） | 1714・2914（9.71倍） |
| 5800 / 7800 | 2014（6.71倍） | 4114（13.71倍） |

今は、広げる前の約2倍の余裕がある。

**直線コース（アスファルト＝ひび割れ、雪＝雪の山）**
- 置き方：列の X は今のまま。すき間の中心を、広げる前の位置（今の半分）に置く。すき間以外は、障害物を横にだけ伸ばしてふさぐ。
- 雪も、アスファルトと同じすき間の形にする。雪の山を回転させない（向き 0°）。雪だるま（動く障害物）は今のまま。
- すき間の中心を今の位置（2倍）にした案も試した。列と列の横のずれが2倍になり、CPU のハンドルでは曲がりきれなかったので、採らなかった。
- この置き方では、CPU のスタート位置とヒントの横の位置も、広げる前の位置（今の半分）に戻す必要がある。

| 案 | すき間（列 3000 / 5200 / 5800） | 最大の比 | 障害物の大きさ（横の倍率） | CPU（9通り） |
|---|---|---|---|---|
| A 広げる前と同じ | 814・429・814 / 814・1414 / 2014 | 2.71〜6.71 | 真ん中 ×1.0、両側 ×7.0〜9.3 | 接触なし |
| B 少し難しい（すき間×0.9） | 733・386・733 / 733・1273 / 1813 | 2.44〜6.04 | ×1.4〜9.9 | かするだけ（めり込み 最大12〜14） |
| C 少しやさしい（壁側のすき間を外へ25%広げる） | 1018・429・1018 / 1018・1768 / 2518 | 3.39〜8.39 | ×1.0〜9.3 | 接触なし |

- C で、すき間をその中心から広げると、間の障害物（幅171）が消えて1本の広いすき間になる。そこで C は、壁側のすき間だけを外側へ広げた。
- 雪の横の倍率は、A が ×0.62〜5.79、B が ×0.85〜6.15、C が ×0.62〜5.79。

**S字のコース（泥・砂利）：関門を大きな岩3個にする**
- 小さな岩7個の列に代えて、関門ごとに大きな岩3個を置く。
- 岩の間は150空ける。車（幅300）は通れない。内側の壁との間も150空ける。
- 岩の向きは道の向きにそろえる。大きさは縦横とも同じ倍率にする。

| 案 | 外側のすき間 | 比 | 岩の倍率 | 岩の中心（泥、X, Y） | CPU のヒント（発動する車の中心 X → SafeOffset） | CPU（9通り） |
|---|---|---|---|---|---|---|
| A | 1400 | 4.67 | ×4.87（838×984） | 関門A (3071,16145) (3670,15183) (4269,14221)／関門B (9429,16855) (8830,17817) (8231,18779) | 800→−1700、5300→+1700、6400→+1700 | 接触なし（壁まで最小362） |
| B | 1200 | 4.0 | ×5.2 | 関門A (3088,16117) (3723,15098) (4357,14079)／関門B (9412,16883) (8777,17902) (8143,18921) | 800→−1800、5300→+1800、6400→+1800 | 接触なし（壁まで最小262） |
| C | 1800 | 6.0 | ×4.21 | 関門A (3036,16202) (3564,15353) (4092,14504)／関門B (9464,16798) (8936,17647) (8408,18496) | 800→−1500、5300→+800、7200→+1500 | 接触なし（壁まで最小569） |

- 砂利は Y に +12000。
- A のすき間（1400）は、広げる前の直線コースで最大のすき間の中央の値（1414）に合わせた。
- すき間を 800 や 640 にすると、CPU が外側の壁ぎわを通ることになり、関門の岩にぶつかった（シミュレーション）。
- A・B・C のどれでも、S字を直線で近道できる線は0本（今のレベルと同じ）。
- 900 の速さでゴールまで 18.2〜19.7秒 と見込まれる（カウントダウンを除く）。

**シミュレーションの前提**
- 車はゲームと同じハンドルの式で動かす。ヒントは箱に入った瞬間に目標が切り替わる（ゲームの OnBeginOverlap と同じ）。
- 当たりは長方形どうしの重なりで判定した。
- スタート位置は −300 / +300 / +900（直線コースはその半分）、速さは 900 / 1100 / 1600。
- 今のレベル（今の障害物と今のヒント）で同じシミュレーションをすると接触0で、実際の走りと合っている。
- 車どうしの押し合い、減速、雪だるまは入っていない。

### 朝に確認してほしいこと（追加分）
4. 修正後も時間切れが1回残った（砂利、CPU 30走中1回）。止まったのではなく遅かっただけなので、作業は止めずに進めた。対策が要るか。
5. 作業3の直線コースの案は、CPU の走る位置（スタートとヒント）を道幅を広げる前の位置に戻すことが前提。道が広がったのに走る場所は同じ、になってよいか。

### 変更したアセット（この節）
- 修正1 (a)：`/Game/Blueprints/BP_GM_RaceTest`（EventGraph に Branch と IsValid と CountdownWidget の読み取りを追加）
- 修正1 (c)：`/Game/Maps/Lvl_RaceTest` の `AvoidHint_Mud_2/3`・`AvoidHint_Gravel_2/3`
- 作業3：変更なし（ツールと画像のみ）

## 0.78 直近の作業（2026-09-27 夜）: 重機レース 第3段階B（パート1の小修正4件＋S字）— CPU の時間切れで全作業を停止

### 状況
- パート1（4件）：完了・確認済み。
- パート2（S字）：泥・砂利とも作った。当たり判定・カメラ・つなぎ目の確認は通った。
- CPU の完走の確認が通らなかった。S字のコースで CPU 27走中3回が時間切れになり、そのうち1回は関門Bの岩で詰まった。
- 夜の指示「S字の確認のどれかが通らなかったら全部の作業を止める」に従い、ここで止めた。作業3（障害物を大きくする案）と作業4（レースUI）は手を付けていない。
- レベル `Lvl_RaceTest` は、泥・砂利とも S字にした状態で保存してある。元に戻す手順は下の「元に戻すとき」を参照。

### パート1：小修正4件（完了）
1. 同点のくじ引き
   - `BP_GS_Race` と `BP_GS_PipeCleaner` に `LotNumbers`（float 配列）と `DecidedByLot`（bool 配列）を追加。関数 `DrawLots` と `MarkLotTies` も追加した。
   - くじはミニゲームの開始時に1回引く（レースは StartGame、下水道管は InitScoring）。
   - 下水道管の `IsBetterThan` は、スコア → 時間 → くじの順で比べる（以前の「番号の小さい方」をくじに置き換え）。
   - レースの時間切れの順位（`ForceFinishRemaining`）は、X → くじの順。X の比較は NearlyEqual（0.5）で、変数 `ForceBestIdx` を追加。
   - レースの最終順位（`BP_GM_RaceTest.FinishMiniGame`）は、合計点 → 最後のレースの着順 → くじの順。
   - `DecidedByLot` は、最終順位をくじで決めたときだけ、同点グループ全員を true にする。MinigameFinalOrder には入れていない。UI もまだ無い。
   - 確認：人間4人が何もしない状態で、各ミニゲーム5回ずつ試した。
     - レースの1位は P4、P1、P2、P4、P2。下水道管の1位は P2、P1、P2、P1、P1。どの回も順位がくじの小さい順と一致した。
     - `by_lot` は、下水道管がすべて true、レースがすべて false。
   - レースの合計点をわざと同点（10,10,10,10）にした試験：最終順位 [4,2,3,1] は最後のレースの着順 [3,1,2,0]+1 と一致した。くじの順（3,1,4,2）ではない。`by_lot` はすべて false。
   - 試験のために書き換えた値は元に戻した。
2. `Lvl_RaceTest` のスタート・ゴール・レーンの線 11本
   - Z スケールを 0 → 0.01 にした（NoCollision はそのまま）。
   - 泥・砂利のゴール線を動かした後も 0.01 のままであることを確認した。マップチェックは 0/0。
3. `M_CleanerRobot`（MI_RobotBody_P1〜P4 の親）
   - Used with Nanite をオンにした。色は変わっていない（スクリーンショットで確認）。
   - この親を使う MI は P1〜P4 の4つだけ。
4. CastFailed に赤い PrintString（画面とログ、10秒）を17か所に付けた。流れは変えていない。
   - `BP_GM_RaceTest`：EventGraph（GS_Race／GameInstance）、ReportResult（GI）、EndRound・EnsurePlayer・SpawnVehicleForPlayer（BP_RacePC）
   - `BP_GoalTrigger`（GS_Race）
   - `BP_RacePC` ×3（GS_Race）
   - `BP_VehicleBase`（PlayerController）
   - `BP_CleanerRobot`（PC、GS_PipeCleaner）
   - `BP_Dirt_Base`（GS）
   - `BP_GM_PipeCleaner`（GS、GI）
   - `WBP_RaceIntro`（GS）
   - 付けていないもの：表示だけのウィジェットの Cast、孤立した CleanerRobot の Cast、重機かどうかを見分けるための Cast。

### パート2：S字（途中で停止）
- ステップ1：新しい BP `/Game/Blueprints/BP_RaceCourse` を作った。
  - 中身：スプライン CenterLine／WallL／WallR、関数 `GetCenterAtX(X)→CenterY, RoadYaw`、`BuildAlong`（スプライン沿いに SplineMesh を並べる）、コンストラクションスクリプト。
  - 4コースに1つずつ置いた：`RaceCourse_Asphalt/Snow/Mud/Gravel`、位置 (0,C,0)、タグは路面名。
- ステップ2：CPU の式を変えた。
  - `BP_VehicleBase` に Course・TargetOffset・CourseCenterY・CourseRoadYaw と `SetTargetOffset` を追加。
  - ハンドル = (CenterY+TargetOffset−Y)×Gain − NormalizeAxis(Yaw−RoadYaw)×Damp。
  - `SetCPU` は TargetOffset = Y − CenterY。`SpawnVehicleForPlayer` がタグで Course を渡す。
  - `BP_AvoidHint` に SafeOffset を追加し、SetTargetOffset を呼ぶようにした。
  - レベルの32個のヒントを SafeOffset = SafeY − C で移した。
- ステップ3：アスファルト・雪の走りを変更前後で比べた（CPU の速さの乱数を 0.9 に固定）。
  - 変更前と変更後の位置の差は最大 670。ただし変更前どうしでも、2回走らせると 388〜576 ずれる。
    - 原因：開始が実時間の瞬間で決まり、最初に動くフレームが 0.1〜0.2 ずれる。それが車どうしの接触で大きくなる。
    - 固定フレームレートでも直らなかった（試して元に戻した）。
  - 代わりに、実機で「式の中身」を確かめた。CPU 17,973 フレームすべてで CenterY が C そのもの、RoadYaw が 0 だった。直線では式が変更前と同じになる。
  - 変更前後の差は、変更前どうしの差と同じ大きさなので、移し方の誤りではないと判断した（→ 朝に確認 1）。
- ステップ4：泥と砂利を S字にした。
  - CenterLine 51点（302 間隔）、壁は中心から ±2425 の平行曲線、SplineMesh 200本（路面・アーチ・左右の壁）。
  - 岩は14個（8個を動かし、6個を複製）。ヒントは3個に減らし、道幅いっぱいの箱を道の向きに回した（残りは削除）。
  - 旧 Road・Wall_L・Wall_R・Arch を削除。ゴール側6個を Y +5000 に動かし、FieldBox を広げた。
- 制限時間：`BP_GS_Race.RaceTimeLimit` を 25 → 35 にした。ほかに書き換えている所は無い（読んでいるのは BeginRaceTimer の Get だけ）。GraceSeconds は変えていない。
- 確認の結果：
  - 当たり判定（`race_s_check.wall_sweep`）：泥・砂利とも合格。
    - 13か所で、車を道の中心から左右の壁へスイープさせた。車の角は、壁の内側の面の 4〜10 手前で止まった（すり抜けなし）。
    - 上にスイープさせると z 1830 でアーチに止まった。
  - カメラ（`cam_probe`、35の姿勢）：泥・砂利とも合格。
    - 壁を背にするとアームが 1200 → 382〜387 に縮み、カメラは壁の面から 24〜29 で止まった。
    - ニアクリップ面の余裕は最小 31。支点からカメラまでの線は、どの姿勢でも壁を通り抜けていない。
    - トレースを止めたのは `BP_RaceCourse`（曲げた壁）自身。
  - つなぎ目：コースの中からのスクリーンショット（直線部と曲がり角）と上からの図で、すき間や光漏れは無かった。
  - CPU の完走：不合格。人間1人・CPU3人で、S字のレースを合計9回（CPU は27走）。時間は GO（CPU が動き出した時点）からの秒数。
    - 泥（石・砂利がまだ直線だったとき）3回：全員完走。GO からの時間は 11.6〜22.4。
    - シリーズ1：砂利 14.1 / 15.8 / 19.2、泥 14.7 / 16.0 / 17.1。
    - シリーズ2：砂利 12.7 / 15.1 / 30.5、泥 17.1 / **時間切れ** / **時間切れ**。
      - P3 は関門Bの左端の岩（8368, 18560）の手前、(7903, 18489) で 6.2秒と 5.5秒止まり、X 7910 まで。P4 は X 9053 まで。
    - シリーズ3：砂利 15.9 / 20.8 / **時間切れ**（X 10927 まで）、泥 13.7 / 15.2 / 30.1。
    - 3回目のレースでは時間切れぎりぎり（33.3 と 33.8、タイマー開始から）もあった。
    - 直線のコース（アスファルト・雪）の CPU は、どれも GO から 24.5 以内に完走した。
  - 考えられる原因（調べただけで、何も直していない）：
    1. 制限時間の中にカウントダウンが入っている。
       - タイマーはカウントダウンの前から減り、CPU が動き出すのはその 3.2秒後。実際に走れるのは 35 − 3.2 = 31.8秒で、時間切れの車はちょうど GO から 31.8 で止められていた。
       - これは S字以前からの仕様。
    2. S字はスタートからゴールまでの道のりが 13195 で、直線の 11600 より 13.8% 長い。遅い CPU は直線でも 24秒台かかるので、S字では 31.8秒ぎりぎりになる。
    3. 関門Bでの詰まり。
       - 設計のシミュレーション（`s_design.py sim`）では、岩との間は最小 565 空くはずだった。
       - 実機では、ヒント3（SafeOffset +1400）で左へ寄り切る前に左端の岩の角に当たった。
       - シミュレーションは1台だけで、速さ一定。3台が同じ SafeOffset に集まって押し合うことと、泥の減速は入っていない。

### 元に戻すとき
- 泥：`Saved/race_course/mud_before_s.json`。砂利：`gravel_before_s.json`。
  - どちらも元の Road・Wall・Arch・ゴール側・岩8個・ヒント8個・FieldBox の位置・スケール・マテリアル・SafeOffset が入っている。
- 変更後の値は `s_items_Mud.json` と `s_items_Gravel.json`。
- S字をやめるだけなら：`RaceCourse_Mud/Gravel` の bBuildMeshes を false にし、`course_place.place_all()` で直線に戻す。そのうえで上の json から削除したアクターを置き直す。

### 作ったツール
- `Tools/Race/course_place.py`
  - `make_s(surf, mat)`：初回は壁のスプラインが 2点に戻されるので、自動で書き直してもう一度組み直す。
- `Tools/Race/course_s_items.py`：S字に合わせてゴール側・岩・ヒント・FieldBox を動かす。
- `Tools/Test/race_s_check.py`
  - レース中に毎フレーム、車の角と壁の内側の面との正確な距離、止まった時間、Z を記録する。
  - `wall_sweep`、`cam_probe`、`auto_series(n)`（盤面から自動でレースを n 回繰り返す）。
- `Tools/Test/pie_status.py`：PIE の状態を1秒ごとに `Saved/race_course/pie_status.txt` に書く（ホストのシェルで待つため）。
- 結果：`Saved/race_course/s_check_g_1..3.json`、`s_check_series3.json`、`traj_*.json`、`shadow_after1.json`。

### 朝に確認してほしいこと
1. アスファルト・雪の変更前後の比較
   - 位置は最大 670 ずれた。ただし、変更前どうしでも 388〜576 ずれるので、差の大きさで「同じ」とは言えない。
   - 代わりに、式の入力が変更前と同じになることを実機の値で確かめて進めた。この判断でよいか。
2. CPU の時間切れの直し方。どれにするか。
   - (a) タイマーをカウントダウンの後から減らし始める（BP_GS_Race の BeginRaceTimer の開始時刻を変える。直線コースにも効く）。
   - (b) 制限時間をさらに延ばす（例 38〜40秒）。
   - (c) 関門Bのヒントを手前に移す、または SafeOffset を +1600 にして、早めに寄せる。
   - (d) S字の横ずれ（5000）を小さくする。
   - 私の案は (a)＋(c)。(a) だけでも、時間切れ3回のうち2回（GO から 31.8 で止められた分）は時間内に入る見込み。ただし関門Bの詰まりは (c) が無いと残る。
3. 岩の向き：S字の岩14個は向きを 0° に揃えた。以前はランダムな向きだった。見た目のためにランダムに戻すか。

### 手を付けていない作業（夜の指示の「全部止める」に従った）
- 作業3（障害物を大きくする案）、作業4（レースUI）、作業5（重機選択画面の調査）、作業6（下水道管の改修の設計案）、作業7（下水道管のUI）、作業8（効果音の場所の調査）、作業9（通しテストプレイ5回）。
- 作業3・5・6・8は変更をしない調査で、S字の結果とは切り離せる。止める決まりを緩めてよければ、すぐに始められる。

### 変更したアセット（作業ごと）
- パート1-1（くじ）：`/Game/Blueprints/BP_GS_Race`、`BP_GM_RaceTest`、`/Game/MiniGames/PipeCleaner/…/BP_GS_PipeCleaner`
- パート1-2（線の Z スケール）：`/Game/Maps/Lvl_RaceTest` の線11本
- パート1-3（Nanite）：`M_CleanerRobot`
- パート1-4（CastFailed のログ）：`BP_GM_RaceTest`、`BP_GoalTrigger`、`BP_RacePC`、`BP_VehicleBase`、`BP_CleanerRobot`、`BP_Dirt_Base`、`BP_GM_PipeCleaner`、`WBP_RaceIntro`
- パート2（S字）
  - 新規：`/Game/Blueprints/BP_RaceCourse`
  - 変更：`BP_VehicleBase`（CPU の式・Course・SetTargetOffset。以前の ShowGoalCelebration の Pawn Ignore も含む）、`BP_GM_RaceTest`（SpawnVehicleForPlayer で Course を渡す）、`BP_AvoidHint`（SafeOffset）、`BP_GS_Race`（RaceTimeLimit 35）
  - レベル `Lvl_RaceTest` の変更
    - RaceCourse を4つ追加
    - ヒント32個の SafeOffset を設定（泥・砂利の分は、その後3個ずつに減らした）
    - 泥・砂利の旧 Road・Wall_L・Wall_R・Arch とヒント5個ずつを削除
    - 岩を6個ずつ追加
    - ゴール側6個・岩・ヒント・Field を移動（前後の座標は `Saved/race_course/s_items_*.json`）
- `Config/DefaultEngine.ini` は、固定フレームレートを試した後、バックアップから元に戻した（差分なし）。

## 0.77 直近の作業（2026-09-26）: 重機レース 第3段階A（S字の設計案のみ、何も作っていない）

- 設計の計算は `Tools/Race/s_design.py`（ホスト側の Python）。
  サブコマンド：`stats`、`lines`（近道の数）、`check`、`robust`（障害物を±100ずらして近道を数え直す）、`sim`（CPU の走り）、`draw`。
  上面図は `Saved/race_course/s_design_Mud.png` と `s_design_Gravel.png`。
- 案の中身：
  - 障害物は岩を14個。関門A（X 4000、道の中心からのずれ d −300〜+2100、1つ目のカーブの内側）に7個、関門B（X 8500、d −2150〜+250、2つ目のカーブの内側）に7個。
  - ヒントは SafeOffset（道の中心からの横のずれ）で持つ。車の中心 X が 800 で −1400、5400 で 0、6400 で +1400 に切り替える。
  - CPU のハンドル = Clamp((CenterY(X)+TargetOffset−Y)×SteerGain − (Yaw−RoadYaw(X))×YawDamp, −1, 1)。
- 懸念：
  - S字の区間は道が長くなり、CPU のゴールまでの時間が約25%延びる。今の制限時間（約25秒）では時間切れが増える見込み。
  - カーブの内側 1800 を通る道筋は半径 1128 になり、最高速のままでは曲がれない（中心線なら 2928）。

## 0.76 直近の作業（2026-09-26）: ゴールした車の当たり判定 ＋ ミニゲームのエラーチェック（調査のみ）

- `BP_VehicleBase::ShowGoalCelebration` の先頭に処理を追加：`GetComponentsByClass(PrimitiveComponent)` → ForEach → `SetCollisionResponseToChannel(Pawn, Ignore)`。
  ゴールした時とタイムアウトの両方の経路がここを通る。ほかのチャンネルは不変。
  - `Tools/Test/race_series.py`：毎フレーム「ゴール済み=Ignore／未ゴール=Block」を検査する。3回×4レースで違反は0件。
  - CPU の時間切れは36回中2回。どちらもふさがれたのではなく、遅くて時間内に届かなかった（1回は位置を記録していないため原因は不明）。
- 重機選択画面のカメラは BP_RaceCamera ではない。タグ `ShowroomCam` の CameraActor で、位置 (1800,−6000,470)、yaw 180、pitch −6、水平画角 90、16:9 固定。
  今回足したものは画角の外で、いちばん近いスタート側のふたで 0.8° 外れている。
- ミニゲームの往復を確かめるツール：`Tools/Test/mini_check.py`（`arm` / `land_minigame` / `set_humans` / `report`）。
  盤面からの往復を13回行い、報酬・音・その後の進行はすべて正常だった。
- 見つかった問題（未修正）：
  - `UDoborokuGameLibrary::GetBoardHumanPlayerCount` が `Clamp(Humans,1,4)` なので、人間0人でも1Pが人間扱いになる。
  - `WBP_RaceInfo` の「3回戦中」が固定の文字で、実際は4レースある。
  - 下水道管の分割画面では、共通の表示が人数分重複する。
  - 同点は番号の若い順で決まるので、全員0点でも1Pが1位の報酬を得る。
  - Map Check：ライン類の DrawScale Z が 0 で11件。
  - `Town_AmbientTraffic` が削除済みの街路5枚を参照している。

## 0.75 直近の作業（2026-09-26）: 重機レース コース改修 第2段階（道幅2倍・アーチ天井など）

- 並べ直し：`Tools/Race/course_widen.py`（`plan()` / `apply()` / `restore()`）。道の内幅 ±2400、中心 Y はアスファルト 0 / 雪 7000 / 泥 14000 / 砂利 26000。
  118アクターを移動。障害物・ヒントの横の位置は2倍、SafeY = 新中心 + (元SafeY − 元中心)×2。FieldBox / GoalBox の Y は 2400。床は Y −3500〜35000。
  移動前の座標は `Saved/race_course/widen_backup.json`。
- 雪だるまの `OscillationRange` 600→1200。インスタンスでは編集不可なので、`BP_MovingObstacle_Snowman` の BP デフォルトを変更。
- 天井：`Ceiling_Asphalt/Mud/Snow/Gravel` を削除。`Arch_<コース>`（SM_RaceArch_1000、X −1600、X スケール 15.1）と、`ArchEndCap_<コース>`（X 13475）・`ArchStartCap_<コース>`（X −1650）を置いた。
  スタート側は開いていたので `StartWall*`（X −1650..−1600、Z 0..800）も追加。コリジョン BlockAll、影なし、マテリアル MI_Wall。
- `M_GoalChecker` の TexCoord VTiling 12→24（MI_GoalChecker と MI_GoalChecker_Snow の2つだけが使う）。
- `BP_GM_RaceTest::ForceFinishRemaining`：先頭に ForLoop を追加。まだゴールしていない車のうち X が最大のもの（`ForceBestVehicle` / `ForceBestX`）を1台ずつ登録し、お祝いを出す。
  そのあとは元の ForEach で入力を止める処理が走る。強制タイムアウトで確認：X 10919 / 9445 / 3000 → FinishOrder [3(既にゴール), 2, 1, 0]。
- 色：`MI_Obstacle_Snowman` の TintColor (0.8,0.22,0.1)→(0.8,0.8,0.8)、`MI_Obstacle_Snow` の TintColor (0.26,0.36,0.58)→(0.55,0.55,0.55)。
  親・岩・ひび割れ・ライトは不変。画面の RGB：雪だるまの体 (243,157,113)→(240,237,235)、雪の障害物 (180,201,226)→(222,224,229)、雪の道 (247,246,245)。
- カメラ（`Tools/Test/race_cam_test.py` を新しい幅とアーチに合わせて更新）：第1段階の対策は保たれている。
  - 壁から200で横を向くと、アームは 1°あたり最大 114.3 縮む（第1段階と同じ）。Y −1000 ではどの向きでも縮まない。
  - アーチまで最小 220。
- 未解決：CPU2（ブルドーザー）が4コースとも時間切れ。先にゴールしてゴールライン上に止まった CPU（同じ車線、SafeY +1800 側）に、ちょうど 702 後ろでふさがれている。
  古い道幅でも同じ仕組みなので既存の不具合の可能性が高い（未確認）。直し方は未決定。
- 人間1人と人間4人で4レースずつ最後まで走行し、ボードへ戻ることを確認。

## 0.74 直近の作業（2026-09-26 深夜）: 重機レース コース改修 第1段階（カメラの壁抜け対策）

仕様書 `Docs/ミニゲーム関連/重機レース/仕様書/RaceCourse_Spec.md`。第0段階の調査結果は同じ日の会話の報告にある（コースは Y=0 アスファルト / 3000 泥 / 6000 雪 / 9000 砂利）。
- `BP_VehicleBase` の SpringArm：`bDoCollisionTest`=true、ProbeSize 12→25（ProbeChannel は元から Camera）。4種の子クラスは SpringArm を上書きしていない。
- Camera チャンネルだけを Ignore にした（他のチャンネルは不変）：`BP_VehicleBase.CollisionBox`（プロファイル名は Pawn→Custom、ObjectType は Pawn のまま）、
  4種の子クラスのコリジョン付きメッシュ（BodyMesh・CabMesh・車輪・ブレード等。これが Block のままだと後ろの重機にカメラが寄る）、
  `BP_RaceObstacle.CollisionBox`、`BP_MovingObstacle_Snowman.CollisionBox`、**`Lvl_RaceTest` に置かれた障害物・雪だるま34個のコンポーネント**
  （レベルのインスタンスが値を保存していて、BP を変えても反映されなかった）。壁・天井・EndWall は Block のまま。
- PIE 確認（`Tools/Test/race_cam_test.py`）：第0段階の4つの状況を含む10通りで、カメラは壁の内側（壁まで 25＝Probe）、ニアプレーンの四隅も壁の内側（最小 22.9）。
  障害物の真後ろ・真横、ほかの重機が 500〜1000 後ろでもアームは 1200 のまま。壁ぞいに滑るときの揺れはなし。壁へ向きを変えると 1°あたり最大 114 縮む（連続的）。
  エディタ最小化のためスクリーンショットは未取得。

## 0.75 直近の作業（2026-09-26 深夜）: クイズ問題25問の内容修正・ルビ統一

- **問題内容の修正**（`DT_QuizQuestions`、ユーザーとの対話で1問ずつレビューして修正）：
  - Q02：選択肢の「水門」→「下水処理場」（水門も"川の水を町に入れない"機能を持ち紛らわしいため、`DT_MajorConstructions`の枠内で統一）。
  - Q03：「川をわたるために人や車が通るものは？」（答えが自明で簡単すぎる）→「橋を作る前に地面の強さや地盤を調べることを何というでしょうか？」（地質調査）に全面差し替え。ユーザーの要望「ゲーム仕様に寄せず実際の土木知識で」を反映。Q12「測量」（高さ・形）とは別工程として区別。
  - Q05：選択肢の「工事」表記の有無が不統一（耐震補強/舗装**工事**/掘削/点検）だったのを全選択肢とも名称のみに統一。ゲーム内表記（`DT_DisasterPreventions`）は一貫して「耐震補強」のみで「耐震工事」という表記はプロジェクト内に存在しないことを確認した上で判断。
  - Q07：選択肢の「ダム」（ダムも水をせき止める機能があり紛らわしい）を除去し、問題文も「門を開けたり閉めたりして水の量を調整する」という水門固有の構造を明示する形に変更。Q06（ダム＝貯水）とテーマが近すぎるという指摘への対応。
  - Q10：旧「地震のあと安全確認をすることは？」（答え=点検、他の点検系問題と重複気味）→「ダムには貯水以外にどんな役割があるか」（答え=電気、水力発電）に全面差し替え。
  - Q16：「土を運ぶために使われる車」（答え=ダンプトラック、選択肢のブルドーザーと紛らわしい）→「荷台に土や砂を積んで、遠くまで運ぶための車」（荷台の有無で区別）。
  - Q21：「土をすくったり穴をほったりする重機」（答え=ショベルカー、同様にブルドーザーと紛らわしい）→一度「うでの先についたバケットで土をすくい」という案を提示したが、ユーザーから「答えを知らないと"うで"の意味を理解できない」との指摘を受け、部品名を使わず動作だけで表現する「土を深くほって、すくいあげることができる重機」に再修正。
  - Q22〜Q25を新規追加（21問→**25問**）：土砂崩れ（Disaster、Q9と同じ4択の正解違い版）／下水処理場の放流先＝川や海（MajorConstruction）／防災の定義（Disaster、選択肢が防災/復興/避難/救助という災害関連語で統一——最初の案「観光/貿易/農業」は簡単すぎると却下）／水門は大雨のとき閉まる（DisasterPrevention）。
- **ルビの見落とし修正**：ユーザー指摘「地震の`震`は小4までで習わないのでルビが必要」を機に、Web検索で学年別漢字配当表を確認（震・盤＝学年配当外、機＝小4、災・害＝小4、策・閉＝小6）。地震（Q05/Q09選択肢/Q22選択肢/Q24）・重機（Q21）・災害（Q22/Q24）・対策（Q24）・閉める/閉まる（Q07/Q25）のルビ抜けを修正。
  Q16の「(にだい)」という丸括弧表記がリッチテキストの`<ruby>`タグ形式になっておらず他の全問題と表示方式が異なっていた（実際のふりがな表示にならない）ため`<ruby text="にだい">荷台</>`に統一。Q22の「くずれて」もQ08/Q18の「崩れる」＋ルビのスタイルに合わせて統一。
- **PIE確認**：タイトル→モード選択→プレイヤー設定→ゲーム開始説明確認→`StartRegularQuiz`→`OnMoveConfirmedGameModeHandler`→`RequestConfirmCellScreen`を繰り返し、全25問のテキストを1問ずつ確認（8問ずつのバッチに分割）。全問`bQuizWidgetOpen=True`で正常表示、シャッフル・ルビとも問題なし。
  - **テスト手法の注意点**：`StartRegularQuiz`/`CloseRegularQuiz`を1回の呼び出し内で20回以上連続して呼び続けると、内部状態（`bQuizWidgetOpen`等）が乱れ、ウィジェットが表示されないまま`bQuizResolved=True`になる現象が発生した（`QuizRemainingPool`が尽きるタイミング付近で起きやすい）。実際のプレイでは起こらない、高速連続テスト特有の副作用。8問程度のバッチに区切り、都度`bQuizWidgetOpen`を確認しながら進めると安定した。

## 0.74 直近の作業（2026-09-26 夜）: 損傷した橋の渡り方（橋の横を泳ぐ）＋損傷後の橋モデル

- **仕様（ユーザー決定）**: 地震で橋が損傷しているあいだ、マス6→7の区間を進む駒は、折れた床の上を通らない。橋の横（カメラ側、橋のローカル +Y に3000）へ寄り、川を泳いで渡り、対岸でルートに戻る。橋がまだ無い場合は今まで通り、ルートの線上を泳ぐ。
- **実装**: `ADoborokuBridge::UpdateDetour`（`Source/doboroku_dev/DoborokuBridge.*`）。駒の BP は毎フレーム `Lerp(MoveStartLocation, MoveTargetLocation)` で位置を置くので、橋アクターが駒の後（`AddTickPrerequisiteActor`）に横のオフセットを足し、向きを進む方向に合わせる。盤面カメラ（プレイヤー0のポーン）は橋の後に動くように設定している。
  - 回り道にするのは、橋の中心線に沿って川をまたぐ区間で、その区間を歩き始めた時点で `ShownState == Damaged` のときだけ。駒が止まるたびに記録を消すので、次の移動では改めて判定する。
  - 寄る・戻るの範囲: `DetourOutStart`（区間の始点から1500）〜`DetourOutEnd`（橋のローカル X −3800）で寄り、`DetourInStart`（+8200）〜区間の終点で戻る。川は橋に対して斜めに流れているので、非対称になっている。
  - 回り道の線上では `SwimZone` の箱の外まで水があるので、回り道中の駒は箱の判定を省き、水深だけで泳ぐかどうかを決める。岸の水の中では、地面に沿って歩いて入る。
- **モデル**: `橋_損傷後.zip` → `/Game/Doboroku/Map/Models/Bridge_Damaged2/SM_DT3D_Bridge_Damaged2`（10000に焼き込み）。`Facility_Bridge.DamagedMesh` の相対位置 z −2560、スケール (1.09, 1.254, 1.09)（両端の床の高さと幅を通常の橋に合わせた）。仮モデル `SM_DT3D_Bridge_Damaged` は元に戻せるよう残してある。
- **PIE 検証**: `Tools/Test/bridge_detour_test.py`（setup→build→damage→cross→report）。
  - マス6→7で、駒が横へ3000寄り、水に入る時点で寄り切っていた（向きは169°＝橋と平行）。
  - 泳いでいるあいだ腰は −160（水面）、上陸後は地面から最大32の高さで歩き、マス7に到着した。
  - 同じ区間を2回目に渡るときも回り道になった。
  - ユーザーは「損傷した橋の上を歩いてしまう」と報告していたが、今回の検証では損傷中は必ず泳いでいた（再現しなかった）。
- 検証中に PIE が一度停止・再開した（ログ 09:36:29）。原因はわからない。今回の変更に PIE を再起動する処理はない。

## 0.73 直近の作業（2026-09-26 深夜）: クイズの正解・不正解の効果音（SourceArt/Audio/QuizSE_UE の仕様書）

- 取り込み：`/Game/Audio/SE/Quiz/SE_Quiz_Correct`（1.79秒）、`SE_Quiz_Wrong`（1.22秒）。どちらもループなし・`SC_SE`。
- 正解の発表 = `BP_DoborokuGameState` の `ResolveQuizResults`（通常クイズ）／`ResolvePostGoalQuizResults`（ゴール後クイズ）。どちらも Blueprint。
  全員の回答がそろったとき（`QuizRevealAfterPause`／`PostGoalRevealAfterPause` の約1秒の間のあと）も、時間切れ（`QuizTimeoutWatcher`／
  `PostGoalQuizTimeoutWatcher`）も同じ関数を通る。関数の先頭の「解決済みなら何もしない」分岐で1問1回に限られる。
- 挟んだ場所（2か所、`Tools/Audio/quiz_se_insert.py`）：既存の For Each Loop（得点を加える方）の Completed と `Call On Quiz Resolved`／
  `Call On Post Goal Quiz Resolved` の間。
  `Set QuizSEAnyCorrect=false` → ForEachLoop（`QuizParticipants`／`PostGoalQuizParticipants`）で `IsPlayerQuizCorrect`／`IsPostGoalQuizCorrect` が
  true なら `Set QuizSEAnyCorrect=true` → Branch(QuizSEAnyCorrect)：Play Sound 2D `SE_Quiz_Correct`（1.0）／`SE_Quiz_Wrong`（Volume Multiplier 0.25、ノードのピン）
  → 元の `Call On ... Resolved`。新しい変数は `BP_DoborokuGameState.QuizSEAnyCorrect`（bool）だけ。得点・判定・順番は変えていない。
- 得点音との関係：`UDoborokuScorePopupWidget` は `IsTurnInputBlocked` が解けるまで待つ（クイズ画面の表示中は `bQuizWidgetVisible` で止まっている）ので、
  得点のポップアップと得点音は画面が閉じてから 0.6 秒後。正解の音（発表の瞬間）とは重ならない（コードで確認。耳では未確認）。
- PIE 確認（`Tools/Test/quiz_se_test.py`、開始説明を開いたまま進行を止めて関数を直接呼ぶ）：人間だけ正解→正解、CPU だけ正解→正解、全員不正解→不正解、
  全員時間切れ（20秒、-1のまま）→不正解、ゴール後の正解・全員不正解→正解・不正解。どれも発表は最後の回答の約1秒後に1回だけで、回答した瞬間には発表されない。
  音そのものは Python から観測できないので、同じ実行線上で分岐を決める `QuizSEAnyCorrect` の値で確認した。`/Game/Doboroku` の Blueprint 35個がエラー・警告なし。

## 0.72 直近の作業（2026-09-26 深夜）: 盤面の効果音（SourceArt/Audio/BoardSE_UE の仕様書）

- 取り込み：`/Game/Audio/SE/Board/`（SE_Board_GameStart / Footsteps / DiceRoll / DiceStop、SE_UI_Button。Looping と SC_SE・SC_UI は仕様書どおり）。
- 既存の実行線に「挟む」形で追加（元の処理の順番は不変、C++ 変更なし）。挟み込みは `Tools/Audio/board_se_insert.py`、毎フレームの確認は `Tools/Audio/se_monitor.py`。
  - 開始音：`WBP_PlayerSetup` の `On Clicked (Btn_ConfirmStart)` の直後（Cast To GameMode の前）。
  - ボタン音：`WBP_TitleScreen`（Btn_Start / ModeNormal / ModeSevenTurn / ModeBack）、`WBP_PlayerSetup`（ConfirmStart 以外の8つ）、`WBP_Result`（PlayAgain / TitleBack）の OnClicked の直後。
    `WBP_Result` の2つだけは直後に OpenLevel するので、Play Sound 2D ではなく **Spawn Sound 2D（Persist Across Level Transition = true）**（2026-09-26 変更）。
    ワールドを持たない AudioComponent になり、レベル切り替えで止まらない（PIE で、押した直後に再生中・長いループ音で切り替え後も再生中を確認）。
    `BP_DoborokuGameMode.OnGameStartExplanationConfirmed`（IsValid 分岐の then の直後）、`OnTileExplanationConfirmed`（先頭。表示中の手番が CPU なら鳴らさない）。
    `BP_DoborokuGameState.SubmitQuizAnswer` / `SubmitPostGoalQuizAnswer`（受理の分岐の then の直後。`Player.IsCPUPlayer` なら鳴らさない）、
    `SubmitConstructionChoice` / `SubmitPreventionChoice`（pending の分岐の then の直後。呼び出し元は人間の UI だけ）。
  - 足音：`BP_PlayerPiece.MoveToCellIndex` の `Set bIsMoving=true` の直後で `FootstepAudio` にループ開始（再生中なら何もしない）、EventGraph の `Set bIsMoving=false` の直後で Stop。
  - サイコロ：`BP_Dice` の `OnDiceRolledHandler`（`Set bRolling=true` の直後）で `DiceRollAudio` にループ開始、`ResolveDiceLanding` の `Set bRolling=false` の直後で Stop → DiceStop。
- PIE 確認：7ターン（人間1）と通常（人間2）。回転・足音のループが状態と毎フレーム一致（人間14回・CPU28回、同時再生は常に1つ）、ミニゲーム往復後も同じ。
  単発の音は Python から観測できない（`au.DumpActiveSounds` はエディタ側のデバイスを見る）ので、実行経路で確認した。耳での確認は未実施。
- 見つけた既存の不具合（未修正・原因特定済み、2026-09-26）：7ターンモードで**最終ラウンドの最後の手番のプレイヤーがミニゲームのマスに止まる**と、
  ミニゲームから戻ったあと進行が止まる。再現：`Tools/Test/repro_final_minigame.py`（`R.go(minigame=True)`、CPU4人・CurrentRound=7・出目2固定で4Pだけミニゲームマス4へ）。
  対照（`minigame=False`）は L_Result に到達する。原因は盤面側：`TakeTurn` の中で `AdvanceTurn`（CurrentTurnIndex=人数）→ `RunRoundEndSequence` →
  `CheckGameEnd`=true → `OnGameEnd`（`TurnResultGameEnded`=true）まで同期で決まるが、GameMode の `WaitGameEndPresentation` は入力ブロック解除を待つ間に、
  到着後のミニゲーム遷移（`OnCellScreenConfirmedGameModeHandler` → `SaveStateForMinigame` → OpenLevel）が先に走る。
  保存にはゲーム終了の状態が含まれず（CurrentRound=7・CurrentTurnIndex=4 だけ）、復帰後は `GetCurrentPlayer`=None のまま
  `ScheduleNextTurn` が何もせず、ゲーム終了もラウンド終了も誰も呼ばない。ミニゲーム側（`ReportResult` / PipeCleaner）は順位と `bMinigameResultPending` だけを書く。

## 0.71 直近の作業（2026-09-26 深夜）: グレードアップ防御の演出／丘の斜面の舗装／WP参照エラー／ミニゲームの人数

- **「災害マスで何も起きない」**：橋をグレードアップしていると、次の災害を1回だけ防ぐ（DT_GradeUps で DefendsAgainstDisaster=1 は橋だけ）。
  `ProcessDisasterCandidate` のグレードアップ防御の5経路が安全ポイントを足すだけで `DisasterDefendedScratch` を立てていなかったため、
  被害も「防いだ」演出も出ず、何も起きないように見えた。各経路の末尾に `Set DisasterDefendedScratch=true` → `Set DisasterDefenderPlayerNumScratch=UpgradedByPlayer` を追加。
  演出側（橋・豪雨・地震の建物）は、自分の施設ではなくグレードアップで防いだときに「グレードアップのおかげ」「グレードアップした施設が守ったよ」を出す。
  PIE で橋のグレードアップ→地震（橋）、橋のグレードアップ→豪雨（内水氾濫）の両方で演出メッセージが出るのを確認。
- **丘の斜面の舗装**：`town_fill.py` の `SLOPE_NEAR_WATER` を 3.0→0.35 にし、Fill を再生成（変更チャンク54、`Fill_09_10` 削除。変更前は
  `town_fill_plan_all.before_slope.json`）。川上流の両岸などで舗装が斜面にかぶらないことを PIE の上空撮影で確認。
- **WP 参照エラー**（`BuiltSwitch_RoadPaving` → `Prop_Work_06R` ほか）：参照される `Prop_Work_06R/06L` を `is_spatially_loaded=False` に。
  `ADoborokuHouseLot` のメッシュ未設定の部品は Cube の仮メッシュ＋非表示にして MapCheck の「NULL StaticMesh」警告を解消。MAP CHECK は 0 エラー
  （残る2警告は `WaterBodyOcean` のメッシュキャッシュで既存のもの）。
- **ミニゲームの人数**：`UDoborokuGameLibrary::GetBoardHumanPlayerCount`（GameInstance の SavedPlayers のうち CPU でない人数）を
  `BP_GM_RaceTest`（`NumHumanPlayers`）と `BP_GM_PipeCleaner`（`GetHumanPlayerCount`）が読む。PIE で人間2人→両ミニゲームとも2人操作を確認。

## 0.70 直近の作業（2026-09-26 夜）: 通しプレイ20回／ミニゲーム結果画面／最終結果の内訳／マップ100区画点検

- **通しプレイの自動運転**（`Tools/Test/autoplay.py`）：エディタ内の Slate tick コールバックが、タイトル→モード選択→開始→開始説明→
  （人間役の）サイコロ・停止・移動確定・マス説明・建設/防災メニュー（`DebugAutoChoose`）・クイズ回答→ミニゲームの開始画面・結果画面の決定→
  最終結果（`L_Result`）までを操作し、90秒進まなければ「停止」として状態を記録する。`batch([dict(mode, humans, skip_minigame, speed, mini_speed)...])`
  で結果画面に着くたびに PIE を止めて次を開始。状況は `Saved/autoplay_status.json`／`autoplay_batch.json`、その回のログのエラーは `errors()`。
  - 通常モード10回・7ターンモード10回（人間0/1人、ミニゲームあり/スキップ）を実行し、**全20回が結果画面まで到達、停止0・エラー0**（盤面5倍速・ミニゲーム2倍速）。
  - 1回目で見つけて直した不具合：(1) `BP_BoardCamera` の BeginPlay で、ミニゲームから戻った直後（まだ Pawn を操作していない）に
    `GetController→SetControlRotation` が空の参照を読んでいた → `IsValid` の分岐を追加。(2) 新しい防災メニューが持ち主 WBP の構築中に
    兄弟ウィジェット（旧 `PadNav`）を親から外し「Array has changed during ranged-for iteration」の Ensure → 外さず非表示にし、`PadNav` はアセットから削除。
  - レースの結果画面は「決定待ち」の仕様（押さないと止まる）。運転役が押すようにした。
- **ミニゲームの結果画面を資料どおりに作り直し**（C++ `UDoborokuMinigameResultBoard`）：`WBP_RaceResult` と `WBP_PipeCleanerResult` は
  「遊び方」の画像の上に `P1 8点` を並べただけの仮画面だった。`Docs/ミニゲーム関連/リザルト画面/リザルト画面.png`（`T_MGResult_BG`）を背景に、
  順位順の4行へ 共通アセットのプレイヤー帯（`T_MGResult_Bar_1P..4P`）・点数・「Nい」を表示。点数は GameState の `Points`（レース）／`PlayerScores`
  （パイプ掃除）を毎フレーム読む。パイプ掃除は同点を時間で順位付けするので `FinalRanks` が矛盾なく使えるときはそれに従う。両 WBP の先頭の子として追加
  （旧背景・文字行は非表示、豆知識の行はそのまま上に出る）。
- **最終結果パネルの内訳を仕様書12.3どおりに**（C++ `UDoborokuResultPanelExtras`、`WBP_PlayerResultPanel` に重ねる）：「獲得コイン」行に所持コイン枚数が出て、
  順位ボーナスがどこにも無く、各行の和が「合計」と合わなかった。パネル画像は変えず、行の見出しを「のこりコイン」に被せ、値を余りコインのポイント（3枚=1、最大3）に、
  ヘッダーに「じゅんい +N」（合計−他の全項目）を表示。`SetResult` が再度走っても崩れないよう、元の `TXT_Coins` は隠して自前の文字で出す。PIE で4人とも和が一致。
- **マップ100区画点検**（`Tools/TerrainGen/map_sweep.py` の `pie_sweep(range(100))`：PIE のカメラを10×10の区画へ順に動かして HighResShot。
  SceneCapture は白飛びして使えない。一覧は `sweep_sheets.py`）。見つけて直したもの：
  - 海の岩（`SeaRock_*`）と岩のフォリッジが真っ白 → 新しい `M_RockSolid`（灰褐色＋上向き面は苔色）を割り当て。ゴール前の舗装に食い込んでいた `SeaRock_5` を削除。
  - ゴール右の岸に高さ約2000の丘があり、舗装（`Fill_*`）がその上にかぶさっていた → 地形をならし（変更前 `goal_mound_backup.json`）、`ground_all.json` の該当部分を更新し、
    `Fill` のチャンク 01_00/01_01/02_00/02_01 を再生成。
  - 陸上・舗装・川の中にあったフォリッジの岩10個を削除（川面の明るい楕円は水面下の岩だった）。
  - 北の森の枯れ木 `FT_Tree_07` 455本のうち8割を `FT_Tree_01/02` に置き換え（元の位置は `deadtree_backup.json`）。
  - 支流が舗装の真ん中から丸い端で突然始まっていた → 暗渠の吐き口（`Tools/TerrainGen/culvert_head.py`、`Culvert_*`：頭壁・暗い開口・袖壁・天井スラブ）。
  - ゴール周辺・海沿い・川沿いの何も無い広い舗装 → ポケットパーク11か所（`plan_plazas.py`→`build_plazas.py`、`Plaza_NN_*`：芝生・テーブル・ベンチ・植え込み、
    ゲームカメラの視界（マスの南）では木を置かない）。
  - 未対応：丘の斜面にかぶさった舗装（川上流の両岸など、既知）、海の水際が段々に見える所、北の丘のもや。
- 仕様書 §7.1 にも改訂（2026-09-26、グレードアップは完成した施設からいつでも）を追記。

## 0.69 直近の作業（2026-09-26 夜）: BGM・効果音／新しい建設・防災メニュー（MasuMenu v1.0）／高層ビル差し替え／マスの台座

- **BGM・効果音（C++ `UDoborokuAudioDirector`、GameInstanceSubsystem＋FTickableGameObject）**：これまでタイトル・盤面・ミニゲームのBGMはどこからも鳴っていなかった。
  レベルと GameState を毎フレーム見て曲を選び、クロスフェードする。`Doboroku_Main`＝`GameState.ActiveTurnOrder`/`TurnOrderPlayers` が空なら `T_BGM_Title`、
  それ以外は `T_BGM_Map`。`Lvl_RaceTest`/`Lvl_PipeCleaner`＝`レースゲームBGM`（アセットを looping=True に変更）、結果（`ResultActive`/`bResultsFinalized`）で
  `ミニゲーム結果発表_BGM`。`L_Result` は従来どおり `BP_ResultGameMode` が鳴らす（このサブシステムは何もしない）。
  効果音：得点ポップアップ（`UDoborokuScorePopupWidget`、増えたとき）とパイプ掃除の得点で `得点音`、ミニゲーム開始で `レースゲーム_開始ボタン`、レースのゴールで `レースゴール`。
  豪雨の演出中は `Rain_Heavy_Ext_Cue`（`ADoborokuRainDisaster::SetRain` から `SetRainAmbient`）。PIE で タイトル→盤面→豪雨（雨音あり→止まる）→パイプ掃除→結果ジングル→盤面 を確認。
- **仕様書**：`Docs/土木すごろく_ゲーム仕様書_確定版_v1.0.md` の冒頭に「改訂履歴」を追加し、§4.1（席順）・§4.4/§7.5（ゴール後クイズ上限なし）・§10.4/§11.1（防災成功＋2）に【変更】を追記。
  さらに 2026-09-26 合意の §7.1 変更（完成した施設は他が未完成でもグレードアップ可、1回に1つ）も実装した（下記）。
- **ガラス高層ビル6棟を差し替え**（`Tools/TerrainGen/tower_swap2.py`、元の値は `tower_swap2_backup.json`、`undo()` で戻る）：`Town_Bld_01/02/04/06/10/12` を Tripo の中層建物に。
  道路の方を向け、道路・家・敷地・公園・木と重ならない最大の大きさ（0.6〜1.0）と位置（最大1600移動）を探索。04・06 は 0.65 と小さめ。PIE で見た目確認済み。
  現在のガラスタワー自体が隣の建物や木に食い込んでいた所もあった。
- **マスが芝にはみ出す所に舗装の台座**（`Tools/TerrainGen/cell_pads.py`、アクター `CellPad_*`、フォルダ Board/CellPads）：マスの外周直下にレイを落として芝（Landscape）が出る
  マス 1・5・14・15・19・20・21・22 に、歩道と同じタイル（`M_Tile_1_Dark`）の円盤（半径1480、STARTは4500角）を敷いた。舗装前の区間（START・マス5）は砂利の台座 `CellPad_NN_Dirt` を
  `BuiltSwitch_RoadPaving.HideWhenBuilt`、タイルの台座を `ShowWhenBuilt` に追加（道路舗装で切り替わる）。敷設後、同じレイ検査で芝の突き抜け 0。
- **建設マス・防災マスのメニューを MasuMenu v1.0 に作り直した**（`SourceArt/UI/MasuMenu/` に資料一式を展開。依頼文①②）
  - C++ `Source/doboroku_dev/DoborokuMasuMenu.*`：共通の行 `UDoborokuOptionRow`（`/Game/UI/Common/WBP_OptionRow`）、`UDoborokuPlayerPanel`（`WBP_PlayerPanel`）、
    `UDoborokuWarningBar`（`WBP_WarningBar`）、画面 `UDoborokuBuildMenu`（`/Game/UI/BuildMenu/WBP_BuildMenu`）・`UDoborokuDisasterMenu`（`/Game/UI/DisasterMenu/WBP_DisasterMenu`）。
    Enum `EOptionRowState/EOptionRowMark/EOptionRowTagStyle/EFacilityState`、行構造体 `FBuildOption`/`FDisasterOption`（C++）と DataTable `DT_BuildOptions`/`DT_DisasterOptions`（CSV 取り込み）。
    テクスチャ35枚は付属スクリプトで `/Game/UI/Common/Textures/` に取り込み（「完了: 35/35」、サイズエラーなし）。
  - 座標・サイズ・色・文字サイズは仕様書の表どおり。背景は `Img_Dim`（黒55%）のみ、テクスチャは半分のサイズで Draw As Image、メニュー表示中は名前に "HUD" を含む常時表示ウィジェットを Collapsed、
    入力モードは開くとき UI Only、閉じたら Game And UI。上下（十字キー・スティック・W/S・矢印）で選べる行と「何もしない」だけを移動、A/Enter/Space で決定、マウスのホバー・クリックも可。
  - ゲームへの組み込み：`WBP_ConstructionChoice` の旧 `ConstructionMenu`（`UDoborokuConstructionMenuWidget`）と `WBP_DisasterPreventionChoice` の旧 `DisasterMenu` を外し、
    それぞれ `WBP_BuildMenu`/`WBP_DisasterMenu` を `MasuMenu` という名前で追加。GameMode の開閉の流れは変えていない（`bBindToGame` で GameState から Setup し、決定は
    `SubmitConstructionChoice` / `SubmitPreventionChoice` を呼んで持ち主の WBP を閉じる）。旧 C++ クラスは残してある（未使用）。
    （追記 2026-09-26 19:45：`WBP_DisasterPreventionChoice` には旧 `DisasterMenu`（`UDoborokuDisasterMenuWidget`）が保存後も残っていて、
    `MasuMenu` と互いの兄弟を非表示にし合っていた（構築順で MasuMenu が後なので動いてはいた）。旧 `DisasterMenu` を削除して保存し、Root は `BG`＋`MasuMenu` のみ。
    PIE で防災マスのメニューが MasuMenu で開くことを確認。続けて未使用の旧クラス `DoborokuDisasterMenuWidget.*` と取り込みスクリプト
    `Tools/UI/import_disaster_menu.py` を `Saved/RemovedCode/2026-09-26_DisasterMenuWidget/` へ退避（ビルド成功を確認）、
    旧テクスチャ `/Game/Doboroku/UI/DisasterMenu/`（19枚、参照なし、元PNGは `UI_DisasterMenu.zip` に残る）を削除。
    同じPIEで修復・点検も実操作で確認：豪雨で「市街地の浸水」→ 防災メニューの5行目に「市街地の浸水の修復」→ A で コイン−2・安全+1・被害解除。
    橋＋防災4種完成・被害なし → 4行「かんせいずみ」＋「点検」→ A で コイン−1・安全+1・InspectionCount+1（点検演出へ）。）
    （追記：`GetDamageRepairOptionInfo`／`GetInspectOptionInfo`／`GetPreventionBuildOptionInfo` が、`PreventionChoicePlayer` 未設定時に
    `Get Coins` を読んで「アクセスはありません」のランタイムエラーを出していた（純粋ノードの AND は短絡しない）。3関数とも `Get Coins` を
    新しい C++ `UDoborokuGameLibrary::GetPlayerCoinsSafe(Player)`（None なら0）に置き換え。PIE で未設定時にエラー0、設定時の選択可否が従来どおりを確認。）
    （追記：修復6種・点検の専用アイコンを作成。`Tools/UI/make_repair_icons.ps1`＋`RepairIcons.cs`（System.Drawing で合成）→ `SourceArt/UI/RepairIcons/` →
    `/Game/UI/Common/Textures/T_Icon_Repair_{Dam,UrbanFlood,Sewage,Landslide,Bridge,Building}` と `T_Icon_Inspect`（各 `_Disabled` 付き、既存アイコンと同じ UI/ミップなし設定）。
    修復＝関係施設の絵＋右下にスパナとハンマーのオレンジのバッジ、点検＝楕円枠の中を空と丘に描き直してチェック表と虫めがね＋緑のチェックバッジ。
    `_Disabled` は T_Icon_Levee→_Disabled の画素から当てはめた変換（R≈0.77×輝度＋0.14×元色）で作るので既存の無効表示とそろう。
    `DoborokuMasuMenu.cpp` の `MMRepairs` と点検行の画像名を差し替え。PIE で修復5行（1行はコイン不足で灰色）と点検行の表示を確認。
    修復で行が増えて `Layout()` が行を縮小（上辺中央を軸）したとき、▶カーソルが x=290・高さ+12 の固定のままで左下にずれていた →
    `UDoborokuMasuMenu::RowScale` を保存し、カーソルを縮小後の行の左端・縦中央に合わせて大きさも縮める（縮小なしなら従来と同じ位置）。PIE の9行表示で確認。）
  - 建設：1つのリストで「未完成→建設」「完成→グレードアップ」「強化済み→グレードアップずみ（灰色）」。グレードアップを選んだときは `bConstructionUpgradeMode` をその行に合わせてから Submit する。
    ルール側も合わせて、`UpgradeMajorConstruction` の「主要建設物がすべて完成」条件を外した（AND の B を true に固定）。CPU は `HandleConstructionCell` の CPU 分岐を
    新しい `UDoborokuGameLibrary::CPUConstructionTurn`（建設とグレードアップの支払える候補からランダムに1つ、CPU 行動結果 Kind 1/2/6 を記録）に付け替えた。
  - 防災：仕様書どおり防災建設4行（鍵＋「橋ができてから」、「かんせいずみ」）。仕様書の要確認#1（修復・点検）は、ゲーム仕様書7.2の行動が消えないよう、
    ルールが提示するときだけ修復行（関係する施設のアイコン）と点検行を下に追加している（行が多いときは間隔を詰めて縮小）。
  - モック C・D・E（建設）、A・B・C（防災）は `UDoborokuMasuMenu::OpenMasuMenuMock(World, bBuild, "C")` で開ける（テスト用。`/Game/UI/*/Test/WBP_*_Mock*` は
    エディタのプレビュー用）。PIE を 1914×994 の別ウィンドウで撮って `3_Tools/crop_content.py`（Content の16:9部分を切り出して1920×1080に）→ `compare_screenshot.py` で比較。
    画像部品はモックと完全一致。差が出たのは選択肢名の文字だけ（丸ゴシック体が無く BIZ UDゴシック Bold で代用しているため）。
  - 実プレイで 1P が建設マスに止まり、十字キー下→A で堤防を建設（コイン3→0）、メニューが閉じて HUD が戻ることを確認。
  - 自動テスト用に `DebugAutoChoose()`（ランダムに選べる行を決定）がある。

## 0.68 直近の作業（2026-09-26）: 結果BGMのループ／橋の上の濁流／NPC車の挙動と接触／デバッグ表示の二重表示

- **結果BGM**：`T_BGM_Result` を `looping=True` にして保存。
- **橋の上の濁流（豪雨・川の氾濫）**：濁流の水面 `Flood_RiverSurge`（`SM_FloodRiver`）は z=190 の平面で、橋の路面（z≈40、
  `SM_DT3D_Bridge_Normal` をレイで実測。半幅≈1850・半長≈5450）より上にあった。`Tools/TerrainGen/flood_build.py` の
  `build_river_mesh()` で、橋の周りだけ水面を z=−60 まで沈め（橋の幅+150 の内側は完全に、そこから川沿いに1200・橋の長さ方向に1000で
  190 へ戻す）、濁流が橋の下を流れるようにした（`BRIDGE_*` 定数、`_surface_z`）。PIE で橋を建設→氾濫させて、路面が乾いていることを確認。
- **NPC車（`ADoborokuAmbientTraffic`、C++）**
  - 「とんでもない挙動」の原因：道路網を「タイル同士の距離 < 1850 ならつながる」で作っていたので、交差点の扇形タイル・すき間埋め・
    重複タイル（`062`/`062g` など）が密集し、1点から最大9本の枝が出ていた。「来た道以外ならどれでも」選ぶので、真後ろに近い枝を選ぶと
    Uターン用の大きな弧でくるくる回っていた。→ 900未満の点を1つの交差点にまとめ（198タイル→178点）、110°を超えて折り返す枝は行き止まり以外では選ばない。
  - 接触：前方41°の円錐内しか見ていなかった。→ 各車の先2600の経路をサンプルし、車体を実寸の箱（`GetActorBounds` の実測、余裕 前後150・左右40）
    で重ねて判定。重なる所へ先に着く車が通り、もう一方は `StopGap`(250) 手前で止まる（決定はその2台の経路が離れるまで固定）。
    最後の安全策として、他の車の車体に重なる位置へは絶対に進まない。全員が互いに待つ輪になったら、番号の小さい車から進む。
  - 車線を片側 330→380 に（最大幅633の車どうしが中心間660だとすき間約30しかなかった）。
  - 向き：320先の点ではなく「通ってきた軌跡上の車体後部→これからの経路上の車体前部」の方向にし、毎秒200°で制限。
  - 検証（PIE、3倍速で約3分×2回、毎フレーム記録）：車体の重なり 0、瞬間移動 0、立ち往生は最長2.5秒（譲り合い）、向きの変化は毎秒200°以内
    （修正前は1フレーム最大56°）。進行方向と車体の向きのずれが30°を超えたのは全体の0.1%（行き止まりのUターンの瞬間のみ）。
- **デバッグ表示（左上）が2つ出る**：`WBP_DebugHUD` の `RootCanvas` に同じ `BG` が**2回登録されていた**（スロットが2つ、片方は (0,0)、片方は (0,300)）。
  `get_hierarchy` では1つにしか見えず、`find_object(...RootCanvas).get_children_count()` が 2 を返すことで判明。全スロットを外して
  `add_child_to_canvas(BG)` で (0,300)・自動サイズの1つだけに登録し直した。
  - あわせて、既定を非表示に（`GameState.bDebugHUDVisible` 既定 false）。Tab を押すと設定パネルと一緒に表示、もう一度で非表示（Tab の処理は元からそうなっていた）。
  - Tick がウィジェット**自身**を Collapsed にしていたため、一度消えると Tick が止まり、Tab でも二度と出てこなかった。表示・非表示の対象を中の `BG` に変更
    （表示時は HitTestInvisible でクリックを邪魔しない）。PIE で Tab→表示1つ／Tab→非表示／Tab→再表示 を確認。

## 0.67 直近の作業（2026-09-26）: 住民をマスの近くへ／水門の吹き出し／橋の吹き出しをルビ版へ

- **住民の配置を「駒が通るマスの近く」に作り直した**（ユーザー指示：建設場所の近くである必要はない）。
  `Tools/NPC/ring_dump.py`（エディタ：各マスの周囲の輪 1900〜3600・15°おきの地面高さ）→ `python plan_npc.py`（ホスト：
  道路・車線・駒の歩道・水・建物/小物/駐車車両/木（余白300）を避け、ルートから1500以上、マスの南側＝カメラと駒の間は避ける）→
  `place_npc.apply_plan()`（計画にない `Resident_*` は削除）。17人：`Resident_Levee`（マス7）、`Resident_WaterGate`（マス9の北東）、
  `Resident_C<マス番号>_*`（1・3・6・8・11・14・18・20・22・24・26）。歩く人はマスの周りの弧を往復する。
  東側のマス2・4・5は、車道・駒の歩道・駐車場で空きが無く、近くのマス（3・6）に回した。
- **水門の吹き出し**：`Docs/マップ/建設マス/水門/水門建設前.png`・`水門建設後.png` を `T_WaterGateBubble_Before/After` に取り込み、
  `Bubble_WaterGate`（`ADoborokuFacilityBubble`、話し手 `Resident_WaterGate`）を追加。
  C++：`ADoborokuFacilityBubble` に `StateArray`（既定 MajorConstructionStates）を追加し、水門は `DisasterPreventionStates[2]` を読む。
  水門そのものはマス9の西だが、西側には空き地が無いので話し手はマス9の北東（`PieceRange` 4500）。
- **橋の吹き出しをルビ版に差し替え**：`Docs/マップ/建設マス/橋/橋建設前1.png`・`橋建設済み1.png`・`橋実装後_災害1.png` は
  **透明ではなくRGB画像**（前・災害はチェッカー柄、建設済みは黒背景が焼き込み）だったので、`Tools/UI/key_checker_bubble.py`
  （縁取りの彩度の高い線を壁として、外側を透明化）で切り抜き、`Saved/BubbleImages/` 経由で `T_BridgeBubble_*` に上書き取り込み。
- 堤防・水門の吹き出しの「完成後」セリフの表示時間 `AfterTime` を 12→90 秒にした（12秒では演出が終わった時点で切れていて、
  次の駒が近くを歩くまでに消えていたため）。堤防の `PieceRange` は 3500（橋を渡る間の橋の吹き出しと重ならないように）。
- PIE 確認：6→7 で新しい橋の吹き出し、7→8 で堤防、8→10 で水門（建設前）、水門を建てた後に 8→10 で完成後の吹き出し。
  マス1・3・11・22 付近の住民がゲームの視点で見えること。

## 0.67 直近の作業（2026-09-26）: 結果画面のBGMで「CallFunc_SpawnSound2D_ReturnValue … アクセスはありません」エラー

- 症状：`L_Result` を開くたびに `BP_ResultGameMode` の `Fade In` ノードでランタイムエラー。結果BGMも鳴っていなかった。
- 原因1：BeginPlay が `GameInstance.CurrentBGM` を `Spawn Sound 2D` に渡していたが、`CurrentBGM` に値を入れる処理がプロジェクトのどこにも無い（初期値も空）。音源が空だと `Spawn Sound 2D` は None を返し、`Fade In` が None を読んでいた。
- 原因2：`Spawn Sound 2D` の `VolumeMultiplier` が 0.0 だった。`Fade In` は「VolumeMultiplier × FadeVolumeLevel(0.5)」まで上げるので、0 だと無音のまま止まる。
- 修正（`BP_ResultGameMode` EventGraph）：`Cast To BP_DoborokuGameInstance` → `Branch(IsValid(CurrentBGM))`、空なら `Set CurrentBGM = T_BGM_Result` → `Spawn Sound 2D`（VolumeMultiplier 1.0）→ `Branch(IsValid(ReturnValue))` → `Fade In`／無効ならそのまま `Set Actor Hidden In Game` へ。
- 確認（PIE）：`L_Result` を開いてエラーなし、`T_BGM_Result` が再生中。
- 未対応：`T_BGM_Result` はループしない（約90秒）。タイトル／マップの BGM（`T_BGM_Title` / `T_BGM_Map`）はどこからも再生されていない（BGMの仕組みは作りかけ）。

## 0.66 直近の作業（2026-09-26）: 町の住民NPC（15人）と堤防の担当NPC

> **注意（2026-09-26 別セッションが復元）：この節は、別セッションの HANDOFF 書き込み事故で消えた後、表示済みだった先頭部分だけを復元したもの。以降の内容（配置・堤防担当NPC・確認結果など）は欠落している。§0.66 を書いたセッションで書き直すこと。**

- 仕様：`Docs/マップ/建設マス/堤防/Doboroku_Levee_UE_Implementation_Guide_Fixed_NPC.md`（固定担当NPC方式、町に約15人）。
  ユーザー決定：普段の住民は一部だけ歩道を歩く／担当NPCは堤防だけ（道路舗装は車のまま）／大きさは駒と同じくらい。
- 素材：`Docs/NPC/アニメーション` の Mixamo FBX（メッシュ入り）8人分を `/Game/Doboroku/NPC/<Girl|Boy|Woman|Man|Man2|OldWoman|OldWoman2|OldMan>/`
  に取り込み（`Tools/NPC/import_npc.py`。1本目をメッシュ＋骨、残りを同じ骨のアニメとして）。アニメ名は `A_<id>_<Idle|Talk|Walk|Sit|...>`。
  歩きアニメは腰（hips）が前へ進むルートモーション入りだったので、`Tools/NPC/inplace_walk.py` でその場歩きに直した（歩幅速度 1.2〜1.5m/s）。
  マテリアルは駒と同じ設定（`AmbientColor` 0、`EmissiveColorMap`＝ディフューズ、`EmissiveColorMapWeight` 1、`EmissiveColor` 100）。
- C++ `ADoborokuResidentNPC`（`Source/doboroku_dev/DoborokuResidentNPC.*`）：モード Stand / Chat / Sit / Walk。`ABP_ResultBlend` でアニメをクロスフェード。
  歩行は `Waypoints` を往復、地面は「ウェイポイントの舗装高さ ±（+90/−250）」の範囲の面だけを採用（ベンチや植木鉢に乗らない）、
  前に人や駒がいれば待ち、2秒ふさがれたら引き返す。`SetSpeaking(true)` の間はカメラの方を向いて会話アニメ。
- `ADoborokuFacilityBubble`：吹き出しを出している間、話し手が `ADoborokuResidentNPC` なら `SetSpeaking` を呼ぶ。
- （2026-09-26 夜に `Docs/AI開発メモリ_引継ぎ用.md` §53 から復元した後半）
  - 担当NPCは堤防だけ（`Resident_Levee`、`Bubble_Levee` の `Speaker`）。道路舗装・橋は吹き出しの内容が車の話なので車が話す。
    下水処理場・ダムの吹き出し画像が届いたら、`ADoborokuFacilityBubble` を置いて `Speaker` に Stand の住民を指定するだけでよい。
  - 住民の配置は §0.67 で「駒が通るマスの近く」に全面的に置き直した（`Tools/NPC/ring_dump.py` → `python plan_npc.py` → `place_npc.apply_plan()`）。
  - 既知の問題：顔・髪・服の背面や側面のまだら模様は Tripo のテクスチャ自体に描かれている（UV・法線・影・マテリアルは問題なし）。
  - PIE 確認：住民の待機・会話・座り・歩行、吹き出しを出している間の会話アニメ、堤防の吹き出し（7→8）。

## 0.65 直近の作業（2026-09-26）: クイズの問題文の左端がパネルの縁にめり込む

- 原因：問題文 `TXT_Question` の左端が、パネル画像の白い問題欄の縁とぴったり同じ位置にあった（余白 0）。2行になる長い問題（Q02・Q10 など35〜36文字）では、1行目が欄の幅いっぱいまで広がるので、左上の角の丸みにめり込んで見えた。
- 修正：`WBP_Quiz` と `WBP_PostGoalQuiz2` の `TXT_Question` のスロットに、左右の余白 40 を足した。
- 続けて依頼された対応：2行になったときの2行目が選択肢に少しかかっていた。上の余白を -8（16 上へ）にし、行間 `line_height_percentage` を 0.92 にした。スロットの余白は現在 (40,-8,40,0)。
- PIE で確認：
  - 通常クイズ：最も長い Q10 と短い Q16 を表示した。
  - ゴール後クイズ：1P をゴール済みにして `RunPostGoalQuizPhase` で実際に出題させた。
  - どちらも、左右が白い欄の内側に収まり、2行目と選択肢の間に隙間がある。ふりがなも欄の内側に入っている。

## 0.64 直近の作業（2026-09-26）: 結果画面の抜け／ゴール後クイズのタイマー／ミニゲームのランダム化／浸水演出の作り直し

1. **結果画面で2位・4位の枠がデバッグ用の初期値（1P／385点）のまま、台座にキャラもいなかった**
   - ログに `Attempted to set an invalid index on array ScratchResultData [4/3]` と `[6/3]` があった。
   - 原因：`GameState::SaveStateForMinigame` が、GameInstance の `SavedPlayers`・`SavedTurnOrderNumbers`・`SavedActiveTurnOrderNumbers` を空にせずに追加していた。ミニゲームを2回往復すると `TurnOrderPlayers` が8人分（同じ人が2回ずつ）になる。その結果、順位が 1・3・5・7 になり、5位・7位は書き込めず、2位・4位の枠が空いた。2回目以降の復帰では、同じ人が1ラウンドに2回手番を持っていた可能性もある。
   - 修正：保存の前に3つの配列を `Array_Clear` で空にした。`FindPlayerInArrayByNumber` も、先頭でスクラッチ変数を空にするようにした（見つからないときに前回の結果を返していた）。
   - PIE で確認：2回往復した後も4人のまま、順位は 1〜4。
2. **ゴール後クイズのタイマーが問題文と重なる**：`WBP_PostGoalQuiz2.TimerBorder` の縦位置が 0.365〜0.59 に下がっていた。通常クイズと同じ 0.28〜0.505 に戻した。PIE で確認済み。
3. **ミニゲームのランダム化**
   - それまでは常に `Lvl_RaceTest` を開いていた。新しい `UDoborokuGameLibrary::PickMinigameLevel()` がレースとパイプ掃除（`/Game/MiniGames/PipeCleaner/Maps/Lvl_PipeCleaner`）から選ぶ。直前と同じものは選ばないので、2種では交互になる。直前の選択は静的変数に持つ。
   - `GameMode.EventGraph` の `Delay → OpenLevel` の間に、このノードを挟んだ。
   - PIE で確認：CPU だけで4マス目に止め、パイプ掃除が開いた。そのまま時間切れまで進めると盤面に戻り、ボーナス 3/2/1/0 が付いて次の手番へ進んだ。
   - あわせて、デバッグの「ミニゲームスキップ」の既定を OFF にした（ユーザー決定）。`GameState.bDebugSkipMinigame` と `WBP_DebugSettings.CheckBox_SkipMinigame` の両方を変更した。左上のデバッグ文字列（`bDebugHUDVisible`）は既定 ON のまま。
4. **豪雨「町が水びたし」（被害1）の演出を作り直した**
   - 旧：ベージュの平面が下からせり上がるだけ。砂に見え、縁はぼかした楕円だった。
   - 新：川の東岸 `CityBreach`(2600,7000) から濁流が越水し、町へ広がっていく。
     - `Flood_City` は z=110 の1枚の平面（27000×16000）で、新しいマテリアル `/Game/Doboroku/Map/Disaster/M_CityFlood`（`Tools/TerrainGen/city_flood_build.py`）を使う。
     - マテリアルの内容：`Reveal` は決壊地点からの半径（UU）。前縁は波打ち、泡が立つ。水深（SceneDepth − PixelDepth）で、建物・縁石・坂に沿った柔らかい水際になり、浅い所は泡立つ。決壊地点から離れる向きの流れ（2相フローマップで、時間がたっても筋が伸びない）、雨の波紋、低い角度で見たときの灰色の照り返しも入れた。
   - C++（`ADoborokuRainDisaster`, `Rain|CityFlood`）：
     - 岸を映すカメラ `CityCameraStart` から、Views[1] のカメラへ引いていく。
     - 岸に茶色のしぶき（`SpawnPuff`）を出す。
     - 木箱・パレット・樽・タイヤ・段ボール・丸太 18個を、NPC 車の道路タイルの上に浮かべて漂わせる。
     - 浸水域の NPC 車は止まって揺れる（`ADoborokuAmbientTraffic::FloodCenter/FloodRadius`）。
     - 雨の間だけ水の明るさを `CityRainDim`(0.3) 倍にする。晴れているときの基準は Brightness 1200。
   - `Disaster_Rain.Views[1].RiseHeight` を 420 から 60 にした。修復のときは、水が決壊地点へ引いていく。
   - PIE で、雨の中と晴れた後の両方を確認した。

## 0.60 直近の作業（2026-09-26）: CPU倍速を1.5〜2.0倍でプレイヤーが選べるように

- Tabパネルの行を「CPU 倍速 ☑ [スライダー] 数値」に変更（`WBP_DebugSettings.Row_CPUFast`）。チェックでオン/オフ、スライダーで 1.5〜2.0（0.1刻み、初期値1.5）。
- スライダーは C++ の `UDoborokuCPUFastSlider`（`DoborokuCPUFastMode.*`）。`UDoborokuCPUFastMode::CPUSpeedScale` を書き換え、同じ行の `Value_CPUFast` に数値を出す。BP側の配線はない。
- CPUの手番中にスライダーを動かすと、その場で速さが変わる（`UpdateCPUFastMode` は目標値が変わったときに掛け直す）。
- PIE確認: 2.0に設定すると、CPUの手番（2P〜4P）で 2.0、クイズ画面で 1.0。

## 0.59 直近の作業（2026-09-26）: Tabの詳細パネルに「CPU 1.5倍速」

デバッグや時間短縮のためのモード。オンにすると、CPUの手番の間だけ世界の時間を1.5倍速にする（global time dilation）。
- 速くなるもの: サイコロ、歩行、演出、Blueprint の Delay など。すべて同じ比率で速くなるので、互いのタイミングはずれない。
- 通常速度のままにするもの: 人間の手番、クイズ画面が出ている間（`bQuizWidgetVisible`）、ゴール後クイズ（`bPostGoalQuizPending`/`Queued`）。クイズは人間もCPUの手番中に答えるため。
- 設定の保存先: `UDoborokuCPUFastMode`（GameInstanceSubsystem、`Source/doboroku_dev/DoborokuCPUFastMode.*`）。セッション中はミニゲームから戻っても残る。
- 時間の切り替え: `UDoborokuDiceTurnWidget::UpdateCPUFastMode` が毎フレーム行う。CPUのマス説明を自動で閉じるタイマーも同じ倍率で進める。
- パネルの行: `WBP_DebugSettings` の `Row_CPUFast`（ミニゲームスキップの下）。チェックボックスはC++の `UDoborokuCPUFastCheckBox` で、BP側の配線はない。
- PIE確認（1P人間＋CPU3人）: CPUの手番で1.5、クイズ画面が出た瞬間に1.0、クイズの後のCPU手番で再び1.5、1Pの手番で1.0。

## 0.63 直近の作業（2026-09-26）: 「GameStartExplanationWidgetRef の読み取り…アクセスはありません」エラー

- 原因：`ShowGameStartExplanation` は「`bGameStartExplanationActive=true` → カメラ移動 → `RetriggerableDelay(ExplanationCameraPanTime)` → 画面を作る」の順だった。待ち時間の間はフラグが立っているのに画面がまだ無い。そこで A／Space（`BP_BoardCamera` の決定チェーン）が押されると、`OnGameStartExplanationConfirmed` が空の参照に `RemoveFromParent` を呼んでいた。そのままゲームが始まり、あとから説明画面だけが出て残る状態にもなっていた。
- 修正：`OnGameStartExplanationConfirmed` の先頭に `Branch(IsValid(GameStartExplanationWidgetRef))` を入れた。画面が出る前の決定は無視する。
- PIE で確認：開始直後に確定を呼ぶと無視され（フラグは True のまま、参照は None）、画面が出てから確定すると閉じてフラグが False になる。エラーは出ない。

## 0.62 直近の作業（2026-09-26）: 重機レースの開始画面で進めない

- 原因：開始画面 `/Game/UI/WBP_RaceIntro` には、コントローラー用の `PadNav`（`UDoborokuPadMenuWidget`）が埋め込まれている。これが決定キー（A／Enter／Space）を消費し、画面上の `BtnStart` の `OnClicked` を呼ぶ。しかし `BtnStart` には何も繋がっていなかった。本来画面を閉じる経路（`BP_RacePC` の `IA_Confirm` → `BP_GS_Race.CloseIntro`）まで決定キーが届かず、進めなくなっていた。§0.49 のコントローラー対応で `PadNav` を埋め込んだときからの不具合。
- 修正：`BtnStart` の OnClicked に「GetGameState → Cast To BP_GS_Race → IntroActive なら CloseIntro」を追加した。マウスのクリックでも閉じられる。
- PIE で確認：盤面からの実際の遷移経路（`OnMinigameStartedHandler` → 到着 → `OpenLevel(Lvl_RaceTest)`）で開始画面を出し、パッドの A を送ると、`IntroActive` が false になって重機の選択・カウントダウン・レースへ進んだ。
- 教訓：`UDoborokuPadMenuWidget` を埋め込む画面では、画面上のボタンが**実際に処理に繋がっているか**を先に確認すること。部品は決定キーを消費するので、繋がっていないボタンがあると、それまで効いていた別経路の決定入力まで止まってしまう。

## 0.61 直近の作業（2026-09-26）: 目線カメラのボタンの見切れ／プロコンが効かない

- **目線カメラのボタン**（`UDoborokuDiceTurnWidget`）：Slate のフォントサイズはポイント指定（17pt≒22.7px）なので、11文字で約250pxになり、幅232のボタンからはみ出していた。15pt・幅262に変更した（右隣の演出画像 x≈275 より手前に収まる）。
- **Steam から起動してもプロコンが効かない**：プロコンは Bluetooth の汎用 HID（057E:2009）で、UE は XInput しか読まない。Steam から起動したエディタ（Steam オーバーレイは注入済み）でも、エディタのプロセスから `XInputGetState` を呼ぶと4スロットとも未接続だった。Steam Input による変換が効いていなかった。
  - 新規 C++ `DoborokuHidGamepad.*` を追加し、ゲームモジュール `FDoborokuGameModule` の起動時に `FWindowsApplication::AddExternalInputDevice` で登録する。
  - HID から直接読み、XInput プラグインと同じ `Gamepad_*` キーとして `MessageHandler` に送る。そのため、既存のメニュー・決定チェーン・ミニゲームの Enhanced Input は変更なしで使える。
  - 対応機種：Switch Pro コントローラー（標準モード 0x3F は HidP で解析、Steam 等が切り替えるフル入力モード 0x30 は独自に解析）、DualShock 4（054C:05C4/09CC/0BA0、仕様書 §2.2）。
  - ボタンは表記どおりに割り当てる：プロコンは A＝決定（FaceButton_Bottom）、B＝戻る、X＝FaceButton_Left、Y＝FaceButton_Top。DS4 は ×＝決定、〇＝戻る。ZL/ZR はトリガー（アナログ値 0/1）。
  - XInput のパッド（Steam Input の変換を含む）が見えている間は、二重入力を避けるため HID の読み取りを止める。2秒ごとに確認している。
  - Build.cs に `ApplicationCore`、`InputDevice`、`hid.lib`、`setupapi.lib` を追加した。
- 確認できたこと：ログ `LogDoborokuHidPad` に「pad 0 connected: Switch Pro Controller」「report id 0x3F」が出て、接続中でも誤入力はなかった。**実際にボタンを押しての確認はユーザー待ち**（私からは押せない）。DS4 は手元に無いので未確認。

## 0.60 直近の作業（2026-09-26）: マップ修正5件（ユーザーのスクリーンショット）

地形・タイル関係は `Tools/TerrainGen/map_fix_0926.py`（変更前の値は `map_fix_0926_backup.json`、`undo("road_bed"|"mound")`）。
1. **左端（x≈47500 の南北道路 `Link_E_*`）のギザギザ**：平らな道路タイルが階段状に並んでいるのに、地形は一定の勾配で削ってあり、各タイルの上り側の端で芝が突き抜けていた。`road_bed()` でタイルごとに地面を「上面−25」まで下げた（1695頂点）。
2. **左下の盛り上がり**（44000,−18000、高さ約1600の丘がタイルを突き抜けていた）：`flatten_mound()` で周囲の高さから補間した面まで下げた。さらに、海岸のタイルから頭を出していたフォリッジの岩 `SM_Rock_07` を1個取り除いた。
3. **PIE を止める（一時停止してエディタ表示にする）と濁流・雨が見える**：演出用アクターは「ゲーム中の非表示（bHidden）」だけで隠していたが、エディタ表示ではこれが無視される。新しい `DoborokuShows::SetHidden`（`DoborokuShowArbiter.h`）で、エディタ上の一時非表示も同時に切り替えるようにした（橋・建設・地震・豪雨の全呼び出しを置換）。
   - `Rain_Curtain` は BeginPlay で非表示にしていなかったので、非表示にした。
   - エディタ上で `Flood_RiverSurge` の非表示が外れていたので、`ADoborokuRainDisaster` が読み込み後の最初のエディタ Tick で非表示をかけ直す。
   - PIE で、豪雨の演出中は表示され、終わると非表示に戻ることを確認した。
4. **左マップ中央の交差点（15000,4500）**：街路 030〜 が街路 092〜094 の横腹に53°で当たる T 字路で、扇形の回転タイル3枚＋すき間埋め2枚＋ラスタから輪郭を取った平板（縁が階段状）が重なっていた。`bend()` でそれらを削除し、B を A の縁まで延ばした台形の口 `Patch_Bend_030` を1枚置いた。重なっていたマンホール `NYC_Manhole_031` も削除した（復元用の値はバックアップにある）。
   - 敷地 `HouseLot_*` の幅300未満の部品（玄関までの通路など）がタイルと同じ高さでちらついていた。`seam_dump.py` でこれらを舗装として数えるようにし、`Fill_*` がその下に潜るようにした。
5. **左マップ右上だけタイルの色が違う**：`Fill_*` のメッシュが接線を再計算しない設定（`recompute_tangents=False`）で、タイルの法線マップが正しく効かず、帯タイル `Band_*`（同じマテリアル）より白っぽく見えていた。`town_fill_build.set_tangents` でビルド時に設定するようにし、`fix_tangents()` で `/Game/Doboroku/Map/Patches` 配下の既存の全メッシュ（Fill・Seams・Patches、計216個）を直した。
- `Fill_*` は `ground_dump` → `seam_dump` → `python town_fill.py all` → `build(…, "all")` で作り直した（132チャンク）。
- 残り：丘のすそに貼ったタイル（例：本流東岸の北端 x≈7000, y≈22500）は、斜面が日光を正面から受けて明るく見える。これは水辺の護岸として意図的に舗装している部分なので、変えていない。
- 未使用の `/Game/Doboroku/Map/Materials/CC/MI_Tile_Fill`（明るさ調整の実験用）が残っている。どこからも参照されていない。

## 0.59 別アカウントへの引継ぎ（2026-09-25 セッション末）

- [`Docs/AI開発メモリ_引継ぎ用.md`](Docs/AI開発メモリ_引継ぎ用.md) を、この HANDOFF の §0.51〜§0.58（ルール変更2件、点検演出、下水処理場放流の増量、CPU間隔短縮とマス説明の自動クローズ、サイコロHUDのパネル比率統一、水門・吹き出し・港の島・止まれ標識・一人称の駒の向きの各種修正、右トンネル／途切れた道路の接続／外周車道のゴール延長／砂州削除／川沿い北区間接続などの道路網完成、そして一人称視点のプレイヤーごと選択式化）まで反映した（新規 §49、§0 の未解決課題テーブルと §24 も更新）。**別アカウントで続きを始めるときは、まず同ファイルの「§0 別アカウントで続きを始めるときに」を読むこと。**
- 未解決のまま残っている主な事項（詳細は同ファイル §0 のテーブル）：マップ全体の仕上げ（マスが歩道からはみ出す所、損傷した橋の仮モデル）、ガラス高層ビル6棟の差し替え、倉庫の設置場所、水門の設置場所（仕様上は河口だが現在は支流中流）、NPC車の交差点重なり、実機キーボード操作の確認、人間2人以上での一人称視点プレイの確認。

## 0.58 直近の作業（2026-09-25）: 人間プレイヤーの一人称視点を選択式に

ユーザーの指定は3点：プレイヤーごとに選べる、ゲーム中いつでも切り替えられる、初期値はオフ。
- **設定の保存先** `UDoborokuFirstPersonSettings`（新規C++、GameInstanceSubsystem、`Source/doboroku_dev/DoborokuFirstPersonSettings.*`）。1P〜4Pのフラグを持つ。
  - `OnWorldInitializedActors`（どのBeginPlayよりも前）の時点で、Doboroku_Main が `bHasSavedGame=false` で開かれたら全員オフに戻す（タイトル・もういちど）。ミニゲームから戻ったときはそのまま保つ。
  - BPから使う関数：`DoborokuGameLibrary.IsFirstPersonEnabled(PlayerNumber)` / `SetFirstPersonEnabled`。
- **切り替えの操作** サイコロHUD（`UDoborokuDiceTurnWidget`）のパネル左上に「目線カメラ：オン/オフ［V］」ボタンを追加した。人間の手番でパネルが出ている間だけ表示される。
  - キーボードの V、パッドの Y（FaceButton_Top）でも切り替わる（IInputProcessor、消費するのはこの2キーだけ）。
  - 切り替わるのは DisplayedTurnPlayer のフラグ。CPUの手番では何も起きない。
- **カメラ（BP_BoardCamera EventGraph）**
  - `bFocusedPieceIsTestSubject` = NOT IsCPUPlayer AND IsFirstPersonEnabled(PlayerNumber)。以前は「1Pの人間」固定だった。
  - 終了条件に「NOT bFocusedPieceIsTestSubject」をORで追加した。歩いている途中でオフにすると、盤面カメラへ戻る。
  - 開始条件から「NOT bWasFocusedPieceMoving」を外した。歩いている途中でオンにすると、その場で一人称になる。
- **PIEで確認した内容**（1P人間＋CPU3人）
  - 初期値オフのまま1Pを歩かせると、盤面カメラのまま。
  - Vでオンにすると次の歩行が一人称になる。歩行中にオフで盤面へ、歩行中にオンで一人称へ切り替わる。到着すると盤面へ戻る。
  - ミニゲームの復帰経路（`SaveStateForMinigame`→`open_level`）を通しても設定が残り、新しい盤面を開くと全員オフに戻る。
  - 2P〜4Pのフラグは1Pを変えても変わらなかった。ただし、人間2人以上での実プレイは未確認。

## 0.57 直近の作業（2026-09-25）: 川沿いの北の区間をつなぎ、つなぎ目を仕上げ

- **家33の移設**：川沿いの道路の北の区間（16→095）は、`Town_House_center_33` と `HouseLot_center_33` がかかっていた。
  - 近くには、道路の通り道を避けて家を置ける空き地が無かった（`house33_move.py`。隣の家と一緒にずらしても家35にぶつかる）。
  - ユーザーの選択で、スタート付近の `Town_Street_016` 沿いの空き区画へ、元の大きさのまま移した。敷地は `DA_Lot_Tight`・前庭250（奥行き2615）、家の高さは敷地−740（元の関係のまま）。元の位置は `house33_move_backup.json`。
  - ゲーム開始時のカメラでスタートのマスを隠さないことを確認した。
  - **注意**：空き区画の探索は、`seam_dump.py`（平らな舗装＋名前の決まった建物）だけでは市役所 `Town_Cityhall_left_49` を見落とした。全部の物を拾う `obstacle_dump.py` を使うこと。
- **北の区間**：`Link_R2_*`（9172）を通した。
  - 道路にかかる植え込み・飾りのマンホール・ごみ箱・木 `River_Tree_2` は脇へずらした。
  - 095の転回広場は削除した。
  - T字路にかぶさっていた `River_Tree_1` も移した。
- **つなぎ目の仕上げ**（`road_finish.py`）：
  - `trim_to_line`：斜めに交わる所で、道路の端の1枚の角が相手の道路の向こう側の縁を越えないよう、長さを縮めた。対象は095、16、085、東端の南北の角。
  - `clip`：角の平板を、その縁の線で切り取った。
  - `cut_crossings`：新しい道路の上を横切る、道路より高い歩道（明るい帯に見える）を、道路の縁で切り分けた。元の値は `cut_crossings_backup.json`。
- 下地タイルを作り直し（132チャンク）、NPC車の道路網を取り直した（203枚）。
- PIE で確認済み：スタートの画面、16のT字路（NPC車が通行）、095の交差点。

## 0.56 直近の作業（2026-09-25）: 外周の車道をゴールまで／交差点・行き止まりの仕上げ

- **外周の車道をゴールまで延長**（`Tools/TerrainGen/goal_road.py` → `road_link_build.polyline("Town_Road_G", "goal_road_plan.json", "Town_Road_235")`、生成物は `Town_Road_G00〜22`）。
  - 車道はルートの左2000を通っているが、マス25〜27の東側は港の水面なので、元の計画（`plan_corridor.py`）はそこで車道を作っていなかった。
  - 新しい経路：`Town_Road_235` の向きのまま800直進 → マス25と26の間でS字に歩道を横切る → 内側（西）を並走 → マス27の83°の角は半径2200の円弧 → ゴールの手前。
  - 折れ線を細かい直線部品に切り、曲がる継ぎ目は `半幅×tan(曲がり角/2)` だけ延ばし、高さを交互に+1して重ねている。マスの円からの余白は既存の車道と同じ（縁から約700）。
  - 終点には転回広場 `Patch_Circle_Goal` を置いた。ゴールのマスにかからないよう、終点の1200手前・ルートから離れる側へ500ずらしている。
- **交差点の仕上げ**（`junction_mouths.py`（ホスト）→ `road_finish.py`（エディタ）、平板はすべて `M_Asphalt_Dark_Gray_Dark`、`Patch_*`、フォルダ Town/Patches）。
  - 口：`SM_road_009` は車線の両側に縁石と歩道の帯が一体なので、街路が道路の横腹に突き当たる所では、車道に縁石の壁がある見た目になる。口の部分の縁石と歩道の帯を、縁石の上面+1の平板で覆った。5か所：既存の2か所（`RM_Street_IslandA_00`、`RM_Street_S2_00`）と、今回つないだ11・19・24。
  - 角：斜めに交わる街路タイルは目地の線がちぐはぐに交差するので、2枚をまとめて1枚の平板で覆った（`Patch_Corner_*`）。東端の道路の南北の角、島の街路（18）、川沿いの道路の両端。
- **川沿いの道路**：本流の東岸の街路085と16を、南北の街路 `Link_R_*`（9138）でつないだ。道路にかかる木2本・植え込み・ごみ箱は脇へずらした。16→095の区間は家（`Town_House_center_33`）がかかるので通していない。
- **転回広場**（`road_finish.circle_end`）：つなぐ先の無い行き止まりの先に、半径1250の円を置いた。029（広場の前）、075・084（島の水辺の手前）、095（川沿い）、049（トンネル横の丘。地面を削った）の5か所。
  - 円の高さは、周りの歩道の上面+1にそろえた（歩道の端が円の縁で止まって見えるように）。
  - 049の脇で丘の上に54高く乗っていた `Town_Sidewalk_203` は、反対側の歩道と同じ高さに下げた。
- **そのままにした行き止まり**：
  - トンネルの奥、橋の予定地
  - `RM_Street_C_00`（岸壁の手前。円を置く場所が無い）
  - `Town_Street_063`（先が土砂崩れの演出の現場と公園）
  - スタート付近の土の歩道（車道ではない。`road_ends.py` はこれも行き止まりとして数えてしまう）
- 地形と道路が変わったので、下地タイル `Fill_*` を作り直し（131チャンク）、NPC車の道路網を取り直した（195枚）。
- PIE で確認済み：ゴールまでの車道と転回広場、19の口、東端の角、島の角、川沿いの道路、049の転回広場。

## 0.55 直近の作業（2026-09-25）: 右トンネルの中まで道路／途切れた道路をつないだ

- **右トンネル**（`Tools/TerrainGen/tunnel_r_build.py`）：`Facility_Tunnel_R` は左と同じモデルで、道路の終わり方も左の延長前と同じだったので、左の配置をトンネル基準の座標でそのまま写した。
  - 屋根の下の地形を道路の勾配どおりに掘った（240頂点、元の高さは `tunnel_r_dig_backup.json`）。
  - 道路 `Town_TunnelRoad_04b` を局所 x −2500〜−849 に足した。勾配は5.3%で、手前の道路の下に30潜り込ませて継ぎ目を隠している。
  - 突き当たりに暗い板 `Tunnel_R_Dark` を立てた。
- **途切れた道路の洗い出し**：`road_ends_dump.py`（エディタ）→ `python road_ends.py`（ホスト、`road_ends.json`）→ `python road_ends_map.py`（`road_ends_map.png` に番号付きで描く）。行き止まりは27か所。つながなくてよいと判断したのは次の端：トンネルの奥、スタート、橋の予定地の川岸、川岸・海岸で終わる街路、路肩の待避所。
- **つないだ所**（`road_link_build.py` の `link(番号, 長さ, 相手)` / `segment(...)`、生成物は `Link_*`、フォルダ Town/Links、地形の元の高さは `road_link_backup.json`、`undo(番号)` で戻せる）：
  - 24：右トンネルの道路 → 外周のルート車道（2300）
  - 19・11：右マップの街路の西端・北端 → 外周のルート車道（500・600）
  - 18：右マップの島の街路 → 隣の街路（800）
  - 16：左マップの街路 → 川沿いの遊歩道（8200）。道路にかかる木 `River_Tree_1` は脇へ1150ずらした。
  - 20・17：左マップ東端の2本の通りを東へ1650延ばし、南北の道路 `Link_E_*`（7649）で結んだ。ビル `Town_Bld_07` と公園 `Park_22` を避けるため東へ900ずらし、丘を削って45°の法面にした。削った範囲にあった森の木（フォリッジ）は取り除いた。
- **つながなかった所**：13（広場で終わる街路。つなぐとボードのルートのすぐ横をスタートまで並走する）、22（外周のルート車道の南端。延ばすとゴールまでのマス3つのすぐ横を通る）、12（山を越える）。
- 地形を変えたので、下地タイル `Fill_*` を作り直した（131チャンク）。NPC車の道路網に `Link_*` の街路タイルを加えた（`town_cars.STREET_PREFIX`、187枚）。
- PIE で確認済み：右トンネル、24、16、東端の道路（NPC車も走行）。

## 0.54 直近の作業（2026-09-25）: 防波堤へ続く砂州を削除

- ゴールの岬の付け根（x≈−29000, y≈−27500）から防波堤 `Facility_Breakwater` の南端（x≈−14000, y≈−23000）まで斜めに延びていた砂州（地形の盛り上がり）を、ユーザーの指示で海底まで下げて消した。防波堤は海の中に立つ形になった。
- 手順：エディタで `get_height_in_region("Landscape", 698, 703, 186, 101)`（x −31000〜−12500、y −30500〜−20500）を読んで `Tools/TerrainGen/spit_remove_backup.json` に保存 → `python spit_remove.py`（ホスト）→ `spit_remove_new.json` を `set_height_in_region` で書き込み。
- 下げ方：z>−300 の頂点のうち、タイル `Fill_*` の下でない所を下げる。タイルの縁から100までは元の高さのまま、そこから700かけて海底の高さ −650 へ下げる。高くすることはない。2676頂点で、最大671下げた。
- 海 `Water_Ocean` は y≈−5000 より北の陸を囲む線の外側を水にする仕組みで、砂州はその外側だったため、地形を下げるだけで海になった（輪郭線は変更していない）。
- 元に戻すときは `spit_remove_backup.json` を同じ範囲に `set_height_in_region` で書き戻す。
- PIE で確認済み：砂州は消え、岬の縁もタイルから直接海になった。

## 0.53 直近の作業（2026-09-25）: 川沿い・海沿いに残っていた芝もタイルに（左右まとめて作り直し）

- ユーザー指摘「川沿いなど不自然に緑が残っている」。原因は、タイルの範囲が「町の輪郭（舗装・敷地・建物を半径3500でまとめた範囲）」の内側だけで、町と水の間の帯（本流の両岸・支流・海沿い）が輪郭の外になっていたこと。町の中でも、低い土地（z<−40）と急な坂（30%超）は芝で残していた。
- 左右を1つの計画 `python town_fill.py all` にまとめ、`town_fill_build.build(start, count, "all")` で作り直した。生成物は `Fill_*`（130チャンク）。旧 `Fill_*` 53個と §0.52 の `FillR_*` 53個は削除した。左右を分けたままだと、境目の x=3000 付近の本流の岸がどちらの計画にも入らないため。タイル模様の向きは、本流より東が左マップの向き（16°）、西が右マップの向き（90°）。
- 水辺の追加ルール（`all` のときだけ有効）:
  - 追加する所：町から6000以内・水から5000以内・z<250（丘と森は除く）・水面の直前（z≧−135）まで。町と地続きの所だけにして、湾の岩のまわりを除いた。
  - 水から2000以内なら、上限を3000延ばして水際まで届かせる（西の岸に細い芝の帯が残ったため）。
  - 水辺では坂の上限を外す（岸の斜面が護岸のようになる）。
  - 水辺を足した後に輪郭をかけ直す（元の輪郭と水辺の帯の間のすき間が残ったため。マス6の南にあったくさび形の芝）。輪郭処理は、距離の近似計算で縁を削ることがあったので、元の範囲を必ず残すようにした。
  - タイルの縁は、今あるタイルから2マス以内に限り、水面の下（z=−175）まで伸ばす（土手の面が水際に見えないように）。
- 診断用に `FILL_DBG="x,y;x,y" python town_fill.py all` を追加。その点がなぜ芝か（町の範囲／公園／障害物／舗装の下／水辺か／高さ）を表示する。
- PIE で確認済み：本流の両岸、マス6の南、ゴール付近の岬、西の岸、全景。芝が残っているのは町の外だけ（防波堤へ続く砂州、左マップ東端の海岸、湾の岩、森との境目）。
- 未整理：使わなくなったメッシュのアセット（旧 `SM_FillR_*` 53個など、`/Game/Doboroku/Map/Patches/Fill`）が残っている。どこからも参照されていない。

## 0.52 直近の作業（2026-09-25）: 右マップを全面タイル化

- 左マップ（§0.46）と同じ方針で、右マップ（本流の西、x<3500）の町を地面に沿わせたタイルのメッシュ `FillR_xx_yy`（53チャンク、`MI_Tile_Block`、フォルダ Town/Fill）で覆った。芝を残すのは、公園・住宅の庭と敷地・低い土地（水辺）・急な坂（本流の西岸の堤防 `Levee_W` の土手など）・町の外だけ。
- 流れ: `seam_dump.dump()` と `ground_dump.dump("ground_right.json", -48000,-28000,3200,28000,200)`（エディタ）→ `python town_fill.py right`（ホスト。`town_fill_plan_right.json`、プレビュー `town_fill_preview_right.png`、マスク `town_fill_plan_right_mask.json`）→ `town_fill_build.build(start, count, "right")`（エディタ、1回20チャンクで約10秒）。元に戻すときは `town_fill_build.clear("right")`。
- スクリプトの変更（元のファイルは `*.bak_20260925`）:
  - `town_fill.py` に左右の切り替え（`SIDES`）を追加。右は x≥3000 を切り捨てて、左の `Fill_*`（x≥3000）と重ねない。
  - **計画範囲を町の外へ `TOWN_R×2+3000` 広げた。** これまでは範囲の端で輪郭の収縮が効かず、町が範囲の端に接すると一直線の帯が残っていた（右マップの最初の計画で発覚。左マップは作り直していない）。
  - `seam_dump.py` に `toggle` を追加：非表示の平らな部品と、BuiltSwitch の `HideWhenBuilt` に入っている平らな部品。右マップでは、その下は奥まで敷き、高さは重なる部品のうち一番低い面の下に抑える。下水処理場は、建設前の工事現場 `Site_Sewage_00` と建設後の敷地 `Sewage_Site_Base` の形が違うため、この処理が無いと建設の前後どちらかで芝の線が出る。
  - `seam_dump.py` の障害物に `Town_Mid`（中層ビル）・`SF_Bakery`・`SF_ConvenienceStore` を追加（`_Apron` は舗装のまま）。
- 右マップの古いすき間埋め `Seam_*` 57個のうち、新しいタイルで完全に覆われる44個を削除した（名前は `Tools/TerrainGen/seams_right_remove.json`）。残した13個は芝の上にはみ出している物で、高さは「足元の最高点＋3」の平らな板なので新しいタイル（地面＋2）より常に上にあり、チラつかない。
- PIE で確認済み: 右マップ全景・支流と本流の間の島・下水処理場のまわり（建設前と、`BuildMajorConstruction(p,3,"SewageTreatmentPlant")` で建てた後の両方）。芝のすき間や一直線の縁は無し。

## 0.56 直近の作業（2026-09-25）: サイコロHUDの縦つぶれ

- 配布のパネル画像（`doboroku_dice_ui_ue_ready_v2.zip` の 480×120＝4:1）は、元のアトラス（`99_Source_Atlas.png`）から切り出すときに縦が縮められていた。アトラス上の比率は、手番パネル 約2.55:1（上のきらきら込み）、CPU・結果パネル 約3.45:1。
- 画像は作り直さず、`UDoborokuDiceTurnWidget::LayoutPanel` で状態ごとに表示枠をその比率にした。経緯：まず元の比率どおり（手番 480×188、CPU・結果 480×139）→「大きさが違いすぎる」→ 外枠の高さを揃える（手番 401×157）→「横幅も揃えて」。2種類のパネルは元の絵の比率が違う（手番の外枠 約2.9:1、ほか 約3.45:1）ので、幅・高さ・ゆがみなしは同時に満たせない。ユーザーの選択で**全パネルの外枠を 401×128 に統一**（手番は縦−8%、ほかは縦＋10% のゆがみを許容。手番の画像はきらきら込みで 401×145、外枠は画像の高さの88.5%）。重ねるサイコロ・数字・効果画像は枠に対する割合で配置、数字のフォントは46。`WBP_TurnHUD` の `DiceTurnUI` の枠は 401×201（上端 −251）。PIE で手番・振っている最中の両方を確認。

## 0.55 直近の作業（2026-09-25）: 点検演出／下水処理場の放流を増量／CPU手番の自動進行

- 点検演出（新規 C++ `ADoborokuInspectionShow`、レベルの `Show_Inspection`）：`InspectDisasterPrevention` の成功時に `GameState.InspectionCount` を+1 するようにし、その増加で再生する。カメラが 橋の耐震補強 → 建物の耐震補強 → 水門 → 擁壁 を順に巡り（カメラ位置は各施設の既存演出と同じ）、施設を光らせて「異常なし！」、最後に「点検完了！ 町の防災施設はどこも異常なし／安全ポイント +1」。全体で約11秒。ターンの停止は新しい `bInspectionEventBlocking`（`IsTurnInputBlocked` の OR と `GShowFlags` に追加）、ほかの演出とは `DoborokuShowArbiter` で順番待ち。PIE で開始〜停止解除まで確認。
- 下水処理場の放流（`outfall_plume.py` の `rebuild_outfall()`）：旧水路は地面と敷地の床板に埋もれ、水は 12×7m の板だけだった。処理場の壁から平らな水路（幅14m、水面12m）→ 海岸の斜面に沿った放流路（約25°）→ 海に入った所から泡の帯、の順に作り直した（`Sewage_Outfall_Chute` を新規、`ShowWhenBuilt` に追加）。泡の帯の起点も移した（`MOUTH` / `YAW` −100）。
- CPU の間隔：`BP_DoborokuGameMode` がゲーム開始時に設定する `CPUTurnDelay` を 5.0→3.5、デバッグ設定の `Slider_CPUDelay` の初期値も 3.5。
- CPU の手番のマス説明：`UDoborokuDiceTurnWidget::UpdateCPUTileExplanation` が、表示中の手番（`DisplayedTurnPlayer`）が CPU なら 3.5 秒（`CPUTileExplanationTime`）で `GameMode.OnTileExplanationConfirmed`（ボタンと同じ処理）を呼んで閉じる。人間の手番はボタン待ちのまま（PIE で、人間の手番では閉じないことを確認）。

## 0.54 直近の作業（2026-09-25）: 通常クイズの正解発表のルビ／下水逆流の説明文／点検の仕様確認

- 通常クイズ `WBP_Quiz`：正解発表の帯 `TXT_Note` を RichTextBlock に差し替え（`Tools/UI/ruby_text.py`、ゴール後クイズ §0.51 と同じ手順）、「せいかいは A ！」×4 を「正解〈せいかい〉は A！」に、初期文言を「ゴールしたので見ているだけです」に。帯 `NoteBorder` は縦 0.295〜0.405。PIE で表示を確認済み。
- 豪雨・下水の逆流の被害メッセージ（`DoborokuRainDisaster.cpp` の `DamageMain/DamageSub` の2番）：「マンホールから水がふき出した！」／「川の水が下水管を逆流してきた！　水門がなかったので、防げなかった」。PIE で確認済み。
- 点検（仕様書 §7.2・§9.2・§11.1）：実装 `InspectDisasterPrevention` は仕様どおり（条件：防災建設4種すべて完成・被害なし・コイン1枚以上 → コイン−1、安全＋1、フラグなし）。**§9.2 の「短い点検演出」は未実装**（得点の表示だけ）。

## 0.53 直近の作業（2026-09-25）: ルール変更2件（ユーザー決定、確定版仕様書からの変更）と CPU 行動結果の文言

- **ゴール後クイズの参加上限（仕様書 §4.4／§7.5「各プレイヤー最大3問」）を撤廃**：ゴール後の待ち時間対策。`BP_DoborokuGameState::RunPostGoalQuizPhase` の `PostGoalQuizAnsweredCount < 3` の比較4か所を `< 999999` にした（回数の記録 `RecordPostGoalQuizResult` はそのまま）。PIE で、5問答えたゴール済みプレイヤーが次の問題の参加者に入ることを確認。
- **防災成功ボーナス（仕様書 §10.4「安全＋1」）を＋2に**：`ProcessDisasterCandidate` の `SafetyPoints + 1` 6か所（主要建設・防災建設・グレードアップ防御）を `+ 2` に。演出メッセージの「安全ポイント +1」3か所（`DoborokuBridge.cpp` / `DoborokuQuakeBuildings.cpp` / `DoborokuRainDisaster.cpp`）も「+2」に。PIE で、堤防が浸水を防いだとき安全ポイントが 2→4 になることを確認。1回の災害で入るのは1か所だけなので、上限は1災害あたり2点。
- CPU 行動結果：「道路舗装を建てました」「〜の耐震補強を建てました」を「〜を行いました」に（`UDoborokuGameLibrary::AddAutoRuby` の固定フレーズ）。建物・施設（下水処理場・水門など）は「建てました」のまま。
- 仕様書（`Docs/土木すごろく_ゲーム仕様書_確定版_v1.0.md`）の本文は書き換えていない。

## 0.52 直近の作業（2026-09-25）: 放流・水門・吹き出し・港の島・止まれ標識・一人称の駒の向き

- 下水処理場の放流（`Tools/TerrainGen/outfall_plume.py`）：`MI_Outfall_Water` を Speed 0.7→2.6・FoamStart 0.8→0.35 に。放流口から海へ広がる泡の帯 `Sewage_Outfall_Plume`（新規 `M_OutfallPlume`、Unlit 半透明の Custom HLSL）を追加し、`BuiltSwitch_SewagePlant.ShowAfterBuilt` の最後に入れた（演出の最後に放流口から伸びる）。向きは yaw −108（港のクレーンの陰を避け、桟橋と砂浜の間の水面へ）、高さ −95（−142 だと PIE の波に埋もれた）。放流の板 `Sewage_Outfall_Water_1` も −110 に上げた。演出カメラ（CameraOffset (1000,−8900,6485)、Rotation pitch −38 / yaw 75）を、処理場と放流の両方が入る位置に変えた。
- 水門（`Tools/TerrainGen/watergate_channel.py`、変更前は `watergate_channel_backup.json`、`restore()` で戻せる）：水門は川の中心から西へ600ずれていた。東岸は道路（川の中心から+1425）が川べりに沿っているので水門を動かせず、水門の前後±5000の区間で川筋（地形）を600西へ寄せて、水門に対して左右対称にした。`Water_River_Branch` のスプライン点1・2の川幅を+900（寄せた西岸まで水面が届くように）。**仕様上の水門の建設予定地は「河口」**（マップ生成手順 v1.1 §5）で、今の位置は支流の中流。移設するかはユーザーに確認中。
- 吹き出し（`ADoborokuFacilityBubble` / `ADoborokuTrafficCar`）：近くで駒が歩いている（`bIsMoving`）間だけ表示し、止まったら同じフレームで消す。旧 `ShowTime`（新しく近づいた駒に5秒）は廃止し、`MovingHoldTime`（既定0）に置き換えた。PIE で、止まっている間に表示されるフレームが0であることを確認済み。
- 港の離れ島2つ（(-23700,-21250) と船の先の (-26000,-16600)）を海底の高さ（約−550）まで下げた。変更前は `harbor_islands_backup.json`。港の南を東西に横切る細長い陸地は本土とつながっているので残した。
- 止まれ標識：工事マス横の `SF_StopSign_00`〜`06`（ルートから0.7〜2.4m）を削除。`street_furniture.py` も、旧 US 標識の位置には置かないように変えた。T字路の7本（07〜13）は残した。
- 一人称の駒の向き：`UDoborokuGameLibrary::GetPieceFacingTarget`（新規）。一人称のとき（視点がどれかの駒）は、待機中の駒が全体カメラ（プレイヤーのポーンのカメラ）の方を向く。それ以外は今までどおり、今のカメラの方を向く。`BP_PlayerPiece::Tick` の `GetPlayerCameraManager→GetCameraLocation` を、この関数に置き換えた。

## 0.51 直近の作業（2026-09-25）: サイコロHUDの揺れ／ゴール後クイズの説明／マス説明の改行

- サイコロHUD（`UDoborokuDiceTurnWidget::NativeTick`）：フェード計算が `Target > Op ? +Step : -Step` だったため、表示中（Op=1）に毎回1段下がり、不透明度 1.0⇔0.93・拡大率 1.0⇔0.996 を2〜3フレームごとに往復していた。これが「ずっと小刻みに揺れる」の真因（§0.50 のアイコン揺れ撤去とは別）。`FMath::FInterpConstantTo` に変更。PIE で表示中80フレーム連続で 1.0 一定を確認。
- ゴール後クイズ（`WBP_PostGoalQuiz2`）：説明帯 `TXT_Note` をルビ付き RichTextBlock に差し替え（`Tools/UI/ruby_text.py`）、文言を「ゴール後クイズ　ゴールした人だけが答えるよ（正解〈せいかい〉で知識〈ちしき〉＋1）」に。帯 `NoteBorder` を縦 0.300〜0.405 に広げて枠内に収めた。結果表示「せいかいは A ！」×4 も「正解〈せいかい〉は A！」に（隠し `TXT_Timer` 経由で `TXT_Note` に写される作り）。PIE で表示確認済み（結果表示の見た目は未確認）。
- マス説明（`WBP_TileExplanation`）：`TXT_Description` の自動折り返しが実寸より狭い幅で働き、手動改行の行を途中で切っていた（「選ん／で、」）。自動折り返しを OFF にし、全文を1行24字以内・2行に書き直した（`Tools/UI/tile_texts.py` の `apply()`）。PIE で建設マスが2行で表示されることを確認。

## 0.49 直近の作業（2026-09-24）: 水門を Tripo モデルに差し替え

- ユーザー提供の `Docs/マップ/3Dモデル/水門.zip`（OBJ）を取り込んだ。ファイル名が日本語なので、展開後に ASCII 名（watergate.*）へ変え、.obj の mtllib と .mtl の map_Kd も書き換えてから `import_models.run(["WaterGate"], src)` → `bake_models.bake("WaterGate")`（全幅7300で焼き込み）。
- 配置は `Facility_WaterGate`（フォルダ Facilities、Movable、常時ロード）。支流の y≈6500、今までの場所から門の軸方向に600ずらし、倍率0.62、底 z=−350、yaw −169.6（正面＝下流＝南のカメラ側）。
  - 倍率と位置の決め方：西岸の道路（`Town_Road_128`〜`135`）とガードレールが川べりに沿っているので、両岸の道路・遊歩道に当たらない最大の大きさに合わせた。支流のほかの場所は、どこも片岸がすぐ道路か遊歩道で、河口は川幅が広すぎた。
  - **モデルの底は画像の「地面」なので、川底（−760）ではなく岸の高さの少し下（−350）に置く。** 川底に置くと下半分と袖壁が水に沈み、浮いて見えた。
- `BuiltSwitch_WaterGate.ShowWhenBuilt` を新しいモデル1体に差し替え、基本形状の仮の水門（`WaterGate_*` 34部品）は削除した。元に戻すときは `watergate_build.build()`（部品を作り直し、ShowWhenBuilt にも登録し直す）→ `Facility_WaterGate` を削除。
- PIE で確認済み：開始時は非表示、`BuildDisasterPrevention(p, 2, "FloodGate")` で演出が始まり、演出カメラに川をまたぐ水門が映る。演出後、手番のブロックが解除される。

## 0.50 直近の作業（2026-09-25）: 修正6件の続き

- サイコロ HUD：
  - 回転中のサイコロの絵を ±12°・約5Hz で左右に振っていたのをやめた。これが「揺れ」の原因だった。効果線の点滅もゆるやかにした。
  - 1の目の画像で、赤い点が上の縁に描かれていたのを直した。PowerShell の配列が平坦化されていた。
- マス説明：
  - 名札をルビ付きの画像 `T_Supervisor_Name_Ruby` に差し替えた。
  - 説明文は、意味の切れ目に手で改行を入れ、すべて2行以内にした（`Tools/UI/tile_texts.py` の `apply()`、折り返し幅 1150）。
- CPU の行動結果：`AddAutoRuby` → `ExpandRuby` を通して RichTextBlock に表示する（例：「2Pが橋の耐震補強（たいしんほきょう）を建（た）てました」）。
- 駒の顔の黒つぶれ：駒のマテリアル全14個に、基本色による弱い自己発光（100）を加えた。
- 下水処理場の水面：Niagara では作れないため、動くマテリアルで表現した（`Tools/TerrainGen/plant_water.py`）。
  - 沈殿池2つは、波紋・回るかき寄せ機の腕・縁のあふれ泡。反応槽は、泡。
  - 建設演出では、本体の直後に現れる。

## 0.49 直近の作業（2026-09-24 夜）: UI・操作・演出の修正10件

- タイトル画面：選択中ボタンの黄色い縁取り（`Glow_Start`/`Glow_End`）を `RenderOpacity 0` で非表示にした。
- 人数・CPU強さの設定画面：中央の値表示を作り直した。
  - 角丸パネルと下の厚み（`*ValueDepth`）を付け、フォントを BIZ UDゴシック Bold（`/Game/Doboroku/UI/Fonts/F_BIZUDGothicB`）にして、文字を中央に置いた。
  - パネルの色は選択に連動する（Tick の `SetBrushColor`）。人数は黄・青・赤・緑、CPUの強さは緑・青・赤。
- ゲーム開始説明の「ゲームスタート！」ボタン：枠を画像と同じ 3:1 にして、縦のつぶれを直した。
- クイズの回答者バッジと、サイコロ HUD の画像：2のべき乗サイズとミップマップで作り直した。サイコロの目の画像は端が切れていたので描き直した。
- サイコロ HUD（`UDoborokuDiceTurnWidget`）：状態が切り替わる前に 0.35 秒の猶予を入れて、揺れとチカチカを止めた。
- マス説明 UI：現場監督の名札を人物の下へ移し、説明文を上下中央に置いた。
- 演出メッセージを、ひらがなの分かち書きから漢字＋ルビに書き換えた。
  - 対象は橋・地震・豪雨・建設の各演出。書き方は `{漢字|よみ}` で、`SetWidgetText` の中でルビ用の書式に変換する。
- 下水処理場：`Tools/TerrainGen/sewage_site.py` で敷地を作った。
  - 暗い色の敷地・車道からの進入路・植え込みを加え、演出を段階的にした（敷地 → 本体 → 放流路 → 植え込み）。
  - 模型の明るさは 0.072。本体の中に食い込んでいた公園 `Park_00` の小物は、北へ 900 ずらした。
- パン屋：マス8の北（-10290, 4062）に移し、正面を南（カメラ側）に向けた。
- 一人称視点：カメラの近くにいる他の駒を一時的に非表示にするようにした。赤・緑の泳ぎ用メッシュに青のマテリアルが付いていたのも直した。
- キーボード：次の3つを直した。
  - パッド用メニューが、押せるボタンの無いときもキーを消費していた。
  - パッド用メニューが、ボタンにフォーカスを移していた。
  - サイコロ HUD のボタンが、クリックでフォーカスを奪っていた。
- 未確認：
  - キーボードでの実際の操作。Python からは Pawn のキー入力を送れないため。
  - 一人称視点で他の駒の色がおかしくなる現象そのもの。再現できず、原因と考えられる状況への対策を入れた。

## 0.48 直近の作業（2026-09-24）: ガードレール・止まれ標識・コンビニ・パン屋

- ユーザーが `Docs/マップ/3Dモデル/` に追加した4点（コンビニ.zip / パン屋.zip / ガードレール.zip / 止まれの標識.zip、いずれも Tripo の OBJ）を取り込んだ。
  - 取り込み `import_models.run([...], src)`（取り込み元フォルダを引数で渡せるようにした）→ 焼き込み `bake_models.bake(lid)`。
  - 大きさ：ガードレール 長さ1500×高さ347、標識 高さ1300、コンビニ 4200×2810、パン屋 3000×2060。アセットは `/Game/Doboroku/Map/Models/<ID>/SM_DT3D_<ID>`。
  - **正面はほかの Tripo モデルと同じローカル +Y**（yaw = 向けたい方向の角度 − 90）。パン屋の背面は真っ白なので、正面は南（カメラ側）に向ける。
- 配置は `Tools/TerrainGen/street_furniture.py`（`plan()` で確認、`clear()` → `build()` で作り直し）。生成物は `SF_*`（フォルダ Town/StreetFurniture）。
  - 止まれ標識14本：工事マス横の米国式 STOP 標識 `Prop_Sign_*` 7本を削除して同じ位置に置き換え（南向き）。ほかに T 字路の側道側の左の路肩に7本（接近する車の方を向く。カメラからは裏が見えるものもある）。小物と重なる所には置かない。
  - ガードレール20枚：道路の外側の地面が大きく下がる（水辺・坂）所に沿って置く。主に支流沿いの道路と港の脇の道。マス・ベンチなどの小物の近くは除外。
  - パン屋：トンネルへ向かう道（`Town_TunnelRoad_03`）の脇、南東向き。コンビニ：ルートの U ターン道路の内側（`Town_Road_144`）、道路向き。どちらも足元に舗装の板（パン屋はベージュ、コンビニはアスファルト）。コンビニは水路と歩道に挟まれて駐車場を置く奥行きが無い。駐車場付きの配置（`SHOPS` の `lot=True`）は、場所ができたら使える。
- 未確認：PIE での見た目（エディタのビューポートで確認済み。マテリアルは既存の DT3D 住宅と同じ `M_DT3D`）。

## 0.47 別アカウントへの引継ぎ（2026-09-24）

- **別のアカウントの Claude が続きを行う。最初に [`Docs/AI開発メモリ_引継ぎ用.md`](Docs/AI開発メモリ_引継ぎ用.md) の「§0 別アカウントで続きを始めるときに」を読むこと。** 作業環境、ユーザーとの約束（日本語で返答、報告の最後に不足アセットの一覧、トークン節約）、未解決の課題、ユーザー確認待ちの事項をまとめてある。自動メモリはアカウントごとに別なので引き継がれない。その内容は同ファイルの §1〜§47 に写してある。
- この HANDOFF に記録が無かった 2026-09-24 の作業（別セッションで実施）：
  - コントローラー対応（Switch Pro）：`UDoborokuPadMenuWidget` を各画面に埋め込み、`BP_BoardCamera` にゲームパッドの A ボタンを追加。ミニゲームの入力割り当ても追加（引継ぎ用 md §44、CLAUDE.md「2026-09-24 コントローラー」）。
  - 説明 UI のふりがな：マス説明・演出メッセージ・ミニゲームの説明と結果・ゲーム開始説明の画像（引継ぎ用 md §45、CLAUDE.md 末尾）。
- 次の候補：右マップの全面タイル化（§0.46 と同じ手順）、マップ全体の仕上げ。そのほか、ユーザー確認待ちの3件がある（ガラス高層ビル6棟の差し替え、倉庫の設置場所、STOP 標識の削除）。

## 0.46 直近の作業（2026-09-24）: 左マップを全面タイル化、道路の抜け、トンネル

- 全面タイル化の流れ: `seam_dump.py` と `ground_dump.dump("ground_left.json", 3000,-26000,50000,26000,200)`（どちらもエディタ）→ `python town_fill.py`（ホスト）→ `town_fill_build.build(start,count)`（エディタ、1回16チャンク程度）。
  - 左マップ（x>3500）の町の範囲（舗装・敷地・建物を半径3500でクロージングした輪郭）を、地面に沿わせたメッシュ `Fill_xx_yy`（53チャンク、`MI_Tile_Block`）で覆った。
  - 芝を残すのは次の場所だけ：公園（小物の外接箱＋450）、住宅の庭と敷地、地面が−40未満の所、傾き30%を超える所、町の外。
  - 頂点は「地面＋2」の高さに置く。ただし既存の舗装の下では、その舗装面より1.5下に抑えるので、既存の物は必ず上に見える。
  - 左マップの旧 `Seam_*` は削除した（60個）。元に戻すときは `town_fill_build.clear()`。
- 道路: 北・中央・南の通りの東端がタイル1枚ぶん抜けていたので、坂に合わせて傾けたタイル `Town_Street_010g/048g/062g` を追加した（高さの誤差は1未満）。NPC車の道路網は `town_cars.traffic()` で取り直した（167枚）。
- トンネル（`Facility_Tunnel_L`）:
  - モデルは丘に貼り付いた入口で、奥（ローカル x −2200 から後ろ）は屋根で覆われている。穴の中は丘の地形がせり上がっていて、芝が見えていた。
  - 屋根の下の地形を道路の勾配どおりに掘った（元の高さは `tunnel_dig_backup.json`）。
  - 道路 `Town_TunnelRoad_00b` を1620延ばした。
  - 突き当たり（ローカル x=−850）に暗い板 `Tunnel_L_Dark`（`M_TunnelDark`、Unlit）を立てた。

## 0.45 直近の作業（2026-09-24）: 町のタイルの細かい継ぎ目

- 流れ: `seam_dump.py`（エディタ内で平らな舗装・敷地・建物の向き付き矩形を `seam_dump.json` に書き出す）→ `python pave_seams.py`（ホストで実行。ラスタ化とクロージングで、幅2000未満の芝のすき間を検出し、`pave_seams_plan.json` と `pave_seams_preview.png` を出力）→ `pave_seams_build.py` の `build(start, count)`（エディタ内で1回40個ずつ）。
- `Seam_NNN`（120個）: すき間を埋める `MI_Tile_Block` の平板。舗装の下に300潜り込ませている。タイル模様は、いちばん多く接している舗装と同じ向き。
- `SeamCorner_*`（3個）: 道路タイルを扇形に回して作っていた曲がり角（`Town_Street_Corner_050/030`、`Fix_StreetGap_*`、`Town_Street_076`）を、上から1枚のアスファルトで覆ったもの。
- 除外: 公園の小物から1500以内、マスから1350以内、土の道のまわり。地面が水面より低いものは作らない（3か所を除外）。
- 元に戻すときは `pave_seams_build.clear()`。既存のアクターは消していない。
- 見つけた別の問題: NPC 車（`ADoborokuAmbientTraffic`）は前方の車しか見ていないので、交差点で交差する車どうしが重なる。

## 0.44 直近の作業（2026-09-24）: ねじれたガラスタワーの差し替えと追加アセットの評価

- `Town_Bld_05/07/09/11`（TwistedTower）を Tripo の建物に差し替えた。元の値は `Tools/TerrainGen/tower_swap_backup.json`。同じ系統のガラス高層 `Eco_Building_Grid`（`Town_Bld_01/02/04/06/10/12`）は残っている。
- 追加アセットの評価: 使ったのは `Modular_Rural_Cabin` の `Picnic_Table`（×5、公園23か所中11か所に `Park_NN_Picnic`、`park_tables.py`）。倉庫 `SM_Warehouse_Building`（×4）は見た目は合うが、道路につながる空き地が無く未配置（`warehouse_yard.py` は準備済み。どの候補も私道が家にかかる）。
- 使わなかったもの: Rural の松・キャンピングカー（リアル調）、Old West の商品（小さすぎる）、Procedural Building Generator（リアルなスラム調）、`Power_Pole`（仕様書§11で電柱は禁止）、`Road_Sign`（米国式のひし形標識）。
- 工事マス横の `Prop_Sign_02..26`（米国式の STOP 八角形標識、7本）も同じ理由で世界観に合わない。消すかはユーザー確認待ち。

## 0.43 直近の作業（2026-09-24）: 演出・マップの品質アップ（第1弾）

- 災害: 修理（水が引く・ふたが戻る）と防御（堤防があるときの氾濫・擁壁で防いだ土砂崩れ）を PIE で確認した。川の修理は、水が引きながら徐々に薄くなるよう修正。地震で建物が壊れるとき、家を包む土ぼこりが立ち、がれきが上から落ちて跳ねるようにした。
- 建設: 部品がせり上がるときに足元から土ぼこり、ロードローラーの後ろにも土ぼこり（共通部品 `ADoborokuPuff`）。水門を川をまたぐ本格的な形に作り直した。
- 右マップ: 支流西岸に遊歩道（ベンチ・街灯・並木）を追加。家を追加できる空き区画は無かった。
- 未着手: マップ全体の仕上げ（左マップの余白、マスが歩道からはみ出す部分、損傷した橋の仮モデル等）。

## 0.42 直近の作業（2026-09-23）: 豪雨の氾濫・逆流・雨の強化

- 川の氾濫: 平面6枚の継ぎはぎを、川に沿った1枚の濁流面に置き換えた。濁流の先端が上流から流れ下り、地形の低い所へあふれ、泡立った縁と雨の波紋がつく。堤防がある場合は堤防の内側に収まる。
- 下水の逆流: マンホール3つのふたが吹き飛び、濁った水が噴き上がり、しぶきが落ちて、道路に水たまりが円状に広がる。
- 雨: 太く速く密度の高い雨筋、突風の帯、近景の大粒の雨、濃い霧、稲光を加えた。
- PIE で、氾濫・逆流とも発生から定着までをスクリーンショットで確認済み。修復の演出と、堤防がある場合の氾濫は未確認。

## 0.41 直近の作業（2026-09-23）: 土砂崩れ演出と豪雨演出のクオリティアップ

- 土砂崩れ（豪雨・地震共通）: 茶色の板＋せり上がる岩 → 地形に沿った立体的な土砂の塊（崩れた跡の地層・崖を越える崖錐・麓の扇状地）が上から流れ下り、岩20個・倒木2本が崩れた跡から転がり落ちる。豪雨は小石がこぼれてからゆっくり濡れた泥が流れ、地震は一気に崩れて土ぼこりが立つ。演出カメラは土砂全体が見える位置に変更。修復は土砂が先端から引いていく。
- 豪雨: 雨が上へ昇って見えていたのを修正（ワールド座標で下へ落ちる3層の雨筋、風で少し斜め）。雨の円柱はカメラを中心に囲む方式にし、全景（町全体に雨）→被害地点へカメラが寄る流れに変更。
- PIE で豪雨・地震の土砂崩れ、修復、全景→被害地点の流れを確認済み。**擁壁で防いだとき（小石が崖の手前で止まる）は未確認。**

## 0.40 直近の作業（2026-09-23）: 街区の舗装の作り直し／左マップ右下の道路とローラー

- 街区ピースがばらばらに見える → 旧 `Pave_*`（433枚、ワールド軸の格子＋縁石ピース）を撤去した。代わりに `pave_bands.py` で、歩道の外側に街路と平行な平らな舗装 `Band_*`（280枚）を敷いた。左マップは街区ごとに一続きの舗装面になった。
- 左マップ右下の道路の接続 → 舗装後の車道を、マス6の下で折れる1本の中心線に揃えた（幅1500、角は留め継ぎ）。南の街路とは、街路に直角な連結路でT字に接続した。岩と海の方へ飛び出していた部品も解消した（`road_fix_se.py`、元の状態は `road_fix_se_backup.json`）。舗装前の土の道も同じ形に合わせ、吹き出しの車 `Town_Car_3` は行き止まり区間の上に移した。
- ローラーの挙動 → C++（`DoborokuBuiltSwitch`）で、区間の間をベジェ曲線で走り、向きは前後の位置から求めるようにした。経路は、南の街路の角→連結路→車道→川の手前でUターン→歩道→スタート。PIEで毎フレーム記録し、向きの急な振れがないことと、演出後に手番のブロックが解除されることを確認済み。

## 0.39 直近の作業（2026-09-22 夜）: 追加修正とマップ再構成

- ① 道路舗装の「after」吹き出しが舗装前に出る → ルールの IsBuilt は選択した瞬間に立つので、`ADoborokuFacilityBubble` は同じ MajorIndex の
  `ADoborokuBuiltSwitch.bShownBuilt`（演出で実際に切り替わった後）を見るようにした。
- ② 建設メニューがごく小さく出る → レイアウトをテクスチャの `GetSizeX/Y` から計算していた（エディタでテクスチャがコンパイル中だと仮の小サイズ）。素材の実寸を定数で持つよう修正。
- ③ 港とマスの重なり → `Facility_Harbor` を +X に2300移動。
- ④ 耐震補強の対象を青い家→赤い家（`SM_DT3D_House_B2`）に変更（`Town_House_left_13/14`）。
- ⑤ 複数人数のクイズ → `UDoborokuQuizTurnWidget`（`WBP_Quiz`/`WBP_PostGoalQuiz2` の子 `QuizTurn`）が親の `HumanPlayerRef` を
  「未回答の最初の人間」に毎フレーム差し替え、人間2人以上なら「○Pのばん！」を表示（素材 `T_DT_Speech_1..4`）。
- ⑥ 獲得表示のタイミング → `IsTurnInputBlocked`（自分のフラグを除く）が false になってから0.6秒後に表示し、
  表示中は新フラグ `GameState.bScorePopupBlocking`（IsTurnInputBlocked のOR）で次の手番を止める。
- ⑦ ダムが見えない → ダム(幅15000)が幅1500の峡谷に埋まっていた。`set_height_in_region` で下流の谷をダム幅まで掘り、ダムの下は -700 に
  （削るだけ、土砂崩れ現場は元の斜面を復元、浮いた木30本を除去）。元の高さは `Tools/TerrainGen/dam_region_backup.json`。
- マップ: 右マップをU字道路の内側で再構成（`Tools/TerrainGen/plan_right.py` → `rm_plan.json`、適用 `apply_right.py`、生成物は `RM_*`/`HouseLot_right_*`）。
  東西の生活道路2本＋南北道路（北でU字道路に直角合流、南は港へ）、家6軒を敷地付きで道路に向けて配置、2本の道路の間は下水処理場予定地、南に公園。
  平行合流していた北の脇道（`Town_Street_113-120`）ほか旧スタブは削除。中央の島: 連絡路で島の道路と2本の街路を接続し、家3軒を敷地付きで再配置
  （LowPoly 3軒 center_26/27/32 は重なるため削除）、下の街路は海沿いの散歩道に。⑪ `Center_Plaza`/`Center_Parking` を通りまで延長、`Lot_Base_Bld_00` に小道。
  **未着手**: 左マップの余白・森との境界の段階的な緑地・川沿い遊歩道の追加。

## 0.38 直近の作業（2026-09-22 後半）: 不具合修正まとめ（災害/ミニゲーム/ゴール/結果画面/一人称/赤い家）

- **テスト用の道具**: `UDoborokuDebugLibrary`（C++）の `SetPropertyByName(obj, name, "値")` / `GetPropertyByName` —
  PIE中にPythonの `set_editor_property` が「cannot be edited on instances」で拒否するBP変数も書ける。
  `GameState.DebugFixedDice`（int, 0=ランダム）で `RollDice` の出目を固定できる（`SetPropertyByName(gs,"DebugFixedDice","3")`）。
- **①「災害マスで何も起きない」**: 地震の候補「建物の損傷」(DT_Damages 5) と建物の耐震補強 (Prevention 1) に演出が一切無かった。
  新規 `ADoborokuQuakeBuildings`（`Disaster_QuakeBuildings`、対象 `Town_House_left_13/14`、がれき `Quake_Rubble_00..13`）:
  補強完成→赤い耐震住宅(`SM_DT3D_House_Stylized`)へ差し替え／被害→揺れ・傾き・がれき（修復まで残る）／防御→揺れるが無事／修復。
  ブロックフラグ `GameState.bQuakeEventBlocking`（`IsTurnInputBlocked` のOR と `DoborokuShowArbiter` の `GShowFlags` に追加済）。
  地震で起きた土砂崩れ(3)は豪雨アクタが雨なし・揺れで見せるようにした。フリーズ自体は §0.37 の修正後は再現せず。
- **⑨ 赤い家**: 筋交いのある赤い家 = `SM_DT3D_House_Stylized` を耐震補強済みとして扱う（ユーザー指示）。マップ上の9棟は
  LowPoly/B2 に置換し、補強完成時だけ上記2棟が赤い家になる。差し替え時は per-actor の OverrideMaterials を外す（残すと柄が崩れる）。
- **④ ゴール前に結果画面**: ゲーム終了は `TakeTurn`（=サイコロを振った瞬間）で確定し、`OnGameEndHandler` が1.5秒後に `L_Result` を開いていた。
  `WaitGameEndPresentation`（0.3秒ごとに `IsTurnInputBlocked` を確認、60秒で打ち切り）を挟み、演出が全部終わってから
  `bGameEndPending` → `SaveResultsToGameInstance` → `OpenLevel`。
- **② ミニゲーム後の手番**: `SaveStateForMinigame` が `ProcessCellEvent`（=`AdvanceTurn` より前）で呼ばれていたので、戻ると同じ人がもう一度振っていた。
  保存をレベル遷移の直前（到着後の `bMinigameLevelTransitionPending` 分岐、Delay→OpenLevel の前）へ移動。
  **画面2分割**: ミニゲームが追加したローカルプレイヤーを誰も消していなかった。`UDoborokuGameLibrary::RemoveExtraLocalPlayers` を GameMode の BeginPlay 先頭で呼ぶ。
- **③ 橋の車**: `Bridge_Traffic_W/E` の Path が橋の中心線から横に780ずれていた → 橋区間を中心線に、`LaneOffset` 430→380。
- **⑥ 豪雨と堤防**: 仕様どおり「ダム→川の氾濫、堤防→市街地の浸水」（ルールは変更なし）。堤防完成後の川の氾濫は
  水面を堤防の内側幅（横スケール46）に収め、メッセージも「ダムがないので増えたが堤防が町を守った」に。
- **⑤ 結果画面のアニメ**: `PlayAnimation`（ブレンドなし・ループで倒れる動きが繰り返し）→ テンプレートAnimBP `ABP_ResultBlend`（Slotのみ）＋
  `UDoborokuGameLibrary::PlayResultAnimation`（名前に Idle/Clap を含むものはループ、他は1回再生して最後のポーズを保持、拍手へ0.6秒クロスフェード）。
- **⑥ 一人称のカクつき**: `WalkPOVCamera` が駒にアタッチされていて、マスの角で駒の向きがスナップすると同じフレームでカメラも回っていた（1フレーム7〜22°）。
  `bAbsoluteRotation=true` にして RInterp のみで追従（速度5→3）、歩き始めの1フレームだけ駒の向きへスナップ（`bPOVStarted`）。

# 引継ぎメモ（最終更新: 2026-09-22）

- **新規UI（すべてC++のUUserWidget、ウィジェットツリーもコードで構築）**:
  - `UDoborokuDiceTurnWidget`（`WBP_TurnHUD` の子 `DiceTurnUI`、左下）: 旧「いまのばん/でため/サイコロを振る」黒ボックス(`Panel`)は非表示。
    状態は GameState から毎フレーム判定（Hidden / 人間の振る前 / CPU待ち / 回転中 / 出目表示）。クリック=振る→止める→移動確定（既存の Request* を呼ぶだけ）。
    素材 `/Game/Doboroku/UI/DiceTurn/T_DT_*`（結果パネルは焼き込みの「3」とサイコロを消した下地 `*_Base` を作って取り込み）。
    **非表示時に Collapsed にすると Tick が止まって二度と戻らない** → 常に SelfHitTestInvisible＋不透明度0で隠す。
  - `UDoborokuConstructionMenuWidget`（`WBP_ConstructionChoice` の子 `ConstructionMenu`）: 建設モードだけ新UI、グレードアップモードは旧UIのまま。
    行の状態は `GetConstructionOptionInfo`＋`MajorConstructionStates[i].IsBuilt`、決定は `SubmitConstructionChoice(i/-1)` → 親WBPを閉じる（旧ボタンと同じ）。
    マウス（ホバーで選択・クリックで決定）／キー・パッド（上下左右・A=Enter/Space・B=Esc）。素材 `/Game/Doboroku/UI/Construction/T_CM_*`。
  - `UDoborokuScorePopupWidget`（`WBP_PlayerHUD` の子 `ScorePopup`）: 各プレイヤーの `GetTotalTownPoints`/`Coins` の増減を記録し、
    駒が止まってから `Img_Card0..3` の下に「+2 ポイント」「-3 コイン」を浮かべる（2.4秒）。フォントは `F_PipeCleanerJP`。
  - 取り込み時に青っぽいPNGが `TC_NORMALMAP` と誤判定された（緑の四角に見える）。UI用テクスチャは `TC_DEFAULT`＋sRGB を確認すること。
- **マップ**: ⑩ 道路舗装で「マスの通り道」が車道になっていた → 舗装時は `Route_Walk_00..05`（他区間と同じ歩道タイル）に変わる（車道版 `Paved_Town_DirtRoad_*` は削除）。
  ⑧ ゴール左下の孤立車道 `Town_Road_27` と車 `Town_Car_2` を削除。

  ⑦ 歩道/街路タイルが車道(`SM_road_009`)に食い込んでいた13枚を機械判定で修正（長さ方向に切り詰め7・全体が車道上の6枚は削除）。
  判定スクリプトは scratch の `ana.py`/`trim.py` 相当（向き付き矩形のSAT判定）。**残課題**: 右マップ (-35000,9000) 付近の脇道は
  ループ道路にほぼ平行に合流しており、タイル調整では収まらない（今は端に草地の隙間）。④の道路網見直しで接続し直すこと。
  ⑪（区画タイルの孤立: `Center_Plaza`/`Center_Parking`/`Lot_Base_Bld_*`）と ④ 町並み全体の改善は未着手。

## 0.37 直近の作業（2026-09-22）: 災害マスでフリーズする不具合（演出どうしのデッドロック）

- **原因**: マップ演出（橋 `ADoborokuBridge`／豪雨 `ADoborokuRainDisaster`／建設 `ADoborokuBuiltSwitch`）とゴール後クイズは、
  どれも「自分の予約フラグを立てる → **自分のフラグだけ**外して `IsTurnInputBlocked` を見る → false なら開始」という作り。
  災害はサイコロを振った瞬間（`ProcessCellEvent`）に確定するので、駒の歩行やマス説明UIでブロックされている間に
  **別の演出（橋の修復・建設演出・ゴール後クイズの予約など）が同時に予約されると、互いに相手のフラグを見て永遠に待ち合う**。
  PIEで再現: 豪雨＋橋の修復をマス説明UI中に同時予約 → 2つのフラグが立ったまま解除されず、ターンが進まなくなった。
- **修正**: 新規 `Source/doboroku_dev/DoborokuShowArbiter.h/.cpp`。
  - `IsTurnBlockedIgnoringShows`: `bBridgeEventBlocking` / `bRainEventBlocking` / `bConstructionEventBlocking` /
    `bPostGoalQuizQueued` を**全部**一時的に外して `IsTurnInputBlocked` を評価する。
  - 共通の再生枠（`Acquire`/`Release`/`IsSlotFree`）で、同時に再生されるのは1つだけ。旧 `GActiveShow`（建設演出どうしだけの排他）は廃止。
  - ゴール後クイズ（Blueprint）は従来どおり自分の予約フラグだけ外すので、マップ演出がすべて終わってから始まる。クイズ実施中は
    `bPostGoalQuizPending` がブロック条件に入っているので、マップ演出が割り込むことはない。
- **検証（PIE）**: 修正前にデッドロックした条件で、①橋＋堤防の建設演出の同時予約 → 橋 → 堤防 → カットイン → 解除、
  ②豪雨＋ダム建設の同時予約 → ダム → 豪雨 → 解除、のように順番に再生されることを確認。

## 0.36 直近の作業（2026-09-22）: 吹き出しの表示時間／CPU防災マスの結果表示

- **NPCの吹き出し**（`ADoborokuFacilityBubble`・`ADoborokuTrafficCar`）: 「駒が範囲内にいる間ずっと表示」から
  「**範囲内に新しい駒が入った瞬間から `ShowTime`（5秒）だけ表示**」に変更。範囲内の駒を集合（`NearPieces`）で持ち、
  前回のチェックで範囲外だった駒が入ったときだけ表示を始める。居続ける駒では再表示しない。いったん出て再び入れば出る。
  セリフが変わる瞬間（建設完了・橋が開通して車が動き出した瞬間）は、範囲内に駒がいれば一度だけ出す。`LingerTime` は廃止。
  PIE実測: 1P到着→5.0秒で消える→居続けても出ない→2P到着で再び5.0秒。
- **CPUが防災マスで何をしたか表示されないことがある — 原因**: `HandleDisasterPreventionCell` のCPU分岐で、
  防災設備を4つ試して全部建てられなかった場合（コイン不足など）の最後の `else` が、どこにも続かない別の
  `Has Active Damage` ノードに繋がっていて、修復も点検も `SetCPUActionResult` も通らずに終わっていた。
  **修正**: その `else` を、「全部建設済み」の場合に使っている `Has Active Damage → 分岐 → 修復／点検` の流れへ繋ぎ替え
  （孤立した旧ノードは残置）。CPU分岐からの全経路（防災20本・建設12本）が必ず `SetCPUActionResult` を通ることを
  exec経路の総当たりで確認。PIEでコイン0のCPUに防災マスを処理させ、「3P が ぼうさいしせつを てんけんしました」の表示を確認。

## 0.35 直近の作業（2026-09-22）: 灯台／車の吹き出し／堤防を両岸に作り直し

- **灯台** `Facility_Lighthouse` を ×1.5（足元が基準点なので位置はそのまま）。
- **車の吹き出しが車から離れて出る — 原因**: `UDoborokuSpeechBubble` の `SetAlignmentInViewport`（しっぽの先を投影点に合わせる設定）を
  作成時に1回しか呼んでおらず、**`RemoveFromParent` → `AddToViewport` で再表示されると Alignment が (0,0)＝左上角基準に戻る**。
  駒が離れて吹き出しが一度消えた後は、しっぽが車の約100px右下に出ていた。`DoborokuTrafficCar.cpp` / `DoborokuFacilityBubble.cpp` の
  両方で、`AddToViewport` の直後に毎回 `SetAlignmentInViewport` を呼ぶように修正（ビルド成功、PIEで橋西側のバンを指すことを確認）。
- **堤防（大型工事・堤防）を作り直し**: 旧 `Facility_Levee`（コンクリート護岸を1本、川の中に立てただけ）は削除。
  - 地形: `Tools/TerrainGen/levee_terrain.py` が `Water_River_Main` のスプライン（`river_main.json`）基準で、本流の岸を
    「平らな河床（〜1.5w）→ 一定勾配の斜面（〜2.2w）→ 平らな堤防敷（+1200）」に削り直し（`hm2017_deep.png` → `hm2017_levee.png` を
    `import_heightmap`。変化は最大407）。w＝スプライン幅÷5.4＝carve_rivers の半幅。区間はスプライン距離 12000〜41500（峡谷の入口と擁壁の斜面は除外）。
  - メッシュ: `Tools/TerrainGen/build_levee_ue.py`（エディタ内で exec）が GeometryScript のスイープで、岸の上端の線に沿って
    **護岸（斜面のコンクリート）＋堤体（前面・天端コンクリート、高さ600）＋裏法（芝）** を作る。東岸6区間 `Levee_E1..6`（峡谷手前〜橋の手前）、
    西岸4区間 `Levee_W1..4`（擁壁の下流〜`Town_Bld_00` の手前）、フォルダ `Facilities/Levee`、Movable・常時ロード。
    マテリアル `/Game/Doboroku/Map/Materials/Levee/MI_Levee_Concrete|Grass`（M_Dirt の子）。
  - 東岸の遊歩道 `River_Walk_06..13` とベンチ・街灯・木を 140〜420 外側へ移動。川に突き当たる道路2本は堤防の裏で行き止まる形のまま。
  - `BuiltSwitch_Levee`: 位置 (300,7000,0)、`ShowWhenBuilt` = E6,E5,W1,E4,W2,E3,W3,E2,W4,E1（下流から東西交互にせり上がる）、
    カメラ (0,-17000,15000)/pitch -45、RevealSpan 3.0。PIEで建設→せり上がり→完成メッセージ→ブロック解除まで確認。
  - 再生成: `python levee_terrain.py hm2017_deep.png river_main.json hm2017_levee.png levee_plan.json` → import → build_levee_ue.py。

## 0.34 直近の作業（2026-09-22）: 建設・防災で選べない不具合／道路舗装の見た目

**②③建設マス・防災マス（とクイズ）で白いボタンをクリックしても反応しないことがある — 原因**: ターン開始カットイン
`WBP_TurnStart` は `StartNextRound`（ラウンド最後のプレイヤーがサイコロを振った瞬間）で **Z50** で画面に追加され、
その人の演出が終わるまで Root の RenderOpacity=0 で待機する。子の全画面 `BlackOverlay`・`TurnStartPanel`・`TurnNumberImage` が
Visibility=Visible のままだったので、同じ人の建設/防災/クイズ画面（Z0）の上を見えない黒幕が覆い、クリックを全部吸っていた。
1P がラウンドの最後の手番になったときだけ起きる（手番はラウンドごとにずれる）＝「ときどき」。
→ 3つの子を HitTestInvisible に変更（演出専用なのでクリック不要。グラフは Visibility を触らない）。

**①道路舗装の吹き出し**: 吹き出しの判定（`MajorConstructionStates[0].IsBuilt`）は正しかったが、道路舗装を建てても地図の見た目が
変わらなかったため、CPU が建てた後の「舗装後」吹き出しが不自然に見えていた。→ 新規 C++ `ADoborokuBuiltSwitch`
（`Source/doboroku_dev/DoborokuBuiltSwitch.*`）: `MajorIndex` の IsBuilt が true になったら `ShowWhenBuilt` を表示・`HideWhenBuilt` を
非表示。`IsTurnInputBlocked` が false になってから切り替える（CPU が建てたときは結果表示の後に変わる）。初回読み取り（新規・ミニゲーム
復帰）は即反映。`ShowWhenBuilt` はエディタでは一時非表示（OnConstruction）。レベルに `BuiltSwitch_RoadPaving`（MajorIndex 0）と、
土の平面8枚（`Town_DirtRoad_00..05`・`Route_CarDirt_06`・`Town_DirtShoulder_Paving`）に重ねた `Paved_*`（SM_road_009、幅=平面幅、
長さ=平面長、yaw=平面yaw−90、z=平面z+8、フォルダ `Town/PavedAfterBuild`）を配置。PIE で BuildMajorConstruction(0) → 次のTickで
土→舗装路に切り替わることを確認。
**気づいた仕様差（未対応）**: 仕様§7.1「CPUは実行可能な候補からランダムに選択」だが、`HandleConstructionCell` の CPU 分岐は候補を先頭
（道路舗装）から順に試すので、序盤の CPU はほぼ道路舗装を建てる。


## 0.33 直近の作業（2026-09-21）: クイズ不具合4件の修正（通常クイズ・ゴール後クイズ）

**①選んでいないのに答えが出る／②選べない — 原因**: 20秒タイムアウトとCPUの回答が `StartRegularQuiz`（サイコロを振った瞬間）から
始まっていた。駒の歩行・マス説明UI（ボタンで閉じるまで待つ）の間に時間切れで解決し、クイズ画面が出た時点で既に発表済みになっていた。
しかもタイムアウトは通常の `Delay(20)`（2回目の呼び出しは無視される）で、前のクイズのタイマーが次のクイズを打ち切ることもあった。
- `GameState::BeginQuizAnswering`（新規関数）= 参加者ループでCPU回答開始 → `QuizTimeoutWatcher`。GameMode がクイズ画面を
  `AddToViewport` → `Set bQuizWidgetVisible` した直後に呼ぶ。`StartRegularQuiz` 側の旧ループは切り離し（死に配線）。
- `QuizTimeoutWatcher` の `Delay` → `RetriggerableDelay(20)`。
- `SubmitQuizAnswer` の受付条件に「`QuizParticipants` に含まれる AND 未解決」を追加（ゴール済み人間の押下が回答数に数えられ、
  CPUが答える前に打ち切られるのを防ぐ）。
- `WBP_Quiz` Tick のボタン無効化条件に「参加者でない OR 解決済み」を追加。**しかも分岐の先が D ボタンにしか繋がっておらず、
  A〜C の SetIsEnabled は孤立していた**ので A→B→C→D に繋ぎ直した。
- `StartRegularQuiz` の冒頭で全プレイヤー（ゴール済み含む）の `CurrentQuizAnswerIndex` を -1 に戻す（前のクイズのバッジが残るため）。
- `WBP_Quiz` に案内帯 `NoteBorder`/`TXT_Note` を追加。人間が参加者でないとき「ゴールしたので みているだけ です」を表示。

**③全員回答後に1秒止めてから発表**: `GameState::QuizRevealPause`(1.0) と Custom Event `QuizRevealAfterPause`
（`RetriggerableDelay(QuizRevealPause)` → 未解決なら `bQuizNeedsResolve=true`）。`SubmitQuizAnswer` の全員回答時はこれを呼ぶ。

**④ゴール後クイズ**:
- UI: `WBP_Quiz` を複製した `WBP_PostGoalQuiz2` に差し替え（問題名・解決フラグ・参加者・Submit・Close・Bind をゴール後クイズ用に付け替え、
  案内帯は常時表示「ゴールごクイズ　ゴールした人だけが こたえるよ（せいかいで ちしき＋1）」）。GameMode は
  `PostGoalQuizWidgetRef2` に保持。旧 `WBP_PostGoalQuiz` は未使用。
- 実施タイミング: 以前はラウンド最後の演出が終わった瞬間に「0.4秒ポーリングの開始」と「次ラウンドの手番・カットイン」が競合していた。
  `bPostGoalQuizQueued` を新設し `IsTurnInputBlocked` に OR、`TryStartPostGoalQuiz` の入口で true、判定直前だけ false にして
  `IsTurnInputBlocked` を見る（橋・豪雨演出と同じ方式）。`InitializeGame` でリセット。→ 仕様§13どおり「ゴール後クイズ → 次ラウンド」。
- `SubmitPostGoalQuizAnswer` に参加者チェックを追加し、全員回答時は `PostGoalRevealAfterPause`（1秒後に `ResolvePostGoalQuizResults`）。
- `StartPostGoalQuiz` で全プレイヤーの `CurrentQuizAnswerIndex` を -1 にリセット（参加しないCPUの前回バッジが残るため）。

**PIE検証**: 通常クイズを起動して17秒放置 → 回答数0のまま（画面が出るまで進まない）→ 画面を開いてからCPU回答 → ちょうど20秒後に発表。
4人目の回答から約1秒後に発表。ゴール後クイズ: 予約で進行停止 → 新デザインで表示 → 1Pが正解で知識+1・コイン変化なし・回答数+1 →
閉じた後に次ラウンド（2P）開始。ゴール済み1Pの通常クイズのクリックは受け付けない。
**追加修正（2026-09-22、ユーザー再報告「まだ選んでいないのに答えが出ることがある」）**: タイマー開始を画面表示時に遅らせた結果、
**前のクイズAの20秒タイマーが、次のクイズBの開始（`bQuizResolved=false`）後・画面表示前に切れて、Bを打ち切っていた**
（`RetriggerableDelay` は次の呼び出しでしかリセットされないので、Bの画面が出るまでAのタイマーが生き残る）。
→ `QuizSerial`（`StartRegularQuiz` で+1）と `QuizTimerSerial`（`BeginQuizAnswering` で `=QuizSerial`）を追加し、
`QuizTimeoutWatcher` は `AND(NOT bQuizResolved, QuizTimerSerial==QuizSerial)` のときだけ解決する。
ゴール後クイズのタイムアウトも `Delay` → `RetriggerableDelay`（開始と同時に張るので番号は不要）。
PIE: Aを全員回答で早期終了→閉じた直後にBを起動（画面は出さない）→Aのタイマー満了(85.1)を過ぎてもBは未解決のまま、を確認。
**発表の見せ方**: 正解ボタンに金色の太枠（`Glow_A〜D`、`BtnBox_X` 内の Border、発表時だけ表示）＋`BtnBox_X` を1.08倍、
不正解は Opacity 0.3、パネル上の帯に「せいかいは X ！」。**正解ボタンが灰色にくすんでいた原因は、回答後に SetIsEnabled(false) で
無効化していたこと**（無効ウィジェットは Slate が減色描画する）。Tick の無効化条件を「(回答済み OR 非参加者) AND 未発表」に変え、
発表後は通常表示に戻す（クリックは GameState 側が解決済みで拒否）。WBP_Quiz / WBP_PostGoalQuiz2 の両方に適用。
**タイマー表示（2026-09-22）**: `TXT_TimerLabel`（残り時間）を Collapsed。`TXT_TimerCount` のスロットを
VAlign=Top・Padding.Top=26（中央揃えにすると日本語フォントの行高で下にずれる）にして円の中心へ。Tick の残り秒 `SetText` の手前に
`Branch(OR(解決済み, 回答数 >= 参加人数))` を挟み、全員回答以降は数字を止める（then は元の続きへ直結）。WBP_Quiz / WBP_PostGoalQuiz2 両方。
PIE: 全員回答時「6」で停止 → 発表後も「6」のまま。
**未確認**: 実プレイでゴール済み1Pが通常クイズを見る画面のボタン表示（A〜Dの配線修正後）。なお PIE のゲーム内時間は実時間より速く進む
（10秒待つ間に約17秒）ため、タイマー表示も速く減って見える。

## 0.32 直近の作業（2026-09-21）: 泳ぎの開始・終了のタイミングと地面へのめり込みを修正

ユーザー報告「泳ぎはじめが早くて地面に少しめり込む。泳ぎ終わりが遅く、そこでも地面にめり込む」。

**原因**: 泳ぐかどうかを固定の箱 `SwimZone` だけで判定していた。箱が両岸の陸地まではみ出していたため（開始側約1,900、終了側約400）、
陸の上で泳ぎに切り替わり、腰を水面の高さ（z=-150）に合わせる処理で体が地面に埋まっていた。

**修正**（`Source/doboroku_dev/DoborokuBridge.*`、C++、ビルド成功）:
- 足元の地面が水面より `SwimMinDepth`(150) 以上深いときだけ泳ぐ（Landscape をライントレースで取得）。
- 岸に上がる動きは「駒の移動速度×動きの長さ（0.8秒）先の地面が浅い」で開始。上がり終わりがちょうど水際になる。
- 泳ぎのポーズは足が後ろに、上がる動きは手と頭が前に大きく伸びるので、泳ぎ始めは体を少し前から始めて戻し（飛び込み）、
  上がる動きの間は少し後ろへ下げる（減速して岸をつかむ）。前に出す量はモデルごとに違うので、泳ぎ始めのフレームで実測している。
- 泳ぎに切り替えた最初のフレームで基準ポーズ（直立）が一瞬出ていたのも修正。

**PIE検証**: マス6→7の横断で、泳ぎの開始は水際（地面-340）、終了も水際（地面-234）。毎フレーム手・頭・足先の真下の地面と高さを比較し、
手番の駒では上がる動きの間のめり込み0、泳ぎ始めも水深約800の川底で3フレーム足先が触れるだけ。飛び込み直後と上がり終わり直前の
スクリーンショットでも岸へのめり込みがないことを確認。

調整用パラメータ（橋アクタ `Facility_Bridge` の Bridge|Swim）: `SwimMinDepth` / `SwimEntryMargin` / `SwimEntryTime` / `SwimExitPullback`。


## 0.31 直近の作業（2026-09-21）: ミニゲーム復帰時にゲーム開始説明画面が出る不具合を修正

`BP_DoborokuGameMode::StartGameEvent` は新規ゲームとミニゲーム復帰の両方で通る。末尾の `Delay` の後が
`Call ShowGameStartExplanation` に直結されていたため、復帰のたびに説明画面が出ていた。`Delay.then → Branch(bWasRestoringGame)`
を挿入し、復帰時は説明を飛ばして既存の `Schedule Next Turn` へ、新規時だけ `ShowGameStartExplanation` へ進むようにした。
PIEで確認：新規ゲームでは説明画面が表示され、`SaveStateForMinigame` → `OpenLevel(Doboroku_Main)` の復帰経路では
説明ウィジェットが生成されず、1Pがそのままサイコロを振れる状態で再開する。


## 0.30 直近の作業（2026-09-19）: 【重大】ゴール判定の誤判定・ゴール人数の過剰カウントを修正

ユーザー報告「通常モードでゴールした人数のカウントが壊れている。ゴールしていないのにゴール判定をすることがあり、
最終的にプレイヤーの人数よりゴールした人数が多くなる」。

**原因**: `BP_DoborokuPlayerState::MoveAndCheckGoal` の戻り値 `ReachedGoal` が、`Branch` と共有の純粋式
`(BoardPosition + DiceValue) >= 28` に直結されていた。Blueprint の純粋ノードは消費ノードが実行されるたびに
再評価されるため、Return ノードの実行時（`Set BoardPosition` で移動後）に**移動後の位置＋出目**で再計算されていた。
例：位置19で出目5 → 位置24に移動（ゴールしていない）なのに `24+5=29 ≥ 28` で `ReachedGoal=true`。`TakeTurn` は
これで `RegisterPlayerGoal` を呼ぶので、同じプレイヤーがゴール前に何度もカウントされ、`GoaledCount` が人数を超えていた。
誤登録されたプレイヤーには `GoalOrder` も付くため、最終順位（`GetPlayerRankKey`）にも影響していた。

**修正**:
1. `MoveAndCheckGoal` の `ReachedGoal` を新しい純粋式 `BoardPosition >= 28`（移動後の位置で判定）に付け替え。
2. `GameState::RegisterPlayerGoal` の先頭に `Branch(Player.GoalOrder == 0)` を追加し、同じプレイヤーの二重登録を無視。

**PIE検証**: 修正前に `MoveAndCheckGoal` を出目 6,6,6,5 で呼んで `(24, True)` が返ることを再現。修正後は同じ手順で
`(24, False)`、さらに出目2で `(26, False)`、出目6で `(28, True)`・`HasGoaled=True`。`RegisterPlayerGoal` を同じ
プレイヤーに2回呼んでも `GoaledCount` は1のまま、別プレイヤーは `GoalOrder=2` になることを確認。
`BP_DoborokuPlayerState` / `BP_DoborokuGameState` ともに `BS_UP_TO_DATE`・保存済み。


## 0.29 直近の作業（2026-09-17）: CPUがマスに止まった時の行動結果UI（`WBP_CPUActionResult`）を新規追加

ユーザー報告「今現在の実装だとCPUがマスに止まった際のイベントマスのUIがクイズマス以外でてこない」への対応。

**原因は不具合ではなく設計上の欠落**: `BP_DoborokuGameState::HandleConstructionCell` /
`HandleDisasterPreventionCell` はどちらも関数の先頭が `Branch(Player.IsCPUPlayer)` で、CPU側の分岐は
候補を順に試す自動解決チェーン（`BuildMajorConstruction` / `UpgradeMajorConstruction` /
`BuildDisasterPrevention` / `RepairDamage` / `InspectDisasterPrevention`）を同期実行して終わるだけ。
ディスパッチャ放送も pending フラグのセットも一切ないため、`OnCellScreenConfirmedGameModeHandler` の
分岐チェーンに到達せずUIが構造的に出なかった。クイズマスだけCPUでもUIが出るのは、クイズが「止まった人が
誰であれ未ゴール全員が同時回答する」設計だから。ミニゲームマスは別原因（デバッグ用の
`bDebugSkipMinigame` が既定ON、開発中はこのまま維持する方針）。

**採用方針（ユーザー選択）**: 選択操作を伴わない「結果表示専用UI」を1枚新設。既存の
`WBP_ConstructionChoice` / `WBP_DisasterPreventionChoice` には手を入れない。

**実装内容**
- GameState に `CPUActionResultText` / `ScratchCPUActionText` / `CPUActionResultPlayer` /
  `bCPUActionResultPending` / `bCPUActionResultWidgetOpen` / `CPUActionResultDisplayTime`(既定2.5秒) を追加。
- 新関数 `SetCPUActionResult(Player, Kind:int, RowName:FName)` — Kind(1=主要建設 / 2=グレードアップ /
  3=防災建設 / 4=修復 / 5=点検 / 6=何もできなかった)で分岐し、対応DTから `DisplayName` を引いて
  `「2P が 堤防 を たてました」` のような文言を組み立てて保存し pending を立てる。DT引きを関数内に集約した
  ので、呼び出し側24箇所はノード1つ足すだけで済む。
- 新関数 `CloseCPUActionResult()` — 2つのフラグをクリア。
- 呼び出しを、各 Build/Upgrade/Repair の `Success` を受ける `Branch` の**未使用だった `then`**（計20箇所）、
  `Inspect` の `then`（1箇所）、各チェーン末尾 `Branch` の**未使用だった `else`**（失敗時、計3箇所）に挿入。
  既存の配線は一切切っていない。24ノードすべてが CPU 分岐からのみ到達可能であることを、exec到達可能性の
  DFSで機械的に検証済み（人間の点検で誤発火しないことの確認）。
- ゲート: `IsTurnInputBlocked` に pending と widgetOpen の**両方**をOR、`IsCellScreenVisible`（カメラ凍結）
  には **widgetOpen のみ**をOR（pending は `TakeTurn` 同期時点で立つため、凍結条件に使うと駒が歩く前から
  カメラが固まる — §23 の教訓）。`InitializeGame` の先頭で両フラグをリセット。
- GameMode に `CPUActionResultWidgetRef` を追加。`OnMoveConfirmedGameModeHandler` が
  `bCellScreenConfirmPending` を立てる OR チェーンに `bCPUActionResultPending` を追加し、
  `OnCellScreenConfirmedGameModeHandler` の else チェーン末尾に新ブランチ → pending クリア →
  `CreateWidget` → `AddToViewport` → widgetOpen=true を接続。
- `WBP_CPUActionResult`: RootCanvas > PanelBorder（角丸24px・金色アウトライン・濃紺 A=0.86、画面下部の帯）
  > Txt_Message（40px・中央・白）。Construct で GameState の `CPUActionResultText` を読んで表示し、
  `RetriggerableDelay(CPUActionResultDisplayTime)` 後に自力で閉じる。ディスパッチャ購読ではなく保存値の
  読み取りなので、遅延生成でも「購読前の放送を取り逃がす」問題が起きない。

**PIE検証済み**: 建設マス・防災マスを実際の到着シグナル経路（`ProcessCellEvent` →
`OnMoveConfirmedGameModeHandler` → `RequestConfirmCellScreen`）で走らせ、マス説明UIの後に正しく開く →
正しい文言（「2P が 堤防 を たてました」「3P が 建物の耐震補強 を たてました」）→ 2.5秒で自力クローズ →
両フラグクリア → ターン再開 まで確認。6種類の Kind すべての文言も個別に確認。

**未対応（要判断）**: 表示時間の `WBP_DebugSettings` へのスライダー追加、資金マス／災害マスの結果表示
（spec §12.2 の獲得演出）。


## 0.28 直近の作業（2026-09-16）: 「7ターンモード」ボタンの白文字透過を修正(2回目、真因判明)

§0.27の直後、ユーザーから「白文字がまだ透過されている」と再報告。原因調査したところ、**§0.27で
「白文字修正版」として差し替えたファイル自体に不具合が残っていた**——画像の外周(背景)は正しく
アルファ0だったが、**白文字の内部ピクセルがA=0〜2(ほぼ完全透明)のままRGBだけ255,255,255**という
局所的な不具合で、これは自分が行った「コーナー1点だけのアルファチェック」では検出できていなかった。
ユーザー提供の2回目の修正版(`7ターンモード_丁寧切り抜き_統一サイズ_完全白文字版.png`)を、今度は
**文字が描画されている座標を実際にピクセルサンプリングしてA=255であることを確認してから**
インポート。クロップ後のサイズは前回と同一(443×126)のためアンカーボックス変更は不要。
`capture_preview`で白文字が正しく不透明に表示されることを確認済み。詳細な教訓はCLAUDE.md/AGENTS.mdの
該当箇所を参照。

## 0.27 直近の作業（2026-09-16）: ユーザー提供の「統一サイズ」素材に差し替え、§0.26のクロップ回避策を解消

ユーザーが§0.26で報告したサイズ不一致を受けて、`通常モード`/`7ターンモード`ボタンと人数アイコン
(1人〜4人)について、**きちんと統一されたサイズで作り直した**新素材(`*_丁寧切り抜き_統一サイズ.png`、
`Docs/モード選択画面/`と`Docs/プレイヤー人数・cpu選択画面/`に格納)を提供いただいたため差し替え。

新素材は6点とも同じ460×620キャンバスで、本物のアルファ(チェッカー柄焼き込みなし)。ただし可視
コンテンツの余白比率はキャンバス全体には対応していない(バナー系は上下に大きな余白)ため、既存の
「アルファbboxでクロップしてから使う」手順を踏襲——クロップした結果、`通常モード`(aspect 3.492)と
`7ターンモード`(aspect 3.516)がほぼ完全に一致(差0.7%)することを確認、§0.26で受け入れていた
歪み(クロップ後アスペクト比とボックスのアスペクト比の不一致による軽い縦伸び)が不要になったため、
両ボタンのアンカーボックスの高さを新しいアスペクト比に合わせて再計算(幅はパネル列の幅のまま据え置き、
上端Y座標も据え置きなので高さが少し縮み、次の要素との間に若干の余白ができるのみ)。人数アイコン4点も
同様にクロップ→各アイコン自身のアスペクト比でボックス幅を再計算。

`capture_preview`で両画面とも歪みゼロ・サイズ完全一致を確認、実PIEでもクリック動作を確認済み。

## 0.26 直近の作業（2026-09-15）: 「7ターンモード」ボタンのサイズをモックアップに合わせて修正

`Docs/モード選択画面/モード選択画面.png`と比較して、`通常モード`(緑)ボタンに対して`7ターーンモード`
(青)ボタンが明らかに小さく見える不具合を修正。両ボタンの`CanvasPanelSlot`アンカーは既に完全に同一
だったため、原因は**テクスチャ内部の可視コンテンツ(ピル形状)がキャンバス全体に対して占める余白比率
の違い**——前セクション(§0.25)で差し替えた新しい`T_ModeSevenTurn`ソース画像は、上下に大きな透明余白
が焼き込まれており(可視部分は高さの55%のみ)、`通常モード`側(可視部分は高さの80%)より明らかに縮んで
見えていた。

PowerShellでalpha bbox(実際の可視ピクセルの外接矩形)を実測してキャンバスに対する比率を比較し原因を
特定、`T_ModeSevenTurn`の元画像をそのbboxでクロップして再インポート(ボックス自体は変更せず)。クロップ
後の画像アスペクト比はボックスと完全一致しないため多少の縦方向の引き伸ばしは残るが、`capture_preview`
での拡大確認では気にならないレベルで、通常モードとほぼ同じ大きさ・見た目にそろった。実PIEでも
`Btn_Start`クリックまで確認(モード選択パネル自体はエディタのContent Browserパネルにビューポートが
隠れて画面キャプチャできなかったが、`capture_preview`は本物のSlate描画パスと同一なので視覚確認として
十分と判断)。詳細はCLAUDE.md/AGENTS.mdの該当箇所を参照。

## 0.25 直近の作業（2026-09-15）: プレイヤー人数・CPU選択画面＋7ターンモードボタンの素材差し替え

`Docs/プレイヤー人数・cpu選択画面/プレイ設定_UIパーツ_修正版/`の7点で、以下のテクスチャを差し替え:
`T_PIcon1〜4`(1〜4人アイコン、それぞれオレンジ/青/赤/緑の色分けに一新)、`T_PlayerCountHeader`/
`T_CPUStrengthHeader`(緑/青のバナー見た目を刷新)、`T_ModeSevenTurn`(タイトル画面の「7ターンモード」
ボタン)。

**7点中4点(`1人.png`/`2人.png`/`7ターンモード.png`/`プレイヤーの人数.png`)がチェッカー柄をRGBに
直接焼き込んだ非透過ファイル**(以前`T_TitleLogoOnly`等で発覚したのと同じAI生成画像特有の問題)
だったため、新しい色ベースの一括判定スクリプトで透過化してから再インポート(詳細はCLAUDE.md/
AGENTS.mdの末尾を参照 — 境界フラッドフィルでは届かない"完全に囲まれた隙間"のチェッカー柄も
正しく透過できる方式に改良)。

新素材はアスペクト比が旧素材と異なっていたため(アイコン: 0.75→0.833、ヘッダーバナー: 4.68→2.88)、
`WBP_PlayerSetup`の該当`CanvasPanelSlot`のアンカー幅を中心X・高さ据え置きで再計算(既存の「ボックス
アスペクト比を画像アスペクト比に合わせて歪み無しにする」方式を踏襲)。`T_ModeSevenTurn`はアスペクト
差が2%程度と小さかったためアンカー変更なし。

`capture_preview`と実PIE(タイトル→モード選択→プレイヤー設定画面)の両方で見た目を確認、崩れ・
チェッカー柄の残留なし。`WBP_TitleScreen`のプレビュー用デザイン時デフォルト値の一時変更は、
確認後に「はじめる/おわる」の正しい初期状態へ確実に戻し、保存済み(過去にこれを戻し忘れて起動時
バグを出した教訓が本ファイル§0.24以前にあるため、毎回明示的に確認)。

## 0.24 直近の作業（2026-09-14）: プレイヤー人数・CPU強さ選択画面(WBP_PlayerSetup)実装完了・PIE検証済み

モード選択の次に遷移する「プレイヤーの人数」「CPUの強さ」設定画面を、
`Docs/プレイヤー人数・cpu選択画面/`のモックアップとUIパーツ一式を元に実装。

**見た目**: `WBP_PlayerSetup`を`Border`(暗紺色半透明オーバーレイ)→`Canvas`(FILL固定、後述の
BorderSlotの罠を回避)→ロゴ・ヘッダー・2枚のカード(プレイヤー人数/CPUの強さ)・矢印ボタン・
数値表示・人数アイコン列・CPU直接選択ボタン・キャプション・もどる/これではじめるボタンの構成で
再構築。UIパーツZIPの18枚のPNG(すべて本物のアルファ、フラッドフィル不要)をそのままテクスチャ
インポート。「選択表示」画像2点は現在値のテキストが焼き込まれていて動的表示に使えないため、
単色`Border`+別の`TextBlock`に置き換え。人数アイコンの色分け(1人だけオレンジ)による動的
ハイライトは、対応する塗り分け違いの素材が揃っていないため今回は見送り(将来の任意対応)。

**ロジック**(全てPIEで実機確認済み):
- `Btn_PCountLeft`/`Right`: `SelectedHumanCount`を1〜4でクランプしながら増減、
  「{n} 人」表示を更新
- `Btn_CPULeft`/`Right`: `SelectedCPUStrength`を0〜2でクランプしながら増減。表示文字
  (やさしい/ふつう/つよい)は左右矢印共通の3分岐チェーンで更新(Left/Rightの`Set`ノードの
  `then`を両方ともこの共有チェーンの入口に接続 — 実行ピンは複数接続を受け付けるため可能)
- `Btn_CPUEasy2`/`Normal2`/`Hard2`: 直接選択、値と表示文字を同時に設定
- `Btn_BackSetup`: GameModeの新規`ReturnToModeSelect`カスタムイベント経由でタイトル画面の
  モード選択パネルに戻る
- `Btn_ConfirmStart`: 既存の`ConfirmPlayerSetup(HumanCount, CPUStrengthLevel)`を呼び出し、
  実際の盤面ゲームが正しい設定で開始することを確認
- `Construct`: `SelectedHumanCount`を1に初期化、初期表示「1 人」を設定
  (CDOのデフォルト値書き込みが環境側でブロックされたため、Construct時点のSetノードで対応)

**副次的に発見・修正したバグ**: 検証中、`BP_DoborokuGameMode`が実はコンパイルエラー状態になって
おり(`Set TitleScreenWidgetRef`ノードに不要な未接続`self`ピンが付いていた)、PIE開始時に
「ブループリントアセットコンパイルエラー」モーダルでエディタがフリーズする状態だった。ノードを
削除し正しいSPAWNキー(`SPAWN K2Node_VariableSet|Set Title Screen Widget Ref` — 変数の
生の名前ではなくスペース入りの表示名で検索する必要がある)で再作成して解決。

**教訓の詳細はCLAUDE.md/AGENTS.mdの末尾に今回分をまとめて追記済み**(BorderSlotのFILL罠、
CDO書き込みブロック、ウィジェットBP宛てのクロスブループリント呼び出しはフルアセットパスが必要、
FormatTextはピュアノード、SetText/FormatTextのテキストピンのset_node_pin_value不信頼性、
`build_graph`のvariable_setが不正なselfピンを生むことがある件、エディタがウェッジした際の
安全な診断・復旧手順、bindインデックス探索ループが実際にボタンを押してしまう副作用について)。

現時点で「プレイヤー人数・CPU選択画面」は既知の問題なし。次にやるとすれば人数アイコンの
動的ハイライト(現在は1人固定のオレンジ表示のまま)だが、優先度は低い。

## 0.23 直近の作業（2026-09-14）: 新しい結合済みタイトル画像で解決

ユーザーから新しい画像`タイトル一体版.png`(2103×748、本物のアルファチャンネル、タイトル文字と
サブタイトルが再び1枚に結合)を提供いただき、`T_TitleLogo`として再インポート。`IMG_Logo`のアンカー
ボックスを新しい画像のアスペクト比(2.812)に合わせて再計算(左端・幅は据え置き、高さのみ調整)。

**結果: 完全にクリーン。** 前回の分割画像で発生していた砂嵐ノイズは再現せず、かつ以前の結合画像に
あった「タイトルとサブタイトルの間の隙間のチェッカー柄」も、この新しい画像では発生していない。
`capture_preview`・実PIEの両方で確認済み、ログエラーなし。

不要になった分割時代の残骸(`IMG_Subtitle`ウィジェット要素、`T_TitleLogoOnly`/`T_SubtitleBanner`
テクスチャ)は削除済み。タイトル画面の見た目は現時点で既知の問題なし。

## 0.22 直近の作業（2026-09-13）: タイトルロゴ/サブタイトル分離を試みたが未解決の不具合により元に戻した

ユーザーから、タイトルロゴとサブタイトルの間の切り抜きが粗かったとのことで、それぞれ別々に透過処理した
2枚の新しい画像(`土木すごろく_タイトルロゴ_透明背景.png`/`みんなでつくろう安全なまち_サブタイトル_
透明背景.png`)を提供いただき、`IMG_Logo`を2枚に分割する形で実装を試みた。

しかしインポートした両テクスチャとも、**本来透明であるべき背景全体にグレーの「砂嵐」ノイズが乗る**
という問題が発生。ロゴ本体の絵柄自体は完全にクリアに描画されるにもかかわらず、その周囲の透明部分
だけが砂嵐状になる。PIE・オフスクリーンプレビュー・コンテンツブラウザのサムネイルの全てで再現。

**考えられる原因を一つずつ潰したが、全て否定された**(詳細はCLAUDE.md末尾の同名gotcha参照):
RGBチャンネルのアルファ0部分のノイズ(修正したが変化なし)、アルファチャンネル自体のノイズ(全画素
スキャンで皆無と確認)、インポート設定の相違(正常に動く同サイズテクスチャと全プロパティ完全一致)、
PNG構造の相違(チャンクリストも完全一致)、アンカーボックスのアスペクト比/ラップサンプリング(単独の
フルスクリーンテスト用ウィジェットでも再現、無関係と判明)、テクスチャストリーミングのタイミング
(強制ロードコマンド+待機後も変化なし)、画像解像度(縮小しても再現)、自作の修正スクリプト自体の
バグ(正常に動く別の画像に同じスクリプトをかけたところ問題なく綺麗に表示された→スクリプトは無罪)。

**結論**: 原因を特定できず。実害とのバランスを考え、`IMG_Logo`を実績のある結合済み`T_TitleLogo`
テクスチャ(タイトル文字とサブタイトルが1枚に焼き込まれた既存のもの)に戻した。分割によって解決したかった
「タイトルとサブタイトルの間の隙間のチェッカー柄」は軽微な見た目の問題として残るが、今回発生した
「画面全体が砂嵐になる」問題よりはるかに軽微なため、こちらを優先した。`IMG_Subtitle`要素自体は
ウィジェットツリーに残したまま非表示(Collapsed)にしてある(将来再挑戦する場合のため)。

ユーザーには、この2枚の新しい画像で原因不明のUnreal側インポート不具合に遭遇し、より安全な既存の
結合ロゴに戻したことを直接説明済み。

## 0.21 直近の作業（2026-09-13）: タイトル画面のコントロールパネルを「モード選択」表示に変形させる方式に再設計

ユーザーから仕様変更: 従来のように「はじめる」を押したら別画面(`WBP_StartScreen`)へ遷移するのではなく、
**タイトル画面(ロゴ・背景)はそのまま残し、コントロールパネル部分だけが「はじめる/おわる」から
「モード選択(通常モード/7ターンモード/もどる)」に切り替わる**方式に変更したいとの要望。
`Docs/モード選択画面/`にモックアップ画像と、実際に使う透過PNG3枚(モード選択ヘッダー・通常モード
ボタン・7ターンモードボタン、いずれも本物のアルファチャンネル付き、Gemini生成→透過処理済みで
そのままインポート可能)を用意してもらい実装。

**実装内容**(`WBP_TitleScreen`に追加):
- 新規テクスチャ`T_ModeHeader`/`T_ModeNormal`/`T_ModeSevenTurn`をインポート(3枚とも既に本物の
  アルファチャンネル持ち、`remove_white_bg`系スクリプトでの後処理は不要だった)。
- 新規ウィジェット: `PanelBG_Mode`(モード選択時用の縦長パネル背景、既存`T_ControlPanel`を再利用)、
  `TXT_BackLabel`(「← はじめる」)、`IMG_ModeHeader`、`TXT_ModeSubtitle`、`Btn_ModeNormal`、
  `Btn_ModeSevenTurn`、`Btn_ModeBack`(独自画像なし、プレーンな暗いグレーのButtonスタイル)。
- `Btn_Start.OnClicked`から旧`GetGameMode→Cast→Call ShowStartScreen→RemoveFromParent`チェーンを
  削除し、代わりに「`Btn_Start`/`Btn_End`/`Glow_Start`/`Glow_End`/`PanelBG`を`Collapsed`、
  `PanelBG_Mode`+モード選択群7要素を`Visible`」という12連続`SetVisibility`チェーンに置き換え。
  `Btn_ModeBack.OnClicked`はその逆方向のチェーン。
- `Btn_ModeNormal`/`Btn_ModeSevenTurn`の`OnClicked`は、既存`WBP_StartScreen::OnExperienceClicked`/
  `OnNormalClicked`と全く同じパターン(`GetGameMode→Cast to BP_DoborokuGameMode→Call ShowPlayerSetup
  (Mode=NewEnumerator1/NewEnumerator0)→RemoveFromParent`)を再現——`WBP_StartScreen`はこのフローでは
  もう使われなくなった(削除はしていない、資産としては残存)。
- 3ボタン全てに既存の押し込み演出(`SetRenderTranslation`/`SetRenderScale`on Pressed/Released)を
  同じパターンで追加。

**ハマった点**:
1. **縦長パネル背景の見た目**: 既存の`T_ControlPanel`(元々ほぼ正方形に近い比率で作られたテクスチャ)
   を大きく縦長のアンカーボックスに引き伸ばすと、テクスチャ内部の余白/角丸部分が不均等に伸びて、
   指定したアンカー範囲より内側に小さく表示される(上下に見えない隙間ができ、`もどる`ボタンが
   パネルの外にはみ出す)。`capture_preview`で確認しながらアンカー範囲を実際に見えている範囲より
   一回り広げる(上下に約±0.05)ことで帳尻を合わせた——UMGにこのテクスチャの「本当の9-slice」的な
   均等引き伸ばしをさせる標準機能は無いので、この種の使い回しは常にプレビューで実際の見え方を
   確認しながらの手動調整が必要。
2. **サブタイトルの折り返し崩れ→原因はPIEを止め忘れていたこと**: `TXT_ModeSubtitle`(長い日本語の
   案内文)がCenter揃え+`AutoWrapText`を設定しても左にはみ出す不具合に見えたが、原因は**編集中に
   PIEを停止し忘れていた**ことだった——PIE実行中は`does_asset_exist`が`False`を返す・`save_asset`が
   `False`で失敗する、という既知の症状に加え、`find_object`経由のプロパティ変更(`Text`をテスト用に
   変更してすぐ`capture_preview`)が反映されない/古い内容のままレンダリングされるという**新たな
   症状**も確認した。`StopPIE`→`compile_blueprint`→`save_asset`(成功を確認)→`capture_preview`と
   やり直したら、それまでの全ての編集(`WrapTextAt`・`Justification`含む)が正しく反映された。
   **教訓: `capture_preview`や`find_object`ベースの編集ループの結果が「なぜか変化しない」ときは、
   真っ先に`IsPIERunning`を疑うこと** — 単に`does_asset_exist`が偽になる程度の分かりやすい症状だけ
   でなく、編集そのものが(エラーも出さず)反映されないという厄介な形でも現れる。
3. **`WrapTextAt`は明示的なピクセル値が必要**: `AutoWrapText=True`だけでは`CanvasPanelSlot`の
   ストレッチ済みアンカー幅を自動検出してくれず、長文がボックス幅を無視して伸び続ける。
   `TextBlock::WrapTextAt`(ピクセル単位)を明示的に設定して初めて期待通りに折り返された。

**検証**: PIEで`Btn_Start`実クリック→パネルが正しく切り替わることを`Visibility`データで確認、
`Btn_ModeNormal`/`Btn_ModeSevenTurn`実クリック→`GameMode.SelectedMode`が正しい値になり
`PlayerSetupWidgetRef`に実ウィジェットが入り、タイトル画面が消えることを確認、`Btn_ModeBack`
実クリック→はじめる/おわるパネルに正しく戻ることを確認。全てログエラーなし。

## 0.20 直近の作業（2026-09-13）: ミニゲーム後の駒リスポーン位置バグ修正

ユーザー報告「ミニゲーム後の駒の位置について、前回いた位置にリスポーンするようにして」を受けて調査・修正。

**原因1（駒の移動ロジック自体）**: `BP_PlayerPiece::MoveToCellIndex`は瞬間移動ではなく、`CurrentCellIndex`(現在地)から目標セルまで盤面の経路に沿って歩く補間移動。ミニゲーム復帰時の駒配置は`MoveToCellIndex(BoardPosition)`を呼んでいたが、駒は新規Spawn直後で`CurrentCellIndex`が初期値のままだったため、スタート地点から目的地まで律儀に歩いてしまっていた（実際にはActor自体のTransformもSpawn時のデフォルト位置のままで、正しい位置に一切いなかった）。**Fix**: `BP_DoborokuGameMode::StartGameEvent`内の4体の駒配置処理に分岐を追加し、復元時は`Set Piece.CurrentCellIndex = BoardPosition` → `GetCellLocationByIndex(BoardPosition)` → `K2_SetActorLocation`で直接テレポートするよう変更（新規ゲーム開始時は既存の`MoveToCellIndex(0)`のまま）。

**原因2（見つけて直したはずが再発、根本原因）**: 修正1回目のテストで4人中1人しか正しくテレポートされなかった。原因は、復元判定に使った`bHasSavedGame`変数を`RestoreStateFromMinigame`の最後で`false`にクリアしていたため、その"後"に実行される4体の駒配置ループがこの値を読んだ時点で既に`false`になっており、正しく判定できていなかった（クリアされるタイミングと駒配置ループの実行タイミングの前後関係を見落としていた）。**Fix**: `BP_DoborokuGameMode`に新規スクラッチ変数`bWasRestoringGame`を追加し、`StartGameEvent`の復元判定(`Branch`)の直前に`bWasRestoringGame = bHasSavedGame`で値を確定・保存。4体の駒配置Branchの条件はこの確定値を参照するよう変更（`RestoreStateFromMinigame`が後から`bHasSavedGame`自体をクリアしても影響を受けない）。

修正後、PIEで4人全員の`CurrentCellIndex`/`ActorLocation`が`BoardPosition`と一致することを数値・スクリーンショットの両方で確認済み。

**教訓**: 「クリアされるフラグ」を、そのクリア処理より後で実行される別の判定に使い回すと、実行順序次第で意図しない結果になる。フラグを立てた後どこかで自動的にクリアされる設計の場合、それを参照する全ての箇所が「クリアされる前」に評価されることを保証できないなら、専用の確定値（スナップショット）を別変数に持たせること。

## 0.19 直近の作業（2026-09-13）: ミニゲーム(重機レース)統合 — 実装完了、PIE検証は未実施

**担当チャットの役割**: 別チャットで作り込まれた重機レースミニゲーム(`Docs/ミニゲーム関連/重機レース/DobokuGame_0913.zip`、別UEプロジェクト)を、メインの`doboroku_dev`プロジェクトへ実際に統合する作業。仕様書は`Docs/ミニゲーム関連/重機レース/重機レース_仕様書_v1_1.md`、統合の窓口仕様は`Docs/ミニゲーム関連/ミニゲーム統合ガイド.md`。

**やったこと**:
1. zipのContentフォルダ(Blueprints/Materials/Meshes/UI/Input/Maps、Backup・個人用Collectionsは除外)を、フォルダ構造を保ったままファイルコピーで`doboroku_dev/Content`直下に統合(`/Game/Blueprints/`, `/Game/Materials/`, `/Game/Meshes/`, `/Game/UI/`, `/Game/Input/`, `/Game/Maps/Lvl_RaceTest`)。ロード・コンパイルで相互参照が壊れていないことを確認済み。
2. **レベル遷移でGameState/GameModeが全消去される問題**への対応として、新規`BP_DoborokuGameInstance`(GameInstance)を作成しプロジェクト設定に登録。すごろく側の全プレイヤーデータ・盤面状態を保存/復元する仕組みを`BP_DoborokuGameState`に実装(`SaveStateForMinigame`/`RestoreStateFromMinigame`/`FindPlayerInArrayByNumber`/`ConsumeMinigameResultIfPending`)。
3. `BP_DoborokuGameMode`に`OnMinigameStarted`購読(→状態保存→`OpenLevel(Lvl_RaceTest)`)と、復帰用`RestoreGameAfterMinigame`(既存`StartGameEvent`を保存値で呼び出し、`InitializeGame`呼び出しと駒の初期配置だけを`bHasSavedGame`で分岐)を実装。
4. レース側`BP_GM_RaceTest`: `ReportResult`に結果集計を実装(同着でも一意な順位になるよう`FinishMiniGame`の比較ロジックを修正)、`OpenLevel`の戻り先を誤った`Lv_MainBoard`から実際の`Doboroku_Main`に修正、`NumHumanPlayers`をdoboroku仕様(人間1人固定)で初期化。
5. **既存の`HandleMinigameCell`が暫定UI(`WBP_MinigameResult`用の`BuildRandomMinigameRanking`+`OnMinigameResultReady`)を無条件発火していたため、新フローと二重動作しないよう削除**(重要、統合ガイドには明記されていなかった罠)。

全アセットはコンパイルエラー0件・保存済み。詳細な設計判断・ハマった点(パラメータ付きディスパッチャへのbind方法、Custom Eventの呼び出し方、`get_graph_definition`/`get_nodes_in_graph`のインデックス対応の罠、同着対応の順位計算など)は`CLAUDE.md`末尾の同名gotcha参照。

**PIE検証済み(2026-09-13追記)**: 「タイトル→モード選択→人数決定→ミニゲームマスに止まる(`HandleMinigameCell`直接呼び出し)→レース遷移→レース走行→`NextRound`連打でGameOver→`RequestFinish`→盤面へ自動復帰→コイン/ポイント/手番表示が正しく復元→実際にサイコロを振って駒が移動」の一連をPIEで通しで確認し、正常動作を確認した。検証中に2件のバグを発見し修正済み:
- **`DisplayedTurnPlayer`が復元処理で未設定のままだった** — 「いまのばん: -」と表示され、サイコロボタンが押せなくなるバグ。`RestoreStateFromMinigame`の末尾(`bHasSavedGame=false`をセットする直前)に`DisplayedTurnPlayer = GetCurrentPlayer()`を追加して修正。
- **`BP_GM_RaceTest::bReturnToBoard`をtrueにする処理がどこにも無かった** — 手動でセットしない限り、レース終了後`OpenLevel(Doboroku_Main)`が永久に呼ばれないバグ(統合時に見落としていた)。`ReceiveBeginPlay`の`NumHumanPlayers=1`設定の直後に`bReturnToBoard=true`を自動セットするよう追加して修正。
- 修正後、`bReturnToBoard`を手動セットせず最初から最後まで通しで再検証し、正常動作を再確認済み。

**まだ未検証(次回以降でよい、優先度低)**:
- 実際のドラフトUI(`IMC_Draft`の4パッド入力)は今回`HandleMinigameCell`直接呼び出し+`NextRound`連打というショートカットで進めたため未検証。CPU任せの自動選択だけは機能している(NumHumanPlayers=1が正しく伝わり、レースが実際に3D空間で完走した)。
- ミニゲーム統合ガイド§3の「未確定・要相談の項目」(ゴール済みプレイヤーの扱い、同着処理)は今回は暫定対応(同着はPlayerIndex若い順)で進めた。仕様として問題ないか要確認。

## 0.18 直近の作業（2026-09-13）: パネルを半透明に+ボタンのホバー/コントローラーフォーカス表示+押し込み演出

ユーザーから2点の演出依頼: (1)コントロールパネルの背景を完成時は透けるようにしたい、(2)はじめる/おわる
ボタンをマウス・コントローラーどちらで選択しても分かりやすく、押し込みのような演出が欲しい。

(1)は「画面全体の背景」か「パネル画像自体」のどちらを指すか曖昧だったため確認したところ、**パネル画像
自体を半透明にして背後のタイトル画面の背景がうっすら透けて見えるようにしたい**という回答だった。

**実装**:
- `PanelBG`(`T_ControlPanel`)のBackgroundブラシの`tint_color`のアルファ値を調整。PIE中にライブ
  ウィジェットインスタンスを直接編集して複数の値(0.82→0.55→0.68)を試し、その都度スクリーンショットで
  確認する高速ループで決定 → **最終値0.68**。アセット本体にも同じ値を書き戻してcompile+save。
- `Btn_Start`/`Btn_End`の背後(パネルより前・ボタンより後ろ)に`Glow_Start`/`Glow_End`という`Image`を
  追加。`WidgetService.reorder_component(widget_path, component_name, new_index)`でz順を調整(既存の
  remove_child+add_child再追加トリックより簡単な正式なAPI)。
- `Tick`で毎フレーム `KismetMathLibrary::BooleanOR(Widget::IsHovered(), Widget::HasKeyboardFocus())`
  を評価し、`Glow_X`の`Visibility`をVisible/Collapsedに切り替え。**`UButton`標準のHovered/Pressed
  スタイルはマウスホバーにしか反応せず、コントローラー/キーボードのナビゲーションフォーカスには反応
  しない**ため、この専用チェックが必要だった。
- 最初のグロー実装(8px外側に拡張・アルファ0.9)は**パネルのテクスチャを完全に覆い隠し、`Btn_End`では
  パネルの角丸を突き破って背景にまではみ出す**という失敗だった。PIEスクリーンショットの該当箇所を
  切り抜き2倍拡大して確認し発見。**修正: 拡張幅3px・アルファ0.4**に縮小 → パネルの金属質感を保ちつつ
  柔らかい金色のハイライトとして自然に見えるようになった。
- 「押し込み」演出: `Btn_Start`/`Btn_End`に`OnPressed`/`OnReleased`をバインドし、押下時に
  `SetRenderTranslation((0,4))` + `SetRenderScale((0.96,0.96))`、離した時に`(0,0)`/`(1,1)`に戻す。
  この2つのイベントはコントローラー/キーボードの確定ボタンでも(フォーカスが当たっていれば)マウス
  クリックと同様に発火するため、追加の分岐なしで両入力方式に対応できた。

**検証方法**: 実マウス・実コントローラーが無い環境のため、`unreal.Widget.set_focus()`(discover_python_class
で見つけたPythonネイティブメソッド、BPノードではない)でライブウィジェットにキーボード/コントローラー
相当のフォーカスを与え、`has_keyboard_focus()`で確認 → スクリーンショットでグロー表示を確認。押し込みは
生成される`BndEvt__..._OnButtonPressedEvent__.../OnButtonReleasedEvent__...`を直接`call_method`で
呼び出し、`render_transform`の値が期待通り変化→リセットされることを確認。

詳細はCLAUDE.md末尾の同名gotcha参照。

## 0.17 直近の作業（2026-09-13）: `WBP_TitleScreen`を実際の起動フローに接続+ボタン配線完了

ユーザーが自分でPIEしてもタイトル画面が見えない、と報告(「一度こちらの方で確認したいんですが、
こちらでPIEしても、タイトル画面が確認できません。」)。原因は`WBP_TitleScreen`がこれまで
`spawn_widget_in_pie`による手動デバッグ表示でしか確認されておらず、**`BP_DoborokuGameMode`の
実際の起動チェーンは直接`WBP_StartScreen`を作成していた**ため(=タイトル画面自体はバグではなく、
単に本番フローに未接続だった)。

**`BP_DoborokuGameMode::EventGraph`の起動チェーンを変更**:
- 旧: `Create WBP_DebugHUD → AddToViewport(DebugHUD) → Create WBP_StartScreen → Set
  StartScreenWidgetRef → AddToViewport(StartScreen)` が起動時に自動実行。
- 新: `... → AddToViewport(DebugHUD)` の`then`の接続先を、新規追加した
  `Create WBP_TitleScreen → Set TitleScreenWidgetRef(新規オブジェクト変数) →
  AddToViewport(TitleScreen)` に付け替え。旧`Create WBP_StartScreen`以降のチェーンはそのまま
  残し、新規パラメータ無しCustom Event `ShowStartScreen`の`then`から呼べるようにした(＝
  「オンデマンドで元のチェーンを再実行する」形。`disconnect_pin`+`connect_nodes`で既存リンクを
  付け替え、`build_graph`で新規ノード追加、という組み合わせ)。

**`WBP_TitleScreen`にクリックハンドラを実装**:
- `Btn_Start.OnClicked` → `GameplayStatics::GetGameMode`(pure) → `Cast To BP_DoborokuGameMode`
  → (成功時) `Call ShowStartScreen`(castの戻り値を`self`に) → `RemoveFromParent`(selfピン未接続
  =暗黙の自分自身でOK、コンパイルエラーなし)。
- `Btn_End.OnClicked` → `KismetSystemLibrary::QuitGame`(`SpecificPlayer`未接続でも動作 =
  内部で最初のローカルPlayerControllerにフォールバックする)。

**検証方法**(このプロジェクトで確立済みの「`*WidgetRef`経由で実ハンドラを呼ぶ」パターンを使用):
`BP_DoborokuGameMode`に新規`TitleScreenWidgetRef`オブジェクト変数(`add_object_variable`で作成
— 既存の"objectリファレンス変数はprimitive型しか作れない"という古いgotchaは誤りで、
`add_object_variable`なら一発で作れる)を追加し、CreateWidgetの戻り値をSetするノードを挿入。
PIE起動後、`gm.get_editor_property("TitleScreenWidgetRef")`で実ウィジェットを取得し、
`call_method("BndEvt__WBP_TitleScreen_Btn_Start_K2Node_ComponentBoundEvent_0_..._DelegateSignature")`
/ `Btn_End`版(index=1)を直接呼び出して確認:
- はじめる → タイトル画面が消え、`WBP_StartScreen`のモード選択画面(体験モード/通常モード)が
  正しく表示された(スクリーンショットで確認)。
- おわる → 別のPIEセッションで呼び出し、`IsPIERunning`が`False`に変化(ゲームが正しく終了)。

通常の`StartPIE`(手動操作なし)でもタイトル画面が自動表示されることをスクリーンショットで確認済み
— これでユーザー自身のPIEでも最初にタイトル画面が見えるようになった。

**まだ残っている**(任意/軽微): タイトルロゴの小さなチェッカー柄の焼き込み(メインタイトルと
サブタイトル帯の間の隙間)。

## 0.16 直近の作業（2026-09-13）: 背景除去スクリプトを滑らかに改良+パネル実装完了

ユーザーから「切り抜きの部分が粗い」との指摘。原因は背景除去スクリプトが**アルファ値を0か255かの
二択(ハードエッジ)で決めていた**ため。これを、境界付近のピクセルの白さに応じて滑らかにアルファを
変化させる方式(連続的なランプ)に改良し、角の丸み等がなめらかに見えるようにした(境界を横切る
アルファ値が`0→26→26→51→89→255`と段階的に変化することを確認)。

あわせてユーザーから、修正版の「左コントロールパネル」(チェッカー柄問題を解消した白背景版)と、
「おわるボタン」(下の余計な影を除去した版)を受け取り、改良スクリプトで処理・タイトクロップして
`T_ControlPanel`(1364×767)・`T_BtnEnd`(1364×766)として再インポート。`WBP_TitleScreen`の
仮グレー矩形パネルを実際のパネル画像に、`Btn_End`のスタイルも新しいテクスチャに差し替え。

PIEで確認 — 本物の金属パネル(角丸・ネジ・ヘアライン加工)の上に両ボタンが正しく配置され、
影の問題も解消済み。見た目は`配置図.jpg`とほぼ一致。

**まだ残っている作業**: ボタンのクリック処理(はじめる→モード選択画面へ、おわる→ゲーム終了)と
GameModeの起動フロー変更(現在も直接`WBP_StartScreen`を表示している)は未実装。タイトルロゴの
小さなチェッカー柄の焼き込み(メインタイトルとサブタイトル帯の間の隙間)も任意で残っている。

詳細は`CLAUDE.md`末尾の同名gotcha参照(改良版スクリプトのアルゴリズム詳細)。

## 0.15 直近の作業（2026-09-13）: 「はじめる」「おわる」ボタン実装(スクリプトで背景除去)

これまで3回試して失敗していた透過PNG問題の根本原因が判明: **Gemini等の画像生成AIに「透明背景で」と
指示しても、AIはアルファチャンネルを出力できず、チェッカー柄という「絵」を描いてしまう。** PNG形式で
保存しても、フォーマット上はアルファチャンネルがあるのに実際の値はほぼ全域が不透明(255)で、RGB側に
チェッカー柄の色(明るいグレーと暗いグレーの交互)が焼き込まれているだけ、という状態だった。

**対策**: プロンプトを「単色の白背景で」に変更してもらい、生成された画像(白背景、チェッカー柄なし)を
`はじめるボタン.jpg`/`おわるボタン.jpg`として受け取り、**自作のPowerShellスクリプトで背景除去**
(画像の外周から白色ピクセルをBFS(幅優先探索)で塗りつぶし、外周と繋がっていない白(文字の内部など)は
保護する方式)。誤って文字の中身まで透明にしてしまう問題を回避しつつ、確実に透過PNG化できた。
背景除去後、実際のコンテンツの外接矩形でタイトクロップしてからインポート:
`T_BtnStart`(1296×496)、`T_BtnEnd`(1034×526)。

`WBP_TitleScreen`に`PanelBG`(仮のグレー矩形、`左コントロールパネル`の本番画像待ち)・`Btn_Start`・
`Btn_End`を追加し、`配置図.jpg`をピクセル解析(ASCIIアートで濃淡マップ化)して求めた比率で配置。
PIEで見た目を確認済み — ボタンは正しく透過して表示され、配置図とほぼ一致する位置に収まった。

**小さな見落としを発見**: タイトルロゴ(`T_TitleLogo`)にも、メインタイトルとサブタイトル帯の間の
狭い隙間に、小さなチェッカー柄の焼き込みが残っていた(スクリーンショットを拡大して発見)。全体には
ほぼ影響しない程度の小さな箇所のため、修正するかどうかはユーザー判断待ち。

**まだ未対応**:
- `左コントロールパネル`画像はまだチェッカー柄問題が未解決(同じ「白背景で生成→スクリプトで除去」の
  流れで対応予定)。届き次第、`PanelBG`のプレースホルダーと差し替える。
- ボタンのクリック処理(はじめる→モード選択画面表示、おわる→ゲーム終了)とGameModeの起動フロー変更は
  まだ未実装。

詳細は`CLAUDE.md`末尾の同名gotcha参照(背景除去スクリプトの実装詳細、ロゴの見落とし発見方法など)。

## 0.14 直近の作業（2026-09-13）: 新規`WBP_TitleScreen`にロゴを実装(ボタンは保留)

タイトル画面を「はじめる/おわる」の専用画面として別途作る方針(以前の設計相談でB案として合意)に
基づき、`/Game/Doboroku/Blueprints/UI/WBP_TitleScreen`を新規作成。

- `解像度＿高.png`(1243×417、高解像度版ロゴ、透過確認済み)を`T_TitleLogo`に上書きインポート。
- `WBP_StartScreen`への一時的な組み込み(前回のセッションで解像度確認のためだけに追加した
  `IMG_TitleLogo`と非表示化した`TXT_Title`/`TXT_Subtitle`)は元に戻し済み — ロゴの本来の置き場所は
  この新しい`WBP_TitleScreen`。
- `WBP_TitleScreen`は`CanvasPanel`ルート + 背景`Border`(仮の水色、マップ完成までの仮置き) +
  ロゴ`Image`。ロゴの配置は`タイトル画面案.png`(1672×941)を目視で分析し、ロゴの外接矩形を
  画面全体に対する比率(x: 28%〜78%, y: 4.8%〜34.6%)として算出、`CanvasPanelSlot`の
  Anchorsをその比率でストレッチ指定(オフセット0)することで、解像度に依存せず同じ比率の位置に
  常に配置されるようにした。比率は画像自体のアスペクト比(1243:417)とも一致するよう選定して
  いるため、歪みは発生しない。
- PIEで表示確認し、モックアップと近い位置・大きさになっていることを確認済み。

**「はじめる」「おわる」ボタンはまだ未実装** — ユーザーが用意した画像が`.jpg`でアルファチャンネルを
持てないため、PNGでの再保存待ち。ボタン画像が揃い次第、同じ`WBP_TitleScreen`に追加し、
`はじめる`クリックで既存の`WBP_StartScreen`(モード選択画面)へ遷移、`おわる`でゲーム終了、という
導線を実装する予定。GameModeの起動フロー自体もまだ`WBP_StartScreen`を直接表示する現状のままで、
`WBP_TitleScreen`を最初に表示するようには未接続(ボタンが揃ってから配線する)。

詳細は`CLAUDE.md`末尾の同名gotcha参照(`CanvasPanelSlot`の比率アンカーの組み方、
`capture_image`のPIE埋め込み時のエディタUI映り込みなど)。

## 0.13 直近の作業（2026-09-12）: タイトルロゴ画像の透過確認→インポート

`Docs/タイトル画面案.png`(AI生成のタイトル画面モックアップ)からロゴ文字部分を切り抜いて
Widgetに組み込みたいという要望に対応。

- ユーザーの1回目の保存(`Gemini_Generated_Image_....jpeg`)は見た目上チェッカー柄で透明そうに
  見えたが、**拡張子が`.jpeg`でそもそもアルファチャンネルを持てない形式**だった。PowerShellで
  `[System.Drawing.Image]::FromFile($path).PixelFormat`を確認したところ`Format24bppRgb`(アルファ
  なし)であることが判明し、チェッカー柄は実は不透明な灰色/白のピクセルとして焼き込まれていた。
- 2回目の保存(`title_logo_transparent_cropped.png`)は`Format32bppArgb`で、実際にピクセルの
  アルファ値をグリッドサンプリングして背景側が`A=0`、ロゴ本体が`A=255`になっていることを確認 —
  正しく透過PNGだった。
- `/Game/Doboroku/UI/Textures/T_TitleLogo`としてインポート(`TEXTUREGROUP_UI`に設定)。
- 使い捨てのテストWidget(青い背景の上にロゴ画像を重ねただけのもの)をPIEで表示し、透過が正しく
  描画される(灰色の四角や縁が出ない)ことをスクリーンショットで確認してから削除。

詳細・ハマったポイント(`WidgetService.add_component`の引数順、`SlateBrush.image_size`が
Pythonから直接設定しづらい件など)は`CLAUDE.md`末尾の同名gotcha参照。

## 0.12 直近の作業（2026-09-12）: 待機中の駒がカメラの方を向くように(→顔が見える向きに修正)

ユーザー要望「idle状態で駒はカメラに向かって正面を向くようにして(正対するようにして)」に対応。
`BP_PlayerPiece::Tick`の既存`Branch(bIsMoving)`の`else`(未移動=待機時)が今まで何も繋がっていな
かったため、そこにカメラの方を向く処理を追加した(`GetPlayerCameraManager→GetCameraLocation`と
自身の`GetActorLocation`を`FindLookAtRotation`に渡し、Yawだけ取り出して`SetActorRotation`)。

**最初の実装は逆向き(背中がカメラ側)だった**。ユーザー指摘「逆向きです。idle時に顔をみえるように
して」を受けて調査したところ、待機用メッシュ(`PieceIdleSkeletalMesh`、以前の黒表示バグ対応で
コンポーネントにYaw=90の補正が入っている)はアクターのローカル+X軸が「背中側」、−X軸が「顔側」に
対応していることが判明。`BreakRotator`の`Yaw`出力に180度を足す(`Add_DoubleDouble`)ことで
どちらの軸がカメラを向くかを反転させ、顔側がカメラを向くように修正した。

検証時の教訓: 最初にカメラの視点からの引きの1枚のスクリーンショットだけで「正面向き」と判断した
のは誤りだった(このキャラクターのフード・襟は前後どちらから見てもそれっぽく見えてしまう)。
今回は駒の片側・反対側の両方から寄ったアングルで確認し、片方は後頭部(顔なし)、もう片方は
上着の胸ポケットと笑顔の一部が見えることを確認して初めて正しいと判断した。

詳細は`CLAUDE.md`末尾の同名gotcha参照(`build_graph`の正しいPython呼び出し形もあわせて記録)。

## 0.10 直近の作業（2026-09-11）: 影側の暗さをライティングで解決(SkyLight強度アップ)

0.9までのテクスチャ明るさ調整後も「光の当たり方なのか若干暗く見えます」とのフィードバック —
これは色ではなく、`DirectionalLight`の反対側(影になる面)が暗いという**ライティングの問題**と
判断。

- 同じ駒を光が当たる面/影になる面の両方からスクリーンショットで比較し、影側が明確に暗いことを確認。
- 第一候補として`Config/DefaultEngine.ini`に既にあった`r.LocalExposure.ShadowContrastScale`
  (Local Exposureのローカルトーンマッピング機能)を0.8→0.05まで下げて試したが、**見た目にほぼ
  変化なし**(このゲームのようなフラットで低ダイナミックレンジのシーンでは効果が薄いと判明)。
- 第二候補の`SkyLight`強度を上げる方法に切り替え。PIE中に`SkyLight`アクターの
  `light_component.intensity`を直接書き換えてリアルタイムに試し(1.0→3→8→15→20→35と段階的に
  上げてスクリーンショット比較)、**20.0**で影側にも自然な色・グラデーションが出て、かつ
  盤面全体(床・他の駒)も白飛びしないバランスと判断。
- Editorワールドの実アクター(`EditorActorSubsystem.get_all_level_actors()`で取得、PIE中の
  インスタンスではない)に同じ値を設定し、`LevelEditorSubsystem.save_current_level()`で保存。
  新規PIEセッションで値が20.0のまま反映されていることを確認済み。
- テクスチャ側の`adjust_brightness`等(2.05/1.4/0.2、全4色)はそのまま維持。

詳細は`CLAUDE.md`末尾の同名gotcha参照。

## 0.9 直近の作業（2026-09-11）: 明るさ調整の追加チューニング＋全色適用

0.8で黄色に適用した明るさ調整(1.35/1.15)では「未だに黒っぽいです」とのフィードバック。
1色ずつ試す方針で、まず1P(赤)だけをより強く(1.8/1.3/彩度0.15)調整してPIEで確認 →
ユーザーから「あと少しだけ明るくしてそれを全体適用して」と了承をもらったため、
最終的に`adjust_brightness=2.05`, `adjust_saturation=1.4`, `adjust_vibrance=0.2`を
4色すべて(各色のConstructionWorker/idle、計8テクスチャ)に適用。赤・青・緑はPIEで
明るく鮮やかになったことを確認済み(黄色は前段階の確認で確認済み)。

## 0.8 直近の作業（2026-09-11）: 黄色駒の明るさ改善 + 頭上の色球削除

ユーザーから2点の指摘・依頼:
1. 「黄色だけを用いていたときはもっと明るかったです」— 3P(黄色)の駒が以前より暗く見える。
2. 「頭上の色球は削除して」— `PieceColorMarker`（各プレイヤーの体が別モデルになった今は冗長な、
   頭上の色識別用の小球）を削除してほしい。

**明るさ調査**: レベルの露出設定(`PostProcessVolume PPV_Global`のオートエクスポージャー、
`DirectionalLight`強度25000)を疑い、`ShowFlag.EyeAdaptation 0`で無効化してみたところ画面全体が
白飛びしたため、オートエクスポージャーは「正しく明るいシーンを補正している」だけで犯人ではないと判明。
4色のマテリアルインスタンスのパラメータ(DiffuseColorMapWeight, AmbientColor等)もすべて色間で完全に
同一だったため、マテリアル設定の問題でもない。唯一の違いは各色のベースカラーテクスチャそのもの
（赤・青・緑は`_r`/`_b`/`_g`サフィックス付きの後発インポート版、黄色だけ元のサフィックスなしテクスチャ
＝色分け前からある無加工のオリジナル）。**対処**: 黄色のベースカラーテクスチャ（歩行・待機の両方）に
`adjust_brightness=1.35`, `adjust_saturation=1.15`, `adjust_vibrance=0.1`を設定。レベル全体の照明を
変えず、対象アセットのみに限定した可逆的な調整。PIEのビフォーアフタースクリーンショットで明るさ向上を
確認済み。

**色球削除**: `PieceColorMarker`はグラフ内で`SetPieceColor`(4色分、各色の
`SetSkeletalMeshAsset`呼び出しの直前に挟まっていたため削除後に再配線が必要だった)と
`SetFrontFocus`(こちらは末端ノードだったため再配線不要)の計12ノードから参照されていたため、
先にそれらのノードを削除・再配線してからコンポーネント本体を`remove_component`で削除。
コンパイルエラーなし、PIEで色球が表示されないことを確認済み。

詳細は`CLAUDE.md`末尾の同名gotcha、および`project_player_piece_walk_animation.md`の
「2026-09-11 follow-up 2」セクション参照。

## 0.7 直近の作業（2026-09-11）: 待機状態(idle)が真っ黒になるバグの修正

ユーザー報告「確認したところ待機状態(idle)のときが真っ黒です」（歩行時は正常、idle時のみ）を調査・修正。
原因は2つ重なっていた:

1. **アイドルメッシュの正面向きが歩行メッシュと90度ズレていた。** 単独の検証用Blueprintでアイドル
   メッシュだけ配置し、歩行メッシュで正しく映ったカメラ角度から撮ると横/背面が映ることを確認。
   `RelativeRotation`の`Yaw`を試行錯誤し、`Yaw=90`で正面(顔)が正しく明るく映ることを確認。
   `PieceIdleSkeletalMesh`の`RelativeRotation`を`(Pitch=0,Yaw=90,Roll=0)`に設定（色に依存しない
   固定値、赤・青で確認済み、他2色も同一パイプライン由来のため同様と判断）。
2. **本当の主原因**: `PieceSkeletalMesh`と`PieceIdleSkeletalMesh`の両コンポーネントに、ユーザーが
   以前行った失敗済みの色変更実験の残骸`M_Idle_Red_Test`マテリアルが`OverrideMaterials`として
   Blueprint CDOレベルで残っていた。これはBlueprintのグラフのどこにも現れない(=`SetMaterial`
   ノード等が一切無い)、コンポーネントのプロパティとして直接埋め込まれた上書きで、正しい色別
   `tripo_material_*`を静かに覆い隠していた。`set_component_property(bp, comp, "OverrideMaterials",
   "()")`で両コンポーネントともクリアし、コンパイル・保存。PIEで4Pの`PieceIdleSkeletalMesh`の
   `override_materials`が空配列になったこと、および実際に緑色で正しく表示されることを確認済み。

**教訓**: メッシュ自体のマテリアルアセットを確認しても正常なのに描画が黒い/おかしい場合、
コンポーネントの`OverrideMaterials`プロパティ自体を疑うこと（グラフ監査では発見できない）。
詳細は`CLAUDE.md`末尾の同名gotcha、および`project_player_piece_walk_animation.md`の
「2026-09-11 follow-up」セクション参照。

## 0.6 直近の作業（2026-09-11）: プレイヤーごとの色モデル適用

`/Game/Characters/{red,blue,yellow,green}` にユーザーが色ごとの完全な3Dモデル一式（歩行メッシュ・
アイドルメッシュ・アニメ・独自スケルトン・専用マテリアル）をインポート済みだったのを、1P=赤/2P=青/
3P=黄/4P=緑（`WBP_PlayerHUD`の配色と一致）に正しく適用した。作業中に判明した重要事項:

- **`SetPieceColor`はユーザーが前回エディタで直接いじった痕跡（黄色を別の色にしようとした失敗実験
  `SetVectorParameterValueOnMaterials`約20個、空の`SetMaterial`）が残っていたため削除して整理した。**
  また`PieceIdleSkeletalMesh`という新規コンポーネント（ユーザーが既に追加済み、アイドル時のメッシュ
  表示切り替えロジックもBeginPlay/Tick/MoveToCellIndexに既に配線済み）があったが、`PlayAnimation`の
  アニメ指定ピンが3箇所とも空だった。今回、色ごとに`PieceSkeletalMesh`/`PieceIdleSkeletalMesh`の
  メッシュと`CurrentWalkAnim`/`CurrentIdleAnim`（新規オブジェクト参照変数）を切り替えるようにし、
  空だったアニメ指定ピンも埋めた。各色は専用スケルトンを使っているため、黄色のアニメを他の色の
  メッシュに再生すると壊れる可能性があった点に注意。
- **新発見**: `unreal.BlueprintService.add_object_variable`でオブジェクト参照型のBlueprint変数を
  問題なく追加できる（`CLAUDE.md`の古いgotchaは`add_variable`単体の話で誤って「不可能」と一般化して
  いた）。
- 検証中、新しい色のメッシュがPIEでもエディタビューポートでも真っ黒に見えて焦ったが、**単なる逆光**
  だった（カメラを反対側に回すと正しい色が見えた）。
- `PieceColorMarker`（頭上の色球、旧単色モデル時代の識別用）は今や冗長。削除はしていない（未依頼のため）。
  ユーザーに確認の余地あり。

詳細・全経緯は `project_player_piece_walk_animation.md` の「2026-09-11」セクション参照。

# 引継ぎメモ（最終更新: 2026-09-07）

新しいチャットを始めたら、**このファイル → `CLAUDE.md`（同フォルダ）の順に読むこと。**
`CLAUDE.md` には VibeUE / Blueprint 操作の罠が時系列で蓄積されている（末尾の gotcha 群が最重要）。
Codex等、Claude Code以外のツールで作業を引き継ぐ場合は `CLAUDE.md` の代わりに **`AGENTS.md`**（同一内容）を読むこと。

## 0.5 直近の作業（2026-09-07）: 駒モデル刷新 + 歩行アニメーション + 経路追従移動

`/Game/Doboroku/Blueprints/Board/BP_PlayerPiece` を作業員モデルに刷新し、歩行アニメーション・経路追従移動を実装済み。
詳細は memory の `project_player_piece_walk_animation.md` を参照。要点:

- 駒モデル: 旧コーン(プレースホルダー)→ `/Game/Characters/ConstructionWorker/Standard_Walk` スケルタルメッシュ
  （新規コンポーネント `PieceSkeletalMesh`、スケール**900**）。プレイヤー色識別は頭上の小球
  `PieceColorMarker`（既存の `MI_PlayerColor_*` を流用）に変更。旧`PieceMesh`は削除せず非表示化。
- **移動ロジックを瞬間移動→経路追従の補間移動に全面書き換え。** 盤面はスネーク状（1-7が+X、8-14が-X…と
  90度で折れ曲がる7セグメント構造）なので、単純な直線補間だと角を斜めに突っ切ってしまう
  （ユーザー報告「駒の移動方向と体の向きが正しくない」で発覚）。新規変数
  `CurrentCellIndex`/`MoveWaypoints`（配列）/`MoveWaypointIndex`/`TargetCellIndexForMove` と新規関数
  `GetCellLocationByIndex(Index)` を追加し、`MoveToCellIndex` は現在地の次のマスから目標マスまでの
  ウェイポイント列を組み立てて`Tick`で1区間ずつ歩くようにした。歩行アニメーションは
  `Standard_Walk_Anim` をループ再生、`MoveDuration`（1区間あたりの秒数、既定**1.8秒**）ごとに次の区間へ。
- 同一マスに複数駒がいる時の分散配置 `SetFrontFocus` が非表示化した旧`PieceMesh`をクラス指定で
  探していて無効化されていたのを新メッシュ向けに修正、分散幅の定数もスケール変更（150→900）に合わせて
  6倍に比例更新。あわせて駒が地面から浮いていたバグ（旧コーン用の高さオフセットを引きずっていた）も修正。
- **重大インシデント**: 移動完了待ちに `while piece.get_editor_property("bIsMoving"): time.sleep(0.1)` を
  Unreal組み込みPython内で実行し、**ゲームスレッドを完全にデッドロックさせてエディタが応答不能になった**
  （`Tick`とそのループが同一スレッドを奪い合うため）。`BuildAndLaunchGame.ps1 -SkipBuild` で復旧。
  **今後絶対にやらないこと**: エンジン駆動の状態変化をUnreal内Pythonの `while`/`time.sleep()` で
  待ってはいけない。別々の `execute_python_code` 呼び出しの間に、ホスト側（Bashツール等）で `sleep`
  すること。

## 0. 最初に確認すること

1. **`unreal-mcp` MCPサーバーの接続** — 失敗していることが何度かあった。Unreal側の作業前に必ず確認する。
   接続失敗は「機能が無い」のではなく接続の問題なので、ユーザーに再接続を依頼すること。
2. **PIEテスト前に** `unreal.PerformanceService.set_background_throttling(False)`、終わったら `True` に戻す。
3. **トークン節約ルール**（`CLAUDE.md` §10）に従うこと。研究室のTeamプランを**全員で共有**しているため、
   使いすぎると他の人の枠を奪う（超過課金は発生しない＝止める必要はないが、無駄遣いは避ける）。
4. **今後の実装方針（2026-09-06 ユーザー指示）**: これまで全機能をBlueprintのみで作ってきたが、
   **C++の方が実装しやすい部分（複雑な分岐ロジック・値の対応表・配線ミスが起きやすい処理など）は今後C++で書くこと。**
   `Source/doboroku_dev/` にはまだボイラープレートしかない（ゲームプレイクラスはゼロ）。UMG/Slateを
   C++から触るなら `doboroku_dev.Build.cs` に `Slate`/`SlateCore` の追加が必要。C++変更後は
   `BuildAndLaunchGame.ps1` でビルドし `lastBuild.status == "succeeded"` を確認するまで完了扱いにしない
   （`CLAUDE.md` 冒頭の Environment/evidence 節を参照）。単純な配線・ディスパッチャ購読・Widgetレイアウト
   は引き続きBlueprintの方が早いことが多いので、都度どちらが適切か判断する。

---

## 1. プロジェクト概要

「土木すごろく」— 土木を題材にした4人対戦型すごろくゲーム。Unreal Engine 5.8 + VibeUE の Python API で開発。

- **確定仕様書**: `Docs/土木すごろく_ゲーム仕様書_確定版_v1.0.md`（本書の §番号 はこの文書のもの）
- **プレイヤー構成**: P1 = 人間、P2〜P4 = CPU（`BP_DoborokuGameMode` にハードコード）。
  「1Pの番しかサイコロを振れない」のは**正しい動作**（`CanHumanRoll` が非CPUを要求している）。
- **主要アセット**:
  - `/Game/Doboroku/Blueprints/Core/` — `BP_DoborokuGameState` / `BP_DoborokuGameMode` / `BP_DoborokuPlayerState` / `BP_BoardCamera`
  - `/Game/Doboroku/Blueprints/UI/` — 各ウィジェット
  - `/Game/Doboroku/Blueprints/Board/` — `BP_PlayerPiece` / `BP_BoardCell`
  - `/Game/Doboroku/Data/` — DataTable・構造体・Enum

---

## 2. 最重要の設計原則 — ゲームロジックと表示の分離

**`TakeTurn` はサイコロ〜マス効果〜手番交代まで全部を同期的に解決する。**
一方、駒の移動・カメラ・UI は遅れて演出される。そのため **表示系が生のゲーム状態を直接読むと必ずズレる。**
実際にユーザーから3回連続で「ズレている」と報告を受け、その都度この原則で直した。

| 用途 | 参照するもの |
|---|---|
| ゲームロジック（判定・加点・進行） | `GetCurrentPlayer()` など**生の状態** |
| カメラの注視先 | `OnNextTurnReady` → `TurnTransitionDelay + CellUIDelay` 待ち |
| 「いまのばん」ラベル | `DisplayedTurnPlayer`（`PromoteDisplayedTurn` が `OnDiceStopped` 解禁後に更新、後述） |
| サイコロを振るボタンの有効/無効 | `CanHumanRoll()`（`DisplayedTurnPlayer == GetCurrentPlayer` を含む） |
| 物理サイコロの停止・出目表示・駒の移動 | 人間の手番は `OnDiceStopped`（スペース再押下）待ち、CPUは `TurnTransitionDelay` 後に自動（後述） |
| 各マスのUI生成 | `TurnTransitionDelay + CellUIDelay` 待ち |

**ただしブロック用フラグ（`b*Pending` 系）は即座に立てること。** 演出だけ遅らせ、ガードは遅らせない。
次に「〜がズレている」と言われたら、まずそこが生の状態を読んでいないかを疑うこと。

### サイコロの「目押し」停止（2026-09-06 追加）

サイコロは振ってから**人間の手番なら押した瞬間まで**回り続ける（タイマーで自動停止しない）。CPUの手番だけ
`TurnTransitionDelay` 後に自動停止する。`bDiceStopPending` / `OnDiceStopped`（GameState）が唯一の合図で、
`BP_Dice`・`BP_PlayerPiece`（駒移動）・`WBP_TurnHUD`（出目表示）は全員これを購読して同時に反応する。
詳細な設計・ハマった点は memory の `project_dice_roll_animation.md` を参照（`IsTurnInputBlocked` に
`bDiceStopPending` を足さないとCPUターンが人間の未確定ロールを追い越して進んでしまう、等）。

### ターン進行まわりの主要メンバー（`BP_DoborokuGameState`）

- **入力ガード**: `IsTurnInputBlocked()` = `bConstructionChoicePending` OR `bPreventionChoicePending`
  OR `bMinigamePending` OR `bPostGoalQuizPending` OR `bQuizWidgetOpen` OR（クイズ進行中）OR `bDiceStopPending`
- **ターン駆動**: `RequestHumanRoll()` → `CanHumanRoll()` → Custom Event `ExecuteTurn` → `ScheduleNextTurn`
  （`ScheduleNextTurn` はブロック中は自分を呼び直してポーリングし、解除されたらCPUなら続行・人間なら停止）
- **表示用**: `DisplayedTurnPlayer` / `PromoteDisplayedTurn` / `LastDiceValue` / `bDiceStopPending`
- **ディスパッチャ**: `OnDiceRolled` / `OnDiceStopped` / `OnNextTurnReady` / `OnConstructionChoiceRequested` /
  `OnPreventionChoiceRequested` / `OnMinigameResultReady` / `OnPostGoalQuizStarted` / `OnPostGoalQuizResolved`
  （いずれも引数なし。ウィジェット側が GameState から必要な値を直接読む方式）

---

## 3. 完成している機能

### ゲームシステム（仕様書の穴はすべて塞がった）

- **ターン進行** — `WBP_TurnHUD`（画面下中央）。「いまのばん: 1P（あなた）/ 4P（CPU）」「でため」「サイコロを振る」。
  CPUの手番は `ScheduleNextTurn` が自動進行し、選択待ち中は自動でポーズする。
  **スペースキーの入力経路は `BP_BoardCamera`（プレイヤーPawn）の1本だけ**で、同じ `RequestHumanRoll` ガードを通る。
- **クイズマス**（§7.4）`WBP_Quiz` — 4人同時回答、CPU自動回答（2〜7秒・正解率60%）、速度順位でコイン配分、20秒でタイムアウト。
- **建設マス**（§7.1）`WBP_ConstructionChoice` — 手番プレイヤー単独の選択。主要建設5種／全完成後はグレードアップ。
  費用不足・建設済み・強化済みは自動グレーアウト。
- **防災マス**（§7.2）`WBP_DisasterPreventionChoice` — 防災建設4種／被害の修復／点検を1リストに統合し状況で出し分け。
  **可変長リストを固定11スロット**（0-3 = 防災建設 / 4-9 = 修復 / 10 = 点検）で扱う設計。
- **ミニゲームマス**（§7.6）`WBP_MinigameResult` — 中身は §14 で対象外のため **順位ランダム＋報酬配布の暫定実装**。
  画面に「※ミニゲームの中身はこれから作ります」と明記。本実装は既存の `OnMinigameStarted` に繋げばよい（未使用で温存）。
- **ゴール後クイズ**（§7.5）`WBP_PostGoalQuiz` — ゴール済み・回答3問未満のみ。正解で知識+1（コインなし）。
  通常クイズとは**別の状態変数**を使う（同時に開きうるため）。開始は他UIが閉じるまで待つ。
- **災害マス・資金マス** — 既存実装（`TriggerDisaster` / `HandleFundCell`）。
- **結果画面** `WBP_ResultsScreen` — 合計まちづくりポイント順にソート表示。
- **スタート画面** `WBP_StartScreen` — 体験モード／通常モード選択。

### 演出・補助

- **カメラ** `BP_BoardCamera` — 桃鉄風の2段階演出。**ターンが回ってきた時点で（振る前に）その駒を参照**し、移動したら追従する。
- **駒** `BP_PlayerPiece` — 作業員モデル（`Standard_Walk`スケルタルメッシュ）が歩行アニメーション付きで
  盤面のスネーク経路をマス単位で歩く（2026-09-07実装、詳細は上記「0.5」参照）。同一マス上ではX/Yスロットで
  重ならないよう配置。
- **デバッグ設定画面** `WBP_DebugSettings` — PIE中に **Tabキー**で開閉。下記パラメータを実行中に調整できる。

---

## 4. 調整可能なパラメータ（Tabキーのデバッグ画面）

| 表示名 | 変数 | 既定値 | 意味 |
|---|---|---|---|
| Pitch / Yaw / Distance | — | — | カメラ位置 |
| FollowSpeed | `FocusInterpSpeed` | 2.0 | カメラが目標へ追いつく速さ |
| ターン遷移速度 | `TurnTransitionDelay` | 1.0 | 振ってから駒が動くまで |
| マス効果まち | `CellUIDelay` | 1.5 | 駒が着いてからマスUI・表示が切り替わるまで |
| CPUかんかく | `CPUTurnDelay` | 3.0 | CPUの手番間隔（**上2つの合計2.5秒より長く保つこと**） |

- ゲーム開始時は `StartGameEvent` で **1.5秒**待ってから最初のターンが始まる（盤面を見せるため）。
- **既定値は `BP_DoborokuGameMode::StartGameEvent` が実行時にセットしている。**
  デバッグ画面のスライダーは BeginPlay 時点の値しか読めないため、スライダー側のデザイン時の値と揃えること
  （揃っていないと表示が食い違う。詳細は `CLAUDE.md` の該当 gotcha）。
- 「まだ表示が早い／遅い」と言われたら、まず **マス効果まち** を動かしてもらうのが手っ取り早い。

---

## 5. 次にやるべきこと（優先度順）

> **システム的な穴は全て塞がっている。** 全マス種別と §13 のラウンド進行の各ステップが実際に動く。
> 残っているのは見た目・演出・コンテンツのみ。

1. ~~サイコロアセット~~ — **完了（2026-09-06、複数回の追加修正あり）**。`BP_Dice`
   （`/Game/Doboroku/Blueprints/Board/BP_Dice`）を実装済み。当初 `/Game/Fab/Classic_dice/dicemodel` を
   使う予定だったが、目の配置が1〜6の正しい対応になっていないことが判明したため、
   `/Engine/BasicShapes/Cube` + 21個の `Sphere` から自作。`OnTurnStarted`/`OnNextTurnReady` で駒の隣に
   事前移動。**「目押し」対応**: 振った後は人間の手番なら**スペースキーを再度押すまでタイマーなしで回り続け**、
   押した瞬間に `LastDiceValue` に対応する回転で着地・駒移動・HUD表示が同時に確定する（CPUの手番だけ
   `TurnTransitionDelay` 後に自動）。`GameState::OnDiceStopped` が唯一の合図で `BP_Dice`/`BP_PlayerPiece`/
   `WBP_TurnHUD` 全員がこれを購読。詳細・ハマった点（`IsTurnInputBlocked` に足さないとCPUが追い越す等、
   ノード削除後の繋ぎ直し忘れでサイコロが全く回転しなかった話も含む）は memory の
   `project_dice_roll_animation.md` と `CLAUDE.md` 末尾gotchaを参照。レベルに1体配置済み
   （`BP_Dice_Instance`）。**新規セッションでまず「サイコロ動く？」だけでも一度PIEで実際に見てから次に
   進むこと**（過去に配線切れが2週間分のデータチェックをすり抜けた実績あり）。
2. **タイトル画面** — 現状は `WBP_StartScreen`（モード選択）が最初。タイトルはその手前に挟む想定（§14 で正式名称は未定）。
3. **§12.1 常時表示HUD** — 4人分の合計ポイント／コイン、手番プレイヤーの強調。現状は開発用 `WBP_DebugHUD`（生テキスト）のみ。
4. **§12.2 ポイント獲得演出** — 獲得理由・種類・増加量の一時表示と数え上げ。現在は即時加算のみ。
5. ~~駒の最終モデルと歩行アニメーション~~ — **完了（2026-09-07）**。上記「0.5 直近の作業」参照。
   `project_player_piece_walk_animation.md` に全経緯あり。
6. **ミニゲーム3種の中身** — §14 で対象外。暫定実装で穴は塞いである。

### 既知の制限

- `GetHumanPostGoalParticipant` は**人間1人前提**。§2.1 は人間2〜4人も許容しているが、GameMode が
  1人 + CPU3体をハードコードしているため現状は問題なし。人間を増やすならゴール後クイズUIも
  `WBP_Quiz` と同じ4人分パネル方式にする必要がある。
- 「何も選べません」系のメッセージなど、§14 で保留になっている分岐は暫定文言のまま。

---

## 6. PIEでの検証レシピ

```python
# 1) PIE開始（StopPIE と StartPIE は別コールに分けること。同一コールだと失敗する）
unreal.PerformanceService.set_background_throttling(False)
vibeue.exec_tool("EditorToolset.EditorAppToolset", "StartPIE")

# 2) ゲーム開始（スタート画面の実ボタンハンドラを叩く）
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
gm = unreal.GameplayStatics.get_game_mode(world)
gm.get_editor_property("StartScreenWidgetRef").call_method("OnExperienceClicked")

# 3) サイコロを振る（inject_key は Actor の InputKey に届かない。生成ハンドラを直接呼ぶ）
# ※ 最初の1P（人間）とは限らない。手番の順序はゲーム開始時のサイコロで決まるので、
#   事前に gs.get_editor_property("DisplayedTurnPlayer").get_editor_property("PlayerNumber") で確認すること。
pawn = unreal.GameplayStatics.get_player_pawn(world, 0)
k = unreal.Key(); k.import_text("SpaceBar")
pawn.call_method("InpActEvt_SpaceBar_K2Node_InputKeyEvent_1", args=(k,))
# 人間の手番はここでサイコロが回転し始めるだけで止まらない（bDiceStopPending=True）。
# もう一度同じ呼び出しをすると「止める」判定になり、その瞬間の LastDiceValue に対応する回転で確定する。
# 回転演出自体を確認したい場合は、この直後と1秒後の dice.get_actor_rotation() を比較すること
# （bRolling が True のままかつ回転値が変化していることを見る＝過去に配線切れで無反応だった実績あり）。

# 4) ウィジェットのボタンを押す（GameMode の *WidgetRef から実ハンドラを呼ぶ）
w = gm.get_editor_property("ConstructionWidgetRef")
w.call_method("BndEvt__WBP_ConstructionChoice_Btn_Option0_K2Node_ComponentBoundEvent_0_OnButtonClickedEvent__DelegateSignature")

# 5) テスト用に手番を進めたいときは内部APIを直接（ガードの内側）
gs = unreal.GameplayStatics.get_game_state(world)
gs.call_method("ExecuteTurn")
```

- **ガードは必ず両方向で確認する**（ブロック中は動かない ＋ 非ブロック時はちゃんと動く）。
  片方だけだと「そもそも呼べていなかった」のを見逃す（実際に一度見逃しかけた）。
- 自動クローズするパネルはMCPの往復より短命。見た目を見たいときは一時的に Duration を伸ばす。
- 状態で判定できることはスクリーンショットを撮らない（トークン節約）。多カラムのレイアウトだけは実機スクショ必須。

---

## 7. 参照すべきメモリファイル

`C:\Users\kinosita\.claude\projects\C--Users-kinosita-Documents-Unreal-Projects-doboroku-dev\memory\` 配下:

- `MEMORY.md` — 全メモリのインデックス。まずこれ。
- `project_dice_roll_animation.md` — **サイコロ実装の全経緯（Fabアセット断念→自作→サイズ調整→重なり回避→
  目押し化→回転が動かないバグの発見と修正）。サイコロ絡みの作業前に必読。**
- `project_turn_input_and_minigame.md` — **ターン送り・CPU自動進行・入力ガード・演出タイミング3段階の修正履歴（サイコロアセットを足す前に必読）**
- `project_post_goal_quiz.md` — ゴール後クイズ（通常クイズと状態を分けた理由・開始を遅延させた理由）
- `project_construction_cell_ui.md` — 建設マスUIの設計判断
- `project_disaster_prevention_cell_ui.md` — 防災マスUI（可変長リストを固定11スロットで扱う設計）
- `project_quiz_cell_implementation.md` — クイズマス実装の経緯と重大バグ3件
- `project_results_screen.md` — 結果画面／スタート画面
- `project_piece_and_camera_roadmap.md` — 駒・カメラの設計判断（旧プレースホルダー時代の記録。解決済み）
- `project_player_piece_walk_animation.md` — **駒モデル刷新・歩行アニメーション・経路追従移動の全経緯
  （2026-09-07）。今後駒の見た目・移動に触るなら必読。**
- `feedback_debug_settings_screen_pattern.md` — デバッグ設定画面への項目追加パターン

---

## 8. 特に踏みやすい罠（全文は `CLAUDE.md` 末尾）

**Blueprint編集を始める前に `CLAUDE.md` の gotcha 群に目を通すこと。** 特に危険なもの:

- `build_graph` の `variable_set` は `params` の `"value"` を**エラーも出さず無視する**。必ず `set_node_pin_value` で設定し readback で確認する。
- `build_graph` の `spawner_key` は `SPAWN ...` キーを受け付けない → `create_node_by_key` を使う（キーは日本語ローカライズ。必ず `discover_nodes` から取る）。
- 別クラスのメンバーへの Set は `create_node_by_key` の `SPAWN K2Node_VariableSet|Set <名前>` か `member_set`。`variable_set` は `class` 指定を無視する。
- クラス型・オブジェクト型のピン既定値は `get_node_details` に**表示されない**。設定失敗と誤判断しないこと。
- 同一オブジェクトから同じ `Delay` 入り Custom Event を複数回呼ぶと、後のDelayが前を潰す → 呼び出し元インスタンスごとに分ける。
- 手作業で「4人分を4回展開」した複雑な配線は、コンパイルが通るのに実行が不安定になることがある → `ForEachLoop` に書き直すと直る。
- 「全員が条件を満たしたか」は `ForEachLoopWithBreak` より**カウンタと配列長の比較**の方が確実。
- HorizontalBox / VerticalBox の子スロットは既定 `Automatic` で横並びが左に潰れる → `find_object` で `Slot` を掴んで `SlateChildSize(FILL)`。
- 入力にガードを足す前に**全Blueprintで同じキーのバインドを洗う**（実際に発火するのは所持Pawn側）。
- `InputService.inject_key` は Actor の InputKey に届かない（`handled_down:true` でも発火していない）。
- クリックハンドラは**自前の表示更新を先、ゲーム側の呼び出しを後**に書く（逆だと結果表示を上書きしてしまう）。
- `LogsToolset.GetLogEntries` は必ず `category:"LogBlueprint", pattern:"Error"` に絞る（広いと自分のPython出力を拾って大量にトークンを消費する）。
- PIEでの `Delay` は指定時間の約2倍かかる（原因未特定・実害は軽微）。
- `StopPIE` は非同期。同一コール内で `StartPIE` すると失敗する。
- PIE中・停止直後は `get_nodes_in_graph` などが `None` / 空を返すことがある → `scan_paths_synchronous(force_rescan=True)` して読み直す。
- `KismetMathLibrary::Add_FloatFloat` は存在しない（`Add_DoubleDouble` を使う）。関数名を1つ間違えると、それを参照する接続すべてが別々の失敗として報告される。
- `capture_image {"source":"editor"}` はレベルエディタが複数ペイン構成（`ViewportService.get_viewport_info().layout != "OnePane"`）だと**別ペインの古い画面を撮り続けることがある**。撮り直す前に一度 `set_viewport_layout("OnePane")` + `set_viewport_type("perspective")` + `set_realtime(True)`。
- Fabの「ダイス」的アセットは**目の配置が1〜6と対応している保証がない**（このプロジェクトの`Classic_dice`は実際に対応が壊れていた）。ゲームロジックに使う前に全6面を目視確認すること。
- **`delete_node` でexecチェーン途中のノードを消したら、その手前のノードの `then` を次のノードへ明示的に繋ぎ直す。** `disconnect_pin`で隣接ピンを掃除しただけでは自動的には繋がらない。コンパイルは通り、データ状態のチェックも通ってしまうため、実際にPIEで**視覚的に**（例: 1秒間隔で2回actorの回転値をサンプリングするなど）確認しないと見逃す。実際にサイコロの回転演出がまるごと死んでいたのに気づかなかった実績あり。
## 0.92 直近の作業（2026-09-27）: ポーズ画面（＋ボタン）と音量設定

- 新規 C++ `Source/doboroku_dev/DoborokuPauseMenu.*`（Widget Blueprint なし）。
  - `UDoborokuPauseMenu`（GameInstanceSubsystem）: 入力プロセッサを `EInputPreProcessorType::PreGame` で登録し、盤面の全プロセッサ（サイコロHUD・建設メニュー・クイズ）より先に動く。
  - 開く: プロコン＋（`Gamepad_Special_Right`、XInput の Start も同じ）／キーボード P／パッケージ版のみ Escape（エディタでは Escape が PIE 停止なので使わない）。誰のパッドでも開ける・操作できる。
  - 開ける条件: `Doboroku_Main` で、ゲームが始まっている（`ActiveTurnOrder` か `TurnOrderPlayers` が空でない）とき。タイトル・人数設定・ミニゲーム・結果画面では開かない。
  - 開いている間は `SetGamePaused(true)`（Delay・クイズタイマー・歩行・演出がすべて止まる）で、キー入力はすべてポーズ画面が消費する。
- 画面（`UDoborokuPauseMenuWidget`、ZOrder 1000）: 全画面を黒 55% で暗くし、中央のパネルに3ページ。
  - ポーズ: 「せってい」「タイトルへ もどる」。
  - せってい: 「ぜんたい／BGM／こうかおん」のスライダー（パッド左右で10%刻み、マウスでドラッグ可）＋「もどる」。
  - タイトルへ もどる？: 「はい／いいえ」（初期カーソルは いいえ）。はい → ポーズ解除 → GameInstance `bHasSavedGame=false` → `OpenLevel(Doboroku_Main)` でタイトル画面へ。
  - 操作: 上下で選択、A/Enter/Space で決定、B/BackSpace で1つ戻る、＋/P でどのページからでもゲームに戻る。マウスはホバーで選択が追従。
- 音量: `SaveGame` スロット `DoborokuSettings`（`Saved/SaveGames/`）に保存し、ワールドごとに適用。ぜんたい＝オーディオデバイスの `SetTransientPrimaryVolume`、BGM＝`SC_BGM`、こうかおん＝`SC_SE`＋`SC_UI`（サウンドミックスのクラス上書き）。
  - ミニゲームの BGM 2曲・`/Game/BGM/*` 3曲を `SC_BGM` に、ミニゲームの効果音4つを `SC_SE` に割り当てた（未設定だった）。雨音（マーケットのCue）は `UDoborokuAudioDirector` が `SoundClassOverride=SC_SE` を付ける。
  - `UDoborokuAudioDirector` の BGM を `bIsUISound=true` にした（ポーズ中も流れ続け、音量を聞きながら調整できる）。ほかの音はポーズ中は止まる（エンジン仕様）。
- `UDoborokuDiceTurnWidget`: ポーズ中はマウスを食べない。ポーズ中は CPU マス説明の自動クローズとパッドA中継を止める（ウィジェットはポーズ中も Tick するため）。
- PIE 検証: タイトルで＋が無反応 → ゲーム開始後に 2P のパッド＋で開いてポーズ → 下/A で確認画面 → B で戻る → 設定で左右キーで音量が変わる → 4P の＋で閉じてポーズ解除 → P で開いて「はい」でタイトル画面・新規状態に戻る、まで確認。ポーズ中に A を押してもサイコロは回らない。音量はテスト後 100 に戻して保存した。
- 追加（同日）: 設定画面を「おと／ゲーム／がめん」の3区分7行にした。
  - ゲーム: 「CPU ばいそく」（オン／オフ）と「CPU のはやさ」（1.5〜2.0倍、0.1刻み）。Tab パネルの「CPU 倍速」と同じ `UDoborokuCPUFastMode` を操作し、Tab パネル側のチェックボックス／スライダーも同期する（`SyncFromMode`）。セーブデータにも保存するので、起動をまたいで残る。
  - がめん: 「ウィンドウ／フルスクリーン」（ボーダーレス）と「がしつ」（ひくい／ふつう／たかい＝エンジンの Scalability 1/2/3。0 は Lumen が切れるので使わない）。`UGameUserSettings` に書いて保存する。**エディタではエディタ自体が変わってしまうので適用しない**（値の表示と切り替えだけ）。パッケージ版で要確認。
  - 選択肢の行はパッドの左右（または A）で切り替え、マウスは行の ◀ ▶ をクリック。
  - PIE でパッド操作で全行を変更 → Tab パネルのチェックも連動 → 元の値に戻して保存、まで確認。
- 修正（同日、ユーザー報告「設定画面で操作が正常に行えないことがある」）: マウスが乗っている項目を毎フレーム選択していたため、カーソル（ゲーム中も表示されている）がパネル上に止まっていると、パッド／キーで動かした選択が次のフレームでカーソル下へ戻っていた（上下が効かない、左右で別の行が変わる）。マウスが実際に動いたフレームだけホバーで選択するようにした。PIE でパッド操作を再確認。
- 未確認: 実機プロコンの＋、耳での音量確認、パッケージ版での Escape・画面モード・画質。

## 0.91 直近の作業（2026-09-27）: 【重大】盤面で 2P 以降が自分のコントローラーでサイコロを振れない

- 原因
  - 2P 以降のパッドは Slate のユーザー 1〜3 として登録されている（`DoborokuHidGamepad` の `EnsureMapped`）。同時回答のクイズが、誰の入力かを見分けるためにこれを使っている。
  - 盤面のローカルプレイヤーは 1P だけなので、ユーザー 1〜3 の入力はゲーム（`BP_BoardCamera` の SpaceBar / パッドA の確認チェーン）に届かず捨てられていた。
  - その結果、サイコロを振る・止める・移動確定・マス説明を閉じる・開始説明を閉じる、のすべてが 1P のパッドでしかできなかった。
- 修正（`UDoborokuDiceTurnWidget`。盤面の間ずっと表示されている HUD）
  - 入力プロセッサが、ユーザー 1 以上のパッドA を見たら `QueuePadConfirm` を呼び、次の Tick で `ReplayPadConfirm` がポーンの `InpActEvt_SpaceBar_*` を呼ぶ。1P のパッドA と全く同じ処理を通る。
  - 受け付けるのは、表示中の手番（`DisplayedTurnPlayer.PlayerNumber`）がユーザー番号＋1 のときと、ゲーム開始説明中だけ。
  - 建設/防災メニュー・クイズ・パッドメニューが表示中なら中継しない（それらがそのボタンを自分で処理するため）。
  - 実行時にも同じ手番かを再確認する。入力は消費しないので、クイズやメニューには従来どおり届く。
- テスト用: `UDoborokuDebugLibrary::SimulateUserKey(UserIndex, KeyName)`
  - Slate の実際の入力経路で、指定ユーザーとしてキーを押す。
  - ユーザーごとに入力デバイスを割り当てて登録する。`FKeyEvent` のユーザー番号コンストラクタはユーザー番号をそのままデバイス ID に使い、それが 1P に割り当たっていると 1P の入力になってしまう（最初の検証で誤って「2P のボタンで 1P が振れた」ように見えた）。
  - 手順は `Tools/Test/pad_roll_test.py`（`press(user)` / `state()`）。
- PIE 検証（4 人とも人間）
  - 2P のパッドで開始説明を閉じられた。
  - 1P の手番では 2P〜4P のパッドは何も起こさなかった。1P のパッドで振る→止める→移動確定→マス説明を閉じる、ができた。
  - 2P の手番では 4P のパッドは何も起こさなかった。2P のパッドで振る→止める→移動確定→マス説明を閉じる、ができ、2P の駒が進んだ。
  - クイズの回答はこの変更の経路外で、再検証していない（タイムアウトに間に合わなかった）。

## 0.90 直近の作業（2026-09-27）: 道路舗装の演出でローラーがバックする／舗装後の車道の種類をそろえる

- マス6脇の行き止まりの土の路肩（`Town_DirtShoulder_Paving`）を削除し、`Paved_Town_DirtShoulder_Paving` を最初から舗装済み（常に表示）にした。
  - `BuiltSwitch_RoadPaving` の両リストから外し、`RollerPathCount` は 13 → 12。
  - 行き止まりの枝が無くなったので、ローラーは後退しない。
- `Paved_Route_Gap` と `Paved_Route_CarDirt_06` を、車線付きの `SM_road_009` から平らなアスファルトの単位メッシュ（`SM_Strip_RouteGapPaved` / `SM_Strip_CarDirt06Paved`）に替えた。
  - つながる `Strip_CarRoad_2_6` と舗装済みの路肩に種類をそろえるため。
  - `Tools/TerrainGen/paving_unify.py`（`apply` / `undo`、バックアップは `paving_unify_backup.json`）。
- C++ `ADoborokuBuiltSwitch::BuildRollerPath` / `RollerPointRaw`: 重なった部品のつなぎ目で、ローラーが一瞬後ろへ跳ねていた。
  - 次の部品には、前の部品の終点を投影した位置から入る。
  - 横方向のずれは 1500 かけて消す（`FRollerTile.Enter` / `Span` / `EnterOffset`）。
  - ビルドは成功。
- PIE 検証: `Tools/Test/paving_roller_test.py` で2回実施し、逆走・横滑りのフレームは 0。舗装後の見た目も確認した。

## 0.90 直近の作業（2026-09-27 夜）: 下水道管【24】仕様書 07 の実装、【23】Niagara の調査

確認はコンパイル（`WBP_PipeCleanerCommonHUD` は `BS_UP_TO_DATE`）と、スクリーンショット2枚だけ。画像は `Saved/MinigameUI_Screens/0927_b5/`。盤面側（/Game/Doboroku/）と C++ は変えていない。

### 【24】「のこり N こ」と「下水がくるぞ！」（`WBP_PipeCleanerCommonHUD`）
- 取り込み：`2_Import/Import_MinigameUITextures_v3.py` だけを実行した（v1・v2 は実行していない）。
  - `/Game/UI/Minigame/T_Pipe_DirtRemain`（678×240）と `T_Pipe_SewageWarning`（1422×616）。大きさは registry と一致した。
- 置いたもの（1920×1080 での値）
  - `Img_DirtRemain`：上中央アンカー、x790 y152、339×120、`T_Pipe_DirtRemain`
  - `SB_DirtRemain`：ScaleBox（ScaleToFit・DownOnly＝大きすぎるときだけ縮める）、x953 y182、76×55
    - 中に `Txt_DirtRemain` を置いた。フォント・色・中央ぞろえ・影は `Txt_TimeRemain` からコピーした。ScaleBox の中では上ぞろえにして、残り時間の数字と同じ高さに出るようにした。
  - `Img_SewageWarning`：アンカー (0.5, 0.5)・Alignment (0.5, 0.5)・位置 (0, 0)、711×308、`T_Pipe_SewageWarning`。最初の不透明度は 0。
  - 古い `Txt_Dirt`（「よごれ N こ」）と `Txt_WaveWarn`（「なみがくるぞ！」）は Collapsed にした。Tick の中の古い処理は残したが、画面には出ない。
- Tick の最後（`Txt_WaveWarn` の不透明度を設定した後）に次を足した。
  - `WavePhase == 1` になった瞬間と、1 でなくなった瞬間（`UpdateWave` が 2＝波が動き出す、にしたとき）のゲーム時間を、`WarnShowT` と `WarnHideT` に記録する。どちらも既定値は −100。
  - 前のフレームの状態は `bWarnPrev` に持つ。
  - 出ている間の大きさ：0〜0.2 秒で 0 → 1.1、0.2〜0.3 秒で 1.1 → 1.0（MapRangeClamped）。不透明度は 1。
  - 消すとき：大きさは 1 のまま、0.3 秒で不透明度 1 → 0。
  - 残りのよごれの数（`RemainingDirtCount`）を数字だけで `Txt_DirtRemain` に入れる。
- 確認
  - 人間4人の下水道管で、開始直後の「のこり 117 こ」（3けた）：`24_pipe_dirt_remain_117_4p.png`。3けたでも白い枠に収まり、縮めずに出ている。
  - `WavePhase` を 1 にして強制表示した「下水がくるぞ！」：`24_pipe_sewage_warning_4p.png`
  - 消える動き：`WavePhase` を 0 に戻したあと、画像の不透明度が 1.0 → 0.0 になったことを、ウィジェットの値を読んで確かめた。
  - 出るときの弾む動き（0 → 1.1 → 1.0）は確かめられなかった。2回目に `WavePhase` を 1 にしたとき、同じフレームで `UpdateWave` が 2 に進めてしまい、ウィジェットが 1 を見なかったため。

### 【23】Niagara で波のエフェクトを作れるかの調査（調べただけ。作っていない）
- **(a) プラグイン**
  - `.uproject` には書かれていないが、エンジンの既定で有効。Water プラグインも Niagara を使っている。
  - エディタで有効なもの：`Niagara`、`NiagaraSimCaching`、`NiagaraInsights`、`NiagaraPreviewContent`、`ChaosNiagara`。
- **(b) プロジェクトの中の Niagara システム**（`/Game` に 15 個。盤面側 `/Game/Doboroku/` には1つも無い）
  - 水に使えそうなもの
    - `/Game/_SplineVFX/NS/NS_Spline_WaterSplash`（水しぶき）
      - スプラインに沿って出すパック用のもので、`BP_SplineVFX_WaterSplash` のタイムラインが `Progress` を 0 → 1 にして初めて出る（CLAUDE.md の既知の注意）。
  - 煙・土ぼこり（濁流の飛沫の代わりに使える可能性はある）
    - `/Game/Downwash_Dust_FX/Niagara/NS_Downwash_Dust`、`NS_Ground_Dust`、`NS_Thruster_SmokeTrail`
  - そのほか（水には向かない）
    - `NS_Spline_ElectricLightning`・`EnergyLoop`・`Fire`・`Frost`・`Holy`・`Magic`・`MiasmaBoil`・`ParticleFollow`・`Wind`
    - `/Game/BluBlu/FreeLowpolyPack/FX/NS_Fire`・`NS_Firefly`
  - 雨に使えるものは無い（盤面の豪雨も、Niagara ではなくメッシュとマテリアルで作っている）。
  - エンジン・Water プラグインのテンプレート
    - システム：`/Niagara/DefaultAssets/Templates/Systems/` の FountainLightweight・DirectionalBurst(Lightweight)・RadialBurst・SimpleExplosion・MinimalLightweight など、`/Water/Effects/Niagara/Shoreline/NiagaraShore_System`（岸の波しぶき）
    - エミッター：`/Niagara/DefaultAssets/Templates/Emitters/` の Fountain・DirectionalBurst・OmnidirectionalBurst・SimpleSpriteBurst・UpwardMeshBurst・BlowingParticles など 42 個、`/Water/Effects/Niagara/Shoreline/NiagaraShore`
- **(c) 今の道具でできること**（関数があるかを調べただけ。実際には試していない）

  | すること | できるか | 手段 |
  |---|---|---|
  | テンプレートから新しいシステムを作る | できない | `NiagaraSystemFactoryNew` を Python から使えるが、テンプレートやエミッターを指定する設定が出ていない（空のシステムしか作れない）。VibeUE の `NiagaraService` の説明では、システム作成・エミッター追加・コンパイルは Epic の `NiagaraToolsets.NiagaraToolset_System` の役目だが、この環境には登録されていない（`vibeue.list_toolset_names()` に無い）。 |
  | 値（出す数・速さ・色・大きさ・寿命）を変える | 条件つきでできる | `NiagaraService.list_rapid_iteration_params` / `set_rapid_iteration_param(_by_stage)`：モジュールの入力が定数（rapid iteration parameter）になっているものだけ。`NiagaraEmitterService.set_color_tint` / `shift_color_hue` / `set_color_curve_keys`：色。システムの User パラメータなら、実行中に `NiagaraComponent.set_variable_float` / `linear_color` / `vec3` などで変えられる。Lightweight（stateless）のテンプレートは、以前このやり方で値が一覧に出なかった（CLAUDE.md の既知の注意）。 |
  | システムをコピーしてミニゲームのフォルダに置く | できる | `EditorAssetLibrary.duplicate_asset`（アセットの種類を問わない一般の複製）。盤面側や他のパックのものも、コピー元として見るだけで使える。 |
  | Blueprint から決まった位置・向きに出して動かす | できる | `build_graph` で `NiagaraFunctionLibrary.SpawnSystemAtLocation` / `SpawnSystemAttached` を呼ぶ。または `BlueprintService.add_component` で `NiagaraComponent` を付けて Asset を設定し、`Activate` / `Deactivate`、`SetWorldLocation` / `SetRelativeLocation`、`SetVariable*` を呼ぶ。 |

  - `NiagaraScratchPadService` は、既存のシステムの中にある自作モジュールのグラフ（Custom HLSL など）を編集するためのもので、システムを作ったり、エミッターを足したりはできない。
- **(d) 今の「水の盛り上がり」（`BP_PipeWave`：`Hump` と `Trail` の2枚のメッシュ ＋ `M_PipeWave`。`WavePhase` と `WaveTimer` で位置を動かし、表示を切り替える）を作り変える案**
  - **案1：人が手でシステムを1つ作り、あとを自動にする（おすすめ）**
    - 人が作るもの：`/Game/MiniGames/PipeCleaner/FX/NS_PipeWaveSplash`
      - Niagara エディタで Fountain と DirectionalBurst のエミッター（ステートフル）から作る。目安 10〜20 分。
      - 波の前に沿って横長の箱からしぶきを上と前へ飛ばす。泡のスプライトを少し残す。
      - 幅・出す数・色は User パラメータ（例 `User.Width`、`User.SpawnRate`、`User.Color`）として外に出しておく。
      - 見た目の判断（大きさ・明るさ・この場所の露出）も人がする。
    - 自動でできること
      - `BP_PipeWave` に `NiagaraComponent` を付け、アセットを設定し、`Hump` の前側に置く。
      - `WavePhase == 2` の間だけ Activate し、それ以外は Deactivate する。
      - 管の幅に合わせて `SetVariableFloat(User.Width)` を設定する。
      - rapid iteration parameter と User パラメータを、Python から調整する。
      - `Hump`（盛り上がり）は残すか、薄くして重ねる。
    - コピー元は、エンジンの `/Niagara/DefaultAssets/Templates/Emitters/Fountain`・`DirectionalBurst`。見た目の参考に `/Water/Effects/Niagara/Shoreline/NiagaraShore_System`。
  - **案2：今あるシステムをコピーして使う（人の作業が少ない代わりに、見た目の保証が弱い）**
    - 自動でできること
      - `NS_Spline_WaterSplash`（水しぶき）または `NiagaraShore_System` を `duplicate_asset` でミニゲームのフォルダへコピーする。
      - `BP_PipeWave` に `NiagaraComponent` で付けて、位置・オン／オフを制御する。
      - 定数と色を `NiagaraService` / `NiagaraEmitterService` で変える。
    - 人が手ですること
      - `NS_Spline_WaterSplash` はスプラインと `Progress` を前提にしているので、スプライン無しで出るように Niagara エディタでエミッターの設定を直す必要がありそう。
      - `NiagaraShore_System` は岸の形に合わせる作りなので、横長の波の前に合うかは見てみないと分からない。
      - どちらも、このプロジェクトでは粒が暗く小さく見えやすい（CLAUDE.md の既知の注意：露出・粒の大きさ・初回のコンパイル待ち）。そのため、明るさと大きさの調整は人が画面を見て行う必要がある。

### 変えたアセット
- 取り込み：`/Game/UI/Minigame/T_Pipe_DirtRemain`、`/Game/UI/Minigame/T_Pipe_SewageWarning`
- `/Game/MiniGames/PipeCleaner/UI/WBP_PipeCleanerCommonHUD`
  - 部品：`Img_DirtRemain`、`SB_DirtRemain`、`Txt_DirtRemain`、`Img_SewageWarning`
  - 変数：`bWarnPrev`、`WarnShowT`、`WarnHideT`
  - Tick に処理を追加。`Txt_Dirt` と `Txt_WaveWarn` は Collapsed

### 未確認
1. 「下水がくるぞ！」が出るときの弾む動き（0 → 1.1 → 1.0、0.3 秒）。消える動きは値で確かめた。
2. 実際のゲームの流れで、波の3秒前に出て、波が動き出す瞬間に消えること（今回は `WavePhase` を手で書き換えた）。
3. 「のこり N こ」が、よごれを取ったときに減ること、波で置き直す間に数が変わらないこと（走らせていない）。
4. 人間1〜3人のときの「のこり N こ」と「下水がくるぞ！」の位置（撮ったのは人間4人だけ）。
5. 【23】(c) で「できる」とした手段は、関数があることを確かめただけで、実際には試していない。

## 0.89 直近の作業（2026-09-27 夜）: 依頼【20】ほかのプレイヤーが選んだ重機も選べるようにする

確認はコンパイル（`BP_GS_Race`・`WBP_Draft` とも `BS_UP_TO_DATE`）と、スクリーンショット1枚だけ。画像は `Saved/MinigameUI_Screens/0927_b4/`。盤面側（/Game/Doboroku/）と C++ は変えていない。**§0.86 の【1】(b)（取られた重機を選べない・暗くする）と §0.87 の【13】（名前プレートを揺らす）は取り消した。**

### (a) 選び方（`BP_GS_Race`）
- `ConfirmPick` から「その重機がまだ取られていないか」の分岐（`TakenByPlayer[CursorIndex] == -1`）と、その else 側の `Set RejectMachine`・`Set RejectTime` を削除した。
  - 今の流れは「ドラフト中か → 自分の番か → `ApplyPick`」だけ。
  - 変数 `RejectMachine`・`RejectTime` も削除した（ほかに参照は無い）。
- `ApplyPick` は元のまま。`PickOfPlayer[プレイヤー] = 重機` と `TakenByPlayer[重機] = プレイヤー` を書く。
  - 同じ重機を何人かが選ぶと、`TakenByPlayer` には最後に選んだ人が入る。
  - 「−1＝空いている」という意味は保たれるので、CPU と時間切れの自動選択（`BestFreeMachine`）は元のまま、空いている重機から選ぶ。
- レースで重機を出す処理（`BP_GM_RaceTest.SpawnVehicleForPlayer`）は `PickOfPlayer` を読んでいるので、同じ重機が何台あっても変更は要らない。

### (b) 見た目（`WBP_Draft.UpdateMachine`）
- 名前プレートを暗くする処理（`Select Color` → `Set Color and Opacity`）を削除した。
- 名前プレートを揺らす処理（`Set Render Translation` と、その計算のノード14個）を削除した。

### (c) 「取った人」の札を全員分出す
- 1台につき4枚：`Img_DraftTaken<i>`（元の1枚）と、新しく追加した `Img_DraftTaken<i>_1`〜`_3`。作成・配置は `Tools/UI/draft_ui.py` の `taken_slots(w, h)`。
- 並べ方
  - 2列×2段。選んだ順に、上段の左 → 上段の右 → 下段の左 → 下段の右。
  - 列の間 8px、段の間 4px。2列の横の中心は重機の中心（258 / 752 / 1202 / 1667）。上段の上端は y=416。
- **札の大きさを 146×56 から 91×35 に小さくした**（同じ縦横比。下段の下端は y=490）。
  - 146×56 のままだと下段の下端が y=532 になる。重機の上端は、ダンプトラックの荷台が約 y=494、ロードローラーの運転席の屋根が約 y=495 なので、約40px 重なった（ホイールローダーとブルドーザーは約 y=532 で、ほぼ接する）。
  - 重機の上端は、レースのカメラの画面に y=470〜520 の線を引いて読んだ。そこから 4px あけて y=490 以内に収まる最大の大きさにした。
  - 146×56 のときの画像：`20_draft_4p_size146x56_overlap.png`。右上に数字などが写っているのは、テストのためにドラフトを途中から始め直した影響。
- `UpdateMachine` の処理
  - 引数に `Taken1`〜`Taken3`（Image）を追加し、4つの呼び出し（EventGraph）にそれぞれの画像をつないだ。
  - 最初に4枚とも不透明度 0 にし、`TakenSlotCount`（新しいメンバ変数）を 0 にする。
  - `GS.PickOrder` を ForEach で回す。そのプレイヤーの `PickOfPlayer` がこの重機なら、`TakenSlotCount` 番目の札に `NameTextures[プレイヤー]` を貼って不透明度 1 にし、`TakenSlotCount` を 1 増やす。
  - 何番目の札かは、Branch を3段つないで選ぶ（0 / 1 / 2 / それ以外）。
  - `PickOrder` はピックの順番なので、札も選んだ順に並ぶ。
- 確認画像：`20_draft_4p_same_machine.png`
  - 人間4人。3人は `ConfirmPick` で、すでに取られたダンプトラックを選んだ。4人目は `PickOfPlayer` を直接書いた（4人目の決定でドラフトが終わり、画面が閉じるため）。
  - ピック順 1P → 4P → 2P → 3P のとおりに並んだ。
  - 名前プレートは暗くなっていない。
  - 下段と荷台のあいだにすき間がある。

### 変えたアセット
- `/Game/Blueprints/BP_GS_Race`（`ConfirmPick`、変数 `RejectMachine`・`RejectTime` を削除）
- `/Game/UI/WBP_Draft`（`UpdateMachine`、`Img_DraftTaken<i>_1`〜`_3` を追加、`Img_DraftTaken<i>` の位置と大きさ、変数 `TakenSlotCount`）
- `Tools/UI/draft_ui.py`（`taken_slots` を追加）

### 未確認
1. 実際のキーボード・パッドの決定ボタンで、取られた重機を選んで確定する流れ（今回は `ConfirmPick` を直接呼んだ）。
2. 同じ重機を何人かが選んだまま始まったレースで、その重機が人数分出て、正しく走ること。
3. 人間の決定と CPU・時間切れの自動選択が混ざったときの札の並び。
4. 旧テキスト表示用の関数 `WBP_Draft.RefreshSlot` は、まだ `TakenByPlayer` を読んでいる。表示（`MainBox`）は Collapsed なので見た目には出ないが、中身は確かめていない。
5. 16:9 以外の画面の比率での、札と重機の位置関係。

## 0.88 直近の作業（2026-09-27 夕方）: 依頼【15】〜【17】（S字の天井・雪の障害物・テスト素材の削除）

確認は、変えた Blueprint のコンパイル（`BS_UP_TO_DATE`）と、下のスクリーンショットだけ。画像は `Saved/MinigameUI_Screens/0927_b3/`。盤面側（/Game/Doboroku/）と C++ は変えていない。

### 【15】S字の天井を灰色にした
- **§0.87 の「S字の天井は直線と同じ見た目で、空が映り込んでいるだけ」という結論は誤りだった。** エディタのビューポートでは直線もS字も同じ暗い紺色に見えたので、そう判断した。PIE では見え方が違った。
- 修正前の見え方（人間1人、スタート直後のレースのカメラ。重機を各コースのスタート位置 (200, 中心−900) に移して撮った）
  - 砂利：天井がほぼ黒い（`15_before_gravel.png`）
  - 泥：天井がほぼ黒い（`15_before_mud.png`）
  - 雪：天井は灰色（`15_before_snow.png`）
- 原因は2つ。
  1. **マテリアルが使われていなかった。** S字の天井は、`BP_RaceCourse` が Nanite のメッシュ `SM_RaceArch_1000` を並べたスプラインメッシュで、`MI_Wall` を使っていた。その親 `/Engine/BasicShapes/BasicShapeMaterial` は「スプラインメッシュで使用」が無効なので、エンジンの既定のマテリアル（暗い市松模様）で描かれていた。
     - PIE で、つやを消した MI（Roughness 1.0）や自発光を強めたものに差し替えても、見た目がまったく変わらなかったことで分かった。
     - 同じ `MI_Wall` でも、壁（Nanite ではない `Cube` のスプラインメッシュ）は正しく描かれていた。
  2. **マテリアルを直しても暗い。** 直線の天井（静的メッシュ `Arch_*`）には明るい床からの照り返しが当たっているが、S字の天井には当たらない。
- したこと
  - `/Game/Materials/M_RaceCeilingMatte`（新規）
    - Base Color = `Color`、Specular 0、Roughness 1、Emissive = `Color × EmissiveBoost`
    - 「スプラインメッシュで使用」と「Nanite で使用」を有効にした
  - `/Game/Materials/MI_Wall_SCeiling`（新規、上の子）：`Color` (0.33, 0.33, 0.31)＝`MI_Wall` と同じ色、`EmissiveBoost` 0.25
    - 0.25 は、PIE で 0 / 0.25 / 0.4 / 1 / 3 を比べて決めた。天井の4点の明るさ（sRGB）は 166 / 156 / 153 / 184 で、雪の天井の 160 / 142 / 149 / 183 とほぼ同じ。
  - `BP_RaceCourse` の UserConstructionScript で、天井の `BuildAlong`（ノード `E4004379…`、Scale 1,1、CenterLine）の Material を `MI_Wall_SCeiling` にした。
    - このブループリントのメッシュは泥と砂利のコースだけが作るので、変わるのはこの2コースの天井（各50個）だけ。
    - 直線のコースの天井（`Arch_*` と両端のふた）と、S字の両端のふた（`ArchStartCap/EndCap_Mud/Gravel`）は `MI_Wall` のまま。
- 修正後（同じ位置から）：`15_after_gravel.png`、`15_after_mud.png`。どちらも灰色になった。

### 【16】雪の障害物を 2.0 倍にした
- `Tools/Race/obstacle_scale_snow_v3.py` で計算し、`Saved/race_course/obstacle_scale_snow_v3.json` に書き出した。それを `Lvl_RaceTest` に反映して保存した。
- 計算のしかた
  - 大きさは元の大きさ（`obstacles_0927.json`）の k 倍。横方向にだけ動かし、道に沿った位置・向き・各列の左右の順番は変えない。
  - 壁とのすき間が 804 未満になるものは、壁につける。
  - 隣どうしのすき間が 804 未満なら、両方を半分ずつ外へ動かす（壁につけたものは動かさず、相手が全部動く）。余裕として 806 にした。
- **倍率は 2.0**（アスファルトと同じ。以前は 1.12）。
- 動かした量（横方向。障害物と、その AvoidHint は同じだけ動かした）

  | 障害物 | 道に沿った位置 x | 中心からの横位置（前→後） | 移動量 | AvoidHint |
  |---|---|---|---|---|
  | `Obstacle_Snow_00` | 3000 | −600 → −733.5 | −133.5 | `AvoidHint_Snow_1` |
  | `Obstacle_Snow_01` | 3000 | +600 → +733.5 | +133.5 | `AvoidHint_Snow_2` |
  | `Obstacle_Snow_02` | 5200 | −600 | 0 | `AvoidHint_Snow_3`（動かしていない） |
  | `Obstacle_Snow_03` | 5800 | +2184.5 → +2015.2（右の壁につけたまま） | −169.3 | `AvoidHint_Snow_7` |
  | `Obstacle_Snow_04` | 7400 | +600 | 0 | `AvoidHint_Snow_4`（動かしていない） |
  | `Obstacle_Snow_05` | 7800 | −2177.5 → −2002.6（左の壁につけたまま） | +174.8 | `AvoidHint_Snow_8` |
  | `Obstacle_Snow_06` | 9600 | −600 → −753.6 | −153.6 | `AvoidHint_Snow_5` |
  | `Obstacle_Snow_07` | 9600 | +600 → +753.6 | +153.6 | `AvoidHint_Snow_6` |

  - 壁につけた2つが壁から離れる向きに動いているのは、大きくなった分だけ中心を内側へ寄せて、壁についたままにするため。
- 列ごとのすき間（左の壁から順）
  - [1388.0, 806.0, 1283.9]、[1475.0, 1905.4, 0]、[0, 1796.5, 1391.2]、[1261.2, 806.0, 1330.5]
  - レベルに置いたあとの当たり判定の箱から計算し直した値。
  - 2.0 倍では x 5200 と 5800、x 7400 と 7800 がそれぞれ同じ列になるので、列は4つ。
- 動く雪だるま（`BP_MovingObstacle_Snowman`）は、前回と同じく大きさも位置も変えていない。

### 【17】片付け
- `/Game/Materials/Test/MI_Wall_TwoSidedTest` を削除した。
  - 削除の前に、アセットレジストリで参照しているパッケージが無いことを確かめた。
  - 以前、泥の天井に一時的に貼っていたが、マップを読み直したときと `BP_RaceCourse` を再コンパイルしたときに天井が作り直されたので、残っていなかった。
- 空になった `/Game/Materials/Test` フォルダは残した。

### 変えたアセット
- 新規：`/Game/Materials/M_RaceCeilingMatte`、`/Game/Materials/MI_Wall_SCeiling`
- `/Game/Blueprints/BP_RaceCourse`（天井の Material ピン）
- `/Game/Maps/Lvl_RaceTest`（`Obstacle_Snow_00`〜`07` の大きさと位置、`AvoidHint_Snow_1/2/5/6/7/8` の位置）
- 削除：`/Game/Materials/Test/MI_Wall_TwoSidedTest`
- `Tools/Race/obstacle_scale_snow_v3.py`（新規）

### 【18】S字のコースの壁と床のマテリアル（追加の依頼）
- `BP_RaceCourse` が作るメッシュは4種類。天井以外の3種類も、元のマテリアルがスプラインメッシュ用に設定されていなかった。

  | 部品 | メッシュ | 元の MI | 元の親マテリアル | スプラインメッシュで使用 |
  |---|---|---|---|---|
  | 床 | `Cube` | `MI_Mud` / `MI_Gravel`（コースの `RoadMaterial`） | `/Game/Materials/M_Surface` | 無効 |
  | 左右の壁 | `Cube` | `MI_Wall` | `/Engine/BasicShapes/BasicShapeMaterial` | 無効 |
  | 天井 | `SM_RaceArch_1000` | `MI_Wall_SCeiling`（【15】で作ったもの） | `M_RaceCeilingMatte` | 有効 |

  - つなぎ目用のメッシュは無かった。
  - 床と壁は Nanite ではない `Cube` なので、PIE では描かれていた（直す前の画像で色が出ている）。ただし、スプラインメッシュ用の設定が無いマテリアルは、描かれる保証がない。そのため、天井と同じやり方で直した。
- したこと（元のマテリアルとエンジン標準のマテリアルは変えていない）
  - 複製して「スプラインメッシュで使用」を有効にした：`/Game/Materials/M_BasicShape_Spline`（エンジン標準の `BasicShapeMaterial` の複製）、`/Game/Materials/M_Surface_Spline`（`M_Surface` の複製）
  - 複製して親だけ付け替えた：`MI_Wall_Spline`（親 `M_BasicShape_Spline`）、`MI_Mud_Spline`・`MI_Gravel_Spline`（親 `M_Surface_Spline`）
    - パラメータ（色・Roughness・ノイズ）は元の MI と同じ値。読み戻して確かめた。
  - `BP_RaceCourse`：壁の `BuildAlong` 2つ（ノード `CE04CCFE…`・`F3D41DC0…`）の Material を `MI_Wall_Spline` にした。コンパイルは `BS_UP_TO_DATE`。
  - `Lvl_RaceTest`：`RaceCourse_Mud.RoadMaterial` を `MI_Mud_Spline`、`RaceCourse_Gravel.RoadMaterial` を `MI_Gravel_Spline` にした。レベルは保存済み。
- 確認
  - 作り直された部品のマテリアル：泥・砂利とも、床50個 = `MI_*_Spline`、壁100個 = `MI_Wall_Spline`、天井50個 = `MI_Wall_SCeiling`。
  - スプラインの点の数（各51）は変わっていない。
  - 見た目は、直す前と後で同じ色。
    - 直す前：`18_before_gravel.png`、`18_before_mud.png`
    - 直した後：`18_after_gravel.png`、`18_after_mud.png`
- 直線のコース（アスファルト・雪）は `BP_RaceCourse` がメッシュを作らないので、影響しない。

### 【19】動く雪だるまと雪の障害物（寸法での確認）
- `BP_MovingObstacle_Snowman` の動き方
  - 置いた位置の Y（`CenterY`）を中心に、`CurrentOffset` を ±`OscillationRange` のあいだで往復させ、Y だけを動かす。
  - 速さは `MoveSpeed` 200。
  - `OscillationRange` は既定値の 1200 で、2体とも同じ。
- 当たり判定は `CollisionBox` で、半分の大きさが x 101・y 61（道に沿って ±101、横に ±61）。
- 寸法での計算

  | 雪だるま | 置いた位置 | 道に沿った範囲 x | 横に動く範囲（中心から） |
  |---|---|---|---|
  | `Snowman_00` | (4300, 7000) | 4199〜4401 | −1261〜+1261 |
  | `Snowman_01` | (8600, 7000) | 8499〜8701 | −1261〜+1261 |

  - 2.0 倍にした障害物の列は、道に沿って x 2691〜3395・4851〜6197・6991〜8205・9231〜9968 にある。
  - 雪だるまと、道に沿って重なる列は無い。いちばん近い列とのすき間は、`Snowman_00` が 450（x 4851 の列まで）、`Snowman_01` が 294（x 8205 の列まで）と 530（x 9231 の列まで）。
  - 横にどこまで動いても、障害物の当たり判定とは重ならない。壁（±2400）にも届かない。
  - **`OscillationRange` は変えていない。**
- 雪のコースのスクリーンショット（人間1人、スタート直後のレースのカメラ）：`19_snow.png`

### 未確認
1. S字の天井の、スタート直後以外の場所（S字の曲がりの途中・ゴール付近）と、人間2〜4人の分割画面での見え方。
   - 【18】の床・壁も、スタート直後以外の場所の見え方は確かめていない。
2. パッケージしたゲームでの、S字のコースの床・壁・天井の見え方。
3. 雪の障害物を大きくして動かしたあとの、CPU の走り方と当たり判定（走らせていない）。
4. 雪だるまと障害物の間の、道に沿ったすき間（294〜530）を重機が通るときの動き（走らせていない）。重なりは寸法で確かめた（【19】）。
5. 雪だるまが見える向き・位置での見た目（`19_snow.png` では奥の障害物に隠れて一部しか写っていない）。

## 0.87 直近の作業（2026-09-27 午後）: 追加の依頼【11】〜【13】（名前と順位の画像・朝の確認への回答・取られた重機の名札を揺らす）

確認はコンパイル（すべて `BS_UP_TO_DATE`）と、変えた画面ごとのスクリーンショット1枚だけ。画像は `Saved/MinigameUI_Screens/0927_b2/`。盤面側（/Game/Doboroku/）と C++ は変えていない。

### 【11】仕様書 06（名前と順位の画像）
- 取り込み：`2_Import/Import_MinigameUITextures_v2.py` だけを実行した（古い `Import_MinigameUITextures.py` は実行していない）。`/Game/UI/Minigame/` に9枚。
  - `T_Result_Name_1P`〜`4P`（468×180）
  - `T_Result_Name_CPU`（296×112）
  - `T_Race_GoalRank_1`〜`4`（616×360）
  - 大きさは取り込み後に読み戻して確認した。
- **1. 結果画面のプレイヤー名と CPU マーク**（`WBP_RaceResult`・`WBP_PipeCleanerResult`）
  - 元の名前の表示 `Ov_Player0`〜`3` は Collapsed にした。
  - 各行に `Img_Name0`〜`3`（x 600〜834、行の中心 ±45）と `Img_CPU0`〜`3`（x 846〜994、行の中心 ±28、最初は不透明度 0）を置いた。
  - 行の中心の Y
    - レース：366 / 538 / 713 / 892
    - 下水道管：344.0 / 505.6 / 670.1 / 838.3（背景を縦 0.94 倍にした分を合わせた値）
  - 関数 `UpdateNameRow(Row, NameImg, CpuImg)` を Tick の最初で4回呼ぶ。
    - その行の順位のプレイヤー p を `FinalRanks` から探し、`NameTextures[p]` を貼る。
    - p が人間の人数以上なら CPU マークを出す。
    - 人間の人数は、レースは `NumHumanPlayers`、下水道管は `HumanPlayerCount`。
    - `FinalRanks` の数え方は、レースは 0 始まり、下水道管は 1 始まり。
  - 画像：`11-1_race_result_names_1p.png`、`11-1_pipe_result_names_1p.png`（どちらも人間1人）
- **2. ゴールしたときの順位**（`WBP_GoalCelebration`）
  - `Text_Rank` は Collapsed にした。
  - `SB_Rank`（ScaleBox、ScaleToFit・Both）と、その子の `Img_Rank`（308×180）を置いた。
  - `ShowGoalCelebration` の最初で `RankTextures[Clamp(Rank-1, 0, 3)]` を貼る（変数 `RankTextures` = `T_Race_GoalRank_1`〜`4`）。
  - **範囲を変えた：アンカーの最大 Y を 0.42 → 0.38 にした。** 最小 (0.35, 0.25)、最大 (0.65, 0.38)。
    - ゴールの表示（`Image_Logo`）の「GOAL!」の文字の上端が、区画の高さの約 0.395 にあった（4人の分割画面で実測）。
    - そこから 8px 上（区画の高さ 540px で約 0.015）なので 0.38。
    - 表示の後ろの放射状の光は、区画の約 0.20 から描かれるので、指定の範囲全体と重なる。そのため、光ではなく「GOAL!」の文字の上端を基準にした。
    - 最初はテクスチャの不透明な部分の上端から計算して 0.355 にしたが、画面では小さすぎたので、画面での実測に合わせて直した。
  - 出し方・消し方のアニメーションは、`Text_Rank` 単独ではなくウィジェット全体（`RootCanvas`）にかかっていた。そのため `SB_Rank` も同じように出て消え、付け替えは必要なかった。
  - 結果画面が出ている間の隠す処理（前回の【8】）は、ウィジェットごと Collapsed にするので、`SB_Rank` にも効く。
  - 画像：`11-2_goal_rank_4p.png`（人間4人）
    - 撮影のため、ゴールしていない状態で `ShowGoalCelebration` を直接呼び、表示を強制した。
- **3. 重機選択画面の「取った人」**（`WBP_Draft`）
  - `Txt_DraftTaken0`〜`3` は Collapsed にした。
  - `Img_DraftTaken0`〜`3`（146×56、上端 y416、各重機の中心 X 258 / 752 / 1202 / 1667 に中央揃え）を置いた。
  - `UpdateMachine` の最後で、次の2つを行う。
    - `NameTextures[max(取った人, 0)]` を貼る。
    - 取った人がいれば不透明度 1、いなければ 0 にする。
  - 画像：`11-3_draft_taken_4p.png`（人間4人。4P・1P・3P が取った状態）

### 【12】朝に確認への回答
- (17)（泥のロードローラーを「ふつう」）と (19)（結果画面の縦 0.94 倍）は、前回の変更のまま。
- **(18) 直線コースの障害物**（`Tools/Race/obstacle_scale_v2.py` → `Saved/race_course/obstacle_scale_v2.json`、`Lvl_RaceTest` に反映して保存）
  - 決め方
    - 元の大きさ（`obstacles_0927.json`）で壁とのすき間が 804 未満のものを、壁につけた（すき間 0）。
    - そのうえで、どの列でも、すき間が 0 か 804 以上になる最大の倍率 k（2 まで）を求めた。列は、道に沿って重なる障害物をひとまとめにしたもの。
    - 当たり判定の箱の相対位置も計算に入れた。
    - 大きさは、元の大きさ × k で設定した。
  - アスファルト：**k = 1.76 → 2.0**
    - `Crack_5800_900` を +428.8 動かした（中心からの横位置 2228.8）。対応する `AvoidHint_Asphalt_5800_900` も 2228.8 に合わせた。
    - `Crack_7800_-900` を −428.8 動かした（−2228.8）。`AvoidHint_Asphalt_7800_-900` も合わせた。
  - 雪：**k = 1.12（変わらず）**
    - x 3000 と x 9600 の列の障害物どうしのすき間（829.8・807.4）で、これ以上大きくできない。
    - `Obstacle_Snow_03` を +384.5 動かした（2184.5）。`AvoidHint_Snow_7` も合わせた。
    - `Obstacle_Snow_05` を −377.5 動かした（−2177.5）。`AvoidHint_Snow_8` も合わせた。
  - 列ごとのすき間（左の壁から順）
    - アスファルト：[1628.8, 857.6, 1628.8]、[1628.8, 2828.8]、[4457.6, 0]、[0, 2486.4, 1628.8]、[1628.8, 857.6, 1628.8]
    - 雪：[1644.1, 829.8, 1585.7]、[1618, 2818]、[4369, 0]、[0, 2326, 1571.1]、[1584.3, 807.4, 1623.1]
- **(20) S字の天井**
  - **前回の報告（「内側の面が描かれず、空が見えている」）は誤りだった。** S字の天井は描かれていて、直線コースの天井と同じ見た目になっている。直す必要は無かったので、変更していない。
  - 確かめ方：エディタで、同じ位置・同じ向きから、天井のスプラインメッシュを表示したときと隠したときを比べた。
    - 表示：暗い紺色に、雲の形のぼやけた模様（`12-20_ceiling_S_mud_inside.png`）
    - 隠す：明るい空と白い雲（`12-20_ceiling_S_mud_hidden.png`）
  - 直線コースの天井 `Arch_Asphalt` も中から見ると同じ暗い紺色と雲の模様だった（`12-20_ceiling_straight.png`、砂利の S字は `12-20_ceiling_S_gravel.png`）。
    - `MI_Wall` の内側に空が映り込んでいるため、空のように見えていた。前回はこれを空そのものと見誤った。
    - PIE のデバッグカメラでも、天井の面（法線は下向き＝内向き）に当たることを確認した。
  - 直線コースとの違い（見た目には影響していない）

    | | 直線コース | S字 |
    |---|---|---|
    | 作り | StaticMeshComponent 1個（Static、X スケール 15.1） | `BP_RaceCourse` の SplineMeshComponent 50個（Movable） |
    | 共通 | メッシュ `SM_RaceArch_1000`（Nanite 有効）、マテリアル `MI_Wall`（片面）、影を落とさない | 同左 |

  - Nanite を使わない経路（`r.Nanite.AllowSplineMeshes 0`）で黒くなる件
    - 今回エディタで切り替えたところ、黒い表示は出なかった（リアルタイム描画でないビューポートなので、確かではない）。
    - 原因は確かめられていない。考えられるのは、スプラインメッシュの変形が距離フィールドに反映されず、Lumen の影が変形前の形で計算されること。
    - 今の設定（Nanite のスプラインメッシュ有効、プロジェクトの既定値）では関係しない。Nanite が使えない環境で問題になった場合の案は2つ。
      - 天井を、曲線に沿って回した静的メッシュの区間で作る。
      - 天井の部品だけ距離フィールドの影響を切る（`affect_distance_field_lighting` を false）。
  - 両面表示を試すために `/Game/Materials/Test/MI_Wall_TwoSidedTest` を作った。どこにも使っていないので、消してよい。
  - 天井を空の映り込みの無い灰色にしたい場合は、`MI_Wall` の反射を弱めることになる。見た目の判断が要るので、変えていない。

### 【13】取られた重機で決定を押したときに名札を揺らす
- `BP_GS_Race` に変数 `RejectMachine`（int、既定 −1）と `RejectTime`（float、既定 −100）を追加した。
- `ConfirmPick` の「その重機がまだ取られていないか」の分岐の else に、次を追加した。
  - `RejectMachine = CursorIndex`
  - `RejectTime = GetRealTimeSeconds`
- `WBP_Draft.UpdateMachine` の最後で、次を行う。
  - 経過時間 e = 今 − `RejectTime` を求める。
  - この重機が `RejectMachine` で、かつ e < 0.3 秒のあいだ、名札（`NameImg`）を横に `sin(e·62.83)·(0.3−e)·26.67` px 動かす（`SetRenderTranslation`）。10Hz で、最初は ±8px、0.3 秒で 0 になる。
  - それ以外のときは 0。
  - 音は鳴らさない。
  - 時間は実時間（GetRealTimeSeconds）なので、時間の遅れや速さの影響を受けない。
- 確認（PIE、人間4人）
  - 取られた重機にカーソルを置き、手番のプレイヤーで `ConfirmPick` を直接呼んだ。
  - `RejectMachine` が入り、選択は変わらなかった。
  - 名札の横位置を毎フレーム記録した結果、+7.3 → −6.0 → +4.7 → … と揺れ、0.30 秒で 0 に戻った。
  - 手番でないプレイヤーの決定では揺れない（最初の分岐で止まる）。

### 変えたアセット
- `/Game/UI/WBP_RaceResult`
- `/Game/MiniGames/PipeCleaner/UI/WBP_PipeCleanerResult`
- `/Game/UI/WBP_GoalCelebration`
- `/Game/UI/WBP_Draft`
- `/Game/Blueprints/BP_GS_Race`
- `/Game/Maps/Lvl_RaceTest`（障害物4個とその AvoidHint、アスファルトの障害物の大きさ）
- テクスチャ9枚（上記）
- テスト用 `/Game/Materials/Test/MI_Wall_TwoSidedTest`（未使用）
- `Tools/Race/obstacle_scale_v2.py`（新規）

### 未確認
1. 名札の揺れを、実際のキーボード・パッドの決定ボタンで押したとき（`ConfirmPick` を直接呼んで確かめた）。
2. ゴール順位の画像が、実際にゴールしたときの流れで出て消えること（`ShowGoalCelebration` を直接呼び、表示を強制して撮った）。人間2〜3人の分割画面での大きさ。
3. 結果画面の名前と CPU マークが、実際のレース・下水道管の終わりから出た画面で正しいこと（ウィジェットを直接出し、順位は手で入れた）。人間2〜3人のときの CPU マーク。
4. 大きくした障害物（アスファルト k=2.0）と壁につけた4個で、CPU の走り方と当たり判定に問題が無いこと（走らせていない）。
5. S字の天井の、レース中のカメラからの見え方（エディタと PIE のデバッグカメラで確認）。Nanite が使えない環境での見え方。

## 0.86 直近の作業（2026-09-27 昼）: 朝の依頼【1】〜【10】（重機選択 UI・分割画面・合計点・下水道管のカウントダウンと共通 HUD・障害物・豆知識・ゴール順位の文字・調査・汚れの配置と波）

確認はコンパイルと、各画面のスクリーンショット1枚だけ（依頼のとおり）。動作は「未確認」の節にまとめた。画像は `Saved/MinigameUI_Screens/`。

### 【1】重機選択画面（`WBP_Draft`）
- 旧表示 `MainBox`（`TxtHeader`・`Txt0`〜`Txt3`）を Collapsed。
- 置いたもの（位置は 1920×1080 の設計値。アンカーは上中央 (0.5, 0) なので、16:9 の3D画面に合わせて左右の黒帯の内側に来る）

| 部品 | 位置・大きさ | 内容 |
|---|---|---|
| `Img_TurnBanner` | x690 y40 540×180 | `T_Draft_Turn_1P`〜`4P`（`PickOrder[CurrentTurn]` で切り替え） |
| `Img_DraftName0`〜`3` | 各重機の中心 X（258 / 752 / 1202 / 1667）に中央揃え、y230、350×80 | `T_Draft_Name_*`（0 ダンプ、1 ホイールローダー、2 ブルドーザー、3 ロードローラー） |
| `Img_DraftAff0`〜`3` | プレートの下 8px、横中央、119×100 | 相性のバッジ（`T_Race_Affinity_Good/Normal/Bad`） |
| `Txt_DraftTaken0`〜`3` | バッジの下 4px（y422）、中心 ±80、高さ 44、30pt、縁取り3 | 取った人「1P」〜「4P」をプレイヤーの色で（取られていなければ空） |
| `Img_DraftCursor` | 選択中のプレートの左 8px、64×64 | `T_Draft_Cursor`。振れ幅 ±6.5px（計13px）、周期1秒で左右に揺れる |
| `Img_DraftTime` / `Txt_DraftTime` | x1250 y70 339×120 / x1413 y100 76×55 | `T_HUD_TimeRemain` と残り秒 |

- 表示の更新：新しい関数 `UpdateMachine(Index, NameImg, AffImg, TakenTxt)`（1台分）と `UpdateTopUI`（帯・カーソル・時間・【3】の合計点）を、既存の Tick の `RefreshSlot`×4 の後に呼ぶ。取られた重機のプレートは色を 0.25 倍に暗くする。
- **◎○△ と相性の対応**：`RefreshSlot` の固定の表（路面ごとの4文字）で、◎ = いちばん速い（Good）、○ = ふつう（Normal）、△ = いちばん遅い（Bad）。
- **相性はどのコースに対するものか**：`BP_GS_Race.FieldSurface`＝これから走るレースのコース（`StartDraft` で次のレースのコースが入る）。
- **表と実際の速さの食い違い（1か所）**：泥のロードローラーは表では △ だが、`SpeedMul` は 0.78 で、いちばん遅いのはダンプトラック（0.72）。レース中の HUD の相性バッジ（`SpeedMul` の最速・最遅で決まる）と食い違うので、**バッジはレースの HUD と同じ決め方にした**（新しい変数 `AffinityCodes`、`Tools/UI/draft_ui.py` の `codes()` が `SpeedMul` から作る）。泥のロードローラーは「ふつう」と出る。
- **取られた重機は選べなくする**：「決定しても確定しない」方式にした。`BP_GS_Race.ConfirmPick` の最後の分岐と `ApplyPick` の間に `Branch(TakenByPlayer[CursorIndex] == -1)` を入れた。
  - 理由：今の選び方は、カーソルを %4 で回すだけ（`MoveCursor`）なので、飛ばす処理を入れるとループが要る。決定のときに1か所で確かめる方が変更が小さく、時間切れの自動選択と CPU は、もともと空きだけを選ぶ `BestFreeMachine` を使っている（CPU は変更不要だった）。
- 画像：`draft_h4_images.png`（人間4人。3P・4P が取った重機は暗くなり、下に「3P」「4P」）

### 【2】分割画面
- `BP_GS_Race.StartDraft` の先頭で `SetForceDisableSplitscreen(true)`、`EndDraft` の先頭で `false`。`EndDraft` は最後の人が選んだ直後（`ApplyPick` の中、レースが始まる前）に呼ばれる。
- ゲームパッドの入力はプレイヤーごとの `BP_RacePC`（Enhanced Input）が受けるので、分割をやめても変わらない（変更なし）。
- 画像：`draft_h4_images.png`（人間4人でも1画面）

### 【3】レースとレースの間の合計点
- 調べた結果：4台がゴールした（または時間切れ）フレームに `EndRound` → `NextRound` → `StartRound` → `StartDraft` と進み、次のレースの**重機選択画面**になる。ほかの画面は無い。
- 重機選択画面の下に `Pnl_Totals` と `WBP_PlayerPlate`×4（`DraftPlate0`〜`3`、x327 から 324 間隔、y950）。`UpdateTopUI` で `SetPlate(i, Points[i])`。2戦目以降（`Round > 0`）だけ表示（1戦目は透明）。CPU の点数も出る。
- 画像：`draft_h4_totals.png`（`Round` と `Points` を仮に書き換えて撮影）

### 【4】下水道管のカウントダウン
- **前回（§0.83）の報告の訂正**：`CloseIntro` の `bGameActive=true` のノードは実行の線につながっていない孤立ノードで、実際は `bIntroActive=false` → `bCountdownActive=true` → `CountdownRemaining=3` の順。Tick が 0 になったら `bCountdownActive=false`・`bGameActive=true`。**フラグは初めから仕様書 03 のとおりで、変更は不要だった**。ロボットは `bRoundActive = GS.bGameActive` のときだけ動き、残り時間も `bGameActive` の間だけ減る。
- **本当の問題**：カウントダウンのウィジェット `WBP_PipeCleanerCountdown` は、ゲーム開始時（イントロと同時）に作られる。GameMode は「ウィジェットがある かつ `bCountdownActive` が false」の間に `StartFlashTime`（0.8秒）を減らして消していたので、**イントロ中に消えていて、一度も見えていなかった**。
- 直したこと
  - `BP_GM_PipeCleaner`：消す条件に `NOT bIntroActive` を足した。`StartFlashTime` 0.8 → 2.0（レースのスタート表示 1.5秒＋フェード 0.5秒に合わせた）。
  - `WBP_PipeCleanerCountdown`：イントロ中は透明。数字をレースの `WBP_Countdown` と同じ（Roboto 180pt、縁取り12、中央より80上）に。「スタート！」の文字（`Txt_Go`、Collapsed）をレースと同じ画像 `T_Race_Start`（`Img_Start`、480×127）に替えた。長さ（3秒）はもともとレースと同じ。
- **音（`DoborokuAudioDirector`、コードを読んだだけ）**：スタート音は `bIntroActive` が false になった瞬間（イントロを閉じたとき）に鳴る。これは前から同じで、カウントダウンの始まり。つまり「スタート！」の表示より3秒早く鳴る（前もカウントダウンが見えなかっただけで、同じ3秒前だった）。得点音・結果の曲の切り替えのタイミングは変わらない。

### 【5】下水道管の右上の文字
- 新しい `WBP_PipeCleanerCommonHUD`（全員共通、`BP_GM_PipeCleaner` がカウントダウンのウィジェットの直後に作って AddToViewport、ZOrder 5）
  - `Img_Time` x790 y24、`Txt_TimeRemain` x953 y54（仕様書 03）
  - `Txt_Dirt`「よごれ N こ」x790 y152 339×44（時間の札と横の中心をそろえた）
  - イントロ中と結果が出たあとは透明。
- `WBP_PipeCleanerHUD`：`Txt_Time`・`Txt_Dirt`・順位表 `Txt_P1`〜`Txt_P4` を Collapsed。結果画面の順位は今までどおり。
- 画像：`pipe_h4_start_commonhud.png`（人間4人、「スタート！」と共通の残り時間・よごれの数）

### 【6】障害物
- (a) 直線コース。障害物の位置と数はそのまま、アクターの大きさを倍率で変えた。
  - **倍率：アスファルト 1.76、雪 1.12**。
  - いちばん幅の広い重機はブルドーザー（見た目の幅 402。当たり判定の箱は4台とも幅 300）で、その2台分 804 を条件にした。
  - **もともと 804 未満の壁ぎわのすき間がある**：アスファルト 514×2 か所、雪 408・401。位置を変えないと広げられないので、ここは除いて「もともと 804 以上あるすき間が 804 未満にならない」範囲で最大の倍率にした。
  - 上限の理由：アスファルトは前後 400 しか離れていない2列（x=7287 / 7687）が、1.76 を超えると前後で重なる。雪はもともと大きい障害物（幅約 400）どうしのすき間 849 / 869 が 804 に達する。
  - 倍率を掛けたあとのすき間：アスファルトは 1649 / 899 / 2849 / 4049 と、壁ぎわ 449。雪は 830 / 807 など、壁ぎわ 385 / 377。
  - 計算：`Tools/Race/obstacle_scale.py`。変更前の値：`Saved/race_course/obstacles_0927.json`。
- (b) S字（泥・砂利）。道具は `Tools/Race/s_obstacles_v2.py`、変更前の値は `Saved/race_course/s_obst_v2_backup.json`。
  - 2か所の列：作業3の案 C（岩3個×4.21、外側のすき間 1800、ヒントは車の中心 X=800 で −1500、5300 で +800、7200 で +1500）。
  - 足した岩：3個（×2.5）。どれも壁にぴったりつけた（すき間なし）。
    - x=1600：+Y の壁。CPU の目標は −1500。
    - x=6500：−Y の壁。CPU の目標は +800。
    - x=10500：−Y の壁。CPU の目標は +1500。
    - どれも、そのとき CPU が向かっている側の反対側なので、進路を変えずに通れる。
  - 足した岩のヒント：それぞれの手前に、そのときと同じ目標値のヒントを置いた（中心 x=1500 で −1500、6250 で +800、10200 で +1500）。
  - 岩は各コース14個 → 9個（5個削除）、ヒントは3個 → 6個（3個複製）。
  - `Tools/Race/course_s_items.py` の `HINTS` は古い値のまま。今の配置の元は `s_obstacles_v2.py`。

### 【7】下水道管の結果画面の豆知識
- 右側の札 `Pnl_Trivia` を Collapsed。`Txt_Trivia` をレースの `TxtMsg` と同じ文字の設定にし、画面の下の中央に置いた（24pt、濃い茶色、中央揃え、y920〜1076）。
- 文章は指示の2行。ふりがなは今と同じく、下水道管・有毒・危険に付けた。
- 2行（約157px）が入らなかったので、背景 `Img_ResultBG` を縦に 0.94 倍（高さ 1015、上端はそのまま）にして、順位の行を約 58px 上に詰めた。
  - 行の部品（`Ov_*`・`Img_Lot*`）のアンカーも 0.94 倍。
  - 下にできた帯は、同じ画像を全画面で後ろに敷いた `Img_BGBottom` の地面の部分で埋めた。
  - 看板のふりがなは切れていない。
- 画像：`pipe_result_trivia.png`（1回目の `pipe_result_trivia_v1.png` は看板が切れていたので直した）

### 【8】レースの結果画面に残るゴール順位の文字
- 部品：`WBP_GoalCelebration` の `Text_Rank`（「1い」〜「4い」、64pt、アンカー (0.40, 0.20)〜(0.60, 0.30)。その人の分割画面の中の、上中央）。
- 表示時間：ポップイン 0.2秒 → 保持 1.5秒 → フェード 0.5秒。ゴールした車ごと・プレイヤーの画面ごとに出る。
- 同じ場所に出るほかの文字：`Text_Timeout`「じかんぎれ」（48pt、(0.25, 0.38)〜(0.75, 0.56)）。ほかに画像 `Image_Light`・`Image_FlagL/R`・`Image_Logo` も同じウィジェットにある。
- 直したこと：`WBP_RaceResult` の Tick の最後で、`GetAllWidgetsOfClass(WBP_GoalCelebration)` をすべて Collapsed にする。
- 画像：`race_result_after.png`（ゴール演出が残っている状態は作っていない）

### 【9】調査（直していない）
- (a) 同点でもくじが使われなかった理由：`BP_GS_Race.ComputeFinalRanks` の順番が、合計点 → **最後のレースの着順** → くじ だから（仕様書 04 §4.4 のとおり）。最後のレースで全員に着順が付けば（時間切れでも着順は付く）くじは使われず、バッジも出ない。3P・1P・4P の順は、最後のレースの着順。
- (b) 天井が黒い
  - 泥も同じ状態。S字の天井は `BP_RaceCourse` がアーチのメッシュ `SM_RaceArch_1000`（Nanite 有効）をスプラインメッシュとして 50 個並べたもので、**内側の面が描かれない**。そのため空（上の方は暗い紺色）が見えている。
  - エディタでも PIE でも、泥・砂利とも中から見ると空が見える。上から見ると天井はある。
  - `r.Nanite.AllowSplineMeshes 0` にすると天井は描かれるが、真っ黒で縞模様になる（光の当たり方もおかしい）。
  - 直線コースは同じメッシュを普通の形で置いているので、灰色に見える。
  - 画像：`ceiling_mud_pie.png`・`ceiling_gravel_pie.png`・`ceiling_mud_nanite_spline_off.png`・`ceiling_mud_from_above.png`
  - 直すなら：Nanite を切ったアーチの複製を S字用にし、法線／向きを確かめる。または両面のマテリアルにする。

### 【10】下水道管の汚れと波
- 制限時間：60秒（`RemainingTime` の既定値）。30秒を超えるので波を作った。30秒はカウントダウンのあとから数える（`RemainingTime` が 30 になったとき）。
- 区間の分け方（`BP_GS_PipeCleaner` の `SecX0/X1/Y0/Y1/SecCols/SecRows`）
  - 本管：x700〜12500 を6等分（1区間 1967）、y −950〜950、升目 4×2。
  - 枝管：x=3150（+Y）・6300（−Y）・9450（+Y）の3本。各 x±600、y 1750〜4450（長さ 2700）、升目 2×12。
- 汚れの数と点数

| | 前 | 後 |
|---|---|---|
| 全体 | 122個・252点 | 117個（−4%）・252点（±0%） |
| 種類 | 油44・土砂40・ごみ26・木の根12 | 油45・土砂42・ごみ15・木の根15 |
| 本管 | 東西で26点差 | 各区間 17点（木の根1・油3・土砂3・ごみ1）、東西 51点ずつ |
| 枝管 | 各 32点 | 各 50点（木の根3・油9・土砂8・ごみ3） |

  - 枝管の長さあたりの点数は本管の 2.14 倍。種類の割合（点数）の本管と枝管の差は最大 1.6 ポイント。
  - レベルでは、木の根 +3・油 +1・土砂 +2 を複製し、ごみ 11 個を削除した。汚れに `SectionIndex`・`CellIndex`（インスタンスで編集可能）を振った。
- 置き方（毎ゲーム）
  - `CloseIntro` の最後で `LayoutAllDirt`。区間ごとに升目の割り当てをランダムにずらし（`SecShift`）、`PlaceDirt` が升目の中でランダムな点を選ぶ（余白 80）。
  - ロボットから 600 以上離れた点が出るまで、20回ランダム＋升目の四隅4点を試し、いちばん遠い点を使う。
  - スタートのロボットが区間 0・5 の升目の境目に乗っているので、形の上で 700 は無理だった（届く最大が約 660）。そのため 600 にした。300回の試算で最短 598。
  - 壁の中・ロボットが入れない所には置かない（すべて床の上、z=0）。油の「壁に貼り付いた」置き方は無くなった。
- スタート位置から、いちばん近い枝管の入口（本管の壁 y=±1250）までの距離
  - 1P (1200, −600)：2688（x=3150 の枝管）
  - 2P (11400, −600)：2688（x=9450）
  - 3P (1200, 600)：2055（x=3150）
  - 4P (11400, 600)：2055（x=9450）
  - 3P・4P の方が 633 近い。
- 上から見た図：`Saved/race_course/pipe_dirt_v2.png`（レベルに置いた最初の配置＝この図。作成は `Tools/Race/pipe_dirt_v2.py`）
- 波（`BP_GS_PipeCleaner.UpdateWave`、Tick で残り時間が 0 より大きい間）
  - 残り 33秒：`WavePhase=1`。共通 HUD に「なみがくるぞ！」（`Txt_WaveWarn`、72pt）。
  - 残り 30秒：`WavePhase=2`。残っている汚れをすべて `bRelocating=true`（`TryRemove` で取れない）。
  - 3秒後：`WavePhase=3`。`LayoutAllDirt`（新しい升目の割り当てと点）で置き直し、`bRelocating=false`。`ResetCPUGoals`（`CPUGoal` を空、`CPUThinkTimer=0`）。
  - 数と点数は変えない（`RemainingDirtCount`・`PlayerScores` には触れていない）。
- 波の見た目：新しい `/Game/MiniGames/PipeCleaner/Wave/BP_PipeWave`（盛り上がり＝球 800×2500×500、後ろの水面＝箱 3000×2400）と `M_PipeWave`（半透明・Unlit・水色、Brightness 2、Opacity 0.45＋フレネル）。
  - `WavePhase=2` の間だけ表示し、x=12700 → 500 へ3秒で通る。
  - BeginPlay で当たり判定を切るので、ロボットは押されない。レベルに1個（`PipeWave`）置いた。
- 音：付けていない。付けるなら `UpdateWave` で `WavePhase` が 1 になるとき（予告）と 2 になるとき（波）。または `BP_PipeWave` が表示された瞬間。
- CPU：`CPUPickGoal` の比較を「距離」から「距離 ÷ 汚れの点数」に変えた。木の根（6点）の多い枝管にも向かう。移動は今までどおりナビメッシュの経路（`FindPathToLocationSynchronously`）。波のあとは `ResetCPUGoals` で選び直す。
- 画像（波のあとまで進めた PIE）：波は `WavePhase=3` まで進んだ（データで確認）。波が通る様子は撮っていない。

### 未確認（あとで本体担当と一緒に確かめること）
1. 【1】人間が実際に取られた重機でボタンを押したとき、何も起きないことが分かるか（音や表示の反応は無い）。カーソルの揺れの見た目。
2. 【2】分割をやめている間の、2〜4P のゲームパッドでの選択。
3. 【3】実際に2戦目以降に入ったときの合計点の表示（今回は値を書き換えて撮った）。
4. 【4】カウントダウンの 3・2・1 の数字の見た目（撮れたのは「スタート！」だけ）。
5. 【6】大きくした障害物で、CPU が詰まらないか（直線コースのヒントは変えていない）。S字の新しい列と足した岩での CPU の走り。
6. 【8】ゴール演出が出ている最中に結果画面が開いたとき、本当に消えるか。
7. 【10】波の見た目（明るさ・大きさ）。予告の文字。波のあとの汚れの位置、CPU の向かい直し、波の間に取れないこと。
8. 【10】CPU が枝管の奥まで入れるか（ナビメッシュが枝管の床にあるか）。
9. 【10】時間の倍率を 12 倍にすると CPU が1つも取れなかった（4倍では取れた）。テストで早回しするときは 4 倍以下にすること。

### 朝に確認してほしいこと（追加分）
17. 【1】泥のロードローラーの相性を、レースの HUD に合わせて「ふつう」にした（元の表は △）。これでよいか。
18. 【6】直線コースの壁ぎわのすき間（アスファルト 514→449、雪 408→385・401→377）は、重機2台分より狭い。位置を動かして壁につけるか、今のままでよいか。
19. 【7】結果画面の背景を縦に 0.94 倍にした（少しつぶれて見える）。この方法でよいか。
20. 【9b】S字の天井の直し方（Nanite を切った複製にする／両面マテリアルにする、など）。

### 変更したアセット
- 【1】【3】`/Game/UI/WBP_Draft`（部品の追加、`MainBox` の Collapsed、関数 `UpdateMachine`・`UpdateTopUI`、変数 `AffinityCodes`・`PlayerColors`・`CursorOffsetX`・`AffinityTextures`・`TurnTextures`）、`/Game/Blueprints/BP_GS_Race`（`ConfirmPick`・`StartDraft`・`EndDraft`）
- 【4】`WBP_PipeCleanerCountdown`、`BP_GM_PipeCleaner`
- 【5】新規 `WBP_PipeCleanerCommonHUD`、`WBP_PipeCleanerHUD`、`BP_GM_PipeCleaner`
- 【6】`/Game/Maps/Lvl_RaceTest`（障害物の倍率、S字の岩・ヒント）
- 【7】`WBP_PipeCleanerResult`
- 【8】`/Game/UI/WBP_RaceResult`
- 【10】`BP_GS_PipeCleaner`（変数・関数 `MinRobotDist`・`PlaceDirt`・`LayoutAllDirt`・`SetDirtRelocating`・`UpdateWave`・`ResetCPUGoals`、`CloseIntro`・Tick）、`BP_Dirt_Base`（変数、`TryRemove`）、`BP_CleanerRobot`（`CPUPickGoal`）、新規 `Wave/BP_PipeWave`・`Wave/M_PipeWave`、`WBP_PipeCleanerCommonHUD`（`Txt_WaveWarn`）、`/Game/MiniGames/PipeCleaner/Maps/Lvl_PipeCleaner`（汚れ・`PipeWave`）
- 道具：`Tools/UI/draft_ui.py`、`Tools/Race/obstacle_scale.py`、`s_obstacles_v2.py`、`pipe_dirt_v2.py`

## 0.85 直近の作業（2026-09-27 夜・8）: 作業9 通しプレイ5回（何も直していない）

### やり方
- 道具：`Tools/Test/playtest.py`（`autoplay.py` を土台にした自動プレイ）。状況は `Saved/playtest_batch.json`、表示は `python Tools/Test/pt_show.py` / `pt_res.py <番号>`。
- **入力の方法**
  - 盤面で人間がする操作（ゲーム開始の説明、サイコロを振る・止める、移動の確定、マスの説明、建設・防災メニュー、クイズ）は、`InputService.inject_key` でゲームパッドの A ボタン（クイズは十字キーでずらしてから A）を押した。
  - 押して 3秒たっても進まないときだけ、そのボタンが呼ぶ関数を直接呼んだ（「直接呼び出し」として数えた）。
  - タイトル・モード選択・人数設定：ボタンのクリック処理を直接呼び、人数は開始後に `IsCPUPlayer` で設定した（autoplay と同じ）。
  - ミニゲームのイントロと結果：A ボタンの注入。
  - 重機選択：人間の番に十字キーと A を注入。
  - レースの人間の車と、下水道管の人間のロボット：CPU の運転に切り替えた（`bIsCPU` を true）。注入したキーは P1 にしか届かず、ハンドル操作もできないため。
- 速さ：盤面は時間 5倍、ミニゲームは 2倍。
- 7ターンモードで、4ラウンド目までに両方のミニゲームに入っていないときは、その番の人のサイコロの目を固定して、ミニゲームのマスに止めた（`DebugFixedDice`）。最後の2ラウンドでは固定しない（既知の停止を避けるため）。
- 60秒進まなければ「止まった」として記録する設定にした。

### 結果
| 試合 | モード・人間 | 結果画面まで | 時間 | ミニゲーム | 止まった | ログのエラー | ボタン注入 / 直接呼び出し |
|---|---|---|---|---|---|---|---|
| 1 | 7ターン・1人 | 到達 | 455秒 | 下水道管→レース→下水道管 | なし | なし | 49 / 0 |
| 2 | 7ターン・2人 | 到達 | 451秒 | レース→下水道管→レース（2回とも目を固定） | なし | なし | 84 / 2（メニュー1、重機選択1） |
| 3 | 7ターン・3人 | 到達 | 390秒 | 下水道管→レース（レースは目を固定） | なし | なし | 102 / 0 |
| 4 | 7ターン・4人 | 到達 | 539秒 | 下水道管→レース→下水道管→レース（2回は目を固定） | なし | なし | 147 / 18（メニュー3、重機選択15） |
| 5 | 通常・2人 | 到達 | 681秒 | 下水道管→レース を3回 | なし | なし | 109 / 10（メニュー1、重機選択9） |

- **既知の停止（7ターンの最終ラウンドで最後の人がミニゲームのマス）**：5試合とも起きなかった（最終ラウンドの最後の人がミニゲームのマスに止まらなかった）。
- **ミニゲームの報酬**（往復18回、1位 3点＋2コイン … 4位 なし）
  - ポイント（`MinigameBonusPoints`）：18回すべて正しかった。
  - コイン：6回、期待と違った（−3、−2、−2、+3、+3、−1）。この計測は「出る直前」と「戻って 2.5秒後（時間 5倍なので盤面の 12.5秒後）」の差なので、戻った直後の建設や防災でコインが動いた分が混ざる。ポイントが正しい上に差が建設の費用などと合うので、報酬の誤りとは判断していないが、確かめきれていない。
- **同点の決め方**：下水道管で 21点の2人が並んだ回は「先に届いた順」で、レースで 11点の3人が並んだ回は「最後のレースの着順」で決まり、どちらも仕様どおりだった（くじは使われなかった）。
- **結果画面の点数**：5試合 × 4人、全員「各行の和（安全・便利・発展・知識・ミニゲーム・のこりコイン）＋じゅんい」が合計と一致した。
- **止まらない音**：盤面で「駒が歩いていないのに足音が 2秒以上鳴っている」を毎秒調べた（試合4・5）。1回も無かった。ミニゲームから戻った 4秒後に足音が鳴っていたこと（試合2・3・5）は、その駒が実際に歩いていたため。
- **UIの重複・欠け**：通しプレイの中では見つからなかった（作業7で直した下水道管の結果画面を除く）。
- 結果画面のスクリーンショット：`Saved/Screenshots/WindowsEditor/playtest_2_result.png`（3Dのみ）、`ScreenShot00000.png`（試合3）、`ScreenShot00001.png`（試合4）、`ScreenShot00002.png`（試合5）

### 不具合の表
| 番号 | 場所 | 重さ(A/B/C) | 症状 | 何回中何回 | 再現手順 | 原因と思われる場所 |
|---|---|---|---|---|---|---|
| 1 | 最終結果画面（盤面側） | B | 各カードの上の「じゅんい +N」が、プレイヤー名（1P など）の文字に重なっている | UI付きで撮れた3回中3回（試合3・4・5） | 7ターンモードを最後まで遊ぶ → 結果画面 | `UDoborokuResultPanelExtras` の RankBonus の文字の位置（ヘッダーの名前と同じ高さ） |
| 2 | 最終結果画面の3Dの表彰台（盤面側） | B | 3位の台のキャラクターが背中を向けている（緑・青・黄、色によらない） | はっきり写った3回中3回（試合2 緑、試合4 緑、試合5 黄。試合3 の青もたぶん同じ） | 同上 | 3位用の結果アニメーション（`PlayResultAnimation` に渡す3位のアニメ）か、3位の台のキャラクターの向き。`L_Result` |
| 3 | 下水道管 | C | 全員 CPU だと、毎回ほぼ同じ点数・同じ順位になる（[16,21,13,23]、4P 1位・3P 最下位） | 9回中8回（残り1回も順位は同じ） | 人間のロボットを CPU にして遊ぶ | CPU の動きに乱数が無いことと、スタート位置による汚れの偏り（作業6：西113点・東139点） |
| 4 | 盤面の建設・防災メニュー | C | A ボタンを押しても決まらず、3秒たっても開いたままのことがある | 27回中5回 | 人間の番に建設・防災のマスに止まり、A を押す | 未確認。最初に選ばれている項目が、コイン不足などで選べないものの可能性 |
| 5 | レース（効果音） | C | 時間切れのとき、ゴール音が鳴る | コードを読んで確認（作業8） | レースで時間切れにする | `UDoborokuAudioDirector::WatchMinigame` が `FinishOrder` の増加をゴールと見なす。時間切れの `ForceFinishRemaining` も `FinishOrder` を増やす |
| 6 | 下水道管の HUD | B | 右上の「のこり N びょう」「よごれ N こ」が、右側のプレート（人間4人のときの 2P・4P）に重なる | 4人のとき毎回 | 人間4人で下水道管 | `WBP_PipeCleanerHUD` の `Txt_Time` / `Txt_Dirt`（作業7の朝に確認 14） |
| 7 | 下水道管 | C | カウントダウンが無く、イントロを閉じた瞬間に始まる | 毎回 | 下水道管のイントロを閉じる | `BP_GS_PipeCleaner.CloseIntro` が `bGameActive` と `bCountdownActive` を同時に true にする（作業7の朝に確認 13） |

- テスト側の制約（不具合ではない）：P2〜P4 の重機選択は、注入したキー（P1 のパッド）では選べず、選択の制限時間による自動選択で決まった。

### 変更したアセット（作業9）
- なし（ゲームには手を入れていない）
- テスト用の道具（新規）：`Tools/Test/playtest.py`, `pt_show.py`, `pt_wait.py`, `pt_res.py`

## 0.84 直近の作業（2026-09-27 夜・7）: 作業8 ミニゲームの効果音を入れる場所の調査（変更なし）

### いま音を鳴らしている仕組み
- ミニゲームの Blueprint は**音を1つも鳴らしていない**（音のノードも、音のアセットへの参照も無い）。
- 鳴っている音はすべて C++ の `UDoborokuAudioDirector`（`Source/doboroku_dev/DoborokuAudioDirector.cpp`、GameInstanceSubsystem）が、毎フレーム GameState を読んで鳴らしている。すべて 2D の音（`PlaySound2D` と BGM 用の AudioComponent 1つ）。
  - BGM：`レースゲームBGM`（レースと下水道管の両方で同じ曲）。結果が出たら `ミニゲーム結果発表_BGM` に切り替え（レース `ResultActive`、下水道管 `bResultsFinalized`）。
  - スタート音 `レースゲーム_開始ボタン`：イントロが閉じたとき（レース `IntroActive`、下水道管 `bIntroActive` が false になった瞬間）。
  - ゴール音 `レースゴール`：レースの `FinishOrder` の人数が増えたとき。
  - 得点音 `得点音`：下水道管の `PlayerScores` の合計が増えたとき（盤面の得点ポップアップも同じ音を使う）。
  - 同じ種類の音は 0.25秒に1回まで（`PlaySE` の間引き）。
- 使われていない音：`/Game/MiniGames/racegame/sound/gorl/下水道_最低得点`（どこからも参照されていない）。

### 場面ごとの一覧
| ミニゲーム | 場面 | 処理の場所 | 全員共通/プレイヤーごと | 今鳴っている音 |
|---|---|---|---|---|
| レース | カウントダウン（3・2・1） | `BP_GM_RaceTest.HandleCountdownTick`（毎フレーム。`Ceil` した数字が変わった所で `SetText`） | 全員共通 | なし |
| レース | スタート | 同じ関数の終わり（`SetAllVehiclesInputEnabled` → 全車両の `ShowCaption("スタート")`） | 全員共通（表示はプレイヤーごと） | なし（※下の注意1） |
| レース | ゴール | `BP_GoalTrigger` の GoalBox の重なり → `BP_GS_Race.RegisterFinish`、車両の `ShowGoalCelebration` | プレイヤーごと（1台ずつ） | `レースゴール`（C++、FinishOrder の増加） |
| レース | 障害物・壁への衝突 | **処理が無い**。車両 `BP_VehicleBase` に Event Hit / OnComponentHit が無い。`BP_RaceObstacle` の ActorBeginOverlap は空 | プレイヤーごと | なし |
| レース | 車両どうしの衝突 | 同上（処理が無い） | プレイヤーごと（2台） | なし |
| レース | 時間切れ | `BP_GS_Race.TickRace`（残り 0）→ `BP_GM_RaceTest.ForceFinishRemaining`（残った車を順に `RegisterFinish`） | 全員共通 | `レースゴール`が1回鳴る（※注意2） |
| レース | レースの切り替え | `BP_GM_RaceTest.EndRound` → `BP_GS_Race.NextRound` → `StartRound` | 全員共通 | なし |
| レース | 重機を選ぶ | カーソル `BP_GS_Race.MoveCursor`、決定 `ConfirmPick`（人間）／`AutoPickForCurrent`（CPU）→ `ApplyPick` | 全員共通（選ぶのは順番に1人ずつ） | なし |
| レース | リザルト | `BP_GS_Race.ShowResult`（`ResultActive`） | 全員共通 | `ミニゲーム結果発表_BGM`（C++） |
| 下水道管 | カウントダウン | **無い**。`BP_GS_PipeCleaner.CloseIntro` が `bGameActive` と `bCountdownActive` を同時に true にし、すぐに残り時間が減り始める（作業7の朝に確認 13） | 全員共通 | なし |
| 下水道管 | スタート | `BP_GS_PipeCleaner.CloseIntro`（ロボットの入力から呼ばれる） | 全員共通 | `レースゲーム_開始ボタン`（C++） |
| 下水道管 | そうじ中（押しっぱなし） | `BP_CleanerRobot` の Tick（`bCleaning` → `CleanProgress` を増やす → `BP_Dirt_Base.ReportProgress`）。人間は `IA_Clean` で、CPU は Tick で `bCleanHeld` を立て、どちらもこの同じ処理を通る | プレイヤーごと | なし |
| 下水道管 | よごれを取った（種類別） | `BP_Dirt_Base.TryRemove(PlayerIndex)` → `AddScore` → `NotifyDirtRemoved`。種類は子クラス（`BP_Dirt_Sediment` / `Grease` / `Debris` / `Root`）で分かる | プレイヤーごと | `得点音`（C++、種類に関係なく同じ音） |
| 下水道管 | 時間切れ | `BP_GS_PipeCleaner` の Tick（`RemainingTime` が 0）→ `FinalizeRanks` | 全員共通 | なし（すぐ結果の BGM になる） |
| 下水道管 | リザルト | `bResultsFinalized` が true → `WBP_PipeCleanerResult` | 全員共通 | `ミニゲーム結果発表_BGM`（C++） |

### 分割画面で音が重なるおそれがある所
- 2D の音は画面の数に関係なく、呼んだ回数だけ鳴る。重なるのは「プレイヤーごとの物が、同じ瞬間にそろって同じ処理を呼ぶ」場合。
- **注意1：レースの「スタート」**。`ShowCaption` は全車両（CPU も含めて4台）に対して呼ばれる。ここ（車両や `WBP_RaceCaption`）にスタート音を付けると4回鳴る。音はカウントダウンの終わり（`HandleCountdownTick`、1回だけ通る）に付けること。
- **注意2：時間切れ**。`ForceFinishRemaining` が残った車を1フレームでまとめてゴールにするので、C++ はこれを「ゴール」と見て `レースゴール` を1回鳴らす（間引きで1回になる）。時間切れの音を別に作るなら、C++ のゴール判定から時間切れの分を外す必要がある。
- 注意3：プレイヤーごとの HUD（`WBP_RaceHUD`、`WBP_PipeCleanerHUD`）の Tick に音を付けると、人間の人数分だけ鳴る。HUD に付けてよいのは「その人だけの音」だが、2D の音は全員に聞こえる（左右や上下の画面ごとに聞き分けられない）。
- 3D の音（`PlaySoundAtLocation`、車両に付けた AudioComponent）は、分割画面では一番近いプレイヤーの位置で1回だけ聞こえるので、重ならない。

### ループの音（エンジン音・ロボットの走行音）を始める所と止める所
- **レースのエンジン音**：車両ごとに AudioComponent を付けるのがよい（3D）。
  - 始める：車両ができたとき（`BP_GM_RaceTest.SpawnVehicleForPlayer` の後、または `BP_VehicleBase` の BeginPlay）。音量と高さは Tick で速度に合わせる。
  - 止める：ゴールしたとき（`ShowGoalCelebration`、時間切れの `ForceFinishRemaining` もここを通る）。車両は `EndRound` で `Destroy` されるので、付けた AudioComponent も一緒に消える（止め忘れが起きない）。
- **下水道管のロボットの走行音**：ロボットごとに AudioComponent（3D）。
  - 始める：ロボットの Tick で速さがしきい値を超えたとき。
  - 止める：速さがしきい値を下回ったときと、`bGameActive` が false になったとき（ロボットはレベルに残るので、ここで止めないと結果画面の間も鳴り続ける）。
- **そうじ中の音**：ロボットの Tick で `bCleaning` が true の間。`TryRemove` の後と、`bGameActive` が false になったときに止める。

### 変更したアセット（作業8）
- なし（調査のみ）
- 調査用のスクリプト：`Tools/Audio/mini_se_scan.py`（新規、読むだけ）

## 0.83 直近の作業（2026-09-27 夜・6）: 作業7 下水道管の UI（仕様書 03・04の4章）

### 先に調べたこと
- **3つのフラグ**：`BP_GS_PipeCleaner.CloseIntro` は `bGameActive` と `bCountdownActive` を**両方** true にする。Tick は `bGameActive` の間ずっと `RemainingTime` を減らすので、カウントダウン用の分岐は通らない。仕様書の前提（カウントダウン中は bCountdownActive だけ true、終わってから bGameActive）と違う。
  → 指示どおり、**全員共通の残り時間の表示は作らなかった**（朝に確認 13）。プレイヤーごとの残り時間 `Txt_Time` は、そのまま表示している（いちど Collapsed にしたが、代わりの表示が無く残り時間がどこにも出なくなったので、元に戻した）。
- **ロボットの色**：`MI_RobotBody_P1〜P4` の TintColor は 赤・青・黄・緑。仕様どおりなので、プレートを作った。

### 作ったもの
- **ポイントプレート**（`WBP_PipeCleanerHUD`）：`Plate_L`（左上 24,24）と `Plate_R`（右上 −24,24）。中身はレースと同じ `WBP_PlayerPlate`。関数 `UpdatePlate` を Event Tick の先頭に入れ、自分の番号と `PlayerScores[自分]` を出す。左右は、自分の画面が全体の右半分にあるかで決める（レースと同じ）。
- **リザルト画面**（`WBP_PipeCleanerResult`）：背景 `T_MinigameResultBG`、4行（順位・プレイヤー表記・「N てん」）、くじバッジ。中身は `FinalRanks`（1始まりの順位）・`PlayerScores`・`DecidedByLot`・`HumanPlayerCount` から Tick で入れる。C++ の `ResultBoard` は Tick のたびに Collapsed にする（レースと同じ理由：自分で表示に戻るため）。
- **豆知識**（`Txt_Trivia`）：仕様書に決まりが無い。元の位置では1位〜4位の行に重なり、4位の下の余白（123px）にはルビ付き3行（約150px）が入らないので、行の右側（x 1508〜1892、y 330〜710）に白い半透明の札 `Pnl_Trivia` を敷き、その上に折り返して表示した（朝に確認 16）。

### 直した不具合（今回の作業中に見つけたもの）
- リザルトの1位の行が「0P 0てん」になり、2〜4位が1行ずつずれていた。`FinalRanks` は 1始まりなのに、行 r の検索に 0〜3 を渡していた。1〜4 に直した。

### 確かめたこと（PIE、盤面から `SaveStateForMinigame` → `Lvl_PipeCleaner`。道具 `Tools/Test/pipe_ui_test.py`）
| 人間 | プレート | リザルト |
|---|---|---|
| 1人 | 1P 赤、左上 | 修正前に行ずれを発見（上記）。修正後は2人・4人で確認 |
| 2人 | 上下の分割なので、1P・2P とも左上。色は赤・青 | 4P（CPU）21 / 3P（CPU）19 / 1P 0 くじ / 2P 0 くじ。`FinalRanks` [3,4,2,1] と一致。くじは同点の2人だけ |
| 4人 | 1P・3P 左上、2P・4P 右上。色は赤・青・黄・緑 | 全員 0点 → 4人ともくじ。順位は `FinalRanks` [4,1,3,2] と一致 |

画像：`Saved/MinigameUI_Screens/pipe_h1_play.png`, `pipe_h1_result_before_fix.png`, `pipe_h2_play.png`, `pipe_h2_result.png`, `pipe_h4_play.png`, `pipe_h4_result_lottery.png`

### Collapsed にしたもの（仕様書 04 §4.4）
- `WBP_PipeCleanerHUD`：`Txt_MyScore`（プレートと同じ内容）
- `WBP_PipeCleanerResult`：`ResultBoard`（C++ の旧結果）、`Img_BG`、`Pnl_Dim`、`Txt_Title`、`Txt_R1`〜`Txt_R4`
- 残した（指示どおり触っていない）：残りのよごれの数 `Txt_Dirt`、画面左下の 1P〜4P の順位表

### 朝に確認してほしいこと（追加分）
13. 下水道管のフラグの意味が仕様書と違う（上記）。全員共通の残り時間は作っていない。`CloseIntro` と Tick を仕様書に合わせて直すか、今の作りに合わせて共通の時間表示を作るか、決めてほしい。
14. 右上の `Txt_Time`「のこり N びょう」と `Txt_Dirt`「よごれ N こ」が、右側のプレート（人間4人のときの 2P・4P）に重なる。指示どおり触っていない。どこへ動かすか。
15. `Txt_MyScore`（自分の点数）はプレートと同じ内容なので Collapsed にした。これでよいか。
16. 豆知識をリザルトの右側の札に移した。この置き方でよいか（元の位置は行に重なっていた）。

### 変更したアセット（作業7）
- `/Game/MiniGames/PipeCleaner/UI/WBP_PipeCleanerHUD`（`Plate_L`・`Plate_R` を追加、関数 `UpdatePlate`、Event Tick の先頭に `UpdatePlate` を挿入、`Txt_MyScore` を Collapsed）
- `/Game/MiniGames/PipeCleaner/UI/WBP_PipeCleanerResult`（`Img_ResultBG`、`Ov_Rank0〜3`・`Ov_Player0〜3`・`Ov_Score0〜3`・`Img_Lot0〜3`・`Pnl_Trivia` を追加、`Txt_Trivia` の位置・大きさ・折り返し、Tick の表示処理、上記の Collapsed）
- `Tools/Test/pipe_ui_test.py`（新規・テスト用）

## 0.82 直近の作業（2026-09-27 夜・5）: 作業6 下水道管の改修の設計案（変更なし）

- 計算は `Tools/Race/pipe_plan.py`（ホスト側）。
- 上面図は `Saved/race_course/pipe_top.png`、断面図は `pipe_section.png`、汚れの一覧は `pipe_dirt.json`。

### 1. 管の天井を下げる
- **今のレベルを実測した値：**
  - 本管：内側の半径 1250（壁の板22枚の中心は 1300、板の厚さ 100）、管の中心の高さ 350、天井 1600。床は z=0 で、床の幅は ±1200。
  - 枝管：内側の半径 1000、中心の高さ 600、天井 1600、床の幅は ±800。
  - **以前に試算した値（本管 1250・350、枝管 1000・600）は、今のレベルとすでに同じ。** その値で作り直しても、変わるところは無い（→ 朝に確認 11）。
- 天井を実際に下げる場合の例として、床の幅を変えない最も低い形を計算した。床の端を通る半円で、本管は半径 1200・中心 0（天井 1200）、枝管は半径 800・中心 0（天井 800）。断面図の赤い線。
- **管の形を変えるときに直す必要があるもの（どの値にしても共通）：**
  1. `BP_PipeStraight`（Wall_00〜21）・`BP_PipeBranch`（Wall_00〜23）の壁の板の並び。板の位置・回転・幅を、新しい円周に合わせて置き直す。床 `Floor` の幅も合わせる。
  2. `BP_PipeJoint`（Seg_00〜13）の継ぎ目の輪。今は半径約1240に置いてある。
  3. `BP_Manhole` の開口部：
     - 本管側：`WallMainNeg/Pos_L/R/Top`。今は幅 ±1200・高さ 700 の四角い口で、その上の z 700〜1650 は壁。
     - 枝管側：`WallBranch_L/R/Top`。幅 ±850・高さ 1200。
     - 室の天井 `Ceil_*` は z 1650。管の天井を下げるなら、口の高さと室の天井も合わせる。
  4. 壁に付いた汚れ：油14個が z≈240 にあり、継ぎ目の横の壁面に置いてある。壁が内側へ寄ると、壁に埋まるか浮くので、置き直す。床の汚れ108個は z=0 なので影響しない。
  5. `BlockingWall_StartMargin`（x 550、高さ 2800、幅 2800）。天井より上に出るだけなので、実害は無い。
  6. NavMesh（`NavBounds_PipeCleaner`、z −100〜2500）。形を変えたら作り直す（CPU が `Find Path to Location Synchronously` を使っている）。
  7. PipeVolume（管の中にいるかを判定する箱）という名前の部品は、今のレベルには無い。ロボットの `CurrentPipeYaw` による管の切り替えは、別の方法で行っている。管の形を変えるなら、その判定で使う位置が変わらないかを確かめる。
  8. カメラ（下の計算）。
- **カメラ（SpringArm）の計算：**
  - 設定：支点はロボットの上 350（ロボットの中心 z 70 → 支点 z 420）、腕の長さ 700、下向き 28°、衝突あり（プローブ 60、Camera チャンネル）、遅れ（Lag）あり。
  - カメラの位置：後ろへ 618、上へ 329 で、z≈749。
  - **今の形**：天井 1600 まで 851 空く。壁ぎわ（ロボットが y=±1000）でも、その位置の天井は z 1100 なので当たらない。
  - **半円の例（本管 天井1200）**：
    - 道の中央では 1200−749 = 451 空く。
    - ロボットが壁ぎわ（y=±1000）にいると、その位置の天井は z 663 で、カメラ（749）より低い。プローブが当たって腕が縮む（カメラが支点の方へ寄り、真上に近い低い視点になる）。
  - **半円の例（枝管 天井800）**：中央でも 800−749 = 51 しか空かず、プローブ 60 より狭い。枝管にいる間、腕はずっと縮んだままになる。支点の高さを下げる（例 350 → 200）か、腕の角度を浅くする必要がある。

### 2. ロボットが管の壁を駆け上がる問題
- **再現を試みた（PIE、Lvl_PipeCleaner を直接起動、1秒ごとではなく毎フレーム記録）：**
  - 1P を真横へ押し続けた：y −1040（壁に接した位置）で止まった。z は 70 のまま。
  - 前と横へ斜めに押し続けた（継ぎ目・マンホールを通過）：z は 70 のまま。
  - 4台すべて（CPU を含む）を約20秒記録した：z はずっと 70.0。
  - **いまのビルドでは再現できなかった。**
- **理由：**
  - `BP_CleanerRobot` の Tick の最初で、`SetActorLocation(X, Y, Z=70)`（Teleport、Sweep なし）を毎フレーム行っている。
  - 動きは `FloatingPawnMovement`（重力なし、面の制約なし）。これだけだと、曲がった壁に押し付けたときに斜面に沿って上へ滑る（駆け上がる）作りになっている。それを、Tick で z を戻すことで止めている。
  - 以前の報告は、この z を戻す処理が入る前のものだった可能性がある（→ 朝に確認 12）。
- **対策の案**（今の「毎フレーム z を戻す」を、より確かな方法に置き換える場合）：
  - **A. 見えない壁（BlockingVolume）を、床の端（管の縦の壁）に沿って置く。**
    - 良い点：ロボットの処理を変えずに済む。曲がった壁に触れなくなるので、上に滑ることが起きない。
    - 心配な点：管の数だけ置く必要がある（本管4区間、枝管3本、マンホール）。マンホールの口や枝管の分かれ目で、すき間やでっぱりが出やすい。壁に付いた油（z 240）に届かなくなることがある。
  - **B. `FloatingPawnMovement` の面の制約（`bConstrainToPlane`、法線 Z、高さ 70）を使う。**
    - 良い点：動かす処理の中で高さが固定される。Teleport と違い、Sweep で当たりが正しく解決される。
    - 心配な点：地面の高さが違う場所（将来、段差や坂を作った場合）に対応できない。今は床がすべて z 0 なので問題ない。
  - **C. 今の Tick の z を戻す処理を残し、Teleport をやめて Sweep にする。**
    - 良い点：変更が小さい。
    - 心配な点：動いた後に位置を戻すので、1フレームの間は高い位置で描かれうる。当たった壁の中に押し戻されることがある。
  - **D. `CharacterMovement` に替え、重力をかけて、歩ける斜面の角度を小さく（例 30°）する。**
    - 良い点：曲がった壁は「歩けない斜面」になり、自然に止まる。
    - 心配な点：作り替えが大きい。CPU の動き・カメラ・当たり判定の調整がやり直しになる。
  - 私の案は B（変更が小さく、Sweep で正しく止まる）。

### 3. 汚れの配置の見直し
- **今の汚れ：** 122個、全部取ると 252点。そうじの時間の合計は 181秒。

| 種類 | 数 | 点数 | 時間 |
|---|---|---|---|
| 土砂（Sediment） | 40 | 1 | 1.0秒 |
| 油（Grease） | 44（うち14個は壁 z≈240） | 2 | 1.5秒 |
| ゴミ（Debris） | 26 | 2 | 1.5秒 |
| 木の根（Root） | 12 | 6 | 3.0秒 |

  - 本管に 98個。枝管3本に 8個ずつ。木の根は枝管に多い。
- **出発位置から見た偏り：**
  - 出発位置は、P1 (1200,−600)、P3 (1200,600)、P2 (11400,−600)、P4 (11400,600)。西の端に2人、東の端に2人。
  - 管を4つに分けた点数は、東+Y 81点、西+Y 65点、東−Y 58点、西−Y 48点。
    - 東側（P2・P4）が 139点、西側（P1・P3）が 113点。
    - 一番多い区域と少ない区域で 1.7倍の差がある。
  - 真ん中の枝管（x 6300、−Y、木の根3本）は、P1 と P2 から同じ距離にある。
- **60秒で1人が取れる点数（シミュレーション）：**
  - 速さ 600、汚れから 150 以内でそうじできる、点数÷（移動＋そうじの時間）が大きい順に取る。
  - 1人だけのとき：49〜52点（19〜27個）。
- **4人で取り合ったとき：**
  - 1人 40〜49点（「点数÷時間」の順に取る場合）、または 36〜43点（近い順に取る場合。ゲームの CPU はこちら）。
  - 残るのは 24〜51個（78〜92点）。**取り尽くされない**（そうじの時間の合計 181秒 に移動が加わり、4人×60秒 では足りない）。
- **改善の案：**
  1. 東西・±Y で対称に置く。各区域の点数を同じにする（例：4区域×約50点）。真ん中の枝管の木の根は、2人から同じ距離にあるので、1本ずつ両側の枝管に分ける。
  2. 総量を、4人で8割ほど取れる量に減らす（例：総そうじ時間を 181秒 → 120秒ほど。土砂と油を減らす）。最後まで取り合いが続き、終盤に取り尽くして引き分けになるのも防げる。
  3. 壁の油14個（z 240）を床に下ろすか、届く範囲かを確かめる（1 の対策 A にすると届かなくなる）。
  4. 木の根（6点）は、各プレイヤーから同じ距離に1本ずつ置く（今は西の +Y の枝管に4本が集まっている）。

### 朝に確認してほしいこと（追加分）
11. 管の天井を下げる試算値（本管 1250・350、枝管 1000・600）は、今のレベルと同じ値だった。別の値（もっと低くする）を意図していたか。
12. ロボットの壁の駆け上がりは、いまのビルドでは再現できなかった（Tick で z を 70 に戻している）。まだ起きる状況があれば、どの場面かを教えてほしい。

### 変更したアセット（作業6）
- なし（調査のみ。PIE で一時的に入力を書き換えたが、保存していない）

## 0.81 直近の作業（2026-09-27 夜・4）: 作業5 重機選択画面の調査（変更なし）

### 仕様書 02 の「2. 実装前の確認」6項目
1. **PadNav**：`WBP_Draft` には付いていない。
   - 構成：RootCanvas → MainBox(VerticalBox) → TxtHeader、Row(HorizontalBox) → Txt0〜Txt3。
2. **重機の名前を表示している部品**：`Txt0`〜`Txt3`（TextBlock、26pt、中央揃え、HorizontalBox の Automatic のスロット、Padding 14）。
   - `MainBox` の位置は、アンカー (0.5, 0)、Alignment (0.5, 0)、y=60、Size To Content オン。上部の中央に、4つが横に並ぶ。
   - 中身は `RefreshSlot` が毎フレーム書き換える。
     - 1行目：重機名
     - 2行目：路面との相性の記号（◎○△）
     - 3行目：選んだ人がいれば「Pn も選んだ」
     - カーソルが合っている重機は、文字の色を変えている。
   - `TxtHeader` には「PLAYER n の番　残り n 秒」と出る。
3. **選択の入力の経路**：
   - `BP_RacePC` の Enhanced Input（`IMC_Draft`）：
     - `IA_NavLeft`：Left、Gamepad_DPad_Left、Gamepad_LeftStick_Left
     - `IA_NavRight`：Right、Gamepad_DPad_Right、Gamepad_LeftStick_Right
     - `IA_Confirm`：Enter、SpaceBar、Gamepad_FaceButton_Bottom
   - NavLeft / NavRight は `GS.MoveCursor(±1)`、Confirm は `GS.ConfirmPick` → `ApplyPick(CursorIndex)`。
   - どちらも「今の手番 `PickOrder[CurrentTurn]` が自分か」を確かめてから動く。
4. **4台の重機の画面上の位置**：下の「座標」の節。
5. **ほかのプレイヤーが選んだ重機を選べなくする処理**：無い。
   - `ApplyPick` は `TakenByPlayer[重機]` を上書きするだけなので、同じ重機を何人でも選べる。
   - 表示は、名前の下の「Pn も選んだ」だけ（実際に 1人のときに「P3 も選んだ」「P4 も選んだ」が出ていた。`Saved/MinigameUI_Screens/race_h1_draft.png`）。
   - CPU は `BestFreeMachine` で、空いている重機のうち路面に強いものを選ぶ。
6. **CPU の手番**：演出は無く、すぐに決まる。
   - `StartTurn` で `PickOrder[CurrentTurn] >= NumHumanPlayers`（CPU）なら、その場で `AutoPickForCurrent` を呼ぶ。
   - 人間の手番は `PickTimeRemaining` が 0 になると、自動で選ばれる（`TickDraft`）。
   - 手番の順は `StartDraft` でシャッフルされ、重機選択はレースごとに行われる。

### 座標（1920×1080、ShowroomCam からの投影）
- カメラ：`Cam_Showroom`（タグ ShowroomCam）。位置 (1800, −6000, 470)、pitch −6°、yaw 180°。FOV 90（水平）、アスペクト 16:9 に固定（Constrain Aspect Ratio オン）。
- 重機のメッシュのローカルの境界を、アクターの変換で回してから投影した値（画面の左上が原点、単位 px）：

| 重機（アクター） | 左 | 上 | 右 | 下 | 中心 X | 上端 Y |
|---|---|---|---|---|---|---|
| ダンプトラック（Showroom_DumpTruck、×7） | 126 | 482 | 391 | 750 | 258 | 482 |
| ホイールローダー（Showroom_WheelLoader、×7） | 617 | 507 | 887 | 749 | 752 | 507 |
| ブルドーザー（Showroom_Bulldozer、×6） | 1009 | 517 | 1396 | 745 | 1202 | 517 |
| ロードローラー（Showroom_RoadRoller、×7） | 1407 | 486 | 1926 | 751 | 1667 | 486 |

- 境界の箱の中心を投影すると、X は 287 / 736 / 1184 / 1632 になる。人間1人のときのスクリーンショットでも、ほぼこの位置に映っていた。
- 名前プレート（350×80）を各重機の「真上」に置く場合、プレートの中心 X を上の「中心 X」に合わせ、下端を「上端 Y」より少し上（例：上端 Y − 20）にすると、上の段は y=380〜400 あたりになる。
  - 今の名前の Txt は y≈60〜220 にあり、重機からかなり離れている。
- **ロードローラーの右端は 1926 で、画面の外へ 6px はみ出す。**
- **注意（人間が2人以上のとき）**
  - 重機選択の3D画面は、プレイヤーごとの分割画面それぞれに映る。しかもアスペクト固定のため、左右に黒い帯が入る。例：2人のとき、上下に 960×540 の絵が2つ並ぶ（`race_h2_draft.png`）。
  - 一方、`WBP_Draft` は全員共通の1枚（AddToViewport）。そのため、画面全体の座標に置いた名前プレートは、2人以上のときは重機の上に来ない。
  - 分割画面の中の座標は、表の値を「倍率 s = min(分割画面の幅/1920, 高さ/1080)」で縮めて、分割画面の中央に寄せたものになる。

| 人数 | 分割画面 | 絵の位置と倍率 |
|---|---|---|
| 1人 | そのまま | 表の値のまま |
| 2人 | 上下（1920×540） | 各画面の x=480〜1440、s=0.5 |
| 3人 | 上が1P の全幅、下の段が左右に2つ | 上の段：x=480〜1440、s=0.5。下の段：各 960×540、s=0.5 |
| 4人 | 4分割 | 各 960×540、s=0.5 |

### 朝に確認してほしいこと（追加分）
9. 重機選択で同じ重機を何人でも選べる（選べなくする処理が無い）。仕様書 02 の 5番の決定に使ってほしい。
10. 人間が2人以上のとき、重機選択の3D画面が分割され、全員共通の名前プレートと位置が合わない。重機選択の間だけ分割画面をやめる（1画面にする）か、プレートをプレイヤーごとにするか、決めてほしい。

### 変更したアセット（作業5）
- なし（調査のみ）

## 0.80 直近の作業（2026-09-27 夜・3）: 作業4 レースの UI（仕様書 SourceArt/UI/MinigameUI の 01・04の4章・05）

### 結果：完了
- スクリーンショットは `Saved/MinigameUI_Screens/`（PIE の別ウィンドウ 1914×994 で撮影。タイトルバーの分だけ 1920×1080 より小さい）。

### 実装前に調べたこと
- テクスチャ：`Import_MinigameUITextures.py` で26枚を取り込んだ。サイズはすべて registry と一致した。
  - `T_PipeCleanerBG` は既存のものを上書きした。`T_RaceIntroBG` と `T_MinigameResultBG` は新規。
- `FieldOrder`：StartGame で設定される。実際に走った順は アスファルト → じゃり → どろ → ゆき で、仕様どおり。
- `SpeedMul` の実測値（CDO）。◎＝その路面で最も速い、×＝最も遅い。どの路面も、最速と最遅が1台ずつに決まった。

| 重機 | アスファルト | じゃり | どろ | ゆき |
|---|---|---|---|---|
| ダンプ | 1.00 ◎ | 0.88 | 0.72 × | 0.84 |
| ロードローラー | 0.84 | 1.00 ◎ | 0.78 | 0.78 × |
| ブルドーザー | 0.76 × | 0.86 | 1.00 ◎ | 0.92 |
| ホイールローダー | 0.88 | 0.82 × | 0.84 | 0.96 ◎ |

- 仕様 01 の 2.3 の各場面に当たる処理（`GM` は BP_GM_RaceTest、`GS` は BP_GS_Race）：
  - 説明画面：`GS.IntroActive`
  - 重機選択：`GS.DraftActive`（重機選択はレースごとにある）
  - カウントダウン：`GM.StartRace` から `CountdownWidget` が有効な間
  - レース中：`GM.RaceStarted`
  - 終了：`GM.EndRound` で `RaceStarted` が false になる
  - リザルト：`GS.ResultActive`
- スタートの文字を出す仕組み（仕様 05 の第0段階）：
  - 表示の流れ：`GM.HandleCountdownTick` → `BP_VehicleBase.ShowCaption` → `WBP_RaceCaption.ShowCaption(Message)`
  - `WBP_RaceCaption` の構成：RootCanvas → CaptionOverlay（画面いっぱい）→ CaptionText
  - `BP_GoalTrigger` も、同じ `ShowCaption` で順位（例「2い」）を出している。つまり、スタート以外の表示にも使われている。
  - 透け具合と消え方：不透明度 0.7。1.5秒たったら、Tick の中で 0.5秒かけて薄くし、最後に Collapsed にする。
  - プレイヤーごとに1つずつ（`AddToPlayerScreen`）。PadNav は付いていない。

### 作ったもの・変えたもの
- **全員共通の HUD `/Game/UI/WBP_RaceCommonHUD`（新規）**
  - 構成：RootCanvas → Content → Img_Course / Txt_CourseNo / Img_Time / Txt_TimeRemain（位置は仕様書の表どおり）。
  - Tick で次をする：
    - 表示する条件：RaceStarted かつ、ResultActive・DraftActive・IntroActive のどれでもない。それ以外は Content を Collapsed にする（ウィジェット本体は隠さない）。
    - コースの画像：FieldSurface で選ぶ。
    - 数字：Round＋1。
    - 残り時間：Ceil(RaceTimeRemaining) を整数で出す。
  - `BP_GM_RaceTest.StartGameFlow` の中で、InfoWidget の直後に1回だけ `AddToViewport`（ZOrder 5）で追加する。
- **ポイントプレート `/Game/UI/WBP_PlayerPlate`（新規・両ミニゲーム共通）**
  - 構成：SizeBox(294×100) → Canvas → Img_Plate / Txt_Score（189, 54, 80×28）。
  - 関数 `SetPlate(PlayerIndex, Score)`：配列 `PlateTextures` からそのプレイヤーの色を選ぶ。
- **`WBP_RaceHUD`（既存、プレイヤーごと）**
  - `TxtRating`（相性の文字）と `TxtCount`（残り時間）を Collapsed にした。
  - `CornerCanvas` を追加し、その中に、左上用の組（Plate_L / Img_Affinity_L）と右上用の組（Plate_R / Img_Affinity_R）を置いた。
  - 関数 `UpdateCorner` を Tick の最後で呼ぶ。中身は次のとおり。
    - プレートには、`GS.Points[PlayerIndex]` を出す。
    - 相性バッジは、車の CurrentSpeedMul が「その路面の最速値−0.001」以上なら とくい、「最遅値＋0.001」以下なら にがて、それ以外は ふつう。
      - 最速値・最遅値は `SurfaceBest` / `SurfaceWorst`（値は `Tools/UI/race_affinity.py` が CDO から書き込む。SpeedMul を変えたら再実行する）。
      - 同じ重機を複数のプレイヤーが選べるので、場にいる車だけでは比べられない。そのため、4台の値の表を使う。
    - 左右の判定：分割画面の左上の点を画面の座標（LocalToViewport の PixelPosition）に直し、X が画面の幅の半分以上なら右側とする。右側なら右上の組を、左側なら左上の組を見せる。
- **`WBP_RaceInfo`**：`TxtRound`（「3回戦中 N回目」）、`TxtField`（路面の名前）、`PointsRow`（全員の点数）を Collapsed にした（削除はしていない）。
- **`WBP_RaceCaption`（スタートの表示）**
  - `Img_Start`（T_Race_Start、480×127、中央、初期値は Collapsed）を CaptionOverlay に追加した。
  - `ShowCaption` の中で、Message が「スタート」のときだけ `Img_Start` を出して文字を隠す。それ以外（順位の字幕など）は、今までどおり文字を出して画像を隠す。
  - 表示・不透明度・消え方のノードの対象を CaptionText から CaptionOverlay に替えた。仕組みと値は変えていない。
- **`BP_GS_Race`**：関数 `ComputeFinalRanks` を追加した（`FinalRanks` にプレイヤーごとの最終順位 0〜3 を入れる）。
  - 決め方は `FinishMiniGame` と同じ：合計点 → 最後のレースの着順 → くじ。
- **`WBP_RaceResult`**
  - `ResultBoard`（C++ の旧ボード）と、旧 BgImage・TxtTitle・TxtP1〜4 を Collapsed にした。
    - ResultBoard は、実行中に自分を HitTestInvisible に戻して、順位の文字「4い」が透けて見えていた。そのため Tick でも毎フレーム Collapsed にしている。
  - `Img_ResultBG`（T_MinigameResultBG）を画面いっぱいに置き、各行に Ov_Rank / Ov_Player / Ov_Score / Img_Lot を置いた。
    - 位置は背景に対する割合（アンカー）で指定したので、16:9 でない画面でも背景とずれない。
  - Construct の流れ：`ComputeFinalRanks` → `MarkLotTies` → 各行に「NP」（CPU なら「（CPU）」を付ける）、「N てん」、くじバッジ（DecidedByLot）を入れる。
- **`BP_GM_RaceTest`**
  - (a) の Branch（§0.79）。
  - WBP_RaceCommonHUD の追加。
  - リザルト画面の AddToViewport の ZOrder を 0 → 100 にした。
- **使ったツール**：`Tools/UI/mgui.py`（UMG の配置）、`Tools/UI/race_affinity.py`。

### 確かめたこと（人間1人・2人・3人・4人）
- 全員共通の HUD：
  - 1つだけ出る。重機選択とリザルトでは出ない。
  - カウントダウン中は 35 のまま止まる（コース表示は次の路面になっている）。
  - コースの数字と路面は、4レースとも正しかった。
- プレートと相性バッジ：各プレイヤーの画面に1つずつ、プレイヤーの色で出た。4人のときは、右側の2画面では右上に出た。
  - 相性バッジは、1人のときの2レース（ブルドーザー×アスファルト＝にがて、ロードローラー×じゃり＝とくい）で表と一致した。
  - 2〜4人のとき（アスファルト）も、4種の重機すべてで一致した。
- 人間3人のときの分かれ方：1P が上の段いっぱい、2P が左下、3P が右下。
  - 右上の角にプレートを置いたのは 3P だけ（右下の画面の右上）。
  - 画面全体の右上の角には、何も置かれない（1P の画面が全幅なので、左上に置かれる）。
- スタートの画像：画面の中央に1つ出る。文字は同時に出ない。透け具合 0.7 と、1.5秒＋0.5秒で消える点は今までどおり。消えたあとは Collapsed になる。
  - 順位の字幕（例「2い」）は、今までどおり文字で出る。
  - スタートの瞬間の画面は、1人のときだけ撮った。2〜4人のときも、同じウィジェットが各画面に1つずつ出る仕組み（撮影はしていない）。
- リザルト：
  - 行・順位・プレイヤー表記・てん が背景の枠に収まった（`race_h4_result.png`）。
  - 同点で最後のレースの着順もない状態を作ると、くじバッジが同点の3行に出た（`race_result_lottery_badges.png`）。
- 数字が枠からはみ出していないこと、画像の角に四角い枠が出ていないことを、スクリーンショットで確認した。

### 気づいたこと（朝に確認してほしいこと・追加分）
6. 人間の数より少ない人数分しかプレートが出ないため、CPU の点数はレース中どこにも表示されなくなった（`WBP_RaceInfo` の全員の点数を Collapsed にしたため）。これでよいか。
7. レースのくじバッジが出るのは、最後のレースで着順が付かなかった場合だけ。レースは時間切れでも全員に着順が付くので、実際のプレイではまず出ない。
8. 3人のときの右上の角：画面全体の右上の角にはプレートが来ない（上の画面は 1P の全幅）。この置き方でよいか。

### 変更したアセット（作業4）
- 新規：`/Game/UI/WBP_RaceCommonHUD`、`/Game/UI/WBP_PlayerPlate`
- 新規（取り込み）：`/Game/UI/Minigame/` の T_* 23枚、`/Game/UI/T_RaceIntroBG`、`/Game/UI/T_MinigameResultBG`
- 上書き（取り込み）：`/Game/MiniGames/PipeCleaner/UI/T_PipeCleanerBG`
- 変更：`/Game/UI/WBP_RaceHUD`、`WBP_RaceInfo`、`WBP_RaceCaption`、`WBP_RaceResult`、`/Game/Blueprints/BP_GS_Race`（ComputeFinalRanks・FinalRanks・ScratchRank）、`BP_GM_RaceTest`（CommonHUD の追加・リザルトの ZOrder）

## 0.79 直近の作業（2026-09-27 夜・2）: CPU の時間切れの修正（(a)＋(c)）、ヒントの数値照合、作業3（障害物を大きくする案）

### 修正1：CPU の時間切れ（(a) と (c)。(b)(d) はしていない）
- (a) 残り時間はカウントダウンが終わってから減らし始める（4コース共通）。
  - 変更は `BP_GM_RaceTest` の EventGraph。`Tick → HandleCountdownTick → TickRace` の間に `Branch(IsValid(CountdownWidget))` を入れ、false のときだけ `TickRace` を呼ぶ。
  - `CountdownWidget` は、カウントダウン中だけ有効になる。`StartRace` から、同じフレームの中で作られる。そしてカウントダウンが 0 になったら、`HandleCountdownTick` が外して None にする。
  - カウントダウン中は `RaceTimeRemaining` が 35 のまま止まる（仕様書 01 の 2.3 と一致）。
  - 実測では、タイマーが減り始めてから CPU が動き出すまでが 3.2秒 から 0.23秒 に縮んだ。
- (c) 関門Bの手前で CPU を早めに左へ寄せる（泥・砂利）。
  - `AvoidHint_*_2`：(6650, C+2868, yaw 42.4, SafeOffset 0) → (6250, C+2500, yaw 42.74, SafeOffset +1400)。車の中心 X 5000 で発動する。
  - `AvoidHint_*_3`：SafeOffset を +1400 → +1600。
  - `Tools/Race/course_s_items.py` の HINTS も更新した。
- 修正後の確認：人間1人・CPU3人で5シリーズ。泥・砂利の S字は計10レース（CPU 30走）。
  - 時間切れは 1回（シリーズ5の砂利の P4。X 9553 までで時間切れ）。途中で3秒以上止まった場面は 0回。
  - ほかの29走はすべて時間内。遅い走りは 29.0 / 29.2 / 31.1 / 32.0 / 33.9 / 34.3秒（タイマー開始から。カウントダウンは含まない）。
  - 結果は `Saved/race_course/s_check_fix_1..5.json`。
  - 修正前（§0.78）は27走中3回が時間切れで、うち1回は関門Bでの詰まりだった。

### 修正2：ヒントの数値の照合
- アスファルト・雪の16個：「SafeOffset＋中心 Y」が SafeY と一致した（16/16）。
- 泥・砂利の元の16個（S字にする前）：
  - 泥は `mud_before_s.json` の SafeY と、8/8 一致した。
  - 砂利は `widen_backup.json` の拡幅前の SafeY を拡幅の式（26000＋(SafeY−9000)×2）で換算した値と、8/8 一致した。
- いまの泥・砂利の6個は S字用に置き直したもので、SafeY は使っていない（古い値のまま残っている）。

### 岩の向き
- S字の岩14個は 0° のまま（指示どおり）。

### 作業3：障害物を大きくする案（レベルとアセットは変更していない）
- 計算は `Tools/Race/obstacle_plan.py`、結果は `Saved/race_course/obst_plans.json`。
- 上面図は `Saved/race_course/obst_A.png` / `obst_B.png` / `obst_C.png`（今のレベルは `obst_now.png`）。
- 車の幅は300（当たり判定 700×300）。「比」は、そのすき間の幅を車の幅で割った値。
- 難しさは「各列で通れるすき間の幅」で比べた。

**道幅を広げる前と今（直線コース、各列の通れるすき間）**

| 列 X | 広げる前 | 今 |
|---|---|---|
| 3000 / 9600 | 814・429・814（最大 2.71倍） | 1714・1029・1714（5.71倍） |
| 5200 / 7400 | 814・1414（4.71倍） | 1714・2914（9.71倍） |
| 5800 / 7800 | 2014（6.71倍） | 4114（13.71倍） |

今は、広げる前の約2倍の余裕がある。

**直線コース（アスファルト＝ひび割れ、雪＝雪の山）**
- 置き方：列の X は今のまま。すき間の中心を、広げる前の位置（今の半分）に置く。すき間以外は、障害物を横にだけ伸ばしてふさぐ。
- 雪も、アスファルトと同じすき間の形にする。雪の山を回転させない（向き 0°）。雪だるま（動く障害物）は今のまま。
- すき間の中心を今の位置（2倍）にした案も試した。列と列の横のずれが2倍になり、CPU のハンドルでは曲がりきれなかったので、採らなかった。
- この置き方では、CPU のスタート位置とヒントの横の位置も、広げる前の位置（今の半分）に戻す必要がある。

| 案 | すき間（列 3000 / 5200 / 5800） | 最大の比 | 障害物の大きさ（横の倍率） | CPU（9通り） |
|---|---|---|---|---|
| A 広げる前と同じ | 814・429・814 / 814・1414 / 2014 | 2.71〜6.71 | 真ん中 ×1.0、両側 ×7.0〜9.3 | 接触なし |
| B 少し難しい（すき間×0.9） | 733・386・733 / 733・1273 / 1813 | 2.44〜6.04 | ×1.4〜9.9 | かするだけ（めり込み 最大12〜14） |
| C 少しやさしい（壁側のすき間を外へ25%広げる） | 1018・429・1018 / 1018・1768 / 2518 | 3.39〜8.39 | ×1.0〜9.3 | 接触なし |

- C で、すき間をその中心から広げると、間の障害物（幅171）が消えて1本の広いすき間になる。そこで C は、壁側のすき間だけを外側へ広げた。
- 雪の横の倍率は、A が ×0.62〜5.79、B が ×0.85〜6.15、C が ×0.62〜5.79。

**S字のコース（泥・砂利）：関門を大きな岩3個にする**
- 小さな岩7個の列に代えて、関門ごとに大きな岩3個を置く。
- 岩の間は150空ける。車（幅300）は通れない。内側の壁との間も150空ける。
- 岩の向きは道の向きにそろえる。大きさは縦横とも同じ倍率にする。

| 案 | 外側のすき間 | 比 | 岩の倍率 | 岩の中心（泥、X, Y） | CPU のヒント（発動する車の中心 X → SafeOffset） | CPU（9通り） |
|---|---|---|---|---|---|---|
| A | 1400 | 4.67 | ×4.87（838×984） | 関門A (3071,16145) (3670,15183) (4269,14221)／関門B (9429,16855) (8830,17817) (8231,18779) | 800→−1700、5300→+1700、6400→+1700 | 接触なし（壁まで最小362） |
| B | 1200 | 4.0 | ×5.2 | 関門A (3088,16117) (3723,15098) (4357,14079)／関門B (9412,16883) (8777,17902) (8143,18921) | 800→−1800、5300→+1800、6400→+1800 | 接触なし（壁まで最小262） |
| C | 1800 | 6.0 | ×4.21 | 関門A (3036,16202) (3564,15353) (4092,14504)／関門B (9464,16798) (8936,17647) (8408,18496) | 800→−1500、5300→+800、7200→+1500 | 接触なし（壁まで最小569） |

- 砂利は Y に +12000。
- A のすき間（1400）は、広げる前の直線コースで最大のすき間の中央の値（1414）に合わせた。
- すき間を 800 や 640 にすると、CPU が外側の壁ぎわを通ることになり、関門の岩にぶつかった（シミュレーション）。
- A・B・C のどれでも、S字を直線で近道できる線は0本（今のレベルと同じ）。
- 900 の速さでゴールまで 18.2〜19.7秒 と見込まれる（カウントダウンを除く）。

**シミュレーションの前提**
- 車はゲームと同じハンドルの式で動かす。ヒントは箱に入った瞬間に目標が切り替わる（ゲームの OnBeginOverlap と同じ）。
- 当たりは長方形どうしの重なりで判定した。
- スタート位置は −300 / +300 / +900（直線コースはその半分）、速さは 900 / 1100 / 1600。
- 今のレベル（今の障害物と今のヒント）で同じシミュレーションをすると接触0で、実際の走りと合っている。
- 車どうしの押し合い、減速、雪だるまは入っていない。

### 朝に確認してほしいこと（追加分）
4. 修正後も時間切れが1回残った（砂利、CPU 30走中1回）。止まったのではなく遅かっただけなので、作業は止めずに進めた。対策が要るか。
5. 作業3の直線コースの案は、CPU の走る位置（スタートとヒント）を道幅を広げる前の位置に戻すことが前提。道が広がったのに走る場所は同じ、になってよいか。

### 変更したアセット（この節）
- 修正1 (a)：`/Game/Blueprints/BP_GM_RaceTest`（EventGraph に Branch と IsValid と CountdownWidget の読み取りを追加）
- 修正1 (c)：`/Game/Maps/Lvl_RaceTest` の `AvoidHint_Mud_2/3`・`AvoidHint_Gravel_2/3`
- 作業3：変更なし（ツールと画像のみ）

## 0.78 直近の作業（2026-09-27 夜）: 重機レース 第3段階B（パート1の小修正4件＋S字）— CPU の時間切れで全作業を停止

### 状況
- パート1（4件）：完了・確認済み。
- パート2（S字）：泥・砂利とも作った。当たり判定・カメラ・つなぎ目の確認は通った。
- CPU の完走の確認が通らなかった。S字のコースで CPU 27走中3回が時間切れになり、そのうち1回は関門Bの岩で詰まった。
- 夜の指示「S字の確認のどれかが通らなかったら全部の作業を止める」に従い、ここで止めた。作業3（障害物を大きくする案）と作業4（レースUI）は手を付けていない。
- レベル `Lvl_RaceTest` は、泥・砂利とも S字にした状態で保存してある。元に戻す手順は下の「元に戻すとき」を参照。

### パート1：小修正4件（完了）
1. 同点のくじ引き
   - `BP_GS_Race` と `BP_GS_PipeCleaner` に `LotNumbers`（float 配列）と `DecidedByLot`（bool 配列）を追加。関数 `DrawLots` と `MarkLotTies` も追加した。
   - くじはミニゲームの開始時に1回引く（レースは StartGame、下水道管は InitScoring）。
   - 下水道管の `IsBetterThan` は、スコア → 時間 → くじの順で比べる（以前の「番号の小さい方」をくじに置き換え）。
   - レースの時間切れの順位（`ForceFinishRemaining`）は、X → くじの順。X の比較は NearlyEqual（0.5）で、変数 `ForceBestIdx` を追加。
   - レースの最終順位（`BP_GM_RaceTest.FinishMiniGame`）は、合計点 → 最後のレースの着順 → くじの順。
   - `DecidedByLot` は、最終順位をくじで決めたときだけ、同点グループ全員を true にする。MinigameFinalOrder には入れていない。UI もまだ無い。
   - 確認：人間4人が何もしない状態で、各ミニゲーム5回ずつ試した。
     - レースの1位は P4、P1、P2、P4、P2。下水道管の1位は P2、P1、P2、P1、P1。どの回も順位がくじの小さい順と一致した。
     - `by_lot` は、下水道管がすべて true、レースがすべて false。
   - レースの合計点をわざと同点（10,10,10,10）にした試験：最終順位 [4,2,3,1] は最後のレースの着順 [3,1,2,0]+1 と一致した。くじの順（3,1,4,2）ではない。`by_lot` はすべて false。
   - 試験のために書き換えた値は元に戻した。
2. `Lvl_RaceTest` のスタート・ゴール・レーンの線 11本
   - Z スケールを 0 → 0.01 にした（NoCollision はそのまま）。
   - 泥・砂利のゴール線を動かした後も 0.01 のままであることを確認した。マップチェックは 0/0。
3. `M_CleanerRobot`（MI_RobotBody_P1〜P4 の親）
   - Used with Nanite をオンにした。色は変わっていない（スクリーンショットで確認）。
   - この親を使う MI は P1〜P4 の4つだけ。
4. CastFailed に赤い PrintString（画面とログ、10秒）を17か所に付けた。流れは変えていない。
   - `BP_GM_RaceTest`：EventGraph（GS_Race／GameInstance）、ReportResult（GI）、EndRound・EnsurePlayer・SpawnVehicleForPlayer（BP_RacePC）
   - `BP_GoalTrigger`（GS_Race）
   - `BP_RacePC` ×3（GS_Race）
   - `BP_VehicleBase`（PlayerController）
   - `BP_CleanerRobot`（PC、GS_PipeCleaner）
   - `BP_Dirt_Base`（GS）
   - `BP_GM_PipeCleaner`（GS、GI）
   - `WBP_RaceIntro`（GS）
   - 付けていないもの：表示だけのウィジェットの Cast、孤立した CleanerRobot の Cast、重機かどうかを見分けるための Cast。

### パート2：S字（途中で停止）
- ステップ1：新しい BP `/Game/Blueprints/BP_RaceCourse` を作った。
  - 中身：スプライン CenterLine／WallL／WallR、関数 `GetCenterAtX(X)→CenterY, RoadYaw`、`BuildAlong`（スプライン沿いに SplineMesh を並べる）、コンストラクションスクリプト。
  - 4コースに1つずつ置いた：`RaceCourse_Asphalt/Snow/Mud/Gravel`、位置 (0,C,0)、タグは路面名。
- ステップ2：CPU の式を変えた。
  - `BP_VehicleBase` に Course・TargetOffset・CourseCenterY・CourseRoadYaw と `SetTargetOffset` を追加。
  - ハンドル = (CenterY+TargetOffset−Y)×Gain − NormalizeAxis(Yaw−RoadYaw)×Damp。
  - `SetCPU` は TargetOffset = Y − CenterY。`SpawnVehicleForPlayer` がタグで Course を渡す。
  - `BP_AvoidHint` に SafeOffset を追加し、SetTargetOffset を呼ぶようにした。
  - レベルの32個のヒントを SafeOffset = SafeY − C で移した。
- ステップ3：アスファルト・雪の走りを変更前後で比べた（CPU の速さの乱数を 0.9 に固定）。
  - 変更前と変更後の位置の差は最大 670。ただし変更前どうしでも、2回走らせると 388〜576 ずれる。
    - 原因：開始が実時間の瞬間で決まり、最初に動くフレームが 0.1〜0.2 ずれる。それが車どうしの接触で大きくなる。
    - 固定フレームレートでも直らなかった（試して元に戻した）。
  - 代わりに、実機で「式の中身」を確かめた。CPU 17,973 フレームすべてで CenterY が C そのもの、RoadYaw が 0 だった。直線では式が変更前と同じになる。
  - 変更前後の差は、変更前どうしの差と同じ大きさなので、移し方の誤りではないと判断した（→ 朝に確認 1）。
- ステップ4：泥と砂利を S字にした。
  - CenterLine 51点（302 間隔）、壁は中心から ±2425 の平行曲線、SplineMesh 200本（路面・アーチ・左右の壁）。
  - 岩は14個（8個を動かし、6個を複製）。ヒントは3個に減らし、道幅いっぱいの箱を道の向きに回した（残りは削除）。
  - 旧 Road・Wall_L・Wall_R・Arch を削除。ゴール側6個を Y +5000 に動かし、FieldBox を広げた。
- 制限時間：`BP_GS_Race.RaceTimeLimit` を 25 → 35 にした。ほかに書き換えている所は無い（読んでいるのは BeginRaceTimer の Get だけ）。GraceSeconds は変えていない。
- 確認の結果：
  - 当たり判定（`race_s_check.wall_sweep`）：泥・砂利とも合格。
    - 13か所で、車を道の中心から左右の壁へスイープさせた。車の角は、壁の内側の面の 4〜10 手前で止まった（すり抜けなし）。
    - 上にスイープさせると z 1830 でアーチに止まった。
  - カメラ（`cam_probe`、35の姿勢）：泥・砂利とも合格。
    - 壁を背にするとアームが 1200 → 382〜387 に縮み、カメラは壁の面から 24〜29 で止まった。
    - ニアクリップ面の余裕は最小 31。支点からカメラまでの線は、どの姿勢でも壁を通り抜けていない。
    - トレースを止めたのは `BP_RaceCourse`（曲げた壁）自身。
  - つなぎ目：コースの中からのスクリーンショット（直線部と曲がり角）と上からの図で、すき間や光漏れは無かった。
  - CPU の完走：不合格。人間1人・CPU3人で、S字のレースを合計9回（CPU は27走）。時間は GO（CPU が動き出した時点）からの秒数。
    - 泥（石・砂利がまだ直線だったとき）3回：全員完走。GO からの時間は 11.6〜22.4。
    - シリーズ1：砂利 14.1 / 15.8 / 19.2、泥 14.7 / 16.0 / 17.1。
    - シリーズ2：砂利 12.7 / 15.1 / 30.5、泥 17.1 / **時間切れ** / **時間切れ**。
      - P3 は関門Bの左端の岩（8368, 18560）の手前、(7903, 18489) で 6.2秒と 5.5秒止まり、X 7910 まで。P4 は X 9053 まで。
    - シリーズ3：砂利 15.9 / 20.8 / **時間切れ**（X 10927 まで）、泥 13.7 / 15.2 / 30.1。
    - 3回目のレースでは時間切れぎりぎり（33.3 と 33.8、タイマー開始から）もあった。
    - 直線のコース（アスファルト・雪）の CPU は、どれも GO から 24.5 以内に完走した。
  - 考えられる原因（調べただけで、何も直していない）：
    1. 制限時間の中にカウントダウンが入っている。
       - タイマーはカウントダウンの前から減り、CPU が動き出すのはその 3.2秒後。実際に走れるのは 35 − 3.2 = 31.8秒で、時間切れの車はちょうど GO から 31.8 で止められていた。
       - これは S字以前からの仕様。
    2. S字はスタートからゴールまでの道のりが 13195 で、直線の 11600 より 13.8% 長い。遅い CPU は直線でも 24秒台かかるので、S字では 31.8秒ぎりぎりになる。
    3. 関門Bでの詰まり。
       - 設計のシミュレーション（`s_design.py sim`）では、岩との間は最小 565 空くはずだった。
       - 実機では、ヒント3（SafeOffset +1400）で左へ寄り切る前に左端の岩の角に当たった。
       - シミュレーションは1台だけで、速さ一定。3台が同じ SafeOffset に集まって押し合うことと、泥の減速は入っていない。

### 元に戻すとき
- 泥：`Saved/race_course/mud_before_s.json`。砂利：`gravel_before_s.json`。
  - どちらも元の Road・Wall・Arch・ゴール側・岩8個・ヒント8個・FieldBox の位置・スケール・マテリアル・SafeOffset が入っている。
- 変更後の値は `s_items_Mud.json` と `s_items_Gravel.json`。
- S字をやめるだけなら：`RaceCourse_Mud/Gravel` の bBuildMeshes を false にし、`course_place.place_all()` で直線に戻す。そのうえで上の json から削除したアクターを置き直す。

### 作ったツール
- `Tools/Race/course_place.py`
  - `make_s(surf, mat)`：初回は壁のスプラインが 2点に戻されるので、自動で書き直してもう一度組み直す。
- `Tools/Race/course_s_items.py`：S字に合わせてゴール側・岩・ヒント・FieldBox を動かす。
- `Tools/Test/race_s_check.py`
  - レース中に毎フレーム、車の角と壁の内側の面との正確な距離、止まった時間、Z を記録する。
  - `wall_sweep`、`cam_probe`、`auto_series(n)`（盤面から自動でレースを n 回繰り返す）。
- `Tools/Test/pie_status.py`：PIE の状態を1秒ごとに `Saved/race_course/pie_status.txt` に書く（ホストのシェルで待つため）。
- 結果：`Saved/race_course/s_check_g_1..3.json`、`s_check_series3.json`、`traj_*.json`、`shadow_after1.json`。

### 朝に確認してほしいこと
1. アスファルト・雪の変更前後の比較
   - 位置は最大 670 ずれた。ただし、変更前どうしでも 388〜576 ずれるので、差の大きさで「同じ」とは言えない。
   - 代わりに、式の入力が変更前と同じになることを実機の値で確かめて進めた。この判断でよいか。
2. CPU の時間切れの直し方。どれにするか。
   - (a) タイマーをカウントダウンの後から減らし始める（BP_GS_Race の BeginRaceTimer の開始時刻を変える。直線コースにも効く）。
   - (b) 制限時間をさらに延ばす（例 38〜40秒）。
   - (c) 関門Bのヒントを手前に移す、または SafeOffset を +1600 にして、早めに寄せる。
   - (d) S字の横ずれ（5000）を小さくする。
   - 私の案は (a)＋(c)。(a) だけでも、時間切れ3回のうち2回（GO から 31.8 で止められた分）は時間内に入る見込み。ただし関門Bの詰まりは (c) が無いと残る。
3. 岩の向き：S字の岩14個は向きを 0° に揃えた。以前はランダムな向きだった。見た目のためにランダムに戻すか。

### 手を付けていない作業（夜の指示の「全部止める」に従った）
- 作業3（障害物を大きくする案）、作業4（レースUI）、作業5（重機選択画面の調査）、作業6（下水道管の改修の設計案）、作業7（下水道管のUI）、作業8（効果音の場所の調査）、作業9（通しテストプレイ5回）。
- 作業3・5・6・8は変更をしない調査で、S字の結果とは切り離せる。止める決まりを緩めてよければ、すぐに始められる。

### 変更したアセット（作業ごと）
- パート1-1（くじ）：`/Game/Blueprints/BP_GS_Race`、`BP_GM_RaceTest`、`/Game/MiniGames/PipeCleaner/…/BP_GS_PipeCleaner`
- パート1-2（線の Z スケール）：`/Game/Maps/Lvl_RaceTest` の線11本
- パート1-3（Nanite）：`M_CleanerRobot`
- パート1-4（CastFailed のログ）：`BP_GM_RaceTest`、`BP_GoalTrigger`、`BP_RacePC`、`BP_VehicleBase`、`BP_CleanerRobot`、`BP_Dirt_Base`、`BP_GM_PipeCleaner`、`WBP_RaceIntro`
- パート2（S字）
  - 新規：`/Game/Blueprints/BP_RaceCourse`
  - 変更：`BP_VehicleBase`（CPU の式・Course・SetTargetOffset。以前の ShowGoalCelebration の Pawn Ignore も含む）、`BP_GM_RaceTest`（SpawnVehicleForPlayer で Course を渡す）、`BP_AvoidHint`（SafeOffset）、`BP_GS_Race`（RaceTimeLimit 35）
  - レベル `Lvl_RaceTest` の変更
    - RaceCourse を4つ追加
    - ヒント32個の SafeOffset を設定（泥・砂利の分は、その後3個ずつに減らした）
    - 泥・砂利の旧 Road・Wall_L・Wall_R・Arch とヒント5個ずつを削除
    - 岩を6個ずつ追加
    - ゴール側6個・岩・ヒント・Field を移動（前後の座標は `Saved/race_course/s_items_*.json`）
- `Config/DefaultEngine.ini` は、固定フレームレートを試した後、バックアップから元に戻した（差分なし）。

## 0.77 直近の作業（2026-09-26）: 重機レース 第3段階A（S字の設計案のみ、何も作っていない）

- 設計の計算は `Tools/Race/s_design.py`（ホスト側の Python）。
  サブコマンド：`stats`、`lines`（近道の数）、`check`、`robust`（障害物を±100ずらして近道を数え直す）、`sim`（CPU の走り）、`draw`。
  上面図は `Saved/race_course/s_design_Mud.png` と `s_design_Gravel.png`。
- 案の中身：
  - 障害物は岩を14個。関門A（X 4000、道の中心からのずれ d −300〜+2100、1つ目のカーブの内側）に7個、関門B（X 8500、d −2150〜+250、2つ目のカーブの内側）に7個。
  - ヒントは SafeOffset（道の中心からの横のずれ）で持つ。車の中心 X が 800 で −1400、5400 で 0、6400 で +1400 に切り替える。
  - CPU のハンドル = Clamp((CenterY(X)+TargetOffset−Y)×SteerGain − (Yaw−RoadYaw(X))×YawDamp, −1, 1)。
- 懸念：
  - S字の区間は道が長くなり、CPU のゴールまでの時間が約25%延びる。今の制限時間（約25秒）では時間切れが増える見込み。
  - カーブの内側 1800 を通る道筋は半径 1128 になり、最高速のままでは曲がれない（中心線なら 2928）。

## 0.76 直近の作業（2026-09-26）: ゴールした車の当たり判定 ＋ ミニゲームのエラーチェック（調査のみ）

- `BP_VehicleBase::ShowGoalCelebration` の先頭に処理を追加：`GetComponentsByClass(PrimitiveComponent)` → ForEach → `SetCollisionResponseToChannel(Pawn, Ignore)`。
  ゴールした時とタイムアウトの両方の経路がここを通る。ほかのチャンネルは不変。
  - `Tools/Test/race_series.py`：毎フレーム「ゴール済み=Ignore／未ゴール=Block」を検査する。3回×4レースで違反は0件。
  - CPU の時間切れは36回中2回。どちらもふさがれたのではなく、遅くて時間内に届かなかった（1回は位置を記録していないため原因は不明）。
- 重機選択画面のカメラは BP_RaceCamera ではない。タグ `ShowroomCam` の CameraActor で、位置 (1800,−6000,470)、yaw 180、pitch −6、水平画角 90、16:9 固定。
  今回足したものは画角の外で、いちばん近いスタート側のふたで 0.8° 外れている。
- ミニゲームの往復を確かめるツール：`Tools/Test/mini_check.py`（`arm` / `land_minigame` / `set_humans` / `report`）。
  盤面からの往復を13回行い、報酬・音・その後の進行はすべて正常だった。
- 見つかった問題（未修正）：
  - `UDoborokuGameLibrary::GetBoardHumanPlayerCount` が `Clamp(Humans,1,4)` なので、人間0人でも1Pが人間扱いになる。
  - `WBP_RaceInfo` の「3回戦中」が固定の文字で、実際は4レースある。
  - 下水道管の分割画面では、共通の表示が人数分重複する。
  - 同点は番号の若い順で決まるので、全員0点でも1Pが1位の報酬を得る。
  - Map Check：ライン類の DrawScale Z が 0 で11件。
  - `Town_AmbientTraffic` が削除済みの街路5枚を参照している。

## 0.75 直近の作業（2026-09-26）: 重機レース コース改修 第2段階（道幅2倍・アーチ天井など）

- 並べ直し：`Tools/Race/course_widen.py`（`plan()` / `apply()` / `restore()`）。道の内幅 ±2400、中心 Y はアスファルト 0 / 雪 7000 / 泥 14000 / 砂利 26000。
  118アクターを移動。障害物・ヒントの横の位置は2倍、SafeY = 新中心 + (元SafeY − 元中心)×2。FieldBox / GoalBox の Y は 2400。床は Y −3500〜35000。
  移動前の座標は `Saved/race_course/widen_backup.json`。
- 雪だるまの `OscillationRange` 600→1200。インスタンスでは編集不可なので、`BP_MovingObstacle_Snowman` の BP デフォルトを変更。
- 天井：`Ceiling_Asphalt/Mud/Snow/Gravel` を削除。`Arch_<コース>`（SM_RaceArch_1000、X −1600、X スケール 15.1）と、`ArchEndCap_<コース>`（X 13475）・`ArchStartCap_<コース>`（X −1650）を置いた。
  スタート側は開いていたので `StartWall*`（X −1650..−1600、Z 0..800）も追加。コリジョン BlockAll、影なし、マテリアル MI_Wall。
- `M_GoalChecker` の TexCoord VTiling 12→24（MI_GoalChecker と MI_GoalChecker_Snow の2つだけが使う）。
- `BP_GM_RaceTest::ForceFinishRemaining`：先頭に ForLoop を追加。まだゴールしていない車のうち X が最大のもの（`ForceBestVehicle` / `ForceBestX`）を1台ずつ登録し、お祝いを出す。
  そのあとは元の ForEach で入力を止める処理が走る。強制タイムアウトで確認：X 10919 / 9445 / 3000 → FinishOrder [3(既にゴール), 2, 1, 0]。
- 色：`MI_Obstacle_Snowman` の TintColor (0.8,0.22,0.1)→(0.8,0.8,0.8)、`MI_Obstacle_Snow` の TintColor (0.26,0.36,0.58)→(0.55,0.55,0.55)。
  親・岩・ひび割れ・ライトは不変。画面の RGB：雪だるまの体 (243,157,113)→(240,237,235)、雪の障害物 (180,201,226)→(222,224,229)、雪の道 (247,246,245)。
- カメラ（`Tools/Test/race_cam_test.py` を新しい幅とアーチに合わせて更新）：第1段階の対策は保たれている。
  - 壁から200で横を向くと、アームは 1°あたり最大 114.3 縮む（第1段階と同じ）。Y −1000 ではどの向きでも縮まない。
  - アーチまで最小 220。
- 未解決：CPU2（ブルドーザー）が4コースとも時間切れ。先にゴールしてゴールライン上に止まった CPU（同じ車線、SafeY +1800 側）に、ちょうど 702 後ろでふさがれている。
  古い道幅でも同じ仕組みなので既存の不具合の可能性が高い（未確認）。直し方は未決定。
- 人間1人と人間4人で4レースずつ最後まで走行し、ボードへ戻ることを確認。

## 0.74 直近の作業（2026-09-26 深夜）: 重機レース コース改修 第1段階（カメラの壁抜け対策）

仕様書 `Docs/ミニゲーム関連/重機レース/仕様書/RaceCourse_Spec.md`。第0段階の調査結果は同じ日の会話の報告にある（コースは Y=0 アスファルト / 3000 泥 / 6000 雪 / 9000 砂利）。
- `BP_VehicleBase` の SpringArm：`bDoCollisionTest`=true、ProbeSize 12→25（ProbeChannel は元から Camera）。4種の子クラスは SpringArm を上書きしていない。
- Camera チャンネルだけを Ignore にした（他のチャンネルは不変）：`BP_VehicleBase.CollisionBox`（プロファイル名は Pawn→Custom、ObjectType は Pawn のまま）、
  4種の子クラスのコリジョン付きメッシュ（BodyMesh・CabMesh・車輪・ブレード等。これが Block のままだと後ろの重機にカメラが寄る）、
  `BP_RaceObstacle.CollisionBox`、`BP_MovingObstacle_Snowman.CollisionBox`、**`Lvl_RaceTest` に置かれた障害物・雪だるま34個のコンポーネント**
  （レベルのインスタンスが値を保存していて、BP を変えても反映されなかった）。壁・天井・EndWall は Block のまま。
- PIE 確認（`Tools/Test/race_cam_test.py`）：第0段階の4つの状況を含む10通りで、カメラは壁の内側（壁まで 25＝Probe）、ニアプレーンの四隅も壁の内側（最小 22.9）。
  障害物の真後ろ・真横、ほかの重機が 500〜1000 後ろでもアームは 1200 のまま。壁ぞいに滑るときの揺れはなし。壁へ向きを変えると 1°あたり最大 114 縮む（連続的）。
  エディタ最小化のためスクリーンショットは未取得。

## 0.75 直近の作業（2026-09-26 深夜）: クイズ問題25問の内容修正・ルビ統一

- **問題内容の修正**（`DT_QuizQuestions`、ユーザーとの対話で1問ずつレビューして修正）：
  - Q02：選択肢の「水門」→「下水処理場」（水門も"川の水を町に入れない"機能を持ち紛らわしいため、`DT_MajorConstructions`の枠内で統一）。
  - Q03：「川をわたるために人や車が通るものは？」（答えが自明で簡単すぎる）→「橋を作る前に地面の強さや地盤を調べることを何というでしょうか？」（地質調査）に全面差し替え。ユーザーの要望「ゲーム仕様に寄せず実際の土木知識で」を反映。Q12「測量」（高さ・形）とは別工程として区別。
  - Q05：選択肢の「工事」表記の有無が不統一（耐震補強/舗装**工事**/掘削/点検）だったのを全選択肢とも名称のみに統一。ゲーム内表記（`DT_DisasterPreventions`）は一貫して「耐震補強」のみで「耐震工事」という表記はプロジェクト内に存在しないことを確認した上で判断。
  - Q07：選択肢の「ダム」（ダムも水をせき止める機能があり紛らわしい）を除去し、問題文も「門を開けたり閉めたりして水の量を調整する」という水門固有の構造を明示する形に変更。Q06（ダム＝貯水）とテーマが近すぎるという指摘への対応。
  - Q10：旧「地震のあと安全確認をすることは？」（答え=点検、他の点検系問題と重複気味）→「ダムには貯水以外にどんな役割があるか」（答え=電気、水力発電）に全面差し替え。
  - Q16：「土を運ぶために使われる車」（答え=ダンプトラック、選択肢のブルドーザーと紛らわしい）→「荷台に土や砂を積んで、遠くまで運ぶための車」（荷台の有無で区別）。
  - Q21：「土をすくったり穴をほったりする重機」（答え=ショベルカー、同様にブルドーザーと紛らわしい）→一度「うでの先についたバケットで土をすくい」という案を提示したが、ユーザーから「答えを知らないと"うで"の意味を理解できない」との指摘を受け、部品名を使わず動作だけで表現する「土を深くほって、すくいあげることができる重機」に再修正。
  - Q22〜Q25を新規追加（21問→**25問**）：土砂崩れ（Disaster、Q9と同じ4択の正解違い版）／下水処理場の放流先＝川や海（MajorConstruction）／防災の定義（Disaster、選択肢が防災/復興/避難/救助という災害関連語で統一——最初の案「観光/貿易/農業」は簡単すぎると却下）／水門は大雨のとき閉まる（DisasterPrevention）。
- **ルビの見落とし修正**：ユーザー指摘「地震の`震`は小4までで習わないのでルビが必要」を機に、Web検索で学年別漢字配当表を確認（震・盤＝学年配当外、機＝小4、災・害＝小4、策・閉＝小6）。地震（Q05/Q09選択肢/Q22選択肢/Q24）・重機（Q21）・災害（Q22/Q24）・対策（Q24）・閉める/閉まる（Q07/Q25）のルビ抜けを修正。
  Q16の「(にだい)」という丸括弧表記がリッチテキストの`<ruby>`タグ形式になっておらず他の全問題と表示方式が異なっていた（実際のふりがな表示にならない）ため`<ruby text="にだい">荷台</>`に統一。Q22の「くずれて」もQ08/Q18の「崩れる」＋ルビのスタイルに合わせて統一。
- **PIE確認**：タイトル→モード選択→プレイヤー設定→ゲーム開始説明確認→`StartRegularQuiz`→`OnMoveConfirmedGameModeHandler`→`RequestConfirmCellScreen`を繰り返し、全25問のテキストを1問ずつ確認（8問ずつのバッチに分割）。全問`bQuizWidgetOpen=True`で正常表示、シャッフル・ルビとも問題なし。
  - **テスト手法の注意点**：`StartRegularQuiz`/`CloseRegularQuiz`を1回の呼び出し内で20回以上連続して呼び続けると、内部状態（`bQuizWidgetOpen`等）が乱れ、ウィジェットが表示されないまま`bQuizResolved=True`になる現象が発生した（`QuizRemainingPool`が尽きるタイミング付近で起きやすい）。実際のプレイでは起こらない、高速連続テスト特有の副作用。8問程度のバッチに区切り、都度`bQuizWidgetOpen`を確認しながら進めると安定した。

## 0.74 直近の作業（2026-09-26 夜）: 損傷した橋の渡り方（橋の横を泳ぐ）＋損傷後の橋モデル

- **仕様（ユーザー決定）**: 地震で橋が損傷しているあいだ、マス6→7の区間を進む駒は、折れた床の上を通らない。橋の横（カメラ側、橋のローカル +Y に3000）へ寄り、川を泳いで渡り、対岸でルートに戻る。橋がまだ無い場合は今まで通り、ルートの線上を泳ぐ。
- **実装**: `ADoborokuBridge::UpdateDetour`（`Source/doboroku_dev/DoborokuBridge.*`）。駒の BP は毎フレーム `Lerp(MoveStartLocation, MoveTargetLocation)` で位置を置くので、橋アクターが駒の後（`AddTickPrerequisiteActor`）に横のオフセットを足し、向きを進む方向に合わせる。盤面カメラ（プレイヤー0のポーン）は橋の後に動くように設定している。
  - 回り道にするのは、橋の中心線に沿って川をまたぐ区間で、その区間を歩き始めた時点で `ShownState == Damaged` のときだけ。駒が止まるたびに記録を消すので、次の移動では改めて判定する。
  - 寄る・戻るの範囲: `DetourOutStart`（区間の始点から1500）〜`DetourOutEnd`（橋のローカル X −3800）で寄り、`DetourInStart`（+8200）〜区間の終点で戻る。川は橋に対して斜めに流れているので、非対称になっている。
  - 回り道の線上では `SwimZone` の箱の外まで水があるので、回り道中の駒は箱の判定を省き、水深だけで泳ぐかどうかを決める。岸の水の中では、地面に沿って歩いて入る。
- **モデル**: `橋_損傷後.zip` → `/Game/Doboroku/Map/Models/Bridge_Damaged2/SM_DT3D_Bridge_Damaged2`（10000に焼き込み）。`Facility_Bridge.DamagedMesh` の相対位置 z −2560、スケール (1.09, 1.254, 1.09)（両端の床の高さと幅を通常の橋に合わせた）。仮モデル `SM_DT3D_Bridge_Damaged` は元に戻せるよう残してある。
- **PIE 検証**: `Tools/Test/bridge_detour_test.py`（setup→build→damage→cross→report）。
  - マス6→7で、駒が横へ3000寄り、水に入る時点で寄り切っていた（向きは169°＝橋と平行）。
  - 泳いでいるあいだ腰は −160（水面）、上陸後は地面から最大32の高さで歩き、マス7に到着した。
  - 同じ区間を2回目に渡るときも回り道になった。
  - ユーザーは「損傷した橋の上を歩いてしまう」と報告していたが、今回の検証では損傷中は必ず泳いでいた（再現しなかった）。
- 検証中に PIE が一度停止・再開した（ログ 09:36:29）。原因はわからない。今回の変更に PIE を再起動する処理はない。

## 0.73 直近の作業（2026-09-26 深夜）: クイズの正解・不正解の効果音（SourceArt/Audio/QuizSE_UE の仕様書）

- 取り込み：`/Game/Audio/SE/Quiz/SE_Quiz_Correct`（1.79秒）、`SE_Quiz_Wrong`（1.22秒）。どちらもループなし・`SC_SE`。
- 正解の発表 = `BP_DoborokuGameState` の `ResolveQuizResults`（通常クイズ）／`ResolvePostGoalQuizResults`（ゴール後クイズ）。どちらも Blueprint。
  全員の回答がそろったとき（`QuizRevealAfterPause`／`PostGoalRevealAfterPause` の約1秒の間のあと）も、時間切れ（`QuizTimeoutWatcher`／
  `PostGoalQuizTimeoutWatcher`）も同じ関数を通る。関数の先頭の「解決済みなら何もしない」分岐で1問1回に限られる。
- 挟んだ場所（2か所、`Tools/Audio/quiz_se_insert.py`）：既存の For Each Loop（得点を加える方）の Completed と `Call On Quiz Resolved`／
  `Call On Post Goal Quiz Resolved` の間。
  `Set QuizSEAnyCorrect=false` → ForEachLoop（`QuizParticipants`／`PostGoalQuizParticipants`）で `IsPlayerQuizCorrect`／`IsPostGoalQuizCorrect` が
  true なら `Set QuizSEAnyCorrect=true` → Branch(QuizSEAnyCorrect)：Play Sound 2D `SE_Quiz_Correct`（1.0）／`SE_Quiz_Wrong`（Volume Multiplier 0.25、ノードのピン）
  → 元の `Call On ... Resolved`。新しい変数は `BP_DoborokuGameState.QuizSEAnyCorrect`（bool）だけ。得点・判定・順番は変えていない。
- 得点音との関係：`UDoborokuScorePopupWidget` は `IsTurnInputBlocked` が解けるまで待つ（クイズ画面の表示中は `bQuizWidgetVisible` で止まっている）ので、
  得点のポップアップと得点音は画面が閉じてから 0.6 秒後。正解の音（発表の瞬間）とは重ならない（コードで確認。耳では未確認）。
- PIE 確認（`Tools/Test/quiz_se_test.py`、開始説明を開いたまま進行を止めて関数を直接呼ぶ）：人間だけ正解→正解、CPU だけ正解→正解、全員不正解→不正解、
  全員時間切れ（20秒、-1のまま）→不正解、ゴール後の正解・全員不正解→正解・不正解。どれも発表は最後の回答の約1秒後に1回だけで、回答した瞬間には発表されない。
  音そのものは Python から観測できないので、同じ実行線上で分岐を決める `QuizSEAnyCorrect` の値で確認した。`/Game/Doboroku` の Blueprint 35個がエラー・警告なし。

## 0.72 直近の作業（2026-09-26 深夜）: 盤面の効果音（SourceArt/Audio/BoardSE_UE の仕様書）

- 取り込み：`/Game/Audio/SE/Board/`（SE_Board_GameStart / Footsteps / DiceRoll / DiceStop、SE_UI_Button。Looping と SC_SE・SC_UI は仕様書どおり）。
- 既存の実行線に「挟む」形で追加（元の処理の順番は不変、C++ 変更なし）。挟み込みは `Tools/Audio/board_se_insert.py`、毎フレームの確認は `Tools/Audio/se_monitor.py`。
  - 開始音：`WBP_PlayerSetup` の `On Clicked (Btn_ConfirmStart)` の直後（Cast To GameMode の前）。
  - ボタン音：`WBP_TitleScreen`（Btn_Start / ModeNormal / ModeSevenTurn / ModeBack）、`WBP_PlayerSetup`（ConfirmStart 以外の8つ）、`WBP_Result`（PlayAgain / TitleBack）の OnClicked の直後。
    `WBP_Result` の2つだけは直後に OpenLevel するので、Play Sound 2D ではなく **Spawn Sound 2D（Persist Across Level Transition = true）**（2026-09-26 変更）。
    ワールドを持たない AudioComponent になり、レベル切り替えで止まらない（PIE で、押した直後に再生中・長いループ音で切り替え後も再生中を確認）。
    `BP_DoborokuGameMode.OnGameStartExplanationConfirmed`（IsValid 分岐の then の直後）、`OnTileExplanationConfirmed`（先頭。表示中の手番が CPU なら鳴らさない）。
    `BP_DoborokuGameState.SubmitQuizAnswer` / `SubmitPostGoalQuizAnswer`（受理の分岐の then の直後。`Player.IsCPUPlayer` なら鳴らさない）、
    `SubmitConstructionChoice` / `SubmitPreventionChoice`（pending の分岐の then の直後。呼び出し元は人間の UI だけ）。
  - 足音：`BP_PlayerPiece.MoveToCellIndex` の `Set bIsMoving=true` の直後で `FootstepAudio` にループ開始（再生中なら何もしない）、EventGraph の `Set bIsMoving=false` の直後で Stop。
  - サイコロ：`BP_Dice` の `OnDiceRolledHandler`（`Set bRolling=true` の直後）で `DiceRollAudio` にループ開始、`ResolveDiceLanding` の `Set bRolling=false` の直後で Stop → DiceStop。
- PIE 確認：7ターン（人間1）と通常（人間2）。回転・足音のループが状態と毎フレーム一致（人間14回・CPU28回、同時再生は常に1つ）、ミニゲーム往復後も同じ。
  単発の音は Python から観測できない（`au.DumpActiveSounds` はエディタ側のデバイスを見る）ので、実行経路で確認した。耳での確認は未実施。
- 見つけた既存の不具合（未修正・原因特定済み、2026-09-26）：7ターンモードで**最終ラウンドの最後の手番のプレイヤーがミニゲームのマスに止まる**と、
  ミニゲームから戻ったあと進行が止まる。再現：`Tools/Test/repro_final_minigame.py`（`R.go(minigame=True)`、CPU4人・CurrentRound=7・出目2固定で4Pだけミニゲームマス4へ）。
  対照（`minigame=False`）は L_Result に到達する。原因は盤面側：`TakeTurn` の中で `AdvanceTurn`（CurrentTurnIndex=人数）→ `RunRoundEndSequence` →
  `CheckGameEnd`=true → `OnGameEnd`（`TurnResultGameEnded`=true）まで同期で決まるが、GameMode の `WaitGameEndPresentation` は入力ブロック解除を待つ間に、
  到着後のミニゲーム遷移（`OnCellScreenConfirmedGameModeHandler` → `SaveStateForMinigame` → OpenLevel）が先に走る。
  保存にはゲーム終了の状態が含まれず（CurrentRound=7・CurrentTurnIndex=4 だけ）、復帰後は `GetCurrentPlayer`=None のまま
  `ScheduleNextTurn` が何もせず、ゲーム終了もラウンド終了も誰も呼ばない。ミニゲーム側（`ReportResult` / PipeCleaner）は順位と `bMinigameResultPending` だけを書く。

## 0.71 直近の作業（2026-09-26 深夜）: グレードアップ防御の演出／丘の斜面の舗装／WP参照エラー／ミニゲームの人数

- **「災害マスで何も起きない」**：橋をグレードアップしていると、次の災害を1回だけ防ぐ（DT_GradeUps で DefendsAgainstDisaster=1 は橋だけ）。
  `ProcessDisasterCandidate` のグレードアップ防御の5経路が安全ポイントを足すだけで `DisasterDefendedScratch` を立てていなかったため、
  被害も「防いだ」演出も出ず、何も起きないように見えた。各経路の末尾に `Set DisasterDefendedScratch=true` → `Set DisasterDefenderPlayerNumScratch=UpgradedByPlayer` を追加。
  演出側（橋・豪雨・地震の建物）は、自分の施設ではなくグレードアップで防いだときに「グレードアップのおかげ」「グレードアップした施設が守ったよ」を出す。
  PIE で橋のグレードアップ→地震（橋）、橋のグレードアップ→豪雨（内水氾濫）の両方で演出メッセージが出るのを確認。
- **丘の斜面の舗装**：`town_fill.py` の `SLOPE_NEAR_WATER` を 3.0→0.35 にし、Fill を再生成（変更チャンク54、`Fill_09_10` 削除。変更前は
  `town_fill_plan_all.before_slope.json`）。川上流の両岸などで舗装が斜面にかぶらないことを PIE の上空撮影で確認。
- **WP 参照エラー**（`BuiltSwitch_RoadPaving` → `Prop_Work_06R` ほか）：参照される `Prop_Work_06R/06L` を `is_spatially_loaded=False` に。
  `ADoborokuHouseLot` のメッシュ未設定の部品は Cube の仮メッシュ＋非表示にして MapCheck の「NULL StaticMesh」警告を解消。MAP CHECK は 0 エラー
  （残る2警告は `WaterBodyOcean` のメッシュキャッシュで既存のもの）。
- **ミニゲームの人数**：`UDoborokuGameLibrary::GetBoardHumanPlayerCount`（GameInstance の SavedPlayers のうち CPU でない人数）を
  `BP_GM_RaceTest`（`NumHumanPlayers`）と `BP_GM_PipeCleaner`（`GetHumanPlayerCount`）が読む。PIE で人間2人→両ミニゲームとも2人操作を確認。

## 0.70 直近の作業（2026-09-26 夜）: 通しプレイ20回／ミニゲーム結果画面／最終結果の内訳／マップ100区画点検

- **通しプレイの自動運転**（`Tools/Test/autoplay.py`）：エディタ内の Slate tick コールバックが、タイトル→モード選択→開始→開始説明→
  （人間役の）サイコロ・停止・移動確定・マス説明・建設/防災メニュー（`DebugAutoChoose`）・クイズ回答→ミニゲームの開始画面・結果画面の決定→
  最終結果（`L_Result`）までを操作し、90秒進まなければ「停止」として状態を記録する。`batch([dict(mode, humans, skip_minigame, speed, mini_speed)...])`
  で結果画面に着くたびに PIE を止めて次を開始。状況は `Saved/autoplay_status.json`／`autoplay_batch.json`、その回のログのエラーは `errors()`。
  - 通常モード10回・7ターンモード10回（人間0/1人、ミニゲームあり/スキップ）を実行し、**全20回が結果画面まで到達、停止0・エラー0**（盤面5倍速・ミニゲーム2倍速）。
  - 1回目で見つけて直した不具合：(1) `BP_BoardCamera` の BeginPlay で、ミニゲームから戻った直後（まだ Pawn を操作していない）に
    `GetController→SetControlRotation` が空の参照を読んでいた → `IsValid` の分岐を追加。(2) 新しい防災メニューが持ち主 WBP の構築中に
    兄弟ウィジェット（旧 `PadNav`）を親から外し「Array has changed during ranged-for iteration」の Ensure → 外さず非表示にし、`PadNav` はアセットから削除。
  - レースの結果画面は「決定待ち」の仕様（押さないと止まる）。運転役が押すようにした。
- **ミニゲームの結果画面を資料どおりに作り直し**（C++ `UDoborokuMinigameResultBoard`）：`WBP_RaceResult` と `WBP_PipeCleanerResult` は
  「遊び方」の画像の上に `P1 8点` を並べただけの仮画面だった。`Docs/ミニゲーム関連/リザルト画面/リザルト画面.png`（`T_MGResult_BG`）を背景に、
  順位順の4行へ 共通アセットのプレイヤー帯（`T_MGResult_Bar_1P..4P`）・点数・「Nい」を表示。点数は GameState の `Points`（レース）／`PlayerScores`
  （パイプ掃除）を毎フレーム読む。パイプ掃除は同点を時間で順位付けするので `FinalRanks` が矛盾なく使えるときはそれに従う。両 WBP の先頭の子として追加
  （旧背景・文字行は非表示、豆知識の行はそのまま上に出る）。
- **最終結果パネルの内訳を仕様書12.3どおりに**（C++ `UDoborokuResultPanelExtras`、`WBP_PlayerResultPanel` に重ねる）：「獲得コイン」行に所持コイン枚数が出て、
  順位ボーナスがどこにも無く、各行の和が「合計」と合わなかった。パネル画像は変えず、行の見出しを「のこりコイン」に被せ、値を余りコインのポイント（3枚=1、最大3）に、
  ヘッダーに「じゅんい +N」（合計−他の全項目）を表示。`SetResult` が再度走っても崩れないよう、元の `TXT_Coins` は隠して自前の文字で出す。PIE で4人とも和が一致。
- **マップ100区画点検**（`Tools/TerrainGen/map_sweep.py` の `pie_sweep(range(100))`：PIE のカメラを10×10の区画へ順に動かして HighResShot。
  SceneCapture は白飛びして使えない。一覧は `sweep_sheets.py`）。見つけて直したもの：
  - 海の岩（`SeaRock_*`）と岩のフォリッジが真っ白 → 新しい `M_RockSolid`（灰褐色＋上向き面は苔色）を割り当て。ゴール前の舗装に食い込んでいた `SeaRock_5` を削除。
  - ゴール右の岸に高さ約2000の丘があり、舗装（`Fill_*`）がその上にかぶさっていた → 地形をならし（変更前 `goal_mound_backup.json`）、`ground_all.json` の該当部分を更新し、
    `Fill` のチャンク 01_00/01_01/02_00/02_01 を再生成。
  - 陸上・舗装・川の中にあったフォリッジの岩10個を削除（川面の明るい楕円は水面下の岩だった）。
  - 北の森の枯れ木 `FT_Tree_07` 455本のうち8割を `FT_Tree_01/02` に置き換え（元の位置は `deadtree_backup.json`）。
  - 支流が舗装の真ん中から丸い端で突然始まっていた → 暗渠の吐き口（`Tools/TerrainGen/culvert_head.py`、`Culvert_*`：頭壁・暗い開口・袖壁・天井スラブ）。
  - ゴール周辺・海沿い・川沿いの何も無い広い舗装 → ポケットパーク11か所（`plan_plazas.py`→`build_plazas.py`、`Plaza_NN_*`：芝生・テーブル・ベンチ・植え込み、
    ゲームカメラの視界（マスの南）では木を置かない）。
  - 未対応：丘の斜面にかぶさった舗装（川上流の両岸など、既知）、海の水際が段々に見える所、北の丘のもや。
- 仕様書 §7.1 にも改訂（2026-09-26、グレードアップは完成した施設からいつでも）を追記。

## 0.69 直近の作業（2026-09-26 夜）: BGM・効果音／新しい建設・防災メニュー（MasuMenu v1.0）／高層ビル差し替え／マスの台座

- **BGM・効果音（C++ `UDoborokuAudioDirector`、GameInstanceSubsystem＋FTickableGameObject）**：これまでタイトル・盤面・ミニゲームのBGMはどこからも鳴っていなかった。
  レベルと GameState を毎フレーム見て曲を選び、クロスフェードする。`Doboroku_Main`＝`GameState.ActiveTurnOrder`/`TurnOrderPlayers` が空なら `T_BGM_Title`、
  それ以外は `T_BGM_Map`。`Lvl_RaceTest`/`Lvl_PipeCleaner`＝`レースゲームBGM`（アセットを looping=True に変更）、結果（`ResultActive`/`bResultsFinalized`）で
  `ミニゲーム結果発表_BGM`。`L_Result` は従来どおり `BP_ResultGameMode` が鳴らす（このサブシステムは何もしない）。
  効果音：得点ポップアップ（`UDoborokuScorePopupWidget`、増えたとき）とパイプ掃除の得点で `得点音`、ミニゲーム開始で `レースゲーム_開始ボタン`、レースのゴールで `レースゴール`。
  豪雨の演出中は `Rain_Heavy_Ext_Cue`（`ADoborokuRainDisaster::SetRain` から `SetRainAmbient`）。PIE で タイトル→盤面→豪雨（雨音あり→止まる）→パイプ掃除→結果ジングル→盤面 を確認。
- **仕様書**：`Docs/土木すごろく_ゲーム仕様書_確定版_v1.0.md` の冒頭に「改訂履歴」を追加し、§4.1（席順）・§4.4/§7.5（ゴール後クイズ上限なし）・§10.4/§11.1（防災成功＋2）に【変更】を追記。
  さらに 2026-09-26 合意の §7.1 変更（完成した施設は他が未完成でもグレードアップ可、1回に1つ）も実装した（下記）。
- **ガラス高層ビル6棟を差し替え**（`Tools/TerrainGen/tower_swap2.py`、元の値は `tower_swap2_backup.json`、`undo()` で戻る）：`Town_Bld_01/02/04/06/10/12` を Tripo の中層建物に。
  道路の方を向け、道路・家・敷地・公園・木と重ならない最大の大きさ（0.6〜1.0）と位置（最大1600移動）を探索。04・06 は 0.65 と小さめ。PIE で見た目確認済み。
  現在のガラスタワー自体が隣の建物や木に食い込んでいた所もあった。
- **マスが芝にはみ出す所に舗装の台座**（`Tools/TerrainGen/cell_pads.py`、アクター `CellPad_*`、フォルダ Board/CellPads）：マスの外周直下にレイを落として芝（Landscape）が出る
  マス 1・5・14・15・19・20・21・22 に、歩道と同じタイル（`M_Tile_1_Dark`）の円盤（半径1480、STARTは4500角）を敷いた。舗装前の区間（START・マス5）は砂利の台座 `CellPad_NN_Dirt` を
  `BuiltSwitch_RoadPaving.HideWhenBuilt`、タイルの台座を `ShowWhenBuilt` に追加（道路舗装で切り替わる）。敷設後、同じレイ検査で芝の突き抜け 0。
- **建設マス・防災マスのメニューを MasuMenu v1.0 に作り直した**（`SourceArt/UI/MasuMenu/` に資料一式を展開。依頼文①②）
  - C++ `Source/doboroku_dev/DoborokuMasuMenu.*`：共通の行 `UDoborokuOptionRow`（`/Game/UI/Common/WBP_OptionRow`）、`UDoborokuPlayerPanel`（`WBP_PlayerPanel`）、
    `UDoborokuWarningBar`（`WBP_WarningBar`）、画面 `UDoborokuBuildMenu`（`/Game/UI/BuildMenu/WBP_BuildMenu`）・`UDoborokuDisasterMenu`（`/Game/UI/DisasterMenu/WBP_DisasterMenu`）。
    Enum `EOptionRowState/EOptionRowMark/EOptionRowTagStyle/EFacilityState`、行構造体 `FBuildOption`/`FDisasterOption`（C++）と DataTable `DT_BuildOptions`/`DT_DisasterOptions`（CSV 取り込み）。
    テクスチャ35枚は付属スクリプトで `/Game/UI/Common/Textures/` に取り込み（「完了: 35/35」、サイズエラーなし）。
  - 座標・サイズ・色・文字サイズは仕様書の表どおり。背景は `Img_Dim`（黒55%）のみ、テクスチャは半分のサイズで Draw As Image、メニュー表示中は名前に "HUD" を含む常時表示ウィジェットを Collapsed、
    入力モードは開くとき UI Only、閉じたら Game And UI。上下（十字キー・スティック・W/S・矢印）で選べる行と「何もしない」だけを移動、A/Enter/Space で決定、マウスのホバー・クリックも可。
  - ゲームへの組み込み：`WBP_ConstructionChoice` の旧 `ConstructionMenu`（`UDoborokuConstructionMenuWidget`）と `WBP_DisasterPreventionChoice` の旧 `DisasterMenu` を外し、
    それぞれ `WBP_BuildMenu`/`WBP_DisasterMenu` を `MasuMenu` という名前で追加。GameMode の開閉の流れは変えていない（`bBindToGame` で GameState から Setup し、決定は
    `SubmitConstructionChoice` / `SubmitPreventionChoice` を呼んで持ち主の WBP を閉じる）。旧 C++ クラスは残してある（未使用）。
    （追記 2026-09-26 19:45：`WBP_DisasterPreventionChoice` には旧 `DisasterMenu`（`UDoborokuDisasterMenuWidget`）が保存後も残っていて、
    `MasuMenu` と互いの兄弟を非表示にし合っていた（構築順で MasuMenu が後なので動いてはいた）。旧 `DisasterMenu` を削除して保存し、Root は `BG`＋`MasuMenu` のみ。
    PIE で防災マスのメニューが MasuMenu で開くことを確認。続けて未使用の旧クラス `DoborokuDisasterMenuWidget.*` と取り込みスクリプト
    `Tools/UI/import_disaster_menu.py` を `Saved/RemovedCode/2026-09-26_DisasterMenuWidget/` へ退避（ビルド成功を確認）、
    旧テクスチャ `/Game/Doboroku/UI/DisasterMenu/`（19枚、参照なし、元PNGは `UI_DisasterMenu.zip` に残る）を削除。
    同じPIEで修復・点検も実操作で確認：豪雨で「市街地の浸水」→ 防災メニューの5行目に「市街地の浸水の修復」→ A で コイン−2・安全+1・被害解除。
    橋＋防災4種完成・被害なし → 4行「かんせいずみ」＋「点検」→ A で コイン−1・安全+1・InspectionCount+1（点検演出へ）。）
    （追記：`GetDamageRepairOptionInfo`／`GetInspectOptionInfo`／`GetPreventionBuildOptionInfo` が、`PreventionChoicePlayer` 未設定時に
    `Get Coins` を読んで「アクセスはありません」のランタイムエラーを出していた（純粋ノードの AND は短絡しない）。3関数とも `Get Coins` を
    新しい C++ `UDoborokuGameLibrary::GetPlayerCoinsSafe(Player)`（None なら0）に置き換え。PIE で未設定時にエラー0、設定時の選択可否が従来どおりを確認。）
    （追記：修復6種・点検の専用アイコンを作成。`Tools/UI/make_repair_icons.ps1`＋`RepairIcons.cs`（System.Drawing で合成）→ `SourceArt/UI/RepairIcons/` →
    `/Game/UI/Common/Textures/T_Icon_Repair_{Dam,UrbanFlood,Sewage,Landslide,Bridge,Building}` と `T_Icon_Inspect`（各 `_Disabled` 付き、既存アイコンと同じ UI/ミップなし設定）。
    修復＝関係施設の絵＋右下にスパナとハンマーのオレンジのバッジ、点検＝楕円枠の中を空と丘に描き直してチェック表と虫めがね＋緑のチェックバッジ。
    `_Disabled` は T_Icon_Levee→_Disabled の画素から当てはめた変換（R≈0.77×輝度＋0.14×元色）で作るので既存の無効表示とそろう。
    `DoborokuMasuMenu.cpp` の `MMRepairs` と点検行の画像名を差し替え。PIE で修復5行（1行はコイン不足で灰色）と点検行の表示を確認。
    修復で行が増えて `Layout()` が行を縮小（上辺中央を軸）したとき、▶カーソルが x=290・高さ+12 の固定のままで左下にずれていた →
    `UDoborokuMasuMenu::RowScale` を保存し、カーソルを縮小後の行の左端・縦中央に合わせて大きさも縮める（縮小なしなら従来と同じ位置）。PIE の9行表示で確認。）
  - 建設：1つのリストで「未完成→建設」「完成→グレードアップ」「強化済み→グレードアップずみ（灰色）」。グレードアップを選んだときは `bConstructionUpgradeMode` をその行に合わせてから Submit する。
    ルール側も合わせて、`UpgradeMajorConstruction` の「主要建設物がすべて完成」条件を外した（AND の B を true に固定）。CPU は `HandleConstructionCell` の CPU 分岐を
    新しい `UDoborokuGameLibrary::CPUConstructionTurn`（建設とグレードアップの支払える候補からランダムに1つ、CPU 行動結果 Kind 1/2/6 を記録）に付け替えた。
  - 防災：仕様書どおり防災建設4行（鍵＋「橋ができてから」、「かんせいずみ」）。仕様書の要確認#1（修復・点検）は、ゲーム仕様書7.2の行動が消えないよう、
    ルールが提示するときだけ修復行（関係する施設のアイコン）と点検行を下に追加している（行が多いときは間隔を詰めて縮小）。
  - モック C・D・E（建設）、A・B・C（防災）は `UDoborokuMasuMenu::OpenMasuMenuMock(World, bBuild, "C")` で開ける（テスト用。`/Game/UI/*/Test/WBP_*_Mock*` は
    エディタのプレビュー用）。PIE を 1914×994 の別ウィンドウで撮って `3_Tools/crop_content.py`（Content の16:9部分を切り出して1920×1080に）→ `compare_screenshot.py` で比較。
    画像部品はモックと完全一致。差が出たのは選択肢名の文字だけ（丸ゴシック体が無く BIZ UDゴシック Bold で代用しているため）。
  - 実プレイで 1P が建設マスに止まり、十字キー下→A で堤防を建設（コイン3→0）、メニューが閉じて HUD が戻ることを確認。
  - 自動テスト用に `DebugAutoChoose()`（ランダムに選べる行を決定）がある。

## 0.68 直近の作業（2026-09-26）: 結果BGMのループ／橋の上の濁流／NPC車の挙動と接触／デバッグ表示の二重表示

- **結果BGM**：`T_BGM_Result` を `looping=True` にして保存。
- **橋の上の濁流（豪雨・川の氾濫）**：濁流の水面 `Flood_RiverSurge`（`SM_FloodRiver`）は z=190 の平面で、橋の路面（z≈40、
  `SM_DT3D_Bridge_Normal` をレイで実測。半幅≈1850・半長≈5450）より上にあった。`Tools/TerrainGen/flood_build.py` の
  `build_river_mesh()` で、橋の周りだけ水面を z=−60 まで沈め（橋の幅+150 の内側は完全に、そこから川沿いに1200・橋の長さ方向に1000で
  190 へ戻す）、濁流が橋の下を流れるようにした（`BRIDGE_*` 定数、`_surface_z`）。PIE で橋を建設→氾濫させて、路面が乾いていることを確認。
- **NPC車（`ADoborokuAmbientTraffic`、C++）**
  - 「とんでもない挙動」の原因：道路網を「タイル同士の距離 < 1850 ならつながる」で作っていたので、交差点の扇形タイル・すき間埋め・
    重複タイル（`062`/`062g` など）が密集し、1点から最大9本の枝が出ていた。「来た道以外ならどれでも」選ぶので、真後ろに近い枝を選ぶと
    Uターン用の大きな弧でくるくる回っていた。→ 900未満の点を1つの交差点にまとめ（198タイル→178点）、110°を超えて折り返す枝は行き止まり以外では選ばない。
  - 接触：前方41°の円錐内しか見ていなかった。→ 各車の先2600の経路をサンプルし、車体を実寸の箱（`GetActorBounds` の実測、余裕 前後150・左右40）
    で重ねて判定。重なる所へ先に着く車が通り、もう一方は `StopGap`(250) 手前で止まる（決定はその2台の経路が離れるまで固定）。
    最後の安全策として、他の車の車体に重なる位置へは絶対に進まない。全員が互いに待つ輪になったら、番号の小さい車から進む。
  - 車線を片側 330→380 に（最大幅633の車どうしが中心間660だとすき間約30しかなかった）。
  - 向き：320先の点ではなく「通ってきた軌跡上の車体後部→これからの経路上の車体前部」の方向にし、毎秒200°で制限。
  - 検証（PIE、3倍速で約3分×2回、毎フレーム記録）：車体の重なり 0、瞬間移動 0、立ち往生は最長2.5秒（譲り合い）、向きの変化は毎秒200°以内
    （修正前は1フレーム最大56°）。進行方向と車体の向きのずれが30°を超えたのは全体の0.1%（行き止まりのUターンの瞬間のみ）。
- **デバッグ表示（左上）が2つ出る**：`WBP_DebugHUD` の `RootCanvas` に同じ `BG` が**2回登録されていた**（スロットが2つ、片方は (0,0)、片方は (0,300)）。
  `get_hierarchy` では1つにしか見えず、`find_object(...RootCanvas).get_children_count()` が 2 を返すことで判明。全スロットを外して
  `add_child_to_canvas(BG)` で (0,300)・自動サイズの1つだけに登録し直した。
  - あわせて、既定を非表示に（`GameState.bDebugHUDVisible` 既定 false）。Tab を押すと設定パネルと一緒に表示、もう一度で非表示（Tab の処理は元からそうなっていた）。
  - Tick がウィジェット**自身**を Collapsed にしていたため、一度消えると Tick が止まり、Tab でも二度と出てこなかった。表示・非表示の対象を中の `BG` に変更
    （表示時は HitTestInvisible でクリックを邪魔しない）。PIE で Tab→表示1つ／Tab→非表示／Tab→再表示 を確認。

## 0.67 直近の作業（2026-09-26）: 住民をマスの近くへ／水門の吹き出し／橋の吹き出しをルビ版へ

- **住民の配置を「駒が通るマスの近く」に作り直した**（ユーザー指示：建設場所の近くである必要はない）。
  `Tools/NPC/ring_dump.py`（エディタ：各マスの周囲の輪 1900〜3600・15°おきの地面高さ）→ `python plan_npc.py`（ホスト：
  道路・車線・駒の歩道・水・建物/小物/駐車車両/木（余白300）を避け、ルートから1500以上、マスの南側＝カメラと駒の間は避ける）→
  `place_npc.apply_plan()`（計画にない `Resident_*` は削除）。17人：`Resident_Levee`（マス7）、`Resident_WaterGate`（マス9の北東）、
  `Resident_C<マス番号>_*`（1・3・6・8・11・14・18・20・22・24・26）。歩く人はマスの周りの弧を往復する。
  東側のマス2・4・5は、車道・駒の歩道・駐車場で空きが無く、近くのマス（3・6）に回した。
- **水門の吹き出し**：`Docs/マップ/建設マス/水門/水門建設前.png`・`水門建設後.png` を `T_WaterGateBubble_Before/After` に取り込み、
  `Bubble_WaterGate`（`ADoborokuFacilityBubble`、話し手 `Resident_WaterGate`）を追加。
  C++：`ADoborokuFacilityBubble` に `StateArray`（既定 MajorConstructionStates）を追加し、水門は `DisasterPreventionStates[2]` を読む。
  水門そのものはマス9の西だが、西側には空き地が無いので話し手はマス9の北東（`PieceRange` 4500）。
- **橋の吹き出しをルビ版に差し替え**：`Docs/マップ/建設マス/橋/橋建設前1.png`・`橋建設済み1.png`・`橋実装後_災害1.png` は
  **透明ではなくRGB画像**（前・災害はチェッカー柄、建設済みは黒背景が焼き込み）だったので、`Tools/UI/key_checker_bubble.py`
  （縁取りの彩度の高い線を壁として、外側を透明化）で切り抜き、`Saved/BubbleImages/` 経由で `T_BridgeBubble_*` に上書き取り込み。
- 堤防・水門の吹き出しの「完成後」セリフの表示時間 `AfterTime` を 12→90 秒にした（12秒では演出が終わった時点で切れていて、
  次の駒が近くを歩くまでに消えていたため）。堤防の `PieceRange` は 3500（橋を渡る間の橋の吹き出しと重ならないように）。
- PIE 確認：6→7 で新しい橋の吹き出し、7→8 で堤防、8→10 で水門（建設前）、水門を建てた後に 8→10 で完成後の吹き出し。
  マス1・3・11・22 付近の住民がゲームの視点で見えること。

## 0.67 直近の作業（2026-09-26）: 結果画面のBGMで「CallFunc_SpawnSound2D_ReturnValue … アクセスはありません」エラー

- 症状：`L_Result` を開くたびに `BP_ResultGameMode` の `Fade In` ノードでランタイムエラー。結果BGMも鳴っていなかった。
- 原因1：BeginPlay が `GameInstance.CurrentBGM` を `Spawn Sound 2D` に渡していたが、`CurrentBGM` に値を入れる処理がプロジェクトのどこにも無い（初期値も空）。音源が空だと `Spawn Sound 2D` は None を返し、`Fade In` が None を読んでいた。
- 原因2：`Spawn Sound 2D` の `VolumeMultiplier` が 0.0 だった。`Fade In` は「VolumeMultiplier × FadeVolumeLevel(0.5)」まで上げるので、0 だと無音のまま止まる。
- 修正（`BP_ResultGameMode` EventGraph）：`Cast To BP_DoborokuGameInstance` → `Branch(IsValid(CurrentBGM))`、空なら `Set CurrentBGM = T_BGM_Result` → `Spawn Sound 2D`（VolumeMultiplier 1.0）→ `Branch(IsValid(ReturnValue))` → `Fade In`／無効ならそのまま `Set Actor Hidden In Game` へ。
- 確認（PIE）：`L_Result` を開いてエラーなし、`T_BGM_Result` が再生中。
- 未対応：`T_BGM_Result` はループしない（約90秒）。タイトル／マップの BGM（`T_BGM_Title` / `T_BGM_Map`）はどこからも再生されていない（BGMの仕組みは作りかけ）。

## 0.66 直近の作業（2026-09-26）: 町の住民NPC（15人）と堤防の担当NPC

> **注意（2026-09-26 別セッションが復元）：この節は、別セッションの HANDOFF 書き込み事故で消えた後、表示済みだった先頭部分だけを復元したもの。以降の内容（配置・堤防担当NPC・確認結果など）は欠落している。§0.66 を書いたセッションで書き直すこと。**

- 仕様：`Docs/マップ/建設マス/堤防/Doboroku_Levee_UE_Implementation_Guide_Fixed_NPC.md`（固定担当NPC方式、町に約15人）。
  ユーザー決定：普段の住民は一部だけ歩道を歩く／担当NPCは堤防だけ（道路舗装は車のまま）／大きさは駒と同じくらい。
- 素材：`Docs/NPC/アニメーション` の Mixamo FBX（メッシュ入り）8人分を `/Game/Doboroku/NPC/<Girl|Boy|Woman|Man|Man2|OldWoman|OldWoman2|OldMan>/`
  に取り込み（`Tools/NPC/import_npc.py`。1本目をメッシュ＋骨、残りを同じ骨のアニメとして）。アニメ名は `A_<id>_<Idle|Talk|Walk|Sit|...>`。
  歩きアニメは腰（hips）が前へ進むルートモーション入りだったので、`Tools/NPC/inplace_walk.py` でその場歩きに直した（歩幅速度 1.2〜1.5m/s）。
  マテリアルは駒と同じ設定（`AmbientColor` 0、`EmissiveColorMap`＝ディフューズ、`EmissiveColorMapWeight` 1、`EmissiveColor` 100）。
- C++ `ADoborokuResidentNPC`（`Source/doboroku_dev/DoborokuResidentNPC.*`）：モード Stand / Chat / Sit / Walk。`ABP_ResultBlend` でアニメをクロスフェード。
  歩行は `Waypoints` を往復、地面は「ウェイポイントの舗装高さ ±（+90/−250）」の範囲の面だけを採用（ベンチや植木鉢に乗らない）、
  前に人や駒がいれば待ち、2秒ふさがれたら引き返す。`SetSpeaking(true)` の間はカメラの方を向いて会話アニメ。
- `ADoborokuFacilityBubble`：吹き出しを出している間、話し手が `ADoborokuResidentNPC` なら `SetSpeaking` を呼ぶ。
- （2026-09-26 夜に `Docs/AI開発メモリ_引継ぎ用.md` §53 から復元した後半）
  - 担当NPCは堤防だけ（`Resident_Levee`、`Bubble_Levee` の `Speaker`）。道路舗装・橋は吹き出しの内容が車の話なので車が話す。
    下水処理場・ダムの吹き出し画像が届いたら、`ADoborokuFacilityBubble` を置いて `Speaker` に Stand の住民を指定するだけでよい。
  - 住民の配置は §0.67 で「駒が通るマスの近く」に全面的に置き直した（`Tools/NPC/ring_dump.py` → `python plan_npc.py` → `place_npc.apply_plan()`）。
  - 既知の問題：顔・髪・服の背面や側面のまだら模様は Tripo のテクスチャ自体に描かれている（UV・法線・影・マテリアルは問題なし）。
  - PIE 確認：住民の待機・会話・座り・歩行、吹き出しを出している間の会話アニメ、堤防の吹き出し（7→8）。

## 0.65 直近の作業（2026-09-26）: クイズの問題文の左端がパネルの縁にめり込む

- 原因：問題文 `TXT_Question` の左端が、パネル画像の白い問題欄の縁とぴったり同じ位置にあった（余白 0）。2行になる長い問題（Q02・Q10 など35〜36文字）では、1行目が欄の幅いっぱいまで広がるので、左上の角の丸みにめり込んで見えた。
- 修正：`WBP_Quiz` と `WBP_PostGoalQuiz2` の `TXT_Question` のスロットに、左右の余白 40 を足した。
- 続けて依頼された対応：2行になったときの2行目が選択肢に少しかかっていた。上の余白を -8（16 上へ）にし、行間 `line_height_percentage` を 0.92 にした。スロットの余白は現在 (40,-8,40,0)。
- PIE で確認：
  - 通常クイズ：最も長い Q10 と短い Q16 を表示した。
  - ゴール後クイズ：1P をゴール済みにして `RunPostGoalQuizPhase` で実際に出題させた。
  - どちらも、左右が白い欄の内側に収まり、2行目と選択肢の間に隙間がある。ふりがなも欄の内側に入っている。

## 0.64 直近の作業（2026-09-26）: 結果画面の抜け／ゴール後クイズのタイマー／ミニゲームのランダム化／浸水演出の作り直し

1. **結果画面で2位・4位の枠がデバッグ用の初期値（1P／385点）のまま、台座にキャラもいなかった**
   - ログに `Attempted to set an invalid index on array ScratchResultData [4/3]` と `[6/3]` があった。
   - 原因：`GameState::SaveStateForMinigame` が、GameInstance の `SavedPlayers`・`SavedTurnOrderNumbers`・`SavedActiveTurnOrderNumbers` を空にせずに追加していた。ミニゲームを2回往復すると `TurnOrderPlayers` が8人分（同じ人が2回ずつ）になる。その結果、順位が 1・3・5・7 になり、5位・7位は書き込めず、2位・4位の枠が空いた。2回目以降の復帰では、同じ人が1ラウンドに2回手番を持っていた可能性もある。
   - 修正：保存の前に3つの配列を `Array_Clear` で空にした。`FindPlayerInArrayByNumber` も、先頭でスクラッチ変数を空にするようにした（見つからないときに前回の結果を返していた）。
   - PIE で確認：2回往復した後も4人のまま、順位は 1〜4。
2. **ゴール後クイズのタイマーが問題文と重なる**：`WBP_PostGoalQuiz2.TimerBorder` の縦位置が 0.365〜0.59 に下がっていた。通常クイズと同じ 0.28〜0.505 に戻した。PIE で確認済み。
3. **ミニゲームのランダム化**
   - それまでは常に `Lvl_RaceTest` を開いていた。新しい `UDoborokuGameLibrary::PickMinigameLevel()` がレースとパイプ掃除（`/Game/MiniGames/PipeCleaner/Maps/Lvl_PipeCleaner`）から選ぶ。直前と同じものは選ばないので、2種では交互になる。直前の選択は静的変数に持つ。
   - `GameMode.EventGraph` の `Delay → OpenLevel` の間に、このノードを挟んだ。
   - PIE で確認：CPU だけで4マス目に止め、パイプ掃除が開いた。そのまま時間切れまで進めると盤面に戻り、ボーナス 3/2/1/0 が付いて次の手番へ進んだ。
   - あわせて、デバッグの「ミニゲームスキップ」の既定を OFF にした（ユーザー決定）。`GameState.bDebugSkipMinigame` と `WBP_DebugSettings.CheckBox_SkipMinigame` の両方を変更した。左上のデバッグ文字列（`bDebugHUDVisible`）は既定 ON のまま。
4. **豪雨「町が水びたし」（被害1）の演出を作り直した**
   - 旧：ベージュの平面が下からせり上がるだけ。砂に見え、縁はぼかした楕円だった。
   - 新：川の東岸 `CityBreach`(2600,7000) から濁流が越水し、町へ広がっていく。
     - `Flood_City` は z=110 の1枚の平面（27000×16000）で、新しいマテリアル `/Game/Doboroku/Map/Disaster/M_CityFlood`（`Tools/TerrainGen/city_flood_build.py`）を使う。
     - マテリアルの内容：`Reveal` は決壊地点からの半径（UU）。前縁は波打ち、泡が立つ。水深（SceneDepth − PixelDepth）で、建物・縁石・坂に沿った柔らかい水際になり、浅い所は泡立つ。決壊地点から離れる向きの流れ（2相フローマップで、時間がたっても筋が伸びない）、雨の波紋、低い角度で見たときの灰色の照り返しも入れた。
   - C++（`ADoborokuRainDisaster`, `Rain|CityFlood`）：
     - 岸を映すカメラ `CityCameraStart` から、Views[1] のカメラへ引いていく。
     - 岸に茶色のしぶき（`SpawnPuff`）を出す。
     - 木箱・パレット・樽・タイヤ・段ボール・丸太 18個を、NPC 車の道路タイルの上に浮かべて漂わせる。
     - 浸水域の NPC 車は止まって揺れる（`ADoborokuAmbientTraffic::FloodCenter/FloodRadius`）。
     - 雨の間だけ水の明るさを `CityRainDim`(0.3) 倍にする。晴れているときの基準は Brightness 1200。
   - `Disaster_Rain.Views[1].RiseHeight` を 420 から 60 にした。修復のときは、水が決壊地点へ引いていく。
   - PIE で、雨の中と晴れた後の両方を確認した。

## 0.60 直近の作業（2026-09-26）: CPU倍速を1.5〜2.0倍でプレイヤーが選べるように

- Tabパネルの行を「CPU 倍速 ☑ [スライダー] 数値」に変更（`WBP_DebugSettings.Row_CPUFast`）。チェックでオン/オフ、スライダーで 1.5〜2.0（0.1刻み、初期値1.5）。
- スライダーは C++ の `UDoborokuCPUFastSlider`（`DoborokuCPUFastMode.*`）。`UDoborokuCPUFastMode::CPUSpeedScale` を書き換え、同じ行の `Value_CPUFast` に数値を出す。BP側の配線はない。
- CPUの手番中にスライダーを動かすと、その場で速さが変わる（`UpdateCPUFastMode` は目標値が変わったときに掛け直す）。
- PIE確認: 2.0に設定すると、CPUの手番（2P〜4P）で 2.0、クイズ画面で 1.0。

## 0.59 直近の作業（2026-09-26）: Tabの詳細パネルに「CPU 1.5倍速」

デバッグや時間短縮のためのモード。オンにすると、CPUの手番の間だけ世界の時間を1.5倍速にする（global time dilation）。
- 速くなるもの: サイコロ、歩行、演出、Blueprint の Delay など。すべて同じ比率で速くなるので、互いのタイミングはずれない。
- 通常速度のままにするもの: 人間の手番、クイズ画面が出ている間（`bQuizWidgetVisible`）、ゴール後クイズ（`bPostGoalQuizPending`/`Queued`）。クイズは人間もCPUの手番中に答えるため。
- 設定の保存先: `UDoborokuCPUFastMode`（GameInstanceSubsystem、`Source/doboroku_dev/DoborokuCPUFastMode.*`）。セッション中はミニゲームから戻っても残る。
- 時間の切り替え: `UDoborokuDiceTurnWidget::UpdateCPUFastMode` が毎フレーム行う。CPUのマス説明を自動で閉じるタイマーも同じ倍率で進める。
- パネルの行: `WBP_DebugSettings` の `Row_CPUFast`（ミニゲームスキップの下）。チェックボックスはC++の `UDoborokuCPUFastCheckBox` で、BP側の配線はない。
- PIE確認（1P人間＋CPU3人）: CPUの手番で1.5、クイズ画面が出た瞬間に1.0、クイズの後のCPU手番で再び1.5、1Pの手番で1.0。

## 0.63 直近の作業（2026-09-26）: 「GameStartExplanationWidgetRef の読み取り…アクセスはありません」エラー

- 原因：`ShowGameStartExplanation` は「`bGameStartExplanationActive=true` → カメラ移動 → `RetriggerableDelay(ExplanationCameraPanTime)` → 画面を作る」の順だった。待ち時間の間はフラグが立っているのに画面がまだ無い。そこで A／Space（`BP_BoardCamera` の決定チェーン）が押されると、`OnGameStartExplanationConfirmed` が空の参照に `RemoveFromParent` を呼んでいた。そのままゲームが始まり、あとから説明画面だけが出て残る状態にもなっていた。
- 修正：`OnGameStartExplanationConfirmed` の先頭に `Branch(IsValid(GameStartExplanationWidgetRef))` を入れた。画面が出る前の決定は無視する。
- PIE で確認：開始直後に確定を呼ぶと無視され（フラグは True のまま、参照は None）、画面が出てから確定すると閉じてフラグが False になる。エラーは出ない。

## 0.62 直近の作業（2026-09-26）: 重機レースの開始画面で進めない

- 原因：開始画面 `/Game/UI/WBP_RaceIntro` には、コントローラー用の `PadNav`（`UDoborokuPadMenuWidget`）が埋め込まれている。これが決定キー（A／Enter／Space）を消費し、画面上の `BtnStart` の `OnClicked` を呼ぶ。しかし `BtnStart` には何も繋がっていなかった。本来画面を閉じる経路（`BP_RacePC` の `IA_Confirm` → `BP_GS_Race.CloseIntro`）まで決定キーが届かず、進めなくなっていた。§0.49 のコントローラー対応で `PadNav` を埋め込んだときからの不具合。
- 修正：`BtnStart` の OnClicked に「GetGameState → Cast To BP_GS_Race → IntroActive なら CloseIntro」を追加した。マウスのクリックでも閉じられる。
- PIE で確認：盤面からの実際の遷移経路（`OnMinigameStartedHandler` → 到着 → `OpenLevel(Lvl_RaceTest)`）で開始画面を出し、パッドの A を送ると、`IntroActive` が false になって重機の選択・カウントダウン・レースへ進んだ。
- 教訓：`UDoborokuPadMenuWidget` を埋め込む画面では、画面上のボタンが**実際に処理に繋がっているか**を先に確認すること。部品は決定キーを消費するので、繋がっていないボタンがあると、それまで効いていた別経路の決定入力まで止まってしまう。

## 0.61 直近の作業（2026-09-26）: 目線カメラのボタンの見切れ／プロコンが効かない

- **目線カメラのボタン**（`UDoborokuDiceTurnWidget`）：Slate のフォントサイズはポイント指定（17pt≒22.7px）なので、11文字で約250pxになり、幅232のボタンからはみ出していた。15pt・幅262に変更した（右隣の演出画像 x≈275 より手前に収まる）。
- **Steam から起動してもプロコンが効かない**：プロコンは Bluetooth の汎用 HID（057E:2009）で、UE は XInput しか読まない。Steam から起動したエディタ（Steam オーバーレイは注入済み）でも、エディタのプロセスから `XInputGetState` を呼ぶと4スロットとも未接続だった。Steam Input による変換が効いていなかった。
  - 新規 C++ `DoborokuHidGamepad.*` を追加し、ゲームモジュール `FDoborokuGameModule` の起動時に `FWindowsApplication::AddExternalInputDevice` で登録する。
  - HID から直接読み、XInput プラグインと同じ `Gamepad_*` キーとして `MessageHandler` に送る。そのため、既存のメニュー・決定チェーン・ミニゲームの Enhanced Input は変更なしで使える。
  - 対応機種：Switch Pro コントローラー（標準モード 0x3F は HidP で解析、Steam 等が切り替えるフル入力モード 0x30 は独自に解析）、DualShock 4（054C:05C4/09CC/0BA0、仕様書 §2.2）。
  - ボタンは表記どおりに割り当てる：プロコンは A＝決定（FaceButton_Bottom）、B＝戻る、X＝FaceButton_Left、Y＝FaceButton_Top。DS4 は ×＝決定、〇＝戻る。ZL/ZR はトリガー（アナログ値 0/1）。
  - XInput のパッド（Steam Input の変換を含む）が見えている間は、二重入力を避けるため HID の読み取りを止める。2秒ごとに確認している。
  - Build.cs に `ApplicationCore`、`InputDevice`、`hid.lib`、`setupapi.lib` を追加した。
- 確認できたこと：ログ `LogDoborokuHidPad` に「pad 0 connected: Switch Pro Controller」「report id 0x3F」が出て、接続中でも誤入力はなかった。**実際にボタンを押しての確認はユーザー待ち**（私からは押せない）。DS4 は手元に無いので未確認。

## 0.60 直近の作業（2026-09-26）: マップ修正5件（ユーザーのスクリーンショット）

地形・タイル関係は `Tools/TerrainGen/map_fix_0926.py`（変更前の値は `map_fix_0926_backup.json`、`undo("road_bed"|"mound")`）。
1. **左端（x≈47500 の南北道路 `Link_E_*`）のギザギザ**：平らな道路タイルが階段状に並んでいるのに、地形は一定の勾配で削ってあり、各タイルの上り側の端で芝が突き抜けていた。`road_bed()` でタイルごとに地面を「上面−25」まで下げた（1695頂点）。
2. **左下の盛り上がり**（44000,−18000、高さ約1600の丘がタイルを突き抜けていた）：`flatten_mound()` で周囲の高さから補間した面まで下げた。さらに、海岸のタイルから頭を出していたフォリッジの岩 `SM_Rock_07` を1個取り除いた。
3. **PIE を止める（一時停止してエディタ表示にする）と濁流・雨が見える**：演出用アクターは「ゲーム中の非表示（bHidden）」だけで隠していたが、エディタ表示ではこれが無視される。新しい `DoborokuShows::SetHidden`（`DoborokuShowArbiter.h`）で、エディタ上の一時非表示も同時に切り替えるようにした（橋・建設・地震・豪雨の全呼び出しを置換）。
   - `Rain_Curtain` は BeginPlay で非表示にしていなかったので、非表示にした。
   - エディタ上で `Flood_RiverSurge` の非表示が外れていたので、`ADoborokuRainDisaster` が読み込み後の最初のエディタ Tick で非表示をかけ直す。
   - PIE で、豪雨の演出中は表示され、終わると非表示に戻ることを確認した。
4. **左マップ中央の交差点（15000,4500）**：街路 030〜 が街路 092〜094 の横腹に53°で当たる T 字路で、扇形の回転タイル3枚＋すき間埋め2枚＋ラスタから輪郭を取った平板（縁が階段状）が重なっていた。`bend()` でそれらを削除し、B を A の縁まで延ばした台形の口 `Patch_Bend_030` を1枚置いた。重なっていたマンホール `NYC_Manhole_031` も削除した（復元用の値はバックアップにある）。
   - 敷地 `HouseLot_*` の幅300未満の部品（玄関までの通路など）がタイルと同じ高さでちらついていた。`seam_dump.py` でこれらを舗装として数えるようにし、`Fill_*` がその下に潜るようにした。
5. **左マップ右上だけタイルの色が違う**：`Fill_*` のメッシュが接線を再計算しない設定（`recompute_tangents=False`）で、タイルの法線マップが正しく効かず、帯タイル `Band_*`（同じマテリアル）より白っぽく見えていた。`town_fill_build.set_tangents` でビルド時に設定するようにし、`fix_tangents()` で `/Game/Doboroku/Map/Patches` 配下の既存の全メッシュ（Fill・Seams・Patches、計216個）を直した。
- `Fill_*` は `ground_dump` → `seam_dump` → `python town_fill.py all` → `build(…, "all")` で作り直した（132チャンク）。
- 残り：丘のすそに貼ったタイル（例：本流東岸の北端 x≈7000, y≈22500）は、斜面が日光を正面から受けて明るく見える。これは水辺の護岸として意図的に舗装している部分なので、変えていない。
- 未使用の `/Game/Doboroku/Map/Materials/CC/MI_Tile_Fill`（明るさ調整の実験用）が残っている。どこからも参照されていない。

## 0.59 別アカウントへの引継ぎ（2026-09-25 セッション末）

- [`Docs/AI開発メモリ_引継ぎ用.md`](Docs/AI開発メモリ_引継ぎ用.md) を、この HANDOFF の §0.51〜§0.58（ルール変更2件、点検演出、下水処理場放流の増量、CPU間隔短縮とマス説明の自動クローズ、サイコロHUDのパネル比率統一、水門・吹き出し・港の島・止まれ標識・一人称の駒の向きの各種修正、右トンネル／途切れた道路の接続／外周車道のゴール延長／砂州削除／川沿い北区間接続などの道路網完成、そして一人称視点のプレイヤーごと選択式化）まで反映した（新規 §49、§0 の未解決課題テーブルと §24 も更新）。**別アカウントで続きを始めるときは、まず同ファイルの「§0 別アカウントで続きを始めるときに」を読むこと。**
- 未解決のまま残っている主な事項（詳細は同ファイル §0 のテーブル）：マップ全体の仕上げ（マスが歩道からはみ出す所、損傷した橋の仮モデル）、ガラス高層ビル6棟の差し替え、倉庫の設置場所、水門の設置場所（仕様上は河口だが現在は支流中流）、NPC車の交差点重なり、実機キーボード操作の確認、人間2人以上での一人称視点プレイの確認。

## 0.58 直近の作業（2026-09-25）: 人間プレイヤーの一人称視点を選択式に

ユーザーの指定は3点：プレイヤーごとに選べる、ゲーム中いつでも切り替えられる、初期値はオフ。
- **設定の保存先** `UDoborokuFirstPersonSettings`（新規C++、GameInstanceSubsystem、`Source/doboroku_dev/DoborokuFirstPersonSettings.*`）。1P〜4Pのフラグを持つ。
  - `OnWorldInitializedActors`（どのBeginPlayよりも前）の時点で、Doboroku_Main が `bHasSavedGame=false` で開かれたら全員オフに戻す（タイトル・もういちど）。ミニゲームから戻ったときはそのまま保つ。
  - BPから使う関数：`DoborokuGameLibrary.IsFirstPersonEnabled(PlayerNumber)` / `SetFirstPersonEnabled`。
- **切り替えの操作** サイコロHUD（`UDoborokuDiceTurnWidget`）のパネル左上に「目線カメラ：オン/オフ［V］」ボタンを追加した。人間の手番でパネルが出ている間だけ表示される。
  - キーボードの V、パッドの Y（FaceButton_Top）でも切り替わる（IInputProcessor、消費するのはこの2キーだけ）。
  - 切り替わるのは DisplayedTurnPlayer のフラグ。CPUの手番では何も起きない。
- **カメラ（BP_BoardCamera EventGraph）**
  - `bFocusedPieceIsTestSubject` = NOT IsCPUPlayer AND IsFirstPersonEnabled(PlayerNumber)。以前は「1Pの人間」固定だった。
  - 終了条件に「NOT bFocusedPieceIsTestSubject」をORで追加した。歩いている途中でオフにすると、盤面カメラへ戻る。
  - 開始条件から「NOT bWasFocusedPieceMoving」を外した。歩いている途中でオンにすると、その場で一人称になる。
- **PIEで確認した内容**（1P人間＋CPU3人）
  - 初期値オフのまま1Pを歩かせると、盤面カメラのまま。
  - Vでオンにすると次の歩行が一人称になる。歩行中にオフで盤面へ、歩行中にオンで一人称へ切り替わる。到着すると盤面へ戻る。
  - ミニゲームの復帰経路（`SaveStateForMinigame`→`open_level`）を通しても設定が残り、新しい盤面を開くと全員オフに戻る。
  - 2P〜4Pのフラグは1Pを変えても変わらなかった。ただし、人間2人以上での実プレイは未確認。

## 0.57 直近の作業（2026-09-25）: 川沿いの北の区間をつなぎ、つなぎ目を仕上げ

- **家33の移設**：川沿いの道路の北の区間（16→095）は、`Town_House_center_33` と `HouseLot_center_33` がかかっていた。
  - 近くには、道路の通り道を避けて家を置ける空き地が無かった（`house33_move.py`。隣の家と一緒にずらしても家35にぶつかる）。
  - ユーザーの選択で、スタート付近の `Town_Street_016` 沿いの空き区画へ、元の大きさのまま移した。敷地は `DA_Lot_Tight`・前庭250（奥行き2615）、家の高さは敷地−740（元の関係のまま）。元の位置は `house33_move_backup.json`。
  - ゲーム開始時のカメラでスタートのマスを隠さないことを確認した。
  - **注意**：空き区画の探索は、`seam_dump.py`（平らな舗装＋名前の決まった建物）だけでは市役所 `Town_Cityhall_left_49` を見落とした。全部の物を拾う `obstacle_dump.py` を使うこと。
- **北の区間**：`Link_R2_*`（9172）を通した。
  - 道路にかかる植え込み・飾りのマンホール・ごみ箱・木 `River_Tree_2` は脇へずらした。
  - 095の転回広場は削除した。
  - T字路にかぶさっていた `River_Tree_1` も移した。
- **つなぎ目の仕上げ**（`road_finish.py`）：
  - `trim_to_line`：斜めに交わる所で、道路の端の1枚の角が相手の道路の向こう側の縁を越えないよう、長さを縮めた。対象は095、16、085、東端の南北の角。
  - `clip`：角の平板を、その縁の線で切り取った。
  - `cut_crossings`：新しい道路の上を横切る、道路より高い歩道（明るい帯に見える）を、道路の縁で切り分けた。元の値は `cut_crossings_backup.json`。
- 下地タイルを作り直し（132チャンク）、NPC車の道路網を取り直した（203枚）。
- PIE で確認済み：スタートの画面、16のT字路（NPC車が通行）、095の交差点。

## 0.56 直近の作業（2026-09-25）: 外周の車道をゴールまで／交差点・行き止まりの仕上げ

- **外周の車道をゴールまで延長**（`Tools/TerrainGen/goal_road.py` → `road_link_build.polyline("Town_Road_G", "goal_road_plan.json", "Town_Road_235")`、生成物は `Town_Road_G00〜22`）。
  - 車道はルートの左2000を通っているが、マス25〜27の東側は港の水面なので、元の計画（`plan_corridor.py`）はそこで車道を作っていなかった。
  - 新しい経路：`Town_Road_235` の向きのまま800直進 → マス25と26の間でS字に歩道を横切る → 内側（西）を並走 → マス27の83°の角は半径2200の円弧 → ゴールの手前。
  - 折れ線を細かい直線部品に切り、曲がる継ぎ目は `半幅×tan(曲がり角/2)` だけ延ばし、高さを交互に+1して重ねている。マスの円からの余白は既存の車道と同じ（縁から約700）。
  - 終点には転回広場 `Patch_Circle_Goal` を置いた。ゴールのマスにかからないよう、終点の1200手前・ルートから離れる側へ500ずらしている。
- **交差点の仕上げ**（`junction_mouths.py`（ホスト）→ `road_finish.py`（エディタ）、平板はすべて `M_Asphalt_Dark_Gray_Dark`、`Patch_*`、フォルダ Town/Patches）。
  - 口：`SM_road_009` は車線の両側に縁石と歩道の帯が一体なので、街路が道路の横腹に突き当たる所では、車道に縁石の壁がある見た目になる。口の部分の縁石と歩道の帯を、縁石の上面+1の平板で覆った。5か所：既存の2か所（`RM_Street_IslandA_00`、`RM_Street_S2_00`）と、今回つないだ11・19・24。
  - 角：斜めに交わる街路タイルは目地の線がちぐはぐに交差するので、2枚をまとめて1枚の平板で覆った（`Patch_Corner_*`）。東端の道路の南北の角、島の街路（18）、川沿いの道路の両端。
- **川沿いの道路**：本流の東岸の街路085と16を、南北の街路 `Link_R_*`（9138）でつないだ。道路にかかる木2本・植え込み・ごみ箱は脇へずらした。16→095の区間は家（`Town_House_center_33`）がかかるので通していない。
- **転回広場**（`road_finish.circle_end`）：つなぐ先の無い行き止まりの先に、半径1250の円を置いた。029（広場の前）、075・084（島の水辺の手前）、095（川沿い）、049（トンネル横の丘。地面を削った）の5か所。
  - 円の高さは、周りの歩道の上面+1にそろえた（歩道の端が円の縁で止まって見えるように）。
  - 049の脇で丘の上に54高く乗っていた `Town_Sidewalk_203` は、反対側の歩道と同じ高さに下げた。
- **そのままにした行き止まり**：
  - トンネルの奥、橋の予定地
  - `RM_Street_C_00`（岸壁の手前。円を置く場所が無い）
  - `Town_Street_063`（先が土砂崩れの演出の現場と公園）
  - スタート付近の土の歩道（車道ではない。`road_ends.py` はこれも行き止まりとして数えてしまう）
- 地形と道路が変わったので、下地タイル `Fill_*` を作り直し（131チャンク）、NPC車の道路網を取り直した（195枚）。
- PIE で確認済み：ゴールまでの車道と転回広場、19の口、東端の角、島の角、川沿いの道路、049の転回広場。

## 0.55 直近の作業（2026-09-25）: 右トンネルの中まで道路／途切れた道路をつないだ

- **右トンネル**（`Tools/TerrainGen/tunnel_r_build.py`）：`Facility_Tunnel_R` は左と同じモデルで、道路の終わり方も左の延長前と同じだったので、左の配置をトンネル基準の座標でそのまま写した。
  - 屋根の下の地形を道路の勾配どおりに掘った（240頂点、元の高さは `tunnel_r_dig_backup.json`）。
  - 道路 `Town_TunnelRoad_04b` を局所 x −2500〜−849 に足した。勾配は5.3%で、手前の道路の下に30潜り込ませて継ぎ目を隠している。
  - 突き当たりに暗い板 `Tunnel_R_Dark` を立てた。
- **途切れた道路の洗い出し**：`road_ends_dump.py`（エディタ）→ `python road_ends.py`（ホスト、`road_ends.json`）→ `python road_ends_map.py`（`road_ends_map.png` に番号付きで描く）。行き止まりは27か所。つながなくてよいと判断したのは次の端：トンネルの奥、スタート、橋の予定地の川岸、川岸・海岸で終わる街路、路肩の待避所。
- **つないだ所**（`road_link_build.py` の `link(番号, 長さ, 相手)` / `segment(...)`、生成物は `Link_*`、フォルダ Town/Links、地形の元の高さは `road_link_backup.json`、`undo(番号)` で戻せる）：
  - 24：右トンネルの道路 → 外周のルート車道（2300）
  - 19・11：右マップの街路の西端・北端 → 外周のルート車道（500・600）
  - 18：右マップの島の街路 → 隣の街路（800）
  - 16：左マップの街路 → 川沿いの遊歩道（8200）。道路にかかる木 `River_Tree_1` は脇へ1150ずらした。
  - 20・17：左マップ東端の2本の通りを東へ1650延ばし、南北の道路 `Link_E_*`（7649）で結んだ。ビル `Town_Bld_07` と公園 `Park_22` を避けるため東へ900ずらし、丘を削って45°の法面にした。削った範囲にあった森の木（フォリッジ）は取り除いた。
- **つながなかった所**：13（広場で終わる街路。つなぐとボードのルートのすぐ横をスタートまで並走する）、22（外周のルート車道の南端。延ばすとゴールまでのマス3つのすぐ横を通る）、12（山を越える）。
- 地形を変えたので、下地タイル `Fill_*` を作り直した（131チャンク）。NPC車の道路網に `Link_*` の街路タイルを加えた（`town_cars.STREET_PREFIX`、187枚）。
- PIE で確認済み：右トンネル、24、16、東端の道路（NPC車も走行）。

## 0.54 直近の作業（2026-09-25）: 防波堤へ続く砂州を削除

- ゴールの岬の付け根（x≈−29000, y≈−27500）から防波堤 `Facility_Breakwater` の南端（x≈−14000, y≈−23000）まで斜めに延びていた砂州（地形の盛り上がり）を、ユーザーの指示で海底まで下げて消した。防波堤は海の中に立つ形になった。
- 手順：エディタで `get_height_in_region("Landscape", 698, 703, 186, 101)`（x −31000〜−12500、y −30500〜−20500）を読んで `Tools/TerrainGen/spit_remove_backup.json` に保存 → `python spit_remove.py`（ホスト）→ `spit_remove_new.json` を `set_height_in_region` で書き込み。
- 下げ方：z>−300 の頂点のうち、タイル `Fill_*` の下でない所を下げる。タイルの縁から100までは元の高さのまま、そこから700かけて海底の高さ −650 へ下げる。高くすることはない。2676頂点で、最大671下げた。
- 海 `Water_Ocean` は y≈−5000 より北の陸を囲む線の外側を水にする仕組みで、砂州はその外側だったため、地形を下げるだけで海になった（輪郭線は変更していない）。
- 元に戻すときは `spit_remove_backup.json` を同じ範囲に `set_height_in_region` で書き戻す。
- PIE で確認済み：砂州は消え、岬の縁もタイルから直接海になった。

## 0.53 直近の作業（2026-09-25）: 川沿い・海沿いに残っていた芝もタイルに（左右まとめて作り直し）

- ユーザー指摘「川沿いなど不自然に緑が残っている」。原因は、タイルの範囲が「町の輪郭（舗装・敷地・建物を半径3500でまとめた範囲）」の内側だけで、町と水の間の帯（本流の両岸・支流・海沿い）が輪郭の外になっていたこと。町の中でも、低い土地（z<−40）と急な坂（30%超）は芝で残していた。
- 左右を1つの計画 `python town_fill.py all` にまとめ、`town_fill_build.build(start, count, "all")` で作り直した。生成物は `Fill_*`（130チャンク）。旧 `Fill_*` 53個と §0.52 の `FillR_*` 53個は削除した。左右を分けたままだと、境目の x=3000 付近の本流の岸がどちらの計画にも入らないため。タイル模様の向きは、本流より東が左マップの向き（16°）、西が右マップの向き（90°）。
- 水辺の追加ルール（`all` のときだけ有効）:
  - 追加する所：町から6000以内・水から5000以内・z<250（丘と森は除く）・水面の直前（z≧−135）まで。町と地続きの所だけにして、湾の岩のまわりを除いた。
  - 水から2000以内なら、上限を3000延ばして水際まで届かせる（西の岸に細い芝の帯が残ったため）。
  - 水辺では坂の上限を外す（岸の斜面が護岸のようになる）。
  - 水辺を足した後に輪郭をかけ直す（元の輪郭と水辺の帯の間のすき間が残ったため。マス6の南にあったくさび形の芝）。輪郭処理は、距離の近似計算で縁を削ることがあったので、元の範囲を必ず残すようにした。
  - タイルの縁は、今あるタイルから2マス以内に限り、水面の下（z=−175）まで伸ばす（土手の面が水際に見えないように）。
- 診断用に `FILL_DBG="x,y;x,y" python town_fill.py all` を追加。その点がなぜ芝か（町の範囲／公園／障害物／舗装の下／水辺か／高さ）を表示する。
- PIE で確認済み：本流の両岸、マス6の南、ゴール付近の岬、西の岸、全景。芝が残っているのは町の外だけ（防波堤へ続く砂州、左マップ東端の海岸、湾の岩、森との境目）。
- 未整理：使わなくなったメッシュのアセット（旧 `SM_FillR_*` 53個など、`/Game/Doboroku/Map/Patches/Fill`）が残っている。どこからも参照されていない。

## 0.52 直近の作業（2026-09-25）: 右マップを全面タイル化

- 左マップ（§0.46）と同じ方針で、右マップ（本流の西、x<3500）の町を地面に沿わせたタイルのメッシュ `FillR_xx_yy`（53チャンク、`MI_Tile_Block`、フォルダ Town/Fill）で覆った。芝を残すのは、公園・住宅の庭と敷地・低い土地（水辺）・急な坂（本流の西岸の堤防 `Levee_W` の土手など）・町の外だけ。
- 流れ: `seam_dump.dump()` と `ground_dump.dump("ground_right.json", -48000,-28000,3200,28000,200)`（エディタ）→ `python town_fill.py right`（ホスト。`town_fill_plan_right.json`、プレビュー `town_fill_preview_right.png`、マスク `town_fill_plan_right_mask.json`）→ `town_fill_build.build(start, count, "right")`（エディタ、1回20チャンクで約10秒）。元に戻すときは `town_fill_build.clear("right")`。
- スクリプトの変更（元のファイルは `*.bak_20260925`）:
  - `town_fill.py` に左右の切り替え（`SIDES`）を追加。右は x≥3000 を切り捨てて、左の `Fill_*`（x≥3000）と重ねない。
  - **計画範囲を町の外へ `TOWN_R×2+3000` 広げた。** これまでは範囲の端で輪郭の収縮が効かず、町が範囲の端に接すると一直線の帯が残っていた（右マップの最初の計画で発覚。左マップは作り直していない）。
  - `seam_dump.py` に `toggle` を追加：非表示の平らな部品と、BuiltSwitch の `HideWhenBuilt` に入っている平らな部品。右マップでは、その下は奥まで敷き、高さは重なる部品のうち一番低い面の下に抑える。下水処理場は、建設前の工事現場 `Site_Sewage_00` と建設後の敷地 `Sewage_Site_Base` の形が違うため、この処理が無いと建設の前後どちらかで芝の線が出る。
  - `seam_dump.py` の障害物に `Town_Mid`（中層ビル）・`SF_Bakery`・`SF_ConvenienceStore` を追加（`_Apron` は舗装のまま）。
- 右マップの古いすき間埋め `Seam_*` 57個のうち、新しいタイルで完全に覆われる44個を削除した（名前は `Tools/TerrainGen/seams_right_remove.json`）。残した13個は芝の上にはみ出している物で、高さは「足元の最高点＋3」の平らな板なので新しいタイル（地面＋2）より常に上にあり、チラつかない。
- PIE で確認済み: 右マップ全景・支流と本流の間の島・下水処理場のまわり（建設前と、`BuildMajorConstruction(p,3,"SewageTreatmentPlant")` で建てた後の両方）。芝のすき間や一直線の縁は無し。

## 0.56 直近の作業（2026-09-25）: サイコロHUDの縦つぶれ

- 配布のパネル画像（`doboroku_dice_ui_ue_ready_v2.zip` の 480×120＝4:1）は、元のアトラス（`99_Source_Atlas.png`）から切り出すときに縦が縮められていた。アトラス上の比率は、手番パネル 約2.55:1（上のきらきら込み）、CPU・結果パネル 約3.45:1。
- 画像は作り直さず、`UDoborokuDiceTurnWidget::LayoutPanel` で状態ごとに表示枠をその比率にした。経緯：まず元の比率どおり（手番 480×188、CPU・結果 480×139）→「大きさが違いすぎる」→ 外枠の高さを揃える（手番 401×157）→「横幅も揃えて」。2種類のパネルは元の絵の比率が違う（手番の外枠 約2.9:1、ほか 約3.45:1）ので、幅・高さ・ゆがみなしは同時に満たせない。ユーザーの選択で**全パネルの外枠を 401×128 に統一**（手番は縦−8%、ほかは縦＋10% のゆがみを許容。手番の画像はきらきら込みで 401×145、外枠は画像の高さの88.5%）。重ねるサイコロ・数字・効果画像は枠に対する割合で配置、数字のフォントは46。`WBP_TurnHUD` の `DiceTurnUI` の枠は 401×201（上端 −251）。PIE で手番・振っている最中の両方を確認。

## 0.55 直近の作業（2026-09-25）: 点検演出／下水処理場の放流を増量／CPU手番の自動進行

- 点検演出（新規 C++ `ADoborokuInspectionShow`、レベルの `Show_Inspection`）：`InspectDisasterPrevention` の成功時に `GameState.InspectionCount` を+1 するようにし、その増加で再生する。カメラが 橋の耐震補強 → 建物の耐震補強 → 水門 → 擁壁 を順に巡り（カメラ位置は各施設の既存演出と同じ）、施設を光らせて「異常なし！」、最後に「点検完了！ 町の防災施設はどこも異常なし／安全ポイント +1」。全体で約11秒。ターンの停止は新しい `bInspectionEventBlocking`（`IsTurnInputBlocked` の OR と `GShowFlags` に追加）、ほかの演出とは `DoborokuShowArbiter` で順番待ち。PIE で開始〜停止解除まで確認。
- 下水処理場の放流（`outfall_plume.py` の `rebuild_outfall()`）：旧水路は地面と敷地の床板に埋もれ、水は 12×7m の板だけだった。処理場の壁から平らな水路（幅14m、水面12m）→ 海岸の斜面に沿った放流路（約25°）→ 海に入った所から泡の帯、の順に作り直した（`Sewage_Outfall_Chute` を新規、`ShowWhenBuilt` に追加）。泡の帯の起点も移した（`MOUTH` / `YAW` −100）。
- CPU の間隔：`BP_DoborokuGameMode` がゲーム開始時に設定する `CPUTurnDelay` を 5.0→3.5、デバッグ設定の `Slider_CPUDelay` の初期値も 3.5。
- CPU の手番のマス説明：`UDoborokuDiceTurnWidget::UpdateCPUTileExplanation` が、表示中の手番（`DisplayedTurnPlayer`）が CPU なら 3.5 秒（`CPUTileExplanationTime`）で `GameMode.OnTileExplanationConfirmed`（ボタンと同じ処理）を呼んで閉じる。人間の手番はボタン待ちのまま（PIE で、人間の手番では閉じないことを確認）。

## 0.54 直近の作業（2026-09-25）: 通常クイズの正解発表のルビ／下水逆流の説明文／点検の仕様確認

- 通常クイズ `WBP_Quiz`：正解発表の帯 `TXT_Note` を RichTextBlock に差し替え（`Tools/UI/ruby_text.py`、ゴール後クイズ §0.51 と同じ手順）、「せいかいは A ！」×4 を「正解〈せいかい〉は A！」に、初期文言を「ゴールしたので見ているだけです」に。帯 `NoteBorder` は縦 0.295〜0.405。PIE で表示を確認済み。
- 豪雨・下水の逆流の被害メッセージ（`DoborokuRainDisaster.cpp` の `DamageMain/DamageSub` の2番）：「マンホールから水がふき出した！」／「川の水が下水管を逆流してきた！　水門がなかったので、防げなかった」。PIE で確認済み。
- 点検（仕様書 §7.2・§9.2・§11.1）：実装 `InspectDisasterPrevention` は仕様どおり（条件：防災建設4種すべて完成・被害なし・コイン1枚以上 → コイン−1、安全＋1、フラグなし）。**§9.2 の「短い点検演出」は未実装**（得点の表示だけ）。

## 0.53 直近の作業（2026-09-25）: ルール変更2件（ユーザー決定、確定版仕様書からの変更）と CPU 行動結果の文言

- **ゴール後クイズの参加上限（仕様書 §4.4／§7.5「各プレイヤー最大3問」）を撤廃**：ゴール後の待ち時間対策。`BP_DoborokuGameState::RunPostGoalQuizPhase` の `PostGoalQuizAnsweredCount < 3` の比較4か所を `< 999999` にした（回数の記録 `RecordPostGoalQuizResult` はそのまま）。PIE で、5問答えたゴール済みプレイヤーが次の問題の参加者に入ることを確認。
- **防災成功ボーナス（仕様書 §10.4「安全＋1」）を＋2に**：`ProcessDisasterCandidate` の `SafetyPoints + 1` 6か所（主要建設・防災建設・グレードアップ防御）を `+ 2` に。演出メッセージの「安全ポイント +1」3か所（`DoborokuBridge.cpp` / `DoborokuQuakeBuildings.cpp` / `DoborokuRainDisaster.cpp`）も「+2」に。PIE で、堤防が浸水を防いだとき安全ポイントが 2→4 になることを確認。1回の災害で入るのは1か所だけなので、上限は1災害あたり2点。
- CPU 行動結果：「道路舗装を建てました」「〜の耐震補強を建てました」を「〜を行いました」に（`UDoborokuGameLibrary::AddAutoRuby` の固定フレーズ）。建物・施設（下水処理場・水門など）は「建てました」のまま。
- 仕様書（`Docs/土木すごろく_ゲーム仕様書_確定版_v1.0.md`）の本文は書き換えていない。

## 0.52 直近の作業（2026-09-25）: 放流・水門・吹き出し・港の島・止まれ標識・一人称の駒の向き

- 下水処理場の放流（`Tools/TerrainGen/outfall_plume.py`）：`MI_Outfall_Water` を Speed 0.7→2.6・FoamStart 0.8→0.35 に。放流口から海へ広がる泡の帯 `Sewage_Outfall_Plume`（新規 `M_OutfallPlume`、Unlit 半透明の Custom HLSL）を追加し、`BuiltSwitch_SewagePlant.ShowAfterBuilt` の最後に入れた（演出の最後に放流口から伸びる）。向きは yaw −108（港のクレーンの陰を避け、桟橋と砂浜の間の水面へ）、高さ −95（−142 だと PIE の波に埋もれた）。放流の板 `Sewage_Outfall_Water_1` も −110 に上げた。演出カメラ（CameraOffset (1000,−8900,6485)、Rotation pitch −38 / yaw 75）を、処理場と放流の両方が入る位置に変えた。
- 水門（`Tools/TerrainGen/watergate_channel.py`、変更前は `watergate_channel_backup.json`、`restore()` で戻せる）：水門は川の中心から西へ600ずれていた。東岸は道路（川の中心から+1425）が川べりに沿っているので水門を動かせず、水門の前後±5000の区間で川筋（地形）を600西へ寄せて、水門に対して左右対称にした。`Water_River_Branch` のスプライン点1・2の川幅を+900（寄せた西岸まで水面が届くように）。**仕様上の水門の建設予定地は「河口」**（マップ生成手順 v1.1 §5）で、今の位置は支流の中流。移設するかはユーザーに確認中。
- 吹き出し（`ADoborokuFacilityBubble` / `ADoborokuTrafficCar`）：近くで駒が歩いている（`bIsMoving`）間だけ表示し、止まったら同じフレームで消す。旧 `ShowTime`（新しく近づいた駒に5秒）は廃止し、`MovingHoldTime`（既定0）に置き換えた。PIE で、止まっている間に表示されるフレームが0であることを確認済み。
- 港の離れ島2つ（(-23700,-21250) と船の先の (-26000,-16600)）を海底の高さ（約−550）まで下げた。変更前は `harbor_islands_backup.json`。港の南を東西に横切る細長い陸地は本土とつながっているので残した。
- 止まれ標識：工事マス横の `SF_StopSign_00`〜`06`（ルートから0.7〜2.4m）を削除。`street_furniture.py` も、旧 US 標識の位置には置かないように変えた。T字路の7本（07〜13）は残した。
- 一人称の駒の向き：`UDoborokuGameLibrary::GetPieceFacingTarget`（新規）。一人称のとき（視点がどれかの駒）は、待機中の駒が全体カメラ（プレイヤーのポーンのカメラ）の方を向く。それ以外は今までどおり、今のカメラの方を向く。`BP_PlayerPiece::Tick` の `GetPlayerCameraManager→GetCameraLocation` を、この関数に置き換えた。

## 0.51 直近の作業（2026-09-25）: サイコロHUDの揺れ／ゴール後クイズの説明／マス説明の改行

- サイコロHUD（`UDoborokuDiceTurnWidget::NativeTick`）：フェード計算が `Target > Op ? +Step : -Step` だったため、表示中（Op=1）に毎回1段下がり、不透明度 1.0⇔0.93・拡大率 1.0⇔0.996 を2〜3フレームごとに往復していた。これが「ずっと小刻みに揺れる」の真因（§0.50 のアイコン揺れ撤去とは別）。`FMath::FInterpConstantTo` に変更。PIE で表示中80フレーム連続で 1.0 一定を確認。
- ゴール後クイズ（`WBP_PostGoalQuiz2`）：説明帯 `TXT_Note` をルビ付き RichTextBlock に差し替え（`Tools/UI/ruby_text.py`）、文言を「ゴール後クイズ　ゴールした人だけが答えるよ（正解〈せいかい〉で知識〈ちしき〉＋1）」に。帯 `NoteBorder` を縦 0.300〜0.405 に広げて枠内に収めた。結果表示「せいかいは A ！」×4 も「正解〈せいかい〉は A！」に（隠し `TXT_Timer` 経由で `TXT_Note` に写される作り）。PIE で表示確認済み（結果表示の見た目は未確認）。
- マス説明（`WBP_TileExplanation`）：`TXT_Description` の自動折り返しが実寸より狭い幅で働き、手動改行の行を途中で切っていた（「選ん／で、」）。自動折り返しを OFF にし、全文を1行24字以内・2行に書き直した（`Tools/UI/tile_texts.py` の `apply()`）。PIE で建設マスが2行で表示されることを確認。

## 0.49 直近の作業（2026-09-24）: 水門を Tripo モデルに差し替え

- ユーザー提供の `Docs/マップ/3Dモデル/水門.zip`（OBJ）を取り込んだ。ファイル名が日本語なので、展開後に ASCII 名（watergate.*）へ変え、.obj の mtllib と .mtl の map_Kd も書き換えてから `import_models.run(["WaterGate"], src)` → `bake_models.bake("WaterGate")`（全幅7300で焼き込み）。
- 配置は `Facility_WaterGate`（フォルダ Facilities、Movable、常時ロード）。支流の y≈6500、今までの場所から門の軸方向に600ずらし、倍率0.62、底 z=−350、yaw −169.6（正面＝下流＝南のカメラ側）。
  - 倍率と位置の決め方：西岸の道路（`Town_Road_128`〜`135`）とガードレールが川べりに沿っているので、両岸の道路・遊歩道に当たらない最大の大きさに合わせた。支流のほかの場所は、どこも片岸がすぐ道路か遊歩道で、河口は川幅が広すぎた。
  - **モデルの底は画像の「地面」なので、川底（−760）ではなく岸の高さの少し下（−350）に置く。** 川底に置くと下半分と袖壁が水に沈み、浮いて見えた。
- `BuiltSwitch_WaterGate.ShowWhenBuilt` を新しいモデル1体に差し替え、基本形状の仮の水門（`WaterGate_*` 34部品）は削除した。元に戻すときは `watergate_build.build()`（部品を作り直し、ShowWhenBuilt にも登録し直す）→ `Facility_WaterGate` を削除。
- PIE で確認済み：開始時は非表示、`BuildDisasterPrevention(p, 2, "FloodGate")` で演出が始まり、演出カメラに川をまたぐ水門が映る。演出後、手番のブロックが解除される。

## 0.50 直近の作業（2026-09-25）: 修正6件の続き

- サイコロ HUD：
  - 回転中のサイコロの絵を ±12°・約5Hz で左右に振っていたのをやめた。これが「揺れ」の原因だった。効果線の点滅もゆるやかにした。
  - 1の目の画像で、赤い点が上の縁に描かれていたのを直した。PowerShell の配列が平坦化されていた。
- マス説明：
  - 名札をルビ付きの画像 `T_Supervisor_Name_Ruby` に差し替えた。
  - 説明文は、意味の切れ目に手で改行を入れ、すべて2行以内にした（`Tools/UI/tile_texts.py` の `apply()`、折り返し幅 1150）。
- CPU の行動結果：`AddAutoRuby` → `ExpandRuby` を通して RichTextBlock に表示する（例：「2Pが橋の耐震補強（たいしんほきょう）を建（た）てました」）。
- 駒の顔の黒つぶれ：駒のマテリアル全14個に、基本色による弱い自己発光（100）を加えた。
- 下水処理場の水面：Niagara では作れないため、動くマテリアルで表現した（`Tools/TerrainGen/plant_water.py`）。
  - 沈殿池2つは、波紋・回るかき寄せ機の腕・縁のあふれ泡。反応槽は、泡。
  - 建設演出では、本体の直後に現れる。

## 0.49 直近の作業（2026-09-24 夜）: UI・操作・演出の修正10件

- タイトル画面：選択中ボタンの黄色い縁取り（`Glow_Start`/`Glow_End`）を `RenderOpacity 0` で非表示にした。
- 人数・CPU強さの設定画面：中央の値表示を作り直した。
  - 角丸パネルと下の厚み（`*ValueDepth`）を付け、フォントを BIZ UDゴシック Bold（`/Game/Doboroku/UI/Fonts/F_BIZUDGothicB`）にして、文字を中央に置いた。
  - パネルの色は選択に連動する（Tick の `SetBrushColor`）。人数は黄・青・赤・緑、CPUの強さは緑・青・赤。
- ゲーム開始説明の「ゲームスタート！」ボタン：枠を画像と同じ 3:1 にして、縦のつぶれを直した。
- クイズの回答者バッジと、サイコロ HUD の画像：2のべき乗サイズとミップマップで作り直した。サイコロの目の画像は端が切れていたので描き直した。
- サイコロ HUD（`UDoborokuDiceTurnWidget`）：状態が切り替わる前に 0.35 秒の猶予を入れて、揺れとチカチカを止めた。
- マス説明 UI：現場監督の名札を人物の下へ移し、説明文を上下中央に置いた。
- 演出メッセージを、ひらがなの分かち書きから漢字＋ルビに書き換えた。
  - 対象は橋・地震・豪雨・建設の各演出。書き方は `{漢字|よみ}` で、`SetWidgetText` の中でルビ用の書式に変換する。
- 下水処理場：`Tools/TerrainGen/sewage_site.py` で敷地を作った。
  - 暗い色の敷地・車道からの進入路・植え込みを加え、演出を段階的にした（敷地 → 本体 → 放流路 → 植え込み）。
  - 模型の明るさは 0.072。本体の中に食い込んでいた公園 `Park_00` の小物は、北へ 900 ずらした。
- パン屋：マス8の北（-10290, 4062）に移し、正面を南（カメラ側）に向けた。
- 一人称視点：カメラの近くにいる他の駒を一時的に非表示にするようにした。赤・緑の泳ぎ用メッシュに青のマテリアルが付いていたのも直した。
- キーボード：次の3つを直した。
  - パッド用メニューが、押せるボタンの無いときもキーを消費していた。
  - パッド用メニューが、ボタンにフォーカスを移していた。
  - サイコロ HUD のボタンが、クリックでフォーカスを奪っていた。
- 未確認：
  - キーボードでの実際の操作。Python からは Pawn のキー入力を送れないため。
  - 一人称視点で他の駒の色がおかしくなる現象そのもの。再現できず、原因と考えられる状況への対策を入れた。

## 0.48 直近の作業（2026-09-24）: ガードレール・止まれ標識・コンビニ・パン屋

- ユーザーが `Docs/マップ/3Dモデル/` に追加した4点（コンビニ.zip / パン屋.zip / ガードレール.zip / 止まれの標識.zip、いずれも Tripo の OBJ）を取り込んだ。
  - 取り込み `import_models.run([...], src)`（取り込み元フォルダを引数で渡せるようにした）→ 焼き込み `bake_models.bake(lid)`。
  - 大きさ：ガードレール 長さ1500×高さ347、標識 高さ1300、コンビニ 4200×2810、パン屋 3000×2060。アセットは `/Game/Doboroku/Map/Models/<ID>/SM_DT3D_<ID>`。
  - **正面はほかの Tripo モデルと同じローカル +Y**（yaw = 向けたい方向の角度 − 90）。パン屋の背面は真っ白なので、正面は南（カメラ側）に向ける。
- 配置は `Tools/TerrainGen/street_furniture.py`（`plan()` で確認、`clear()` → `build()` で作り直し）。生成物は `SF_*`（フォルダ Town/StreetFurniture）。
  - 止まれ標識14本：工事マス横の米国式 STOP 標識 `Prop_Sign_*` 7本を削除して同じ位置に置き換え（南向き）。ほかに T 字路の側道側の左の路肩に7本（接近する車の方を向く。カメラからは裏が見えるものもある）。小物と重なる所には置かない。
  - ガードレール20枚：道路の外側の地面が大きく下がる（水辺・坂）所に沿って置く。主に支流沿いの道路と港の脇の道。マス・ベンチなどの小物の近くは除外。
  - パン屋：トンネルへ向かう道（`Town_TunnelRoad_03`）の脇、南東向き。コンビニ：ルートの U ターン道路の内側（`Town_Road_144`）、道路向き。どちらも足元に舗装の板（パン屋はベージュ、コンビニはアスファルト）。コンビニは水路と歩道に挟まれて駐車場を置く奥行きが無い。駐車場付きの配置（`SHOPS` の `lot=True`）は、場所ができたら使える。
- 未確認：PIE での見た目（エディタのビューポートで確認済み。マテリアルは既存の DT3D 住宅と同じ `M_DT3D`）。

## 0.47 別アカウントへの引継ぎ（2026-09-24）

- **別のアカウントの Claude が続きを行う。最初に [`Docs/AI開発メモリ_引継ぎ用.md`](Docs/AI開発メモリ_引継ぎ用.md) の「§0 別アカウントで続きを始めるときに」を読むこと。** 作業環境、ユーザーとの約束（日本語で返答、報告の最後に不足アセットの一覧、トークン節約）、未解決の課題、ユーザー確認待ちの事項をまとめてある。自動メモリはアカウントごとに別なので引き継がれない。その内容は同ファイルの §1〜§47 に写してある。
- この HANDOFF に記録が無かった 2026-09-24 の作業（別セッションで実施）：
  - コントローラー対応（Switch Pro）：`UDoborokuPadMenuWidget` を各画面に埋め込み、`BP_BoardCamera` にゲームパッドの A ボタンを追加。ミニゲームの入力割り当ても追加（引継ぎ用 md §44、CLAUDE.md「2026-09-24 コントローラー」）。
  - 説明 UI のふりがな：マス説明・演出メッセージ・ミニゲームの説明と結果・ゲーム開始説明の画像（引継ぎ用 md §45、CLAUDE.md 末尾）。
- 次の候補：右マップの全面タイル化（§0.46 と同じ手順）、マップ全体の仕上げ。そのほか、ユーザー確認待ちの3件がある（ガラス高層ビル6棟の差し替え、倉庫の設置場所、STOP 標識の削除）。

## 0.46 直近の作業（2026-09-24）: 左マップを全面タイル化、道路の抜け、トンネル

- 全面タイル化の流れ: `seam_dump.py` と `ground_dump.dump("ground_left.json", 3000,-26000,50000,26000,200)`（どちらもエディタ）→ `python town_fill.py`（ホスト）→ `town_fill_build.build(start,count)`（エディタ、1回16チャンク程度）。
  - 左マップ（x>3500）の町の範囲（舗装・敷地・建物を半径3500でクロージングした輪郭）を、地面に沿わせたメッシュ `Fill_xx_yy`（53チャンク、`MI_Tile_Block`）で覆った。
  - 芝を残すのは次の場所だけ：公園（小物の外接箱＋450）、住宅の庭と敷地、地面が−40未満の所、傾き30%を超える所、町の外。
  - 頂点は「地面＋2」の高さに置く。ただし既存の舗装の下では、その舗装面より1.5下に抑えるので、既存の物は必ず上に見える。
  - 左マップの旧 `Seam_*` は削除した（60個）。元に戻すときは `town_fill_build.clear()`。
- 道路: 北・中央・南の通りの東端がタイル1枚ぶん抜けていたので、坂に合わせて傾けたタイル `Town_Street_010g/048g/062g` を追加した（高さの誤差は1未満）。NPC車の道路網は `town_cars.traffic()` で取り直した（167枚）。
- トンネル（`Facility_Tunnel_L`）:
  - モデルは丘に貼り付いた入口で、奥（ローカル x −2200 から後ろ）は屋根で覆われている。穴の中は丘の地形がせり上がっていて、芝が見えていた。
  - 屋根の下の地形を道路の勾配どおりに掘った（元の高さは `tunnel_dig_backup.json`）。
  - 道路 `Town_TunnelRoad_00b` を1620延ばした。
  - 突き当たり（ローカル x=−850）に暗い板 `Tunnel_L_Dark`（`M_TunnelDark`、Unlit）を立てた。

## 0.45 直近の作業（2026-09-24）: 町のタイルの細かい継ぎ目

- 流れ: `seam_dump.py`（エディタ内で平らな舗装・敷地・建物の向き付き矩形を `seam_dump.json` に書き出す）→ `python pave_seams.py`（ホストで実行。ラスタ化とクロージングで、幅2000未満の芝のすき間を検出し、`pave_seams_plan.json` と `pave_seams_preview.png` を出力）→ `pave_seams_build.py` の `build(start, count)`（エディタ内で1回40個ずつ）。
- `Seam_NNN`（120個）: すき間を埋める `MI_Tile_Block` の平板。舗装の下に300潜り込ませている。タイル模様は、いちばん多く接している舗装と同じ向き。
- `SeamCorner_*`（3個）: 道路タイルを扇形に回して作っていた曲がり角（`Town_Street_Corner_050/030`、`Fix_StreetGap_*`、`Town_Street_076`）を、上から1枚のアスファルトで覆ったもの。
- 除外: 公園の小物から1500以内、マスから1350以内、土の道のまわり。地面が水面より低いものは作らない（3か所を除外）。
- 元に戻すときは `pave_seams_build.clear()`。既存のアクターは消していない。
- 見つけた別の問題: NPC 車（`ADoborokuAmbientTraffic`）は前方の車しか見ていないので、交差点で交差する車どうしが重なる。

## 0.44 直近の作業（2026-09-24）: ねじれたガラスタワーの差し替えと追加アセットの評価

- `Town_Bld_05/07/09/11`（TwistedTower）を Tripo の建物に差し替えた。元の値は `Tools/TerrainGen/tower_swap_backup.json`。同じ系統のガラス高層 `Eco_Building_Grid`（`Town_Bld_01/02/04/06/10/12`）は残っている。
- 追加アセットの評価: 使ったのは `Modular_Rural_Cabin` の `Picnic_Table`（×5、公園23か所中11か所に `Park_NN_Picnic`、`park_tables.py`）。倉庫 `SM_Warehouse_Building`（×4）は見た目は合うが、道路につながる空き地が無く未配置（`warehouse_yard.py` は準備済み。どの候補も私道が家にかかる）。
- 使わなかったもの: Rural の松・キャンピングカー（リアル調）、Old West の商品（小さすぎる）、Procedural Building Generator（リアルなスラム調）、`Power_Pole`（仕様書§11で電柱は禁止）、`Road_Sign`（米国式のひし形標識）。
- 工事マス横の `Prop_Sign_02..26`（米国式の STOP 八角形標識、7本）も同じ理由で世界観に合わない。消すかはユーザー確認待ち。

## 0.43 直近の作業（2026-09-24）: 演出・マップの品質アップ（第1弾）

- 災害: 修理（水が引く・ふたが戻る）と防御（堤防があるときの氾濫・擁壁で防いだ土砂崩れ）を PIE で確認した。川の修理は、水が引きながら徐々に薄くなるよう修正。地震で建物が壊れるとき、家を包む土ぼこりが立ち、がれきが上から落ちて跳ねるようにした。
- 建設: 部品がせり上がるときに足元から土ぼこり、ロードローラーの後ろにも土ぼこり（共通部品 `ADoborokuPuff`）。水門を川をまたぐ本格的な形に作り直した。
- 右マップ: 支流西岸に遊歩道（ベンチ・街灯・並木）を追加。家を追加できる空き区画は無かった。
- 未着手: マップ全体の仕上げ（左マップの余白、マスが歩道からはみ出す部分、損傷した橋の仮モデル等）。

## 0.42 直近の作業（2026-09-23）: 豪雨の氾濫・逆流・雨の強化

- 川の氾濫: 平面6枚の継ぎはぎを、川に沿った1枚の濁流面に置き換えた。濁流の先端が上流から流れ下り、地形の低い所へあふれ、泡立った縁と雨の波紋がつく。堤防がある場合は堤防の内側に収まる。
- 下水の逆流: マンホール3つのふたが吹き飛び、濁った水が噴き上がり、しぶきが落ちて、道路に水たまりが円状に広がる。
- 雨: 太く速く密度の高い雨筋、突風の帯、近景の大粒の雨、濃い霧、稲光を加えた。
- PIE で、氾濫・逆流とも発生から定着までをスクリーンショットで確認済み。修復の演出と、堤防がある場合の氾濫は未確認。

## 0.41 直近の作業（2026-09-23）: 土砂崩れ演出と豪雨演出のクオリティアップ

- 土砂崩れ（豪雨・地震共通）: 茶色の板＋せり上がる岩 → 地形に沿った立体的な土砂の塊（崩れた跡の地層・崖を越える崖錐・麓の扇状地）が上から流れ下り、岩20個・倒木2本が崩れた跡から転がり落ちる。豪雨は小石がこぼれてからゆっくり濡れた泥が流れ、地震は一気に崩れて土ぼこりが立つ。演出カメラは土砂全体が見える位置に変更。修復は土砂が先端から引いていく。
- 豪雨: 雨が上へ昇って見えていたのを修正（ワールド座標で下へ落ちる3層の雨筋、風で少し斜め）。雨の円柱はカメラを中心に囲む方式にし、全景（町全体に雨）→被害地点へカメラが寄る流れに変更。
- PIE で豪雨・地震の土砂崩れ、修復、全景→被害地点の流れを確認済み。**擁壁で防いだとき（小石が崖の手前で止まる）は未確認。**

## 0.40 直近の作業（2026-09-23）: 街区の舗装の作り直し／左マップ右下の道路とローラー

- 街区ピースがばらばらに見える → 旧 `Pave_*`（433枚、ワールド軸の格子＋縁石ピース）を撤去した。代わりに `pave_bands.py` で、歩道の外側に街路と平行な平らな舗装 `Band_*`（280枚）を敷いた。左マップは街区ごとに一続きの舗装面になった。
- 左マップ右下の道路の接続 → 舗装後の車道を、マス6の下で折れる1本の中心線に揃えた（幅1500、角は留め継ぎ）。南の街路とは、街路に直角な連結路でT字に接続した。岩と海の方へ飛び出していた部品も解消した（`road_fix_se.py`、元の状態は `road_fix_se_backup.json`）。舗装前の土の道も同じ形に合わせ、吹き出しの車 `Town_Car_3` は行き止まり区間の上に移した。
- ローラーの挙動 → C++（`DoborokuBuiltSwitch`）で、区間の間をベジェ曲線で走り、向きは前後の位置から求めるようにした。経路は、南の街路の角→連結路→車道→川の手前でUターン→歩道→スタート。PIEで毎フレーム記録し、向きの急な振れがないことと、演出後に手番のブロックが解除されることを確認済み。

## 0.39 直近の作業（2026-09-22 夜）: 追加修正とマップ再構成

- ① 道路舗装の「after」吹き出しが舗装前に出る → ルールの IsBuilt は選択した瞬間に立つので、`ADoborokuFacilityBubble` は同じ MajorIndex の
  `ADoborokuBuiltSwitch.bShownBuilt`（演出で実際に切り替わった後）を見るようにした。
- ② 建設メニューがごく小さく出る → レイアウトをテクスチャの `GetSizeX/Y` から計算していた（エディタでテクスチャがコンパイル中だと仮の小サイズ）。素材の実寸を定数で持つよう修正。
- ③ 港とマスの重なり → `Facility_Harbor` を +X に2300移動。
- ④ 耐震補強の対象を青い家→赤い家（`SM_DT3D_House_B2`）に変更（`Town_House_left_13/14`）。
- ⑤ 複数人数のクイズ → `UDoborokuQuizTurnWidget`（`WBP_Quiz`/`WBP_PostGoalQuiz2` の子 `QuizTurn`）が親の `HumanPlayerRef` を
  「未回答の最初の人間」に毎フレーム差し替え、人間2人以上なら「○Pのばん！」を表示（素材 `T_DT_Speech_1..4`）。
- ⑥ 獲得表示のタイミング → `IsTurnInputBlocked`（自分のフラグを除く）が false になってから0.6秒後に表示し、
  表示中は新フラグ `GameState.bScorePopupBlocking`（IsTurnInputBlocked のOR）で次の手番を止める。
- ⑦ ダムが見えない → ダム(幅15000)が幅1500の峡谷に埋まっていた。`set_height_in_region` で下流の谷をダム幅まで掘り、ダムの下は -700 に
  （削るだけ、土砂崩れ現場は元の斜面を復元、浮いた木30本を除去）。元の高さは `Tools/TerrainGen/dam_region_backup.json`。
- マップ: 右マップをU字道路の内側で再構成（`Tools/TerrainGen/plan_right.py` → `rm_plan.json`、適用 `apply_right.py`、生成物は `RM_*`/`HouseLot_right_*`）。
  東西の生活道路2本＋南北道路（北でU字道路に直角合流、南は港へ）、家6軒を敷地付きで道路に向けて配置、2本の道路の間は下水処理場予定地、南に公園。
  平行合流していた北の脇道（`Town_Street_113-120`）ほか旧スタブは削除。中央の島: 連絡路で島の道路と2本の街路を接続し、家3軒を敷地付きで再配置
  （LowPoly 3軒 center_26/27/32 は重なるため削除）、下の街路は海沿いの散歩道に。⑪ `Center_Plaza`/`Center_Parking` を通りまで延長、`Lot_Base_Bld_00` に小道。
  **未着手**: 左マップの余白・森との境界の段階的な緑地・川沿い遊歩道の追加。

## 0.38 直近の作業（2026-09-22 後半）: 不具合修正まとめ（災害/ミニゲーム/ゴール/結果画面/一人称/赤い家）

- **テスト用の道具**: `UDoborokuDebugLibrary`（C++）の `SetPropertyByName(obj, name, "値")` / `GetPropertyByName` —
  PIE中にPythonの `set_editor_property` が「cannot be edited on instances」で拒否するBP変数も書ける。
  `GameState.DebugFixedDice`（int, 0=ランダム）で `RollDice` の出目を固定できる（`SetPropertyByName(gs,"DebugFixedDice","3")`）。
- **①「災害マスで何も起きない」**: 地震の候補「建物の損傷」(DT_Damages 5) と建物の耐震補強 (Prevention 1) に演出が一切無かった。
  新規 `ADoborokuQuakeBuildings`（`Disaster_QuakeBuildings`、対象 `Town_House_left_13/14`、がれき `Quake_Rubble_00..13`）:
  補強完成→赤い耐震住宅(`SM_DT3D_House_Stylized`)へ差し替え／被害→揺れ・傾き・がれき（修復まで残る）／防御→揺れるが無事／修復。
  ブロックフラグ `GameState.bQuakeEventBlocking`（`IsTurnInputBlocked` のOR と `DoborokuShowArbiter` の `GShowFlags` に追加済）。
  地震で起きた土砂崩れ(3)は豪雨アクタが雨なし・揺れで見せるようにした。フリーズ自体は §0.37 の修正後は再現せず。
- **⑨ 赤い家**: 筋交いのある赤い家 = `SM_DT3D_House_Stylized` を耐震補強済みとして扱う（ユーザー指示）。マップ上の9棟は
  LowPoly/B2 に置換し、補強完成時だけ上記2棟が赤い家になる。差し替え時は per-actor の OverrideMaterials を外す（残すと柄が崩れる）。
- **④ ゴール前に結果画面**: ゲーム終了は `TakeTurn`（=サイコロを振った瞬間）で確定し、`OnGameEndHandler` が1.5秒後に `L_Result` を開いていた。
  `WaitGameEndPresentation`（0.3秒ごとに `IsTurnInputBlocked` を確認、60秒で打ち切り）を挟み、演出が全部終わってから
  `bGameEndPending` → `SaveResultsToGameInstance` → `OpenLevel`。
- **② ミニゲーム後の手番**: `SaveStateForMinigame` が `ProcessCellEvent`（=`AdvanceTurn` より前）で呼ばれていたので、戻ると同じ人がもう一度振っていた。
  保存をレベル遷移の直前（到着後の `bMinigameLevelTransitionPending` 分岐、Delay→OpenLevel の前）へ移動。
  **画面2分割**: ミニゲームが追加したローカルプレイヤーを誰も消していなかった。`UDoborokuGameLibrary::RemoveExtraLocalPlayers` を GameMode の BeginPlay 先頭で呼ぶ。
- **③ 橋の車**: `Bridge_Traffic_W/E` の Path が橋の中心線から横に780ずれていた → 橋区間を中心線に、`LaneOffset` 430→380。
- **⑥ 豪雨と堤防**: 仕様どおり「ダム→川の氾濫、堤防→市街地の浸水」（ルールは変更なし）。堤防完成後の川の氾濫は
  水面を堤防の内側幅（横スケール46）に収め、メッセージも「ダムがないので増えたが堤防が町を守った」に。
- **⑤ 結果画面のアニメ**: `PlayAnimation`（ブレンドなし・ループで倒れる動きが繰り返し）→ テンプレートAnimBP `ABP_ResultBlend`（Slotのみ）＋
  `UDoborokuGameLibrary::PlayResultAnimation`（名前に Idle/Clap を含むものはループ、他は1回再生して最後のポーズを保持、拍手へ0.6秒クロスフェード）。
- **⑥ 一人称のカクつき**: `WalkPOVCamera` が駒にアタッチされていて、マスの角で駒の向きがスナップすると同じフレームでカメラも回っていた（1フレーム7〜22°）。
  `bAbsoluteRotation=true` にして RInterp のみで追従（速度5→3）、歩き始めの1フレームだけ駒の向きへスナップ（`bPOVStarted`）。

# 引継ぎメモ（最終更新: 2026-09-22）

- **新規UI（すべてC++のUUserWidget、ウィジェットツリーもコードで構築）**:
  - `UDoborokuDiceTurnWidget`（`WBP_TurnHUD` の子 `DiceTurnUI`、左下）: 旧「いまのばん/でため/サイコロを振る」黒ボックス(`Panel`)は非表示。
    状態は GameState から毎フレーム判定（Hidden / 人間の振る前 / CPU待ち / 回転中 / 出目表示）。クリック=振る→止める→移動確定（既存の Request* を呼ぶだけ）。
    素材 `/Game/Doboroku/UI/DiceTurn/T_DT_*`（結果パネルは焼き込みの「3」とサイコロを消した下地 `*_Base` を作って取り込み）。
    **非表示時に Collapsed にすると Tick が止まって二度と戻らない** → 常に SelfHitTestInvisible＋不透明度0で隠す。
  - `UDoborokuConstructionMenuWidget`（`WBP_ConstructionChoice` の子 `ConstructionMenu`）: 建設モードだけ新UI、グレードアップモードは旧UIのまま。
    行の状態は `GetConstructionOptionInfo`＋`MajorConstructionStates[i].IsBuilt`、決定は `SubmitConstructionChoice(i/-1)` → 親WBPを閉じる（旧ボタンと同じ）。
    マウス（ホバーで選択・クリックで決定）／キー・パッド（上下左右・A=Enter/Space・B=Esc）。素材 `/Game/Doboroku/UI/Construction/T_CM_*`。
  - `UDoborokuScorePopupWidget`（`WBP_PlayerHUD` の子 `ScorePopup`）: 各プレイヤーの `GetTotalTownPoints`/`Coins` の増減を記録し、
    駒が止まってから `Img_Card0..3` の下に「+2 ポイント」「-3 コイン」を浮かべる（2.4秒）。フォントは `F_PipeCleanerJP`。
  - 取り込み時に青っぽいPNGが `TC_NORMALMAP` と誤判定された（緑の四角に見える）。UI用テクスチャは `TC_DEFAULT`＋sRGB を確認すること。
- **マップ**: ⑩ 道路舗装で「マスの通り道」が車道になっていた → 舗装時は `Route_Walk_00..05`（他区間と同じ歩道タイル）に変わる（車道版 `Paved_Town_DirtRoad_*` は削除）。
  ⑧ ゴール左下の孤立車道 `Town_Road_27` と車 `Town_Car_2` を削除。

  ⑦ 歩道/街路タイルが車道(`SM_road_009`)に食い込んでいた13枚を機械判定で修正（長さ方向に切り詰め7・全体が車道上の6枚は削除）。
  判定スクリプトは scratch の `ana.py`/`trim.py` 相当（向き付き矩形のSAT判定）。**残課題**: 右マップ (-35000,9000) 付近の脇道は
  ループ道路にほぼ平行に合流しており、タイル調整では収まらない（今は端に草地の隙間）。④の道路網見直しで接続し直すこと。
  ⑪（区画タイルの孤立: `Center_Plaza`/`Center_Parking`/`Lot_Base_Bld_*`）と ④ 町並み全体の改善は未着手。

## 0.37 直近の作業（2026-09-22）: 災害マスでフリーズする不具合（演出どうしのデッドロック）

- **原因**: マップ演出（橋 `ADoborokuBridge`／豪雨 `ADoborokuRainDisaster`／建設 `ADoborokuBuiltSwitch`）とゴール後クイズは、
  どれも「自分の予約フラグを立てる → **自分のフラグだけ**外して `IsTurnInputBlocked` を見る → false なら開始」という作り。
  災害はサイコロを振った瞬間（`ProcessCellEvent`）に確定するので、駒の歩行やマス説明UIでブロックされている間に
  **別の演出（橋の修復・建設演出・ゴール後クイズの予約など）が同時に予約されると、互いに相手のフラグを見て永遠に待ち合う**。
  PIEで再現: 豪雨＋橋の修復をマス説明UI中に同時予約 → 2つのフラグが立ったまま解除されず、ターンが進まなくなった。
- **修正**: 新規 `Source/doboroku_dev/DoborokuShowArbiter.h/.cpp`。
  - `IsTurnBlockedIgnoringShows`: `bBridgeEventBlocking` / `bRainEventBlocking` / `bConstructionEventBlocking` /
    `bPostGoalQuizQueued` を**全部**一時的に外して `IsTurnInputBlocked` を評価する。
  - 共通の再生枠（`Acquire`/`Release`/`IsSlotFree`）で、同時に再生されるのは1つだけ。旧 `GActiveShow`（建設演出どうしだけの排他）は廃止。
  - ゴール後クイズ（Blueprint）は従来どおり自分の予約フラグだけ外すので、マップ演出がすべて終わってから始まる。クイズ実施中は
    `bPostGoalQuizPending` がブロック条件に入っているので、マップ演出が割り込むことはない。
- **検証（PIE）**: 修正前にデッドロックした条件で、①橋＋堤防の建設演出の同時予約 → 橋 → 堤防 → カットイン → 解除、
  ②豪雨＋ダム建設の同時予約 → ダム → 豪雨 → 解除、のように順番に再生されることを確認。

## 0.36 直近の作業（2026-09-22）: 吹き出しの表示時間／CPU防災マスの結果表示

- **NPCの吹き出し**（`ADoborokuFacilityBubble`・`ADoborokuTrafficCar`）: 「駒が範囲内にいる間ずっと表示」から
  「**範囲内に新しい駒が入った瞬間から `ShowTime`（5秒）だけ表示**」に変更。範囲内の駒を集合（`NearPieces`）で持ち、
  前回のチェックで範囲外だった駒が入ったときだけ表示を始める。居続ける駒では再表示しない。いったん出て再び入れば出る。
  セリフが変わる瞬間（建設完了・橋が開通して車が動き出した瞬間）は、範囲内に駒がいれば一度だけ出す。`LingerTime` は廃止。
  PIE実測: 1P到着→5.0秒で消える→居続けても出ない→2P到着で再び5.0秒。
- **CPUが防災マスで何をしたか表示されないことがある — 原因**: `HandleDisasterPreventionCell` のCPU分岐で、
  防災設備を4つ試して全部建てられなかった場合（コイン不足など）の最後の `else` が、どこにも続かない別の
  `Has Active Damage` ノードに繋がっていて、修復も点検も `SetCPUActionResult` も通らずに終わっていた。
  **修正**: その `else` を、「全部建設済み」の場合に使っている `Has Active Damage → 分岐 → 修復／点検` の流れへ繋ぎ替え
  （孤立した旧ノードは残置）。CPU分岐からの全経路（防災20本・建設12本）が必ず `SetCPUActionResult` を通ることを
  exec経路の総当たりで確認。PIEでコイン0のCPUに防災マスを処理させ、「3P が ぼうさいしせつを てんけんしました」の表示を確認。

## 0.35 直近の作業（2026-09-22）: 灯台／車の吹き出し／堤防を両岸に作り直し

- **灯台** `Facility_Lighthouse` を ×1.5（足元が基準点なので位置はそのまま）。
- **車の吹き出しが車から離れて出る — 原因**: `UDoborokuSpeechBubble` の `SetAlignmentInViewport`（しっぽの先を投影点に合わせる設定）を
  作成時に1回しか呼んでおらず、**`RemoveFromParent` → `AddToViewport` で再表示されると Alignment が (0,0)＝左上角基準に戻る**。
  駒が離れて吹き出しが一度消えた後は、しっぽが車の約100px右下に出ていた。`DoborokuTrafficCar.cpp` / `DoborokuFacilityBubble.cpp` の
  両方で、`AddToViewport` の直後に毎回 `SetAlignmentInViewport` を呼ぶように修正（ビルド成功、PIEで橋西側のバンを指すことを確認）。
- **堤防（大型工事・堤防）を作り直し**: 旧 `Facility_Levee`（コンクリート護岸を1本、川の中に立てただけ）は削除。
  - 地形: `Tools/TerrainGen/levee_terrain.py` が `Water_River_Main` のスプライン（`river_main.json`）基準で、本流の岸を
    「平らな河床（〜1.5w）→ 一定勾配の斜面（〜2.2w）→ 平らな堤防敷（+1200）」に削り直し（`hm2017_deep.png` → `hm2017_levee.png` を
    `import_heightmap`。変化は最大407）。w＝スプライン幅÷5.4＝carve_rivers の半幅。区間はスプライン距離 12000〜41500（峡谷の入口と擁壁の斜面は除外）。
  - メッシュ: `Tools/TerrainGen/build_levee_ue.py`（エディタ内で exec）が GeometryScript のスイープで、岸の上端の線に沿って
    **護岸（斜面のコンクリート）＋堤体（前面・天端コンクリート、高さ600）＋裏法（芝）** を作る。東岸6区間 `Levee_E1..6`（峡谷手前〜橋の手前）、
    西岸4区間 `Levee_W1..4`（擁壁の下流〜`Town_Bld_00` の手前）、フォルダ `Facilities/Levee`、Movable・常時ロード。
    マテリアル `/Game/Doboroku/Map/Materials/Levee/MI_Levee_Concrete|Grass`（M_Dirt の子）。
  - 東岸の遊歩道 `River_Walk_06..13` とベンチ・街灯・木を 140〜420 外側へ移動。川に突き当たる道路2本は堤防の裏で行き止まる形のまま。
  - `BuiltSwitch_Levee`: 位置 (300,7000,0)、`ShowWhenBuilt` = E6,E5,W1,E4,W2,E3,W3,E2,W4,E1（下流から東西交互にせり上がる）、
    カメラ (0,-17000,15000)/pitch -45、RevealSpan 3.0。PIEで建設→せり上がり→完成メッセージ→ブロック解除まで確認。
  - 再生成: `python levee_terrain.py hm2017_deep.png river_main.json hm2017_levee.png levee_plan.json` → import → build_levee_ue.py。

## 0.34 直近の作業（2026-09-22）: 建設・防災で選べない不具合／道路舗装の見た目

**②③建設マス・防災マス（とクイズ）で白いボタンをクリックしても反応しないことがある — 原因**: ターン開始カットイン
`WBP_TurnStart` は `StartNextRound`（ラウンド最後のプレイヤーがサイコロを振った瞬間）で **Z50** で画面に追加され、
その人の演出が終わるまで Root の RenderOpacity=0 で待機する。子の全画面 `BlackOverlay`・`TurnStartPanel`・`TurnNumberImage` が
Visibility=Visible のままだったので、同じ人の建設/防災/クイズ画面（Z0）の上を見えない黒幕が覆い、クリックを全部吸っていた。
1P がラウンドの最後の手番になったときだけ起きる（手番はラウンドごとにずれる）＝「ときどき」。
→ 3つの子を HitTestInvisible に変更（演出専用なのでクリック不要。グラフは Visibility を触らない）。

**①道路舗装の吹き出し**: 吹き出しの判定（`MajorConstructionStates[0].IsBuilt`）は正しかったが、道路舗装を建てても地図の見た目が
変わらなかったため、CPU が建てた後の「舗装後」吹き出しが不自然に見えていた。→ 新規 C++ `ADoborokuBuiltSwitch`
（`Source/doboroku_dev/DoborokuBuiltSwitch.*`）: `MajorIndex` の IsBuilt が true になったら `ShowWhenBuilt` を表示・`HideWhenBuilt` を
非表示。`IsTurnInputBlocked` が false になってから切り替える（CPU が建てたときは結果表示の後に変わる）。初回読み取り（新規・ミニゲーム
復帰）は即反映。`ShowWhenBuilt` はエディタでは一時非表示（OnConstruction）。レベルに `BuiltSwitch_RoadPaving`（MajorIndex 0）と、
土の平面8枚（`Town_DirtRoad_00..05`・`Route_CarDirt_06`・`Town_DirtShoulder_Paving`）に重ねた `Paved_*`（SM_road_009、幅=平面幅、
長さ=平面長、yaw=平面yaw−90、z=平面z+8、フォルダ `Town/PavedAfterBuild`）を配置。PIE で BuildMajorConstruction(0) → 次のTickで
土→舗装路に切り替わることを確認。
**気づいた仕様差（未対応）**: 仕様§7.1「CPUは実行可能な候補からランダムに選択」だが、`HandleConstructionCell` の CPU 分岐は候補を先頭
（道路舗装）から順に試すので、序盤の CPU はほぼ道路舗装を建てる。


## 0.33 直近の作業（2026-09-21）: クイズ不具合4件の修正（通常クイズ・ゴール後クイズ）

**①選んでいないのに答えが出る／②選べない — 原因**: 20秒タイムアウトとCPUの回答が `StartRegularQuiz`（サイコロを振った瞬間）から
始まっていた。駒の歩行・マス説明UI（ボタンで閉じるまで待つ）の間に時間切れで解決し、クイズ画面が出た時点で既に発表済みになっていた。
しかもタイムアウトは通常の `Delay(20)`（2回目の呼び出しは無視される）で、前のクイズのタイマーが次のクイズを打ち切ることもあった。
- `GameState::BeginQuizAnswering`（新規関数）= 参加者ループでCPU回答開始 → `QuizTimeoutWatcher`。GameMode がクイズ画面を
  `AddToViewport` → `Set bQuizWidgetVisible` した直後に呼ぶ。`StartRegularQuiz` 側の旧ループは切り離し（死に配線）。
- `QuizTimeoutWatcher` の `Delay` → `RetriggerableDelay(20)`。
- `SubmitQuizAnswer` の受付条件に「`QuizParticipants` に含まれる AND 未解決」を追加（ゴール済み人間の押下が回答数に数えられ、
  CPUが答える前に打ち切られるのを防ぐ）。
- `WBP_Quiz` Tick のボタン無効化条件に「参加者でない OR 解決済み」を追加。**しかも分岐の先が D ボタンにしか繋がっておらず、
  A〜C の SetIsEnabled は孤立していた**ので A→B→C→D に繋ぎ直した。
- `StartRegularQuiz` の冒頭で全プレイヤー（ゴール済み含む）の `CurrentQuizAnswerIndex` を -1 に戻す（前のクイズのバッジが残るため）。
- `WBP_Quiz` に案内帯 `NoteBorder`/`TXT_Note` を追加。人間が参加者でないとき「ゴールしたので みているだけ です」を表示。

**③全員回答後に1秒止めてから発表**: `GameState::QuizRevealPause`(1.0) と Custom Event `QuizRevealAfterPause`
（`RetriggerableDelay(QuizRevealPause)` → 未解決なら `bQuizNeedsResolve=true`）。`SubmitQuizAnswer` の全員回答時はこれを呼ぶ。

**④ゴール後クイズ**:
- UI: `WBP_Quiz` を複製した `WBP_PostGoalQuiz2` に差し替え（問題名・解決フラグ・参加者・Submit・Close・Bind をゴール後クイズ用に付け替え、
  案内帯は常時表示「ゴールごクイズ　ゴールした人だけが こたえるよ（せいかいで ちしき＋1）」）。GameMode は
  `PostGoalQuizWidgetRef2` に保持。旧 `WBP_PostGoalQuiz` は未使用。
- 実施タイミング: 以前はラウンド最後の演出が終わった瞬間に「0.4秒ポーリングの開始」と「次ラウンドの手番・カットイン」が競合していた。
  `bPostGoalQuizQueued` を新設し `IsTurnInputBlocked` に OR、`TryStartPostGoalQuiz` の入口で true、判定直前だけ false にして
  `IsTurnInputBlocked` を見る（橋・豪雨演出と同じ方式）。`InitializeGame` でリセット。→ 仕様§13どおり「ゴール後クイズ → 次ラウンド」。
- `SubmitPostGoalQuizAnswer` に参加者チェックを追加し、全員回答時は `PostGoalRevealAfterPause`（1秒後に `ResolvePostGoalQuizResults`）。
- `StartPostGoalQuiz` で全プレイヤーの `CurrentQuizAnswerIndex` を -1 にリセット（参加しないCPUの前回バッジが残るため）。

**PIE検証**: 通常クイズを起動して17秒放置 → 回答数0のまま（画面が出るまで進まない）→ 画面を開いてからCPU回答 → ちょうど20秒後に発表。
4人目の回答から約1秒後に発表。ゴール後クイズ: 予約で進行停止 → 新デザインで表示 → 1Pが正解で知識+1・コイン変化なし・回答数+1 →
閉じた後に次ラウンド（2P）開始。ゴール済み1Pの通常クイズのクリックは受け付けない。
**追加修正（2026-09-22、ユーザー再報告「まだ選んでいないのに答えが出ることがある」）**: タイマー開始を画面表示時に遅らせた結果、
**前のクイズAの20秒タイマーが、次のクイズBの開始（`bQuizResolved=false`）後・画面表示前に切れて、Bを打ち切っていた**
（`RetriggerableDelay` は次の呼び出しでしかリセットされないので、Bの画面が出るまでAのタイマーが生き残る）。
→ `QuizSerial`（`StartRegularQuiz` で+1）と `QuizTimerSerial`（`BeginQuizAnswering` で `=QuizSerial`）を追加し、
`QuizTimeoutWatcher` は `AND(NOT bQuizResolved, QuizTimerSerial==QuizSerial)` のときだけ解決する。
ゴール後クイズのタイムアウトも `Delay` → `RetriggerableDelay`（開始と同時に張るので番号は不要）。
PIE: Aを全員回答で早期終了→閉じた直後にBを起動（画面は出さない）→Aのタイマー満了(85.1)を過ぎてもBは未解決のまま、を確認。
**発表の見せ方**: 正解ボタンに金色の太枠（`Glow_A〜D`、`BtnBox_X` 内の Border、発表時だけ表示）＋`BtnBox_X` を1.08倍、
不正解は Opacity 0.3、パネル上の帯に「せいかいは X ！」。**正解ボタンが灰色にくすんでいた原因は、回答後に SetIsEnabled(false) で
無効化していたこと**（無効ウィジェットは Slate が減色描画する）。Tick の無効化条件を「(回答済み OR 非参加者) AND 未発表」に変え、
発表後は通常表示に戻す（クリックは GameState 側が解決済みで拒否）。WBP_Quiz / WBP_PostGoalQuiz2 の両方に適用。
**タイマー表示（2026-09-22）**: `TXT_TimerLabel`（残り時間）を Collapsed。`TXT_TimerCount` のスロットを
VAlign=Top・Padding.Top=26（中央揃えにすると日本語フォントの行高で下にずれる）にして円の中心へ。Tick の残り秒 `SetText` の手前に
`Branch(OR(解決済み, 回答数 >= 参加人数))` を挟み、全員回答以降は数字を止める（then は元の続きへ直結）。WBP_Quiz / WBP_PostGoalQuiz2 両方。
PIE: 全員回答時「6」で停止 → 発表後も「6」のまま。
**未確認**: 実プレイでゴール済み1Pが通常クイズを見る画面のボタン表示（A〜Dの配線修正後）。なお PIE のゲーム内時間は実時間より速く進む
（10秒待つ間に約17秒）ため、タイマー表示も速く減って見える。

## 0.32 直近の作業（2026-09-21）: 泳ぎの開始・終了のタイミングと地面へのめり込みを修正

ユーザー報告「泳ぎはじめが早くて地面に少しめり込む。泳ぎ終わりが遅く、そこでも地面にめり込む」。

**原因**: 泳ぐかどうかを固定の箱 `SwimZone` だけで判定していた。箱が両岸の陸地まではみ出していたため（開始側約1,900、終了側約400）、
陸の上で泳ぎに切り替わり、腰を水面の高さ（z=-150）に合わせる処理で体が地面に埋まっていた。

**修正**（`Source/doboroku_dev/DoborokuBridge.*`、C++、ビルド成功）:
- 足元の地面が水面より `SwimMinDepth`(150) 以上深いときだけ泳ぐ（Landscape をライントレースで取得）。
- 岸に上がる動きは「駒の移動速度×動きの長さ（0.8秒）先の地面が浅い」で開始。上がり終わりがちょうど水際になる。
- 泳ぎのポーズは足が後ろに、上がる動きは手と頭が前に大きく伸びるので、泳ぎ始めは体を少し前から始めて戻し（飛び込み）、
  上がる動きの間は少し後ろへ下げる（減速して岸をつかむ）。前に出す量はモデルごとに違うので、泳ぎ始めのフレームで実測している。
- 泳ぎに切り替えた最初のフレームで基準ポーズ（直立）が一瞬出ていたのも修正。

**PIE検証**: マス6→7の横断で、泳ぎの開始は水際（地面-340）、終了も水際（地面-234）。毎フレーム手・頭・足先の真下の地面と高さを比較し、
手番の駒では上がる動きの間のめり込み0、泳ぎ始めも水深約800の川底で3フレーム足先が触れるだけ。飛び込み直後と上がり終わり直前の
スクリーンショットでも岸へのめり込みがないことを確認。

調整用パラメータ（橋アクタ `Facility_Bridge` の Bridge|Swim）: `SwimMinDepth` / `SwimEntryMargin` / `SwimEntryTime` / `SwimExitPullback`。


## 0.31 直近の作業（2026-09-21）: ミニゲーム復帰時にゲーム開始説明画面が出る不具合を修正

`BP_DoborokuGameMode::StartGameEvent` は新規ゲームとミニゲーム復帰の両方で通る。末尾の `Delay` の後が
`Call ShowGameStartExplanation` に直結されていたため、復帰のたびに説明画面が出ていた。`Delay.then → Branch(bWasRestoringGame)`
を挿入し、復帰時は説明を飛ばして既存の `Schedule Next Turn` へ、新規時だけ `ShowGameStartExplanation` へ進むようにした。
PIEで確認：新規ゲームでは説明画面が表示され、`SaveStateForMinigame` → `OpenLevel(Doboroku_Main)` の復帰経路では
説明ウィジェットが生成されず、1Pがそのままサイコロを振れる状態で再開する。


## 0.30 直近の作業（2026-09-19）: 【重大】ゴール判定の誤判定・ゴール人数の過剰カウントを修正

ユーザー報告「通常モードでゴールした人数のカウントが壊れている。ゴールしていないのにゴール判定をすることがあり、
最終的にプレイヤーの人数よりゴールした人数が多くなる」。

**原因**: `BP_DoborokuPlayerState::MoveAndCheckGoal` の戻り値 `ReachedGoal` が、`Branch` と共有の純粋式
`(BoardPosition + DiceValue) >= 28` に直結されていた。Blueprint の純粋ノードは消費ノードが実行されるたびに
再評価されるため、Return ノードの実行時（`Set BoardPosition` で移動後）に**移動後の位置＋出目**で再計算されていた。
例：位置19で出目5 → 位置24に移動（ゴールしていない）なのに `24+5=29 ≥ 28` で `ReachedGoal=true`。`TakeTurn` は
これで `RegisterPlayerGoal` を呼ぶので、同じプレイヤーがゴール前に何度もカウントされ、`GoaledCount` が人数を超えていた。
誤登録されたプレイヤーには `GoalOrder` も付くため、最終順位（`GetPlayerRankKey`）にも影響していた。

**修正**:
1. `MoveAndCheckGoal` の `ReachedGoal` を新しい純粋式 `BoardPosition >= 28`（移動後の位置で判定）に付け替え。
2. `GameState::RegisterPlayerGoal` の先頭に `Branch(Player.GoalOrder == 0)` を追加し、同じプレイヤーの二重登録を無視。

**PIE検証**: 修正前に `MoveAndCheckGoal` を出目 6,6,6,5 で呼んで `(24, True)` が返ることを再現。修正後は同じ手順で
`(24, False)`、さらに出目2で `(26, False)`、出目6で `(28, True)`・`HasGoaled=True`。`RegisterPlayerGoal` を同じ
プレイヤーに2回呼んでも `GoaledCount` は1のまま、別プレイヤーは `GoalOrder=2` になることを確認。
`BP_DoborokuPlayerState` / `BP_DoborokuGameState` ともに `BS_UP_TO_DATE`・保存済み。


## 0.29 直近の作業（2026-09-17）: CPUがマスに止まった時の行動結果UI（`WBP_CPUActionResult`）を新規追加

ユーザー報告「今現在の実装だとCPUがマスに止まった際のイベントマスのUIがクイズマス以外でてこない」への対応。

**原因は不具合ではなく設計上の欠落**: `BP_DoborokuGameState::HandleConstructionCell` /
`HandleDisasterPreventionCell` はどちらも関数の先頭が `Branch(Player.IsCPUPlayer)` で、CPU側の分岐は
候補を順に試す自動解決チェーン（`BuildMajorConstruction` / `UpgradeMajorConstruction` /
`BuildDisasterPrevention` / `RepairDamage` / `InspectDisasterPrevention`）を同期実行して終わるだけ。
ディスパッチャ放送も pending フラグのセットも一切ないため、`OnCellScreenConfirmedGameModeHandler` の
分岐チェーンに到達せずUIが構造的に出なかった。クイズマスだけCPUでもUIが出るのは、クイズが「止まった人が
誰であれ未ゴール全員が同時回答する」設計だから。ミニゲームマスは別原因（デバッグ用の
`bDebugSkipMinigame` が既定ON、開発中はこのまま維持する方針）。

**採用方針（ユーザー選択）**: 選択操作を伴わない「結果表示専用UI」を1枚新設。既存の
`WBP_ConstructionChoice` / `WBP_DisasterPreventionChoice` には手を入れない。

**実装内容**
- GameState に `CPUActionResultText` / `ScratchCPUActionText` / `CPUActionResultPlayer` /
  `bCPUActionResultPending` / `bCPUActionResultWidgetOpen` / `CPUActionResultDisplayTime`(既定2.5秒) を追加。
- 新関数 `SetCPUActionResult(Player, Kind:int, RowName:FName)` — Kind(1=主要建設 / 2=グレードアップ /
  3=防災建設 / 4=修復 / 5=点検 / 6=何もできなかった)で分岐し、対応DTから `DisplayName` を引いて
  `「2P が 堤防 を たてました」` のような文言を組み立てて保存し pending を立てる。DT引きを関数内に集約した
  ので、呼び出し側24箇所はノード1つ足すだけで済む。
- 新関数 `CloseCPUActionResult()` — 2つのフラグをクリア。
- 呼び出しを、各 Build/Upgrade/Repair の `Success` を受ける `Branch` の**未使用だった `then`**（計20箇所）、
  `Inspect` の `then`（1箇所）、各チェーン末尾 `Branch` の**未使用だった `else`**（失敗時、計3箇所）に挿入。
  既存の配線は一切切っていない。24ノードすべてが CPU 分岐からのみ到達可能であることを、exec到達可能性の
  DFSで機械的に検証済み（人間の点検で誤発火しないことの確認）。
- ゲート: `IsTurnInputBlocked` に pending と widgetOpen の**両方**をOR、`IsCellScreenVisible`（カメラ凍結）
  には **widgetOpen のみ**をOR（pending は `TakeTurn` 同期時点で立つため、凍結条件に使うと駒が歩く前から
  カメラが固まる — §23 の教訓）。`InitializeGame` の先頭で両フラグをリセット。
- GameMode に `CPUActionResultWidgetRef` を追加。`OnMoveConfirmedGameModeHandler` が
  `bCellScreenConfirmPending` を立てる OR チェーンに `bCPUActionResultPending` を追加し、
  `OnCellScreenConfirmedGameModeHandler` の else チェーン末尾に新ブランチ → pending クリア →
  `CreateWidget` → `AddToViewport` → widgetOpen=true を接続。
- `WBP_CPUActionResult`: RootCanvas > PanelBorder（角丸24px・金色アウトライン・濃紺 A=0.86、画面下部の帯）
  > Txt_Message（40px・中央・白）。Construct で GameState の `CPUActionResultText` を読んで表示し、
  `RetriggerableDelay(CPUActionResultDisplayTime)` 後に自力で閉じる。ディスパッチャ購読ではなく保存値の
  読み取りなので、遅延生成でも「購読前の放送を取り逃がす」問題が起きない。

**PIE検証済み**: 建設マス・防災マスを実際の到着シグナル経路（`ProcessCellEvent` →
`OnMoveConfirmedGameModeHandler` → `RequestConfirmCellScreen`）で走らせ、マス説明UIの後に正しく開く →
正しい文言（「2P が 堤防 を たてました」「3P が 建物の耐震補強 を たてました」）→ 2.5秒で自力クローズ →
両フラグクリア → ターン再開 まで確認。6種類の Kind すべての文言も個別に確認。

**未対応（要判断）**: 表示時間の `WBP_DebugSettings` へのスライダー追加、資金マス／災害マスの結果表示
（spec §12.2 の獲得演出）。


## 0.28 直近の作業（2026-09-16）: 「7ターンモード」ボタンの白文字透過を修正(2回目、真因判明)

§0.27の直後、ユーザーから「白文字がまだ透過されている」と再報告。原因調査したところ、**§0.27で
「白文字修正版」として差し替えたファイル自体に不具合が残っていた**——画像の外周(背景)は正しく
アルファ0だったが、**白文字の内部ピクセルがA=0〜2(ほぼ完全透明)のままRGBだけ255,255,255**という
局所的な不具合で、これは自分が行った「コーナー1点だけのアルファチェック」では検出できていなかった。
ユーザー提供の2回目の修正版(`7ターンモード_丁寧切り抜き_統一サイズ_完全白文字版.png`)を、今度は
**文字が描画されている座標を実際にピクセルサンプリングしてA=255であることを確認してから**
インポート。クロップ後のサイズは前回と同一(443×126)のためアンカーボックス変更は不要。
`capture_preview`で白文字が正しく不透明に表示されることを確認済み。詳細な教訓はCLAUDE.md/AGENTS.mdの
該当箇所を参照。

## 0.27 直近の作業（2026-09-16）: ユーザー提供の「統一サイズ」素材に差し替え、§0.26のクロップ回避策を解消

ユーザーが§0.26で報告したサイズ不一致を受けて、`通常モード`/`7ターンモード`ボタンと人数アイコン
(1人〜4人)について、**きちんと統一されたサイズで作り直した**新素材(`*_丁寧切り抜き_統一サイズ.png`、
`Docs/モード選択画面/`と`Docs/プレイヤー人数・cpu選択画面/`に格納)を提供いただいたため差し替え。

新素材は6点とも同じ460×620キャンバスで、本物のアルファ(チェッカー柄焼き込みなし)。ただし可視
コンテンツの余白比率はキャンバス全体には対応していない(バナー系は上下に大きな余白)ため、既存の
「アルファbboxでクロップしてから使う」手順を踏襲——クロップした結果、`通常モード`(aspect 3.492)と
`7ターンモード`(aspect 3.516)がほぼ完全に一致(差0.7%)することを確認、§0.26で受け入れていた
歪み(クロップ後アスペクト比とボックスのアスペクト比の不一致による軽い縦伸び)が不要になったため、
両ボタンのアンカーボックスの高さを新しいアスペクト比に合わせて再計算(幅はパネル列の幅のまま据え置き、
上端Y座標も据え置きなので高さが少し縮み、次の要素との間に若干の余白ができるのみ)。人数アイコン4点も
同様にクロップ→各アイコン自身のアスペクト比でボックス幅を再計算。

`capture_preview`で両画面とも歪みゼロ・サイズ完全一致を確認、実PIEでもクリック動作を確認済み。

## 0.26 直近の作業（2026-09-15）: 「7ターンモード」ボタンのサイズをモックアップに合わせて修正

`Docs/モード選択画面/モード選択画面.png`と比較して、`通常モード`(緑)ボタンに対して`7ターーンモード`
(青)ボタンが明らかに小さく見える不具合を修正。両ボタンの`CanvasPanelSlot`アンカーは既に完全に同一
だったため、原因は**テクスチャ内部の可視コンテンツ(ピル形状)がキャンバス全体に対して占める余白比率
の違い**——前セクション(§0.25)で差し替えた新しい`T_ModeSevenTurn`ソース画像は、上下に大きな透明余白
が焼き込まれており(可視部分は高さの55%のみ)、`通常モード`側(可視部分は高さの80%)より明らかに縮んで
見えていた。

PowerShellでalpha bbox(実際の可視ピクセルの外接矩形)を実測してキャンバスに対する比率を比較し原因を
特定、`T_ModeSevenTurn`の元画像をそのbboxでクロップして再インポート(ボックス自体は変更せず)。クロップ
後の画像アスペクト比はボックスと完全一致しないため多少の縦方向の引き伸ばしは残るが、`capture_preview`
での拡大確認では気にならないレベルで、通常モードとほぼ同じ大きさ・見た目にそろった。実PIEでも
`Btn_Start`クリックまで確認(モード選択パネル自体はエディタのContent Browserパネルにビューポートが
隠れて画面キャプチャできなかったが、`capture_preview`は本物のSlate描画パスと同一なので視覚確認として
十分と判断)。詳細はCLAUDE.md/AGENTS.mdの該当箇所を参照。

## 0.25 直近の作業（2026-09-15）: プレイヤー人数・CPU選択画面＋7ターンモードボタンの素材差し替え

`Docs/プレイヤー人数・cpu選択画面/プレイ設定_UIパーツ_修正版/`の7点で、以下のテクスチャを差し替え:
`T_PIcon1〜4`(1〜4人アイコン、それぞれオレンジ/青/赤/緑の色分けに一新)、`T_PlayerCountHeader`/
`T_CPUStrengthHeader`(緑/青のバナー見た目を刷新)、`T_ModeSevenTurn`(タイトル画面の「7ターンモード」
ボタン)。

**7点中4点(`1人.png`/`2人.png`/`7ターンモード.png`/`プレイヤーの人数.png`)がチェッカー柄をRGBに
直接焼き込んだ非透過ファイル**(以前`T_TitleLogoOnly`等で発覚したのと同じAI生成画像特有の問題)
だったため、新しい色ベースの一括判定スクリプトで透過化してから再インポート(詳細はCLAUDE.md/
AGENTS.mdの末尾を参照 — 境界フラッドフィルでは届かない"完全に囲まれた隙間"のチェッカー柄も
正しく透過できる方式に改良)。

新素材はアスペクト比が旧素材と異なっていたため(アイコン: 0.75→0.833、ヘッダーバナー: 4.68→2.88)、
`WBP_PlayerSetup`の該当`CanvasPanelSlot`のアンカー幅を中心X・高さ据え置きで再計算(既存の「ボックス
アスペクト比を画像アスペクト比に合わせて歪み無しにする」方式を踏襲)。`T_ModeSevenTurn`はアスペクト
差が2%程度と小さかったためアンカー変更なし。

`capture_preview`と実PIE(タイトル→モード選択→プレイヤー設定画面)の両方で見た目を確認、崩れ・
チェッカー柄の残留なし。`WBP_TitleScreen`のプレビュー用デザイン時デフォルト値の一時変更は、
確認後に「はじめる/おわる」の正しい初期状態へ確実に戻し、保存済み(過去にこれを戻し忘れて起動時
バグを出した教訓が本ファイル§0.24以前にあるため、毎回明示的に確認)。

## 0.24 直近の作業（2026-09-14）: プレイヤー人数・CPU強さ選択画面(WBP_PlayerSetup)実装完了・PIE検証済み

モード選択の次に遷移する「プレイヤーの人数」「CPUの強さ」設定画面を、
`Docs/プレイヤー人数・cpu選択画面/`のモックアップとUIパーツ一式を元に実装。

**見た目**: `WBP_PlayerSetup`を`Border`(暗紺色半透明オーバーレイ)→`Canvas`(FILL固定、後述の
BorderSlotの罠を回避)→ロゴ・ヘッダー・2枚のカード(プレイヤー人数/CPUの強さ)・矢印ボタン・
数値表示・人数アイコン列・CPU直接選択ボタン・キャプション・もどる/これではじめるボタンの構成で
再構築。UIパーツZIPの18枚のPNG(すべて本物のアルファ、フラッドフィル不要)をそのままテクスチャ
インポート。「選択表示」画像2点は現在値のテキストが焼き込まれていて動的表示に使えないため、
単色`Border`+別の`TextBlock`に置き換え。人数アイコンの色分け(1人だけオレンジ)による動的
ハイライトは、対応する塗り分け違いの素材が揃っていないため今回は見送り(将来の任意対応)。

**ロジック**(全てPIEで実機確認済み):
- `Btn_PCountLeft`/`Right`: `SelectedHumanCount`を1〜4でクランプしながら増減、
  「{n} 人」表示を更新
- `Btn_CPULeft`/`Right`: `SelectedCPUStrength`を0〜2でクランプしながら増減。表示文字
  (やさしい/ふつう/つよい)は左右矢印共通の3分岐チェーンで更新(Left/Rightの`Set`ノードの
  `then`を両方ともこの共有チェーンの入口に接続 — 実行ピンは複数接続を受け付けるため可能)
- `Btn_CPUEasy2`/`Normal2`/`Hard2`: 直接選択、値と表示文字を同時に設定
- `Btn_BackSetup`: GameModeの新規`ReturnToModeSelect`カスタムイベント経由でタイトル画面の
  モード選択パネルに戻る
- `Btn_ConfirmStart`: 既存の`ConfirmPlayerSetup(HumanCount, CPUStrengthLevel)`を呼び出し、
  実際の盤面ゲームが正しい設定で開始することを確認
- `Construct`: `SelectedHumanCount`を1に初期化、初期表示「1 人」を設定
  (CDOのデフォルト値書き込みが環境側でブロックされたため、Construct時点のSetノードで対応)

**副次的に発見・修正したバグ**: 検証中、`BP_DoborokuGameMode`が実はコンパイルエラー状態になって
おり(`Set TitleScreenWidgetRef`ノードに不要な未接続`self`ピンが付いていた)、PIE開始時に
「ブループリントアセットコンパイルエラー」モーダルでエディタがフリーズする状態だった。ノードを
削除し正しいSPAWNキー(`SPAWN K2Node_VariableSet|Set Title Screen Widget Ref` — 変数の
生の名前ではなくスペース入りの表示名で検索する必要がある)で再作成して解決。

**教訓の詳細はCLAUDE.md/AGENTS.mdの末尾に今回分をまとめて追記済み**(BorderSlotのFILL罠、
CDO書き込みブロック、ウィジェットBP宛てのクロスブループリント呼び出しはフルアセットパスが必要、
FormatTextはピュアノード、SetText/FormatTextのテキストピンのset_node_pin_value不信頼性、
`build_graph`のvariable_setが不正なselfピンを生むことがある件、エディタがウェッジした際の
安全な診断・復旧手順、bindインデックス探索ループが実際にボタンを押してしまう副作用について)。

現時点で「プレイヤー人数・CPU選択画面」は既知の問題なし。次にやるとすれば人数アイコンの
動的ハイライト(現在は1人固定のオレンジ表示のまま)だが、優先度は低い。

## 0.23 直近の作業（2026-09-14）: 新しい結合済みタイトル画像で解決

ユーザーから新しい画像`タイトル一体版.png`(2103×748、本物のアルファチャンネル、タイトル文字と
サブタイトルが再び1枚に結合)を提供いただき、`T_TitleLogo`として再インポート。`IMG_Logo`のアンカー
ボックスを新しい画像のアスペクト比(2.812)に合わせて再計算(左端・幅は据え置き、高さのみ調整)。

**結果: 完全にクリーン。** 前回の分割画像で発生していた砂嵐ノイズは再現せず、かつ以前の結合画像に
あった「タイトルとサブタイトルの間の隙間のチェッカー柄」も、この新しい画像では発生していない。
`capture_preview`・実PIEの両方で確認済み、ログエラーなし。

不要になった分割時代の残骸(`IMG_Subtitle`ウィジェット要素、`T_TitleLogoOnly`/`T_SubtitleBanner`
テクスチャ)は削除済み。タイトル画面の見た目は現時点で既知の問題なし。

## 0.22 直近の作業（2026-09-13）: タイトルロゴ/サブタイトル分離を試みたが未解決の不具合により元に戻した

ユーザーから、タイトルロゴとサブタイトルの間の切り抜きが粗かったとのことで、それぞれ別々に透過処理した
2枚の新しい画像(`土木すごろく_タイトルロゴ_透明背景.png`/`みんなでつくろう安全なまち_サブタイトル_
透明背景.png`)を提供いただき、`IMG_Logo`を2枚に分割する形で実装を試みた。

しかしインポートした両テクスチャとも、**本来透明であるべき背景全体にグレーの「砂嵐」ノイズが乗る**
という問題が発生。ロゴ本体の絵柄自体は完全にクリアに描画されるにもかかわらず、その周囲の透明部分
だけが砂嵐状になる。PIE・オフスクリーンプレビュー・コンテンツブラウザのサムネイルの全てで再現。

**考えられる原因を一つずつ潰したが、全て否定された**(詳細はCLAUDE.md末尾の同名gotcha参照):
RGBチャンネルのアルファ0部分のノイズ(修正したが変化なし)、アルファチャンネル自体のノイズ(全画素
スキャンで皆無と確認)、インポート設定の相違(正常に動く同サイズテクスチャと全プロパティ完全一致)、
PNG構造の相違(チャンクリストも完全一致)、アンカーボックスのアスペクト比/ラップサンプリング(単独の
フルスクリーンテスト用ウィジェットでも再現、無関係と判明)、テクスチャストリーミングのタイミング
(強制ロードコマンド+待機後も変化なし)、画像解像度(縮小しても再現)、自作の修正スクリプト自体の
バグ(正常に動く別の画像に同じスクリプトをかけたところ問題なく綺麗に表示された→スクリプトは無罪)。

**結論**: 原因を特定できず。実害とのバランスを考え、`IMG_Logo`を実績のある結合済み`T_TitleLogo`
テクスチャ(タイトル文字とサブタイトルが1枚に焼き込まれた既存のもの)に戻した。分割によって解決したかった
「タイトルとサブタイトルの間の隙間のチェッカー柄」は軽微な見た目の問題として残るが、今回発生した
「画面全体が砂嵐になる」問題よりはるかに軽微なため、こちらを優先した。`IMG_Subtitle`要素自体は
ウィジェットツリーに残したまま非表示(Collapsed)にしてある(将来再挑戦する場合のため)。

ユーザーには、この2枚の新しい画像で原因不明のUnreal側インポート不具合に遭遇し、より安全な既存の
結合ロゴに戻したことを直接説明済み。

## 0.21 直近の作業（2026-09-13）: タイトル画面のコントロールパネルを「モード選択」表示に変形させる方式に再設計

ユーザーから仕様変更: 従来のように「はじめる」を押したら別画面(`WBP_StartScreen`)へ遷移するのではなく、
**タイトル画面(ロゴ・背景)はそのまま残し、コントロールパネル部分だけが「はじめる/おわる」から
「モード選択(通常モード/7ターンモード/もどる)」に切り替わる**方式に変更したいとの要望。
`Docs/モード選択画面/`にモックアップ画像と、実際に使う透過PNG3枚(モード選択ヘッダー・通常モード
ボタン・7ターンモードボタン、いずれも本物のアルファチャンネル付き、Gemini生成→透過処理済みで
そのままインポート可能)を用意してもらい実装。

**実装内容**(`WBP_TitleScreen`に追加):
- 新規テクスチャ`T_ModeHeader`/`T_ModeNormal`/`T_ModeSevenTurn`をインポート(3枚とも既に本物の
  アルファチャンネル持ち、`remove_white_bg`系スクリプトでの後処理は不要だった)。
- 新規ウィジェット: `PanelBG_Mode`(モード選択時用の縦長パネル背景、既存`T_ControlPanel`を再利用)、
  `TXT_BackLabel`(「← はじめる」)、`IMG_ModeHeader`、`TXT_ModeSubtitle`、`Btn_ModeNormal`、
  `Btn_ModeSevenTurn`、`Btn_ModeBack`(独自画像なし、プレーンな暗いグレーのButtonスタイル)。
- `Btn_Start.OnClicked`から旧`GetGameMode→Cast→Call ShowStartScreen→RemoveFromParent`チェーンを
  削除し、代わりに「`Btn_Start`/`Btn_End`/`Glow_Start`/`Glow_End`/`PanelBG`を`Collapsed`、
  `PanelBG_Mode`+モード選択群7要素を`Visible`」という12連続`SetVisibility`チェーンに置き換え。
  `Btn_ModeBack.OnClicked`はその逆方向のチェーン。
- `Btn_ModeNormal`/`Btn_ModeSevenTurn`の`OnClicked`は、既存`WBP_StartScreen::OnExperienceClicked`/
  `OnNormalClicked`と全く同じパターン(`GetGameMode→Cast to BP_DoborokuGameMode→Call ShowPlayerSetup
  (Mode=NewEnumerator1/NewEnumerator0)→RemoveFromParent`)を再現——`WBP_StartScreen`はこのフローでは
  もう使われなくなった(削除はしていない、資産としては残存)。
- 3ボタン全てに既存の押し込み演出(`SetRenderTranslation`/`SetRenderScale`on Pressed/Released)を
  同じパターンで追加。

**ハマった点**:
1. **縦長パネル背景の見た目**: 既存の`T_ControlPanel`(元々ほぼ正方形に近い比率で作られたテクスチャ)
   を大きく縦長のアンカーボックスに引き伸ばすと、テクスチャ内部の余白/角丸部分が不均等に伸びて、
   指定したアンカー範囲より内側に小さく表示される(上下に見えない隙間ができ、`もどる`ボタンが
   パネルの外にはみ出す)。`capture_preview`で確認しながらアンカー範囲を実際に見えている範囲より
   一回り広げる(上下に約±0.05)ことで帳尻を合わせた——UMGにこのテクスチャの「本当の9-slice」的な
   均等引き伸ばしをさせる標準機能は無いので、この種の使い回しは常にプレビューで実際の見え方を
   確認しながらの手動調整が必要。
2. **サブタイトルの折り返し崩れ→原因はPIEを止め忘れていたこと**: `TXT_ModeSubtitle`(長い日本語の
   案内文)がCenter揃え+`AutoWrapText`を設定しても左にはみ出す不具合に見えたが、原因は**編集中に
   PIEを停止し忘れていた**ことだった——PIE実行中は`does_asset_exist`が`False`を返す・`save_asset`が
   `False`で失敗する、という既知の症状に加え、`find_object`経由のプロパティ変更(`Text`をテスト用に
   変更してすぐ`capture_preview`)が反映されない/古い内容のままレンダリングされるという**新たな
   症状**も確認した。`StopPIE`→`compile_blueprint`→`save_asset`(成功を確認)→`capture_preview`と
   やり直したら、それまでの全ての編集(`WrapTextAt`・`Justification`含む)が正しく反映された。
   **教訓: `capture_preview`や`find_object`ベースの編集ループの結果が「なぜか変化しない」ときは、
   真っ先に`IsPIERunning`を疑うこと** — 単に`does_asset_exist`が偽になる程度の分かりやすい症状だけ
   でなく、編集そのものが(エラーも出さず)反映されないという厄介な形でも現れる。
3. **`WrapTextAt`は明示的なピクセル値が必要**: `AutoWrapText=True`だけでは`CanvasPanelSlot`の
   ストレッチ済みアンカー幅を自動検出してくれず、長文がボックス幅を無視して伸び続ける。
   `TextBlock::WrapTextAt`(ピクセル単位)を明示的に設定して初めて期待通りに折り返された。

**検証**: PIEで`Btn_Start`実クリック→パネルが正しく切り替わることを`Visibility`データで確認、
`Btn_ModeNormal`/`Btn_ModeSevenTurn`実クリック→`GameMode.SelectedMode`が正しい値になり
`PlayerSetupWidgetRef`に実ウィジェットが入り、タイトル画面が消えることを確認、`Btn_ModeBack`
実クリック→はじめる/おわるパネルに正しく戻ることを確認。全てログエラーなし。

## 0.20 直近の作業（2026-09-13）: ミニゲーム後の駒リスポーン位置バグ修正

ユーザー報告「ミニゲーム後の駒の位置について、前回いた位置にリスポーンするようにして」を受けて調査・修正。

**原因1（駒の移動ロジック自体）**: `BP_PlayerPiece::MoveToCellIndex`は瞬間移動ではなく、`CurrentCellIndex`(現在地)から目標セルまで盤面の経路に沿って歩く補間移動。ミニゲーム復帰時の駒配置は`MoveToCellIndex(BoardPosition)`を呼んでいたが、駒は新規Spawn直後で`CurrentCellIndex`が初期値のままだったため、スタート地点から目的地まで律儀に歩いてしまっていた（実際にはActor自体のTransformもSpawn時のデフォルト位置のままで、正しい位置に一切いなかった）。**Fix**: `BP_DoborokuGameMode::StartGameEvent`内の4体の駒配置処理に分岐を追加し、復元時は`Set Piece.CurrentCellIndex = BoardPosition` → `GetCellLocationByIndex(BoardPosition)` → `K2_SetActorLocation`で直接テレポートするよう変更（新規ゲーム開始時は既存の`MoveToCellIndex(0)`のまま）。

**原因2（見つけて直したはずが再発、根本原因）**: 修正1回目のテストで4人中1人しか正しくテレポートされなかった。原因は、復元判定に使った`bHasSavedGame`変数を`RestoreStateFromMinigame`の最後で`false`にクリアしていたため、その"後"に実行される4体の駒配置ループがこの値を読んだ時点で既に`false`になっており、正しく判定できていなかった（クリアされるタイミングと駒配置ループの実行タイミングの前後関係を見落としていた）。**Fix**: `BP_DoborokuGameMode`に新規スクラッチ変数`bWasRestoringGame`を追加し、`StartGameEvent`の復元判定(`Branch`)の直前に`bWasRestoringGame = bHasSavedGame`で値を確定・保存。4体の駒配置Branchの条件はこの確定値を参照するよう変更（`RestoreStateFromMinigame`が後から`bHasSavedGame`自体をクリアしても影響を受けない）。

修正後、PIEで4人全員の`CurrentCellIndex`/`ActorLocation`が`BoardPosition`と一致することを数値・スクリーンショットの両方で確認済み。

**教訓**: 「クリアされるフラグ」を、そのクリア処理より後で実行される別の判定に使い回すと、実行順序次第で意図しない結果になる。フラグを立てた後どこかで自動的にクリアされる設計の場合、それを参照する全ての箇所が「クリアされる前」に評価されることを保証できないなら、専用の確定値（スナップショット）を別変数に持たせること。

## 0.19 直近の作業（2026-09-13）: ミニゲーム(重機レース)統合 — 実装完了、PIE検証は未実施

**担当チャットの役割**: 別チャットで作り込まれた重機レースミニゲーム(`Docs/ミニゲーム関連/重機レース/DobokuGame_0913.zip`、別UEプロジェクト)を、メインの`doboroku_dev`プロジェクトへ実際に統合する作業。仕様書は`Docs/ミニゲーム関連/重機レース/重機レース_仕様書_v1_1.md`、統合の窓口仕様は`Docs/ミニゲーム関連/ミニゲーム統合ガイド.md`。

**やったこと**:
1. zipのContentフォルダ(Blueprints/Materials/Meshes/UI/Input/Maps、Backup・個人用Collectionsは除外)を、フォルダ構造を保ったままファイルコピーで`doboroku_dev/Content`直下に統合(`/Game/Blueprints/`, `/Game/Materials/`, `/Game/Meshes/`, `/Game/UI/`, `/Game/Input/`, `/Game/Maps/Lvl_RaceTest`)。ロード・コンパイルで相互参照が壊れていないことを確認済み。
2. **レベル遷移でGameState/GameModeが全消去される問題**への対応として、新規`BP_DoborokuGameInstance`(GameInstance)を作成しプロジェクト設定に登録。すごろく側の全プレイヤーデータ・盤面状態を保存/復元する仕組みを`BP_DoborokuGameState`に実装(`SaveStateForMinigame`/`RestoreStateFromMinigame`/`FindPlayerInArrayByNumber`/`ConsumeMinigameResultIfPending`)。
3. `BP_DoborokuGameMode`に`OnMinigameStarted`購読(→状態保存→`OpenLevel(Lvl_RaceTest)`)と、復帰用`RestoreGameAfterMinigame`(既存`StartGameEvent`を保存値で呼び出し、`InitializeGame`呼び出しと駒の初期配置だけを`bHasSavedGame`で分岐)を実装。
4. レース側`BP_GM_RaceTest`: `ReportResult`に結果集計を実装(同着でも一意な順位になるよう`FinishMiniGame`の比較ロジックを修正)、`OpenLevel`の戻り先を誤った`Lv_MainBoard`から実際の`Doboroku_Main`に修正、`NumHumanPlayers`をdoboroku仕様(人間1人固定)で初期化。
5. **既存の`HandleMinigameCell`が暫定UI(`WBP_MinigameResult`用の`BuildRandomMinigameRanking`+`OnMinigameResultReady`)を無条件発火していたため、新フローと二重動作しないよう削除**(重要、統合ガイドには明記されていなかった罠)。

全アセットはコンパイルエラー0件・保存済み。詳細な設計判断・ハマった点(パラメータ付きディスパッチャへのbind方法、Custom Eventの呼び出し方、`get_graph_definition`/`get_nodes_in_graph`のインデックス対応の罠、同着対応の順位計算など)は`CLAUDE.md`末尾の同名gotcha参照。

**PIE検証済み(2026-09-13追記)**: 「タイトル→モード選択→人数決定→ミニゲームマスに止まる(`HandleMinigameCell`直接呼び出し)→レース遷移→レース走行→`NextRound`連打でGameOver→`RequestFinish`→盤面へ自動復帰→コイン/ポイント/手番表示が正しく復元→実際にサイコロを振って駒が移動」の一連をPIEで通しで確認し、正常動作を確認した。検証中に2件のバグを発見し修正済み:
- **`DisplayedTurnPlayer`が復元処理で未設定のままだった** — 「いまのばん: -」と表示され、サイコロボタンが押せなくなるバグ。`RestoreStateFromMinigame`の末尾(`bHasSavedGame=false`をセットする直前)に`DisplayedTurnPlayer = GetCurrentPlayer()`を追加して修正。
- **`BP_GM_RaceTest::bReturnToBoard`をtrueにする処理がどこにも無かった** — 手動でセットしない限り、レース終了後`OpenLevel(Doboroku_Main)`が永久に呼ばれないバグ(統合時に見落としていた)。`ReceiveBeginPlay`の`NumHumanPlayers=1`設定の直後に`bReturnToBoard=true`を自動セットするよう追加して修正。
- 修正後、`bReturnToBoard`を手動セットせず最初から最後まで通しで再検証し、正常動作を再確認済み。

**まだ未検証(次回以降でよい、優先度低)**:
- 実際のドラフトUI(`IMC_Draft`の4パッド入力)は今回`HandleMinigameCell`直接呼び出し+`NextRound`連打というショートカットで進めたため未検証。CPU任せの自動選択だけは機能している(NumHumanPlayers=1が正しく伝わり、レースが実際に3D空間で完走した)。
- ミニゲーム統合ガイド§3の「未確定・要相談の項目」(ゴール済みプレイヤーの扱い、同着処理)は今回は暫定対応(同着はPlayerIndex若い順)で進めた。仕様として問題ないか要確認。

## 0.18 直近の作業（2026-09-13）: パネルを半透明に+ボタンのホバー/コントローラーフォーカス表示+押し込み演出

ユーザーから2点の演出依頼: (1)コントロールパネルの背景を完成時は透けるようにしたい、(2)はじめる/おわる
ボタンをマウス・コントローラーどちらで選択しても分かりやすく、押し込みのような演出が欲しい。

(1)は「画面全体の背景」か「パネル画像自体」のどちらを指すか曖昧だったため確認したところ、**パネル画像
自体を半透明にして背後のタイトル画面の背景がうっすら透けて見えるようにしたい**という回答だった。

**実装**:
- `PanelBG`(`T_ControlPanel`)のBackgroundブラシの`tint_color`のアルファ値を調整。PIE中にライブ
  ウィジェットインスタンスを直接編集して複数の値(0.82→0.55→0.68)を試し、その都度スクリーンショットで
  確認する高速ループで決定 → **最終値0.68**。アセット本体にも同じ値を書き戻してcompile+save。
- `Btn_Start`/`Btn_End`の背後(パネルより前・ボタンより後ろ)に`Glow_Start`/`Glow_End`という`Image`を
  追加。`WidgetService.reorder_component(widget_path, component_name, new_index)`でz順を調整(既存の
  remove_child+add_child再追加トリックより簡単な正式なAPI)。
- `Tick`で毎フレーム `KismetMathLibrary::BooleanOR(Widget::IsHovered(), Widget::HasKeyboardFocus())`
  を評価し、`Glow_X`の`Visibility`をVisible/Collapsedに切り替え。**`UButton`標準のHovered/Pressed
  スタイルはマウスホバーにしか反応せず、コントローラー/キーボードのナビゲーションフォーカスには反応
  しない**ため、この専用チェックが必要だった。
- 最初のグロー実装(8px外側に拡張・アルファ0.9)は**パネルのテクスチャを完全に覆い隠し、`Btn_End`では
  パネルの角丸を突き破って背景にまではみ出す**という失敗だった。PIEスクリーンショットの該当箇所を
  切り抜き2倍拡大して確認し発見。**修正: 拡張幅3px・アルファ0.4**に縮小 → パネルの金属質感を保ちつつ
  柔らかい金色のハイライトとして自然に見えるようになった。
- 「押し込み」演出: `Btn_Start`/`Btn_End`に`OnPressed`/`OnReleased`をバインドし、押下時に
  `SetRenderTranslation((0,4))` + `SetRenderScale((0.96,0.96))`、離した時に`(0,0)`/`(1,1)`に戻す。
  この2つのイベントはコントローラー/キーボードの確定ボタンでも(フォーカスが当たっていれば)マウス
  クリックと同様に発火するため、追加の分岐なしで両入力方式に対応できた。

**検証方法**: 実マウス・実コントローラーが無い環境のため、`unreal.Widget.set_focus()`(discover_python_class
で見つけたPythonネイティブメソッド、BPノードではない)でライブウィジェットにキーボード/コントローラー
相当のフォーカスを与え、`has_keyboard_focus()`で確認 → スクリーンショットでグロー表示を確認。押し込みは
生成される`BndEvt__..._OnButtonPressedEvent__.../OnButtonReleasedEvent__...`を直接`call_method`で
呼び出し、`render_transform`の値が期待通り変化→リセットされることを確認。

詳細はCLAUDE.md末尾の同名gotcha参照。

## 0.17 直近の作業（2026-09-13）: `WBP_TitleScreen`を実際の起動フローに接続+ボタン配線完了

ユーザーが自分でPIEしてもタイトル画面が見えない、と報告(「一度こちらの方で確認したいんですが、
こちらでPIEしても、タイトル画面が確認できません。」)。原因は`WBP_TitleScreen`がこれまで
`spawn_widget_in_pie`による手動デバッグ表示でしか確認されておらず、**`BP_DoborokuGameMode`の
実際の起動チェーンは直接`WBP_StartScreen`を作成していた**ため(=タイトル画面自体はバグではなく、
単に本番フローに未接続だった)。

**`BP_DoborokuGameMode::EventGraph`の起動チェーンを変更**:
- 旧: `Create WBP_DebugHUD → AddToViewport(DebugHUD) → Create WBP_StartScreen → Set
  StartScreenWidgetRef → AddToViewport(StartScreen)` が起動時に自動実行。
- 新: `... → AddToViewport(DebugHUD)` の`then`の接続先を、新規追加した
  `Create WBP_TitleScreen → Set TitleScreenWidgetRef(新規オブジェクト変数) →
  AddToViewport(TitleScreen)` に付け替え。旧`Create WBP_StartScreen`以降のチェーンはそのまま
  残し、新規パラメータ無しCustom Event `ShowStartScreen`の`then`から呼べるようにした(＝
  「オンデマンドで元のチェーンを再実行する」形。`disconnect_pin`+`connect_nodes`で既存リンクを
  付け替え、`build_graph`で新規ノード追加、という組み合わせ)。

**`WBP_TitleScreen`にクリックハンドラを実装**:
- `Btn_Start.OnClicked` → `GameplayStatics::GetGameMode`(pure) → `Cast To BP_DoborokuGameMode`
  → (成功時) `Call ShowStartScreen`(castの戻り値を`self`に) → `RemoveFromParent`(selfピン未接続
  =暗黙の自分自身でOK、コンパイルエラーなし)。
- `Btn_End.OnClicked` → `KismetSystemLibrary::QuitGame`(`SpecificPlayer`未接続でも動作 =
  内部で最初のローカルPlayerControllerにフォールバックする)。

**検証方法**(このプロジェクトで確立済みの「`*WidgetRef`経由で実ハンドラを呼ぶ」パターンを使用):
`BP_DoborokuGameMode`に新規`TitleScreenWidgetRef`オブジェクト変数(`add_object_variable`で作成
— 既存の"objectリファレンス変数はprimitive型しか作れない"という古いgotchaは誤りで、
`add_object_variable`なら一発で作れる)を追加し、CreateWidgetの戻り値をSetするノードを挿入。
PIE起動後、`gm.get_editor_property("TitleScreenWidgetRef")`で実ウィジェットを取得し、
`call_method("BndEvt__WBP_TitleScreen_Btn_Start_K2Node_ComponentBoundEvent_0_..._DelegateSignature")`
/ `Btn_End`版(index=1)を直接呼び出して確認:
- はじめる → タイトル画面が消え、`WBP_StartScreen`のモード選択画面(体験モード/通常モード)が
  正しく表示された(スクリーンショットで確認)。
- おわる → 別のPIEセッションで呼び出し、`IsPIERunning`が`False`に変化(ゲームが正しく終了)。

通常の`StartPIE`(手動操作なし)でもタイトル画面が自動表示されることをスクリーンショットで確認済み
— これでユーザー自身のPIEでも最初にタイトル画面が見えるようになった。

**まだ残っている**(任意/軽微): タイトルロゴの小さなチェッカー柄の焼き込み(メインタイトルと
サブタイトル帯の間の隙間)。

## 0.16 直近の作業（2026-09-13）: 背景除去スクリプトを滑らかに改良+パネル実装完了

ユーザーから「切り抜きの部分が粗い」との指摘。原因は背景除去スクリプトが**アルファ値を0か255かの
二択(ハードエッジ)で決めていた**ため。これを、境界付近のピクセルの白さに応じて滑らかにアルファを
変化させる方式(連続的なランプ)に改良し、角の丸み等がなめらかに見えるようにした(境界を横切る
アルファ値が`0→26→26→51→89→255`と段階的に変化することを確認)。

あわせてユーザーから、修正版の「左コントロールパネル」(チェッカー柄問題を解消した白背景版)と、
「おわるボタン」(下の余計な影を除去した版)を受け取り、改良スクリプトで処理・タイトクロップして
`T_ControlPanel`(1364×767)・`T_BtnEnd`(1364×766)として再インポート。`WBP_TitleScreen`の
仮グレー矩形パネルを実際のパネル画像に、`Btn_End`のスタイルも新しいテクスチャに差し替え。

PIEで確認 — 本物の金属パネル(角丸・ネジ・ヘアライン加工)の上に両ボタンが正しく配置され、
影の問題も解消済み。見た目は`配置図.jpg`とほぼ一致。

**まだ残っている作業**: ボタンのクリック処理(はじめる→モード選択画面へ、おわる→ゲーム終了)と
GameModeの起動フロー変更(現在も直接`WBP_StartScreen`を表示している)は未実装。タイトルロゴの
小さなチェッカー柄の焼き込み(メインタイトルとサブタイトル帯の間の隙間)も任意で残っている。

詳細は`CLAUDE.md`末尾の同名gotcha参照(改良版スクリプトのアルゴリズム詳細)。

## 0.15 直近の作業（2026-09-13）: 「はじめる」「おわる」ボタン実装(スクリプトで背景除去)

これまで3回試して失敗していた透過PNG問題の根本原因が判明: **Gemini等の画像生成AIに「透明背景で」と
指示しても、AIはアルファチャンネルを出力できず、チェッカー柄という「絵」を描いてしまう。** PNG形式で
保存しても、フォーマット上はアルファチャンネルがあるのに実際の値はほぼ全域が不透明(255)で、RGB側に
チェッカー柄の色(明るいグレーと暗いグレーの交互)が焼き込まれているだけ、という状態だった。

**対策**: プロンプトを「単色の白背景で」に変更してもらい、生成された画像(白背景、チェッカー柄なし)を
`はじめるボタン.jpg`/`おわるボタン.jpg`として受け取り、**自作のPowerShellスクリプトで背景除去**
(画像の外周から白色ピクセルをBFS(幅優先探索)で塗りつぶし、外周と繋がっていない白(文字の内部など)は
保護する方式)。誤って文字の中身まで透明にしてしまう問題を回避しつつ、確実に透過PNG化できた。
背景除去後、実際のコンテンツの外接矩形でタイトクロップしてからインポート:
`T_BtnStart`(1296×496)、`T_BtnEnd`(1034×526)。

`WBP_TitleScreen`に`PanelBG`(仮のグレー矩形、`左コントロールパネル`の本番画像待ち)・`Btn_Start`・
`Btn_End`を追加し、`配置図.jpg`をピクセル解析(ASCIIアートで濃淡マップ化)して求めた比率で配置。
PIEで見た目を確認済み — ボタンは正しく透過して表示され、配置図とほぼ一致する位置に収まった。

**小さな見落としを発見**: タイトルロゴ(`T_TitleLogo`)にも、メインタイトルとサブタイトル帯の間の
狭い隙間に、小さなチェッカー柄の焼き込みが残っていた(スクリーンショットを拡大して発見)。全体には
ほぼ影響しない程度の小さな箇所のため、修正するかどうかはユーザー判断待ち。

**まだ未対応**:
- `左コントロールパネル`画像はまだチェッカー柄問題が未解決(同じ「白背景で生成→スクリプトで除去」の
  流れで対応予定)。届き次第、`PanelBG`のプレースホルダーと差し替える。
- ボタンのクリック処理(はじめる→モード選択画面表示、おわる→ゲーム終了)とGameModeの起動フロー変更は
  まだ未実装。

詳細は`CLAUDE.md`末尾の同名gotcha参照(背景除去スクリプトの実装詳細、ロゴの見落とし発見方法など)。

## 0.14 直近の作業（2026-09-13）: 新規`WBP_TitleScreen`にロゴを実装(ボタンは保留)

タイトル画面を「はじめる/おわる」の専用画面として別途作る方針(以前の設計相談でB案として合意)に
基づき、`/Game/Doboroku/Blueprints/UI/WBP_TitleScreen`を新規作成。

- `解像度＿高.png`(1243×417、高解像度版ロゴ、透過確認済み)を`T_TitleLogo`に上書きインポート。
- `WBP_StartScreen`への一時的な組み込み(前回のセッションで解像度確認のためだけに追加した
  `IMG_TitleLogo`と非表示化した`TXT_Title`/`TXT_Subtitle`)は元に戻し済み — ロゴの本来の置き場所は
  この新しい`WBP_TitleScreen`。
- `WBP_TitleScreen`は`CanvasPanel`ルート + 背景`Border`(仮の水色、マップ完成までの仮置き) +
  ロゴ`Image`。ロゴの配置は`タイトル画面案.png`(1672×941)を目視で分析し、ロゴの外接矩形を
  画面全体に対する比率(x: 28%〜78%, y: 4.8%〜34.6%)として算出、`CanvasPanelSlot`の
  Anchorsをその比率でストレッチ指定(オフセット0)することで、解像度に依存せず同じ比率の位置に
  常に配置されるようにした。比率は画像自体のアスペクト比(1243:417)とも一致するよう選定して
  いるため、歪みは発生しない。
- PIEで表示確認し、モックアップと近い位置・大きさになっていることを確認済み。

**「はじめる」「おわる」ボタンはまだ未実装** — ユーザーが用意した画像が`.jpg`でアルファチャンネルを
持てないため、PNGでの再保存待ち。ボタン画像が揃い次第、同じ`WBP_TitleScreen`に追加し、
`はじめる`クリックで既存の`WBP_StartScreen`(モード選択画面)へ遷移、`おわる`でゲーム終了、という
導線を実装する予定。GameModeの起動フロー自体もまだ`WBP_StartScreen`を直接表示する現状のままで、
`WBP_TitleScreen`を最初に表示するようには未接続(ボタンが揃ってから配線する)。

詳細は`CLAUDE.md`末尾の同名gotcha参照(`CanvasPanelSlot`の比率アンカーの組み方、
`capture_image`のPIE埋め込み時のエディタUI映り込みなど)。

## 0.13 直近の作業（2026-09-12）: タイトルロゴ画像の透過確認→インポート

`Docs/タイトル画面案.png`(AI生成のタイトル画面モックアップ)からロゴ文字部分を切り抜いて
Widgetに組み込みたいという要望に対応。

- ユーザーの1回目の保存(`Gemini_Generated_Image_....jpeg`)は見た目上チェッカー柄で透明そうに
  見えたが、**拡張子が`.jpeg`でそもそもアルファチャンネルを持てない形式**だった。PowerShellで
  `[System.Drawing.Image]::FromFile($path).PixelFormat`を確認したところ`Format24bppRgb`(アルファ
  なし)であることが判明し、チェッカー柄は実は不透明な灰色/白のピクセルとして焼き込まれていた。
- 2回目の保存(`title_logo_transparent_cropped.png`)は`Format32bppArgb`で、実際にピクセルの
  アルファ値をグリッドサンプリングして背景側が`A=0`、ロゴ本体が`A=255`になっていることを確認 —
  正しく透過PNGだった。
- `/Game/Doboroku/UI/Textures/T_TitleLogo`としてインポート(`TEXTUREGROUP_UI`に設定)。
- 使い捨てのテストWidget(青い背景の上にロゴ画像を重ねただけのもの)をPIEで表示し、透過が正しく
  描画される(灰色の四角や縁が出ない)ことをスクリーンショットで確認してから削除。

詳細・ハマったポイント(`WidgetService.add_component`の引数順、`SlateBrush.image_size`が
Pythonから直接設定しづらい件など)は`CLAUDE.md`末尾の同名gotcha参照。

## 0.12 直近の作業（2026-09-12）: 待機中の駒がカメラの方を向くように(→顔が見える向きに修正)

ユーザー要望「idle状態で駒はカメラに向かって正面を向くようにして(正対するようにして)」に対応。
`BP_PlayerPiece::Tick`の既存`Branch(bIsMoving)`の`else`(未移動=待機時)が今まで何も繋がっていな
かったため、そこにカメラの方を向く処理を追加した(`GetPlayerCameraManager→GetCameraLocation`と
自身の`GetActorLocation`を`FindLookAtRotation`に渡し、Yawだけ取り出して`SetActorRotation`)。

**最初の実装は逆向き(背中がカメラ側)だった**。ユーザー指摘「逆向きです。idle時に顔をみえるように
して」を受けて調査したところ、待機用メッシュ(`PieceIdleSkeletalMesh`、以前の黒表示バグ対応で
コンポーネントにYaw=90の補正が入っている)はアクターのローカル+X軸が「背中側」、−X軸が「顔側」に
対応していることが判明。`BreakRotator`の`Yaw`出力に180度を足す(`Add_DoubleDouble`)ことで
どちらの軸がカメラを向くかを反転させ、顔側がカメラを向くように修正した。

検証時の教訓: 最初にカメラの視点からの引きの1枚のスクリーンショットだけで「正面向き」と判断した
のは誤りだった(このキャラクターのフード・襟は前後どちらから見てもそれっぽく見えてしまう)。
今回は駒の片側・反対側の両方から寄ったアングルで確認し、片方は後頭部(顔なし)、もう片方は
上着の胸ポケットと笑顔の一部が見えることを確認して初めて正しいと判断した。

詳細は`CLAUDE.md`末尾の同名gotcha参照(`build_graph`の正しいPython呼び出し形もあわせて記録)。

## 0.10 直近の作業（2026-09-11）: 影側の暗さをライティングで解決(SkyLight強度アップ)

0.9までのテクスチャ明るさ調整後も「光の当たり方なのか若干暗く見えます」とのフィードバック —
これは色ではなく、`DirectionalLight`の反対側(影になる面)が暗いという**ライティングの問題**と
判断。

- 同じ駒を光が当たる面/影になる面の両方からスクリーンショットで比較し、影側が明確に暗いことを確認。
- 第一候補として`Config/DefaultEngine.ini`に既にあった`r.LocalExposure.ShadowContrastScale`
  (Local Exposureのローカルトーンマッピング機能)を0.8→0.05まで下げて試したが、**見た目にほぼ
  変化なし**(このゲームのようなフラットで低ダイナミックレンジのシーンでは効果が薄いと判明)。
- 第二候補の`SkyLight`強度を上げる方法に切り替え。PIE中に`SkyLight`アクターの
  `light_component.intensity`を直接書き換えてリアルタイムに試し(1.0→3→8→15→20→35と段階的に
  上げてスクリーンショット比較)、**20.0**で影側にも自然な色・グラデーションが出て、かつ
  盤面全体(床・他の駒)も白飛びしないバランスと判断。
- Editorワールドの実アクター(`EditorActorSubsystem.get_all_level_actors()`で取得、PIE中の
  インスタンスではない)に同じ値を設定し、`LevelEditorSubsystem.save_current_level()`で保存。
  新規PIEセッションで値が20.0のまま反映されていることを確認済み。
- テクスチャ側の`adjust_brightness`等(2.05/1.4/0.2、全4色)はそのまま維持。

詳細は`CLAUDE.md`末尾の同名gotcha参照。

## 0.9 直近の作業（2026-09-11）: 明るさ調整の追加チューニング＋全色適用

0.8で黄色に適用した明るさ調整(1.35/1.15)では「未だに黒っぽいです」とのフィードバック。
1色ずつ試す方針で、まず1P(赤)だけをより強く(1.8/1.3/彩度0.15)調整してPIEで確認 →
ユーザーから「あと少しだけ明るくしてそれを全体適用して」と了承をもらったため、
最終的に`adjust_brightness=2.05`, `adjust_saturation=1.4`, `adjust_vibrance=0.2`を
4色すべて(各色のConstructionWorker/idle、計8テクスチャ)に適用。赤・青・緑はPIEで
明るく鮮やかになったことを確認済み(黄色は前段階の確認で確認済み)。

## 0.8 直近の作業（2026-09-11）: 黄色駒の明るさ改善 + 頭上の色球削除

ユーザーから2点の指摘・依頼:
1. 「黄色だけを用いていたときはもっと明るかったです」— 3P(黄色)の駒が以前より暗く見える。
2. 「頭上の色球は削除して」— `PieceColorMarker`（各プレイヤーの体が別モデルになった今は冗長な、
   頭上の色識別用の小球）を削除してほしい。

**明るさ調査**: レベルの露出設定(`PostProcessVolume PPV_Global`のオートエクスポージャー、
`DirectionalLight`強度25000)を疑い、`ShowFlag.EyeAdaptation 0`で無効化してみたところ画面全体が
白飛びしたため、オートエクスポージャーは「正しく明るいシーンを補正している」だけで犯人ではないと判明。
4色のマテリアルインスタンスのパラメータ(DiffuseColorMapWeight, AmbientColor等)もすべて色間で完全に
同一だったため、マテリアル設定の問題でもない。唯一の違いは各色のベースカラーテクスチャそのもの
（赤・青・緑は`_r`/`_b`/`_g`サフィックス付きの後発インポート版、黄色だけ元のサフィックスなしテクスチャ
＝色分け前からある無加工のオリジナル）。**対処**: 黄色のベースカラーテクスチャ（歩行・待機の両方）に
`adjust_brightness=1.35`, `adjust_saturation=1.15`, `adjust_vibrance=0.1`を設定。レベル全体の照明を
変えず、対象アセットのみに限定した可逆的な調整。PIEのビフォーアフタースクリーンショットで明るさ向上を
確認済み。

**色球削除**: `PieceColorMarker`はグラフ内で`SetPieceColor`(4色分、各色の
`SetSkeletalMeshAsset`呼び出しの直前に挟まっていたため削除後に再配線が必要だった)と
`SetFrontFocus`(こちらは末端ノードだったため再配線不要)の計12ノードから参照されていたため、
先にそれらのノードを削除・再配線してからコンポーネント本体を`remove_component`で削除。
コンパイルエラーなし、PIEで色球が表示されないことを確認済み。

詳細は`CLAUDE.md`末尾の同名gotcha、および`project_player_piece_walk_animation.md`の
「2026-09-11 follow-up 2」セクション参照。

## 0.7 直近の作業（2026-09-11）: 待機状態(idle)が真っ黒になるバグの修正

ユーザー報告「確認したところ待機状態(idle)のときが真っ黒です」（歩行時は正常、idle時のみ）を調査・修正。
原因は2つ重なっていた:

1. **アイドルメッシュの正面向きが歩行メッシュと90度ズレていた。** 単独の検証用Blueprintでアイドル
   メッシュだけ配置し、歩行メッシュで正しく映ったカメラ角度から撮ると横/背面が映ることを確認。
   `RelativeRotation`の`Yaw`を試行錯誤し、`Yaw=90`で正面(顔)が正しく明るく映ることを確認。
   `PieceIdleSkeletalMesh`の`RelativeRotation`を`(Pitch=0,Yaw=90,Roll=0)`に設定（色に依存しない
   固定値、赤・青で確認済み、他2色も同一パイプライン由来のため同様と判断）。
2. **本当の主原因**: `PieceSkeletalMesh`と`PieceIdleSkeletalMesh`の両コンポーネントに、ユーザーが
   以前行った失敗済みの色変更実験の残骸`M_Idle_Red_Test`マテリアルが`OverrideMaterials`として
   Blueprint CDOレベルで残っていた。これはBlueprintのグラフのどこにも現れない(=`SetMaterial`
   ノード等が一切無い)、コンポーネントのプロパティとして直接埋め込まれた上書きで、正しい色別
   `tripo_material_*`を静かに覆い隠していた。`set_component_property(bp, comp, "OverrideMaterials",
   "()")`で両コンポーネントともクリアし、コンパイル・保存。PIEで4Pの`PieceIdleSkeletalMesh`の
   `override_materials`が空配列になったこと、および実際に緑色で正しく表示されることを確認済み。

**教訓**: メッシュ自体のマテリアルアセットを確認しても正常なのに描画が黒い/おかしい場合、
コンポーネントの`OverrideMaterials`プロパティ自体を疑うこと（グラフ監査では発見できない）。
詳細は`CLAUDE.md`末尾の同名gotcha、および`project_player_piece_walk_animation.md`の
「2026-09-11 follow-up」セクション参照。

## 0.6 直近の作業（2026-09-11）: プレイヤーごとの色モデル適用

`/Game/Characters/{red,blue,yellow,green}` にユーザーが色ごとの完全な3Dモデル一式（歩行メッシュ・
アイドルメッシュ・アニメ・独自スケルトン・専用マテリアル）をインポート済みだったのを、1P=赤/2P=青/
3P=黄/4P=緑（`WBP_PlayerHUD`の配色と一致）に正しく適用した。作業中に判明した重要事項:

- **`SetPieceColor`はユーザーが前回エディタで直接いじった痕跡（黄色を別の色にしようとした失敗実験
  `SetVectorParameterValueOnMaterials`約20個、空の`SetMaterial`）が残っていたため削除して整理した。**
  また`PieceIdleSkeletalMesh`という新規コンポーネント（ユーザーが既に追加済み、アイドル時のメッシュ
  表示切り替えロジックもBeginPlay/Tick/MoveToCellIndexに既に配線済み）があったが、`PlayAnimation`の
  アニメ指定ピンが3箇所とも空だった。今回、色ごとに`PieceSkeletalMesh`/`PieceIdleSkeletalMesh`の
  メッシュと`CurrentWalkAnim`/`CurrentIdleAnim`（新規オブジェクト参照変数）を切り替えるようにし、
  空だったアニメ指定ピンも埋めた。各色は専用スケルトンを使っているため、黄色のアニメを他の色の
  メッシュに再生すると壊れる可能性があった点に注意。
- **新発見**: `unreal.BlueprintService.add_object_variable`でオブジェクト参照型のBlueprint変数を
  問題なく追加できる（`CLAUDE.md`の古いgotchaは`add_variable`単体の話で誤って「不可能」と一般化して
  いた）。
- 検証中、新しい色のメッシュがPIEでもエディタビューポートでも真っ黒に見えて焦ったが、**単なる逆光**
  だった（カメラを反対側に回すと正しい色が見えた）。
- `PieceColorMarker`（頭上の色球、旧単色モデル時代の識別用）は今や冗長。削除はしていない（未依頼のため）。
  ユーザーに確認の余地あり。

詳細・全経緯は `project_player_piece_walk_animation.md` の「2026-09-11」セクション参照。

# 引継ぎメモ（最終更新: 2026-09-07）

新しいチャットを始めたら、**このファイル → `CLAUDE.md`（同フォルダ）の順に読むこと。**
`CLAUDE.md` には VibeUE / Blueprint 操作の罠が時系列で蓄積されている（末尾の gotcha 群が最重要）。
Codex等、Claude Code以外のツールで作業を引き継ぐ場合は `CLAUDE.md` の代わりに **`AGENTS.md`**（同一内容）を読むこと。

## 0.5 直近の作業（2026-09-07）: 駒モデル刷新 + 歩行アニメーション + 経路追従移動

`/Game/Doboroku/Blueprints/Board/BP_PlayerPiece` を作業員モデルに刷新し、歩行アニメーション・経路追従移動を実装済み。
詳細は memory の `project_player_piece_walk_animation.md` を参照。要点:

- 駒モデル: 旧コーン(プレースホルダー)→ `/Game/Characters/ConstructionWorker/Standard_Walk` スケルタルメッシュ
  （新規コンポーネント `PieceSkeletalMesh`、スケール**900**）。プレイヤー色識別は頭上の小球
  `PieceColorMarker`（既存の `MI_PlayerColor_*` を流用）に変更。旧`PieceMesh`は削除せず非表示化。
- **移動ロジックを瞬間移動→経路追従の補間移動に全面書き換え。** 盤面はスネーク状（1-7が+X、8-14が-X…と
  90度で折れ曲がる7セグメント構造）なので、単純な直線補間だと角を斜めに突っ切ってしまう
  （ユーザー報告「駒の移動方向と体の向きが正しくない」で発覚）。新規変数
  `CurrentCellIndex`/`MoveWaypoints`（配列）/`MoveWaypointIndex`/`TargetCellIndexForMove` と新規関数
  `GetCellLocationByIndex(Index)` を追加し、`MoveToCellIndex` は現在地の次のマスから目標マスまでの
  ウェイポイント列を組み立てて`Tick`で1区間ずつ歩くようにした。歩行アニメーションは
  `Standard_Walk_Anim` をループ再生、`MoveDuration`（1区間あたりの秒数、既定**1.8秒**）ごとに次の区間へ。
- 同一マスに複数駒がいる時の分散配置 `SetFrontFocus` が非表示化した旧`PieceMesh`をクラス指定で
  探していて無効化されていたのを新メッシュ向けに修正、分散幅の定数もスケール変更（150→900）に合わせて
  6倍に比例更新。あわせて駒が地面から浮いていたバグ（旧コーン用の高さオフセットを引きずっていた）も修正。
- **重大インシデント**: 移動完了待ちに `while piece.get_editor_property("bIsMoving"): time.sleep(0.1)` を
  Unreal組み込みPython内で実行し、**ゲームスレッドを完全にデッドロックさせてエディタが応答不能になった**
  （`Tick`とそのループが同一スレッドを奪い合うため）。`BuildAndLaunchGame.ps1 -SkipBuild` で復旧。
  **今後絶対にやらないこと**: エンジン駆動の状態変化をUnreal内Pythonの `while`/`time.sleep()` で
  待ってはいけない。別々の `execute_python_code` 呼び出しの間に、ホスト側（Bashツール等）で `sleep`
  すること。

## 0. 最初に確認すること

1. **`unreal-mcp` MCPサーバーの接続** — 失敗していることが何度かあった。Unreal側の作業前に必ず確認する。
   接続失敗は「機能が無い」のではなく接続の問題なので、ユーザーに再接続を依頼すること。
2. **PIEテスト前に** `unreal.PerformanceService.set_background_throttling(False)`、終わったら `True` に戻す。
3. **トークン節約ルール**（`CLAUDE.md` §10）に従うこと。研究室のTeamプランを**全員で共有**しているため、
   使いすぎると他の人の枠を奪う（超過課金は発生しない＝止める必要はないが、無駄遣いは避ける）。
4. **今後の実装方針（2026-09-06 ユーザー指示）**: これまで全機能をBlueprintのみで作ってきたが、
   **C++の方が実装しやすい部分（複雑な分岐ロジック・値の対応表・配線ミスが起きやすい処理など）は今後C++で書くこと。**
   `Source/doboroku_dev/` にはまだボイラープレートしかない（ゲームプレイクラスはゼロ）。UMG/Slateを
   C++から触るなら `doboroku_dev.Build.cs` に `Slate`/`SlateCore` の追加が必要。C++変更後は
   `BuildAndLaunchGame.ps1` でビルドし `lastBuild.status == "succeeded"` を確認するまで完了扱いにしない
   （`CLAUDE.md` 冒頭の Environment/evidence 節を参照）。単純な配線・ディスパッチャ購読・Widgetレイアウト
   は引き続きBlueprintの方が早いことが多いので、都度どちらが適切か判断する。

---

## 1. プロジェクト概要

「土木すごろく」— 土木を題材にした4人対戦型すごろくゲーム。Unreal Engine 5.8 + VibeUE の Python API で開発。

- **確定仕様書**: `Docs/土木すごろく_ゲーム仕様書_確定版_v1.0.md`（本書の §番号 はこの文書のもの）
- **プレイヤー構成**: P1 = 人間、P2〜P4 = CPU（`BP_DoborokuGameMode` にハードコード）。
  「1Pの番しかサイコロを振れない」のは**正しい動作**（`CanHumanRoll` が非CPUを要求している）。
- **主要アセット**:
  - `/Game/Doboroku/Blueprints/Core/` — `BP_DoborokuGameState` / `BP_DoborokuGameMode` / `BP_DoborokuPlayerState` / `BP_BoardCamera`
  - `/Game/Doboroku/Blueprints/UI/` — 各ウィジェット
  - `/Game/Doboroku/Blueprints/Board/` — `BP_PlayerPiece` / `BP_BoardCell`
  - `/Game/Doboroku/Data/` — DataTable・構造体・Enum

---

## 2. 最重要の設計原則 — ゲームロジックと表示の分離

**`TakeTurn` はサイコロ〜マス効果〜手番交代まで全部を同期的に解決する。**
一方、駒の移動・カメラ・UI は遅れて演出される。そのため **表示系が生のゲーム状態を直接読むと必ずズレる。**
実際にユーザーから3回連続で「ズレている」と報告を受け、その都度この原則で直した。

| 用途 | 参照するもの |
|---|---|
| ゲームロジック（判定・加点・進行） | `GetCurrentPlayer()` など**生の状態** |
| カメラの注視先 | `OnNextTurnReady` → `TurnTransitionDelay + CellUIDelay` 待ち |
| 「いまのばん」ラベル | `DisplayedTurnPlayer`（`PromoteDisplayedTurn` が `OnDiceStopped` 解禁後に更新、後述） |
| サイコロを振るボタンの有効/無効 | `CanHumanRoll()`（`DisplayedTurnPlayer == GetCurrentPlayer` を含む） |
| 物理サイコロの停止・出目表示・駒の移動 | 人間の手番は `OnDiceStopped`（スペース再押下）待ち、CPUは `TurnTransitionDelay` 後に自動（後述） |
| 各マスのUI生成 | `TurnTransitionDelay + CellUIDelay` 待ち |

**ただしブロック用フラグ（`b*Pending` 系）は即座に立てること。** 演出だけ遅らせ、ガードは遅らせない。
次に「〜がズレている」と言われたら、まずそこが生の状態を読んでいないかを疑うこと。

### サイコロの「目押し」停止（2026-09-06 追加）

サイコロは振ってから**人間の手番なら押した瞬間まで**回り続ける（タイマーで自動停止しない）。CPUの手番だけ
`TurnTransitionDelay` 後に自動停止する。`bDiceStopPending` / `OnDiceStopped`（GameState）が唯一の合図で、
`BP_Dice`・`BP_PlayerPiece`（駒移動）・`WBP_TurnHUD`（出目表示）は全員これを購読して同時に反応する。
詳細な設計・ハマった点は memory の `project_dice_roll_animation.md` を参照（`IsTurnInputBlocked` に
`bDiceStopPending` を足さないとCPUターンが人間の未確定ロールを追い越して進んでしまう、等）。

### ターン進行まわりの主要メンバー（`BP_DoborokuGameState`）

- **入力ガード**: `IsTurnInputBlocked()` = `bConstructionChoicePending` OR `bPreventionChoicePending`
  OR `bMinigamePending` OR `bPostGoalQuizPending` OR `bQuizWidgetOpen` OR（クイズ進行中）OR `bDiceStopPending`
- **ターン駆動**: `RequestHumanRoll()` → `CanHumanRoll()` → Custom Event `ExecuteTurn` → `ScheduleNextTurn`
  （`ScheduleNextTurn` はブロック中は自分を呼び直してポーリングし、解除されたらCPUなら続行・人間なら停止）
- **表示用**: `DisplayedTurnPlayer` / `PromoteDisplayedTurn` / `LastDiceValue` / `bDiceStopPending`
- **ディスパッチャ**: `OnDiceRolled` / `OnDiceStopped` / `OnNextTurnReady` / `OnConstructionChoiceRequested` /
  `OnPreventionChoiceRequested` / `OnMinigameResultReady` / `OnPostGoalQuizStarted` / `OnPostGoalQuizResolved`
  （いずれも引数なし。ウィジェット側が GameState から必要な値を直接読む方式）

---

## 3. 完成している機能

### ゲームシステム（仕様書の穴はすべて塞がった）

- **ターン進行** — `WBP_TurnHUD`（画面下中央）。「いまのばん: 1P（あなた）/ 4P（CPU）」「でため」「サイコロを振る」。
  CPUの手番は `ScheduleNextTurn` が自動進行し、選択待ち中は自動でポーズする。
  **スペースキーの入力経路は `BP_BoardCamera`（プレイヤーPawn）の1本だけ**で、同じ `RequestHumanRoll` ガードを通る。
- **クイズマス**（§7.4）`WBP_Quiz` — 4人同時回答、CPU自動回答（2〜7秒・正解率60%）、速度順位でコイン配分、20秒でタイムアウト。
- **建設マス**（§7.1）`WBP_ConstructionChoice` — 手番プレイヤー単独の選択。主要建設5種／全完成後はグレードアップ。
  費用不足・建設済み・強化済みは自動グレーアウト。
- **防災マス**（§7.2）`WBP_DisasterPreventionChoice` — 防災建設4種／被害の修復／点検を1リストに統合し状況で出し分け。
  **可変長リストを固定11スロット**（0-3 = 防災建設 / 4-9 = 修復 / 10 = 点検）で扱う設計。
- **ミニゲームマス**（§7.6）`WBP_MinigameResult` — 中身は §14 で対象外のため **順位ランダム＋報酬配布の暫定実装**。
  画面に「※ミニゲームの中身はこれから作ります」と明記。本実装は既存の `OnMinigameStarted` に繋げばよい（未使用で温存）。
- **ゴール後クイズ**（§7.5）`WBP_PostGoalQuiz` — ゴール済み・回答3問未満のみ。正解で知識+1（コインなし）。
  通常クイズとは**別の状態変数**を使う（同時に開きうるため）。開始は他UIが閉じるまで待つ。
- **災害マス・資金マス** — 既存実装（`TriggerDisaster` / `HandleFundCell`）。
- **結果画面** `WBP_ResultsScreen` — 合計まちづくりポイント順にソート表示。
- **スタート画面** `WBP_StartScreen` — 体験モード／通常モード選択。

### 演出・補助

- **カメラ** `BP_BoardCamera` — 桃鉄風の2段階演出。**ターンが回ってきた時点で（振る前に）その駒を参照**し、移動したら追従する。
- **駒** `BP_PlayerPiece` — 作業員モデル（`Standard_Walk`スケルタルメッシュ）が歩行アニメーション付きで
  盤面のスネーク経路をマス単位で歩く（2026-09-07実装、詳細は上記「0.5」参照）。同一マス上ではX/Yスロットで
  重ならないよう配置。
- **デバッグ設定画面** `WBP_DebugSettings` — PIE中に **Tabキー**で開閉。下記パラメータを実行中に調整できる。

---

## 4. 調整可能なパラメータ（Tabキーのデバッグ画面）

| 表示名 | 変数 | 既定値 | 意味 |
|---|---|---|---|
| Pitch / Yaw / Distance | — | — | カメラ位置 |
| FollowSpeed | `FocusInterpSpeed` | 2.0 | カメラが目標へ追いつく速さ |
| ターン遷移速度 | `TurnTransitionDelay` | 1.0 | 振ってから駒が動くまで |
| マス効果まち | `CellUIDelay` | 1.5 | 駒が着いてからマスUI・表示が切り替わるまで |
| CPUかんかく | `CPUTurnDelay` | 3.0 | CPUの手番間隔（**上2つの合計2.5秒より長く保つこと**） |

- ゲーム開始時は `StartGameEvent` で **1.5秒**待ってから最初のターンが始まる（盤面を見せるため）。
- **既定値は `BP_DoborokuGameMode::StartGameEvent` が実行時にセットしている。**
  デバッグ画面のスライダーは BeginPlay 時点の値しか読めないため、スライダー側のデザイン時の値と揃えること
  （揃っていないと表示が食い違う。詳細は `CLAUDE.md` の該当 gotcha）。
- 「まだ表示が早い／遅い」と言われたら、まず **マス効果まち** を動かしてもらうのが手っ取り早い。

---

## 5. 次にやるべきこと（優先度順）

> **システム的な穴は全て塞がっている。** 全マス種別と §13 のラウンド進行の各ステップが実際に動く。
> 残っているのは見た目・演出・コンテンツのみ。

1. ~~サイコロアセット~~ — **完了（2026-09-06、複数回の追加修正あり）**。`BP_Dice`
   （`/Game/Doboroku/Blueprints/Board/BP_Dice`）を実装済み。当初 `/Game/Fab/Classic_dice/dicemodel` を
   使う予定だったが、目の配置が1〜6の正しい対応になっていないことが判明したため、
   `/Engine/BasicShapes/Cube` + 21個の `Sphere` から自作。`OnTurnStarted`/`OnNextTurnReady` で駒の隣に
   事前移動。**「目押し」対応**: 振った後は人間の手番なら**スペースキーを再度押すまでタイマーなしで回り続け**、
   押した瞬間に `LastDiceValue` に対応する回転で着地・駒移動・HUD表示が同時に確定する（CPUの手番だけ
   `TurnTransitionDelay` 後に自動）。`GameState::OnDiceStopped` が唯一の合図で `BP_Dice`/`BP_PlayerPiece`/
   `WBP_TurnHUD` 全員がこれを購読。詳細・ハマった点（`IsTurnInputBlocked` に足さないとCPUが追い越す等、
   ノード削除後の繋ぎ直し忘れでサイコロが全く回転しなかった話も含む）は memory の
   `project_dice_roll_animation.md` と `CLAUDE.md` 末尾gotchaを参照。レベルに1体配置済み
   （`BP_Dice_Instance`）。**新規セッションでまず「サイコロ動く？」だけでも一度PIEで実際に見てから次に
   進むこと**（過去に配線切れが2週間分のデータチェックをすり抜けた実績あり）。
2. **タイトル画面** — 現状は `WBP_StartScreen`（モード選択）が最初。タイトルはその手前に挟む想定（§14 で正式名称は未定）。
3. **§12.1 常時表示HUD** — 4人分の合計ポイント／コイン、手番プレイヤーの強調。現状は開発用 `WBP_DebugHUD`（生テキスト）のみ。
4. **§12.2 ポイント獲得演出** — 獲得理由・種類・増加量の一時表示と数え上げ。現在は即時加算のみ。
5. ~~駒の最終モデルと歩行アニメーション~~ — **完了（2026-09-07）**。上記「0.5 直近の作業」参照。
   `project_player_piece_walk_animation.md` に全経緯あり。
6. **ミニゲーム3種の中身** — §14 で対象外。暫定実装で穴は塞いである。

### 既知の制限

- `GetHumanPostGoalParticipant` は**人間1人前提**。§2.1 は人間2〜4人も許容しているが、GameMode が
  1人 + CPU3体をハードコードしているため現状は問題なし。人間を増やすならゴール後クイズUIも
  `WBP_Quiz` と同じ4人分パネル方式にする必要がある。
- 「何も選べません」系のメッセージなど、§14 で保留になっている分岐は暫定文言のまま。

---

## 6. PIEでの検証レシピ

```python
# 1) PIE開始（StopPIE と StartPIE は別コールに分けること。同一コールだと失敗する）
unreal.PerformanceService.set_background_throttling(False)
vibeue.exec_tool("EditorToolset.EditorAppToolset", "StartPIE")

# 2) ゲーム開始（スタート画面の実ボタンハンドラを叩く）
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
gm = unreal.GameplayStatics.get_game_mode(world)
gm.get_editor_property("StartScreenWidgetRef").call_method("OnExperienceClicked")

# 3) サイコロを振る（inject_key は Actor の InputKey に届かない。生成ハンドラを直接呼ぶ）
# ※ 最初の1P（人間）とは限らない。手番の順序はゲーム開始時のサイコロで決まるので、
#   事前に gs.get_editor_property("DisplayedTurnPlayer").get_editor_property("PlayerNumber") で確認すること。
pawn = unreal.GameplayStatics.get_player_pawn(world, 0)
k = unreal.Key(); k.import_text("SpaceBar")
pawn.call_method("InpActEvt_SpaceBar_K2Node_InputKeyEvent_1", args=(k,))
# 人間の手番はここでサイコロが回転し始めるだけで止まらない（bDiceStopPending=True）。
# もう一度同じ呼び出しをすると「止める」判定になり、その瞬間の LastDiceValue に対応する回転で確定する。
# 回転演出自体を確認したい場合は、この直後と1秒後の dice.get_actor_rotation() を比較すること
# （bRolling が True のままかつ回転値が変化していることを見る＝過去に配線切れで無反応だった実績あり）。

# 4) ウィジェットのボタンを押す（GameMode の *WidgetRef から実ハンドラを呼ぶ）
w = gm.get_editor_property("ConstructionWidgetRef")
w.call_method("BndEvt__WBP_ConstructionChoice_Btn_Option0_K2Node_ComponentBoundEvent_0_OnButtonClickedEvent__DelegateSignature")

# 5) テスト用に手番を進めたいときは内部APIを直接（ガードの内側）
gs = unreal.GameplayStatics.get_game_state(world)
gs.call_method("ExecuteTurn")
```

- **ガードは必ず両方向で確認する**（ブロック中は動かない ＋ 非ブロック時はちゃんと動く）。
  片方だけだと「そもそも呼べていなかった」のを見逃す（実際に一度見逃しかけた）。
- 自動クローズするパネルはMCPの往復より短命。見た目を見たいときは一時的に Duration を伸ばす。
- 状態で判定できることはスクリーンショットを撮らない（トークン節約）。多カラムのレイアウトだけは実機スクショ必須。

---

## 7. 参照すべきメモリファイル

`C:\Users\kinosita\.claude\projects\C--Users-kinosita-Documents-Unreal-Projects-doboroku-dev\memory\` 配下:

- `MEMORY.md` — 全メモリのインデックス。まずこれ。
- `project_dice_roll_animation.md` — **サイコロ実装の全経緯（Fabアセット断念→自作→サイズ調整→重なり回避→
  目押し化→回転が動かないバグの発見と修正）。サイコロ絡みの作業前に必読。**
- `project_turn_input_and_minigame.md` — **ターン送り・CPU自動進行・入力ガード・演出タイミング3段階の修正履歴（サイコロアセットを足す前に必読）**
- `project_post_goal_quiz.md` — ゴール後クイズ（通常クイズと状態を分けた理由・開始を遅延させた理由）
- `project_construction_cell_ui.md` — 建設マスUIの設計判断
- `project_disaster_prevention_cell_ui.md` — 防災マスUI（可変長リストを固定11スロットで扱う設計）
- `project_quiz_cell_implementation.md` — クイズマス実装の経緯と重大バグ3件
- `project_results_screen.md` — 結果画面／スタート画面
- `project_piece_and_camera_roadmap.md` — 駒・カメラの設計判断（旧プレースホルダー時代の記録。解決済み）
- `project_player_piece_walk_animation.md` — **駒モデル刷新・歩行アニメーション・経路追従移動の全経緯
  （2026-09-07）。今後駒の見た目・移動に触るなら必読。**
- `feedback_debug_settings_screen_pattern.md` — デバッグ設定画面への項目追加パターン

---

## 8. 特に踏みやすい罠（全文は `CLAUDE.md` 末尾）

**Blueprint編集を始める前に `CLAUDE.md` の gotcha 群に目を通すこと。** 特に危険なもの:

- `build_graph` の `variable_set` は `params` の `"value"` を**エラーも出さず無視する**。必ず `set_node_pin_value` で設定し readback で確認する。
- `build_graph` の `spawner_key` は `SPAWN ...` キーを受け付けない → `create_node_by_key` を使う（キーは日本語ローカライズ。必ず `discover_nodes` から取る）。
- 別クラスのメンバーへの Set は `create_node_by_key` の `SPAWN K2Node_VariableSet|Set <名前>` か `member_set`。`variable_set` は `class` 指定を無視する。
- クラス型・オブジェクト型のピン既定値は `get_node_details` に**表示されない**。設定失敗と誤判断しないこと。
- 同一オブジェクトから同じ `Delay` 入り Custom Event を複数回呼ぶと、後のDelayが前を潰す → 呼び出し元インスタンスごとに分ける。
- 手作業で「4人分を4回展開」した複雑な配線は、コンパイルが通るのに実行が不安定になることがある → `ForEachLoop` に書き直すと直る。
- 「全員が条件を満たしたか」は `ForEachLoopWithBreak` より**カウンタと配列長の比較**の方が確実。
- HorizontalBox / VerticalBox の子スロットは既定 `Automatic` で横並びが左に潰れる → `find_object` で `Slot` を掴んで `SlateChildSize(FILL)`。
- 入力にガードを足す前に**全Blueprintで同じキーのバインドを洗う**（実際に発火するのは所持Pawn側）。
- `InputService.inject_key` は Actor の InputKey に届かない（`handled_down:true` でも発火していない）。
- クリックハンドラは**自前の表示更新を先、ゲーム側の呼び出しを後**に書く（逆だと結果表示を上書きしてしまう）。
- `LogsToolset.GetLogEntries` は必ず `category:"LogBlueprint", pattern:"Error"` に絞る（広いと自分のPython出力を拾って大量にトークンを消費する）。
- PIEでの `Delay` は指定時間の約2倍かかる（原因未特定・実害は軽微）。
- `StopPIE` は非同期。同一コール内で `StartPIE` すると失敗する。
- PIE中・停止直後は `get_nodes_in_graph` などが `None` / 空を返すことがある → `scan_paths_synchronous(force_rescan=True)` して読み直す。
- `KismetMathLibrary::Add_FloatFloat` は存在しない（`Add_DoubleDouble` を使う）。関数名を1つ間違えると、それを参照する接続すべてが別々の失敗として報告される。
- `capture_image {"source":"editor"}` はレベルエディタが複数ペイン構成（`ViewportService.get_viewport_info().layout != "OnePane"`）だと**別ペインの古い画面を撮り続けることがある**。撮り直す前に一度 `set_viewport_layout("OnePane")` + `set_viewport_type("perspective")` + `set_realtime(True)`。
- Fabの「ダイス」的アセットは**目の配置が1〜6と対応している保証がない**（このプロジェクトの`Classic_dice`は実際に対応が壊れていた）。ゲームロジックに使う前に全6面を目視確認すること。
- **`delete_node` でexecチェーン途中のノードを消したら、その手前のノードの `then` を次のノードへ明示的に繋ぎ直す。** `disconnect_pin`で隣接ピンを掃除しただけでは自動的には繋がらない。コンパイルは通り、データ状態のチェックも通ってしまうため、実際にPIEで**視覚的に**（例: 1秒間隔で2回actorの回転値をサンプリングするなど）確認しないと見逃す。実際にサイコロの回転演出がまるごと死んでいたのに気づかなかった実績あり。
## 1.02 直近の作業（2026-09-28）: 終盤でCPU倍速が切れる不具合／起動マップ

- 起動マップ（パッケージ版で最初に開くマップ）を `/Engine/Maps/Templates/OpenWorld` → `/Game/Maps/Doboroku_Main` に変更（`Config/DefaultEngine.ini` の `GameDefaultMap`。起動中エディタの設定値も同じ値に更新済み）。パッケージ前に `doboroku.ImitationCPU=0` の行を消すのを忘れないこと。

- 症状：CPU倍速オンなのに、終盤（誰かがゴールした後）にラウンド最後の手番のCPUだけ等速になる。
- 原因：`UDoborokuDiceTurnWidget::UpdateCPUFastMode` が `bPostGoalQuizQueued`（ゴール後クイズの予約）も「等速にする理由」に入れていた。予約はラウンド最後の人がサイコロを振った瞬間に立つので、その人の歩行＋マスのイベント（約20秒）が等速になっていた。
- 修正：予約は条件から外し、等速にするのは `bQuizWidgetVisible`（通常クイズの画面）と `bPostGoalQuizPending`（ゴール後クイズの実施中）だけ。
- PIEで確認：1Pゴール済み・全員CPU・2倍で、ラウンド最後の2Pは予約中も2.0倍、ゴール後クイズの開始で1.0倍。
- 確認方法：`register_slate_post_tick_callback` で「倍率・表示中の手番・クイズ系フラグ」の変化だけを記録すると、どのフラグで切れたか一目で分かる。

## 1.01 直近の作業（2026-09-28）: 右下のメニュー案内／一人称ボタンのキー表記

- 盤面の右下に「＋ボタン（Pキー）：メニュー」を常時表示（`UDoborokuPauseHintWidget`、`DoborokuPauseMenu.cpp`）。サイコロHUD（`UDoborokuDiceTurnWidget::NativeConstruct`）が作る。
  - ZOrder は **-1**（盤面のどの画面より下）。最初は 5 にしていて、マス説明などの説明UIの上に出ていた。説明UI・クイズ等（Z 0 以上）が出るとその下に隠れる。吹き出し（-10）よりは上。
  - メニューを開いている間とメニューを開けない画面（タイトル・人数設定・ミニゲーム・結果）ではフェードアウト。
- 一人称ボタンの文言を2行に変更：「目線カメラ：オフ／Yボタン（Vキー）」（14pt、ボタン 262×53、パネル上端より上に収まる）。Pro Controller の印字 Y = `Gamepad_FaceButton_Top`（切り替えキーと同じ）。
- PIE で確認済み：マス説明が案内の上に来る／1Pの番に2行表示が枠内に収まる。
- 未決：メニュー画面の見出しは「ポーズ」のまま（案内は「メニュー」）。名称の統一はユーザーの回答待ち。

## 1.00 直近の作業（2026-09-28）: 人間の手番の倍速／ゴール後クイズの問題文を左揃え／ルート沿いの車を走らせる

- ① 人間の手番の倍速（ポーズ画面の「せってい」→ゲーム）：
  - 「ひと ばいそく」（オン/オフ）と「ひと のはやさ」（1.5〜2.0倍、0.1刻み）を追加した。CPU 倍速と同じ仕組み（全体の時間の速さ）で、表示中の手番が人間のときに効く。クイズ・ゴール後クイズの画面の間は1倍。
  - `UDoborokuCPUFastMode.bHumanEnabled/HumanSpeedScale`、`UDoborokuSettingsSave.bHumanFast/HumanFastScale`（保存される）、`EPauseSetting::HumanFast/HumanSpeed`、`UDoborokuDiceTurnWidget::UpdateCPUFastMode`。
  - 設定のラベルの幅を 215→240 にした（「ひと ばいそく」が ◀ に付いていた）。Tab のデバッグパネルには足していない。
  - PIE：1P の手番で時間の速さが 1.5 になることを確認した。確認後、設定はオフに戻して保存した。
- ② クイズの問題文：通常クイズ `WBP_Quiz.TXT_Question` はもともと左揃え（PIE で2行目も左揃えと確認した）。中央揃えだったのはゴール後クイズ `WBP_PostGoalQuiz2.TXT_Question` なので、`Justification=LEFT` にした。
- ③ 右のマップのルート沿いの車道（`Town_Road_106〜235`、ルートから約2,000）に駐車していた `Town_Car_0` / `_4` / `_1` を走らせた。
  - 新規 C++ `ADoborokuRouteTraffic`（`Town_RouteTraffic`、フォルダ Town/Cars、常時ロード）。
    - 車道の中心線に沿って左側通行で往復する。端で一度止まり、行き先の車線が空いていればゆっくり向きを変える。
    - 前方の自分の車線にいる車（自分たちの車は道なりの距離、町の車・橋の車・駐車車両は前方の帯）と駒（actor と見えているメッシュの位置）の手前で、減速して止まる。
  - 橋の車の折り返し（x −5,868）と重ならないよう、部品106から始めた。
  - 車線の上にあった植木鉢 `Town_Bush_37` を路肩の外へ動かした（元の位置は `Tools/TerrainGen/route_traffic_backup.json`）。
  - 配置は `Tools/TerrainGen/route_traffic.py`（`check()` で車線の上の障害物を調べ、`apply()` で置く。`remove()`）。
  - PIE（CPU4人・4倍速・ミニゲーム省略で約100秒）の結果：
    - 車どうしの最短距離は720（反対車線のすれ違い）、駒との最短距離は1,600。
    - 位置が跳んだり向きが急に変わったりしたフレームは0。3台とも走り続けた。
- 学習データ：`Saved/ImitationLearning/Logs/` に、ユーザーが 13:30〜13:56 に遊んだ3局（人間の判断のみ）が入っている。

## 0.99 直近の作業（2026-09-28）: CPU の強さで建設・防災の選び方を変える

- ユーザー決定：データは人間1人＋CPU3人で集める。強さは、モデル1つの使い方で3段階にする。
  - つよい：一番選びそうな手
  - ふつう：確率どおりに抽選
  - よわい：`doboroku.ImitationWeakRandom`（既定0.5）の割合でランダム、残りはふつう
- 実装：`DoborokuImitationBrain.cpp` の `ChooseWith`（`GameState.CPUStrengthLevel` 0/1/2 を読む）。点検の強制とクイズの正解率はそのまま。
- 確認（PIE、テストの間だけ `doboroku.ImitationCPU 1`、古いモデル）：各強さで `cpu_construction_turn` を6回ずつ呼んだ。
  - よわいだけ `weak CPU -> random legal action` が出た。
  - つよいは6回とも「何もしない」（古いモデルで一番確率が高い手が「何もしない」）。
  - テスト後に `doboroku.ImitationCPU 0` に戻し、`Logs/` が空のままであることを確認した。
- 再学習後にやること：「つよい」が何もしないばかりにならないかを、同じ方法で確認する。
- `validate_logs.py`：
  - 建設・防災の件数を分けて表示するようにした。それまでは両方を混ぜて「usable decisions」と数えていた。
  - 防災の判断しかない対局も分割に入れる（人間1人だと起きやすい）。
  - 旧ログで確認した結果：建設 33→使えるのは28、防災 10→使えるのは9。
- 防災マスの判断は `UDoborokuDisasterMenu::Confirm`（`DoborokuMasuMenu.cpp`）から、同じ対局ファイルに `decision_type: "prevention"` として記録される。

## 0.98 直近の作業（2026-09-28）: 模倣学習のデータを取り直す準備

> 注：§0.96〜§0.98 は別のセッションの作業。そのセッションが 2026-09-27 夜に `HANDOFF.md` の §0.93・§0.94 に書いた記録は、2026-09-28 11:03 に別の版で上書きされて消えていたので、番号を付け替えて書き戻した。同じ時に `CLAUDE.md` の追記も消えていたので、末尾に書き戻した。

- ユーザー指示「学習データを削除してもう一度データを集めて再学習させたい」。
- 旧ログ9局（人間の判断：建設33・防災10）と `split.json` / `split_eval_20260927.json` / `Eval/*` を `Saved/ImitationLearning/Archive_20260928/` へ移した。削除はしていない。`Logs/` は空。
- 「何もしない」が多かった原因の1つ：建設マスの「何もしない」9件のうち5件は、選べる手が1つしかない場面（コイン不足）だった。
  - `UDoborokuImitationLibrary::LoadDecisionLogs` で、合法手が1つ以下の判断は学習・評価で読み飛ばす（problems に `forced (single legal action), skipped` と出る）。
  - `validate_logs.py` の件数も同じ基準で数える。
- 集めている間の CPU：`Config/DefaultEngine.ini` に `[SystemSettings] doboroku.ImitationCPU=0` を追加（ランダムCPU）。起動後にログで `LastSetBy: SystemSettingsIni` を確認した。**再学習後にこの行を消すこと。**
- 再学習の手順：`python Tools/Imitation/validate_logs.py` → エディタで `T.start()`→`T.finish()`→`T.evaluate()`（建設）と `kind="prevention"`（防災）→ 評価を見て `use_all=True` で作り直し → ini の行を消す。詳細は `Docs/模倣学習CPU_運用手順.md`。

## 0.97 直近の作業（2026-09-27 夜）: 水門を下水のマンホールより下流へ移設し、川筋を合わせた

- 理由：水門の役割は「下流側の水位上昇で、支流からマンホールへ逆流するのを止める」こと（災害実装手順書 §17・§18）。
  - 支流 `Water_River_Branch` は本流と合流せず、単独で海に出る（全長約30,600）。
  - 旧位置（源流から約9,100、30%）では、逆流被害のマンホール3つのうち2つが水門より海側にあった。
- 最終位置：源流から **16,000**、(-18538,-282)、倍率 **0.60**、yaw −184.4、z −350。西の建物 `Town_Mid_right_44` から約810、東の道路から約820（ユーザーの指示で、道路・建物から離すために2回動かした）。
- 道具（`Tools/TerrainGen/`）：
  - `watergate_move.py`：模型の地面より上の頂点で、道路・建物との重なりと距離を判定する（外接箱だと、埋まった部分まで含んで判定が厳しすぎる）。`apply(dist, scale, offset)` で水門・`BuiltSwitch_WaterGate`・点検演出の撮影位置を同じ差分だけ動かす。`undo()`。
  - `watergate_fit.py`：
    - `realign()`：元の地形を800横へずらして写し、川筋を水門の中心に合わせる。水門の前後2,500までは全量、6,500までで0に戻す。高さ −50 より下だけ変え、そのうえで壁の下を −340 まで上げる。戻すときは `realign_undo()`。
    - `update_ground_all()`：`ground_all.json` を水門の周りだけ取り直す。
    - `paving_hits()`：舗装メッシュに直接光線を当てて調べる（`Fill_*` には衝突判定がない）。
- 水面：`Water_River_Branch` のスプライン点3・4の幅を 6600 にした（元の値は `watergate_width_backup.json`）。
- 町タイル：`seam_dump.json` は 9/25 版のまま（今書き出すと全136チャンクが変わる。最新は `seam_dump_now_20260927.json`）。`python town_fill.py all` のあと、変わった6チャンク（05_04〜05_06、06_04〜06_06）だけ作り直した。変更前は `*_before_watergate.json`。
- ピクニックテーブル `Park_04_Picnic` を (−889,+142) ずらした。
- 建設演出のカメラ：CameraOffset を引いて高くした（pitch −24 / yaw 80）。点検演出の撮影位置も同じ。PIE で、完成メッセージの下に水門の全体が映ることを確認した。
- 戻す順番：
  1. `F.realign_undo()`
  2. 水面の幅を戻す（`modify()` の後に `set_river_width_at_spline_input_key`、そして保存）
  3. `ground_all.json` と `town_fill_plan_all.json` を `*_before_watergate.json` に戻し、6チャンクを作り直す
  4. `W.undo()`（カメラの旧値：CameraOffset (−2508.4,−9609.8,5200)、rot (−24,75.37,0)、点検 (−21105.9,−3109.8,5200)）

## 0.96 直近の作業（2026-09-27 夜）: ミニゲーム報酬のポップアップ／被害中の建設禁止・修復費1／サイコロHUD／CPUの点検

- ミニゲーム報酬が見えなかった：報酬は入っていたが、盤面に戻るとゲームステートが作り直され、`UDoborokuScorePopupWidget` の基準値が報酬込みになっていた。
  - 盤面で最後に見た値を static に持ち越し、`GameMode.bWasRestoringGame` のときだけ基準にするようにした。
  - 「ミニゲーム○位」の行（通常の0.75倍の文字）を付け、4秒表示する。
  - 確認：PIE で `SaveStateForMinigame` → GI の `MinigameFinalOrder` と `bMinigameResultPending` を設定 → `open_level`。
- 被害中の建設禁止（ユーザー決定）：`UDoborokuGameLibrary::IsBlockedByDamage` を、GameState の Build/Upgrade/OptionInfo の5関数に `AND NOT` で挟んだ。メニューには「しゅうふくしてから」を出す。
  - 対応：ダム↔川の氾濫、堤防↔市街地の浸水、橋のグレードアップ・橋の耐震補強↔橋の損傷、建物の耐震補強↔建物の損傷、水門↔下水の逆流、擁壁↔土砂崩れ。
- 修復費を一律1（`DT_Damages.RepairCost`）。仕様書の改訂履歴・§7.1・§7.2・§9.1 に反映した。
- サイコロHUD：前の手番の得点ポップアップが残っている間（`UDoborokuScorePopupWidget::IsBusy`）は、次の手番の待機表示を出さない。
- CPU の点検：防災マスの模倣モデルは点検の例を学習しておらず、毎回「何もしない」を選んでいた。点検が合法なら必ず点検する（`ChoosePreventionAction`）。
- 回答：余りコインは `Min(コイン÷3（切り捨て）, 3)` ポイント。点検演出は `InspectionCount` の増加で出るので、CPU の点検でも出る。

## 0.97 直近の作業（2026-09-28 昼）: レースのスタート位置だけの差【53】、盤面の選び方の確認【54】

- 盤面側（/Game/Doboroku/）と C++ は変えていない。Diversion の操作はしていない。
- 関門A を一度動かしたが、差が小さくならなかったので、【45】の位置に戻した。いまのレベルは、この節の作業の前と同じ配置。

### 【53】スタート位置だけの差
#### やり方
- 4台とも同じ重機にする方法は、PIE の中だけで動く Python の毎フレームの処理（`Tools/Test/race_same_machine.py`）。
  - CPU のドラフトはいつもどおり行わせる。選ばれた番号 `BP_GS_Race.PickOfPlayer` を、毎フレーム 1（ホイールローダー）に書き換える。
  - 重機は `DraftActive` が false になった次のフレームに、`PickOfPlayer` から出てくる。そのため、最後の選択も書き換えが間に合う。
  - アセットには何も保存していない。
  - 重機の番号は PIE で調べた：0 ダンプ、1 ホイールローダー、2 ブルドーザー、3 ロードローラー。
- 走らせ方は、全員 CPU の道具 `Tools/Test/race_cpu_check.py`（泥×3、砂利×3、1回目からコースを指定）。
  - 各回とも、4台すべてがホイールローダーだったことを記録で確かめた。
  - 番号 0〜3 のスタートの y は、泥で 13100 / 13700 / 14300 / 14900（0 が左）。
- まとめる道具は `Tools/Test/race_lane_summary.py`。数える決まりは【51】と同じで、x 11400 以上に届いた車だけをゴールとし、時間はレースの時計が動き出してからの秒。
- 記録: `Saved/race_course/cpu_check_r53_{mud,gravel}_{before,after}.json`

#### (a) 今の配置（【45】の後）
| コース | 0（左） | 1 | 2 | 3（右） | 最速と最遅の差 |
|---|---|---|---|---|---|
| 泥 | 11.68 秒・0台 | 12.95 秒・0台 | 9.74 秒・0台 | 9.16 秒（2台）・1台 | 3.79 秒 |
| 砂利 | 17.08 秒・0台 | 13.39 秒・0台 | 12.94 秒・0台 | 12.76 秒・0台 | 4.31 秒 |

- ゴールできなかった1台（泥、1回目、3番、x 7765）は、止まっても岩に当たってもいない。3台目がゴールした後の猶予時間で打ち切られた4位の車。そのため、その位置の平均は、速かった2台だけの平均になっている。
- 1回ごとの時間（泥）：[12.56, 9.02, 10.54, 打ち切り]、[11.90, 14.25, 9.53, 8.63]、[10.58, 15.58, 9.15, 9.68]
- 1回ごとの時間（砂利）：[18.59, 10.27, 19.19, 10.97]、[15.19, 17.28, 9.60, 10.27]、[17.45, 12.61, 10.02, 17.05]
- 同じ重機でも、1台ごとのゴール時間の標準偏差は、泥 2.28 秒、砂利 3.76 秒ある。3回の平均だけで ±1.3〜2.2 秒ほどぶれるので、1 秒の差はこの回数では見分けられない。

#### (b) 動かしたものと、その結果
- 泥・砂利とも差が 1 秒を超えたので、【45】と同じ決まりで関門A を動かした。
  - 動かしたもの: 岩 `Obstacle_*_00/01/02` と、関門B へのヒント `AvoidHint_*_2/_5`。道具は `Tools/Race/gateA_shift.apply`。
  - どちらのコースも左側が遅かったので、関門A を道なりに **−150**（上流、【45】の前から数えて +150）動かした。右の道のりを少し長くする向き。
- 動かした後の同じ走行

| コース | 0（左） | 1 | 2 | 3（右） | 最速と最遅の差 |
|---|---|---|---|---|---|
| 泥 | 9.28 秒・0台 | 13.04 秒（2台）・1台 | 13.00 秒・0台 | 10.12 秒・0台 | 3.77 秒 |
| 砂利 | 12.17 秒・0台 | 17.06 秒・0台 | 9.50 秒（2台）・1台 | 12.23 秒・0台 | 7.56 秒 |

- どちらも差は小さくならなかった（泥は同じくらい、砂利は大きくなった）。遅いレーンも、回ごとに入れ替わった。
  - 1回ごとの時間（泥）：[9.22, 10.26, 11.43, 12.13]、[9.60, 打ち切り, 13.04, 8.60]、[9.02, 15.83, 14.54, 9.64]
  - 1回ごとの時間（砂利）：[9.17, 21.06, 10.06, 17.39]、[13.46, 17.13, 8.94, 9.87]、[13.87, 12.99, 打ち切り, 9.43]
- いちばん短い道の差も悪くなった。そのため、**関門A は【45】の位置に戻した**（決めたこと）。
  - 戻した後の位置を書き出し、【53】の前の書き出し（`s_obstacles_before53.json`）と比べて、差は最大 0.03。
  - `gateA_before53.json` は、この節の前の位置（戻した先）。

#### (c) いちばん短い道の長さ（`Tools/Race/s_shortest.py`、スタート −900 / −300 / +300 / +900）
| 配置 | 泥 | 砂利 |
|---|---|---|
| 動かす前（今の配置、【45】の +300） | 14640 / 14520 / 14520 / 14640（差 0.83%） | 14640 / 14520 / 14520 / 14640（差 0.83%）※ |
| 動かした後（−150） | 14640 / 14520 / 14640 / 14760（差 1.65%） | 14640 / 14520 / 14640 / 14760（差 1.65%） |
| 戻した後 | 動かす前と同じ | 動かす前と同じ |

- 泥の「動かす前」と、両方の「動かした後」は、今日計算し直した。
- ※砂利の「動かす前」は、今日は計算し直していない（昨夜の【45】の値。配置は昨夜のまま）。
- 動かした後の値は、動かさずに計算した予測（`Tools/Race/gateA_what_if.py`）とも一致した。

### 【54】盤面の選び方
- 【52】で `PickMinigameLevel` を30回呼んだ順番が、ログ（`PickMinigameLevel -> …`、`Saved/Logs/doboroku_dev.log`）に残っていた。
  - 橋→レース→橋→レース→橋→下水→橋→レース→下水→レース→橋→下水→橋→下水→レース→下水→レース→橋→レース→橋→下水→レース→橋→下水→レース→橋→レース→下水→橋→レース
  - **同じものが2回続いたことは一度もない**（29回の切り替えすべてで違うもの）。
  - 回数は、橋 11・レース 11・下水 8。
- 直前のミニゲームを覚えている場所: `DoborokuGameLibrary.cpp` の `PickMinigameLevel()` の中の `static FName Last`（関数の中の static 変数）。
  - 選ぶたびに、選んだものを入れる。
  - ゲームの保存（GameInstance のセーブ）には入っていないので、エディタやゲームを起動し直すと空に戻る。
  - 同じ起動の間は、PIE を止めても、新しいゲームを始めても残る。
  - 「直前に遊んだもの」ではなく「直前に選ばれたもの」を覚えている。今日の30回のテストの呼び出しも、この値を変えている（いまは最後の「レース」が入っている）。

### 変えたアセットとファイル
- `/Game/Maps/Lvl_RaceTest`：関門A を −150 動かして保存し、そのあと元の位置に戻して保存した（結果は変わっていない）。
- ツール（新規）: `Tools/Test/race_same_machine.py`、`Tools/Test/race_lane_summary.py`、`Tools/Race/gateA_what_if.py`
- 記録: `Saved/race_course/cpu_check_r53_*.json`、`gateA_before53.json`、`s_obstacles_before53.json`、`whatif_*.txt`、`short_after53_*.txt`
- `CLAUDE.md`（注意書き2つ）

### 決めたこと
1. 4台を同じ重機にするのは、PIE の中で `PickOfPlayer` を書き換えるテスト用の方法にした（ゲームのアセットは変えない）。
2. 打ち切られた車は「ゴールできなかった」に数え、平均からは外した（【51】と同じ）。
3. 動かす向きは、両コースとも左が遅かったので、右の道のりを長くする向き（−150）にした。量は【45】の半分。
4. 動かしても差が小さくならず、最短の道の差も悪くなったので、【45】の位置に戻した。

### 未確認
1. 3回ずつでは、平均のぶれ（±1.3〜2.2 秒）が 1 秒より大きい。本当にスタート位置による差があるかは、もっと多く走らせないと分からない。
2. 遅くなる原因。岩への接触と3秒以上の停止は、全員 0 回だった。重機どうしのぶつかり合い、またはスタート直後のヒント（`LaneScale`）での寄り方が怪しいが、記録していない。
3. 砂利の「動かす前」のいちばん短い道は、今日は計算し直していない（昨夜の値）。
4. ホイールローダー以外の重機での、スタート位置の差。
5. 【54】実際の盤面プレイで、ミニゲームマスに続けて止まったときの選ばれ方（ログの30回は関数を直接呼んだもの）。

## 0.96 直近の作業（2026-09-28 朝）: 橋の点検【41】【49】、入力の割り当て【50】、レース【51】、盤面への接続の確認【52】

- 盤面側（/Game/Doboroku/）と C++ は変えていない。Diversion の操作はしていない。
- PIE は【49】で4回走らせた（直す前の再現2回、(d) の確認2回）。

### 【41】写実的な橋の絵に入れ替えた
- `SourceArt/BridgeInspection/Ref_BridgeSide_Real.png`（1900×828、本物の透過あり）を `/Game/MiniGames/BridgeInspection/Textures/T_BI_RefBridgeSide_Real` に取り込んだ。
  - テクスチャの設定は前の絵 `T_BI_RefBridgeSide` と同じにした（TC_DEFAULT・sRGB・UI グループ・ミップなし・常に読み込み）。
- 2D の絵の板は `MI_BI_RefImage` を使っている。その `BaseTex` 引数だけを新しい絵に替えた。板の大きさ・位置、親マテリアル `M_BI_RefImage` は変えていない。
- 前の絵 `T_BI_RefBridgeSide` は消していない（親マテリアルの既定値として残っている）。元に戻すときは `MI_BI_RefImage.BaseTex` を前の絵に戻す。
- 2枚の絵の不透明な部分（アルファ > 128）の重なりは IoU 0.928、外接矩形はほぼ同じ（前 14,183〜1887,643、新 9,183〜1891,643）。
- 【49】の PIE の画面で、新しい絵が映っていることを確かめた。

### 【49】画面の形が違うと丸印が変状からずれる
- **(a) 座標の出どころ**
  - 変状の画面での位置（3D）：GameState の `DefPos`（設計座標 1920×1080 の px）から、`PxToCm`・`CamZ` でワールド位置に直して置く。カメラは正投影で、縦横比 16:9 に固定（`constrain_aspect_ratio`）。そのため 16:9 でない画面では、絵が画面に収まるように縮められ、左右（または上下）に黒い帯が付く。
  - 丸印（虫めがねの輪 `MagRing_*`、見つけた印 `Mark_*`）：HUD（`WBP_BridgeInspectHUD`）の中で、同じ設計座標の `MagPos`・`DefPos` をそのまま使う。HUD は画面全体に広がった CanvasPanel で、左上が基準。大きさは DPI の倍率（画面の短い辺 ÷ 1080）だけで変わり、黒い帯のことは知らない。
  - 当たりの判定：GameState の `HitDefect` が、設計座標で `MagPos` と `DefPos` の距離を測り、`HitRadius`（60）以内なら当たり。
  - 1914×994 の窓での実測：
    - 絵は x 74.0〜1841.0、y 0〜994（1 設計 px ＝ 0.9204 px）。
    - HUD は x 0 から始まる（DPI の倍率 0.9202）。
    - そのため、丸印は変状から **73.4 px（設計座標で約 80 px）左**にずれていた。夜の報告の「約 70px」はこれ。
    - 縦は、短い辺が同じ 994 なので、ずれない。
- **(b) 当たりの判定もずれていた**（直す前の PIE、1914×994、CPU は `CPUThink`=999 で止めた）
  - 画面の上で輪の真ん中を変状4の真ん中に合わせた（`capture-game-20260928-094027.png`）。設計座標では変状から 80.5 離れていて、**空振り**になり、止まる時間が付いた。
  - 逆に、輪を `DefPos` に置く（画面では変状より 74 px 左）と**当たった**（`-094056.png`）。
  - 判定そのものは輪（HUD）と同じ座標なので、輪とは合っている。ずれているのは、3D の変状だけ。
- **(c) 直したこと**（`Tools/BridgeInspection/hud_fit.py`）
  - HUD の木を「Root（全画面）→ `FitBox`（ScaleBox、ScaleToFit、全画面に広げる）→ `DesignBox`（SizeBox 1920×1080）→ `Design`（CanvasPanel）」にした。
  - 48個の部品は元の配置（位置・大きさ・Z）のまま `Design` の下に移した。前の配置の控えは `Saved/BridgeInspection/hud_slots_before49.json`。
  - これで HUD はカメラの絵と同じく、1920×1080 のまま画面に合わせて縮み、真ん中に置かれる。GameState・当たりの判定・HUD のグラフは変えていない。
  - コンパイル `BS_UP_TO_DATE`、保存済み。
  - `hud_build.tree()` をまた使うときは、そのあとに `hud_fit.apply()` を実行する（docstring に書いた）。
- **(d) 確認**（直した後の PIE 2回。CPU は止め、虫めがね0を変状の `DefPos` に置いてスペース）
  - 16:9：1280×720 を指定し、1280×722 になった。
    - 3D の変状の位置と、HUD の配置計算による位置の差は最大 0.50 px（20か所）。
    - 変状4・3 で当たった（得点 0→6→12）。
    - `capture-game-20260928-094229.png`：輪が変状3の真ん中、見つけた印が変状4の真ん中に重なる。
  - 16:9 でない窓：1920×1080 を指定し、1914×994 になった（夜と同じ）。
    - 差は最大 0.55 px。
    - 変状0・1 で当たった（得点 0→6→12）。
    - `capture-game-20260928-094320.png`：HUD も黒い帯の内側に入り、輪と印が変状に重なる。
  - HUD の位置は、Python から部品の位置（cached geometry）を読めなかった（大きさ 0 が返る）。そのため、配置の計算とスクリーンショットで確かめた。

### 【50】IMC の実行時の割り当て
- **(a)** 対象の IMC は4つ。
  - `IMC_Vehicle`（レース走行）
  - `IMC_Draft`（`BP_RacePC`：レースの説明・重機選択・結果から盤面へ戻る決定）
  - `IMC_Cleaner`（下水道管）
  - `IMC_BridgeInspect`（参考）
- 実行時に読まれる割り当て（`DefaultKeyMappings`）に入っていなかったキーは、次のとおり。

  | IMC | アクション | 入っていなかったキー |
  |---|---|---|
  | IMC_Vehicle | — | なし（古い 7件＝実行時 7件） |
  | IMC_Draft | IA_Confirm | Enter |
  | IMC_Draft | IA_NavLeft | ← |
  | IMC_Draft | IA_NavRight | → |
  | IMC_Cleaner | IA_Move_Forward | ↑、↓ |
  | IMC_Cleaner | IA_Move_Right | →、← |
  | IMC_Cleaner | IA_Clean | Enter |
  | IMC_BridgeInspect | — | なし（【35】で直し済み） |

  - `IMC_Draft` の実行時の割り当てには、古い配列に無い A・D（左右）が入っていた。これはそのまま残した。
- **(b) 直したこと**（`Tools/Input/imc_live_fix.py`）
  - 上の8件を実行時の割り当ての末尾に足した。今ある割り当ては変えていない。
  - 向きの修飾
    - `IA_Move_Forward`（1軸）: W・↑・スティック上下は修飾なし、S・↓は Negate。
    - `IA_Move_Right`（1軸）: D・→・スティック左右は修飾なし、A・←は Negate。
    - Draft の左右と決定は bool なので修飾なし。
- **(c)** 読み戻した数（古い配列 / 実行時）: Vehicle 7/7、Draft 9/11、Cleaner 13/13、BridgeInspect 11/11。どれも、古い配列にだけあるキーは 0件。
  - 走らせての確認はしていない。
  - 元に戻すときは、足した8件を実行時の配列から消す。

### 【51】レースの確認
- **(a)** カウントダウン中にスタート位置を入れ替える処理は、`Tools/Test/race_start_rec.py` の `arm_swap` だけ。
  - エディタの Python から、PIE の間だけ毎フレームの呼び出しとして登録する作りで、アセット・レベル・C++ には入っていない。
  - 起動時の Python（Tools・Content/Python）にも読み込まれていない。
  - エディタを再起動したので、登録も残っていない。
  - 本番には残っていないので、消したものは無い（テスト用の道具として残した）。
- **(b)** 【45】の後の走行（`cpu_check_r45_A/B/C`）。ゴール＝x 11400 以上に届いた車、時間はレースの時計が動き出してからの秒。
  - r45_C の1レース目は、`arm_swap` でブルドーザー（0番）とホイールローダー（3番）の位置を入れ替えた。そのため、この2台は入れ替えた後の位置で数えた。

  | コース | 位置 | 走った台数 | 平均ゴール時間（秒） | ゴールできなかった台数 |
  |---|---|---|---|---|
  | 泥 | 0（左） | 6 | 14.14 | 0 |
  | 泥 | 1 | 6 | 16.09（5台） | 1 |
  | 泥 | 2 | 6 | 13.37 | 0 |
  | 泥 | 3（右） | 6 | 11.02 | 0 |
  | 砂利 | 0（左） | 3 | 14.28 | 0 |
  | 砂利 | 1 | 3 | 12.14 | 0 |
  | 砂利 | 2 | 3 | 13.05 | 0 |
  | 砂利 | 3（右） | 3 | 11.18 | 0 |

  - ゴールできなかった1台は、r45_C の3レース目、1番のブルドーザー（x 9278）。

### 【52】盤面につなぐ変更がエディタに入っているか
- `Binaries/Win64/UnrealEditor-doboroku_dev.dll` は 09:08 にビルドされ、エディタは 09:19 に起動してこれを読み込んだ（`doboroku_dev.log`）。
- DLL の中に `/Game/MiniGames/BridgeInspection/Maps/Lvl_BridgeInspection` の文字列が入っている（`Lvl_BridgeInspection` は2か所：PickMinigameLevel のパスと、AudioDirector の比較）。
- ソースは控え（`SourceArt/BridgeInspection/Backup_Cpp/`）と比べて、変えた2か所だけが違う。
- エディタで `DoborokuGameLibrary.pick_minigame_level()` を30回呼んだ結果は、橋の点検 11・レース 11・下水道管 8。前は2つしか出なかった。
- AudioDirector は、コードと DLL の文字列で確かめた。音は鳴らしていない。

### 変えたアセットとファイル
- `/Game/MiniGames/BridgeInspection/Textures/T_BI_RefBridgeSide_Real`（新規）、`Materials/MI_BI_RefImage`（BaseTex）
- `/Game/MiniGames/BridgeInspection/UI/WBP_BridgeInspectHUD`（木の形。控え `Saved/BridgeInspection/hud_slots_before49.json`）
- `/Game/Input/IMC_Draft`、`/Game/MiniGames/PipeCleaner/Input/IMC_Cleaner`（実行時の割り当てに足した）
- ツール
  - 新規: `Tools/Input/imc_live_fix.py`、`Tools/BridgeInspection/hud_fit.py`、`bi_align_check.py`
  - 変更: `hud_build.py`（docstring のみ）
- `CLAUDE.md`（注意書き2つ）

### 決めたこと
1. 【41】板の絵は、マテリアルインスタンスの `BaseTex` だけを替えた（親マテリアルの既定値は前の絵のまま）。
2. 【49】直し方は、HUD を 1920×1080 の箱に入れて、絵と同じく画面に合わせて縮めるやり方にした。GameState の座標系（設計 px）と当たりの判定は変えていない。16:9 でない画面では、HUD（プレイヤー札など）も黒い帯の内側に入る。
3. 【49】直す前の再現に、PIE を2回使った（1回目は CPU が先に全部見つけたので、2回目は CPU の考える時間を 999 にした）。(d) の2回とも、CPU は同じ方法で止めた（PIE の中だけ）。
4. 【49】(d) の 16:9 でない窓は、夜にずれが出たのと同じ 1914×994 にした。
5. 【49】スクリーンショットは1回につき1枚にするため、1つ目の変状を見つけてから輪を2つ目に動かして撮った（印と輪の両方が写るように）。
6. 【50】古い配列の `Mappings` は消さずに残した。`IMC_Draft` の A・D は、古い配列に無いが残した。
7. 【51】(a) のテスト用の道具 `race_start_rec.py` は消さずに残した。

### 未確認
1. 【41】新しい絵と、変状の絵の色合わせ（【36】は前の絵で合わせた）。
2. 【41】見た目「基本形」「Rodin の模型」への影響は見ていない（変えていないはず）。
3. 【49】16:9 より縦長の窓（4:3・16:10。上下に帯が付く側）は走らせていない（同じ ScaleBox の仕組み）。
4. 【49】HUD の部品の画面位置は、配置の計算とスクリーンショットで確かめた。部品から直接は読めていない。
5. 【49】説明・カウントダウン・結果の画面（変えていない）の、16:9 でない画面での見え方。
6. 【49】人間 2〜4人のときの2P〜4P の輪（同じ HUD の部品だが、走らせていない）。
7. 【50】キーを実際に押しての確認（指示どおり走らせていない）。下水道管の ←→ でロボットが回る向きは、A・D と同じ向きになるように合わせただけ。
8. 【50】`IMC_Vehicle` には、どちらの配列にも矢印キーが無い（今回は足していない）。
9. 【51】r45_C の1レース目の入れ替えは、`arm_swap` に渡した計画（ブルドーザーを3番へ）とスクリプトの作りから判断した。そのレースのスタート位置の記録ファイルは無い。
10. 【52】盤面から実際に橋の点検が選ばれることと、その BGM・開始音・得点音（指示どおり確かめていない）。

## 0.95 直近の作業（2026-09-28 夜・無人）: 橋の点検【35】【36】【37】【39】【40】【43】、レース【33】【45】【46】、下水道管【48】【34】、盤面への接続【47】、【44】

- 盤面側（/Game/Doboroku/）は変えていない。
- C++ は第5部の2ファイルだけ変えた（残した。まだ動いているエディタには入っていない）。
- Diversion の操作はしていない。エディタは閉じていない。
- 止めた作業: 【41】（`Ref_BridgeSide_Real.png` が見つからない）。

### 第1部 橋の点検

#### 【35】パッドの A・スペースが効かない（最優先）
- **原因（PIE の中で確かめた）**: `IMC_BridgeInspect` のキーの割り当てが、古い配列 `Mappings` にしか入っていなかった。UE 5.8 が実行時に読む `DefaultKeyMappings.Mappings` は 0 件だった。
  - 証拠: PIE 中に `EnhancedInputLocalPlayerSubsystem.query_keys_mapped_to_action(IA_BI_Inspect)` が空。`inject_key` のスペースを2回、`simulate_user_key(0, SpaceBar)` を1回送っても、説明画面は閉じなかった。
  - エンジンのソース `InputMappingContext.cpp` の `PostLoad`: `Mappings` から `DefaultKeyMappings` への移し替えは、古いバージョンで保存されたアセットを読むときだけ行われる。5.8 で作ったこの IMC では、`Mappings` は無視される。レース・パイプの IMC は古いバージョンで作られたので、両方の配列に値が入っている。
- **盤面の C++ が決定キーを取っていないか（調べた結果、取っていない）**
  - `UDoborokuPauseMenu`（PreGame の入力プロセッサー）: `CanOpen` がレベル名 `Doboroku_Main` のときだけ真。ほかのキーを取るのは、メニューが開いているときだけ。
  - `UDoborokuPadMenuWidget`: PadNav が埋め込まれた画面だけにある。`WBP_BridgeInspectIntro` の部品は Root/Img/Img/Pnl_Dim/Txt/Txt/Btn_Start/Txt/Txt/Txt で、PadNav は無い。
  - サイコロ・マス・クイズ・建設メニューの入力プロセッサーは、盤面の画面の部品。このレベルには作られない。
  - PC の `AddMappingContext` の IMC ピンには、正しく `IMC_BridgeInspect` が入っていた（`get_node_infos` で確認）。
  - フォーカス: PIE 中のユーザー0のフォーカスはビューポートだった。
- **ついでに見つけたこと（コードを読んで確認）**
  - 移動（`IA_BI_Move`）のキーに、修飾が1つも無かった。
    - このままだと、WASD と矢印はどれも右に動く（1次元のキーの値が X=+1 になる）。スティックの上下は逆になる。
    - 直したあとも、走らせて向きを確かめてはいない（未確認）。
- **直したこと（C++ は変えていない）**
  - `IMC_BridgeInspect.DefaultKeyMappings` に11件を入れた。
    - A と Left: `InputModifierNegate`
    - S と Down: `InputModifierSwizzleAxis`（YXZ）
    - W と Up: Swizzle と Negate
    - `Gamepad_Left2D`: Y だけ Negate（画面の y は下向き）
    - D と Right、決定の2キーは、修飾なし
  - `BP_BridgeInspectionPC`: プレイヤー番号の決定と `AddMappingContext` を BeginPlay から Tick に移した。
    - Tick で、`bInputReady` が false かつ `GetPlayerControllerID >= 0` のときに1回だけ行う。
    - 続けて `SetInputMode_GameOnly` を呼ぶ（【43】と共通）。
  - `WBP_BridgeInspectIntro.Btn_Start`: `is_focusable` を false にした。マウスでクリックしてもフォーカスを取らないので、画面を閉じたあとにキーが迷子にならない。
- **確認（1回の PIE の中）**
  - スペース: 説明画面が閉じた（`IntroWidget` が None、`bIntroActive` が false）。このときの配置の引き直しは12回。
  - もう一度説明画面を出して（`bIntroActive=true`、`bSetupComplete=false`）、A: 閉じた。引き直しは5回。
  - ゲーム中:
    - A で当たり（腐食、1P +6点）
    - A で空振り（1P に3秒のスタン）
    - スペースで当たり（腐食 +6点）
    - スペースで空振り（スタン）
  - キーは `InputService.inject_key`（ユーザー0）で送った。

#### 【43】人間2〜4人のとき、どのパッドがどの虫めがねを動かすか（コードで確認し、直した）
- `BP_GM_BridgeInspection.EnsureLocalPlayer` は、`GetPlayerController(i)` が無い番号 i に `CreatePlayer(ControllerId=i)` を作る（パイプと同じ作り）。そのため、パッド i は PC i につながる。
- `UpdatePlayers` は、番号が `HumanPlayerCount` より小さいものを人間として扱い、`MagInput[i]` で虫めがね i を動かす。
- **不具合（エンジンのソースで確認）**: 途中で作られた PC（2P〜4P）は、ローカルプレイヤーが付く前に BeginPlay が走る。
  - `LevelActor.cpp` の `UWorld::SpawnPlayActor` では、`GameMode->Login` の中で `FinishSpawning`（BeginPlay）が済んでから、`SetPlayer` が呼ばれる。
  - そのため前の作りでは、2P〜4P の PlayerIndex が −1 になり、`GetSubsystemFromPC` が None で IMC も付かなかった。人間が2人以上だと、2P 以降は動かなかったはず。
  - パイプの PC は、Tick で ID が 0 以上になるのを待っている。こちらも同じ作りに直した（上の `bInputReady`）。
- キーボードはユーザー0（1P）だけ。
- 人間2人以上では走らせていない（未確認）。

#### 【39】`BI_BridgeLook.Look` = 2Dの絵（保存済み）

#### 【41】実写の橋の絵（止めた）
- `Ref_BridgeSide_Real.png` が見つからなかった。探した場所は SourceArt 全体、Downloads、Desktop。
- 2D の板は、今の `T_BI_RefBridgeSide`（イラストの絵）のまま。

#### 【40】カメラ
- `BI_Camera`: ortho 6624 → **5095.38**（÷1.3、2.654cm/px）、位置 Z 759 → **801.5**。
  - 高欄の上（Z 1550）は y≈258、地面（Z 0）は y≈842。
- GS: `PxToCm` 3.45 → **2.653846**、`CamZ` 759 → **801.5**。
- 候補は `build_level.candidates()` で作り直した（100px の間隔は変えていない）。
  - 画面の外にはみ出す候補と、中心が虫めがねの届かない所（y 150〜950 の外）の候補は外した。
  - はみ出しの判定は、絵の**見えている部分**で行った。絵は幅の94%・高さの64%しか使っていないため。
  - 候補の数: 104（コンクリート70・鋼34）→ **178（コンクリート92・鋼86）**。
    - 外したのは80か所: 橋台50、胸壁20、桁の画面の外の端12、支承（橋台）2、など。
    - 残った部材: 鋼桁80、左右の PC 桁 各30、左右の橋脚 各16、支承（橋脚）各2、支承（橋台）各1。
  - 配置の引き直し:
    - 計算上、1回で決まる割合は約13%（平均約8回）。100回で決まらない確率は約 1e-6。
    - PIE では12回と5回だった。

#### 【36】変状の絵
- 取り込み: `/Game/MiniGames/BridgeInspection/Textures/T_Defect_RebarExposure / Spalling / Corrosion / Efflorescence`。
  - 圧縮 Default、sRGB、ミップはテクスチャグループから作る、グループは World。
- `M_BI_DefectTex`（Unlit、半透明、両面）: 色＝RGB、不透明度＝A。
  - `MI_BI_Defect_0..3` の親をこれに付け替えた（0 鉄筋露出、1 剥離、2 腐食、3 遊離石灰）。GS の `DefectMIs` はそのまま。
- 大きさ:
  - 候補ごとの `CandSize` を、コンクリート・鋼桁 100px、支承 58px にした。
  - 遊離石灰は、GS の新しい変数 `TypeSizeDiv`（100,100,100,90.909）で 1.1 倍（110px）にした。
  - `PlaceDefects` の割り算の B ピンにつないだ。
- 回転・反転は無し。エディタで試しに撮った画像 `Saved/BridgeInspection/editor_defect_test.png` で、遊離石灰が下に垂れる向きを確かめた。
- **2D の絵の後ろに変状が隠れる不具合を直した**
  - 原因: 半透明どうしの前後は、カメラから部品の中心までの距離で決まる。そのため、左右の変状が板より奥と判定されていた。
  - 直し方: `BI_Defect00〜19` の `translucency_sort_priority` を 10 にした（レベルに保存）。PIE で、全部見えるようになったことを確かめた。
- **白っぽさの原因と直し方**
  - 原因1: ポストプロセスのフィルム調のトーンカーブ（`tone_curve_amount` 1）が、明るい色の彩度を落としていた。
  - 原因2: 平らな色のマテリアルに、sRGB の数字をそのまま線形の値として入れていた（0.62 → 画面で約 206 になる）。
  - 証拠（PIE の同じ場面）: 空（目標 170,210,240）は、トーンカーブ有りで 165,191,205、無しで 152,189,215。
  - 直したこと:
    - `BI_PostProcess`: `tone_curve_amount` 0、`blue_correction` 0、`expand_gamut` 0、`auto_exposure_bias` 0 → **0.33**（バイアスが無いと画面が約0.9倍に暗かった）。
    - 平らな色の MI（Sky・Ground・River・Grass・Concrete…）を、見本 `mock_defects_game.png` と仕様の色の線形の値にした（`build_level.COLORS_SRGB`）。
- 色の比べ（2D の絵、PIE の画面、バイアス 0.33）。
  - 実写の絵 `Ref_BridgeSide_Real.png` が無いので、代わりに画面に出している `Ref_BridgeSide.png` の同じ場所と比べた。

  | 場所 | 画面 | 元の絵 |
  |---|---|---|
  | コンクリート（床版の側面） | 188,188,188 | 190,189,188 |
  | コンクリート（左の橋脚） | 138,136,136 | 138,136,135 |
  | 鋼桁 | 154,166,175 | 150,167,180 |
  | 空（目標 170,210,240） | 165,205,233 | — |

  - 仕様の目安（コンクリート 184,181,177、塗装 151,169,181）と比べると、コンクリートは今のイラストの絵のほうが無彩色で少し明るい。

#### 【37】CPU の考える時間
- 1.2〜2.5秒 → **3.0〜5.0秒**。`PlaceDefects`（最初の値）と `CPUStep`（1回ごと）の `RandomFloatInRange`。

#### 走らせた確認（1回の PIE）
- 浮いた窓で起動。1920×1080 を指定したが、画面に収まらず 1914×994 になった。
- 20か所が全部見つかるまで: ゲーム開始から **35.98秒**。
  - 1P（テストで入れた当たり）が2か所、CPU が18か所。
  - 残り時間の表示は 20.1 秒だった（1回目に閉じたときから時間が減っていたため）。
- スクリーンショット（`Saved/VibeUE/Captures/`）
  - 4種類すべてと HUD: `capture-game-20260928-013547.png`（時間を止め、結果画面を一時的に隠して撮影。並べ替えの直しを入れた状態）
  - 白っぽさの比べ: トーンカーブ有り `-013628.png`、最終 `-013655.png`
  - 結果画面: `-013504.png`
- 気づいたこと（直していない）: 画面が 16:9 でないと、3D が左右に黒帯付きで縮む。一方で UMG（丸印・虫めがね）は画面の幅いっぱいに出る。1914×994 では、両者が横に約70px ずれた。

### 第2部 【33】泥で CPU がスタートの少し先で止まる

#### (a) 原因
- CPU の運転（`BP_VehicleBase` の Tick）の仕組み:
  - ハンドル = clamp((目標Y − Y)×`SteerGain` 0.002 − (向き − 道の向き)×`YawDamp` 0.045)。目標Y = 道の中心 + `TargetOffset`。
  - アクセル = `CpuThrottle`。いちばん後ろの車からの距離で 1.0〜0.88 倍に落とす追い付き調整（キャッチアップ）で、0.88 より下がらない。**アクセルがゼロになる経路は無い**（全員が止まる原因ではない）。
  - `BP_AvoidHint` は、箱に車が入ると、`SetTargetOffset(SafeOffset)` で目標を置き換える。
- レベルを調べた結果:
  - 泥（砂利も同じ）のスタート直後、x 600〜2600 に、道幅いっぱいのヒントが2つ重なっている（`AvoidHint_Mud_4`・`_1`、どちらも SafeOffset −1500）。
  - これは関門A（大きな岩3個が +Y の壁から斜めに並ぶ）の −Y 側のすき間へ車を寄せるためのもの。
  - **4台全員に同じ目標（−1500）を与えている**ので、スタートで横に並んだ4台が、同じ1本の線へ向かって一斉に横切る。右側のレーンの車ほど長く横切る。
- 実際の記録（`Tools/Test/race_start_rec.py` で毎フレーム記録、`Saved/race_course/start_diag_1.json`）:
  - 動き出して 0.3 秒で、全員の目標が −1500 になった。ハンドルを最大（−1.0）まで切り、向きは最大 −67° になった。
  - ブルドーザー（0番、いちばん左のレーン）:
    - t=1.907秒: 右のレーンから横切ってきたホイールローダーに追突し、速さが 1290 から 273 に落ちた（x 差 408、y 差 256 で箱が重なる）。
    - t=2.79秒: 斜めに入ってきたダンプに当たり、879 から 135 に落ちた。
  - ロードローラーも、t=1.22秒で 860 から 103 に落ちた。
- 過去の「全員が止まった」2レース（old_3、new_4）:
  - 2回とも並びは 0番＝ブルドーザー（加速がいちばん弱い 1050）、3番＝ロードローラー。
  - 止まった位置もほぼ同じ（x 800〜1413、y 12829〜14200。目標の線 y 12500 へ向かって横に並んだ位置）。
  - **推測**: 同じ線へ向かって斜めに押し合った4台が、互いに前をふさいだまま抜け出せなくなった。全員が止まる瞬間そのものは再現していない（修正前の3レースでは起きなかった）。
- 起きなかったこと: 天井のアーチは当たり判定が高さ 800 から上。重機の当たり判定の箱は 0〜320 なので当たらない。

#### (b) ブルドーザーが泥でいちばん遅かった（17.18 秒）理由
- 同じ原因と考える。
  - 泥の倍率はいちばん高い（1.0）が、加速はいちばん弱い（1050。ほかは 1275〜1950）。
  - 最初のドラフトでは、泥で最初に選ばれて、目標の線にいちばん近い 0番（左）のレーンに入ることが多い。
  - そのため、右から横切ってくる速い車に何度も前をふさがれ、そのたびに加速し直しになる（上の t=1.907・2.79 の記録）。
- 過去のログの 0番以外でも、泥のブルドーザーは 14.8〜21.7 秒と遅い。

#### (c) 直したこと
- `BP_AvoidHint` に `LaneScale`（float、インスタンスで編集可、既定 0）を足した。
  - 目標 = `SafeOffset` + `LaneScale` × その車の今の `TargetOffset`。**既定の 0 なら前と同じ動き。**
- `BP_AvoidHint` が、車の**ルートの当たり判定の箱**が入ったときだけ反応するようにした（`OtherComp == GetRootComponent(車)` の Branch）。
  - 重なりのイベントは車の部品（箱・車体・車輪など 7〜10 個）ごとに起きる。そのため、`LaneScale` があると何回も重ねがけされ、目標が −3150（壁の外）まで行ってしまった。
    - この状態の1回目の試し（`fix33_1`）では、6台が壁に向かって止まった。
  - 前の作り（固定の値）は、何回かかっても同じ値だったので問題が出なかった。
  - ほかのヒントは、反応が「いちばん前の部品が入ったとき」から「箱が入ったとき」に変わる。差は最大 27。
- レベル（`Lvl_RaceTest`、保存済み。変える前の値は `Saved/race_course/hints_backup_20260928.json`）:
  - `AvoidHint_Mud_4` / `AvoidHint_Gravel_4`: SafeOffset −1500 → **−1575**、LaneScale **0.5**。
    - 4台の目標は −2025 / −1725 / −1425 / −1125 になる（並び順のまま、横切りなし）。
    - 関門Aの通れる幅（壁 −2400 から岩 `Obstacle_Mud_02` の角 −752 まで、1648）に収まる。壁まで 225、岩まで 223 の余裕。
  - `AvoidHint_Mud_1` / `AvoidHint_Gravel_1`: SafeOffset 0、LaneScale 1.0（今の目標をそのまま返す、何もしないヒント）。消していない。
- 制限時間（泥 22.3）は変えていない。

#### (c) 確認（全員 CPU、泥3レース、`cpu_check_fix33_2.json`）
- 3レースとも、1.5 秒の時点の目標は −2025 / −1725 / −1425 / −1125。
- **スタート付近で止まった・全員止まった: 0回**（3秒以上止まったのは、関門Bの1台だけ）。

  | レース | 0 | 1 | 2 | 3 |
  |---|---|---|---|---|
  | 1 | ブルドーザー ゴールできず（x 10773） | ロードローラー 9.72 | ダンプ 15.31 | ホイールローダー 12.18 |
  | 2 | ブルドーザー 18.83 | ロードローラー ゴールできず（関門Bの岩 `Obstacle_Mud_05` に当たり 10.2 秒止まる、x 7565） | ホイールローダー 9.57 | ダンプ 10.67 |
  | 3 | ダンプ 14.46 | ロードローラー ゴールできず（x 10150） | ホイールローダー 8.90 | ブルドーザー 11.17 |

- 直す前の同じ試し（`cpu_check_diag_1.json`、3レース）:
  - ゴールできず 2台（ブルドーザー x 8512、ロードローラー x 8008・`Obstacle_Mud_02` に接触）。
  - 時間ぎりぎり 2台（21.66、22.22）。
- 残ったゴールできない車は、関門B（`Obstacle_Mud_03〜05` の手前で全員に +800 → +1500 を与えるヒント）と、制限時間の厳しさによるもの。関門B側のヒントは変えていない。

### 第3部

#### 【45】泥・砂利で右側のスタートが不利
- **(a) スタートの番号と画面の右左**
  - 車の `PlayerIndex` 0〜3 が、スタートの横位置 −900 / −300 / +300 / +900（コースの中心から）に並ぶ。
    - 泥の記録: 0番 y 13100、1番 13700、2番 14300、3番 14900。
  - 車は +X 向きに走り、カメラは車の後ろから +X を見る。UE では、+X を見たとき +Y が右になる。
  - よって **0番＝いちばん左、3番＝いちばん右**。
- **(b) スタートの位置ごとのゴールタイム**
  - 変える前（過去のログ `cpu_check_old_*`・`new_*`・`diag_1`。全員が止まった2レースは除く）

    | コース | 0（左） | 1 | 2 | 3（右） |
    |---|---|---|---|---|
    | 泥（9レース） | 平均 12.85・ゴールできず 0 | 15.83・1 | 15.24・3 | 13.00・2 |
    | 砂利（6レース） | 16.98・1 | 17.39・0 | 14.98・1 | 16.37・0 |

    - 泥は、右の2レーンでゴールできなかった車が 18走中5台、左の2レーンでは 18走中1台。
    - 重機の組み合わせは、そろえていない。
  - 変えた後（`cpu_check_r45_A/B/C`。泥6レース・砂利3レース）

    | コース | 0（左） | 1 | 2 | 3（右） |
    |---|---|---|---|---|
    | 泥 | 平均 14.14・ゴールできず 0 | 16.09・1 | 13.37・0 | 11.02・0 |
    | 砂利 | 14.28・0 | 12.14・0 | 13.05・0 | 11.18・0 |

  - 重機の入れ替え:
    - 砂利は、ドラフトで各レースの組み合わせが変わった。
    - 泥は、ドラフトで毎回ブルドーザーが0番になった。そこで `r45_C` の1レース目で、カウントダウン中にブルドーザーとホイールローダーの位置を入れ替えた（`race_start_rec.arm_swap`）。
    - 2・3レース目は、ドラフトの時点でブルドーザーが2番・1番だった。
- **(c) 原因と、動かしたもの**
  - 不利の大きな原因は、スタートのヒントが全員を同じ線（−1500）へ寄せていたこと（第2部）。右のレーンほど長く横切り、ほかの車とぶつかる。
  - 障害物では、**関門A（`Obstacle_Mud_00/01/02`、砂利は `Obstacle_Gravel_00/01/02`）** が、+Y 側の壁から道の中央まで斜めにふさいでいる。そのため全員が −Y 側（左）のすき間を通ることになり、右のスタートほど道のりが長い。
  - 関門Aの岩3個を、**道なりに +300 下流へ**動かした（X +300、Y は道の中心の変化分）。
    - 泥・砂利とも、道具は `Tools/Race/gateA_shift.py`。変える前の位置は `Saved/race_course/gateA_shift_backup.json`、元に戻すときは `restore()`。
  - あわせて、関門Bへ向かうヒント `AvoidHint_*_2`・`_5` も、同じだけ下流へ動かした。
  - 関門Aのすき間（壁から岩の角まで）: 1648 → 1615。重機2台分（402×2＝804）より広い。
  - 関門Aの最後の岩と関門Bの最初の岩の間は、約 4300 → 4000。急な切り返しにはならない（レースで岩への接触が増えていない）。
  - 砂利のスタートのヒントも、泥と同じにした（第2部の直し）。
- **(d) 全員 CPU の走行**
  - 変えた後の泥6レース・砂利3レース（`r45_A`: 泥・砂利・泥、`r45_B`: 砂利・泥・砂利、`r45_C`: 泥×3）。
    - ゴールできなかったのは泥の1台だけ（`r45_C` の3レース目、1番のブルドーザー、x 9278、止まってもおらず接触もなし）。
    - 岩への接触は、泥で1回（`r45_C` の2レース目、ホイールローダーが `Obstacle_Mud_05` に接触して 21.7 秒でゴール）。
  - いちばん短い道のり（`Tools/Race/s_shortest.py`、スタート −900 / −300 / +300 / +900）
    - 泥の変える前: 14640 / 14520 / 14640 / **14760**（差 1.65%）
    - 泥の変えた後: 14640 / 14520 / 14520 / 14640（差 **0.83%**）
    - 砂利の変える前: 14640 / 14520 / 14640 / 14760（1.65%）
    - 砂利の変えた後: 14640 / 14520 / 14520 / 14640（0.83%）
  - +600 まで動かすと、泥の道のりは 14640 / 14520 / 14520 / 14520 で、今度は右が短くなるので、+300 にした。

#### 【46】雪だるまを 1.5 倍・2 倍の速さに
- `Snowman_00` / `Snowman_01` のアクターの大きさを **1.5**（見た目と当たり判定の両方）にした。
  - 当たり判定の半分の大きさ: 101×61×109 → 151.5×91.5×163.5。
  - 足元が基準なので、高さは 0〜327（地面に埋まらない）。
- `BP_MovingObstacle_Snowman.MoveSpeed`（Blueprint の既定値）: 200 → **400**。
- 変える前の値は `Saved/race_course/snowman_backup_20260928.json`。
- すき間（重機2台分＝804 と比べる）
  - 横の動く範囲は ±1200 のまま（`OscillationRange` は変えていない）。
  - 雪だるまの端は ±1291.5 で、壁までのすき間は両側とも **1108.5**。
  - 車の長さの範囲（前後 700）で、障害物の列と雪だるまが同時にかかる場所を保守的に見ても、804 以上の通り道が必ず1本残る（最も狭い組み合わせで 1109）。道がふさがることはない。
  - 道に沿った方向の、雪だるまと障害物の列のすき間は 243〜479（前は 294〜530）。これは車が通り抜けるすき間ではなく、動く範囲を縮めても変わらないので、動く範囲は縮めなかった（決めたこと）。
- 全員 CPU の雪3レース（`cpu_check_r46_snow.json`、1フレーム 0.01 秒）
  - 時間切れ: 0台。ゴール 5.80〜12.88 秒。
  - 雪だるまに当たった: 2回（いずれも `Snowman_00`）。
  - いちばん遅い 12.88 秒の 1.3 倍は 16.7 秒なので、**17.5 秒で足りる**。制限時間は変えていない。

### 第4部 下水道管

#### 【48】回る速さとカメラ
- `BP_CleanerRobot` の既定値
  - `HumanTurnRateDeg`: 270 → **120**
  - `CameraYawSpeed`: 2.5 → **14**
  - レベルに置いた4体も、この値になっていることを確かめた。
- 理由: カメラの向きは `RInterpTo`（指数的に追う）なので、一定の速さで回るときの遅れは「回る速さ ÷ CameraYawSpeed」。
  - 120°/s ÷ 2.5 だと 48° 遅れる。10° 以内にするには 12 以上が必要。14 で計算上 8.6°。
- PIE での測定（`Tools/Test/pipe_turn_test.py`）
  - 入力: 2秒間、ロボットの `MoveRight` を毎フレーム 1.0 に書いた。スティックの IA_Move_Right がロボットに入れる値と同じ。
    - Enhanced Input への入力の注入では、ロボットの値が変わらなかったため、こちらにした（決めたこと）。
  - 結果: 回る速さ **120.0°/s**（2秒で 238.9°）、カメラとロボットの向きの差 **最大 7.13°**、入力をやめてから差が 1° 以内になるまで **0.132 秒**。
  - 差は 0 → 6 → 7° となめらかに増え、止まったあとも 7 → 1.4 → 0.24° となめらかに減った。
  - 記録は `Saved/race_course/pipe_turn_rows.json`。

#### 【34】スクリーンショット（PIE、浮いた窓 1914×994。1920×1080 は画面に収まらなかった）
- 【26】重機を選ぶ画面: `Saved/VibeUE/Captures/capture-game-20260928-020512.png`
- 【31】【32】下水道管（人間2人の上下分割、カメラはロボットの後ろ、上の2つの札「のこり 116 こ」「のこり 37 びょう」）: `capture-game-20260928-020440.png`

### 第5部 【47】盤面につなぐ（C++）
- **C++ の変更は残した。**
  - エディタを閉じずに Live Coding でビルドでき、`Result: Succeeded`、エラー・警告は0件だった。
  - **ただし、動いているエディタにはまだ入っていない**（Live Coding が2回とも「no code changes detected」と言い、差し替えなかった）。次にエディタを起動したときから効く。
- 変えたところ（前後のコードと行は `SourceArt/BridgeInspection/Proposal_BoardConnection.md`）
  - `DoborokuGameLibrary.cpp` の `PickMinigameLevel()`: 候補に `/Game/MiniGames/BridgeInspection/Maps/Lvl_BridgeInspection` を足した。前回と同じレベルを除いて、3つから選ぶ。
  - `DoborokuAudioDirector.cpp` の `Tick`: `Lvl_BridgeInspection` を、パイプと同じ扱いにした（BGM、開始音、得点音、結果のジングル）。
- 控え: `SourceArt/BridgeInspection/Backup_Cpp/`（変える前の4ファイル。md5 で同じことを確かめた）。
- 全ブループリントのコンパイル: `/Game` の 173 個すべてが `BS_UP_TO_DATE`（保存はしていない。一覧 `Saved/bp_compile_result_20260928.json`）。
- (e) 下水道管の開始音が3秒早い件
  - 原因: `DoborokuAudioDirector.cpp` の `WatchMinigame`（129〜131 行目）が、説明画面が閉じた瞬間（`bIntroActive` が false になったとき）に開始音を鳴らしている。そのあと3秒のカウントダウンがある。
  - 修正案は同じ md に書いた。直していない。橋の点検も同じ作りなので、同じく3秒早く鳴る。

### 第6部 【44】これまでの依頼の状態（HANDOFF.md から）

| 依頼 | 状態 |
|---|---|
| 【18】S字のコースの壁と床のマテリアル | 済み（§「【18】S字のコースの壁と床のマテリアル」）。床・壁・天井をスプラインメッシュ用のマテリアルにして、見た目が同じことを確かめた。未確認: スタート直後以外の場所と分割画面での見え方、パッケージしたゲーム |
| 【19】動く雪だるまと雪の障害物（寸法での確認） | 済み（寸法で確かめただけ。`OscillationRange` は変えていない）。当時は走らせていなかった。今夜の【46】の雪3レースで、時間切れ0・雪だるまに当たったのは2回 |
| 【21】 | **記録なし** |
| 【23】Niagara で波のエフェクトを作れるか | 調べただけで、作っていない。人が Niagara エディタでシステムを1つ作り、あとを自動にする案を勧めている。【25】で試した水しぶきは描画されず戻した（§0.91） |
| 【24】「のこり N こ」と「下水がくるぞ！」 | 済み（コンパイルとスクリーンショット2枚）。未確認: 出るときの弾む動き、実際の流れでの出るタイミング、数が減ること、人間1〜3人のときの位置。今夜の【34】の画面で、人間2人のとき「のこり 116 こ」が出ていることは見えた |

### 変えたアセットとファイル
- 橋の点検（`/Game/MiniGames/BridgeInspection/`）
  - `Input/IMC_BridgeInspect`（DefaultKeyMappings・移動の修飾）
  - `Blueprints/BP_BridgeInspectionPC`（Tick で入力の準備、変数 `bInputReady`、SetInputMode_GameOnly）
  - `Blueprints/BP_GS_BridgeInspection`（考える時間 3.0〜5.0、変数 `TypeSizeDiv`、既定値 `PxToCm`・`CamZ`・`CandPos`・`CandMat`・`CandSize`・`CandY`）
  - `UI/WBP_BridgeInspectIntro`（`Btn_Start` はフォーカスを取らない）
  - 新規 `Textures/T_Defect_*` 4枚、新規 `Materials/M_BI_DefectTex`、`MI_BI_Defect_0..3`（親の付け替え）
  - `MI_BI_Sky/Ground/River/Grass/Concrete/ConcreteDark/Deck/Steel/SteelDark/Rail`（色を線形の値に）
  - `Maps/Lvl_BridgeInspection`（`BI_BridgeLook.Look`=2Dの絵、`BI_Camera`、`BI_PostProcess`、`BI_Defect00..19` の並べ替えの優先順位）
- レース
  - `/Game/Blueprints/BP_AvoidHint`（`LaneScale`、ルートの箱だけに反応）
  - `/Game/Blueprints/BP_MovingObstacle_Snowman`（`MoveSpeed` 400）
  - `/Game/Maps/Lvl_RaceTest`（`AvoidHint_Mud/Gravel_1/4` の値、`AvoidHint_Mud/Gravel_2/5` と `Obstacle_Mud/Gravel_00/01/02` の位置、`Snowman_00/01` の大きさ）
- 下水道管: `/Game/MiniGames/PipeCleaner/Blueprints/BP_CleanerRobot`（`HumanTurnRateDeg` 120、`CameraYawSpeed` 14）
- C++: `Source/doboroku_dev/DoborokuGameLibrary.cpp`、`DoborokuAudioDirector.cpp`
- ツール
  - 新規: `Tools/BridgeInspection/defect_art.py`、`bi_pie_check.py`、`Tools/Race/gateA_shift.py`、`Tools/Test/race_start_rec.py`、`Tools/Test/pipe_turn_test.py`
  - 変更: `Tools/BridgeInspection/build_level.py`（カメラ・候補・色）、`gs_graphs.py`（考える時間・TypeSizeDiv）、`pc_graphs.py`（Tick で入力の準備）
- 文書: `SourceArt/BridgeInspection/Proposal_BoardConnection.md`（新規）、`CLAUDE.md`（注意書き4つ）
- 控え: `Saved/race_course/hints_backup_20260928.json`・`gateA_shift_backup.json`・`snowman_backup_20260928.json`・`s_obstacles_before45.json`、`SourceArt/BridgeInspection/Backup_Cpp/`

### 決めたこと
1. 【35】の直し方: C++ を使わず、IMC の実行時のデータ（`DefaultKeyMappings`）を直した。PC は Tick で入力を準備し、説明のボタンはフォーカスを取らないようにした。
2. 【35】の確認で、A の確認のために説明画面をもう一度出した（`bIntroActive=true`、`bSetupComplete=false`）。そのため配置は2回行われた（引き直し 12回・5回）。
3. 【41】は、画像が無いので板のテクスチャを変えていない。【36】の色は、代わりに今の `Ref_BridgeSide.png` と、仕様の目安の色と比べた。
4. 【40】候補の「画面からはみ出す」は、絵の見えている部分（幅94%・高さ64%）で判定した。遊離石灰は 1.1 倍なので、コンクリートの面は 110px の絵で判定した。
5. 【36】変状と 2D の絵の板の前後を、並べ替えの優先順位で直した（これが無いと左右の変状が隠れる）。
6. 【36】白っぽさは、トーンカーブを切り、露出を +0.33 にして直した。平らな色は、見本の色の線形の値にした。
7. 【33】ヒントは消さず、`LaneScale` で並び順を保つ目標にした（SafeOffset −1575、LaneScale 0.5）。重なっているもう1つのヒントは「何もしない」値にした。砂利にも同じ直しを入れた。
8. 【45】関門Aを道なりに +300 動かした（最短経路の差がいちばん小さく、左右がそろう値）。
9. 【45】泥の重機の入れ替えは、カウントダウン中に位置を入れ替えて行った（ドラフトでは毎回ブルドーザーが0番になるため）。
10. 【46】雪だるまの動く範囲は縮めなかった（横のすき間は 1108.5 で 804 以上）。
11. 【48】カメラの追う速さは 14（計算上の遅れ 8.6°、実測 7.13°）。測定の入力は、ロボットの `MoveRight` を直接書く方法にした。
12. 【47】ビルドが成功したので、C++ の変更は残した（第5部）。

### 未確認
1. 【35】実物のパッド（XInput・Pro Controller の HID）での A。確認はキーの注入（ユーザー0）だけ。
2. 【35】移動の向き（WASD・矢印・スティックの上下左右）を走らせて確かめていない。修飾の値を読み戻しただけ。
3. 【43】人間2〜4人のときの、2P〜4P の入力（走らせていない。コードとエンジンのソースで確認しただけ）。
4. 【40】【36】1920×1080 の画面そのもの（撮影は 1914×994。HUD の丸印が3Dから約70px 横にずれて見えるのは、16:9 でない窓のためと考えているが、16:9 では見ていない）。
5. 【36】Rodin の模型の見た目（`MI_BI_Model` の色はトーンカーブが有るときに合わせたので、今は明るさが変わっているはず）。
6. 【36】変状の絵の大きさを、画面で測っていない（計算上の値）。
7. 【33】全員が止まる瞬間そのもの（修正前の3レースでも再現しなかった）。原因は記録と配置からの推測を含む。
8. 【33】【45】ヒントの判定を「ルートの箱」に変えたことによる、アスファルト・雪のヒントへの影響（最大 27 遅れて反応する）。アスファルトは今夜走らせていない。
9. 【46】人間が雪のコースを走ったときの感じ（全員 CPU の3レースだけ）。
10. 【47】実際に盤面から橋の点検が選ばれ、BGM・開始音・得点音が鳴ること（動いているエディタにまだ入っていないため）。
11. 【48】実物のスティックでの回り方（`MoveRight` を直接書いて測った）。
12. パイプと Draft の IMC（`IMC_Cleaner` 13件中8件、`IMC_Draft` 9件中8件）で、古い配列にしか無いキーがあり、効いていない可能性がある（直していない。CLAUDE.md に書いた）。
13. HANDOFF.md に、同じ番号の節が2系統ある（先頭の 0.94〜0.90 と、3299 行目からの 0.92〜0.90）。直していない。

## 0.94 直近の作業（2026-09-28）: 橋の点検【38】橋の見た目を3通りに切り替える（基本形 / Rodin の模型 / 2D の絵）

盤面側（/Game/Doboroku/）と C++ は変えていない。変状の候補の場所（`BP_GS_BridgeInspection` の `CandPos` など）は変えていない。

### 切り替え方
- レベル `Lvl_BridgeInspection` のアクター `BI_BridgeLook`（`BP_BI_BridgeLook`）の `Look`（列挙型 `E_BI_BridgeLook`）を選ぶ: `基本形` / `Rodinの模型` / `2Dの絵`。いまは `基本形`。
- 仕組み: 自分の部品（`RodinModel` / `RefBoard`）の表示を、コンストラクションスクリプト（エディタで値を変えたとき）と BeginPlay の両方で切り替える。BeginPlay では、タグ `BIBaseBridge` の付いたアクター（基本形の橋の45部材: 床版・桁・鋼桁・橋脚・胸壁・支承・高欄・橋台）を `Look ≠ 基本形` のとき `SetActorHiddenInGame(true)` にする。当たり判定は `SetActorEnableCollision(false)`。
- 基本形の部材は消していない。候補の場所は今までどおり基本形の部材から決めたもの。
- 基本形はゲーム中だけ隠れる（エディタのビューポートでは、選んだ見た目と基本形が重なって見える）。
- BeginPlay でも部品の表示を決めているのは、Python などで `Look` を変えるとコンストラクションスクリプトが走らず、部品の表示が古いまま PIE に持ち込まれたため（実際に起きた）。

### 作ったもの（`/Game/MiniGames/BridgeInspection/` の下）
| 種類 | アセット | 内容 |
|---|---|---|
| Meshes | `SM_BI_RodinBridge`, `T_BI_RodinBridge_Diffuse` | `SourceArt/BridgeInspection/3Dmodel/base.fbx` から取り込み（依頼文の `Model/` ではなく実在する `3Dmodel/` を使った）。Nanite オフ、マテリアル1枠 |
| Textures | `T_BI_RefBridgeSide` | `Ref_BridgeSide.png`（1900×828、透明あり）。UI グループ、ストリーミングなし |
| Materials | `M_BI_Model` / `MI_BI_Model` | Unlit・両面。`BaseTex` の色を `lerp(輝度, 色, Saturation) × Tint × Brightness` で出す |
| | `M_BI_RefImage` / `MI_BI_RefImage` | Unlit・半透明・両面。色 = `BaseTex`×`Brightness`、不透明度 = テクスチャのアルファ |
| Blueprints | `E_BI_BridgeLook`, `BP_BI_BridgeLook` | 上の切り替え。部品: `Root`（ルート）→ `RodinModel`, `RefBoard` |
| レベル | `Lvl_BridgeInspection` | `BI_BridgeLook` を原点に配置。基本形45部材にタグ `BIBaseBridge` |

ツール: `Tools/BridgeInspection/bridge_look.py`（列挙型・マテリアル・色の設定 `set_model_look`・模型の正面の光線調べ `raycast_front`）、`align_model.py`（模型の輪郭を基本形に合わせる。ホストの Python）、`look_compare.py`（部材ごとのずれと候補の判定、比較図 `overlay()`。ホストの Python）。

### 置き方
- Rodin の模型: 位置 (0, 136.36, −60)、大きさ (34.29, 5, 34.19)、回転なし。正面から見た輪郭が基本形といちばんよく重なる値を `align_model.py` で探した（重なり IoU 0.840。縦横同じ倍率なら 34.15 で 0.839）。奥行き方向の倍率5は、模型の手前の面を Y=240 にそろえるため（変状の板は Y 255 以上なので、模型より手前に出る）。
- 2D の絵: 板 `/Engine/BasicShapes/Plane`、位置 (0, 240, 772)、回転 Roll 90、大きさ (64.33, 28.04, 1)（依頼の 6433×2804cm）。変状の板より奥。

### 模型の色（調整した値）
- `MI_BI_Model`: **Saturation 0.30、Tint (0.99, 1.02, 1.01)、Brightness 1.34**。
- 合わせ方: PIE の同じ場面で、2D の絵と模型のコンクリート4か所（左右の橋脚の柱、左右の桁の側面）の画面の色を測って比べた。
  - 参考の絵: 平均 (165, 165, 164)。
  - 模型（調整前）: (148, 144, 143)。暗く、少し黄〜赤み。
  - 模型（調整後）: (164, 165, 163)。
- 調整は PIE 中に `create_dynamic_material_instance` で作った動的インスタンスで行い、決めた値を MI に書いた。
- 彩度を下げたので、鋼桁の青も少し灰色寄りになる（参考の絵の鋼桁より少しくすむ）。

### スクリーンショット（`Saved/VibeUE/Captures/`、1280×720 の浮き窓 PIE、4人とも CPU、同じ場面で時間を止めて表示だけ切り替え）
- ① 基本形 `capture-game-20260928-000814.png`
- ② Rodin の模型 `capture-game-20260928-000801.png`
- ③ 2D の絵 `capture-game-20260928-000820.png`
- 時間は 0.0001 倍で止めたが完全には止まらないので、虫めがねが1〜3px 動いている。
- 比較図: `Saved/bridge_look_compare.png`
  - 模型の正面の奥行きを灰色で描いた（手前ほど明るい）。
  - 赤は基本形の部材、緑と黄は変状の候補104か所（黄は模型の部材から出るもの）。
  - 左半分の拡大は `bridge_look_compare_left.png`。

### 部材ごとの画面でのずれ（模型 − 基本形、1920×1080 の画面の px。＋は右・下）
- 測り方: 光線の結果（`raycast_front`、1px ごと）で、基本形の辺の近くにある模型の輪郭か奥行きの段差（12cm 以上）を探した。部材の30/50/70%の3本の線で測り、中央値を取った。
- 「なし」は、模型のその位置に境目が無いもの（隣の部材と一続きの面になっている）。

| 部材 | 左 | 右 | 上 | 下 |
|---|---|---|---|---|
| 床版 | +2 | −2 | −2 | なし |
| 鋼桁 | なし | なし | なし | **−14**（模型の鋼桁の下端が14px高い） |
| コンクリート桁（左右とも） | なし | なし | なし | +2 |
| 橋脚の柱 左 / 右 | **+28 / −28** | **+28 / −28** | なし | （地面） |
| 橋脚の梁 左 / 右 | **+40 / −18** | **+18 / −40** | なし | なし |
| 胸壁 左 / 右 | +10 / なし | なし / −10 | （床版） | なし |
| 橋台の下の部分 左 / 右（外側の辺, Z 175/350/525） | −22,−18,−16 / +22,+18,+16 | 内側の辺: 0,−2,−10 / 0,+2,+10 | 沓座の面 +20（内側の端だけ。外側は胸壁と一続き） | |
| 支承(橋台) 左 / 右 | なし / +22 | −22 / なし | +29 | +16 |
| 支承(橋脚・コンクリート桁) 左 / 右 | +30 / なし | なし / −30 | +2 | +14 |
| 支承(橋脚・鋼桁) 左 / 右 | なし / −10 | +10 / なし | なし | なし |
| 高欄の上の横棒 | なし | なし | +2 | 0 |

- まとめ:
  - 床版・コンクリート桁・高欄は ±2px で重なる。
  - 両方の橋脚は、柱の幅は同じまま、28px（約97cm）橋の中央寄りにずれている。
  - 橋脚の梁は模型の方が 58px 細い。模型には幅の広い梁が無い。
  - 鋼桁の下端は14px 高い。
  - 橋台は外側の辺が 16〜22px 外に出て、斜めの面が胸壁の上まで続く一体の形。
  - 支承は、くびれた細い形になっている。

### 変状の候補の場所が模型の部材から出ているか（104か所。直していない）
- 候補の中心が模型の外（空）に出ているものは **0か所**。
- 変状の円（半径の85%の8点と中心）の一部が模型の外に出るか、50cm 以上の段差にかかるものが **29か所**:
  - 鋼桁の下の段 #90〜#102（13か所）: 円の下の1〜3/8が、模型の鋼桁の下の空に出る（鋼桁の下端が14px 高いため）。
  - 橋脚の柱の外側の列 #29, #32（左）、#68, #71（右）: 円の3/8が柱の外（空）。柱が中央寄りにずれているため。
  - 支承 #35, #36（左）、#72, #73（右）: 円の3/8が、くびれた支承の外。
  - 橋台の上の段の内側 #12（左）、#46（右）: 円の3/8が、橋台の上の欠き込み（空）に出る。
  - 橋台の内側の列 #16, #20（左）、#50, #54（右）: 橋台の内側の角の面取り（奥行き75〜88cmの段差）にかかる。#16, #50 は1/8が外にも出る。
  - 胸壁の上の列 #25（左）、#62（右）: 円の上が床版の端の高い部分（奥行き195cmの段差）と空にかかる。別の部材の上に出るのはこの2か所だけ。
- 同じ部材の凹凸（13〜25cm）にかかるだけの候補は、問題なしとした。
  - 鋼桁の上の段 #74〜#88: パネルの枠。
  - 橋台の #10, #11, #47, #48: 橋台の段。

### 確認したこと
- `BP_BI_BridgeLook` は `BS_UP_TO_DATE` でコンパイルできた（エラー・警告なし）。
- `M_BI_Model` / `M_BI_RefImage` は PIE で正しく描画された。
- `Look` を3通りに変えてレベルから PIE を始め、表示を確認した。
  - `基本形`: 模型と絵が非表示、基本形の45部材が表示。
  - `Rodinの模型`: 模型だけが表示、基本形の45部材が非表示。
  - `2Dの絵`: 絵の板だけが表示、基本形の45部材が非表示。
  - 確認後、`基本形` に戻して保存した。
- 3枚のスクリーンショットは同じ場面にするため、1回の PIE の中で表示を Python で切り替えて撮った（`SetActorHiddenInGame`・`SetVisibility`）。

### 途中でつまずいたこと
- 新しい Actor BP に `BlueprintService.add_component` で部品を足した。
  - 最初の部品（模型）が DefaultSceneRoot と置き換わってルートになった。
  - 2つ目（板）はその子になり、大きさが掛け算された（板が 2206 倍）。
  - レベルに置いたアクターには、ルートだった模型の位置 (0,0,0) と大きさ (34.29,5,34.19) がアクターの値として残った。
  - 直し方:
    1. `SceneComponent` の `Root` を足して `set_root_component("Root")` にした。
    2. 板を `reparent_component` で `Root` の下に移した。
    3. 置いたアクターの大きさを1に戻した。

### 未確認
- 詳細パネルで `Look` を変えたときに、エディタのビューポートの表示がすぐ切り替わるか（コンストラクションスクリプト）は、手で操作して見ていない。
- 3つの見た目でゲームを最後まで通していない（依頼どおり）。
- 1920×1080 の画面では見ていない（撮影は 1280×720）。ずれの px は計算値（3.45cm/px）。
- 模型の材質の違い（鋼桁の青・支承の暗い色）が参考の絵とどれだけ合っているかは、コンクリートしか合わせていない。
- 2D の絵の板の色の明るさ（`Brightness` 1）は調整していない。画面で見た明るさが元の絵とどれだけ違うかは測っていない。
- 模型の手前の面を Y=240 にするため奥行きを5倍にしたので、模型の奥行きは実際より浅い。真正面の固定カメラなので見た目には出ないはず。斜めから見る場面は確認していない。
- エディタのビューポートでは3つの見た目が重なって見える（ゲーム中だけ切り替わる）。

## 0.93 直近の作業（2026-09-27 深夜）: 3つ目のミニゲーム「橋の点検」第1段階（仮の見た目で最初から最後まで通す）

仕様書: `SourceArt/BridgeInspection/BridgeInspection_Spec.md`（第2版）。今回は「第1段階」だけ。盤面側（/Game/Doboroku/）と C++ は変えていない。下水道管とレースのアセットも変えていない（下水道管のものを複製して作り、共通部品 `WBP_PlayerPlate`・`T_HUD_TimeRemain`・効果音だけ直接参照）。7つの BP はすべて `BS_UP_TO_DATE` で保存した。

### 作ったもの（すべて `/Game/MiniGames/BridgeInspection/` の下）

| 場所 | アセット | 中身 |
|---|---|---|
| Maps | `Lvl_BridgeInspection` | 橋（エンジンの基本形状の Cube と、橋台だけ GeometryScript の台形）、傷み用の板20枚（`BI_Defect00..19`、タグ `BIDefect`）、固定の正投影カメラ `BI_Camera`、露出固定の `BI_PostProcess`。ワールド設定の GameMode は `BP_GM_BridgeInspection` |
| Blueprints | `BP_GS_BridgeInspection` | 下水道管の GS を複製して作り直し。傷みの配置（`LayoutDefects`/`PlaceDefects`）、判定（`TryInspect`/`HitDefect`）、CPU（`CPUChoose`/`CPUStep`）、虫めがねの移動と停止（`UpdatePlayers`） |
| | `BP_GM_BridgeInspection` | 流れ（説明→カウントダウン→60秒→「おわり！」→1.5秒→結果→盤面）。下水道管の GM と同じ作り（1フレーム目に準備、`MinigameFinalOrder`、`ReturnDelay`、`OpenLevel /Game/Maps/Doboroku_Main`） |
| | `BP_BridgeInspectionPC` | 入力（`IA_BI_Move` → `MagInput`、`IA_BI_Inspect` → 説明中なら `CloseIntro`、ゲーム中なら `TryInspect`）、固定カメラを見る |
| Input | `IA_BI_Move`（Axis2D）、`IA_BI_Inspect`、`IMC_BridgeInspect` | 左スティック・WASD・矢印キー／A・スペース |
| Materials | `M_BI_Flat` と `MI_BI_*`（橋・地面・川・空の色）、`M_BI_Defect` と `MI_BI_Defect_0..3` | どれも Unlit。傷みの絵は Custom HLSL で描く仮の絵 |
| Meshes | `SM_BI_AbutmentL/R` | 橋台の台形 |
| UI | `WBP_BridgeInspectIntro` / `WBP_BridgeInspectCountdown` / `WBP_BridgeInspectResult` | 下水道管のものを複製。説明は文字だけの仮の画面（下水道管の説明の絵は隠した）、結果の豆知識は仕様書 5.3 の文（ルビつき） |
| | `WBP_BridgeInspectHUD`、`T_BI_Ring` | プレート4枚・残り時間・傷みの一覧・虫めがね4つ（輪＋持ち手、止まっている間は灰色と「×」と秒数）・見つけた印20個・得点の文字4つ・「おわり！」 |

スクリプト: `Tools/BridgeInspection/`（`bi_util.py` 共通、`gb.py` は build_graph を書きやすくする道具、`build_level.py` レベルと候補、`gs_graphs.py` / `pc_graphs.py` / `gm_graphs.py` / `hud_build.py`（部品）/ `hud_graph.py`（HUD の処理））。

### 仕様書 6 の確認の結果

- コンパイル: 7つとも `BS_UP_TO_DATE`。
- 全員 CPU の通し1回: 20個すべてが見つかった時点（ゲーム開始から約20秒）で終わり、1.5秒後に結果、`ReturnDelay` 後に `Doboroku_Main` へ戻った。空振りの停止は1回（3秒で戻った）。`LogScript` のエラーなし。
  - 開き方: `Lvl_BridgeInspection` を直接開いて PIE（人間は1人になる）→ `DoborokuDebugLibrary.set_property_by_name(gs,"HumanPlayerCount","0")` → 説明画面のボタン本来の処理 `BndEvt__WBP_BridgeInspectIntro_Btn_Start_K2Node_ComponentBoundEvent_0_…` を呼んで閉じた。
- 部材の画面での大きさ（px、仕様書 2.2 の表 → 作ったもの）: 鋼桁の側面 680×150 → 678×148、左右の桁 440×115 → 438×113、橋台の下の部分 230×200 → 206×203、胸壁 110×200 → 113×200、橋脚の柱 185×145 → 186×145、橋脚の梁 215×60 → 214×58、床版の側面 1740×35 → 1739×35、支承（コンクリートの桁の下）80×50 → 81×52、支承（鋼桁の下）75×17 → 72×17。
- 候補の数: コンクリート 70、鋼 34（合計104）。
- 選び直し: 0回（ログ `[BridgeInspection] layout attempts=1 ok=true defects=20 candidates=104`）。
- スクリーンショット（`Saved/VibeUE/Captures/`）: 説明 `capture-game-20260927-234342.png`、ゲーム中（4人とも人間にして、1P が鉄筋露出を見つけた表示と、2P が空振りで止まった虫めがね）`capture-game-20260927-234626.png`、結果 `capture-game-20260927-234646.png`。ゲーム中と結果は強制的に表示した（仕様書で可）。

### 決めたこと（仕様書に書いていない所）

- カメラは正投影（幅 6624cm で 1px ≒ 3.45cm）。画面の px と世界の座標は `X = (x−960)×3.45`、`Z = 759 − (y−540)×3.45`。
- 仮の見た目のマテリアルはすべて Unlit（このレベルは露出を固定しても Lit だと色が変わりやすいため）。
- 傷みは、レベルに置いた20枚の板を毎回動かして使う（出し入れしない）。
- 説明画面は、ボタンでも A／スペースでも閉じる（下水道管と同じ）。
- 得点の文字は、1人につき最後に見つけた1つだけを出す。
- 20個すべてが見つかったら、60秒を待たずに終わる（下水道管と同じ）。その時点で残り時間も止める。
- レベルを直接開いたときの人間の人数は1人（下水道管は2人）。
- CPU の最初の考える時間も 1.2〜2.5秒のランダム。点数がいちばん高い傷みが複数あるときはランダムに1つ。

### 未確認

- 本物のキーボード・パッドで説明画面を閉じること、虫めがねを動かして調べること。通しでは `InputService.inject_key`（パッド A・スペース）では説明画面が閉じなかった。PC の `Add Mapping Context` の `IMC_BridgeInspect` 指定を入れ直して保存したが、そのあと動かしていない。
- 人間が2〜4人いるとき（コントローラーごとのプレイヤーの割り当て、`EnsureLocalPlayer`）。
- 盤面のミニゲームマスから入ること（`PickMinigameLevel` にはまだ入れていない）と、盤面に戻ったあとの報酬。
- 全員 CPU だと20個が約20秒で見つかり、60秒の半分も使わずに終わった。難しさの調整は第2段階以降。
- 画面が全体に白っぽく、薄く見える（仮の見た目。PIE での露出・フォグは調整していない）。

---

## 0.92 直近の作業（2026-09-27 夜）: レース・下水道管【26】〜【32】

盤面側（/Game/Doboroku/）と C++ は変えていない。変えた Blueprint はすべて `BS_UP_TO_DATE` で保存した。
（途中でエディタのメインウィンドウが最小化され、PIE のワールドが止まっていた。元に戻してもらってから続きをした。）

### 【26】重機選択画面に次のコースを出す（`WBP_Draft`）
- `Img_DraftCourse`：x338 y70、328×120。上中央アンカー（ほかの部品と同じく 16:9 の画面に合わせる）。
- `Txt_DraftCourseNo`：x451 y105、48×54。
  - レースの HUD の `Img_Course`（615,24）と `Txt_CourseNo`（728,59）の位置関係（+113, +35）と同じにした。
  - フォント・色・中央ぞろえ・影は `WBP_RaceCommonHUD.Txt_CourseNo` からコピーした。
- 新しい変数 `CourseTextures` に `T_Race_Course_Asphalt/Mud/Snow/Gravel` を、`SurfIdx` の順（相性のバッジと同じ順）で入れた。
- `UpdateTopUI` の最後で、`CourseTextures[SurfIdx]` を貼り、数字を `GS.Round + 1` にする。
  - `NextRound` は Set Round → StartRound → StartDraft の順なので、ドラフト中の `Round` は、これから走るレースの番号になっている。
- スクリーンショット：`Saved/race_course/shot26_draft_course.png`（4人とも人間、1コースめ・アスファルト）。PIE の窓が 4:3 なので左右が切れている。

### 【27】1人あたりの選ぶ時間
- `BP_GS_Race.StartTurn` の `Set PickTimeRemaining` を **4.0 → 7.0** にした。依頼では「5秒から」だったが、実際の値は 4.0 だった。PIE で 7.0 から始まることを確かめた。
- CPU と時間切れの自動選択（`AutoPickForCurrent` / `BestFreeMachine`）は変えていない。

### 【28】重機の速さ 1.5 倍
- (a) CDO の値を変えた。
  - 子の Blueprint の、親から受け継いだ値は `set_variable_default_value` では変えられなかった（False）。
  - そのため、`DoborokuDebugLibrary.set_property_by_name` で CDO に書き、コンパイルして保存した。コンパイル後も値が残ることを確かめた。

    | 重機 | 最高速度 `MaxSpeed` | 加速 `Acceleration` | 曲がる速さ `TurnRateDegPerSec` |
    |---|---|---|---|
    | `BP_VehicleBase` | 1600 → 2400 | 1000 → 1500 | 70 → 105 |
    | `BP_DumpTruck` | 1600 → 2400 | 1000 → 1500 | 70 → 105 |
    | `BP_RoadRoller` | 1600 → 2400 | 850 → 1275 | 70 → 105 |
    | `BP_Bulldozer` | 1600 → 2400 | 700 → 1050 | 70 → 105 |
    | `BP_WheelLoader` | 1600 → 2400 | 1300 → 1950 | 70 → 105 |

  - 路面ごとの速度倍率（`SpeedMul_*`）と減速（`Deceleration` 1800）は変えていない。
  - レベルに置いた重機は無い（重機は `SpawnVehicleForPlayer` で出す）。`BP_GM_RaceTest` も、これらの値を上書きしていない。
- (b) 制限時間
  - コースごとに決められるようにした。`BP_GS_Race` に `RaceTimeSurfaces`（Asphalt, Mud, Snow, Gravel）と `RaceTimeLimits` を追加し、`BeginRaceTimer` が `FieldSurface` に合う値を使う（見つからないときは元の `RaceTimeLimit` 35）。
  - **制限時間が減り始めるのはカウントダウンの後。** `BP_GM_RaceTest` の Tick は `HandleCountdownTick` → `Branch(IsValid(CountdownWidget))` の else（カウントダウンの部品が無くなってから）で `TickRace` を呼ぶ。実測でも、時間が減り始めてから 0.19〜0.25 秒で CPU が動き出す。**3.2 秒は足していない。**（前に書いた「カウントダウンの前から減る」は誤り。CLAUDE.md の罠も直した。）
  - 値＝(d) の実測で、コースごとに「いちばん遅かったゴールの時間 × 1.3」（小数1けた）。

    | コース | 前 | 今 | いちばん遅いゴール |
    |---|---|---|---|
    | アスファルト | 35 | **15.3** | 11.76 秒（ロードローラー） |
    | 泥 | 35 | **22.3** | 17.18 秒（ブルドーザー） |
    | 雪 | 35 | **17.5** | 13.45 秒（ロードローラー） |
    | 砂利 | 35 | **24.4** | 18.76 秒（ダンプ） |

    - PIE で、アスファルトのレースが 15.3 秒から始まることを確かめた。
    - (d) は、アスファルト 7 回・泥 5 回・雪 3 回・砂利 3 回を走らせた。「4台×3回」より多いコースは、全部の中でいちばん遅い値を使った。
  - いちばん遅い組み合わせ（路面の倍率がいちばん低い重機）の、計算値と実測値の比（計算＝最高速まで加速して【29】のいちばん短い道を走る。カウントダウンは入れない）

    | コース | 重機（倍率） | 計算 | その重機の実測でいちばん遅い | 比 | コース全体でいちばん遅い | 比 |
    |---|---|---|---|---|---|---|
    | アスファルト | ブルドーザー（0.76） | 7.23 | 10.08 | 1.39 | 11.76 | 1.63 |
    | 雪 | ロードローラー（0.78） | 6.93 | 13.45 | 1.94 | 13.45 | 1.94 |
    | 泥 | ダンプ（0.72） | 9.05 | 13.11 | 1.45 | 17.18 | 1.90 |
    | 砂利 | ホイールローダー（0.82） | 7.94 | 17.81 | 2.24 | 18.76 | 2.36 |

    - 泥のダンプは、ゴールできたのが 5 回中 2 回だけ（残りは下の「ゴールできなかった重機」）。
- (c) カメラ
  - `SpringArm` は、アームの長さ 1200、カメラの遅れ（位置・回転とも）無し、壁の当たり判定（`bDoCollisionTest`）有り。
  - PIE のアスファルトのレースで、速さが 1000 を超えている間（最高 2213）、カメラとアームの根元の距離を毎フレーム測った。1031 回とも 1200 で変わらなかった。
- (d) 全員 CPU の走行テスト
  - `Tools/Test/race_cpu_check.py`（毎フレーム記録）と `Tools/Test/race_cpu_summary.py`（集計）。結果は `Saved/race_course/cpu_check_old_1..4.json`（前の速さ）、`cpu_check_new_1..6.json`（1.5 倍）。
  - 「ゴールできなかった」＝ゴールの線の手前（x < 11400）で終わった重機。3台目がゴールしてから 5 秒（`GraceSeconds`）で打ち切られた重機も `FinishOrder` に入るので、位置で見分けている。
  - 「止まった」＝ 3 秒以上動かなかった。「ぶつかった」＝障害物の箱と重なり始めた回数。

    | コース | 速さ | レース | 台 | ゴールできなかった | 止まった | ぶつかった |
    |---|---|---|---|---|---|---|
    | アスファルト | 前 | 3 | 12 | 1（ブルドーザー） | 0 | 0 |
    | | 1.5倍 | 7 | 28 | 1（ロードローラー） | 0 | 0 |
    | 雪 | 前 | 3 | 12 | 0 | 0 | 10 |
    | | 1.5倍 | 3 | 12 | 0 | 0 | 12 |
    | 泥 | 前 | 3 | 12 | 5（うち4台は下の「全員止まった」） | 7 | 0 |
    | | 1.5倍 | 5 | 20 | 7（うち4台は下の「全員止まった」） | 4 | 3 |
    | 砂利 | 前 | 3 | 12 | 2（ロードローラー2回） | 0 | 2 |
    | | 1.5倍 | 3 | 12 | 0 | 0 | 0 |

  - 1.5 倍でゴールできなかった重機（数字は最後に届いた x）
    - アスファルト：ロードローラー 11187（new_2）
    - 泥：ダンプ 8095（new_1、`Obstacle_Mud_02` に3回ぶつかった）、ロードローラー 6882（new_5）、ダンプ 10977（new_6）、全員止まったレースの4台（new_4）
  - **泥で、4台全員がスタートの少し先（x 900〜1400）で止まり、そのまま時間切れになるレースがあった。** 前の速さ（old_3）でも 1.5 倍（new_4）でも1回ずつ。
    - 前は、テスト側がドラフト中にコースを書き換えたせいだと考えて集計から外していたが、new_4 はそうしていないレースでも起きたので、ふつうのレースとして数えた。
    - 原因は調べていない（依頼で、調べなくてよいとされた範囲）。近くには、泥の AvoidHint（x 1500〜2050、道の幅いっぱいの箱）がある。
  - 判断：アスファルト・砂利は前よりよく、雪は同じくらい。泥は、全員止まったレースを除くと「ゴールできなかった」が 1/8 台 → 3/16 台、ぶつかったが 0 → 3（1台・1レース）で、少し悪い。ただし、ゴールできなかった3台はどれも泥の倍率が低い重機が、3台目のゴールから 5 秒で打ち切られたもの（途中で止まったのではない）で、差は1台分。回数が少なくはっきりしないため、**CPU の値と AvoidHint は変えていない。** 直すかどうかは相談したい。
  - 注意：テストでは `FieldOrder` を書き換えている。泥を2回続けた new_6 では、3 レースのあとに `FieldSurface` が None の4レース目が始まった（テストのせいと思われる。集計には入れていない）。

### 【29】S字の不公平（いちばん短い道）
- `Tools/Race/s_shortest.py`（新規、ホスト側の numpy）
  - 車の向きを含めた探索（Hybrid A*）で、4つのスタート（x=200、y=−900 / −300 / +300 / +900、前向き）からゴールの線（x=11800）までの、いちばん短い道のりを求める。
  - 入れた条件
    - 重機の幅：いちばん広い 402 の半分 201 だけ、壁を内側へ寄せ、岩の当たり判定の箱を広げる。壁は中心線からの垂直の距離で扱う。
    - 曲がれる最小の半径：【28】のあとの 2400 ÷ 105°/秒 ＝ 1309（速さと曲がる速さが両方 1.5 倍なので、前と同じ）。
    - 前にしか進まない。
  - 岩の位置は、エディタから書き出した `Saved/race_course/s_obstacles_now.json`。
- 今の配置の長さ（ステップ 120）
  - 泥：14640 / 14520 / 14640 / 14760
  - 砂利：同じ（岩はどちらのコースも、コースの中での位置が同じ）
  - **差は 1.65% で、すでに 3% 以内。障害物と AvoidHint は動かしていない。**
- 確かめとして、障害物が無いときは 12360（y=−900）/ 11880（y=+900）で、中心線の長さ 13195 より短い、もっともらしい値になった。
- 状態のまとめ方を細かくして（位置 30、向き 2.5°）計算し直すと、泥は 14520 / 14520 / 14520 / 14760 で、差は同じ 1.65% だった。
  - ステップを 60 にすると、どのスタートからも「行けない」になった。細かい1歩では向きの変わり方が小さすぎ、状態のまとめ方と合わなくなるためと思われる。この結果は使っていない。

### 【30】下水道管の制限時間
- `BP_GS_PipeCleaner` の既定値を変えた。
  - `RemainingTime` 60 → 40
  - `WaveStartRemaining` 30 → 10（波は、残り時間が減り始めてから 30 秒後）
  - `WaveWarnLead` は 3 のまま（予告は残り 13 秒）
- `RemainingTime` を書いているのは、このゲームステートだけ（減らす処理と 0 に戻す処理）。汚れの数と配置は変えていない。

### 【31】下水道管の操作とカメラ（`BP_CleanerRobot`）
- 前の作り：スティックの（上, 右）を `CameraWorldYaw` で回した向きに進み、ロボットはその向きへ `TurnInterpSpeed`（10）で向きを変えていた。カメラがロボットの向きを追うと、横に倒し続けると回り続け、下に倒すと向きが定まらなかった。
- **操作を変えた（人間だけ）。** 入力アクション（`IA_Move_Forward` → `MoveForward`、`IA_Move_Right` → `MoveRight`）とキーの割り当ては変えていない。Tick の中の分かれ道を変えた。
  - 移動の Branch（`D1CC801B`）の then の先に `Branch(bIsCPU)` を入れた。
    - CPU（then）：前のまま（`AddMovementInput` → 進む向きへ `SetActorRotation`）。CPU は今も前の作りで動く。
    - 人間（else）：
      - `AddMovementInput(GetActorForwardVector, Scale = MoveForward)`：上下＝前進・後退（後ろへ下がるときも、向きは変わらない）。
      - `K2_SetActorRotation(Yaw = 今の Yaw + MoveRight × HumanTurnRateDeg × DeltaSeconds)`：左右＝その場で回る。
  - **回る速さ `HumanTurnRateDeg` = 270°/秒**（新しい変数）。前の作りは `RInterpTo`（速さ 10）で、90° 向きを変えるのにおよそ 0.3 秒（平均 300°/秒くらい）だったので、それに近い決まった値にした。
  - PIE で確かめた：右に倒した状態のロボットは、位置が変わらずに 0.5 秒で約 136° 回った（270°/秒）。上に倒したロボットは向いている方へ、下に倒したロボットは向きを変えずに後ろへ動いた。
- カメラ：回転の目標を、今いる管の向き（`CurrentPipeYaw`）から、ロボット自身の向き（`K2_GetActorRotation` の Yaw）に変えた。遅れは今までの `RInterpTo`、`CameraYawSpeed` 4.0 → 2.5。レベルに置いた4体も、この値を使っている。
- SpringArm の当たり判定は元から有効（`bDoCollisionTest` = True、ProbeSize 60、`ECC_Camera`）。
- スクリーンショット（【32】と同じ1枚）：`Saved/race_course/shot31_32_pipe.png`。4人とも人間で、4台を 30° / 120° / 210° / 300° に向けた。どの画面もカメラがロボットの後ろから、そのロボットの向きを見ている。

### 【32】下水道管の上の2つの札（`WBP_PipeCleanerCommonHUD`）
- 位置を変えた（上中央アンカー、1920×1080 での値）。
  - `Img_DirtRemain`：x612 y24、339×120
  - `SB_DirtRemain`（中に `Txt_DirtRemain`）：x775 y54、76×55
  - `Img_Time`：x967 y24、339×120
  - `Txt_TimeRemain`：x1130 y54、76×55
- **仕様書 03 と 07 に書かれた、この4つの位置は、上の値に置き換わった。**
- スクリーンショット：上の【31】と同じ1枚。PIE の窓が 4:3 なので、札と 1P / 2P の札の間が狭く見える。

### 変えたアセット
- `/Game/UI/WBP_Draft`
- `/Game/Blueprints/BP_GS_Race`（StartTurn、BeginRaceTimer、変数 `RaceTimeSurfaces`・`RaceTimeLimits`）
- `/Game/Blueprints/BP_VehicleBase`・`BP_DumpTruck`・`BP_RoadRoller`・`BP_Bulldozer`・`BP_WheelLoader`（CDO の値）
- `/Game/MiniGames/PipeCleaner/Blueprints/BP_GS_PipeCleaner`
- `/Game/MiniGames/PipeCleaner/Blueprints/BP_CleanerRobot`（Tick の人間の操作、変数 `HumanTurnRateDeg`、`CameraYawSpeed`）
- `/Game/MiniGames/PipeCleaner/UI/WBP_PipeCleanerCommonHUD`
- `Tools/Race/s_shortest.py`、`Tools/Test/race_cpu_check.py`、`Tools/Test/race_cpu_summary.py`（新規）

### 未確認
1. 泥で CPU が全員スタートの少し先で止まるレースの原因（前の速さでも起きる。調べていない）。
2. 泥の「ゴールできなかった」「ぶつかった」が少し増えたことへの対応（CPU の値と AvoidHint は変えていない）。
3. 新しい制限時間で、人間が遊んだときに短すぎないか（全員 CPU の実測だけで決めた）。
4. 【31】の新しい操作を、実際のコントローラーで動かしたときの感じ（変数に値を入れて確かめただけ）。後ろに下がる操作と、回る速さ 270°/秒が遊びやすいか。
5. 【26】【32】を 16:9 の画面で見たときの見た目（PIE の窓が 4:3 だった）。
6. 【29】の計算で使った車の動き（速さ一定で前にしか進まない、など）と、実際の CPU の走り方が合っているか。

## 0.91 直近の作業（2026-09-27 夜）: 【25】下水道管の波に Niagara の水しぶきを付けてみた → 描画されないので戻した

**結果：取り付けを外して元の状態に戻した。** 変更は何も残っていない。盤面側と C++ は触っていない。

### したこと
1. `/Game/_SplineVFX/NS/NS_Spline_WaterSplash` を `/Game/MiniGames/PipeCleaner/FX/NS_PipeWaveSplash` にコピーした（元は変えていない）。
   - 中身：エミッター6つ（Splash / Steam / Spark / Spark002 は GPU、Decal / Decal_DOT は CPU）。
   - 外から変えられる値は、パックの `BP_SplineVFX_WaterSplash` がタイムラインで 0 → 1 にしている User パラメータ `Progress` だけだった。
   - スプラインは、同じアクターの SplineComponent を読む作り。
2. `BP_PipeWave` に次を付けた。
   - `SplashLine`（SplineComponent）：BeginPlay でローカル (−400, ±1200, 30) の2点にした。管の幅いっぱいで、盛り上がりの先頭（波は −X へ進む）。
   - `Splash`（NiagaraComponent、自動で開始しない）
   - Tick：`WavePhase == 2` の間は Activate して `Progress = 1`、それ以外は Deactivate。
   - コンパイルは `BS_UP_TO_DATE`。
3. 人間4人の下水道管の PIE で確かめた。
   - 波を2回通した（`WavePhase` を 2 に書き換え、時間を 0.25 倍にした）。
   - コンポーネントは Active、アセットも設定済み。スプラインの2点はワールドの (波の先頭の x, ±1200, 30) に正しくあった。
   - それでも、しぶきは画面にまったく出なかった：`25_wave_passing_no_splash_4p.png`（1P・3P の上を盛り上がりが通っている途中）。

### 止めた理由
- CLAUDE.md の手順どおり、エンジン標準の `FountainLightweight` を、1P のカメラの 1200 前に10倍の大きさで出して確かめた。
  - 1回目：出してすぐ非アクティブになった（初回のコンパイル待ちと思われる）。
  - 2回目：アクティブのままだったが、画面には何も描かれなかった：`25_fountain_test_not_drawn_4p.png`
- つまり、このプロジェクトの PIE では Niagara の粒そのものが描画されていない。2026-09-23 に盤面で見つかった環境側の問題と同じもので、コピーしたしぶきの設定・位置・スプラインの作りの問題ではない。
- 画面で見えないので、明るさ・大きさ・色（下水の青緑）の調整も確かめられない。依頼の条件（見た目が良くならない場合は止めて戻す）に当たるので、止めた。

### 元に戻したもの
- `BP_PipeWave`：足したノード13個と、コンポーネント `Splash`・`SplashLine` を削除した。
  - ノード数（19）とコンポーネント（Root / Hump / Trail）は元どおり。
  - 元の Tick の終わり（`Set Actor Location`・`Set Actor Hidden In Game`）と BeginPlay の終わりから、外へのつながりは無い。
  - `BS_UP_TO_DATE` で保存した。
- `/Game/MiniGames/PipeCleaner/FX/NS_PipeWaveSplash`：参照が無いことを確かめてから削除した。空の `FX` フォルダは残った。

### 今後の案
- Niagara で波のしぶきを作るなら、まず「PIE で Niagara が描画されない」問題を人がエディタで直す必要がある。
  - Fountain を置いて見え方を確かめる。ビューポートの表示フラグ・Scalability（Effects）・GPU パーティクルの設定・プロジェクト設定の Niagara の項目などを見る。
- それまでは、今のメッシュ（`Hump` / `Trail` ＋ `M_PipeWave`）で、白い泡のマテリアル（しぶきの模様をマテリアルで動かす）を足す方が確実。盤面の豪雨・土ぼこりも、同じ理由でメッシュとマテリアルで作っている。

### 未確認
1. PIE ではなくパッケージしたゲームやスタンドアロンで、Niagara が描画されるかどうか（確かめていない）。
2. Niagara が描画される状態になったときの、このしぶきの見た目（管の幅いっぱいのスプラインで、うまく出るかどうか）。

## 0.90 直近の作業（2026-09-27 夜）: 下水道管【24】仕様書 07 の実装、【23】Niagara の調査

確認はコンパイル（`WBP_PipeCleanerCommonHUD` は `BS_UP_TO_DATE`）と、スクリーンショット2枚だけ。画像は `Saved/MinigameUI_Screens/0927_b5/`。盤面側（/Game/Doboroku/）と C++ は変えていない。

### 【24】「のこり N こ」と「下水がくるぞ！」（`WBP_PipeCleanerCommonHUD`）
- 取り込み：`2_Import/Import_MinigameUITextures_v3.py` だけを実行した（v1・v2 は実行していない）。
  - `/Game/UI/Minigame/T_Pipe_DirtRemain`（678×240）と `T_Pipe_SewageWarning`（1422×616）。大きさは registry と一致した。
- 置いたもの（1920×1080 での値）
  - `Img_DirtRemain`：上中央アンカー、x790 y152、339×120、`T_Pipe_DirtRemain`
  - `SB_DirtRemain`：ScaleBox（ScaleToFit・DownOnly＝大きすぎるときだけ縮める）、x953 y182、76×55
    - 中に `Txt_DirtRemain` を置いた。フォント・色・中央ぞろえ・影は `Txt_TimeRemain` からコピーした。ScaleBox の中では上ぞろえにして、残り時間の数字と同じ高さに出るようにした。
  - `Img_SewageWarning`：アンカー (0.5, 0.5)・Alignment (0.5, 0.5)・位置 (0, 0)、711×308、`T_Pipe_SewageWarning`。最初の不透明度は 0。
  - 古い `Txt_Dirt`（「よごれ N こ」）と `Txt_WaveWarn`（「なみがくるぞ！」）は Collapsed にした。Tick の中の古い処理は残したが、画面には出ない。
- Tick の最後（`Txt_WaveWarn` の不透明度を設定した後）に次を足した。
  - `WavePhase == 1` になった瞬間と、1 でなくなった瞬間（`UpdateWave` が 2＝波が動き出す、にしたとき）のゲーム時間を、`WarnShowT` と `WarnHideT` に記録する。どちらも既定値は −100。
  - 前のフレームの状態は `bWarnPrev` に持つ。
  - 出ている間の大きさ：0〜0.2 秒で 0 → 1.1、0.2〜0.3 秒で 1.1 → 1.0（MapRangeClamped）。不透明度は 1。
  - 消すとき：大きさは 1 のまま、0.3 秒で不透明度 1 → 0。
  - 残りのよごれの数（`RemainingDirtCount`）を数字だけで `Txt_DirtRemain` に入れる。
- 確認
  - 人間4人の下水道管で、開始直後の「のこり 117 こ」（3けた）：`24_pipe_dirt_remain_117_4p.png`。3けたでも白い枠に収まり、縮めずに出ている。
  - `WavePhase` を 1 にして強制表示した「下水がくるぞ！」：`24_pipe_sewage_warning_4p.png`
  - 消える動き：`WavePhase` を 0 に戻したあと、画像の不透明度が 1.0 → 0.0 になったことを、ウィジェットの値を読んで確かめた。
  - 出るときの弾む動き（0 → 1.1 → 1.0）は確かめられなかった。2回目に `WavePhase` を 1 にしたとき、同じフレームで `UpdateWave` が 2 に進めてしまい、ウィジェットが 1 を見なかったため。

### 【23】Niagara で波のエフェクトを作れるかの調査（調べただけ。作っていない）
- **(a) プラグイン**
  - `.uproject` には書かれていないが、エンジンの既定で有効。Water プラグインも Niagara を使っている。
  - エディタで有効なもの：`Niagara`、`NiagaraSimCaching`、`NiagaraInsights`、`NiagaraPreviewContent`、`ChaosNiagara`。
- **(b) プロジェクトの中の Niagara システム**（`/Game` に 15 個。盤面側 `/Game/Doboroku/` には1つも無い）
  - 水に使えそうなもの
    - `/Game/_SplineVFX/NS/NS_Spline_WaterSplash`（水しぶき）
      - スプラインに沿って出すパック用のもので、`BP_SplineVFX_WaterSplash` のタイムラインが `Progress` を 0 → 1 にして初めて出る（CLAUDE.md の既知の注意）。
  - 煙・土ぼこり（濁流の飛沫の代わりに使える可能性はある）
    - `/Game/Downwash_Dust_FX/Niagara/NS_Downwash_Dust`、`NS_Ground_Dust`、`NS_Thruster_SmokeTrail`
  - そのほか（水には向かない）
    - `NS_Spline_ElectricLightning`・`EnergyLoop`・`Fire`・`Frost`・`Holy`・`Magic`・`MiasmaBoil`・`ParticleFollow`・`Wind`
    - `/Game/BluBlu/FreeLowpolyPack/FX/NS_Fire`・`NS_Firefly`
  - 雨に使えるものは無い（盤面の豪雨も、Niagara ではなくメッシュとマテリアルで作っている）。
  - エンジン・Water プラグインのテンプレート
    - システム：`/Niagara/DefaultAssets/Templates/Systems/` の FountainLightweight・DirectionalBurst(Lightweight)・RadialBurst・SimpleExplosion・MinimalLightweight など、`/Water/Effects/Niagara/Shoreline/NiagaraShore_System`（岸の波しぶき）
    - エミッター：`/Niagara/DefaultAssets/Templates/Emitters/` の Fountain・DirectionalBurst・OmnidirectionalBurst・SimpleSpriteBurst・UpwardMeshBurst・BlowingParticles など 42 個、`/Water/Effects/Niagara/Shoreline/NiagaraShore`
- **(c) 今の道具でできること**（関数があるかを調べただけ。実際には試していない）

  | すること | できるか | 手段 |
  |---|---|---|
  | テンプレートから新しいシステムを作る | できない | `NiagaraSystemFactoryNew` を Python から使えるが、テンプレートやエミッターを指定する設定が出ていない（空のシステムしか作れない）。VibeUE の `NiagaraService` の説明では、システム作成・エミッター追加・コンパイルは Epic の `NiagaraToolsets.NiagaraToolset_System` の役目だが、この環境には登録されていない（`vibeue.list_toolset_names()` に無い）。 |
  | 値（出す数・速さ・色・大きさ・寿命）を変える | 条件つきでできる | `NiagaraService.list_rapid_iteration_params` / `set_rapid_iteration_param(_by_stage)`：モジュールの入力が定数（rapid iteration parameter）になっているものだけ。`NiagaraEmitterService.set_color_tint` / `shift_color_hue` / `set_color_curve_keys`：色。システムの User パラメータなら、実行中に `NiagaraComponent.set_variable_float` / `linear_color` / `vec3` などで変えられる。Lightweight（stateless）のテンプレートは、以前このやり方で値が一覧に出なかった（CLAUDE.md の既知の注意）。 |
  | システムをコピーしてミニゲームのフォルダに置く | できる | `EditorAssetLibrary.duplicate_asset`（アセットの種類を問わない一般の複製）。盤面側や他のパックのものも、コピー元として見るだけで使える。 |
  | Blueprint から決まった位置・向きに出して動かす | できる | `build_graph` で `NiagaraFunctionLibrary.SpawnSystemAtLocation` / `SpawnSystemAttached` を呼ぶ。または `BlueprintService.add_component` で `NiagaraComponent` を付けて Asset を設定し、`Activate` / `Deactivate`、`SetWorldLocation` / `SetRelativeLocation`、`SetVariable*` を呼ぶ。 |

  - `NiagaraScratchPadService` は、既存のシステムの中にある自作モジュールのグラフ（Custom HLSL など）を編集するためのもので、システムを作ったり、エミッターを足したりはできない。
- **(d) 今の「水の盛り上がり」（`BP_PipeWave`：`Hump` と `Trail` の2枚のメッシュ ＋ `M_PipeWave`。`WavePhase` と `WaveTimer` で位置を動かし、表示を切り替える）を作り変える案**
  - **案1：人が手でシステムを1つ作り、あとを自動にする（おすすめ）**
    - 人が作るもの：`/Game/MiniGames/PipeCleaner/FX/NS_PipeWaveSplash`
      - Niagara エディタで Fountain と DirectionalBurst のエミッター（ステートフル）から作る。目安 10〜20 分。
      - 波の前に沿って横長の箱からしぶきを上と前へ飛ばす。泡のスプライトを少し残す。
      - 幅・出す数・色は User パラメータ（例 `User.Width`、`User.SpawnRate`、`User.Color`）として外に出しておく。
      - 見た目の判断（大きさ・明るさ・この場所の露出）も人がする。
    - 自動でできること
      - `BP_PipeWave` に `NiagaraComponent` を付け、アセットを設定し、`Hump` の前側に置く。
      - `WavePhase == 2` の間だけ Activate し、それ以外は Deactivate する。
      - 管の幅に合わせて `SetVariableFloat(User.Width)` を設定する。
      - rapid iteration parameter と User パラメータを、Python から調整する。
      - `Hump`（盛り上がり）は残すか、薄くして重ねる。
    - コピー元は、エンジンの `/Niagara/DefaultAssets/Templates/Emitters/Fountain`・`DirectionalBurst`。見た目の参考に `/Water/Effects/Niagara/Shoreline/NiagaraShore_System`。
  - **案2：今あるシステムをコピーして使う（人の作業が少ない代わりに、見た目の保証が弱い）**
    - 自動でできること
      - `NS_Spline_WaterSplash`（水しぶき）または `NiagaraShore_System` を `duplicate_asset` でミニゲームのフォルダへコピーする。
      - `BP_PipeWave` に `NiagaraComponent` で付けて、位置・オン／オフを制御する。
      - 定数と色を `NiagaraService` / `NiagaraEmitterService` で変える。
    - 人が手ですること
      - `NS_Spline_WaterSplash` はスプラインと `Progress` を前提にしているので、スプライン無しで出るように Niagara エディタでエミッターの設定を直す必要がありそう。
      - `NiagaraShore_System` は岸の形に合わせる作りなので、横長の波の前に合うかは見てみないと分からない。
      - どちらも、このプロジェクトでは粒が暗く小さく見えやすい（CLAUDE.md の既知の注意：露出・粒の大きさ・初回のコンパイル待ち）。そのため、明るさと大きさの調整は人が画面を見て行う必要がある。

### 変えたアセット
- 取り込み：`/Game/UI/Minigame/T_Pipe_DirtRemain`、`/Game/UI/Minigame/T_Pipe_SewageWarning`
- `/Game/MiniGames/PipeCleaner/UI/WBP_PipeCleanerCommonHUD`
  - 部品：`Img_DirtRemain`、`SB_DirtRemain`、`Txt_DirtRemain`、`Img_SewageWarning`
  - 変数：`bWarnPrev`、`WarnShowT`、`WarnHideT`
  - Tick に処理を追加。`Txt_Dirt` と `Txt_WaveWarn` は Collapsed

### 未確認
1. 「下水がくるぞ！」が出るときの弾む動き（0 → 1.1 → 1.0、0.3 秒）。消える動きは値で確かめた。
2. 実際のゲームの流れで、波の3秒前に出て、波が動き出す瞬間に消えること（今回は `WavePhase` を手で書き換えた）。
3. 「のこり N こ」が、よごれを取ったときに減ること、波で置き直す間に数が変わらないこと（走らせていない）。
4. 人間1〜3人のときの「のこり N こ」と「下水がくるぞ！」の位置（撮ったのは人間4人だけ）。
5. 【23】(c) で「できる」とした手段は、関数があることを確かめただけで、実際には試していない。

## 0.89 直近の作業（2026-09-27 夜）: 依頼【20】ほかのプレイヤーが選んだ重機も選べるようにする

確認はコンパイル（`BP_GS_Race`・`WBP_Draft` とも `BS_UP_TO_DATE`）と、スクリーンショット1枚だけ。画像は `Saved/MinigameUI_Screens/0927_b4/`。盤面側（/Game/Doboroku/）と C++ は変えていない。**§0.86 の【1】(b)（取られた重機を選べない・暗くする）と §0.87 の【13】（名前プレートを揺らす）は取り消した。**

### (a) 選び方（`BP_GS_Race`）
- `ConfirmPick` から「その重機がまだ取られていないか」の分岐（`TakenByPlayer[CursorIndex] == -1`）と、その else 側の `Set RejectMachine`・`Set RejectTime` を削除した。
  - 今の流れは「ドラフト中か → 自分の番か → `ApplyPick`」だけ。
  - 変数 `RejectMachine`・`RejectTime` も削除した（ほかに参照は無い）。
- `ApplyPick` は元のまま。`PickOfPlayer[プレイヤー] = 重機` と `TakenByPlayer[重機] = プレイヤー` を書く。
  - 同じ重機を何人かが選ぶと、`TakenByPlayer` には最後に選んだ人が入る。
  - 「−1＝空いている」という意味は保たれるので、CPU と時間切れの自動選択（`BestFreeMachine`）は元のまま、空いている重機から選ぶ。
- レースで重機を出す処理（`BP_GM_RaceTest.SpawnVehicleForPlayer`）は `PickOfPlayer` を読んでいるので、同じ重機が何台あっても変更は要らない。

### (b) 見た目（`WBP_Draft.UpdateMachine`）
- 名前プレートを暗くする処理（`Select Color` → `Set Color and Opacity`）を削除した。
- 名前プレートを揺らす処理（`Set Render Translation` と、その計算のノード14個）を削除した。

### (c) 「取った人」の札を全員分出す
- 1台につき4枚：`Img_DraftTaken<i>`（元の1枚）と、新しく追加した `Img_DraftTaken<i>_1`〜`_3`。作成・配置は `Tools/UI/draft_ui.py` の `taken_slots(w, h)`。
- 並べ方
  - 2列×2段。選んだ順に、上段の左 → 上段の右 → 下段の左 → 下段の右。
  - 列の間 8px、段の間 4px。2列の横の中心は重機の中心（258 / 752 / 1202 / 1667）。上段の上端は y=416。
- **札の大きさを 146×56 から 91×35 に小さくした**（同じ縦横比。下段の下端は y=490）。
  - 146×56 のままだと下段の下端が y=532 になる。重機の上端は、ダンプトラックの荷台が約 y=494、ロードローラーの運転席の屋根が約 y=495 なので、約40px 重なった（ホイールローダーとブルドーザーは約 y=532 で、ほぼ接する）。
  - 重機の上端は、レースのカメラの画面に y=470〜520 の線を引いて読んだ。そこから 4px あけて y=490 以内に収まる最大の大きさにした。
  - 146×56 のときの画像：`20_draft_4p_size146x56_overlap.png`。右上に数字などが写っているのは、テストのためにドラフトを途中から始め直した影響。
- `UpdateMachine` の処理
  - 引数に `Taken1`〜`Taken3`（Image）を追加し、4つの呼び出し（EventGraph）にそれぞれの画像をつないだ。
  - 最初に4枚とも不透明度 0 にし、`TakenSlotCount`（新しいメンバ変数）を 0 にする。
  - `GS.PickOrder` を ForEach で回す。そのプレイヤーの `PickOfPlayer` がこの重機なら、`TakenSlotCount` 番目の札に `NameTextures[プレイヤー]` を貼って不透明度 1 にし、`TakenSlotCount` を 1 増やす。
  - 何番目の札かは、Branch を3段つないで選ぶ（0 / 1 / 2 / それ以外）。
  - `PickOrder` はピックの順番なので、札も選んだ順に並ぶ。
- 確認画像：`20_draft_4p_same_machine.png`
  - 人間4人。3人は `ConfirmPick` で、すでに取られたダンプトラックを選んだ。4人目は `PickOfPlayer` を直接書いた（4人目の決定でドラフトが終わり、画面が閉じるため）。
  - ピック順 1P → 4P → 2P → 3P のとおりに並んだ。
  - 名前プレートは暗くなっていない。
  - 下段と荷台のあいだにすき間がある。

### 変えたアセット
- `/Game/Blueprints/BP_GS_Race`（`ConfirmPick`、変数 `RejectMachine`・`RejectTime` を削除）
- `/Game/UI/WBP_Draft`（`UpdateMachine`、`Img_DraftTaken<i>_1`〜`_3` を追加、`Img_DraftTaken<i>` の位置と大きさ、変数 `TakenSlotCount`）
- `Tools/UI/draft_ui.py`（`taken_slots` を追加）

### 未確認
1. 実際のキーボード・パッドの決定ボタンで、取られた重機を選んで確定する流れ（今回は `ConfirmPick` を直接呼んだ）。
2. 同じ重機を何人かが選んだまま始まったレースで、その重機が人数分出て、正しく走ること。
3. 人間の決定と CPU・時間切れの自動選択が混ざったときの札の並び。
4. 旧テキスト表示用の関数 `WBP_Draft.RefreshSlot` は、まだ `TakenByPlayer` を読んでいる。表示（`MainBox`）は Collapsed なので見た目には出ないが、中身は確かめていない。
5. 16:9 以外の画面の比率での、札と重機の位置関係。

## 0.88 直近の作業（2026-09-27 夕方）: 依頼【15】〜【17】（S字の天井・雪の障害物・テスト素材の削除）

確認は、変えた Blueprint のコンパイル（`BS_UP_TO_DATE`）と、下のスクリーンショットだけ。画像は `Saved/MinigameUI_Screens/0927_b3/`。盤面側（/Game/Doboroku/）と C++ は変えていない。

### 【15】S字の天井を灰色にした
- **§0.87 の「S字の天井は直線と同じ見た目で、空が映り込んでいるだけ」という結論は誤りだった。** エディタのビューポートでは直線もS字も同じ暗い紺色に見えたので、そう判断した。PIE では見え方が違った。
- 修正前の見え方（人間1人、スタート直後のレースのカメラ。重機を各コースのスタート位置 (200, 中心−900) に移して撮った）
  - 砂利：天井がほぼ黒い（`15_before_gravel.png`）
  - 泥：天井がほぼ黒い（`15_before_mud.png`）
  - 雪：天井は灰色（`15_before_snow.png`）
- 原因は2つ。
  1. **マテリアルが使われていなかった。** S字の天井は、`BP_RaceCourse` が Nanite のメッシュ `SM_RaceArch_1000` を並べたスプラインメッシュで、`MI_Wall` を使っていた。その親 `/Engine/BasicShapes/BasicShapeMaterial` は「スプラインメッシュで使用」が無効なので、エンジンの既定のマテリアル（暗い市松模様）で描かれていた。
     - PIE で、つやを消した MI（Roughness 1.0）や自発光を強めたものに差し替えても、見た目がまったく変わらなかったことで分かった。
     - 同じ `MI_Wall` でも、壁（Nanite ではない `Cube` のスプラインメッシュ）は正しく描かれていた。
  2. **マテリアルを直しても暗い。** 直線の天井（静的メッシュ `Arch_*`）には明るい床からの照り返しが当たっているが、S字の天井には当たらない。
- したこと
  - `/Game/Materials/M_RaceCeilingMatte`（新規）
    - Base Color = `Color`、Specular 0、Roughness 1、Emissive = `Color × EmissiveBoost`
    - 「スプラインメッシュで使用」と「Nanite で使用」を有効にした
  - `/Game/Materials/MI_Wall_SCeiling`（新規、上の子）：`Color` (0.33, 0.33, 0.31)＝`MI_Wall` と同じ色、`EmissiveBoost` 0.25
    - 0.25 は、PIE で 0 / 0.25 / 0.4 / 1 / 3 を比べて決めた。天井の4点の明るさ（sRGB）は 166 / 156 / 153 / 184 で、雪の天井の 160 / 142 / 149 / 183 とほぼ同じ。
  - `BP_RaceCourse` の UserConstructionScript で、天井の `BuildAlong`（ノード `E4004379…`、Scale 1,1、CenterLine）の Material を `MI_Wall_SCeiling` にした。
    - このブループリントのメッシュは泥と砂利のコースだけが作るので、変わるのはこの2コースの天井（各50個）だけ。
    - 直線のコースの天井（`Arch_*` と両端のふた）と、S字の両端のふた（`ArchStartCap/EndCap_Mud/Gravel`）は `MI_Wall` のまま。
- 修正後（同じ位置から）：`15_after_gravel.png`、`15_after_mud.png`。どちらも灰色になった。

### 【16】雪の障害物を 2.0 倍にした
- `Tools/Race/obstacle_scale_snow_v3.py` で計算し、`Saved/race_course/obstacle_scale_snow_v3.json` に書き出した。それを `Lvl_RaceTest` に反映して保存した。
- 計算のしかた
  - 大きさは元の大きさ（`obstacles_0927.json`）の k 倍。横方向にだけ動かし、道に沿った位置・向き・各列の左右の順番は変えない。
  - 壁とのすき間が 804 未満になるものは、壁につける。
  - 隣どうしのすき間が 804 未満なら、両方を半分ずつ外へ動かす（壁につけたものは動かさず、相手が全部動く）。余裕として 806 にした。
- **倍率は 2.0**（アスファルトと同じ。以前は 1.12）。
- 動かした量（横方向。障害物と、その AvoidHint は同じだけ動かした）

  | 障害物 | 道に沿った位置 x | 中心からの横位置（前→後） | 移動量 | AvoidHint |
  |---|---|---|---|---|
  | `Obstacle_Snow_00` | 3000 | −600 → −733.5 | −133.5 | `AvoidHint_Snow_1` |
  | `Obstacle_Snow_01` | 3000 | +600 → +733.5 | +133.5 | `AvoidHint_Snow_2` |
  | `Obstacle_Snow_02` | 5200 | −600 | 0 | `AvoidHint_Snow_3`（動かしていない） |
  | `Obstacle_Snow_03` | 5800 | +2184.5 → +2015.2（右の壁につけたまま） | −169.3 | `AvoidHint_Snow_7` |
  | `Obstacle_Snow_04` | 7400 | +600 | 0 | `AvoidHint_Snow_4`（動かしていない） |
  | `Obstacle_Snow_05` | 7800 | −2177.5 → −2002.6（左の壁につけたまま） | +174.8 | `AvoidHint_Snow_8` |
  | `Obstacle_Snow_06` | 9600 | −600 → −753.6 | −153.6 | `AvoidHint_Snow_5` |
  | `Obstacle_Snow_07` | 9600 | +600 → +753.6 | +153.6 | `AvoidHint_Snow_6` |

  - 壁につけた2つが壁から離れる向きに動いているのは、大きくなった分だけ中心を内側へ寄せて、壁についたままにするため。
- 列ごとのすき間（左の壁から順）
  - [1388.0, 806.0, 1283.9]、[1475.0, 1905.4, 0]、[0, 1796.5, 1391.2]、[1261.2, 806.0, 1330.5]
  - レベルに置いたあとの当たり判定の箱から計算し直した値。
  - 2.0 倍では x 5200 と 5800、x 7400 と 7800 がそれぞれ同じ列になるので、列は4つ。
- 動く雪だるま（`BP_MovingObstacle_Snowman`）は、前回と同じく大きさも位置も変えていない。

### 【17】片付け
- `/Game/Materials/Test/MI_Wall_TwoSidedTest` を削除した。
  - 削除の前に、アセットレジストリで参照しているパッケージが無いことを確かめた。
  - 以前、泥の天井に一時的に貼っていたが、マップを読み直したときと `BP_RaceCourse` を再コンパイルしたときに天井が作り直されたので、残っていなかった。
- 空になった `/Game/Materials/Test` フォルダは残した。

### 変えたアセット
- 新規：`/Game/Materials/M_RaceCeilingMatte`、`/Game/Materials/MI_Wall_SCeiling`
- `/Game/Blueprints/BP_RaceCourse`（天井の Material ピン）
- `/Game/Maps/Lvl_RaceTest`（`Obstacle_Snow_00`〜`07` の大きさと位置、`AvoidHint_Snow_1/2/5/6/7/8` の位置）
- 削除：`/Game/Materials/Test/MI_Wall_TwoSidedTest`
- `Tools/Race/obstacle_scale_snow_v3.py`（新規）

### 【18】S字のコースの壁と床のマテリアル（追加の依頼）
- `BP_RaceCourse` が作るメッシュは4種類。天井以外の3種類も、元のマテリアルがスプラインメッシュ用に設定されていなかった。

  | 部品 | メッシュ | 元の MI | 元の親マテリアル | スプラインメッシュで使用 |
  |---|---|---|---|---|
  | 床 | `Cube` | `MI_Mud` / `MI_Gravel`（コースの `RoadMaterial`） | `/Game/Materials/M_Surface` | 無効 |
  | 左右の壁 | `Cube` | `MI_Wall` | `/Engine/BasicShapes/BasicShapeMaterial` | 無効 |
  | 天井 | `SM_RaceArch_1000` | `MI_Wall_SCeiling`（【15】で作ったもの） | `M_RaceCeilingMatte` | 有効 |

  - つなぎ目用のメッシュは無かった。
  - 床と壁は Nanite ではない `Cube` なので、PIE では描かれていた（直す前の画像で色が出ている）。ただし、スプラインメッシュ用の設定が無いマテリアルは、描かれる保証がない。そのため、天井と同じやり方で直した。
- したこと（元のマテリアルとエンジン標準のマテリアルは変えていない）
  - 複製して「スプラインメッシュで使用」を有効にした：`/Game/Materials/M_BasicShape_Spline`（エンジン標準の `BasicShapeMaterial` の複製）、`/Game/Materials/M_Surface_Spline`（`M_Surface` の複製）
  - 複製して親だけ付け替えた：`MI_Wall_Spline`（親 `M_BasicShape_Spline`）、`MI_Mud_Spline`・`MI_Gravel_Spline`（親 `M_Surface_Spline`）
    - パラメータ（色・Roughness・ノイズ）は元の MI と同じ値。読み戻して確かめた。
  - `BP_RaceCourse`：壁の `BuildAlong` 2つ（ノード `CE04CCFE…`・`F3D41DC0…`）の Material を `MI_Wall_Spline` にした。コンパイルは `BS_UP_TO_DATE`。
  - `Lvl_RaceTest`：`RaceCourse_Mud.RoadMaterial` を `MI_Mud_Spline`、`RaceCourse_Gravel.RoadMaterial` を `MI_Gravel_Spline` にした。レベルは保存済み。
- 確認
  - 作り直された部品のマテリアル：泥・砂利とも、床50個 = `MI_*_Spline`、壁100個 = `MI_Wall_Spline`、天井50個 = `MI_Wall_SCeiling`。
  - スプラインの点の数（各51）は変わっていない。
  - 見た目は、直す前と後で同じ色。
    - 直す前：`18_before_gravel.png`、`18_before_mud.png`
    - 直した後：`18_after_gravel.png`、`18_after_mud.png`
- 直線のコース（アスファルト・雪）は `BP_RaceCourse` がメッシュを作らないので、影響しない。

### 【19】動く雪だるまと雪の障害物（寸法での確認）
- `BP_MovingObstacle_Snowman` の動き方
  - 置いた位置の Y（`CenterY`）を中心に、`CurrentOffset` を ±`OscillationRange` のあいだで往復させ、Y だけを動かす。
  - 速さは `MoveSpeed` 200。
  - `OscillationRange` は既定値の 1200 で、2体とも同じ。
- 当たり判定は `CollisionBox` で、半分の大きさが x 101・y 61（道に沿って ±101、横に ±61）。
- 寸法での計算

  | 雪だるま | 置いた位置 | 道に沿った範囲 x | 横に動く範囲（中心から） |
  |---|---|---|---|
  | `Snowman_00` | (4300, 7000) | 4199〜4401 | −1261〜+1261 |
  | `Snowman_01` | (8600, 7000) | 8499〜8701 | −1261〜+1261 |

  - 2.0 倍にした障害物の列は、道に沿って x 2691〜3395・4851〜6197・6991〜8205・9231〜9968 にある。
  - 雪だるまと、道に沿って重なる列は無い。いちばん近い列とのすき間は、`Snowman_00` が 450（x 4851 の列まで）、`Snowman_01` が 294（x 8205 の列まで）と 530（x 9231 の列まで）。
  - 横にどこまで動いても、障害物の当たり判定とは重ならない。壁（±2400）にも届かない。
  - **`OscillationRange` は変えていない。**
- 雪のコースのスクリーンショット（人間1人、スタート直後のレースのカメラ）：`19_snow.png`

### 未確認
1. S字の天井の、スタート直後以外の場所（S字の曲がりの途中・ゴール付近）と、人間2〜4人の分割画面での見え方。
   - 【18】の床・壁も、スタート直後以外の場所の見え方は確かめていない。
2. パッケージしたゲームでの、S字のコースの床・壁・天井の見え方。
3. 雪の障害物を大きくして動かしたあとの、CPU の走り方と当たり判定（走らせていない）。
4. 雪だるまと障害物の間の、道に沿ったすき間（294〜530）を重機が通るときの動き（走らせていない）。重なりは寸法で確かめた（【19】）。
5. 雪だるまが見える向き・位置での見た目（`19_snow.png` では奥の障害物に隠れて一部しか写っていない）。

## 0.87 直近の作業（2026-09-27 午後）: 追加の依頼【11】〜【13】（名前と順位の画像・朝の確認への回答・取られた重機の名札を揺らす）

確認はコンパイル（すべて `BS_UP_TO_DATE`）と、変えた画面ごとのスクリーンショット1枚だけ。画像は `Saved/MinigameUI_Screens/0927_b2/`。盤面側（/Game/Doboroku/）と C++ は変えていない。

### 【11】仕様書 06（名前と順位の画像）
- 取り込み：`2_Import/Import_MinigameUITextures_v2.py` だけを実行した（古い `Import_MinigameUITextures.py` は実行していない）。`/Game/UI/Minigame/` に9枚。
  - `T_Result_Name_1P`〜`4P`（468×180）
  - `T_Result_Name_CPU`（296×112）
  - `T_Race_GoalRank_1`〜`4`（616×360）
  - 大きさは取り込み後に読み戻して確認した。
- **1. 結果画面のプレイヤー名と CPU マーク**（`WBP_RaceResult`・`WBP_PipeCleanerResult`）
  - 元の名前の表示 `Ov_Player0`〜`3` は Collapsed にした。
  - 各行に `Img_Name0`〜`3`（x 600〜834、行の中心 ±45）と `Img_CPU0`〜`3`（x 846〜994、行の中心 ±28、最初は不透明度 0）を置いた。
  - 行の中心の Y
    - レース：366 / 538 / 713 / 892
    - 下水道管：344.0 / 505.6 / 670.1 / 838.3（背景を縦 0.94 倍にした分を合わせた値）
  - 関数 `UpdateNameRow(Row, NameImg, CpuImg)` を Tick の最初で4回呼ぶ。
    - その行の順位のプレイヤー p を `FinalRanks` から探し、`NameTextures[p]` を貼る。
    - p が人間の人数以上なら CPU マークを出す。
    - 人間の人数は、レースは `NumHumanPlayers`、下水道管は `HumanPlayerCount`。
    - `FinalRanks` の数え方は、レースは 0 始まり、下水道管は 1 始まり。
  - 画像：`11-1_race_result_names_1p.png`、`11-1_pipe_result_names_1p.png`（どちらも人間1人）
- **2. ゴールしたときの順位**（`WBP_GoalCelebration`）
  - `Text_Rank` は Collapsed にした。
  - `SB_Rank`（ScaleBox、ScaleToFit・Both）と、その子の `Img_Rank`（308×180）を置いた。
  - `ShowGoalCelebration` の最初で `RankTextures[Clamp(Rank-1, 0, 3)]` を貼る（変数 `RankTextures` = `T_Race_GoalRank_1`〜`4`）。
  - **範囲を変えた：アンカーの最大 Y を 0.42 → 0.38 にした。** 最小 (0.35, 0.25)、最大 (0.65, 0.38)。
    - ゴールの表示（`Image_Logo`）の「GOAL!」の文字の上端が、区画の高さの約 0.395 にあった（4人の分割画面で実測）。
    - そこから 8px 上（区画の高さ 540px で約 0.015）なので 0.38。
    - 表示の後ろの放射状の光は、区画の約 0.20 から描かれるので、指定の範囲全体と重なる。そのため、光ではなく「GOAL!」の文字の上端を基準にした。
    - 最初はテクスチャの不透明な部分の上端から計算して 0.355 にしたが、画面では小さすぎたので、画面での実測に合わせて直した。
  - 出し方・消し方のアニメーションは、`Text_Rank` 単独ではなくウィジェット全体（`RootCanvas`）にかかっていた。そのため `SB_Rank` も同じように出て消え、付け替えは必要なかった。
  - 結果画面が出ている間の隠す処理（前回の【8】）は、ウィジェットごと Collapsed にするので、`SB_Rank` にも効く。
  - 画像：`11-2_goal_rank_4p.png`（人間4人）
    - 撮影のため、ゴールしていない状態で `ShowGoalCelebration` を直接呼び、表示を強制した。
- **3. 重機選択画面の「取った人」**（`WBP_Draft`）
  - `Txt_DraftTaken0`〜`3` は Collapsed にした。
  - `Img_DraftTaken0`〜`3`（146×56、上端 y416、各重機の中心 X 258 / 752 / 1202 / 1667 に中央揃え）を置いた。
  - `UpdateMachine` の最後で、次の2つを行う。
    - `NameTextures[max(取った人, 0)]` を貼る。
    - 取った人がいれば不透明度 1、いなければ 0 にする。
  - 画像：`11-3_draft_taken_4p.png`（人間4人。4P・1P・3P が取った状態）

### 【12】朝に確認への回答
- (17)（泥のロードローラーを「ふつう」）と (19)（結果画面の縦 0.94 倍）は、前回の変更のまま。
- **(18) 直線コースの障害物**（`Tools/Race/obstacle_scale_v2.py` → `Saved/race_course/obstacle_scale_v2.json`、`Lvl_RaceTest` に反映して保存）
  - 決め方
    - 元の大きさ（`obstacles_0927.json`）で壁とのすき間が 804 未満のものを、壁につけた（すき間 0）。
    - そのうえで、どの列でも、すき間が 0 か 804 以上になる最大の倍率 k（2 まで）を求めた。列は、道に沿って重なる障害物をひとまとめにしたもの。
    - 当たり判定の箱の相対位置も計算に入れた。
    - 大きさは、元の大きさ × k で設定した。
  - アスファルト：**k = 1.76 → 2.0**
    - `Crack_5800_900` を +428.8 動かした（中心からの横位置 2228.8）。対応する `AvoidHint_Asphalt_5800_900` も 2228.8 に合わせた。
    - `Crack_7800_-900` を −428.8 動かした（−2228.8）。`AvoidHint_Asphalt_7800_-900` も合わせた。
  - 雪：**k = 1.12（変わらず）**
    - x 3000 と x 9600 の列の障害物どうしのすき間（829.8・807.4）で、これ以上大きくできない。
    - `Obstacle_Snow_03` を +384.5 動かした（2184.5）。`AvoidHint_Snow_7` も合わせた。
    - `Obstacle_Snow_05` を −377.5 動かした（−2177.5）。`AvoidHint_Snow_8` も合わせた。
  - 列ごとのすき間（左の壁から順）
    - アスファルト：[1628.8, 857.6, 1628.8]、[1628.8, 2828.8]、[4457.6, 0]、[0, 2486.4, 1628.8]、[1628.8, 857.6, 1628.8]
    - 雪：[1644.1, 829.8, 1585.7]、[1618, 2818]、[4369, 0]、[0, 2326, 1571.1]、[1584.3, 807.4, 1623.1]
- **(20) S字の天井**
  - **前回の報告（「内側の面が描かれず、空が見えている」）は誤りだった。** S字の天井は描かれていて、直線コースの天井と同じ見た目になっている。直す必要は無かったので、変更していない。
  - 確かめ方：エディタで、同じ位置・同じ向きから、天井のスプラインメッシュを表示したときと隠したときを比べた。
    - 表示：暗い紺色に、雲の形のぼやけた模様（`12-20_ceiling_S_mud_inside.png`）
    - 隠す：明るい空と白い雲（`12-20_ceiling_S_mud_hidden.png`）
  - 直線コースの天井 `Arch_Asphalt` も中から見ると同じ暗い紺色と雲の模様だった（`12-20_ceiling_straight.png`、砂利の S字は `12-20_ceiling_S_gravel.png`）。
    - `MI_Wall` の内側に空が映り込んでいるため、空のように見えていた。前回はこれを空そのものと見誤った。
    - PIE のデバッグカメラでも、天井の面（法線は下向き＝内向き）に当たることを確認した。
  - 直線コースとの違い（見た目には影響していない）

    | | 直線コース | S字 |
    |---|---|---|
    | 作り | StaticMeshComponent 1個（Static、X スケール 15.1） | `BP_RaceCourse` の SplineMeshComponent 50個（Movable） |
    | 共通 | メッシュ `SM_RaceArch_1000`（Nanite 有効）、マテリアル `MI_Wall`（片面）、影を落とさない | 同左 |

  - Nanite を使わない経路（`r.Nanite.AllowSplineMeshes 0`）で黒くなる件
    - 今回エディタで切り替えたところ、黒い表示は出なかった（リアルタイム描画でないビューポートなので、確かではない）。
    - 原因は確かめられていない。考えられるのは、スプラインメッシュの変形が距離フィールドに反映されず、Lumen の影が変形前の形で計算されること。
    - 今の設定（Nanite のスプラインメッシュ有効、プロジェクトの既定値）では関係しない。Nanite が使えない環境で問題になった場合の案は2つ。
      - 天井を、曲線に沿って回した静的メッシュの区間で作る。
      - 天井の部品だけ距離フィールドの影響を切る（`affect_distance_field_lighting` を false）。
  - 両面表示を試すために `/Game/Materials/Test/MI_Wall_TwoSidedTest` を作った。どこにも使っていないので、消してよい。
  - 天井を空の映り込みの無い灰色にしたい場合は、`MI_Wall` の反射を弱めることになる。見た目の判断が要るので、変えていない。

### 【13】取られた重機で決定を押したときに名札を揺らす
- `BP_GS_Race` に変数 `RejectMachine`（int、既定 −1）と `RejectTime`（float、既定 −100）を追加した。
- `ConfirmPick` の「その重機がまだ取られていないか」の分岐の else に、次を追加した。
  - `RejectMachine = CursorIndex`
  - `RejectTime = GetRealTimeSeconds`
- `WBP_Draft.UpdateMachine` の最後で、次を行う。
  - 経過時間 e = 今 − `RejectTime` を求める。
  - この重機が `RejectMachine` で、かつ e < 0.3 秒のあいだ、名札（`NameImg`）を横に `sin(e·62.83)·(0.3−e)·26.67` px 動かす（`SetRenderTranslation`）。10Hz で、最初は ±8px、0.3 秒で 0 になる。
  - それ以外のときは 0。
  - 音は鳴らさない。
  - 時間は実時間（GetRealTimeSeconds）なので、時間の遅れや速さの影響を受けない。
- 確認（PIE、人間4人）
  - 取られた重機にカーソルを置き、手番のプレイヤーで `ConfirmPick` を直接呼んだ。
  - `RejectMachine` が入り、選択は変わらなかった。
  - 名札の横位置を毎フレーム記録した結果、+7.3 → −6.0 → +4.7 → … と揺れ、0.30 秒で 0 に戻った。
  - 手番でないプレイヤーの決定では揺れない（最初の分岐で止まる）。

### 変えたアセット
- `/Game/UI/WBP_RaceResult`
- `/Game/MiniGames/PipeCleaner/UI/WBP_PipeCleanerResult`
- `/Game/UI/WBP_GoalCelebration`
- `/Game/UI/WBP_Draft`
- `/Game/Blueprints/BP_GS_Race`
- `/Game/Maps/Lvl_RaceTest`（障害物4個とその AvoidHint、アスファルトの障害物の大きさ）
- テクスチャ9枚（上記）
- テスト用 `/Game/Materials/Test/MI_Wall_TwoSidedTest`（未使用）
- `Tools/Race/obstacle_scale_v2.py`（新規）

### 未確認
1. 名札の揺れを、実際のキーボード・パッドの決定ボタンで押したとき（`ConfirmPick` を直接呼んで確かめた）。
2. ゴール順位の画像が、実際にゴールしたときの流れで出て消えること（`ShowGoalCelebration` を直接呼び、表示を強制して撮った）。人間2〜3人の分割画面での大きさ。
3. 結果画面の名前と CPU マークが、実際のレース・下水道管の終わりから出た画面で正しいこと（ウィジェットを直接出し、順位は手で入れた）。人間2〜3人のときの CPU マーク。
4. 大きくした障害物（アスファルト k=2.0）と壁につけた4個で、CPU の走り方と当たり判定に問題が無いこと（走らせていない）。
5. S字の天井の、レース中のカメラからの見え方（エディタと PIE のデバッグカメラで確認）。Nanite が使えない環境での見え方。

## 0.86 直近の作業（2026-09-27 昼）: 朝の依頼【1】〜【10】（重機選択 UI・分割画面・合計点・下水道管のカウントダウンと共通 HUD・障害物・豆知識・ゴール順位の文字・調査・汚れの配置と波）

確認はコンパイルと、各画面のスクリーンショット1枚だけ（依頼のとおり）。動作は「未確認」の節にまとめた。画像は `Saved/MinigameUI_Screens/`。

### 【1】重機選択画面（`WBP_Draft`）
- 旧表示 `MainBox`（`TxtHeader`・`Txt0`〜`Txt3`）を Collapsed。
- 置いたもの（位置は 1920×1080 の設計値。アンカーは上中央 (0.5, 0) なので、16:9 の3D画面に合わせて左右の黒帯の内側に来る）

| 部品 | 位置・大きさ | 内容 |
|---|---|---|
| `Img_TurnBanner` | x690 y40 540×180 | `T_Draft_Turn_1P`〜`4P`（`PickOrder[CurrentTurn]` で切り替え） |
| `Img_DraftName0`〜`3` | 各重機の中心 X（258 / 752 / 1202 / 1667）に中央揃え、y230、350×80 | `T_Draft_Name_*`（0 ダンプ、1 ホイールローダー、2 ブルドーザー、3 ロードローラー） |
| `Img_DraftAff0`〜`3` | プレートの下 8px、横中央、119×100 | 相性のバッジ（`T_Race_Affinity_Good/Normal/Bad`） |
| `Txt_DraftTaken0`〜`3` | バッジの下 4px（y422）、中心 ±80、高さ 44、30pt、縁取り3 | 取った人「1P」〜「4P」をプレイヤーの色で（取られていなければ空） |
| `Img_DraftCursor` | 選択中のプレートの左 8px、64×64 | `T_Draft_Cursor`。振れ幅 ±6.5px（計13px）、周期1秒で左右に揺れる |
| `Img_DraftTime` / `Txt_DraftTime` | x1250 y70 339×120 / x1413 y100 76×55 | `T_HUD_TimeRemain` と残り秒 |

- 表示の更新：新しい関数 `UpdateMachine(Index, NameImg, AffImg, TakenTxt)`（1台分）と `UpdateTopUI`（帯・カーソル・時間・【3】の合計点）を、既存の Tick の `RefreshSlot`×4 の後に呼ぶ。取られた重機のプレートは色を 0.25 倍に暗くする。
- **◎○△ と相性の対応**：`RefreshSlot` の固定の表（路面ごとの4文字）で、◎ = いちばん速い（Good）、○ = ふつう（Normal）、△ = いちばん遅い（Bad）。
- **相性はどのコースに対するものか**：`BP_GS_Race.FieldSurface`＝これから走るレースのコース（`StartDraft` で次のレースのコースが入る）。
- **表と実際の速さの食い違い（1か所）**：泥のロードローラーは表では △ だが、`SpeedMul` は 0.78 で、いちばん遅いのはダンプトラック（0.72）。レース中の HUD の相性バッジ（`SpeedMul` の最速・最遅で決まる）と食い違うので、**バッジはレースの HUD と同じ決め方にした**（新しい変数 `AffinityCodes`、`Tools/UI/draft_ui.py` の `codes()` が `SpeedMul` から作る）。泥のロードローラーは「ふつう」と出る。
- **取られた重機は選べなくする**：「決定しても確定しない」方式にした。`BP_GS_Race.ConfirmPick` の最後の分岐と `ApplyPick` の間に `Branch(TakenByPlayer[CursorIndex] == -1)` を入れた。
  - 理由：今の選び方は、カーソルを %4 で回すだけ（`MoveCursor`）なので、飛ばす処理を入れるとループが要る。決定のときに1か所で確かめる方が変更が小さく、時間切れの自動選択と CPU は、もともと空きだけを選ぶ `BestFreeMachine` を使っている（CPU は変更不要だった）。
- 画像：`draft_h4_images.png`（人間4人。3P・4P が取った重機は暗くなり、下に「3P」「4P」）

### 【2】分割画面
- `BP_GS_Race.StartDraft` の先頭で `SetForceDisableSplitscreen(true)`、`EndDraft` の先頭で `false`。`EndDraft` は最後の人が選んだ直後（`ApplyPick` の中、レースが始まる前）に呼ばれる。
- ゲームパッドの入力はプレイヤーごとの `BP_RacePC`（Enhanced Input）が受けるので、分割をやめても変わらない（変更なし）。
- 画像：`draft_h4_images.png`（人間4人でも1画面）

### 【3】レースとレースの間の合計点
- 調べた結果：4台がゴールした（または時間切れ）フレームに `EndRound` → `NextRound` → `StartRound` → `StartDraft` と進み、次のレースの**重機選択画面**になる。ほかの画面は無い。
- 重機選択画面の下に `Pnl_Totals` と `WBP_PlayerPlate`×4（`DraftPlate0`〜`3`、x327 から 324 間隔、y950）。`UpdateTopUI` で `SetPlate(i, Points[i])`。2戦目以降（`Round > 0`）だけ表示（1戦目は透明）。CPU の点数も出る。
- 画像：`draft_h4_totals.png`（`Round` と `Points` を仮に書き換えて撮影）

### 【4】下水道管のカウントダウン
- **前回（§0.83）の報告の訂正**：`CloseIntro` の `bGameActive=true` のノードは実行の線につながっていない孤立ノードで、実際は `bIntroActive=false` → `bCountdownActive=true` → `CountdownRemaining=3` の順。Tick が 0 になったら `bCountdownActive=false`・`bGameActive=true`。**フラグは初めから仕様書 03 のとおりで、変更は不要だった**。ロボットは `bRoundActive = GS.bGameActive` のときだけ動き、残り時間も `bGameActive` の間だけ減る。
- **本当の問題**：カウントダウンのウィジェット `WBP_PipeCleanerCountdown` は、ゲーム開始時（イントロと同時）に作られる。GameMode は「ウィジェットがある かつ `bCountdownActive` が false」の間に `StartFlashTime`（0.8秒）を減らして消していたので、**イントロ中に消えていて、一度も見えていなかった**。
- 直したこと
  - `BP_GM_PipeCleaner`：消す条件に `NOT bIntroActive` を足した。`StartFlashTime` 0.8 → 2.0（レースのスタート表示 1.5秒＋フェード 0.5秒に合わせた）。
  - `WBP_PipeCleanerCountdown`：イントロ中は透明。数字をレースの `WBP_Countdown` と同じ（Roboto 180pt、縁取り12、中央より80上）に。「スタート！」の文字（`Txt_Go`、Collapsed）をレースと同じ画像 `T_Race_Start`（`Img_Start`、480×127）に替えた。長さ（3秒）はもともとレースと同じ。
- **音（`DoborokuAudioDirector`、コードを読んだだけ）**：スタート音は `bIntroActive` が false になった瞬間（イントロを閉じたとき）に鳴る。これは前から同じで、カウントダウンの始まり。つまり「スタート！」の表示より3秒早く鳴る（前もカウントダウンが見えなかっただけで、同じ3秒前だった）。得点音・結果の曲の切り替えのタイミングは変わらない。

### 【5】下水道管の右上の文字
- 新しい `WBP_PipeCleanerCommonHUD`（全員共通、`BP_GM_PipeCleaner` がカウントダウンのウィジェットの直後に作って AddToViewport、ZOrder 5）
  - `Img_Time` x790 y24、`Txt_TimeRemain` x953 y54（仕様書 03）
  - `Txt_Dirt`「よごれ N こ」x790 y152 339×44（時間の札と横の中心をそろえた）
  - イントロ中と結果が出たあとは透明。
- `WBP_PipeCleanerHUD`：`Txt_Time`・`Txt_Dirt`・順位表 `Txt_P1`〜`Txt_P4` を Collapsed。結果画面の順位は今までどおり。
- 画像：`pipe_h4_start_commonhud.png`（人間4人、「スタート！」と共通の残り時間・よごれの数）

### 【6】障害物
- (a) 直線コース。障害物の位置と数はそのまま、アクターの大きさを倍率で変えた。
  - **倍率：アスファルト 1.76、雪 1.12**。
  - いちばん幅の広い重機はブルドーザー（見た目の幅 402。当たり判定の箱は4台とも幅 300）で、その2台分 804 を条件にした。
  - **もともと 804 未満の壁ぎわのすき間がある**：アスファルト 514×2 か所、雪 408・401。位置を変えないと広げられないので、ここは除いて「もともと 804 以上あるすき間が 804 未満にならない」範囲で最大の倍率にした。
  - 上限の理由：アスファルトは前後 400 しか離れていない2列（x=7287 / 7687）が、1.76 を超えると前後で重なる。雪はもともと大きい障害物（幅約 400）どうしのすき間 849 / 869 が 804 に達する。
  - 倍率を掛けたあとのすき間：アスファルトは 1649 / 899 / 2849 / 4049 と、壁ぎわ 449。雪は 830 / 807 など、壁ぎわ 385 / 377。
  - 計算：`Tools/Race/obstacle_scale.py`。変更前の値：`Saved/race_course/obstacles_0927.json`。
- (b) S字（泥・砂利）。道具は `Tools/Race/s_obstacles_v2.py`、変更前の値は `Saved/race_course/s_obst_v2_backup.json`。
  - 2か所の列：作業3の案 C（岩3個×4.21、外側のすき間 1800、ヒントは車の中心 X=800 で −1500、5300 で +800、7200 で +1500）。
  - 足した岩：3個（×2.5）。どれも壁にぴったりつけた（すき間なし）。
    - x=1600：+Y の壁。CPU の目標は −1500。
    - x=6500：−Y の壁。CPU の目標は +800。
    - x=10500：−Y の壁。CPU の目標は +1500。
    - どれも、そのとき CPU が向かっている側の反対側なので、進路を変えずに通れる。
  - 足した岩のヒント：それぞれの手前に、そのときと同じ目標値のヒントを置いた（中心 x=1500 で −1500、6250 で +800、10200 で +1500）。
  - 岩は各コース14個 → 9個（5個削除）、ヒントは3個 → 6個（3個複製）。
  - `Tools/Race/course_s_items.py` の `HINTS` は古い値のまま。今の配置の元は `s_obstacles_v2.py`。

### 【7】下水道管の結果画面の豆知識
- 右側の札 `Pnl_Trivia` を Collapsed。`Txt_Trivia` をレースの `TxtMsg` と同じ文字の設定にし、画面の下の中央に置いた（24pt、濃い茶色、中央揃え、y920〜1076）。
- 文章は指示の2行。ふりがなは今と同じく、下水道管・有毒・危険に付けた。
- 2行（約157px）が入らなかったので、背景 `Img_ResultBG` を縦に 0.94 倍（高さ 1015、上端はそのまま）にして、順位の行を約 58px 上に詰めた。
  - 行の部品（`Ov_*`・`Img_Lot*`）のアンカーも 0.94 倍。
  - 下にできた帯は、同じ画像を全画面で後ろに敷いた `Img_BGBottom` の地面の部分で埋めた。
  - 看板のふりがなは切れていない。
- 画像：`pipe_result_trivia.png`（1回目の `pipe_result_trivia_v1.png` は看板が切れていたので直した）

### 【8】レースの結果画面に残るゴール順位の文字
- 部品：`WBP_GoalCelebration` の `Text_Rank`（「1い」〜「4い」、64pt、アンカー (0.40, 0.20)〜(0.60, 0.30)。その人の分割画面の中の、上中央）。
- 表示時間：ポップイン 0.2秒 → 保持 1.5秒 → フェード 0.5秒。ゴールした車ごと・プレイヤーの画面ごとに出る。
- 同じ場所に出るほかの文字：`Text_Timeout`「じかんぎれ」（48pt、(0.25, 0.38)〜(0.75, 0.56)）。ほかに画像 `Image_Light`・`Image_FlagL/R`・`Image_Logo` も同じウィジェットにある。
- 直したこと：`WBP_RaceResult` の Tick の最後で、`GetAllWidgetsOfClass(WBP_GoalCelebration)` をすべて Collapsed にする。
- 画像：`race_result_after.png`（ゴール演出が残っている状態は作っていない）

### 【9】調査（直していない）
- (a) 同点でもくじが使われなかった理由：`BP_GS_Race.ComputeFinalRanks` の順番が、合計点 → **最後のレースの着順** → くじ だから（仕様書 04 §4.4 のとおり）。最後のレースで全員に着順が付けば（時間切れでも着順は付く）くじは使われず、バッジも出ない。3P・1P・4P の順は、最後のレースの着順。
- (b) 天井が黒い
  - 泥も同じ状態。S字の天井は `BP_RaceCourse` がアーチのメッシュ `SM_RaceArch_1000`（Nanite 有効）をスプラインメッシュとして 50 個並べたもので、**内側の面が描かれない**。そのため空（上の方は暗い紺色）が見えている。
  - エディタでも PIE でも、泥・砂利とも中から見ると空が見える。上から見ると天井はある。
  - `r.Nanite.AllowSplineMeshes 0` にすると天井は描かれるが、真っ黒で縞模様になる（光の当たり方もおかしい）。
  - 直線コースは同じメッシュを普通の形で置いているので、灰色に見える。
  - 画像：`ceiling_mud_pie.png`・`ceiling_gravel_pie.png`・`ceiling_mud_nanite_spline_off.png`・`ceiling_mud_from_above.png`
  - 直すなら：Nanite を切ったアーチの複製を S字用にし、法線／向きを確かめる。または両面のマテリアルにする。

### 【10】下水道管の汚れと波
- 制限時間：60秒（`RemainingTime` の既定値）。30秒を超えるので波を作った。30秒はカウントダウンのあとから数える（`RemainingTime` が 30 になったとき）。
- 区間の分け方（`BP_GS_PipeCleaner` の `SecX0/X1/Y0/Y1/SecCols/SecRows`）
  - 本管：x700〜12500 を6等分（1区間 1967）、y −950〜950、升目 4×2。
  - 枝管：x=3150（+Y）・6300（−Y）・9450（+Y）の3本。各 x±600、y 1750〜4450（長さ 2700）、升目 2×12。
- 汚れの数と点数

| | 前 | 後 |
|---|---|---|
| 全体 | 122個・252点 | 117個（−4%）・252点（±0%） |
| 種類 | 油44・土砂40・ごみ26・木の根12 | 油45・土砂42・ごみ15・木の根15 |
| 本管 | 東西で26点差 | 各区間 17点（木の根1・油3・土砂3・ごみ1）、東西 51点ずつ |
| 枝管 | 各 32点 | 各 50点（木の根3・油9・土砂8・ごみ3） |

  - 枝管の長さあたりの点数は本管の 2.14 倍。種類の割合（点数）の本管と枝管の差は最大 1.6 ポイント。
  - レベルでは、木の根 +3・油 +1・土砂 +2 を複製し、ごみ 11 個を削除した。汚れに `SectionIndex`・`CellIndex`（インスタンスで編集可能）を振った。
- 置き方（毎ゲーム）
  - `CloseIntro` の最後で `LayoutAllDirt`。区間ごとに升目の割り当てをランダムにずらし（`SecShift`）、`PlaceDirt` が升目の中でランダムな点を選ぶ（余白 80）。
  - ロボットから 600 以上離れた点が出るまで、20回ランダム＋升目の四隅4点を試し、いちばん遠い点を使う。
  - スタートのロボットが区間 0・5 の升目の境目に乗っているので、形の上で 700 は無理だった（届く最大が約 660）。そのため 600 にした。300回の試算で最短 598。
  - 壁の中・ロボットが入れない所には置かない（すべて床の上、z=0）。油の「壁に貼り付いた」置き方は無くなった。
- スタート位置から、いちばん近い枝管の入口（本管の壁 y=±1250）までの距離
  - 1P (1200, −600)：2688（x=3150 の枝管）
  - 2P (11400, −600)：2688（x=9450）
  - 3P (1200, 600)：2055（x=3150）
  - 4P (11400, 600)：2055（x=9450）
  - 3P・4P の方が 633 近い。
- 上から見た図：`Saved/race_course/pipe_dirt_v2.png`（レベルに置いた最初の配置＝この図。作成は `Tools/Race/pipe_dirt_v2.py`）
- 波（`BP_GS_PipeCleaner.UpdateWave`、Tick で残り時間が 0 より大きい間）
  - 残り 33秒：`WavePhase=1`。共通 HUD に「なみがくるぞ！」（`Txt_WaveWarn`、72pt）。
  - 残り 30秒：`WavePhase=2`。残っている汚れをすべて `bRelocating=true`（`TryRemove` で取れない）。
  - 3秒後：`WavePhase=3`。`LayoutAllDirt`（新しい升目の割り当てと点）で置き直し、`bRelocating=false`。`ResetCPUGoals`（`CPUGoal` を空、`CPUThinkTimer=0`）。
  - 数と点数は変えない（`RemainingDirtCount`・`PlayerScores` には触れていない）。
- 波の見た目：新しい `/Game/MiniGames/PipeCleaner/Wave/BP_PipeWave`（盛り上がり＝球 800×2500×500、後ろの水面＝箱 3000×2400）と `M_PipeWave`（半透明・Unlit・水色、Brightness 2、Opacity 0.45＋フレネル）。
  - `WavePhase=2` の間だけ表示し、x=12700 → 500 へ3秒で通る。
  - BeginPlay で当たり判定を切るので、ロボットは押されない。レベルに1個（`PipeWave`）置いた。
- 音：付けていない。付けるなら `UpdateWave` で `WavePhase` が 1 になるとき（予告）と 2 になるとき（波）。または `BP_PipeWave` が表示された瞬間。
- CPU：`CPUPickGoal` の比較を「距離」から「距離 ÷ 汚れの点数」に変えた。木の根（6点）の多い枝管にも向かう。移動は今までどおりナビメッシュの経路（`FindPathToLocationSynchronously`）。波のあとは `ResetCPUGoals` で選び直す。
- 画像（波のあとまで進めた PIE）：波は `WavePhase=3` まで進んだ（データで確認）。波が通る様子は撮っていない。

### 未確認（あとで本体担当と一緒に確かめること）
1. 【1】人間が実際に取られた重機でボタンを押したとき、何も起きないことが分かるか（音や表示の反応は無い）。カーソルの揺れの見た目。
2. 【2】分割をやめている間の、2〜4P のゲームパッドでの選択。
3. 【3】実際に2戦目以降に入ったときの合計点の表示（今回は値を書き換えて撮った）。
4. 【4】カウントダウンの 3・2・1 の数字の見た目（撮れたのは「スタート！」だけ）。
5. 【6】大きくした障害物で、CPU が詰まらないか（直線コースのヒントは変えていない）。S字の新しい列と足した岩での CPU の走り。
6. 【8】ゴール演出が出ている最中に結果画面が開いたとき、本当に消えるか。
7. 【10】波の見た目（明るさ・大きさ）。予告の文字。波のあとの汚れの位置、CPU の向かい直し、波の間に取れないこと。
8. 【10】CPU が枝管の奥まで入れるか（ナビメッシュが枝管の床にあるか）。
9. 【10】時間の倍率を 12 倍にすると CPU が1つも取れなかった（4倍では取れた）。テストで早回しするときは 4 倍以下にすること。

### 朝に確認してほしいこと（追加分）
17. 【1】泥のロードローラーの相性を、レースの HUD に合わせて「ふつう」にした（元の表は △）。これでよいか。
18. 【6】直線コースの壁ぎわのすき間（アスファルト 514→449、雪 408→385・401→377）は、重機2台分より狭い。位置を動かして壁につけるか、今のままでよいか。
19. 【7】結果画面の背景を縦に 0.94 倍にした（少しつぶれて見える）。この方法でよいか。
20. 【9b】S字の天井の直し方（Nanite を切った複製にする／両面マテリアルにする、など）。

### 変更したアセット
- 【1】【3】`/Game/UI/WBP_Draft`（部品の追加、`MainBox` の Collapsed、関数 `UpdateMachine`・`UpdateTopUI`、変数 `AffinityCodes`・`PlayerColors`・`CursorOffsetX`・`AffinityTextures`・`TurnTextures`）、`/Game/Blueprints/BP_GS_Race`（`ConfirmPick`・`StartDraft`・`EndDraft`）
- 【4】`WBP_PipeCleanerCountdown`、`BP_GM_PipeCleaner`
- 【5】新規 `WBP_PipeCleanerCommonHUD`、`WBP_PipeCleanerHUD`、`BP_GM_PipeCleaner`
- 【6】`/Game/Maps/Lvl_RaceTest`（障害物の倍率、S字の岩・ヒント）
- 【7】`WBP_PipeCleanerResult`
- 【8】`/Game/UI/WBP_RaceResult`
- 【10】`BP_GS_PipeCleaner`（変数・関数 `MinRobotDist`・`PlaceDirt`・`LayoutAllDirt`・`SetDirtRelocating`・`UpdateWave`・`ResetCPUGoals`、`CloseIntro`・Tick）、`BP_Dirt_Base`（変数、`TryRemove`）、`BP_CleanerRobot`（`CPUPickGoal`）、新規 `Wave/BP_PipeWave`・`Wave/M_PipeWave`、`WBP_PipeCleanerCommonHUD`（`Txt_WaveWarn`）、`/Game/MiniGames/PipeCleaner/Maps/Lvl_PipeCleaner`（汚れ・`PipeWave`）
- 道具：`Tools/UI/draft_ui.py`、`Tools/Race/obstacle_scale.py`、`s_obstacles_v2.py`、`pipe_dirt_v2.py`

## 0.85 直近の作業（2026-09-27 夜・8）: 作業9 通しプレイ5回（何も直していない）

### やり方
- 道具：`Tools/Test/playtest.py`（`autoplay.py` を土台にした自動プレイ）。状況は `Saved/playtest_batch.json`、表示は `python Tools/Test/pt_show.py` / `pt_res.py <番号>`。
- **入力の方法**
  - 盤面で人間がする操作（ゲーム開始の説明、サイコロを振る・止める、移動の確定、マスの説明、建設・防災メニュー、クイズ）は、`InputService.inject_key` でゲームパッドの A ボタン（クイズは十字キーでずらしてから A）を押した。
  - 押して 3秒たっても進まないときだけ、そのボタンが呼ぶ関数を直接呼んだ（「直接呼び出し」として数えた）。
  - タイトル・モード選択・人数設定：ボタンのクリック処理を直接呼び、人数は開始後に `IsCPUPlayer` で設定した（autoplay と同じ）。
  - ミニゲームのイントロと結果：A ボタンの注入。
  - 重機選択：人間の番に十字キーと A を注入。
  - レースの人間の車と、下水道管の人間のロボット：CPU の運転に切り替えた（`bIsCPU` を true）。注入したキーは P1 にしか届かず、ハンドル操作もできないため。
- 速さ：盤面は時間 5倍、ミニゲームは 2倍。
- 7ターンモードで、4ラウンド目までに両方のミニゲームに入っていないときは、その番の人のサイコロの目を固定して、ミニゲームのマスに止めた（`DebugFixedDice`）。最後の2ラウンドでは固定しない（既知の停止を避けるため）。
- 60秒進まなければ「止まった」として記録する設定にした。

### 結果
| 試合 | モード・人間 | 結果画面まで | 時間 | ミニゲーム | 止まった | ログのエラー | ボタン注入 / 直接呼び出し |
|---|---|---|---|---|---|---|---|
| 1 | 7ターン・1人 | 到達 | 455秒 | 下水道管→レース→下水道管 | なし | なし | 49 / 0 |
| 2 | 7ターン・2人 | 到達 | 451秒 | レース→下水道管→レース（2回とも目を固定） | なし | なし | 84 / 2（メニュー1、重機選択1） |
| 3 | 7ターン・3人 | 到達 | 390秒 | 下水道管→レース（レースは目を固定） | なし | なし | 102 / 0 |
| 4 | 7ターン・4人 | 到達 | 539秒 | 下水道管→レース→下水道管→レース（2回は目を固定） | なし | なし | 147 / 18（メニュー3、重機選択15） |
| 5 | 通常・2人 | 到達 | 681秒 | 下水道管→レース を3回 | なし | なし | 109 / 10（メニュー1、重機選択9） |

- **既知の停止（7ターンの最終ラウンドで最後の人がミニゲームのマス）**：5試合とも起きなかった（最終ラウンドの最後の人がミニゲームのマスに止まらなかった）。
- **ミニゲームの報酬**（往復18回、1位 3点＋2コイン … 4位 なし）
  - ポイント（`MinigameBonusPoints`）：18回すべて正しかった。
  - コイン：6回、期待と違った（−3、−2、−2、+3、+3、−1）。この計測は「出る直前」と「戻って 2.5秒後（時間 5倍なので盤面の 12.5秒後）」の差なので、戻った直後の建設や防災でコインが動いた分が混ざる。ポイントが正しい上に差が建設の費用などと合うので、報酬の誤りとは判断していないが、確かめきれていない。
- **同点の決め方**：下水道管で 21点の2人が並んだ回は「先に届いた順」で、レースで 11点の3人が並んだ回は「最後のレースの着順」で決まり、どちらも仕様どおりだった（くじは使われなかった）。
- **結果画面の点数**：5試合 × 4人、全員「各行の和（安全・便利・発展・知識・ミニゲーム・のこりコイン）＋じゅんい」が合計と一致した。
- **止まらない音**：盤面で「駒が歩いていないのに足音が 2秒以上鳴っている」を毎秒調べた（試合4・5）。1回も無かった。ミニゲームから戻った 4秒後に足音が鳴っていたこと（試合2・3・5）は、その駒が実際に歩いていたため。
- **UIの重複・欠け**：通しプレイの中では見つからなかった（作業7で直した下水道管の結果画面を除く）。
- 結果画面のスクリーンショット：`Saved/Screenshots/WindowsEditor/playtest_2_result.png`（3Dのみ）、`ScreenShot00000.png`（試合3）、`ScreenShot00001.png`（試合4）、`ScreenShot00002.png`（試合5）

### 不具合の表
| 番号 | 場所 | 重さ(A/B/C) | 症状 | 何回中何回 | 再現手順 | 原因と思われる場所 |
|---|---|---|---|---|---|---|
| 1 | 最終結果画面（盤面側） | B | 各カードの上の「じゅんい +N」が、プレイヤー名（1P など）の文字に重なっている | UI付きで撮れた3回中3回（試合3・4・5） | 7ターンモードを最後まで遊ぶ → 結果画面 | `UDoborokuResultPanelExtras` の RankBonus の文字の位置（ヘッダーの名前と同じ高さ） |
| 2 | 最終結果画面の3Dの表彰台（盤面側） | B | 3位の台のキャラクターが背中を向けている（緑・青・黄、色によらない） | はっきり写った3回中3回（試合2 緑、試合4 緑、試合5 黄。試合3 の青もたぶん同じ） | 同上 | 3位用の結果アニメーション（`PlayResultAnimation` に渡す3位のアニメ）か、3位の台のキャラクターの向き。`L_Result` |
| 3 | 下水道管 | C | 全員 CPU だと、毎回ほぼ同じ点数・同じ順位になる（[16,21,13,23]、4P 1位・3P 最下位） | 9回中8回（残り1回も順位は同じ） | 人間のロボットを CPU にして遊ぶ | CPU の動きに乱数が無いことと、スタート位置による汚れの偏り（作業6：西113点・東139点） |
| 4 | 盤面の建設・防災メニュー | C | A ボタンを押しても決まらず、3秒たっても開いたままのことがある | 27回中5回 | 人間の番に建設・防災のマスに止まり、A を押す | 未確認。最初に選ばれている項目が、コイン不足などで選べないものの可能性 |
| 5 | レース（効果音） | C | 時間切れのとき、ゴール音が鳴る | コードを読んで確認（作業8） | レースで時間切れにする | `UDoborokuAudioDirector::WatchMinigame` が `FinishOrder` の増加をゴールと見なす。時間切れの `ForceFinishRemaining` も `FinishOrder` を増やす |
| 6 | 下水道管の HUD | B | 右上の「のこり N びょう」「よごれ N こ」が、右側のプレート（人間4人のときの 2P・4P）に重なる | 4人のとき毎回 | 人間4人で下水道管 | `WBP_PipeCleanerHUD` の `Txt_Time` / `Txt_Dirt`（作業7の朝に確認 14） |
| 7 | 下水道管 | C | カウントダウンが無く、イントロを閉じた瞬間に始まる | 毎回 | 下水道管のイントロを閉じる | `BP_GS_PipeCleaner.CloseIntro` が `bGameActive` と `bCountdownActive` を同時に true にする（作業7の朝に確認 13） |

- テスト側の制約（不具合ではない）：P2〜P4 の重機選択は、注入したキー（P1 のパッド）では選べず、選択の制限時間による自動選択で決まった。

### 変更したアセット（作業9）
- なし（ゲームには手を入れていない）
- テスト用の道具（新規）：`Tools/Test/playtest.py`, `pt_show.py`, `pt_wait.py`, `pt_res.py`

## 0.84 直近の作業（2026-09-27 夜・7）: 作業8 ミニゲームの効果音を入れる場所の調査（変更なし）

### いま音を鳴らしている仕組み
- ミニゲームの Blueprint は**音を1つも鳴らしていない**（音のノードも、音のアセットへの参照も無い）。
- 鳴っている音はすべて C++ の `UDoborokuAudioDirector`（`Source/doboroku_dev/DoborokuAudioDirector.cpp`、GameInstanceSubsystem）が、毎フレーム GameState を読んで鳴らしている。すべて 2D の音（`PlaySound2D` と BGM 用の AudioComponent 1つ）。
  - BGM：`レースゲームBGM`（レースと下水道管の両方で同じ曲）。結果が出たら `ミニゲーム結果発表_BGM` に切り替え（レース `ResultActive`、下水道管 `bResultsFinalized`）。
  - スタート音 `レースゲーム_開始ボタン`：イントロが閉じたとき（レース `IntroActive`、下水道管 `bIntroActive` が false になった瞬間）。
  - ゴール音 `レースゴール`：レースの `FinishOrder` の人数が増えたとき。
  - 得点音 `得点音`：下水道管の `PlayerScores` の合計が増えたとき（盤面の得点ポップアップも同じ音を使う）。
  - 同じ種類の音は 0.25秒に1回まで（`PlaySE` の間引き）。
- 使われていない音：`/Game/MiniGames/racegame/sound/gorl/下水道_最低得点`（どこからも参照されていない）。

### 場面ごとの一覧
| ミニゲーム | 場面 | 処理の場所 | 全員共通/プレイヤーごと | 今鳴っている音 |
|---|---|---|---|---|
| レース | カウントダウン（3・2・1） | `BP_GM_RaceTest.HandleCountdownTick`（毎フレーム。`Ceil` した数字が変わった所で `SetText`） | 全員共通 | なし |
| レース | スタート | 同じ関数の終わり（`SetAllVehiclesInputEnabled` → 全車両の `ShowCaption("スタート")`） | 全員共通（表示はプレイヤーごと） | なし（※下の注意1） |
| レース | ゴール | `BP_GoalTrigger` の GoalBox の重なり → `BP_GS_Race.RegisterFinish`、車両の `ShowGoalCelebration` | プレイヤーごと（1台ずつ） | `レースゴール`（C++、FinishOrder の増加） |
| レース | 障害物・壁への衝突 | **処理が無い**。車両 `BP_VehicleBase` に Event Hit / OnComponentHit が無い。`BP_RaceObstacle` の ActorBeginOverlap は空 | プレイヤーごと | なし |
| レース | 車両どうしの衝突 | 同上（処理が無い） | プレイヤーごと（2台） | なし |
| レース | 時間切れ | `BP_GS_Race.TickRace`（残り 0）→ `BP_GM_RaceTest.ForceFinishRemaining`（残った車を順に `RegisterFinish`） | 全員共通 | `レースゴール`が1回鳴る（※注意2） |
| レース | レースの切り替え | `BP_GM_RaceTest.EndRound` → `BP_GS_Race.NextRound` → `StartRound` | 全員共通 | なし |
| レース | 重機を選ぶ | カーソル `BP_GS_Race.MoveCursor`、決定 `ConfirmPick`（人間）／`AutoPickForCurrent`（CPU）→ `ApplyPick` | 全員共通（選ぶのは順番に1人ずつ） | なし |
| レース | リザルト | `BP_GS_Race.ShowResult`（`ResultActive`） | 全員共通 | `ミニゲーム結果発表_BGM`（C++） |
| 下水道管 | カウントダウン | **無い**。`BP_GS_PipeCleaner.CloseIntro` が `bGameActive` と `bCountdownActive` を同時に true にし、すぐに残り時間が減り始める（作業7の朝に確認 13） | 全員共通 | なし |
| 下水道管 | スタート | `BP_GS_PipeCleaner.CloseIntro`（ロボットの入力から呼ばれる） | 全員共通 | `レースゲーム_開始ボタン`（C++） |
| 下水道管 | そうじ中（押しっぱなし） | `BP_CleanerRobot` の Tick（`bCleaning` → `CleanProgress` を増やす → `BP_Dirt_Base.ReportProgress`）。人間は `IA_Clean` で、CPU は Tick で `bCleanHeld` を立て、どちらもこの同じ処理を通る | プレイヤーごと | なし |
| 下水道管 | よごれを取った（種類別） | `BP_Dirt_Base.TryRemove(PlayerIndex)` → `AddScore` → `NotifyDirtRemoved`。種類は子クラス（`BP_Dirt_Sediment` / `Grease` / `Debris` / `Root`）で分かる | プレイヤーごと | `得点音`（C++、種類に関係なく同じ音） |
| 下水道管 | 時間切れ | `BP_GS_PipeCleaner` の Tick（`RemainingTime` が 0）→ `FinalizeRanks` | 全員共通 | なし（すぐ結果の BGM になる） |
| 下水道管 | リザルト | `bResultsFinalized` が true → `WBP_PipeCleanerResult` | 全員共通 | `ミニゲーム結果発表_BGM`（C++） |

### 分割画面で音が重なるおそれがある所
- 2D の音は画面の数に関係なく、呼んだ回数だけ鳴る。重なるのは「プレイヤーごとの物が、同じ瞬間にそろって同じ処理を呼ぶ」場合。
- **注意1：レースの「スタート」**。`ShowCaption` は全車両（CPU も含めて4台）に対して呼ばれる。ここ（車両や `WBP_RaceCaption`）にスタート音を付けると4回鳴る。音はカウントダウンの終わり（`HandleCountdownTick`、1回だけ通る）に付けること。
- **注意2：時間切れ**。`ForceFinishRemaining` が残った車を1フレームでまとめてゴールにするので、C++ はこれを「ゴール」と見て `レースゴール` を1回鳴らす（間引きで1回になる）。時間切れの音を別に作るなら、C++ のゴール判定から時間切れの分を外す必要がある。
- 注意3：プレイヤーごとの HUD（`WBP_RaceHUD`、`WBP_PipeCleanerHUD`）の Tick に音を付けると、人間の人数分だけ鳴る。HUD に付けてよいのは「その人だけの音」だが、2D の音は全員に聞こえる（左右や上下の画面ごとに聞き分けられない）。
- 3D の音（`PlaySoundAtLocation`、車両に付けた AudioComponent）は、分割画面では一番近いプレイヤーの位置で1回だけ聞こえるので、重ならない。

### ループの音（エンジン音・ロボットの走行音）を始める所と止める所
- **レースのエンジン音**：車両ごとに AudioComponent を付けるのがよい（3D）。
  - 始める：車両ができたとき（`BP_GM_RaceTest.SpawnVehicleForPlayer` の後、または `BP_VehicleBase` の BeginPlay）。音量と高さは Tick で速度に合わせる。
  - 止める：ゴールしたとき（`ShowGoalCelebration`、時間切れの `ForceFinishRemaining` もここを通る）。車両は `EndRound` で `Destroy` されるので、付けた AudioComponent も一緒に消える（止め忘れが起きない）。
- **下水道管のロボットの走行音**：ロボットごとに AudioComponent（3D）。
  - 始める：ロボットの Tick で速さがしきい値を超えたとき。
  - 止める：速さがしきい値を下回ったときと、`bGameActive` が false になったとき（ロボットはレベルに残るので、ここで止めないと結果画面の間も鳴り続ける）。
- **そうじ中の音**：ロボットの Tick で `bCleaning` が true の間。`TryRemove` の後と、`bGameActive` が false になったときに止める。

### 変更したアセット（作業8）
- なし（調査のみ）
- 調査用のスクリプト：`Tools/Audio/mini_se_scan.py`（新規、読むだけ）

## 0.83 直近の作業（2026-09-27 夜・6）: 作業7 下水道管の UI（仕様書 03・04の4章）

### 先に調べたこと
- **3つのフラグ**：`BP_GS_PipeCleaner.CloseIntro` は `bGameActive` と `bCountdownActive` を**両方** true にする。Tick は `bGameActive` の間ずっと `RemainingTime` を減らすので、カウントダウン用の分岐は通らない。仕様書の前提（カウントダウン中は bCountdownActive だけ true、終わってから bGameActive）と違う。
  → 指示どおり、**全員共通の残り時間の表示は作らなかった**（朝に確認 13）。プレイヤーごとの残り時間 `Txt_Time` は、そのまま表示している（いちど Collapsed にしたが、代わりの表示が無く残り時間がどこにも出なくなったので、元に戻した）。
- **ロボットの色**：`MI_RobotBody_P1〜P4` の TintColor は 赤・青・黄・緑。仕様どおりなので、プレートを作った。

### 作ったもの
- **ポイントプレート**（`WBP_PipeCleanerHUD`）：`Plate_L`（左上 24,24）と `Plate_R`（右上 −24,24）。中身はレースと同じ `WBP_PlayerPlate`。関数 `UpdatePlate` を Event Tick の先頭に入れ、自分の番号と `PlayerScores[自分]` を出す。左右は、自分の画面が全体の右半分にあるかで決める（レースと同じ）。
- **リザルト画面**（`WBP_PipeCleanerResult`）：背景 `T_MinigameResultBG`、4行（順位・プレイヤー表記・「N てん」）、くじバッジ。中身は `FinalRanks`（1始まりの順位）・`PlayerScores`・`DecidedByLot`・`HumanPlayerCount` から Tick で入れる。C++ の `ResultBoard` は Tick のたびに Collapsed にする（レースと同じ理由：自分で表示に戻るため）。
- **豆知識**（`Txt_Trivia`）：仕様書に決まりが無い。元の位置では1位〜4位の行に重なり、4位の下の余白（123px）にはルビ付き3行（約150px）が入らないので、行の右側（x 1508〜1892、y 330〜710）に白い半透明の札 `Pnl_Trivia` を敷き、その上に折り返して表示した（朝に確認 16）。

### 直した不具合（今回の作業中に見つけたもの）
- リザルトの1位の行が「0P 0てん」になり、2〜4位が1行ずつずれていた。`FinalRanks` は 1始まりなのに、行 r の検索に 0〜3 を渡していた。1〜4 に直した。

### 確かめたこと（PIE、盤面から `SaveStateForMinigame` → `Lvl_PipeCleaner`。道具 `Tools/Test/pipe_ui_test.py`）
| 人間 | プレート | リザルト |
|---|---|---|
| 1人 | 1P 赤、左上 | 修正前に行ずれを発見（上記）。修正後は2人・4人で確認 |
| 2人 | 上下の分割なので、1P・2P とも左上。色は赤・青 | 4P（CPU）21 / 3P（CPU）19 / 1P 0 くじ / 2P 0 くじ。`FinalRanks` [3,4,2,1] と一致。くじは同点の2人だけ |
| 4人 | 1P・3P 左上、2P・4P 右上。色は赤・青・黄・緑 | 全員 0点 → 4人ともくじ。順位は `FinalRanks` [4,1,3,2] と一致 |

画像：`Saved/MinigameUI_Screens/pipe_h1_play.png`, `pipe_h1_result_before_fix.png`, `pipe_h2_play.png`, `pipe_h2_result.png`, `pipe_h4_play.png`, `pipe_h4_result_lottery.png`

### Collapsed にしたもの（仕様書 04 §4.4）
- `WBP_PipeCleanerHUD`：`Txt_MyScore`（プレートと同じ内容）
- `WBP_PipeCleanerResult`：`ResultBoard`（C++ の旧結果）、`Img_BG`、`Pnl_Dim`、`Txt_Title`、`Txt_R1`〜`Txt_R4`
- 残した（指示どおり触っていない）：残りのよごれの数 `Txt_Dirt`、画面左下の 1P〜4P の順位表

### 朝に確認してほしいこと（追加分）
13. 下水道管のフラグの意味が仕様書と違う（上記）。全員共通の残り時間は作っていない。`CloseIntro` と Tick を仕様書に合わせて直すか、今の作りに合わせて共通の時間表示を作るか、決めてほしい。
14. 右上の `Txt_Time`「のこり N びょう」と `Txt_Dirt`「よごれ N こ」が、右側のプレート（人間4人のときの 2P・4P）に重なる。指示どおり触っていない。どこへ動かすか。
15. `Txt_MyScore`（自分の点数）はプレートと同じ内容なので Collapsed にした。これでよいか。
16. 豆知識をリザルトの右側の札に移した。この置き方でよいか（元の位置は行に重なっていた）。

### 変更したアセット（作業7）
- `/Game/MiniGames/PipeCleaner/UI/WBP_PipeCleanerHUD`（`Plate_L`・`Plate_R` を追加、関数 `UpdatePlate`、Event Tick の先頭に `UpdatePlate` を挿入、`Txt_MyScore` を Collapsed）
- `/Game/MiniGames/PipeCleaner/UI/WBP_PipeCleanerResult`（`Img_ResultBG`、`Ov_Rank0〜3`・`Ov_Player0〜3`・`Ov_Score0〜3`・`Img_Lot0〜3`・`Pnl_Trivia` を追加、`Txt_Trivia` の位置・大きさ・折り返し、Tick の表示処理、上記の Collapsed）
- `Tools/Test/pipe_ui_test.py`（新規・テスト用）

## 0.82 直近の作業（2026-09-27 夜・5）: 作業6 下水道管の改修の設計案（変更なし）

- 計算は `Tools/Race/pipe_plan.py`（ホスト側）。
- 上面図は `Saved/race_course/pipe_top.png`、断面図は `pipe_section.png`、汚れの一覧は `pipe_dirt.json`。

### 1. 管の天井を下げる
- **今のレベルを実測した値：**
  - 本管：内側の半径 1250（壁の板22枚の中心は 1300、板の厚さ 100）、管の中心の高さ 350、天井 1600。床は z=0 で、床の幅は ±1200。
  - 枝管：内側の半径 1000、中心の高さ 600、天井 1600、床の幅は ±800。
  - **以前に試算した値（本管 1250・350、枝管 1000・600）は、今のレベルとすでに同じ。** その値で作り直しても、変わるところは無い（→ 朝に確認 11）。
- 天井を実際に下げる場合の例として、床の幅を変えない最も低い形を計算した。床の端を通る半円で、本管は半径 1200・中心 0（天井 1200）、枝管は半径 800・中心 0（天井 800）。断面図の赤い線。
- **管の形を変えるときに直す必要があるもの（どの値にしても共通）：**
  1. `BP_PipeStraight`（Wall_00〜21）・`BP_PipeBranch`（Wall_00〜23）の壁の板の並び。板の位置・回転・幅を、新しい円周に合わせて置き直す。床 `Floor` の幅も合わせる。
  2. `BP_PipeJoint`（Seg_00〜13）の継ぎ目の輪。今は半径約1240に置いてある。
  3. `BP_Manhole` の開口部：
     - 本管側：`WallMainNeg/Pos_L/R/Top`。今は幅 ±1200・高さ 700 の四角い口で、その上の z 700〜1650 は壁。
     - 枝管側：`WallBranch_L/R/Top`。幅 ±850・高さ 1200。
     - 室の天井 `Ceil_*` は z 1650。管の天井を下げるなら、口の高さと室の天井も合わせる。
  4. 壁に付いた汚れ：油14個が z≈240 にあり、継ぎ目の横の壁面に置いてある。壁が内側へ寄ると、壁に埋まるか浮くので、置き直す。床の汚れ108個は z=0 なので影響しない。
  5. `BlockingWall_StartMargin`（x 550、高さ 2800、幅 2800）。天井より上に出るだけなので、実害は無い。
  6. NavMesh（`NavBounds_PipeCleaner`、z −100〜2500）。形を変えたら作り直す（CPU が `Find Path to Location Synchronously` を使っている）。
  7. PipeVolume（管の中にいるかを判定する箱）という名前の部品は、今のレベルには無い。ロボットの `CurrentPipeYaw` による管の切り替えは、別の方法で行っている。管の形を変えるなら、その判定で使う位置が変わらないかを確かめる。
  8. カメラ（下の計算）。
- **カメラ（SpringArm）の計算：**
  - 設定：支点はロボットの上 350（ロボットの中心 z 70 → 支点 z 420）、腕の長さ 700、下向き 28°、衝突あり（プローブ 60、Camera チャンネル）、遅れ（Lag）あり。
  - カメラの位置：後ろへ 618、上へ 329 で、z≈749。
  - **今の形**：天井 1600 まで 851 空く。壁ぎわ（ロボットが y=±1000）でも、その位置の天井は z 1100 なので当たらない。
  - **半円の例（本管 天井1200）**：
    - 道の中央では 1200−749 = 451 空く。
    - ロボットが壁ぎわ（y=±1000）にいると、その位置の天井は z 663 で、カメラ（749）より低い。プローブが当たって腕が縮む（カメラが支点の方へ寄り、真上に近い低い視点になる）。
  - **半円の例（枝管 天井800）**：中央でも 800−749 = 51 しか空かず、プローブ 60 より狭い。枝管にいる間、腕はずっと縮んだままになる。支点の高さを下げる（例 350 → 200）か、腕の角度を浅くする必要がある。

### 2. ロボットが管の壁を駆け上がる問題
- **再現を試みた（PIE、Lvl_PipeCleaner を直接起動、1秒ごとではなく毎フレーム記録）：**
  - 1P を真横へ押し続けた：y −1040（壁に接した位置）で止まった。z は 70 のまま。
  - 前と横へ斜めに押し続けた（継ぎ目・マンホールを通過）：z は 70 のまま。
  - 4台すべて（CPU を含む）を約20秒記録した：z はずっと 70.0。
  - **いまのビルドでは再現できなかった。**
- **理由：**
  - `BP_CleanerRobot` の Tick の最初で、`SetActorLocation(X, Y, Z=70)`（Teleport、Sweep なし）を毎フレーム行っている。
  - 動きは `FloatingPawnMovement`（重力なし、面の制約なし）。これだけだと、曲がった壁に押し付けたときに斜面に沿って上へ滑る（駆け上がる）作りになっている。それを、Tick で z を戻すことで止めている。
  - 以前の報告は、この z を戻す処理が入る前のものだった可能性がある（→ 朝に確認 12）。
- **対策の案**（今の「毎フレーム z を戻す」を、より確かな方法に置き換える場合）：
  - **A. 見えない壁（BlockingVolume）を、床の端（管の縦の壁）に沿って置く。**
    - 良い点：ロボットの処理を変えずに済む。曲がった壁に触れなくなるので、上に滑ることが起きない。
    - 心配な点：管の数だけ置く必要がある（本管4区間、枝管3本、マンホール）。マンホールの口や枝管の分かれ目で、すき間やでっぱりが出やすい。壁に付いた油（z 240）に届かなくなることがある。
  - **B. `FloatingPawnMovement` の面の制約（`bConstrainToPlane`、法線 Z、高さ 70）を使う。**
    - 良い点：動かす処理の中で高さが固定される。Teleport と違い、Sweep で当たりが正しく解決される。
    - 心配な点：地面の高さが違う場所（将来、段差や坂を作った場合）に対応できない。今は床がすべて z 0 なので問題ない。
  - **C. 今の Tick の z を戻す処理を残し、Teleport をやめて Sweep にする。**
    - 良い点：変更が小さい。
    - 心配な点：動いた後に位置を戻すので、1フレームの間は高い位置で描かれうる。当たった壁の中に押し戻されることがある。
  - **D. `CharacterMovement` に替え、重力をかけて、歩ける斜面の角度を小さく（例 30°）する。**
    - 良い点：曲がった壁は「歩けない斜面」になり、自然に止まる。
    - 心配な点：作り替えが大きい。CPU の動き・カメラ・当たり判定の調整がやり直しになる。
  - 私の案は B（変更が小さく、Sweep で正しく止まる）。

### 3. 汚れの配置の見直し
- **今の汚れ：** 122個、全部取ると 252点。そうじの時間の合計は 181秒。

| 種類 | 数 | 点数 | 時間 |
|---|---|---|---|
| 土砂（Sediment） | 40 | 1 | 1.0秒 |
| 油（Grease） | 44（うち14個は壁 z≈240） | 2 | 1.5秒 |
| ゴミ（Debris） | 26 | 2 | 1.5秒 |
| 木の根（Root） | 12 | 6 | 3.0秒 |

  - 本管に 98個。枝管3本に 8個ずつ。木の根は枝管に多い。
- **出発位置から見た偏り：**
  - 出発位置は、P1 (1200,−600)、P3 (1200,600)、P2 (11400,−600)、P4 (11400,600)。西の端に2人、東の端に2人。
  - 管を4つに分けた点数は、東+Y 81点、西+Y 65点、東−Y 58点、西−Y 48点。
    - 東側（P2・P4）が 139点、西側（P1・P3）が 113点。
    - 一番多い区域と少ない区域で 1.7倍の差がある。
  - 真ん中の枝管（x 6300、−Y、木の根3本）は、P1 と P2 から同じ距離にある。
- **60秒で1人が取れる点数（シミュレーション）：**
  - 速さ 600、汚れから 150 以内でそうじできる、点数÷（移動＋そうじの時間）が大きい順に取る。
  - 1人だけのとき：49〜52点（19〜27個）。
- **4人で取り合ったとき：**
  - 1人 40〜49点（「点数÷時間」の順に取る場合）、または 36〜43点（近い順に取る場合。ゲームの CPU はこちら）。
  - 残るのは 24〜51個（78〜92点）。**取り尽くされない**（そうじの時間の合計 181秒 に移動が加わり、4人×60秒 では足りない）。
- **改善の案：**
  1. 東西・±Y で対称に置く。各区域の点数を同じにする（例：4区域×約50点）。真ん中の枝管の木の根は、2人から同じ距離にあるので、1本ずつ両側の枝管に分ける。
  2. 総量を、4人で8割ほど取れる量に減らす（例：総そうじ時間を 181秒 → 120秒ほど。土砂と油を減らす）。最後まで取り合いが続き、終盤に取り尽くして引き分けになるのも防げる。
  3. 壁の油14個（z 240）を床に下ろすか、届く範囲かを確かめる（1 の対策 A にすると届かなくなる）。
  4. 木の根（6点）は、各プレイヤーから同じ距離に1本ずつ置く（今は西の +Y の枝管に4本が集まっている）。

### 朝に確認してほしいこと（追加分）
11. 管の天井を下げる試算値（本管 1250・350、枝管 1000・600）は、今のレベルと同じ値だった。別の値（もっと低くする）を意図していたか。
12. ロボットの壁の駆け上がりは、いまのビルドでは再現できなかった（Tick で z を 70 に戻している）。まだ起きる状況があれば、どの場面かを教えてほしい。

### 変更したアセット（作業6）
- なし（調査のみ。PIE で一時的に入力を書き換えたが、保存していない）

## 0.81 直近の作業（2026-09-27 夜・4）: 作業5 重機選択画面の調査（変更なし）

### 仕様書 02 の「2. 実装前の確認」6項目
1. **PadNav**：`WBP_Draft` には付いていない。
   - 構成：RootCanvas → MainBox(VerticalBox) → TxtHeader、Row(HorizontalBox) → Txt0〜Txt3。
2. **重機の名前を表示している部品**：`Txt0`〜`Txt3`（TextBlock、26pt、中央揃え、HorizontalBox の Automatic のスロット、Padding 14）。
   - `MainBox` の位置は、アンカー (0.5, 0)、Alignment (0.5, 0)、y=60、Size To Content オン。上部の中央に、4つが横に並ぶ。
   - 中身は `RefreshSlot` が毎フレーム書き換える。
     - 1行目：重機名
     - 2行目：路面との相性の記号（◎○△）
     - 3行目：選んだ人がいれば「Pn も選んだ」
     - カーソルが合っている重機は、文字の色を変えている。
   - `TxtHeader` には「PLAYER n の番　残り n 秒」と出る。
3. **選択の入力の経路**：
   - `BP_RacePC` の Enhanced Input（`IMC_Draft`）：
     - `IA_NavLeft`：Left、Gamepad_DPad_Left、Gamepad_LeftStick_Left
     - `IA_NavRight`：Right、Gamepad_DPad_Right、Gamepad_LeftStick_Right
     - `IA_Confirm`：Enter、SpaceBar、Gamepad_FaceButton_Bottom
   - NavLeft / NavRight は `GS.MoveCursor(±1)`、Confirm は `GS.ConfirmPick` → `ApplyPick(CursorIndex)`。
   - どちらも「今の手番 `PickOrder[CurrentTurn]` が自分か」を確かめてから動く。
4. **4台の重機の画面上の位置**：下の「座標」の節。
5. **ほかのプレイヤーが選んだ重機を選べなくする処理**：無い。
   - `ApplyPick` は `TakenByPlayer[重機]` を上書きするだけなので、同じ重機を何人でも選べる。
   - 表示は、名前の下の「Pn も選んだ」だけ（実際に 1人のときに「P3 も選んだ」「P4 も選んだ」が出ていた。`Saved/MinigameUI_Screens/race_h1_draft.png`）。
   - CPU は `BestFreeMachine` で、空いている重機のうち路面に強いものを選ぶ。
6. **CPU の手番**：演出は無く、すぐに決まる。
   - `StartTurn` で `PickOrder[CurrentTurn] >= NumHumanPlayers`（CPU）なら、その場で `AutoPickForCurrent` を呼ぶ。
   - 人間の手番は `PickTimeRemaining` が 0 になると、自動で選ばれる（`TickDraft`）。
   - 手番の順は `StartDraft` でシャッフルされ、重機選択はレースごとに行われる。

### 座標（1920×1080、ShowroomCam からの投影）
- カメラ：`Cam_Showroom`（タグ ShowroomCam）。位置 (1800, −6000, 470)、pitch −6°、yaw 180°。FOV 90（水平）、アスペクト 16:9 に固定（Constrain Aspect Ratio オン）。
- 重機のメッシュのローカルの境界を、アクターの変換で回してから投影した値（画面の左上が原点、単位 px）：

| 重機（アクター） | 左 | 上 | 右 | 下 | 中心 X | 上端 Y |
|---|---|---|---|---|---|---|
| ダンプトラック（Showroom_DumpTruck、×7） | 126 | 482 | 391 | 750 | 258 | 482 |
| ホイールローダー（Showroom_WheelLoader、×7） | 617 | 507 | 887 | 749 | 752 | 507 |
| ブルドーザー（Showroom_Bulldozer、×6） | 1009 | 517 | 1396 | 745 | 1202 | 517 |
| ロードローラー（Showroom_RoadRoller、×7） | 1407 | 486 | 1926 | 751 | 1667 | 486 |

- 境界の箱の中心を投影すると、X は 287 / 736 / 1184 / 1632 になる。人間1人のときのスクリーンショットでも、ほぼこの位置に映っていた。
- 名前プレート（350×80）を各重機の「真上」に置く場合、プレートの中心 X を上の「中心 X」に合わせ、下端を「上端 Y」より少し上（例：上端 Y − 20）にすると、上の段は y=380〜400 あたりになる。
  - 今の名前の Txt は y≈60〜220 にあり、重機からかなり離れている。
- **ロードローラーの右端は 1926 で、画面の外へ 6px はみ出す。**
- **注意（人間が2人以上のとき）**
  - 重機選択の3D画面は、プレイヤーごとの分割画面それぞれに映る。しかもアスペクト固定のため、左右に黒い帯が入る。例：2人のとき、上下に 960×540 の絵が2つ並ぶ（`race_h2_draft.png`）。
  - 一方、`WBP_Draft` は全員共通の1枚（AddToViewport）。そのため、画面全体の座標に置いた名前プレートは、2人以上のときは重機の上に来ない。
  - 分割画面の中の座標は、表の値を「倍率 s = min(分割画面の幅/1920, 高さ/1080)」で縮めて、分割画面の中央に寄せたものになる。

| 人数 | 分割画面 | 絵の位置と倍率 |
|---|---|---|
| 1人 | そのまま | 表の値のまま |
| 2人 | 上下（1920×540） | 各画面の x=480〜1440、s=0.5 |
| 3人 | 上が1P の全幅、下の段が左右に2つ | 上の段：x=480〜1440、s=0.5。下の段：各 960×540、s=0.5 |
| 4人 | 4分割 | 各 960×540、s=0.5 |

### 朝に確認してほしいこと（追加分）
9. 重機選択で同じ重機を何人でも選べる（選べなくする処理が無い）。仕様書 02 の 5番の決定に使ってほしい。
10. 人間が2人以上のとき、重機選択の3D画面が分割され、全員共通の名前プレートと位置が合わない。重機選択の間だけ分割画面をやめる（1画面にする）か、プレートをプレイヤーごとにするか、決めてほしい。

### 変更したアセット（作業5）
- なし（調査のみ）

## 0.80 直近の作業（2026-09-27 夜・3）: 作業4 レースの UI（仕様書 SourceArt/UI/MinigameUI の 01・04の4章・05）

### 結果：完了
- スクリーンショットは `Saved/MinigameUI_Screens/`（PIE の別ウィンドウ 1914×994 で撮影。タイトルバーの分だけ 1920×1080 より小さい）。

### 実装前に調べたこと
- テクスチャ：`Import_MinigameUITextures.py` で26枚を取り込んだ。サイズはすべて registry と一致した。
  - `T_PipeCleanerBG` は既存のものを上書きした。`T_RaceIntroBG` と `T_MinigameResultBG` は新規。
- `FieldOrder`：StartGame で設定される。実際に走った順は アスファルト → じゃり → どろ → ゆき で、仕様どおり。
- `SpeedMul` の実測値（CDO）。◎＝その路面で最も速い、×＝最も遅い。どの路面も、最速と最遅が1台ずつに決まった。

| 重機 | アスファルト | じゃり | どろ | ゆき |
|---|---|---|---|---|
| ダンプ | 1.00 ◎ | 0.88 | 0.72 × | 0.84 |
| ロードローラー | 0.84 | 1.00 ◎ | 0.78 | 0.78 × |
| ブルドーザー | 0.76 × | 0.86 | 1.00 ◎ | 0.92 |
| ホイールローダー | 0.88 | 0.82 × | 0.84 | 0.96 ◎ |

- 仕様 01 の 2.3 の各場面に当たる処理（`GM` は BP_GM_RaceTest、`GS` は BP_GS_Race）：
  - 説明画面：`GS.IntroActive`
  - 重機選択：`GS.DraftActive`（重機選択はレースごとにある）
  - カウントダウン：`GM.StartRace` から `CountdownWidget` が有効な間
  - レース中：`GM.RaceStarted`
  - 終了：`GM.EndRound` で `RaceStarted` が false になる
  - リザルト：`GS.ResultActive`
- スタートの文字を出す仕組み（仕様 05 の第0段階）：
  - 表示の流れ：`GM.HandleCountdownTick` → `BP_VehicleBase.ShowCaption` → `WBP_RaceCaption.ShowCaption(Message)`
  - `WBP_RaceCaption` の構成：RootCanvas → CaptionOverlay（画面いっぱい）→ CaptionText
  - `BP_GoalTrigger` も、同じ `ShowCaption` で順位（例「2い」）を出している。つまり、スタート以外の表示にも使われている。
  - 透け具合と消え方：不透明度 0.7。1.5秒たったら、Tick の中で 0.5秒かけて薄くし、最後に Collapsed にする。
  - プレイヤーごとに1つずつ（`AddToPlayerScreen`）。PadNav は付いていない。

### 作ったもの・変えたもの
- **全員共通の HUD `/Game/UI/WBP_RaceCommonHUD`（新規）**
  - 構成：RootCanvas → Content → Img_Course / Txt_CourseNo / Img_Time / Txt_TimeRemain（位置は仕様書の表どおり）。
  - Tick で次をする：
    - 表示する条件：RaceStarted かつ、ResultActive・DraftActive・IntroActive のどれでもない。それ以外は Content を Collapsed にする（ウィジェット本体は隠さない）。
    - コースの画像：FieldSurface で選ぶ。
    - 数字：Round＋1。
    - 残り時間：Ceil(RaceTimeRemaining) を整数で出す。
  - `BP_GM_RaceTest.StartGameFlow` の中で、InfoWidget の直後に1回だけ `AddToViewport`（ZOrder 5）で追加する。
- **ポイントプレート `/Game/UI/WBP_PlayerPlate`（新規・両ミニゲーム共通）**
  - 構成：SizeBox(294×100) → Canvas → Img_Plate / Txt_Score（189, 54, 80×28）。
  - 関数 `SetPlate(PlayerIndex, Score)`：配列 `PlateTextures` からそのプレイヤーの色を選ぶ。
- **`WBP_RaceHUD`（既存、プレイヤーごと）**
  - `TxtRating`（相性の文字）と `TxtCount`（残り時間）を Collapsed にした。
  - `CornerCanvas` を追加し、その中に、左上用の組（Plate_L / Img_Affinity_L）と右上用の組（Plate_R / Img_Affinity_R）を置いた。
  - 関数 `UpdateCorner` を Tick の最後で呼ぶ。中身は次のとおり。
    - プレートには、`GS.Points[PlayerIndex]` を出す。
    - 相性バッジは、車の CurrentSpeedMul が「その路面の最速値−0.001」以上なら とくい、「最遅値＋0.001」以下なら にがて、それ以外は ふつう。
      - 最速値・最遅値は `SurfaceBest` / `SurfaceWorst`（値は `Tools/UI/race_affinity.py` が CDO から書き込む。SpeedMul を変えたら再実行する）。
      - 同じ重機を複数のプレイヤーが選べるので、場にいる車だけでは比べられない。そのため、4台の値の表を使う。
    - 左右の判定：分割画面の左上の点を画面の座標（LocalToViewport の PixelPosition）に直し、X が画面の幅の半分以上なら右側とする。右側なら右上の組を、左側なら左上の組を見せる。
- **`WBP_RaceInfo`**：`TxtRound`（「3回戦中 N回目」）、`TxtField`（路面の名前）、`PointsRow`（全員の点数）を Collapsed にした（削除はしていない）。
- **`WBP_RaceCaption`（スタートの表示）**
  - `Img_Start`（T_Race_Start、480×127、中央、初期値は Collapsed）を CaptionOverlay に追加した。
  - `ShowCaption` の中で、Message が「スタート」のときだけ `Img_Start` を出して文字を隠す。それ以外（順位の字幕など）は、今までどおり文字を出して画像を隠す。
  - 表示・不透明度・消え方のノードの対象を CaptionText から CaptionOverlay に替えた。仕組みと値は変えていない。
- **`BP_GS_Race`**：関数 `ComputeFinalRanks` を追加した（`FinalRanks` にプレイヤーごとの最終順位 0〜3 を入れる）。
  - 決め方は `FinishMiniGame` と同じ：合計点 → 最後のレースの着順 → くじ。
- **`WBP_RaceResult`**
  - `ResultBoard`（C++ の旧ボード）と、旧 BgImage・TxtTitle・TxtP1〜4 を Collapsed にした。
    - ResultBoard は、実行中に自分を HitTestInvisible に戻して、順位の文字「4い」が透けて見えていた。そのため Tick でも毎フレーム Collapsed にしている。
  - `Img_ResultBG`（T_MinigameResultBG）を画面いっぱいに置き、各行に Ov_Rank / Ov_Player / Ov_Score / Img_Lot を置いた。
    - 位置は背景に対する割合（アンカー）で指定したので、16:9 でない画面でも背景とずれない。
  - Construct の流れ：`ComputeFinalRanks` → `MarkLotTies` → 各行に「NP」（CPU なら「（CPU）」を付ける）、「N てん」、くじバッジ（DecidedByLot）を入れる。
- **`BP_GM_RaceTest`**
  - (a) の Branch（§0.79）。
  - WBP_RaceCommonHUD の追加。
  - リザルト画面の AddToViewport の ZOrder を 0 → 100 にした。
- **使ったツール**：`Tools/UI/mgui.py`（UMG の配置）、`Tools/UI/race_affinity.py`。

### 確かめたこと（人間1人・2人・3人・4人）
- 全員共通の HUD：
  - 1つだけ出る。重機選択とリザルトでは出ない。
  - カウントダウン中は 35 のまま止まる（コース表示は次の路面になっている）。
  - コースの数字と路面は、4レースとも正しかった。
- プレートと相性バッジ：各プレイヤーの画面に1つずつ、プレイヤーの色で出た。4人のときは、右側の2画面では右上に出た。
  - 相性バッジは、1人のときの2レース（ブルドーザー×アスファルト＝にがて、ロードローラー×じゃり＝とくい）で表と一致した。
  - 2〜4人のとき（アスファルト）も、4種の重機すべてで一致した。
- 人間3人のときの分かれ方：1P が上の段いっぱい、2P が左下、3P が右下。
  - 右上の角にプレートを置いたのは 3P だけ（右下の画面の右上）。
  - 画面全体の右上の角には、何も置かれない（1P の画面が全幅なので、左上に置かれる）。
- スタートの画像：画面の中央に1つ出る。文字は同時に出ない。透け具合 0.7 と、1.5秒＋0.5秒で消える点は今までどおり。消えたあとは Collapsed になる。
  - 順位の字幕（例「2い」）は、今までどおり文字で出る。
  - スタートの瞬間の画面は、1人のときだけ撮った。2〜4人のときも、同じウィジェットが各画面に1つずつ出る仕組み（撮影はしていない）。
- リザルト：
  - 行・順位・プレイヤー表記・てん が背景の枠に収まった（`race_h4_result.png`）。
  - 同点で最後のレースの着順もない状態を作ると、くじバッジが同点の3行に出た（`race_result_lottery_badges.png`）。
- 数字が枠からはみ出していないこと、画像の角に四角い枠が出ていないことを、スクリーンショットで確認した。

### 気づいたこと（朝に確認してほしいこと・追加分）
6. 人間の数より少ない人数分しかプレートが出ないため、CPU の点数はレース中どこにも表示されなくなった（`WBP_RaceInfo` の全員の点数を Collapsed にしたため）。これでよいか。
7. レースのくじバッジが出るのは、最後のレースで着順が付かなかった場合だけ。レースは時間切れでも全員に着順が付くので、実際のプレイではまず出ない。
8. 3人のときの右上の角：画面全体の右上の角にはプレートが来ない（上の画面は 1P の全幅）。この置き方でよいか。

### 変更したアセット（作業4）
- 新規：`/Game/UI/WBP_RaceCommonHUD`、`/Game/UI/WBP_PlayerPlate`
- 新規（取り込み）：`/Game/UI/Minigame/` の T_* 23枚、`/Game/UI/T_RaceIntroBG`、`/Game/UI/T_MinigameResultBG`
- 上書き（取り込み）：`/Game/MiniGames/PipeCleaner/UI/T_PipeCleanerBG`
- 変更：`/Game/UI/WBP_RaceHUD`、`WBP_RaceInfo`、`WBP_RaceCaption`、`WBP_RaceResult`、`/Game/Blueprints/BP_GS_Race`（ComputeFinalRanks・FinalRanks・ScratchRank）、`BP_GM_RaceTest`（CommonHUD の追加・リザルトの ZOrder）

## 0.79 直近の作業（2026-09-27 夜・2）: CPU の時間切れの修正（(a)＋(c)）、ヒントの数値照合、作業3（障害物を大きくする案）

### 修正1：CPU の時間切れ（(a) と (c)。(b)(d) はしていない）
- (a) 残り時間はカウントダウンが終わってから減らし始める（4コース共通）。
  - 変更は `BP_GM_RaceTest` の EventGraph。`Tick → HandleCountdownTick → TickRace` の間に `Branch(IsValid(CountdownWidget))` を入れ、false のときだけ `TickRace` を呼ぶ。
  - `CountdownWidget` は、カウントダウン中だけ有効になる。`StartRace` から、同じフレームの中で作られる。そしてカウントダウンが 0 になったら、`HandleCountdownTick` が外して None にする。
  - カウントダウン中は `RaceTimeRemaining` が 35 のまま止まる（仕様書 01 の 2.3 と一致）。
  - 実測では、タイマーが減り始めてから CPU が動き出すまでが 3.2秒 から 0.23秒 に縮んだ。
- (c) 関門Bの手前で CPU を早めに左へ寄せる（泥・砂利）。
  - `AvoidHint_*_2`：(6650, C+2868, yaw 42.4, SafeOffset 0) → (6250, C+2500, yaw 42.74, SafeOffset +1400)。車の中心 X 5000 で発動する。
  - `AvoidHint_*_3`：SafeOffset を +1400 → +1600。
  - `Tools/Race/course_s_items.py` の HINTS も更新した。
- 修正後の確認：人間1人・CPU3人で5シリーズ。泥・砂利の S字は計10レース（CPU 30走）。
  - 時間切れは 1回（シリーズ5の砂利の P4。X 9553 までで時間切れ）。途中で3秒以上止まった場面は 0回。
  - ほかの29走はすべて時間内。遅い走りは 29.0 / 29.2 / 31.1 / 32.0 / 33.9 / 34.3秒（タイマー開始から。カウントダウンは含まない）。
  - 結果は `Saved/race_course/s_check_fix_1..5.json`。
  - 修正前（§0.78）は27走中3回が時間切れで、うち1回は関門Bでの詰まりだった。

### 修正2：ヒントの数値の照合
- アスファルト・雪の16個：「SafeOffset＋中心 Y」が SafeY と一致した（16/16）。
- 泥・砂利の元の16個（S字にする前）：
  - 泥は `mud_before_s.json` の SafeY と、8/8 一致した。
  - 砂利は `widen_backup.json` の拡幅前の SafeY を拡幅の式（26000＋(SafeY−9000)×2）で換算した値と、8/8 一致した。
- いまの泥・砂利の6個は S字用に置き直したもので、SafeY は使っていない（古い値のまま残っている）。

### 岩の向き
- S字の岩14個は 0° のまま（指示どおり）。

### 作業3：障害物を大きくする案（レベルとアセットは変更していない）
- 計算は `Tools/Race/obstacle_plan.py`、結果は `Saved/race_course/obst_plans.json`。
- 上面図は `Saved/race_course/obst_A.png` / `obst_B.png` / `obst_C.png`（今のレベルは `obst_now.png`）。
- 車の幅は300（当たり判定 700×300）。「比」は、そのすき間の幅を車の幅で割った値。
- 難しさは「各列で通れるすき間の幅」で比べた。

**道幅を広げる前と今（直線コース、各列の通れるすき間）**

| 列 X | 広げる前 | 今 |
|---|---|---|
| 3000 / 9600 | 814・429・814（最大 2.71倍） | 1714・1029・1714（5.71倍） |
| 5200 / 7400 | 814・1414（4.71倍） | 1714・2914（9.71倍） |
| 5800 / 7800 | 2014（6.71倍） | 4114（13.71倍） |

今は、広げる前の約2倍の余裕がある。

**直線コース（アスファルト＝ひび割れ、雪＝雪の山）**
- 置き方：列の X は今のまま。すき間の中心を、広げる前の位置（今の半分）に置く。すき間以外は、障害物を横にだけ伸ばしてふさぐ。
- 雪も、アスファルトと同じすき間の形にする。雪の山を回転させない（向き 0°）。雪だるま（動く障害物）は今のまま。
- すき間の中心を今の位置（2倍）にした案も試した。列と列の横のずれが2倍になり、CPU のハンドルでは曲がりきれなかったので、採らなかった。
- この置き方では、CPU のスタート位置とヒントの横の位置も、広げる前の位置（今の半分）に戻す必要がある。

| 案 | すき間（列 3000 / 5200 / 5800） | 最大の比 | 障害物の大きさ（横の倍率） | CPU（9通り） |
|---|---|---|---|---|
| A 広げる前と同じ | 814・429・814 / 814・1414 / 2014 | 2.71〜6.71 | 真ん中 ×1.0、両側 ×7.0〜9.3 | 接触なし |
| B 少し難しい（すき間×0.9） | 733・386・733 / 733・1273 / 1813 | 2.44〜6.04 | ×1.4〜9.9 | かするだけ（めり込み 最大12〜14） |
| C 少しやさしい（壁側のすき間を外へ25%広げる） | 1018・429・1018 / 1018・1768 / 2518 | 3.39〜8.39 | ×1.0〜9.3 | 接触なし |

- C で、すき間をその中心から広げると、間の障害物（幅171）が消えて1本の広いすき間になる。そこで C は、壁側のすき間だけを外側へ広げた。
- 雪の横の倍率は、A が ×0.62〜5.79、B が ×0.85〜6.15、C が ×0.62〜5.79。

**S字のコース（泥・砂利）：関門を大きな岩3個にする**
- 小さな岩7個の列に代えて、関門ごとに大きな岩3個を置く。
- 岩の間は150空ける。車（幅300）は通れない。内側の壁との間も150空ける。
- 岩の向きは道の向きにそろえる。大きさは縦横とも同じ倍率にする。

| 案 | 外側のすき間 | 比 | 岩の倍率 | 岩の中心（泥、X, Y） | CPU のヒント（発動する車の中心 X → SafeOffset） | CPU（9通り） |
|---|---|---|---|---|---|---|
| A | 1400 | 4.67 | ×4.87（838×984） | 関門A (3071,16145) (3670,15183) (4269,14221)／関門B (9429,16855) (8830,17817) (8231,18779) | 800→−1700、5300→+1700、6400→+1700 | 接触なし（壁まで最小362） |
| B | 1200 | 4.0 | ×5.2 | 関門A (3088,16117) (3723,15098) (4357,14079)／関門B (9412,16883) (8777,17902) (8143,18921) | 800→−1800、5300→+1800、6400→+1800 | 接触なし（壁まで最小262） |
| C | 1800 | 6.0 | ×4.21 | 関門A (3036,16202) (3564,15353) (4092,14504)／関門B (9464,16798) (8936,17647) (8408,18496) | 800→−1500、5300→+800、7200→+1500 | 接触なし（壁まで最小569） |

- 砂利は Y に +12000。
- A のすき間（1400）は、広げる前の直線コースで最大のすき間の中央の値（1414）に合わせた。
- すき間を 800 や 640 にすると、CPU が外側の壁ぎわを通ることになり、関門の岩にぶつかった（シミュレーション）。
- A・B・C のどれでも、S字を直線で近道できる線は0本（今のレベルと同じ）。
- 900 の速さでゴールまで 18.2〜19.7秒 と見込まれる（カウントダウンを除く）。

**シミュレーションの前提**
- 車はゲームと同じハンドルの式で動かす。ヒントは箱に入った瞬間に目標が切り替わる（ゲームの OnBeginOverlap と同じ）。
- 当たりは長方形どうしの重なりで判定した。
- スタート位置は −300 / +300 / +900（直線コースはその半分）、速さは 900 / 1100 / 1600。
- 今のレベル（今の障害物と今のヒント）で同じシミュレーションをすると接触0で、実際の走りと合っている。
- 車どうしの押し合い、減速、雪だるまは入っていない。

### 朝に確認してほしいこと（追加分）
4. 修正後も時間切れが1回残った（砂利、CPU 30走中1回）。止まったのではなく遅かっただけなので、作業は止めずに進めた。対策が要るか。
5. 作業3の直線コースの案は、CPU の走る位置（スタートとヒント）を道幅を広げる前の位置に戻すことが前提。道が広がったのに走る場所は同じ、になってよいか。

### 変更したアセット（この節）
- 修正1 (a)：`/Game/Blueprints/BP_GM_RaceTest`（EventGraph に Branch と IsValid と CountdownWidget の読み取りを追加）
- 修正1 (c)：`/Game/Maps/Lvl_RaceTest` の `AvoidHint_Mud_2/3`・`AvoidHint_Gravel_2/3`
- 作業3：変更なし（ツールと画像のみ）

## 0.78 直近の作業（2026-09-27 夜）: 重機レース 第3段階B（パート1の小修正4件＋S字）— CPU の時間切れで全作業を停止

### 状況
- パート1（4件）：完了・確認済み。
- パート2（S字）：泥・砂利とも作った。当たり判定・カメラ・つなぎ目の確認は通った。
- CPU の完走の確認が通らなかった。S字のコースで CPU 27走中3回が時間切れになり、そのうち1回は関門Bの岩で詰まった。
- 夜の指示「S字の確認のどれかが通らなかったら全部の作業を止める」に従い、ここで止めた。作業3（障害物を大きくする案）と作業4（レースUI）は手を付けていない。
- レベル `Lvl_RaceTest` は、泥・砂利とも S字にした状態で保存してある。元に戻す手順は下の「元に戻すとき」を参照。

### パート1：小修正4件（完了）
1. 同点のくじ引き
   - `BP_GS_Race` と `BP_GS_PipeCleaner` に `LotNumbers`（float 配列）と `DecidedByLot`（bool 配列）を追加。関数 `DrawLots` と `MarkLotTies` も追加した。
   - くじはミニゲームの開始時に1回引く（レースは StartGame、下水道管は InitScoring）。
   - 下水道管の `IsBetterThan` は、スコア → 時間 → くじの順で比べる（以前の「番号の小さい方」をくじに置き換え）。
   - レースの時間切れの順位（`ForceFinishRemaining`）は、X → くじの順。X の比較は NearlyEqual（0.5）で、変数 `ForceBestIdx` を追加。
   - レースの最終順位（`BP_GM_RaceTest.FinishMiniGame`）は、合計点 → 最後のレースの着順 → くじの順。
   - `DecidedByLot` は、最終順位をくじで決めたときだけ、同点グループ全員を true にする。MinigameFinalOrder には入れていない。UI もまだ無い。
   - 確認：人間4人が何もしない状態で、各ミニゲーム5回ずつ試した。
     - レースの1位は P4、P1、P2、P4、P2。下水道管の1位は P2、P1、P2、P1、P1。どの回も順位がくじの小さい順と一致した。
     - `by_lot` は、下水道管がすべて true、レースがすべて false。
   - レースの合計点をわざと同点（10,10,10,10）にした試験：最終順位 [4,2,3,1] は最後のレースの着順 [3,1,2,0]+1 と一致した。くじの順（3,1,4,2）ではない。`by_lot` はすべて false。
   - 試験のために書き換えた値は元に戻した。
2. `Lvl_RaceTest` のスタート・ゴール・レーンの線 11本
   - Z スケールを 0 → 0.01 にした（NoCollision はそのまま）。
   - 泥・砂利のゴール線を動かした後も 0.01 のままであることを確認した。マップチェックは 0/0。
3. `M_CleanerRobot`（MI_RobotBody_P1〜P4 の親）
   - Used with Nanite をオンにした。色は変わっていない（スクリーンショットで確認）。
   - この親を使う MI は P1〜P4 の4つだけ。
4. CastFailed に赤い PrintString（画面とログ、10秒）を17か所に付けた。流れは変えていない。
   - `BP_GM_RaceTest`：EventGraph（GS_Race／GameInstance）、ReportResult（GI）、EndRound・EnsurePlayer・SpawnVehicleForPlayer（BP_RacePC）
   - `BP_GoalTrigger`（GS_Race）
   - `BP_RacePC` ×3（GS_Race）
   - `BP_VehicleBase`（PlayerController）
   - `BP_CleanerRobot`（PC、GS_PipeCleaner）
   - `BP_Dirt_Base`（GS）
   - `BP_GM_PipeCleaner`（GS、GI）
   - `WBP_RaceIntro`（GS）
   - 付けていないもの：表示だけのウィジェットの Cast、孤立した CleanerRobot の Cast、重機かどうかを見分けるための Cast。

### パート2：S字（途中で停止）
- ステップ1：新しい BP `/Game/Blueprints/BP_RaceCourse` を作った。
  - 中身：スプライン CenterLine／WallL／WallR、関数 `GetCenterAtX(X)→CenterY, RoadYaw`、`BuildAlong`（スプライン沿いに SplineMesh を並べる）、コンストラクションスクリプト。
  - 4コースに1つずつ置いた：`RaceCourse_Asphalt/Snow/Mud/Gravel`、位置 (0,C,0)、タグは路面名。
- ステップ2：CPU の式を変えた。
  - `BP_VehicleBase` に Course・TargetOffset・CourseCenterY・CourseRoadYaw と `SetTargetOffset` を追加。
  - ハンドル = (CenterY+TargetOffset−Y)×Gain − NormalizeAxis(Yaw−RoadYaw)×Damp。
  - `SetCPU` は TargetOffset = Y − CenterY。`SpawnVehicleForPlayer` がタグで Course を渡す。
  - `BP_AvoidHint` に SafeOffset を追加し、SetTargetOffset を呼ぶようにした。
  - レベルの32個のヒントを SafeOffset = SafeY − C で移した。
- ステップ3：アスファルト・雪の走りを変更前後で比べた（CPU の速さの乱数を 0.9 に固定）。
  - 変更前と変更後の位置の差は最大 670。ただし変更前どうしでも、2回走らせると 388〜576 ずれる。
    - 原因：開始が実時間の瞬間で決まり、最初に動くフレームが 0.1〜0.2 ずれる。それが車どうしの接触で大きくなる。
    - 固定フレームレートでも直らなかった（試して元に戻した）。
  - 代わりに、実機で「式の中身」を確かめた。CPU 17,973 フレームすべてで CenterY が C そのもの、RoadYaw が 0 だった。直線では式が変更前と同じになる。
  - 変更前後の差は、変更前どうしの差と同じ大きさなので、移し方の誤りではないと判断した（→ 朝に確認 1）。
- ステップ4：泥と砂利を S字にした。
  - CenterLine 51点（302 間隔）、壁は中心から ±2425 の平行曲線、SplineMesh 200本（路面・アーチ・左右の壁）。
  - 岩は14個（8個を動かし、6個を複製）。ヒントは3個に減らし、道幅いっぱいの箱を道の向きに回した（残りは削除）。
  - 旧 Road・Wall_L・Wall_R・Arch を削除。ゴール側6個を Y +5000 に動かし、FieldBox を広げた。
- 制限時間：`BP_GS_Race.RaceTimeLimit` を 25 → 35 にした。ほかに書き換えている所は無い（読んでいるのは BeginRaceTimer の Get だけ）。GraceSeconds は変えていない。
- 確認の結果：
  - 当たり判定（`race_s_check.wall_sweep`）：泥・砂利とも合格。
    - 13か所で、車を道の中心から左右の壁へスイープさせた。車の角は、壁の内側の面の 4〜10 手前で止まった（すり抜けなし）。
    - 上にスイープさせると z 1830 でアーチに止まった。
  - カメラ（`cam_probe`、35の姿勢）：泥・砂利とも合格。
    - 壁を背にするとアームが 1200 → 382〜387 に縮み、カメラは壁の面から 24〜29 で止まった。
    - ニアクリップ面の余裕は最小 31。支点からカメラまでの線は、どの姿勢でも壁を通り抜けていない。
    - トレースを止めたのは `BP_RaceCourse`（曲げた壁）自身。
  - つなぎ目：コースの中からのスクリーンショット（直線部と曲がり角）と上からの図で、すき間や光漏れは無かった。
  - CPU の完走：不合格。人間1人・CPU3人で、S字のレースを合計9回（CPU は27走）。時間は GO（CPU が動き出した時点）からの秒数。
    - 泥（石・砂利がまだ直線だったとき）3回：全員完走。GO からの時間は 11.6〜22.4。
    - シリーズ1：砂利 14.1 / 15.8 / 19.2、泥 14.7 / 16.0 / 17.1。
    - シリーズ2：砂利 12.7 / 15.1 / 30.5、泥 17.1 / **時間切れ** / **時間切れ**。
      - P3 は関門Bの左端の岩（8368, 18560）の手前、(7903, 18489) で 6.2秒と 5.5秒止まり、X 7910 まで。P4 は X 9053 まで。
    - シリーズ3：砂利 15.9 / 20.8 / **時間切れ**（X 10927 まで）、泥 13.7 / 15.2 / 30.1。
    - 3回目のレースでは時間切れぎりぎり（33.3 と 33.8、タイマー開始から）もあった。
    - 直線のコース（アスファルト・雪）の CPU は、どれも GO から 24.5 以内に完走した。
  - 考えられる原因（調べただけで、何も直していない）：
    1. 制限時間の中にカウントダウンが入っている。
       - タイマーはカウントダウンの前から減り、CPU が動き出すのはその 3.2秒後。実際に走れるのは 35 − 3.2 = 31.8秒で、時間切れの車はちょうど GO から 31.8 で止められていた。
       - これは S字以前からの仕様。
    2. S字はスタートからゴールまでの道のりが 13195 で、直線の 11600 より 13.8% 長い。遅い CPU は直線でも 24秒台かかるので、S字では 31.8秒ぎりぎりになる。
    3. 関門Bでの詰まり。
       - 設計のシミュレーション（`s_design.py sim`）では、岩との間は最小 565 空くはずだった。
       - 実機では、ヒント3（SafeOffset +1400）で左へ寄り切る前に左端の岩の角に当たった。
       - シミュレーションは1台だけで、速さ一定。3台が同じ SafeOffset に集まって押し合うことと、泥の減速は入っていない。

### 元に戻すとき
- 泥：`Saved/race_course/mud_before_s.json`。砂利：`gravel_before_s.json`。
  - どちらも元の Road・Wall・Arch・ゴール側・岩8個・ヒント8個・FieldBox の位置・スケール・マテリアル・SafeOffset が入っている。
- 変更後の値は `s_items_Mud.json` と `s_items_Gravel.json`。
- S字をやめるだけなら：`RaceCourse_Mud/Gravel` の bBuildMeshes を false にし、`course_place.place_all()` で直線に戻す。そのうえで上の json から削除したアクターを置き直す。

### 作ったツール
- `Tools/Race/course_place.py`
  - `make_s(surf, mat)`：初回は壁のスプラインが 2点に戻されるので、自動で書き直してもう一度組み直す。
- `Tools/Race/course_s_items.py`：S字に合わせてゴール側・岩・ヒント・FieldBox を動かす。
- `Tools/Test/race_s_check.py`
  - レース中に毎フレーム、車の角と壁の内側の面との正確な距離、止まった時間、Z を記録する。
  - `wall_sweep`、`cam_probe`、`auto_series(n)`（盤面から自動でレースを n 回繰り返す）。
- `Tools/Test/pie_status.py`：PIE の状態を1秒ごとに `Saved/race_course/pie_status.txt` に書く（ホストのシェルで待つため）。
- 結果：`Saved/race_course/s_check_g_1..3.json`、`s_check_series3.json`、`traj_*.json`、`shadow_after1.json`。

### 朝に確認してほしいこと
1. アスファルト・雪の変更前後の比較
   - 位置は最大 670 ずれた。ただし、変更前どうしでも 388〜576 ずれるので、差の大きさで「同じ」とは言えない。
   - 代わりに、式の入力が変更前と同じになることを実機の値で確かめて進めた。この判断でよいか。
2. CPU の時間切れの直し方。どれにするか。
   - (a) タイマーをカウントダウンの後から減らし始める（BP_GS_Race の BeginRaceTimer の開始時刻を変える。直線コースにも効く）。
   - (b) 制限時間をさらに延ばす（例 38〜40秒）。
   - (c) 関門Bのヒントを手前に移す、または SafeOffset を +1600 にして、早めに寄せる。
   - (d) S字の横ずれ（5000）を小さくする。
   - 私の案は (a)＋(c)。(a) だけでも、時間切れ3回のうち2回（GO から 31.8 で止められた分）は時間内に入る見込み。ただし関門Bの詰まりは (c) が無いと残る。
3. 岩の向き：S字の岩14個は向きを 0° に揃えた。以前はランダムな向きだった。見た目のためにランダムに戻すか。

### 手を付けていない作業（夜の指示の「全部止める」に従った）
- 作業3（障害物を大きくする案）、作業4（レースUI）、作業5（重機選択画面の調査）、作業6（下水道管の改修の設計案）、作業7（下水道管のUI）、作業8（効果音の場所の調査）、作業9（通しテストプレイ5回）。
- 作業3・5・6・8は変更をしない調査で、S字の結果とは切り離せる。止める決まりを緩めてよければ、すぐに始められる。

### 変更したアセット（作業ごと）
- パート1-1（くじ）：`/Game/Blueprints/BP_GS_Race`、`BP_GM_RaceTest`、`/Game/MiniGames/PipeCleaner/…/BP_GS_PipeCleaner`
- パート1-2（線の Z スケール）：`/Game/Maps/Lvl_RaceTest` の線11本
- パート1-3（Nanite）：`M_CleanerRobot`
- パート1-4（CastFailed のログ）：`BP_GM_RaceTest`、`BP_GoalTrigger`、`BP_RacePC`、`BP_VehicleBase`、`BP_CleanerRobot`、`BP_Dirt_Base`、`BP_GM_PipeCleaner`、`WBP_RaceIntro`
- パート2（S字）
  - 新規：`/Game/Blueprints/BP_RaceCourse`
  - 変更：`BP_VehicleBase`（CPU の式・Course・SetTargetOffset。以前の ShowGoalCelebration の Pawn Ignore も含む）、`BP_GM_RaceTest`（SpawnVehicleForPlayer で Course を渡す）、`BP_AvoidHint`（SafeOffset）、`BP_GS_Race`（RaceTimeLimit 35）
  - レベル `Lvl_RaceTest` の変更
    - RaceCourse を4つ追加
    - ヒント32個の SafeOffset を設定（泥・砂利の分は、その後3個ずつに減らした）
    - 泥・砂利の旧 Road・Wall_L・Wall_R・Arch とヒント5個ずつを削除
    - 岩を6個ずつ追加
    - ゴール側6個・岩・ヒント・Field を移動（前後の座標は `Saved/race_course/s_items_*.json`）
- `Config/DefaultEngine.ini` は、固定フレームレートを試した後、バックアップから元に戻した（差分なし）。

## 0.77 直近の作業（2026-09-26）: 重機レース 第3段階A（S字の設計案のみ、何も作っていない）

- 設計の計算は `Tools/Race/s_design.py`（ホスト側の Python）。
  サブコマンド：`stats`、`lines`（近道の数）、`check`、`robust`（障害物を±100ずらして近道を数え直す）、`sim`（CPU の走り）、`draw`。
  上面図は `Saved/race_course/s_design_Mud.png` と `s_design_Gravel.png`。
- 案の中身：
  - 障害物は岩を14個。関門A（X 4000、道の中心からのずれ d −300〜+2100、1つ目のカーブの内側）に7個、関門B（X 8500、d −2150〜+250、2つ目のカーブの内側）に7個。
  - ヒントは SafeOffset（道の中心からの横のずれ）で持つ。車の中心 X が 800 で −1400、5400 で 0、6400 で +1400 に切り替える。
  - CPU のハンドル = Clamp((CenterY(X)+TargetOffset−Y)×SteerGain − (Yaw−RoadYaw(X))×YawDamp, −1, 1)。
- 懸念：
  - S字の区間は道が長くなり、CPU のゴールまでの時間が約25%延びる。今の制限時間（約25秒）では時間切れが増える見込み。
  - カーブの内側 1800 を通る道筋は半径 1128 になり、最高速のままでは曲がれない（中心線なら 2928）。

## 0.76 直近の作業（2026-09-26）: ゴールした車の当たり判定 ＋ ミニゲームのエラーチェック（調査のみ）

- `BP_VehicleBase::ShowGoalCelebration` の先頭に処理を追加：`GetComponentsByClass(PrimitiveComponent)` → ForEach → `SetCollisionResponseToChannel(Pawn, Ignore)`。
  ゴールした時とタイムアウトの両方の経路がここを通る。ほかのチャンネルは不変。
  - `Tools/Test/race_series.py`：毎フレーム「ゴール済み=Ignore／未ゴール=Block」を検査する。3回×4レースで違反は0件。
  - CPU の時間切れは36回中2回。どちらもふさがれたのではなく、遅くて時間内に届かなかった（1回は位置を記録していないため原因は不明）。
- 重機選択画面のカメラは BP_RaceCamera ではない。タグ `ShowroomCam` の CameraActor で、位置 (1800,−6000,470)、yaw 180、pitch −6、水平画角 90、16:9 固定。
  今回足したものは画角の外で、いちばん近いスタート側のふたで 0.8° 外れている。
- ミニゲームの往復を確かめるツール：`Tools/Test/mini_check.py`（`arm` / `land_minigame` / `set_humans` / `report`）。
  盤面からの往復を13回行い、報酬・音・その後の進行はすべて正常だった。
- 見つかった問題（未修正）：
  - `UDoborokuGameLibrary::GetBoardHumanPlayerCount` が `Clamp(Humans,1,4)` なので、人間0人でも1Pが人間扱いになる。
  - `WBP_RaceInfo` の「3回戦中」が固定の文字で、実際は4レースある。
  - 下水道管の分割画面では、共通の表示が人数分重複する。
  - 同点は番号の若い順で決まるので、全員0点でも1Pが1位の報酬を得る。
  - Map Check：ライン類の DrawScale Z が 0 で11件。
  - `Town_AmbientTraffic` が削除済みの街路5枚を参照している。

## 0.75 直近の作業（2026-09-26）: 重機レース コース改修 第2段階（道幅2倍・アーチ天井など）

- 並べ直し：`Tools/Race/course_widen.py`（`plan()` / `apply()` / `restore()`）。道の内幅 ±2400、中心 Y はアスファルト 0 / 雪 7000 / 泥 14000 / 砂利 26000。
  118アクターを移動。障害物・ヒントの横の位置は2倍、SafeY = 新中心 + (元SafeY − 元中心)×2。FieldBox / GoalBox の Y は 2400。床は Y −3500〜35000。
  移動前の座標は `Saved/race_course/widen_backup.json`。
- 雪だるまの `OscillationRange` 600→1200。インスタンスでは編集不可なので、`BP_MovingObstacle_Snowman` の BP デフォルトを変更。
- 天井：`Ceiling_Asphalt/Mud/Snow/Gravel` を削除。`Arch_<コース>`（SM_RaceArch_1000、X −1600、X スケール 15.1）と、`ArchEndCap_<コース>`（X 13475）・`ArchStartCap_<コース>`（X −1650）を置いた。
  スタート側は開いていたので `StartWall*`（X −1650..−1600、Z 0..800）も追加。コリジョン BlockAll、影なし、マテリアル MI_Wall。
- `M_GoalChecker` の TexCoord VTiling 12→24（MI_GoalChecker と MI_GoalChecker_Snow の2つだけが使う）。
- `BP_GM_RaceTest::ForceFinishRemaining`：先頭に ForLoop を追加。まだゴールしていない車のうち X が最大のもの（`ForceBestVehicle` / `ForceBestX`）を1台ずつ登録し、お祝いを出す。
  そのあとは元の ForEach で入力を止める処理が走る。強制タイムアウトで確認：X 10919 / 9445 / 3000 → FinishOrder [3(既にゴール), 2, 1, 0]。
- 色：`MI_Obstacle_Snowman` の TintColor (0.8,0.22,0.1)→(0.8,0.8,0.8)、`MI_Obstacle_Snow` の TintColor (0.26,0.36,0.58)→(0.55,0.55,0.55)。
  親・岩・ひび割れ・ライトは不変。画面の RGB：雪だるまの体 (243,157,113)→(240,237,235)、雪の障害物 (180,201,226)→(222,224,229)、雪の道 (247,246,245)。
- カメラ（`Tools/Test/race_cam_test.py` を新しい幅とアーチに合わせて更新）：第1段階の対策は保たれている。
  - 壁から200で横を向くと、アームは 1°あたり最大 114.3 縮む（第1段階と同じ）。Y −1000 ではどの向きでも縮まない。
  - アーチまで最小 220。
- 未解決：CPU2（ブルドーザー）が4コースとも時間切れ。先にゴールしてゴールライン上に止まった CPU（同じ車線、SafeY +1800 側）に、ちょうど 702 後ろでふさがれている。
  古い道幅でも同じ仕組みなので既存の不具合の可能性が高い（未確認）。直し方は未決定。
- 人間1人と人間4人で4レースずつ最後まで走行し、ボードへ戻ることを確認。

## 0.74 直近の作業（2026-09-26 深夜）: 重機レース コース改修 第1段階（カメラの壁抜け対策）

仕様書 `Docs/ミニゲーム関連/重機レース/仕様書/RaceCourse_Spec.md`。第0段階の調査結果は同じ日の会話の報告にある（コースは Y=0 アスファルト / 3000 泥 / 6000 雪 / 9000 砂利）。
- `BP_VehicleBase` の SpringArm：`bDoCollisionTest`=true、ProbeSize 12→25（ProbeChannel は元から Camera）。4種の子クラスは SpringArm を上書きしていない。
- Camera チャンネルだけを Ignore にした（他のチャンネルは不変）：`BP_VehicleBase.CollisionBox`（プロファイル名は Pawn→Custom、ObjectType は Pawn のまま）、
  4種の子クラスのコリジョン付きメッシュ（BodyMesh・CabMesh・車輪・ブレード等。これが Block のままだと後ろの重機にカメラが寄る）、
  `BP_RaceObstacle.CollisionBox`、`BP_MovingObstacle_Snowman.CollisionBox`、**`Lvl_RaceTest` に置かれた障害物・雪だるま34個のコンポーネント**
  （レベルのインスタンスが値を保存していて、BP を変えても反映されなかった）。壁・天井・EndWall は Block のまま。
- PIE 確認（`Tools/Test/race_cam_test.py`）：第0段階の4つの状況を含む10通りで、カメラは壁の内側（壁まで 25＝Probe）、ニアプレーンの四隅も壁の内側（最小 22.9）。
  障害物の真後ろ・真横、ほかの重機が 500〜1000 後ろでもアームは 1200 のまま。壁ぞいに滑るときの揺れはなし。壁へ向きを変えると 1°あたり最大 114 縮む（連続的）。
  エディタ最小化のためスクリーンショットは未取得。

## 0.75 直近の作業（2026-09-26 深夜）: クイズ問題25問の内容修正・ルビ統一

- **問題内容の修正**（`DT_QuizQuestions`、ユーザーとの対話で1問ずつレビューして修正）：
  - Q02：選択肢の「水門」→「下水処理場」（水門も"川の水を町に入れない"機能を持ち紛らわしいため、`DT_MajorConstructions`の枠内で統一）。
  - Q03：「川をわたるために人や車が通るものは？」（答えが自明で簡単すぎる）→「橋を作る前に地面の強さや地盤を調べることを何というでしょうか？」（地質調査）に全面差し替え。ユーザーの要望「ゲーム仕様に寄せず実際の土木知識で」を反映。Q12「測量」（高さ・形）とは別工程として区別。
  - Q05：選択肢の「工事」表記の有無が不統一（耐震補強/舗装**工事**/掘削/点検）だったのを全選択肢とも名称のみに統一。ゲーム内表記（`DT_DisasterPreventions`）は一貫して「耐震補強」のみで「耐震工事」という表記はプロジェクト内に存在しないことを確認した上で判断。
  - Q07：選択肢の「ダム」（ダムも水をせき止める機能があり紛らわしい）を除去し、問題文も「門を開けたり閉めたりして水の量を調整する」という水門固有の構造を明示する形に変更。Q06（ダム＝貯水）とテーマが近すぎるという指摘への対応。
  - Q10：旧「地震のあと安全確認をすることは？」（答え=点検、他の点検系問題と重複気味）→「ダムには貯水以外にどんな役割があるか」（答え=電気、水力発電）に全面差し替え。
  - Q16：「土を運ぶために使われる車」（答え=ダンプトラック、選択肢のブルドーザーと紛らわしい）→「荷台に土や砂を積んで、遠くまで運ぶための車」（荷台の有無で区別）。
  - Q21：「土をすくったり穴をほったりする重機」（答え=ショベルカー、同様にブルドーザーと紛らわしい）→一度「うでの先についたバケットで土をすくい」という案を提示したが、ユーザーから「答えを知らないと"うで"の意味を理解できない」との指摘を受け、部品名を使わず動作だけで表現する「土を深くほって、すくいあげることができる重機」に再修正。
  - Q22〜Q25を新規追加（21問→**25問**）：土砂崩れ（Disaster、Q9と同じ4択の正解違い版）／下水処理場の放流先＝川や海（MajorConstruction）／防災の定義（Disaster、選択肢が防災/復興/避難/救助という災害関連語で統一——最初の案「観光/貿易/農業」は簡単すぎると却下）／水門は大雨のとき閉まる（DisasterPrevention）。
- **ルビの見落とし修正**：ユーザー指摘「地震の`震`は小4までで習わないのでルビが必要」を機に、Web検索で学年別漢字配当表を確認（震・盤＝学年配当外、機＝小4、災・害＝小4、策・閉＝小6）。地震（Q05/Q09選択肢/Q22選択肢/Q24）・重機（Q21）・災害（Q22/Q24）・対策（Q24）・閉める/閉まる（Q07/Q25）のルビ抜けを修正。
  Q16の「(にだい)」という丸括弧表記がリッチテキストの`<ruby>`タグ形式になっておらず他の全問題と表示方式が異なっていた（実際のふりがな表示にならない）ため`<ruby text="にだい">荷台</>`に統一。Q22の「くずれて」もQ08/Q18の「崩れる」＋ルビのスタイルに合わせて統一。
- **PIE確認**：タイトル→モード選択→プレイヤー設定→ゲーム開始説明確認→`StartRegularQuiz`→`OnMoveConfirmedGameModeHandler`→`RequestConfirmCellScreen`を繰り返し、全25問のテキストを1問ずつ確認（8問ずつのバッチに分割）。全問`bQuizWidgetOpen=True`で正常表示、シャッフル・ルビとも問題なし。
  - **テスト手法の注意点**：`StartRegularQuiz`/`CloseRegularQuiz`を1回の呼び出し内で20回以上連続して呼び続けると、内部状態（`bQuizWidgetOpen`等）が乱れ、ウィジェットが表示されないまま`bQuizResolved=True`になる現象が発生した（`QuizRemainingPool`が尽きるタイミング付近で起きやすい）。実際のプレイでは起こらない、高速連続テスト特有の副作用。8問程度のバッチに区切り、都度`bQuizWidgetOpen`を確認しながら進めると安定した。

## 0.74 直近の作業（2026-09-26 夜）: 損傷した橋の渡り方（橋の横を泳ぐ）＋損傷後の橋モデル

- **仕様（ユーザー決定）**: 地震で橋が損傷しているあいだ、マス6→7の区間を進む駒は、折れた床の上を通らない。橋の横（カメラ側、橋のローカル +Y に3000）へ寄り、川を泳いで渡り、対岸でルートに戻る。橋がまだ無い場合は今まで通り、ルートの線上を泳ぐ。
- **実装**: `ADoborokuBridge::UpdateDetour`（`Source/doboroku_dev/DoborokuBridge.*`）。駒の BP は毎フレーム `Lerp(MoveStartLocation, MoveTargetLocation)` で位置を置くので、橋アクターが駒の後（`AddTickPrerequisiteActor`）に横のオフセットを足し、向きを進む方向に合わせる。盤面カメラ（プレイヤー0のポーン）は橋の後に動くように設定している。
  - 回り道にするのは、橋の中心線に沿って川をまたぐ区間で、その区間を歩き始めた時点で `ShownState == Damaged` のときだけ。駒が止まるたびに記録を消すので、次の移動では改めて判定する。
  - 寄る・戻るの範囲: `DetourOutStart`（区間の始点から1500）〜`DetourOutEnd`（橋のローカル X −3800）で寄り、`DetourInStart`（+8200）〜区間の終点で戻る。川は橋に対して斜めに流れているので、非対称になっている。
  - 回り道の線上では `SwimZone` の箱の外まで水があるので、回り道中の駒は箱の判定を省き、水深だけで泳ぐかどうかを決める。岸の水の中では、地面に沿って歩いて入る。
- **モデル**: `橋_損傷後.zip` → `/Game/Doboroku/Map/Models/Bridge_Damaged2/SM_DT3D_Bridge_Damaged2`（10000に焼き込み）。`Facility_Bridge.DamagedMesh` の相対位置 z −2560、スケール (1.09, 1.254, 1.09)（両端の床の高さと幅を通常の橋に合わせた）。仮モデル `SM_DT3D_Bridge_Damaged` は元に戻せるよう残してある。
- **PIE 検証**: `Tools/Test/bridge_detour_test.py`（setup→build→damage→cross→report）。
  - マス6→7で、駒が横へ3000寄り、水に入る時点で寄り切っていた（向きは169°＝橋と平行）。
  - 泳いでいるあいだ腰は −160（水面）、上陸後は地面から最大32の高さで歩き、マス7に到着した。
  - 同じ区間を2回目に渡るときも回り道になった。
  - ユーザーは「損傷した橋の上を歩いてしまう」と報告していたが、今回の検証では損傷中は必ず泳いでいた（再現しなかった）。
- 検証中に PIE が一度停止・再開した（ログ 09:36:29）。原因はわからない。今回の変更に PIE を再起動する処理はない。

## 0.73 直近の作業（2026-09-26 深夜）: クイズの正解・不正解の効果音（SourceArt/Audio/QuizSE_UE の仕様書）

- 取り込み：`/Game/Audio/SE/Quiz/SE_Quiz_Correct`（1.79秒）、`SE_Quiz_Wrong`（1.22秒）。どちらもループなし・`SC_SE`。
- 正解の発表 = `BP_DoborokuGameState` の `ResolveQuizResults`（通常クイズ）／`ResolvePostGoalQuizResults`（ゴール後クイズ）。どちらも Blueprint。
  全員の回答がそろったとき（`QuizRevealAfterPause`／`PostGoalRevealAfterPause` の約1秒の間のあと）も、時間切れ（`QuizTimeoutWatcher`／
  `PostGoalQuizTimeoutWatcher`）も同じ関数を通る。関数の先頭の「解決済みなら何もしない」分岐で1問1回に限られる。
- 挟んだ場所（2か所、`Tools/Audio/quiz_se_insert.py`）：既存の For Each Loop（得点を加える方）の Completed と `Call On Quiz Resolved`／
  `Call On Post Goal Quiz Resolved` の間。
  `Set QuizSEAnyCorrect=false` → ForEachLoop（`QuizParticipants`／`PostGoalQuizParticipants`）で `IsPlayerQuizCorrect`／`IsPostGoalQuizCorrect` が
  true なら `Set QuizSEAnyCorrect=true` → Branch(QuizSEAnyCorrect)：Play Sound 2D `SE_Quiz_Correct`（1.0）／`SE_Quiz_Wrong`（Volume Multiplier 0.25、ノードのピン）
  → 元の `Call On ... Resolved`。新しい変数は `BP_DoborokuGameState.QuizSEAnyCorrect`（bool）だけ。得点・判定・順番は変えていない。
- 得点音との関係：`UDoborokuScorePopupWidget` は `IsTurnInputBlocked` が解けるまで待つ（クイズ画面の表示中は `bQuizWidgetVisible` で止まっている）ので、
  得点のポップアップと得点音は画面が閉じてから 0.6 秒後。正解の音（発表の瞬間）とは重ならない（コードで確認。耳では未確認）。
- PIE 確認（`Tools/Test/quiz_se_test.py`、開始説明を開いたまま進行を止めて関数を直接呼ぶ）：人間だけ正解→正解、CPU だけ正解→正解、全員不正解→不正解、
  全員時間切れ（20秒、-1のまま）→不正解、ゴール後の正解・全員不正解→正解・不正解。どれも発表は最後の回答の約1秒後に1回だけで、回答した瞬間には発表されない。
  音そのものは Python から観測できないので、同じ実行線上で分岐を決める `QuizSEAnyCorrect` の値で確認した。`/Game/Doboroku` の Blueprint 35個がエラー・警告なし。

## 0.72 直近の作業（2026-09-26 深夜）: 盤面の効果音（SourceArt/Audio/BoardSE_UE の仕様書）

- 取り込み：`/Game/Audio/SE/Board/`（SE_Board_GameStart / Footsteps / DiceRoll / DiceStop、SE_UI_Button。Looping と SC_SE・SC_UI は仕様書どおり）。
- 既存の実行線に「挟む」形で追加（元の処理の順番は不変、C++ 変更なし）。挟み込みは `Tools/Audio/board_se_insert.py`、毎フレームの確認は `Tools/Audio/se_monitor.py`。
  - 開始音：`WBP_PlayerSetup` の `On Clicked (Btn_ConfirmStart)` の直後（Cast To GameMode の前）。
  - ボタン音：`WBP_TitleScreen`（Btn_Start / ModeNormal / ModeSevenTurn / ModeBack）、`WBP_PlayerSetup`（ConfirmStart 以外の8つ）、`WBP_Result`（PlayAgain / TitleBack）の OnClicked の直後。
    `WBP_Result` の2つだけは直後に OpenLevel するので、Play Sound 2D ではなく **Spawn Sound 2D（Persist Across Level Transition = true）**（2026-09-26 変更）。
    ワールドを持たない AudioComponent になり、レベル切り替えで止まらない（PIE で、押した直後に再生中・長いループ音で切り替え後も再生中を確認）。
    `BP_DoborokuGameMode.OnGameStartExplanationConfirmed`（IsValid 分岐の then の直後）、`OnTileExplanationConfirmed`（先頭。表示中の手番が CPU なら鳴らさない）。
    `BP_DoborokuGameState.SubmitQuizAnswer` / `SubmitPostGoalQuizAnswer`（受理の分岐の then の直後。`Player.IsCPUPlayer` なら鳴らさない）、
    `SubmitConstructionChoice` / `SubmitPreventionChoice`（pending の分岐の then の直後。呼び出し元は人間の UI だけ）。
  - 足音：`BP_PlayerPiece.MoveToCellIndex` の `Set bIsMoving=true` の直後で `FootstepAudio` にループ開始（再生中なら何もしない）、EventGraph の `Set bIsMoving=false` の直後で Stop。
  - サイコロ：`BP_Dice` の `OnDiceRolledHandler`（`Set bRolling=true` の直後）で `DiceRollAudio` にループ開始、`ResolveDiceLanding` の `Set bRolling=false` の直後で Stop → DiceStop。
- PIE 確認：7ターン（人間1）と通常（人間2）。回転・足音のループが状態と毎フレーム一致（人間14回・CPU28回、同時再生は常に1つ）、ミニゲーム往復後も同じ。
  単発の音は Python から観測できない（`au.DumpActiveSounds` はエディタ側のデバイスを見る）ので、実行経路で確認した。耳での確認は未実施。
- 見つけた既存の不具合（未修正・原因特定済み、2026-09-26）：7ターンモードで**最終ラウンドの最後の手番のプレイヤーがミニゲームのマスに止まる**と、
  ミニゲームから戻ったあと進行が止まる。再現：`Tools/Test/repro_final_minigame.py`（`R.go(minigame=True)`、CPU4人・CurrentRound=7・出目2固定で4Pだけミニゲームマス4へ）。
  対照（`minigame=False`）は L_Result に到達する。原因は盤面側：`TakeTurn` の中で `AdvanceTurn`（CurrentTurnIndex=人数）→ `RunRoundEndSequence` →
  `CheckGameEnd`=true → `OnGameEnd`（`TurnResultGameEnded`=true）まで同期で決まるが、GameMode の `WaitGameEndPresentation` は入力ブロック解除を待つ間に、
  到着後のミニゲーム遷移（`OnCellScreenConfirmedGameModeHandler` → `SaveStateForMinigame` → OpenLevel）が先に走る。
  保存にはゲーム終了の状態が含まれず（CurrentRound=7・CurrentTurnIndex=4 だけ）、復帰後は `GetCurrentPlayer`=None のまま
  `ScheduleNextTurn` が何もせず、ゲーム終了もラウンド終了も誰も呼ばない。ミニゲーム側（`ReportResult` / PipeCleaner）は順位と `bMinigameResultPending` だけを書く。

## 0.71 直近の作業（2026-09-26 深夜）: グレードアップ防御の演出／丘の斜面の舗装／WP参照エラー／ミニゲームの人数

- **「災害マスで何も起きない」**：橋をグレードアップしていると、次の災害を1回だけ防ぐ（DT_GradeUps で DefendsAgainstDisaster=1 は橋だけ）。
  `ProcessDisasterCandidate` のグレードアップ防御の5経路が安全ポイントを足すだけで `DisasterDefendedScratch` を立てていなかったため、
  被害も「防いだ」演出も出ず、何も起きないように見えた。各経路の末尾に `Set DisasterDefendedScratch=true` → `Set DisasterDefenderPlayerNumScratch=UpgradedByPlayer` を追加。
  演出側（橋・豪雨・地震の建物）は、自分の施設ではなくグレードアップで防いだときに「グレードアップのおかげ」「グレードアップした施設が守ったよ」を出す。
  PIE で橋のグレードアップ→地震（橋）、橋のグレードアップ→豪雨（内水氾濫）の両方で演出メッセージが出るのを確認。
- **丘の斜面の舗装**：`town_fill.py` の `SLOPE_NEAR_WATER` を 3.0→0.35 にし、Fill を再生成（変更チャンク54、`Fill_09_10` 削除。変更前は
  `town_fill_plan_all.before_slope.json`）。川上流の両岸などで舗装が斜面にかぶらないことを PIE の上空撮影で確認。
- **WP 参照エラー**（`BuiltSwitch_RoadPaving` → `Prop_Work_06R` ほか）：参照される `Prop_Work_06R/06L` を `is_spatially_loaded=False` に。
  `ADoborokuHouseLot` のメッシュ未設定の部品は Cube の仮メッシュ＋非表示にして MapCheck の「NULL StaticMesh」警告を解消。MAP CHECK は 0 エラー
  （残る2警告は `WaterBodyOcean` のメッシュキャッシュで既存のもの）。
- **ミニゲームの人数**：`UDoborokuGameLibrary::GetBoardHumanPlayerCount`（GameInstance の SavedPlayers のうち CPU でない人数）を
  `BP_GM_RaceTest`（`NumHumanPlayers`）と `BP_GM_PipeCleaner`（`GetHumanPlayerCount`）が読む。PIE で人間2人→両ミニゲームとも2人操作を確認。

## 0.70 直近の作業（2026-09-26 夜）: 通しプレイ20回／ミニゲーム結果画面／最終結果の内訳／マップ100区画点検

- **通しプレイの自動運転**（`Tools/Test/autoplay.py`）：エディタ内の Slate tick コールバックが、タイトル→モード選択→開始→開始説明→
  （人間役の）サイコロ・停止・移動確定・マス説明・建設/防災メニュー（`DebugAutoChoose`）・クイズ回答→ミニゲームの開始画面・結果画面の決定→
  最終結果（`L_Result`）までを操作し、90秒進まなければ「停止」として状態を記録する。`batch([dict(mode, humans, skip_minigame, speed, mini_speed)...])`
  で結果画面に着くたびに PIE を止めて次を開始。状況は `Saved/autoplay_status.json`／`autoplay_batch.json`、その回のログのエラーは `errors()`。
  - 通常モード10回・7ターンモード10回（人間0/1人、ミニゲームあり/スキップ）を実行し、**全20回が結果画面まで到達、停止0・エラー0**（盤面5倍速・ミニゲーム2倍速）。
  - 1回目で見つけて直した不具合：(1) `BP_BoardCamera` の BeginPlay で、ミニゲームから戻った直後（まだ Pawn を操作していない）に
    `GetController→SetControlRotation` が空の参照を読んでいた → `IsValid` の分岐を追加。(2) 新しい防災メニューが持ち主 WBP の構築中に
    兄弟ウィジェット（旧 `PadNav`）を親から外し「Array has changed during ranged-for iteration」の Ensure → 外さず非表示にし、`PadNav` はアセットから削除。
  - レースの結果画面は「決定待ち」の仕様（押さないと止まる）。運転役が押すようにした。
- **ミニゲームの結果画面を資料どおりに作り直し**（C++ `UDoborokuMinigameResultBoard`）：`WBP_RaceResult` と `WBP_PipeCleanerResult` は
  「遊び方」の画像の上に `P1 8点` を並べただけの仮画面だった。`Docs/ミニゲーム関連/リザルト画面/リザルト画面.png`（`T_MGResult_BG`）を背景に、
  順位順の4行へ 共通アセットのプレイヤー帯（`T_MGResult_Bar_1P..4P`）・点数・「Nい」を表示。点数は GameState の `Points`（レース）／`PlayerScores`
  （パイプ掃除）を毎フレーム読む。パイプ掃除は同点を時間で順位付けするので `FinalRanks` が矛盾なく使えるときはそれに従う。両 WBP の先頭の子として追加
  （旧背景・文字行は非表示、豆知識の行はそのまま上に出る）。
- **最終結果パネルの内訳を仕様書12.3どおりに**（C++ `UDoborokuResultPanelExtras`、`WBP_PlayerResultPanel` に重ねる）：「獲得コイン」行に所持コイン枚数が出て、
  順位ボーナスがどこにも無く、各行の和が「合計」と合わなかった。パネル画像は変えず、行の見出しを「のこりコイン」に被せ、値を余りコインのポイント（3枚=1、最大3）に、
  ヘッダーに「じゅんい +N」（合計−他の全項目）を表示。`SetResult` が再度走っても崩れないよう、元の `TXT_Coins` は隠して自前の文字で出す。PIE で4人とも和が一致。
- **マップ100区画点検**（`Tools/TerrainGen/map_sweep.py` の `pie_sweep(range(100))`：PIE のカメラを10×10の区画へ順に動かして HighResShot。
  SceneCapture は白飛びして使えない。一覧は `sweep_sheets.py`）。見つけて直したもの：
  - 海の岩（`SeaRock_*`）と岩のフォリッジが真っ白 → 新しい `M_RockSolid`（灰褐色＋上向き面は苔色）を割り当て。ゴール前の舗装に食い込んでいた `SeaRock_5` を削除。
  - ゴール右の岸に高さ約2000の丘があり、舗装（`Fill_*`）がその上にかぶさっていた → 地形をならし（変更前 `goal_mound_backup.json`）、`ground_all.json` の該当部分を更新し、
    `Fill` のチャンク 01_00/01_01/02_00/02_01 を再生成。
  - 陸上・舗装・川の中にあったフォリッジの岩10個を削除（川面の明るい楕円は水面下の岩だった）。
  - 北の森の枯れ木 `FT_Tree_07` 455本のうち8割を `FT_Tree_01/02` に置き換え（元の位置は `deadtree_backup.json`）。
  - 支流が舗装の真ん中から丸い端で突然始まっていた → 暗渠の吐き口（`Tools/TerrainGen/culvert_head.py`、`Culvert_*`：頭壁・暗い開口・袖壁・天井スラブ）。
  - ゴール周辺・海沿い・川沿いの何も無い広い舗装 → ポケットパーク11か所（`plan_plazas.py`→`build_plazas.py`、`Plaza_NN_*`：芝生・テーブル・ベンチ・植え込み、
    ゲームカメラの視界（マスの南）では木を置かない）。
  - 未対応：丘の斜面にかぶさった舗装（川上流の両岸など、既知）、海の水際が段々に見える所、北の丘のもや。
- 仕様書 §7.1 にも改訂（2026-09-26、グレードアップは完成した施設からいつでも）を追記。

## 0.69 直近の作業（2026-09-26 夜）: BGM・効果音／新しい建設・防災メニュー（MasuMenu v1.0）／高層ビル差し替え／マスの台座

- **BGM・効果音（C++ `UDoborokuAudioDirector`、GameInstanceSubsystem＋FTickableGameObject）**：これまでタイトル・盤面・ミニゲームのBGMはどこからも鳴っていなかった。
  レベルと GameState を毎フレーム見て曲を選び、クロスフェードする。`Doboroku_Main`＝`GameState.ActiveTurnOrder`/`TurnOrderPlayers` が空なら `T_BGM_Title`、
  それ以外は `T_BGM_Map`。`Lvl_RaceTest`/`Lvl_PipeCleaner`＝`レースゲームBGM`（アセットを looping=True に変更）、結果（`ResultActive`/`bResultsFinalized`）で
  `ミニゲーム結果発表_BGM`。`L_Result` は従来どおり `BP_ResultGameMode` が鳴らす（このサブシステムは何もしない）。
  効果音：得点ポップアップ（`UDoborokuScorePopupWidget`、増えたとき）とパイプ掃除の得点で `得点音`、ミニゲーム開始で `レースゲーム_開始ボタン`、レースのゴールで `レースゴール`。
  豪雨の演出中は `Rain_Heavy_Ext_Cue`（`ADoborokuRainDisaster::SetRain` から `SetRainAmbient`）。PIE で タイトル→盤面→豪雨（雨音あり→止まる）→パイプ掃除→結果ジングル→盤面 を確認。
- **仕様書**：`Docs/土木すごろく_ゲーム仕様書_確定版_v1.0.md` の冒頭に「改訂履歴」を追加し、§4.1（席順）・§4.4/§7.5（ゴール後クイズ上限なし）・§10.4/§11.1（防災成功＋2）に【変更】を追記。
  さらに 2026-09-26 合意の §7.1 変更（完成した施設は他が未完成でもグレードアップ可、1回に1つ）も実装した（下記）。
- **ガラス高層ビル6棟を差し替え**（`Tools/TerrainGen/tower_swap2.py`、元の値は `tower_swap2_backup.json`、`undo()` で戻る）：`Town_Bld_01/02/04/06/10/12` を Tripo の中層建物に。
  道路の方を向け、道路・家・敷地・公園・木と重ならない最大の大きさ（0.6〜1.0）と位置（最大1600移動）を探索。04・06 は 0.65 と小さめ。PIE で見た目確認済み。
  現在のガラスタワー自体が隣の建物や木に食い込んでいた所もあった。
- **マスが芝にはみ出す所に舗装の台座**（`Tools/TerrainGen/cell_pads.py`、アクター `CellPad_*`、フォルダ Board/CellPads）：マスの外周直下にレイを落として芝（Landscape）が出る
  マス 1・5・14・15・19・20・21・22 に、歩道と同じタイル（`M_Tile_1_Dark`）の円盤（半径1480、STARTは4500角）を敷いた。舗装前の区間（START・マス5）は砂利の台座 `CellPad_NN_Dirt` を
  `BuiltSwitch_RoadPaving.HideWhenBuilt`、タイルの台座を `ShowWhenBuilt` に追加（道路舗装で切り替わる）。敷設後、同じレイ検査で芝の突き抜け 0。
- **建設マス・防災マスのメニューを MasuMenu v1.0 に作り直した**（`SourceArt/UI/MasuMenu/` に資料一式を展開。依頼文①②）
  - C++ `Source/doboroku_dev/DoborokuMasuMenu.*`：共通の行 `UDoborokuOptionRow`（`/Game/UI/Common/WBP_OptionRow`）、`UDoborokuPlayerPanel`（`WBP_PlayerPanel`）、
    `UDoborokuWarningBar`（`WBP_WarningBar`）、画面 `UDoborokuBuildMenu`（`/Game/UI/BuildMenu/WBP_BuildMenu`）・`UDoborokuDisasterMenu`（`/Game/UI/DisasterMenu/WBP_DisasterMenu`）。
    Enum `EOptionRowState/EOptionRowMark/EOptionRowTagStyle/EFacilityState`、行構造体 `FBuildOption`/`FDisasterOption`（C++）と DataTable `DT_BuildOptions`/`DT_DisasterOptions`（CSV 取り込み）。
    テクスチャ35枚は付属スクリプトで `/Game/UI/Common/Textures/` に取り込み（「完了: 35/35」、サイズエラーなし）。
  - 座標・サイズ・色・文字サイズは仕様書の表どおり。背景は `Img_Dim`（黒55%）のみ、テクスチャは半分のサイズで Draw As Image、メニュー表示中は名前に "HUD" を含む常時表示ウィジェットを Collapsed、
    入力モードは開くとき UI Only、閉じたら Game And UI。上下（十字キー・スティック・W/S・矢印）で選べる行と「何もしない」だけを移動、A/Enter/Space で決定、マウスのホバー・クリックも可。
  - ゲームへの組み込み：`WBP_ConstructionChoice` の旧 `ConstructionMenu`（`UDoborokuConstructionMenuWidget`）と `WBP_DisasterPreventionChoice` の旧 `DisasterMenu` を外し、
    それぞれ `WBP_BuildMenu`/`WBP_DisasterMenu` を `MasuMenu` という名前で追加。GameMode の開閉の流れは変えていない（`bBindToGame` で GameState から Setup し、決定は
    `SubmitConstructionChoice` / `SubmitPreventionChoice` を呼んで持ち主の WBP を閉じる）。旧 C++ クラスは残してある（未使用）。
    （追記 2026-09-26 19:45：`WBP_DisasterPreventionChoice` には旧 `DisasterMenu`（`UDoborokuDisasterMenuWidget`）が保存後も残っていて、
    `MasuMenu` と互いの兄弟を非表示にし合っていた（構築順で MasuMenu が後なので動いてはいた）。旧 `DisasterMenu` を削除して保存し、Root は `BG`＋`MasuMenu` のみ。
    PIE で防災マスのメニューが MasuMenu で開くことを確認。続けて未使用の旧クラス `DoborokuDisasterMenuWidget.*` と取り込みスクリプト
    `Tools/UI/import_disaster_menu.py` を `Saved/RemovedCode/2026-09-26_DisasterMenuWidget/` へ退避（ビルド成功を確認）、
    旧テクスチャ `/Game/Doboroku/UI/DisasterMenu/`（19枚、参照なし、元PNGは `UI_DisasterMenu.zip` に残る）を削除。
    同じPIEで修復・点検も実操作で確認：豪雨で「市街地の浸水」→ 防災メニューの5行目に「市街地の浸水の修復」→ A で コイン−2・安全+1・被害解除。
    橋＋防災4種完成・被害なし → 4行「かんせいずみ」＋「点検」→ A で コイン−1・安全+1・InspectionCount+1（点検演出へ）。）
    （追記：`GetDamageRepairOptionInfo`／`GetInspectOptionInfo`／`GetPreventionBuildOptionInfo` が、`PreventionChoicePlayer` 未設定時に
    `Get Coins` を読んで「アクセスはありません」のランタイムエラーを出していた（純粋ノードの AND は短絡しない）。3関数とも `Get Coins` を
    新しい C++ `UDoborokuGameLibrary::GetPlayerCoinsSafe(Player)`（None なら0）に置き換え。PIE で未設定時にエラー0、設定時の選択可否が従来どおりを確認。）
    （追記：修復6種・点検の専用アイコンを作成。`Tools/UI/make_repair_icons.ps1`＋`RepairIcons.cs`（System.Drawing で合成）→ `SourceArt/UI/RepairIcons/` →
    `/Game/UI/Common/Textures/T_Icon_Repair_{Dam,UrbanFlood,Sewage,Landslide,Bridge,Building}` と `T_Icon_Inspect`（各 `_Disabled` 付き、既存アイコンと同じ UI/ミップなし設定）。
    修復＝関係施設の絵＋右下にスパナとハンマーのオレンジのバッジ、点検＝楕円枠の中を空と丘に描き直してチェック表と虫めがね＋緑のチェックバッジ。
    `_Disabled` は T_Icon_Levee→_Disabled の画素から当てはめた変換（R≈0.77×輝度＋0.14×元色）で作るので既存の無効表示とそろう。
    `DoborokuMasuMenu.cpp` の `MMRepairs` と点検行の画像名を差し替え。PIE で修復5行（1行はコイン不足で灰色）と点検行の表示を確認。
    修復で行が増えて `Layout()` が行を縮小（上辺中央を軸）したとき、▶カーソルが x=290・高さ+12 の固定のままで左下にずれていた →
    `UDoborokuMasuMenu::RowScale` を保存し、カーソルを縮小後の行の左端・縦中央に合わせて大きさも縮める（縮小なしなら従来と同じ位置）。PIE の9行表示で確認。）
  - 建設：1つのリストで「未完成→建設」「完成→グレードアップ」「強化済み→グレードアップずみ（灰色）」。グレードアップを選んだときは `bConstructionUpgradeMode` をその行に合わせてから Submit する。
    ルール側も合わせて、`UpgradeMajorConstruction` の「主要建設物がすべて完成」条件を外した（AND の B を true に固定）。CPU は `HandleConstructionCell` の CPU 分岐を
    新しい `UDoborokuGameLibrary::CPUConstructionTurn`（建設とグレードアップの支払える候補からランダムに1つ、CPU 行動結果 Kind 1/2/6 を記録）に付け替えた。
  - 防災：仕様書どおり防災建設4行（鍵＋「橋ができてから」、「かんせいずみ」）。仕様書の要確認#1（修復・点検）は、ゲーム仕様書7.2の行動が消えないよう、
    ルールが提示するときだけ修復行（関係する施設のアイコン）と点検行を下に追加している（行が多いときは間隔を詰めて縮小）。
  - モック C・D・E（建設）、A・B・C（防災）は `UDoborokuMasuMenu::OpenMasuMenuMock(World, bBuild, "C")` で開ける（テスト用。`/Game/UI/*/Test/WBP_*_Mock*` は
    エディタのプレビュー用）。PIE を 1914×994 の別ウィンドウで撮って `3_Tools/crop_content.py`（Content の16:9部分を切り出して1920×1080に）→ `compare_screenshot.py` で比較。
    画像部品はモックと完全一致。差が出たのは選択肢名の文字だけ（丸ゴシック体が無く BIZ UDゴシック Bold で代用しているため）。
  - 実プレイで 1P が建設マスに止まり、十字キー下→A で堤防を建設（コイン3→0）、メニューが閉じて HUD が戻ることを確認。
  - 自動テスト用に `DebugAutoChoose()`（ランダムに選べる行を決定）がある。

## 0.68 直近の作業（2026-09-26）: 結果BGMのループ／橋の上の濁流／NPC車の挙動と接触／デバッグ表示の二重表示

- **結果BGM**：`T_BGM_Result` を `looping=True` にして保存。
- **橋の上の濁流（豪雨・川の氾濫）**：濁流の水面 `Flood_RiverSurge`（`SM_FloodRiver`）は z=190 の平面で、橋の路面（z≈40、
  `SM_DT3D_Bridge_Normal` をレイで実測。半幅≈1850・半長≈5450）より上にあった。`Tools/TerrainGen/flood_build.py` の
  `build_river_mesh()` で、橋の周りだけ水面を z=−60 まで沈め（橋の幅+150 の内側は完全に、そこから川沿いに1200・橋の長さ方向に1000で
  190 へ戻す）、濁流が橋の下を流れるようにした（`BRIDGE_*` 定数、`_surface_z`）。PIE で橋を建設→氾濫させて、路面が乾いていることを確認。
- **NPC車（`ADoborokuAmbientTraffic`、C++）**
  - 「とんでもない挙動」の原因：道路網を「タイル同士の距離 < 1850 ならつながる」で作っていたので、交差点の扇形タイル・すき間埋め・
    重複タイル（`062`/`062g` など）が密集し、1点から最大9本の枝が出ていた。「来た道以外ならどれでも」選ぶので、真後ろに近い枝を選ぶと
    Uターン用の大きな弧でくるくる回っていた。→ 900未満の点を1つの交差点にまとめ（198タイル→178点）、110°を超えて折り返す枝は行き止まり以外では選ばない。
  - 接触：前方41°の円錐内しか見ていなかった。→ 各車の先2600の経路をサンプルし、車体を実寸の箱（`GetActorBounds` の実測、余裕 前後150・左右40）
    で重ねて判定。重なる所へ先に着く車が通り、もう一方は `StopGap`(250) 手前で止まる（決定はその2台の経路が離れるまで固定）。
    最後の安全策として、他の車の車体に重なる位置へは絶対に進まない。全員が互いに待つ輪になったら、番号の小さい車から進む。
  - 車線を片側 330→380 に（最大幅633の車どうしが中心間660だとすき間約30しかなかった）。
  - 向き：320先の点ではなく「通ってきた軌跡上の車体後部→これからの経路上の車体前部」の方向にし、毎秒200°で制限。
  - 検証（PIE、3倍速で約3分×2回、毎フレーム記録）：車体の重なり 0、瞬間移動 0、立ち往生は最長2.5秒（譲り合い）、向きの変化は毎秒200°以内
    （修正前は1フレーム最大56°）。進行方向と車体の向きのずれが30°を超えたのは全体の0.1%（行き止まりのUターンの瞬間のみ）。
- **デバッグ表示（左上）が2つ出る**：`WBP_DebugHUD` の `RootCanvas` に同じ `BG` が**2回登録されていた**（スロットが2つ、片方は (0,0)、片方は (0,300)）。
  `get_hierarchy` では1つにしか見えず、`find_object(...RootCanvas).get_children_count()` が 2 を返すことで判明。全スロットを外して
  `add_child_to_canvas(BG)` で (0,300)・自動サイズの1つだけに登録し直した。
  - あわせて、既定を非表示に（`GameState.bDebugHUDVisible` 既定 false）。Tab を押すと設定パネルと一緒に表示、もう一度で非表示（Tab の処理は元からそうなっていた）。
  - Tick がウィジェット**自身**を Collapsed にしていたため、一度消えると Tick が止まり、Tab でも二度と出てこなかった。表示・非表示の対象を中の `BG` に変更
    （表示時は HitTestInvisible でクリックを邪魔しない）。PIE で Tab→表示1つ／Tab→非表示／Tab→再表示 を確認。

## 0.67 直近の作業（2026-09-26）: 住民をマスの近くへ／水門の吹き出し／橋の吹き出しをルビ版へ

- **住民の配置を「駒が通るマスの近く」に作り直した**（ユーザー指示：建設場所の近くである必要はない）。
  `Tools/NPC/ring_dump.py`（エディタ：各マスの周囲の輪 1900〜3600・15°おきの地面高さ）→ `python plan_npc.py`（ホスト：
  道路・車線・駒の歩道・水・建物/小物/駐車車両/木（余白300）を避け、ルートから1500以上、マスの南側＝カメラと駒の間は避ける）→
  `place_npc.apply_plan()`（計画にない `Resident_*` は削除）。17人：`Resident_Levee`（マス7）、`Resident_WaterGate`（マス9の北東）、
  `Resident_C<マス番号>_*`（1・3・6・8・11・14・18・20・22・24・26）。歩く人はマスの周りの弧を往復する。
  東側のマス2・4・5は、車道・駒の歩道・駐車場で空きが無く、近くのマス（3・6）に回した。
- **水門の吹き出し**：`Docs/マップ/建設マス/水門/水門建設前.png`・`水門建設後.png` を `T_WaterGateBubble_Before/After` に取り込み、
  `Bubble_WaterGate`（`ADoborokuFacilityBubble`、話し手 `Resident_WaterGate`）を追加。
  C++：`ADoborokuFacilityBubble` に `StateArray`（既定 MajorConstructionStates）を追加し、水門は `DisasterPreventionStates[2]` を読む。
  水門そのものはマス9の西だが、西側には空き地が無いので話し手はマス9の北東（`PieceRange` 4500）。
- **橋の吹き出しをルビ版に差し替え**：`Docs/マップ/建設マス/橋/橋建設前1.png`・`橋建設済み1.png`・`橋実装後_災害1.png` は
  **透明ではなくRGB画像**（前・災害はチェッカー柄、建設済みは黒背景が焼き込み）だったので、`Tools/UI/key_checker_bubble.py`
  （縁取りの彩度の高い線を壁として、外側を透明化）で切り抜き、`Saved/BubbleImages/` 経由で `T_BridgeBubble_*` に上書き取り込み。
- 堤防・水門の吹き出しの「完成後」セリフの表示時間 `AfterTime` を 12→90 秒にした（12秒では演出が終わった時点で切れていて、
  次の駒が近くを歩くまでに消えていたため）。堤防の `PieceRange` は 3500（橋を渡る間の橋の吹き出しと重ならないように）。
- PIE 確認：6→7 で新しい橋の吹き出し、7→8 で堤防、8→10 で水門（建設前）、水門を建てた後に 8→10 で完成後の吹き出し。
  マス1・3・11・22 付近の住民がゲームの視点で見えること。

## 0.67 直近の作業（2026-09-26）: 結果画面のBGMで「CallFunc_SpawnSound2D_ReturnValue … アクセスはありません」エラー

- 症状：`L_Result` を開くたびに `BP_ResultGameMode` の `Fade In` ノードでランタイムエラー。結果BGMも鳴っていなかった。
- 原因1：BeginPlay が `GameInstance.CurrentBGM` を `Spawn Sound 2D` に渡していたが、`CurrentBGM` に値を入れる処理がプロジェクトのどこにも無い（初期値も空）。音源が空だと `Spawn Sound 2D` は None を返し、`Fade In` が None を読んでいた。
- 原因2：`Spawn Sound 2D` の `VolumeMultiplier` が 0.0 だった。`Fade In` は「VolumeMultiplier × FadeVolumeLevel(0.5)」まで上げるので、0 だと無音のまま止まる。
- 修正（`BP_ResultGameMode` EventGraph）：`Cast To BP_DoborokuGameInstance` → `Branch(IsValid(CurrentBGM))`、空なら `Set CurrentBGM = T_BGM_Result` → `Spawn Sound 2D`（VolumeMultiplier 1.0）→ `Branch(IsValid(ReturnValue))` → `Fade In`／無効ならそのまま `Set Actor Hidden In Game` へ。
- 確認（PIE）：`L_Result` を開いてエラーなし、`T_BGM_Result` が再生中。
- 未対応：`T_BGM_Result` はループしない（約90秒）。タイトル／マップの BGM（`T_BGM_Title` / `T_BGM_Map`）はどこからも再生されていない（BGMの仕組みは作りかけ）。

## 0.66 直近の作業（2026-09-26）: 町の住民NPC（15人）と堤防の担当NPC

> **注意（2026-09-26 別セッションが復元）：この節は、別セッションの HANDOFF 書き込み事故で消えた後、表示済みだった先頭部分だけを復元したもの。以降の内容（配置・堤防担当NPC・確認結果など）は欠落している。§0.66 を書いたセッションで書き直すこと。**

- 仕様：`Docs/マップ/建設マス/堤防/Doboroku_Levee_UE_Implementation_Guide_Fixed_NPC.md`（固定担当NPC方式、町に約15人）。
  ユーザー決定：普段の住民は一部だけ歩道を歩く／担当NPCは堤防だけ（道路舗装は車のまま）／大きさは駒と同じくらい。
- 素材：`Docs/NPC/アニメーション` の Mixamo FBX（メッシュ入り）8人分を `/Game/Doboroku/NPC/<Girl|Boy|Woman|Man|Man2|OldWoman|OldWoman2|OldMan>/`
  に取り込み（`Tools/NPC/import_npc.py`。1本目をメッシュ＋骨、残りを同じ骨のアニメとして）。アニメ名は `A_<id>_<Idle|Talk|Walk|Sit|...>`。
  歩きアニメは腰（hips）が前へ進むルートモーション入りだったので、`Tools/NPC/inplace_walk.py` でその場歩きに直した（歩幅速度 1.2〜1.5m/s）。
  マテリアルは駒と同じ設定（`AmbientColor` 0、`EmissiveColorMap`＝ディフューズ、`EmissiveColorMapWeight` 1、`EmissiveColor` 100）。
- C++ `ADoborokuResidentNPC`（`Source/doboroku_dev/DoborokuResidentNPC.*`）：モード Stand / Chat / Sit / Walk。`ABP_ResultBlend` でアニメをクロスフェード。
  歩行は `Waypoints` を往復、地面は「ウェイポイントの舗装高さ ±（+90/−250）」の範囲の面だけを採用（ベンチや植木鉢に乗らない）、
  前に人や駒がいれば待ち、2秒ふさがれたら引き返す。`SetSpeaking(true)` の間はカメラの方を向いて会話アニメ。
- `ADoborokuFacilityBubble`：吹き出しを出している間、話し手が `ADoborokuResidentNPC` なら `SetSpeaking` を呼ぶ。
- （2026-09-26 夜に `Docs/AI開発メモリ_引継ぎ用.md` §53 から復元した後半）
  - 担当NPCは堤防だけ（`Resident_Levee`、`Bubble_Levee` の `Speaker`）。道路舗装・橋は吹き出しの内容が車の話なので車が話す。
    下水処理場・ダムの吹き出し画像が届いたら、`ADoborokuFacilityBubble` を置いて `Speaker` に Stand の住民を指定するだけでよい。
  - 住民の配置は §0.67 で「駒が通るマスの近く」に全面的に置き直した（`Tools/NPC/ring_dump.py` → `python plan_npc.py` → `place_npc.apply_plan()`）。
  - 既知の問題：顔・髪・服の背面や側面のまだら模様は Tripo のテクスチャ自体に描かれている（UV・法線・影・マテリアルは問題なし）。
  - PIE 確認：住民の待機・会話・座り・歩行、吹き出しを出している間の会話アニメ、堤防の吹き出し（7→8）。

## 0.65 直近の作業（2026-09-26）: クイズの問題文の左端がパネルの縁にめり込む

- 原因：問題文 `TXT_Question` の左端が、パネル画像の白い問題欄の縁とぴったり同じ位置にあった（余白 0）。2行になる長い問題（Q02・Q10 など35〜36文字）では、1行目が欄の幅いっぱいまで広がるので、左上の角の丸みにめり込んで見えた。
- 修正：`WBP_Quiz` と `WBP_PostGoalQuiz2` の `TXT_Question` のスロットに、左右の余白 40 を足した。
- 続けて依頼された対応：2行になったときの2行目が選択肢に少しかかっていた。上の余白を -8（16 上へ）にし、行間 `line_height_percentage` を 0.92 にした。スロットの余白は現在 (40,-8,40,0)。
- PIE で確認：
  - 通常クイズ：最も長い Q10 と短い Q16 を表示した。
  - ゴール後クイズ：1P をゴール済みにして `RunPostGoalQuizPhase` で実際に出題させた。
  - どちらも、左右が白い欄の内側に収まり、2行目と選択肢の間に隙間がある。ふりがなも欄の内側に入っている。

## 0.64 直近の作業（2026-09-26）: 結果画面の抜け／ゴール後クイズのタイマー／ミニゲームのランダム化／浸水演出の作り直し

1. **結果画面で2位・4位の枠がデバッグ用の初期値（1P／385点）のまま、台座にキャラもいなかった**
   - ログに `Attempted to set an invalid index on array ScratchResultData [4/3]` と `[6/3]` があった。
   - 原因：`GameState::SaveStateForMinigame` が、GameInstance の `SavedPlayers`・`SavedTurnOrderNumbers`・`SavedActiveTurnOrderNumbers` を空にせずに追加していた。ミニゲームを2回往復すると `TurnOrderPlayers` が8人分（同じ人が2回ずつ）になる。その結果、順位が 1・3・5・7 になり、5位・7位は書き込めず、2位・4位の枠が空いた。2回目以降の復帰では、同じ人が1ラウンドに2回手番を持っていた可能性もある。
   - 修正：保存の前に3つの配列を `Array_Clear` で空にした。`FindPlayerInArrayByNumber` も、先頭でスクラッチ変数を空にするようにした（見つからないときに前回の結果を返していた）。
   - PIE で確認：2回往復した後も4人のまま、順位は 1〜4。
2. **ゴール後クイズのタイマーが問題文と重なる**：`WBP_PostGoalQuiz2.TimerBorder` の縦位置が 0.365〜0.59 に下がっていた。通常クイズと同じ 0.28〜0.505 に戻した。PIE で確認済み。
3. **ミニゲームのランダム化**
   - それまでは常に `Lvl_RaceTest` を開いていた。新しい `UDoborokuGameLibrary::PickMinigameLevel()` がレースとパイプ掃除（`/Game/MiniGames/PipeCleaner/Maps/Lvl_PipeCleaner`）から選ぶ。直前と同じものは選ばないので、2種では交互になる。直前の選択は静的変数に持つ。
   - `GameMode.EventGraph` の `Delay → OpenLevel` の間に、このノードを挟んだ。
   - PIE で確認：CPU だけで4マス目に止め、パイプ掃除が開いた。そのまま時間切れまで進めると盤面に戻り、ボーナス 3/2/1/0 が付いて次の手番へ進んだ。
   - あわせて、デバッグの「ミニゲームスキップ」の既定を OFF にした（ユーザー決定）。`GameState.bDebugSkipMinigame` と `WBP_DebugSettings.CheckBox_SkipMinigame` の両方を変更した。左上のデバッグ文字列（`bDebugHUDVisible`）は既定 ON のまま。
4. **豪雨「町が水びたし」（被害1）の演出を作り直した**
   - 旧：ベージュの平面が下からせり上がるだけ。砂に見え、縁はぼかした楕円だった。
   - 新：川の東岸 `CityBreach`(2600,7000) から濁流が越水し、町へ広がっていく。
     - `Flood_City` は z=110 の1枚の平面（27000×16000）で、新しいマテリアル `/Game/Doboroku/Map/Disaster/M_CityFlood`（`Tools/TerrainGen/city_flood_build.py`）を使う。
     - マテリアルの内容：`Reveal` は決壊地点からの半径（UU）。前縁は波打ち、泡が立つ。水深（SceneDepth − PixelDepth）で、建物・縁石・坂に沿った柔らかい水際になり、浅い所は泡立つ。決壊地点から離れる向きの流れ（2相フローマップで、時間がたっても筋が伸びない）、雨の波紋、低い角度で見たときの灰色の照り返しも入れた。
   - C++（`ADoborokuRainDisaster`, `Rain|CityFlood`）：
     - 岸を映すカメラ `CityCameraStart` から、Views[1] のカメラへ引いていく。
     - 岸に茶色のしぶき（`SpawnPuff`）を出す。
     - 木箱・パレット・樽・タイヤ・段ボール・丸太 18個を、NPC 車の道路タイルの上に浮かべて漂わせる。
     - 浸水域の NPC 車は止まって揺れる（`ADoborokuAmbientTraffic::FloodCenter/FloodRadius`）。
     - 雨の間だけ水の明るさを `CityRainDim`(0.3) 倍にする。晴れているときの基準は Brightness 1200。
   - `Disaster_Rain.Views[1].RiseHeight` を 420 から 60 にした。修復のときは、水が決壊地点へ引いていく。
   - PIE で、雨の中と晴れた後の両方を確認した。

## 0.60 直近の作業（2026-09-26）: CPU倍速を1.5〜2.0倍でプレイヤーが選べるように

- Tabパネルの行を「CPU 倍速 ☑ [スライダー] 数値」に変更（`WBP_DebugSettings.Row_CPUFast`）。チェックでオン/オフ、スライダーで 1.5〜2.0（0.1刻み、初期値1.5）。
- スライダーは C++ の `UDoborokuCPUFastSlider`（`DoborokuCPUFastMode.*`）。`UDoborokuCPUFastMode::CPUSpeedScale` を書き換え、同じ行の `Value_CPUFast` に数値を出す。BP側の配線はない。
- CPUの手番中にスライダーを動かすと、その場で速さが変わる（`UpdateCPUFastMode` は目標値が変わったときに掛け直す）。
- PIE確認: 2.0に設定すると、CPUの手番（2P〜4P）で 2.0、クイズ画面で 1.0。

## 0.59 直近の作業（2026-09-26）: Tabの詳細パネルに「CPU 1.5倍速」

デバッグや時間短縮のためのモード。オンにすると、CPUの手番の間だけ世界の時間を1.5倍速にする（global time dilation）。
- 速くなるもの: サイコロ、歩行、演出、Blueprint の Delay など。すべて同じ比率で速くなるので、互いのタイミングはずれない。
- 通常速度のままにするもの: 人間の手番、クイズ画面が出ている間（`bQuizWidgetVisible`）、ゴール後クイズ（`bPostGoalQuizPending`/`Queued`）。クイズは人間もCPUの手番中に答えるため。
- 設定の保存先: `UDoborokuCPUFastMode`（GameInstanceSubsystem、`Source/doboroku_dev/DoborokuCPUFastMode.*`）。セッション中はミニゲームから戻っても残る。
- 時間の切り替え: `UDoborokuDiceTurnWidget::UpdateCPUFastMode` が毎フレーム行う。CPUのマス説明を自動で閉じるタイマーも同じ倍率で進める。
- パネルの行: `WBP_DebugSettings` の `Row_CPUFast`（ミニゲームスキップの下）。チェックボックスはC++の `UDoborokuCPUFastCheckBox` で、BP側の配線はない。
- PIE確認（1P人間＋CPU3人）: CPUの手番で1.5、クイズ画面が出た瞬間に1.0、クイズの後のCPU手番で再び1.5、1Pの手番で1.0。

## 0.63 直近の作業（2026-09-26）: 「GameStartExplanationWidgetRef の読み取り…アクセスはありません」エラー

- 原因：`ShowGameStartExplanation` は「`bGameStartExplanationActive=true` → カメラ移動 → `RetriggerableDelay(ExplanationCameraPanTime)` → 画面を作る」の順だった。待ち時間の間はフラグが立っているのに画面がまだ無い。そこで A／Space（`BP_BoardCamera` の決定チェーン）が押されると、`OnGameStartExplanationConfirmed` が空の参照に `RemoveFromParent` を呼んでいた。そのままゲームが始まり、あとから説明画面だけが出て残る状態にもなっていた。
- 修正：`OnGameStartExplanationConfirmed` の先頭に `Branch(IsValid(GameStartExplanationWidgetRef))` を入れた。画面が出る前の決定は無視する。
- PIE で確認：開始直後に確定を呼ぶと無視され（フラグは True のまま、参照は None）、画面が出てから確定すると閉じてフラグが False になる。エラーは出ない。

## 0.62 直近の作業（2026-09-26）: 重機レースの開始画面で進めない

- 原因：開始画面 `/Game/UI/WBP_RaceIntro` には、コントローラー用の `PadNav`（`UDoborokuPadMenuWidget`）が埋め込まれている。これが決定キー（A／Enter／Space）を消費し、画面上の `BtnStart` の `OnClicked` を呼ぶ。しかし `BtnStart` には何も繋がっていなかった。本来画面を閉じる経路（`BP_RacePC` の `IA_Confirm` → `BP_GS_Race.CloseIntro`）まで決定キーが届かず、進めなくなっていた。§0.49 のコントローラー対応で `PadNav` を埋め込んだときからの不具合。
- 修正：`BtnStart` の OnClicked に「GetGameState → Cast To BP_GS_Race → IntroActive なら CloseIntro」を追加した。マウスのクリックでも閉じられる。
- PIE で確認：盤面からの実際の遷移経路（`OnMinigameStartedHandler` → 到着 → `OpenLevel(Lvl_RaceTest)`）で開始画面を出し、パッドの A を送ると、`IntroActive` が false になって重機の選択・カウントダウン・レースへ進んだ。
- 教訓：`UDoborokuPadMenuWidget` を埋め込む画面では、画面上のボタンが**実際に処理に繋がっているか**を先に確認すること。部品は決定キーを消費するので、繋がっていないボタンがあると、それまで効いていた別経路の決定入力まで止まってしまう。

## 0.61 直近の作業（2026-09-26）: 目線カメラのボタンの見切れ／プロコンが効かない

- **目線カメラのボタン**（`UDoborokuDiceTurnWidget`）：Slate のフォントサイズはポイント指定（17pt≒22.7px）なので、11文字で約250pxになり、幅232のボタンからはみ出していた。15pt・幅262に変更した（右隣の演出画像 x≈275 より手前に収まる）。
- **Steam から起動してもプロコンが効かない**：プロコンは Bluetooth の汎用 HID（057E:2009）で、UE は XInput しか読まない。Steam から起動したエディタ（Steam オーバーレイは注入済み）でも、エディタのプロセスから `XInputGetState` を呼ぶと4スロットとも未接続だった。Steam Input による変換が効いていなかった。
  - 新規 C++ `DoborokuHidGamepad.*` を追加し、ゲームモジュール `FDoborokuGameModule` の起動時に `FWindowsApplication::AddExternalInputDevice` で登録する。
  - HID から直接読み、XInput プラグインと同じ `Gamepad_*` キーとして `MessageHandler` に送る。そのため、既存のメニュー・決定チェーン・ミニゲームの Enhanced Input は変更なしで使える。
  - 対応機種：Switch Pro コントローラー（標準モード 0x3F は HidP で解析、Steam 等が切り替えるフル入力モード 0x30 は独自に解析）、DualShock 4（054C:05C4/09CC/0BA0、仕様書 §2.2）。
  - ボタンは表記どおりに割り当てる：プロコンは A＝決定（FaceButton_Bottom）、B＝戻る、X＝FaceButton_Left、Y＝FaceButton_Top。DS4 は ×＝決定、〇＝戻る。ZL/ZR はトリガー（アナログ値 0/1）。
  - XInput のパッド（Steam Input の変換を含む）が見えている間は、二重入力を避けるため HID の読み取りを止める。2秒ごとに確認している。
  - Build.cs に `ApplicationCore`、`InputDevice`、`hid.lib`、`setupapi.lib` を追加した。
- 確認できたこと：ログ `LogDoborokuHidPad` に「pad 0 connected: Switch Pro Controller」「report id 0x3F」が出て、接続中でも誤入力はなかった。**実際にボタンを押しての確認はユーザー待ち**（私からは押せない）。DS4 は手元に無いので未確認。

## 0.60 直近の作業（2026-09-26）: マップ修正5件（ユーザーのスクリーンショット）

地形・タイル関係は `Tools/TerrainGen/map_fix_0926.py`（変更前の値は `map_fix_0926_backup.json`、`undo("road_bed"|"mound")`）。
1. **左端（x≈47500 の南北道路 `Link_E_*`）のギザギザ**：平らな道路タイルが階段状に並んでいるのに、地形は一定の勾配で削ってあり、各タイルの上り側の端で芝が突き抜けていた。`road_bed()` でタイルごとに地面を「上面−25」まで下げた（1695頂点）。
2. **左下の盛り上がり**（44000,−18000、高さ約1600の丘がタイルを突き抜けていた）：`flatten_mound()` で周囲の高さから補間した面まで下げた。さらに、海岸のタイルから頭を出していたフォリッジの岩 `SM_Rock_07` を1個取り除いた。
3. **PIE を止める（一時停止してエディタ表示にする）と濁流・雨が見える**：演出用アクターは「ゲーム中の非表示（bHidden）」だけで隠していたが、エディタ表示ではこれが無視される。新しい `DoborokuShows::SetHidden`（`DoborokuShowArbiter.h`）で、エディタ上の一時非表示も同時に切り替えるようにした（橋・建設・地震・豪雨の全呼び出しを置換）。
   - `Rain_Curtain` は BeginPlay で非表示にしていなかったので、非表示にした。
   - エディタ上で `Flood_RiverSurge` の非表示が外れていたので、`ADoborokuRainDisaster` が読み込み後の最初のエディタ Tick で非表示をかけ直す。
   - PIE で、豪雨の演出中は表示され、終わると非表示に戻ることを確認した。
4. **左マップ中央の交差点（15000,4500）**：街路 030〜 が街路 092〜094 の横腹に53°で当たる T 字路で、扇形の回転タイル3枚＋すき間埋め2枚＋ラスタから輪郭を取った平板（縁が階段状）が重なっていた。`bend()` でそれらを削除し、B を A の縁まで延ばした台形の口 `Patch_Bend_030` を1枚置いた。重なっていたマンホール `NYC_Manhole_031` も削除した（復元用の値はバックアップにある）。
   - 敷地 `HouseLot_*` の幅300未満の部品（玄関までの通路など）がタイルと同じ高さでちらついていた。`seam_dump.py` でこれらを舗装として数えるようにし、`Fill_*` がその下に潜るようにした。
5. **左マップ右上だけタイルの色が違う**：`Fill_*` のメッシュが接線を再計算しない設定（`recompute_tangents=False`）で、タイルの法線マップが正しく効かず、帯タイル `Band_*`（同じマテリアル）より白っぽく見えていた。`town_fill_build.set_tangents` でビルド時に設定するようにし、`fix_tangents()` で `/Game/Doboroku/Map/Patches` 配下の既存の全メッシュ（Fill・Seams・Patches、計216個）を直した。
- `Fill_*` は `ground_dump` → `seam_dump` → `python town_fill.py all` → `build(…, "all")` で作り直した（132チャンク）。
- 残り：丘のすそに貼ったタイル（例：本流東岸の北端 x≈7000, y≈22500）は、斜面が日光を正面から受けて明るく見える。これは水辺の護岸として意図的に舗装している部分なので、変えていない。
- 未使用の `/Game/Doboroku/Map/Materials/CC/MI_Tile_Fill`（明るさ調整の実験用）が残っている。どこからも参照されていない。

## 0.59 別アカウントへの引継ぎ（2026-09-25 セッション末）

- [`Docs/AI開発メモリ_引継ぎ用.md`](Docs/AI開発メモリ_引継ぎ用.md) を、この HANDOFF の §0.51〜§0.58（ルール変更2件、点検演出、下水処理場放流の増量、CPU間隔短縮とマス説明の自動クローズ、サイコロHUDのパネル比率統一、水門・吹き出し・港の島・止まれ標識・一人称の駒の向きの各種修正、右トンネル／途切れた道路の接続／外周車道のゴール延長／砂州削除／川沿い北区間接続などの道路網完成、そして一人称視点のプレイヤーごと選択式化）まで反映した（新規 §49、§0 の未解決課題テーブルと §24 も更新）。**別アカウントで続きを始めるときは、まず同ファイルの「§0 別アカウントで続きを始めるときに」を読むこと。**
- 未解決のまま残っている主な事項（詳細は同ファイル §0 のテーブル）：マップ全体の仕上げ（マスが歩道からはみ出す所、損傷した橋の仮モデル）、ガラス高層ビル6棟の差し替え、倉庫の設置場所、水門の設置場所（仕様上は河口だが現在は支流中流）、NPC車の交差点重なり、実機キーボード操作の確認、人間2人以上での一人称視点プレイの確認。

## 0.58 直近の作業（2026-09-25）: 人間プレイヤーの一人称視点を選択式に

ユーザーの指定は3点：プレイヤーごとに選べる、ゲーム中いつでも切り替えられる、初期値はオフ。
- **設定の保存先** `UDoborokuFirstPersonSettings`（新規C++、GameInstanceSubsystem、`Source/doboroku_dev/DoborokuFirstPersonSettings.*`）。1P〜4Pのフラグを持つ。
  - `OnWorldInitializedActors`（どのBeginPlayよりも前）の時点で、Doboroku_Main が `bHasSavedGame=false` で開かれたら全員オフに戻す（タイトル・もういちど）。ミニゲームから戻ったときはそのまま保つ。
  - BPから使う関数：`DoborokuGameLibrary.IsFirstPersonEnabled(PlayerNumber)` / `SetFirstPersonEnabled`。
- **切り替えの操作** サイコロHUD（`UDoborokuDiceTurnWidget`）のパネル左上に「目線カメラ：オン/オフ［V］」ボタンを追加した。人間の手番でパネルが出ている間だけ表示される。
  - キーボードの V、パッドの Y（FaceButton_Top）でも切り替わる（IInputProcessor、消費するのはこの2キーだけ）。
  - 切り替わるのは DisplayedTurnPlayer のフラグ。CPUの手番では何も起きない。
- **カメラ（BP_BoardCamera EventGraph）**
  - `bFocusedPieceIsTestSubject` = NOT IsCPUPlayer AND IsFirstPersonEnabled(PlayerNumber)。以前は「1Pの人間」固定だった。
  - 終了条件に「NOT bFocusedPieceIsTestSubject」をORで追加した。歩いている途中でオフにすると、盤面カメラへ戻る。
  - 開始条件から「NOT bWasFocusedPieceMoving」を外した。歩いている途中でオンにすると、その場で一人称になる。
- **PIEで確認した内容**（1P人間＋CPU3人）
  - 初期値オフのまま1Pを歩かせると、盤面カメラのまま。
  - Vでオンにすると次の歩行が一人称になる。歩行中にオフで盤面へ、歩行中にオンで一人称へ切り替わる。到着すると盤面へ戻る。
  - ミニゲームの復帰経路（`SaveStateForMinigame`→`open_level`）を通しても設定が残り、新しい盤面を開くと全員オフに戻る。
  - 2P〜4Pのフラグは1Pを変えても変わらなかった。ただし、人間2人以上での実プレイは未確認。

## 0.57 直近の作業（2026-09-25）: 川沿いの北の区間をつなぎ、つなぎ目を仕上げ

- **家33の移設**：川沿いの道路の北の区間（16→095）は、`Town_House_center_33` と `HouseLot_center_33` がかかっていた。
  - 近くには、道路の通り道を避けて家を置ける空き地が無かった（`house33_move.py`。隣の家と一緒にずらしても家35にぶつかる）。
  - ユーザーの選択で、スタート付近の `Town_Street_016` 沿いの空き区画へ、元の大きさのまま移した。敷地は `DA_Lot_Tight`・前庭250（奥行き2615）、家の高さは敷地−740（元の関係のまま）。元の位置は `house33_move_backup.json`。
  - ゲーム開始時のカメラでスタートのマスを隠さないことを確認した。
  - **注意**：空き区画の探索は、`seam_dump.py`（平らな舗装＋名前の決まった建物）だけでは市役所 `Town_Cityhall_left_49` を見落とした。全部の物を拾う `obstacle_dump.py` を使うこと。
- **北の区間**：`Link_R2_*`（9172）を通した。
  - 道路にかかる植え込み・飾りのマンホール・ごみ箱・木 `River_Tree_2` は脇へずらした。
  - 095の転回広場は削除した。
  - T字路にかぶさっていた `River_Tree_1` も移した。
- **つなぎ目の仕上げ**（`road_finish.py`）：
  - `trim_to_line`：斜めに交わる所で、道路の端の1枚の角が相手の道路の向こう側の縁を越えないよう、長さを縮めた。対象は095、16、085、東端の南北の角。
  - `clip`：角の平板を、その縁の線で切り取った。
  - `cut_crossings`：新しい道路の上を横切る、道路より高い歩道（明るい帯に見える）を、道路の縁で切り分けた。元の値は `cut_crossings_backup.json`。
- 下地タイルを作り直し（132チャンク）、NPC車の道路網を取り直した（203枚）。
- PIE で確認済み：スタートの画面、16のT字路（NPC車が通行）、095の交差点。

## 0.56 直近の作業（2026-09-25）: 外周の車道をゴールまで／交差点・行き止まりの仕上げ

- **外周の車道をゴールまで延長**（`Tools/TerrainGen/goal_road.py` → `road_link_build.polyline("Town_Road_G", "goal_road_plan.json", "Town_Road_235")`、生成物は `Town_Road_G00〜22`）。
  - 車道はルートの左2000を通っているが、マス25〜27の東側は港の水面なので、元の計画（`plan_corridor.py`）はそこで車道を作っていなかった。
  - 新しい経路：`Town_Road_235` の向きのまま800直進 → マス25と26の間でS字に歩道を横切る → 内側（西）を並走 → マス27の83°の角は半径2200の円弧 → ゴールの手前。
  - 折れ線を細かい直線部品に切り、曲がる継ぎ目は `半幅×tan(曲がり角/2)` だけ延ばし、高さを交互に+1して重ねている。マスの円からの余白は既存の車道と同じ（縁から約700）。
  - 終点には転回広場 `Patch_Circle_Goal` を置いた。ゴールのマスにかからないよう、終点の1200手前・ルートから離れる側へ500ずらしている。
- **交差点の仕上げ**（`junction_mouths.py`（ホスト）→ `road_finish.py`（エディタ）、平板はすべて `M_Asphalt_Dark_Gray_Dark`、`Patch_*`、フォルダ Town/Patches）。
  - 口：`SM_road_009` は車線の両側に縁石と歩道の帯が一体なので、街路が道路の横腹に突き当たる所では、車道に縁石の壁がある見た目になる。口の部分の縁石と歩道の帯を、縁石の上面+1の平板で覆った。5か所：既存の2か所（`RM_Street_IslandA_00`、`RM_Street_S2_00`）と、今回つないだ11・19・24。
  - 角：斜めに交わる街路タイルは目地の線がちぐはぐに交差するので、2枚をまとめて1枚の平板で覆った（`Patch_Corner_*`）。東端の道路の南北の角、島の街路（18）、川沿いの道路の両端。
- **川沿いの道路**：本流の東岸の街路085と16を、南北の街路 `Link_R_*`（9138）でつないだ。道路にかかる木2本・植え込み・ごみ箱は脇へずらした。16→095の区間は家（`Town_House_center_33`）がかかるので通していない。
- **転回広場**（`road_finish.circle_end`）：つなぐ先の無い行き止まりの先に、半径1250の円を置いた。029（広場の前）、075・084（島の水辺の手前）、095（川沿い）、049（トンネル横の丘。地面を削った）の5か所。
  - 円の高さは、周りの歩道の上面+1にそろえた（歩道の端が円の縁で止まって見えるように）。
  - 049の脇で丘の上に54高く乗っていた `Town_Sidewalk_203` は、反対側の歩道と同じ高さに下げた。
- **そのままにした行き止まり**：
  - トンネルの奥、橋の予定地
  - `RM_Street_C_00`（岸壁の手前。円を置く場所が無い）
  - `Town_Street_063`（先が土砂崩れの演出の現場と公園）
  - スタート付近の土の歩道（車道ではない。`road_ends.py` はこれも行き止まりとして数えてしまう）
- 地形と道路が変わったので、下地タイル `Fill_*` を作り直し（131チャンク）、NPC車の道路網を取り直した（195枚）。
- PIE で確認済み：ゴールまでの車道と転回広場、19の口、東端の角、島の角、川沿いの道路、049の転回広場。

## 0.55 直近の作業（2026-09-25）: 右トンネルの中まで道路／途切れた道路をつないだ

- **右トンネル**（`Tools/TerrainGen/tunnel_r_build.py`）：`Facility_Tunnel_R` は左と同じモデルで、道路の終わり方も左の延長前と同じだったので、左の配置をトンネル基準の座標でそのまま写した。
  - 屋根の下の地形を道路の勾配どおりに掘った（240頂点、元の高さは `tunnel_r_dig_backup.json`）。
  - 道路 `Town_TunnelRoad_04b` を局所 x −2500〜−849 に足した。勾配は5.3%で、手前の道路の下に30潜り込ませて継ぎ目を隠している。
  - 突き当たりに暗い板 `Tunnel_R_Dark` を立てた。
- **途切れた道路の洗い出し**：`road_ends_dump.py`（エディタ）→ `python road_ends.py`（ホスト、`road_ends.json`）→ `python road_ends_map.py`（`road_ends_map.png` に番号付きで描く）。行き止まりは27か所。つながなくてよいと判断したのは次の端：トンネルの奥、スタート、橋の予定地の川岸、川岸・海岸で終わる街路、路肩の待避所。
- **つないだ所**（`road_link_build.py` の `link(番号, 長さ, 相手)` / `segment(...)`、生成物は `Link_*`、フォルダ Town/Links、地形の元の高さは `road_link_backup.json`、`undo(番号)` で戻せる）：
  - 24：右トンネルの道路 → 外周のルート車道（2300）
  - 19・11：右マップの街路の西端・北端 → 外周のルート車道（500・600）
  - 18：右マップの島の街路 → 隣の街路（800）
  - 16：左マップの街路 → 川沿いの遊歩道（8200）。道路にかかる木 `River_Tree_1` は脇へ1150ずらした。
  - 20・17：左マップ東端の2本の通りを東へ1650延ばし、南北の道路 `Link_E_*`（7649）で結んだ。ビル `Town_Bld_07` と公園 `Park_22` を避けるため東へ900ずらし、丘を削って45°の法面にした。削った範囲にあった森の木（フォリッジ）は取り除いた。
- **つながなかった所**：13（広場で終わる街路。つなぐとボードのルートのすぐ横をスタートまで並走する）、22（外周のルート車道の南端。延ばすとゴールまでのマス3つのすぐ横を通る）、12（山を越える）。
- 地形を変えたので、下地タイル `Fill_*` を作り直した（131チャンク）。NPC車の道路網に `Link_*` の街路タイルを加えた（`town_cars.STREET_PREFIX`、187枚）。
- PIE で確認済み：右トンネル、24、16、東端の道路（NPC車も走行）。

## 0.54 直近の作業（2026-09-25）: 防波堤へ続く砂州を削除

- ゴールの岬の付け根（x≈−29000, y≈−27500）から防波堤 `Facility_Breakwater` の南端（x≈−14000, y≈−23000）まで斜めに延びていた砂州（地形の盛り上がり）を、ユーザーの指示で海底まで下げて消した。防波堤は海の中に立つ形になった。
- 手順：エディタで `get_height_in_region("Landscape", 698, 703, 186, 101)`（x −31000〜−12500、y −30500〜−20500）を読んで `Tools/TerrainGen/spit_remove_backup.json` に保存 → `python spit_remove.py`（ホスト）→ `spit_remove_new.json` を `set_height_in_region` で書き込み。
- 下げ方：z>−300 の頂点のうち、タイル `Fill_*` の下でない所を下げる。タイルの縁から100までは元の高さのまま、そこから700かけて海底の高さ −650 へ下げる。高くすることはない。2676頂点で、最大671下げた。
- 海 `Water_Ocean` は y≈−5000 より北の陸を囲む線の外側を水にする仕組みで、砂州はその外側だったため、地形を下げるだけで海になった（輪郭線は変更していない）。
- 元に戻すときは `spit_remove_backup.json` を同じ範囲に `set_height_in_region` で書き戻す。
- PIE で確認済み：砂州は消え、岬の縁もタイルから直接海になった。

## 0.53 直近の作業（2026-09-25）: 川沿い・海沿いに残っていた芝もタイルに（左右まとめて作り直し）

- ユーザー指摘「川沿いなど不自然に緑が残っている」。原因は、タイルの範囲が「町の輪郭（舗装・敷地・建物を半径3500でまとめた範囲）」の内側だけで、町と水の間の帯（本流の両岸・支流・海沿い）が輪郭の外になっていたこと。町の中でも、低い土地（z<−40）と急な坂（30%超）は芝で残していた。
- 左右を1つの計画 `python town_fill.py all` にまとめ、`town_fill_build.build(start, count, "all")` で作り直した。生成物は `Fill_*`（130チャンク）。旧 `Fill_*` 53個と §0.52 の `FillR_*` 53個は削除した。左右を分けたままだと、境目の x=3000 付近の本流の岸がどちらの計画にも入らないため。タイル模様の向きは、本流より東が左マップの向き（16°）、西が右マップの向き（90°）。
- 水辺の追加ルール（`all` のときだけ有効）:
  - 追加する所：町から6000以内・水から5000以内・z<250（丘と森は除く）・水面の直前（z≧−135）まで。町と地続きの所だけにして、湾の岩のまわりを除いた。
  - 水から2000以内なら、上限を3000延ばして水際まで届かせる（西の岸に細い芝の帯が残ったため）。
  - 水辺では坂の上限を外す（岸の斜面が護岸のようになる）。
  - 水辺を足した後に輪郭をかけ直す（元の輪郭と水辺の帯の間のすき間が残ったため。マス6の南にあったくさび形の芝）。輪郭処理は、距離の近似計算で縁を削ることがあったので、元の範囲を必ず残すようにした。
  - タイルの縁は、今あるタイルから2マス以内に限り、水面の下（z=−175）まで伸ばす（土手の面が水際に見えないように）。
- 診断用に `FILL_DBG="x,y;x,y" python town_fill.py all` を追加。その点がなぜ芝か（町の範囲／公園／障害物／舗装の下／水辺か／高さ）を表示する。
- PIE で確認済み：本流の両岸、マス6の南、ゴール付近の岬、西の岸、全景。芝が残っているのは町の外だけ（防波堤へ続く砂州、左マップ東端の海岸、湾の岩、森との境目）。
- 未整理：使わなくなったメッシュのアセット（旧 `SM_FillR_*` 53個など、`/Game/Doboroku/Map/Patches/Fill`）が残っている。どこからも参照されていない。

## 0.52 直近の作業（2026-09-25）: 右マップを全面タイル化

- 左マップ（§0.46）と同じ方針で、右マップ（本流の西、x<3500）の町を地面に沿わせたタイルのメッシュ `FillR_xx_yy`（53チャンク、`MI_Tile_Block`、フォルダ Town/Fill）で覆った。芝を残すのは、公園・住宅の庭と敷地・低い土地（水辺）・急な坂（本流の西岸の堤防 `Levee_W` の土手など）・町の外だけ。
- 流れ: `seam_dump.dump()` と `ground_dump.dump("ground_right.json", -48000,-28000,3200,28000,200)`（エディタ）→ `python town_fill.py right`（ホスト。`town_fill_plan_right.json`、プレビュー `town_fill_preview_right.png`、マスク `town_fill_plan_right_mask.json`）→ `town_fill_build.build(start, count, "right")`（エディタ、1回20チャンクで約10秒）。元に戻すときは `town_fill_build.clear("right")`。
- スクリプトの変更（元のファイルは `*.bak_20260925`）:
  - `town_fill.py` に左右の切り替え（`SIDES`）を追加。右は x≥3000 を切り捨てて、左の `Fill_*`（x≥3000）と重ねない。
  - **計画範囲を町の外へ `TOWN_R×2+3000` 広げた。** これまでは範囲の端で輪郭の収縮が効かず、町が範囲の端に接すると一直線の帯が残っていた（右マップの最初の計画で発覚。左マップは作り直していない）。
  - `seam_dump.py` に `toggle` を追加：非表示の平らな部品と、BuiltSwitch の `HideWhenBuilt` に入っている平らな部品。右マップでは、その下は奥まで敷き、高さは重なる部品のうち一番低い面の下に抑える。下水処理場は、建設前の工事現場 `Site_Sewage_00` と建設後の敷地 `Sewage_Site_Base` の形が違うため、この処理が無いと建設の前後どちらかで芝の線が出る。
  - `seam_dump.py` の障害物に `Town_Mid`（中層ビル）・`SF_Bakery`・`SF_ConvenienceStore` を追加（`_Apron` は舗装のまま）。
- 右マップの古いすき間埋め `Seam_*` 57個のうち、新しいタイルで完全に覆われる44個を削除した（名前は `Tools/TerrainGen/seams_right_remove.json`）。残した13個は芝の上にはみ出している物で、高さは「足元の最高点＋3」の平らな板なので新しいタイル（地面＋2）より常に上にあり、チラつかない。
- PIE で確認済み: 右マップ全景・支流と本流の間の島・下水処理場のまわり（建設前と、`BuildMajorConstruction(p,3,"SewageTreatmentPlant")` で建てた後の両方）。芝のすき間や一直線の縁は無し。

## 0.56 直近の作業（2026-09-25）: サイコロHUDの縦つぶれ

- 配布のパネル画像（`doboroku_dice_ui_ue_ready_v2.zip` の 480×120＝4:1）は、元のアトラス（`99_Source_Atlas.png`）から切り出すときに縦が縮められていた。アトラス上の比率は、手番パネル 約2.55:1（上のきらきら込み）、CPU・結果パネル 約3.45:1。
- 画像は作り直さず、`UDoborokuDiceTurnWidget::LayoutPanel` で状態ごとに表示枠をその比率にした。経緯：まず元の比率どおり（手番 480×188、CPU・結果 480×139）→「大きさが違いすぎる」→ 外枠の高さを揃える（手番 401×157）→「横幅も揃えて」。2種類のパネルは元の絵の比率が違う（手番の外枠 約2.9:1、ほか 約3.45:1）ので、幅・高さ・ゆがみなしは同時に満たせない。ユーザーの選択で**全パネルの外枠を 401×128 に統一**（手番は縦−8%、ほかは縦＋10% のゆがみを許容。手番の画像はきらきら込みで 401×145、外枠は画像の高さの88.5%）。重ねるサイコロ・数字・効果画像は枠に対する割合で配置、数字のフォントは46。`WBP_TurnHUD` の `DiceTurnUI` の枠は 401×201（上端 −251）。PIE で手番・振っている最中の両方を確認。

## 0.55 直近の作業（2026-09-25）: 点検演出／下水処理場の放流を増量／CPU手番の自動進行

- 点検演出（新規 C++ `ADoborokuInspectionShow`、レベルの `Show_Inspection`）：`InspectDisasterPrevention` の成功時に `GameState.InspectionCount` を+1 するようにし、その増加で再生する。カメラが 橋の耐震補強 → 建物の耐震補強 → 水門 → 擁壁 を順に巡り（カメラ位置は各施設の既存演出と同じ）、施設を光らせて「異常なし！」、最後に「点検完了！ 町の防災施設はどこも異常なし／安全ポイント +1」。全体で約11秒。ターンの停止は新しい `bInspectionEventBlocking`（`IsTurnInputBlocked` の OR と `GShowFlags` に追加）、ほかの演出とは `DoborokuShowArbiter` で順番待ち。PIE で開始〜停止解除まで確認。
- 下水処理場の放流（`outfall_plume.py` の `rebuild_outfall()`）：旧水路は地面と敷地の床板に埋もれ、水は 12×7m の板だけだった。処理場の壁から平らな水路（幅14m、水面12m）→ 海岸の斜面に沿った放流路（約25°）→ 海に入った所から泡の帯、の順に作り直した（`Sewage_Outfall_Chute` を新規、`ShowWhenBuilt` に追加）。泡の帯の起点も移した（`MOUTH` / `YAW` −100）。
- CPU の間隔：`BP_DoborokuGameMode` がゲーム開始時に設定する `CPUTurnDelay` を 5.0→3.5、デバッグ設定の `Slider_CPUDelay` の初期値も 3.5。
- CPU の手番のマス説明：`UDoborokuDiceTurnWidget::UpdateCPUTileExplanation` が、表示中の手番（`DisplayedTurnPlayer`）が CPU なら 3.5 秒（`CPUTileExplanationTime`）で `GameMode.OnTileExplanationConfirmed`（ボタンと同じ処理）を呼んで閉じる。人間の手番はボタン待ちのまま（PIE で、人間の手番では閉じないことを確認）。

## 0.54 直近の作業（2026-09-25）: 通常クイズの正解発表のルビ／下水逆流の説明文／点検の仕様確認

- 通常クイズ `WBP_Quiz`：正解発表の帯 `TXT_Note` を RichTextBlock に差し替え（`Tools/UI/ruby_text.py`、ゴール後クイズ §0.51 と同じ手順）、「せいかいは A ！」×4 を「正解〈せいかい〉は A！」に、初期文言を「ゴールしたので見ているだけです」に。帯 `NoteBorder` は縦 0.295〜0.405。PIE で表示を確認済み。
- 豪雨・下水の逆流の被害メッセージ（`DoborokuRainDisaster.cpp` の `DamageMain/DamageSub` の2番）：「マンホールから水がふき出した！」／「川の水が下水管を逆流してきた！　水門がなかったので、防げなかった」。PIE で確認済み。
- 点検（仕様書 §7.2・§9.2・§11.1）：実装 `InspectDisasterPrevention` は仕様どおり（条件：防災建設4種すべて完成・被害なし・コイン1枚以上 → コイン−1、安全＋1、フラグなし）。**§9.2 の「短い点検演出」は未実装**（得点の表示だけ）。

## 0.53 直近の作業（2026-09-25）: ルール変更2件（ユーザー決定、確定版仕様書からの変更）と CPU 行動結果の文言

- **ゴール後クイズの参加上限（仕様書 §4.4／§7.5「各プレイヤー最大3問」）を撤廃**：ゴール後の待ち時間対策。`BP_DoborokuGameState::RunPostGoalQuizPhase` の `PostGoalQuizAnsweredCount < 3` の比較4か所を `< 999999` にした（回数の記録 `RecordPostGoalQuizResult` はそのまま）。PIE で、5問答えたゴール済みプレイヤーが次の問題の参加者に入ることを確認。
- **防災成功ボーナス（仕様書 §10.4「安全＋1」）を＋2に**：`ProcessDisasterCandidate` の `SafetyPoints + 1` 6か所（主要建設・防災建設・グレードアップ防御）を `+ 2` に。演出メッセージの「安全ポイント +1」3か所（`DoborokuBridge.cpp` / `DoborokuQuakeBuildings.cpp` / `DoborokuRainDisaster.cpp`）も「+2」に。PIE で、堤防が浸水を防いだとき安全ポイントが 2→4 になることを確認。1回の災害で入るのは1か所だけなので、上限は1災害あたり2点。
- CPU 行動結果：「道路舗装を建てました」「〜の耐震補強を建てました」を「〜を行いました」に（`UDoborokuGameLibrary::AddAutoRuby` の固定フレーズ）。建物・施設（下水処理場・水門など）は「建てました」のまま。
- 仕様書（`Docs/土木すごろく_ゲーム仕様書_確定版_v1.0.md`）の本文は書き換えていない。

## 0.52 直近の作業（2026-09-25）: 放流・水門・吹き出し・港の島・止まれ標識・一人称の駒の向き

- 下水処理場の放流（`Tools/TerrainGen/outfall_plume.py`）：`MI_Outfall_Water` を Speed 0.7→2.6・FoamStart 0.8→0.35 に。放流口から海へ広がる泡の帯 `Sewage_Outfall_Plume`（新規 `M_OutfallPlume`、Unlit 半透明の Custom HLSL）を追加し、`BuiltSwitch_SewagePlant.ShowAfterBuilt` の最後に入れた（演出の最後に放流口から伸びる）。向きは yaw −108（港のクレーンの陰を避け、桟橋と砂浜の間の水面へ）、高さ −95（−142 だと PIE の波に埋もれた）。放流の板 `Sewage_Outfall_Water_1` も −110 に上げた。演出カメラ（CameraOffset (1000,−8900,6485)、Rotation pitch −38 / yaw 75）を、処理場と放流の両方が入る位置に変えた。
- 水門（`Tools/TerrainGen/watergate_channel.py`、変更前は `watergate_channel_backup.json`、`restore()` で戻せる）：水門は川の中心から西へ600ずれていた。東岸は道路（川の中心から+1425）が川べりに沿っているので水門を動かせず、水門の前後±5000の区間で川筋（地形）を600西へ寄せて、水門に対して左右対称にした。`Water_River_Branch` のスプライン点1・2の川幅を+900（寄せた西岸まで水面が届くように）。**仕様上の水門の建設予定地は「河口」**（マップ生成手順 v1.1 §5）で、今の位置は支流の中流。移設するかはユーザーに確認中。
- 吹き出し（`ADoborokuFacilityBubble` / `ADoborokuTrafficCar`）：近くで駒が歩いている（`bIsMoving`）間だけ表示し、止まったら同じフレームで消す。旧 `ShowTime`（新しく近づいた駒に5秒）は廃止し、`MovingHoldTime`（既定0）に置き換えた。PIE で、止まっている間に表示されるフレームが0であることを確認済み。
- 港の離れ島2つ（(-23700,-21250) と船の先の (-26000,-16600)）を海底の高さ（約−550）まで下げた。変更前は `harbor_islands_backup.json`。港の南を東西に横切る細長い陸地は本土とつながっているので残した。
- 止まれ標識：工事マス横の `SF_StopSign_00`〜`06`（ルートから0.7〜2.4m）を削除。`street_furniture.py` も、旧 US 標識の位置には置かないように変えた。T字路の7本（07〜13）は残した。
- 一人称の駒の向き：`UDoborokuGameLibrary::GetPieceFacingTarget`（新規）。一人称のとき（視点がどれかの駒）は、待機中の駒が全体カメラ（プレイヤーのポーンのカメラ）の方を向く。それ以外は今までどおり、今のカメラの方を向く。`BP_PlayerPiece::Tick` の `GetPlayerCameraManager→GetCameraLocation` を、この関数に置き換えた。

## 0.51 直近の作業（2026-09-25）: サイコロHUDの揺れ／ゴール後クイズの説明／マス説明の改行

- サイコロHUD（`UDoborokuDiceTurnWidget::NativeTick`）：フェード計算が `Target > Op ? +Step : -Step` だったため、表示中（Op=1）に毎回1段下がり、不透明度 1.0⇔0.93・拡大率 1.0⇔0.996 を2〜3フレームごとに往復していた。これが「ずっと小刻みに揺れる」の真因（§0.50 のアイコン揺れ撤去とは別）。`FMath::FInterpConstantTo` に変更。PIE で表示中80フレーム連続で 1.0 一定を確認。
- ゴール後クイズ（`WBP_PostGoalQuiz2`）：説明帯 `TXT_Note` をルビ付き RichTextBlock に差し替え（`Tools/UI/ruby_text.py`）、文言を「ゴール後クイズ　ゴールした人だけが答えるよ（正解〈せいかい〉で知識〈ちしき〉＋1）」に。帯 `NoteBorder` を縦 0.300〜0.405 に広げて枠内に収めた。結果表示「せいかいは A ！」×4 も「正解〈せいかい〉は A！」に（隠し `TXT_Timer` 経由で `TXT_Note` に写される作り）。PIE で表示確認済み（結果表示の見た目は未確認）。
- マス説明（`WBP_TileExplanation`）：`TXT_Description` の自動折り返しが実寸より狭い幅で働き、手動改行の行を途中で切っていた（「選ん／で、」）。自動折り返しを OFF にし、全文を1行24字以内・2行に書き直した（`Tools/UI/tile_texts.py` の `apply()`）。PIE で建設マスが2行で表示されることを確認。

## 0.49 直近の作業（2026-09-24）: 水門を Tripo モデルに差し替え

- ユーザー提供の `Docs/マップ/3Dモデル/水門.zip`（OBJ）を取り込んだ。ファイル名が日本語なので、展開後に ASCII 名（watergate.*）へ変え、.obj の mtllib と .mtl の map_Kd も書き換えてから `import_models.run(["WaterGate"], src)` → `bake_models.bake("WaterGate")`（全幅7300で焼き込み）。
- 配置は `Facility_WaterGate`（フォルダ Facilities、Movable、常時ロード）。支流の y≈6500、今までの場所から門の軸方向に600ずらし、倍率0.62、底 z=−350、yaw −169.6（正面＝下流＝南のカメラ側）。
  - 倍率と位置の決め方：西岸の道路（`Town_Road_128`〜`135`）とガードレールが川べりに沿っているので、両岸の道路・遊歩道に当たらない最大の大きさに合わせた。支流のほかの場所は、どこも片岸がすぐ道路か遊歩道で、河口は川幅が広すぎた。
  - **モデルの底は画像の「地面」なので、川底（−760）ではなく岸の高さの少し下（−350）に置く。** 川底に置くと下半分と袖壁が水に沈み、浮いて見えた。
- `BuiltSwitch_WaterGate.ShowWhenBuilt` を新しいモデル1体に差し替え、基本形状の仮の水門（`WaterGate_*` 34部品）は削除した。元に戻すときは `watergate_build.build()`（部品を作り直し、ShowWhenBuilt にも登録し直す）→ `Facility_WaterGate` を削除。
- PIE で確認済み：開始時は非表示、`BuildDisasterPrevention(p, 2, "FloodGate")` で演出が始まり、演出カメラに川をまたぐ水門が映る。演出後、手番のブロックが解除される。

## 0.50 直近の作業（2026-09-25）: 修正6件の続き

- サイコロ HUD：
  - 回転中のサイコロの絵を ±12°・約5Hz で左右に振っていたのをやめた。これが「揺れ」の原因だった。効果線の点滅もゆるやかにした。
  - 1の目の画像で、赤い点が上の縁に描かれていたのを直した。PowerShell の配列が平坦化されていた。
- マス説明：
  - 名札をルビ付きの画像 `T_Supervisor_Name_Ruby` に差し替えた。
  - 説明文は、意味の切れ目に手で改行を入れ、すべて2行以内にした（`Tools/UI/tile_texts.py` の `apply()`、折り返し幅 1150）。
- CPU の行動結果：`AddAutoRuby` → `ExpandRuby` を通して RichTextBlock に表示する（例：「2Pが橋の耐震補強（たいしんほきょう）を建（た）てました」）。
- 駒の顔の黒つぶれ：駒のマテリアル全14個に、基本色による弱い自己発光（100）を加えた。
- 下水処理場の水面：Niagara では作れないため、動くマテリアルで表現した（`Tools/TerrainGen/plant_water.py`）。
  - 沈殿池2つは、波紋・回るかき寄せ機の腕・縁のあふれ泡。反応槽は、泡。
  - 建設演出では、本体の直後に現れる。

## 0.49 直近の作業（2026-09-24 夜）: UI・操作・演出の修正10件

- タイトル画面：選択中ボタンの黄色い縁取り（`Glow_Start`/`Glow_End`）を `RenderOpacity 0` で非表示にした。
- 人数・CPU強さの設定画面：中央の値表示を作り直した。
  - 角丸パネルと下の厚み（`*ValueDepth`）を付け、フォントを BIZ UDゴシック Bold（`/Game/Doboroku/UI/Fonts/F_BIZUDGothicB`）にして、文字を中央に置いた。
  - パネルの色は選択に連動する（Tick の `SetBrushColor`）。人数は黄・青・赤・緑、CPUの強さは緑・青・赤。
- ゲーム開始説明の「ゲームスタート！」ボタン：枠を画像と同じ 3:1 にして、縦のつぶれを直した。
- クイズの回答者バッジと、サイコロ HUD の画像：2のべき乗サイズとミップマップで作り直した。サイコロの目の画像は端が切れていたので描き直した。
- サイコロ HUD（`UDoborokuDiceTurnWidget`）：状態が切り替わる前に 0.35 秒の猶予を入れて、揺れとチカチカを止めた。
- マス説明 UI：現場監督の名札を人物の下へ移し、説明文を上下中央に置いた。
- 演出メッセージを、ひらがなの分かち書きから漢字＋ルビに書き換えた。
  - 対象は橋・地震・豪雨・建設の各演出。書き方は `{漢字|よみ}` で、`SetWidgetText` の中でルビ用の書式に変換する。
- 下水処理場：`Tools/TerrainGen/sewage_site.py` で敷地を作った。
  - 暗い色の敷地・車道からの進入路・植え込みを加え、演出を段階的にした（敷地 → 本体 → 放流路 → 植え込み）。
  - 模型の明るさは 0.072。本体の中に食い込んでいた公園 `Park_00` の小物は、北へ 900 ずらした。
- パン屋：マス8の北（-10290, 4062）に移し、正面を南（カメラ側）に向けた。
- 一人称視点：カメラの近くにいる他の駒を一時的に非表示にするようにした。赤・緑の泳ぎ用メッシュに青のマテリアルが付いていたのも直した。
- キーボード：次の3つを直した。
  - パッド用メニューが、押せるボタンの無いときもキーを消費していた。
  - パッド用メニューが、ボタンにフォーカスを移していた。
  - サイコロ HUD のボタンが、クリックでフォーカスを奪っていた。
- 未確認：
  - キーボードでの実際の操作。Python からは Pawn のキー入力を送れないため。
  - 一人称視点で他の駒の色がおかしくなる現象そのもの。再現できず、原因と考えられる状況への対策を入れた。

## 0.48 直近の作業（2026-09-24）: ガードレール・止まれ標識・コンビニ・パン屋

- ユーザーが `Docs/マップ/3Dモデル/` に追加した4点（コンビニ.zip / パン屋.zip / ガードレール.zip / 止まれの標識.zip、いずれも Tripo の OBJ）を取り込んだ。
  - 取り込み `import_models.run([...], src)`（取り込み元フォルダを引数で渡せるようにした）→ 焼き込み `bake_models.bake(lid)`。
  - 大きさ：ガードレール 長さ1500×高さ347、標識 高さ1300、コンビニ 4200×2810、パン屋 3000×2060。アセットは `/Game/Doboroku/Map/Models/<ID>/SM_DT3D_<ID>`。
  - **正面はほかの Tripo モデルと同じローカル +Y**（yaw = 向けたい方向の角度 − 90）。パン屋の背面は真っ白なので、正面は南（カメラ側）に向ける。
- 配置は `Tools/TerrainGen/street_furniture.py`（`plan()` で確認、`clear()` → `build()` で作り直し）。生成物は `SF_*`（フォルダ Town/StreetFurniture）。
  - 止まれ標識14本：工事マス横の米国式 STOP 標識 `Prop_Sign_*` 7本を削除して同じ位置に置き換え（南向き）。ほかに T 字路の側道側の左の路肩に7本（接近する車の方を向く。カメラからは裏が見えるものもある）。小物と重なる所には置かない。
  - ガードレール20枚：道路の外側の地面が大きく下がる（水辺・坂）所に沿って置く。主に支流沿いの道路と港の脇の道。マス・ベンチなどの小物の近くは除外。
  - パン屋：トンネルへ向かう道（`Town_TunnelRoad_03`）の脇、南東向き。コンビニ：ルートの U ターン道路の内側（`Town_Road_144`）、道路向き。どちらも足元に舗装の板（パン屋はベージュ、コンビニはアスファルト）。コンビニは水路と歩道に挟まれて駐車場を置く奥行きが無い。駐車場付きの配置（`SHOPS` の `lot=True`）は、場所ができたら使える。
- 未確認：PIE での見た目（エディタのビューポートで確認済み。マテリアルは既存の DT3D 住宅と同じ `M_DT3D`）。

## 0.47 別アカウントへの引継ぎ（2026-09-24）

- **別のアカウントの Claude が続きを行う。最初に [`Docs/AI開発メモリ_引継ぎ用.md`](Docs/AI開発メモリ_引継ぎ用.md) の「§0 別アカウントで続きを始めるときに」を読むこと。** 作業環境、ユーザーとの約束（日本語で返答、報告の最後に不足アセットの一覧、トークン節約）、未解決の課題、ユーザー確認待ちの事項をまとめてある。自動メモリはアカウントごとに別なので引き継がれない。その内容は同ファイルの §1〜§47 に写してある。
- この HANDOFF に記録が無かった 2026-09-24 の作業（別セッションで実施）：
  - コントローラー対応（Switch Pro）：`UDoborokuPadMenuWidget` を各画面に埋め込み、`BP_BoardCamera` にゲームパッドの A ボタンを追加。ミニゲームの入力割り当ても追加（引継ぎ用 md §44、CLAUDE.md「2026-09-24 コントローラー」）。
  - 説明 UI のふりがな：マス説明・演出メッセージ・ミニゲームの説明と結果・ゲーム開始説明の画像（引継ぎ用 md §45、CLAUDE.md 末尾）。
- 次の候補：右マップの全面タイル化（§0.46 と同じ手順）、マップ全体の仕上げ。そのほか、ユーザー確認待ちの3件がある（ガラス高層ビル6棟の差し替え、倉庫の設置場所、STOP 標識の削除）。

## 0.46 直近の作業（2026-09-24）: 左マップを全面タイル化、道路の抜け、トンネル

- 全面タイル化の流れ: `seam_dump.py` と `ground_dump.dump("ground_left.json", 3000,-26000,50000,26000,200)`（どちらもエディタ）→ `python town_fill.py`（ホスト）→ `town_fill_build.build(start,count)`（エディタ、1回16チャンク程度）。
  - 左マップ（x>3500）の町の範囲（舗装・敷地・建物を半径3500でクロージングした輪郭）を、地面に沿わせたメッシュ `Fill_xx_yy`（53チャンク、`MI_Tile_Block`）で覆った。
  - 芝を残すのは次の場所だけ：公園（小物の外接箱＋450）、住宅の庭と敷地、地面が−40未満の所、傾き30%を超える所、町の外。
  - 頂点は「地面＋2」の高さに置く。ただし既存の舗装の下では、その舗装面より1.5下に抑えるので、既存の物は必ず上に見える。
  - 左マップの旧 `Seam_*` は削除した（60個）。元に戻すときは `town_fill_build.clear()`。
- 道路: 北・中央・南の通りの東端がタイル1枚ぶん抜けていたので、坂に合わせて傾けたタイル `Town_Street_010g/048g/062g` を追加した（高さの誤差は1未満）。NPC車の道路網は `town_cars.traffic()` で取り直した（167枚）。
- トンネル（`Facility_Tunnel_L`）:
  - モデルは丘に貼り付いた入口で、奥（ローカル x −2200 から後ろ）は屋根で覆われている。穴の中は丘の地形がせり上がっていて、芝が見えていた。
  - 屋根の下の地形を道路の勾配どおりに掘った（元の高さは `tunnel_dig_backup.json`）。
  - 道路 `Town_TunnelRoad_00b` を1620延ばした。
  - 突き当たり（ローカル x=−850）に暗い板 `Tunnel_L_Dark`（`M_TunnelDark`、Unlit）を立てた。

## 0.45 直近の作業（2026-09-24）: 町のタイルの細かい継ぎ目

- 流れ: `seam_dump.py`（エディタ内で平らな舗装・敷地・建物の向き付き矩形を `seam_dump.json` に書き出す）→ `python pave_seams.py`（ホストで実行。ラスタ化とクロージングで、幅2000未満の芝のすき間を検出し、`pave_seams_plan.json` と `pave_seams_preview.png` を出力）→ `pave_seams_build.py` の `build(start, count)`（エディタ内で1回40個ずつ）。
- `Seam_NNN`（120個）: すき間を埋める `MI_Tile_Block` の平板。舗装の下に300潜り込ませている。タイル模様は、いちばん多く接している舗装と同じ向き。
- `SeamCorner_*`（3個）: 道路タイルを扇形に回して作っていた曲がり角（`Town_Street_Corner_050/030`、`Fix_StreetGap_*`、`Town_Street_076`）を、上から1枚のアスファルトで覆ったもの。
- 除外: 公園の小物から1500以内、マスから1350以内、土の道のまわり。地面が水面より低いものは作らない（3か所を除外）。
- 元に戻すときは `pave_seams_build.clear()`。既存のアクターは消していない。
- 見つけた別の問題: NPC 車（`ADoborokuAmbientTraffic`）は前方の車しか見ていないので、交差点で交差する車どうしが重なる。

## 0.44 直近の作業（2026-09-24）: ねじれたガラスタワーの差し替えと追加アセットの評価

- `Town_Bld_05/07/09/11`（TwistedTower）を Tripo の建物に差し替えた。元の値は `Tools/TerrainGen/tower_swap_backup.json`。同じ系統のガラス高層 `Eco_Building_Grid`（`Town_Bld_01/02/04/06/10/12`）は残っている。
- 追加アセットの評価: 使ったのは `Modular_Rural_Cabin` の `Picnic_Table`（×5、公園23か所中11か所に `Park_NN_Picnic`、`park_tables.py`）。倉庫 `SM_Warehouse_Building`（×4）は見た目は合うが、道路につながる空き地が無く未配置（`warehouse_yard.py` は準備済み。どの候補も私道が家にかかる）。
- 使わなかったもの: Rural の松・キャンピングカー（リアル調）、Old West の商品（小さすぎる）、Procedural Building Generator（リアルなスラム調）、`Power_Pole`（仕様書§11で電柱は禁止）、`Road_Sign`（米国式のひし形標識）。
- 工事マス横の `Prop_Sign_02..26`（米国式の STOP 八角形標識、7本）も同じ理由で世界観に合わない。消すかはユーザー確認待ち。

## 0.43 直近の作業（2026-09-24）: 演出・マップの品質アップ（第1弾）

- 災害: 修理（水が引く・ふたが戻る）と防御（堤防があるときの氾濫・擁壁で防いだ土砂崩れ）を PIE で確認した。川の修理は、水が引きながら徐々に薄くなるよう修正。地震で建物が壊れるとき、家を包む土ぼこりが立ち、がれきが上から落ちて跳ねるようにした。
- 建設: 部品がせり上がるときに足元から土ぼこり、ロードローラーの後ろにも土ぼこり（共通部品 `ADoborokuPuff`）。水門を川をまたぐ本格的な形に作り直した。
- 右マップ: 支流西岸に遊歩道（ベンチ・街灯・並木）を追加。家を追加できる空き区画は無かった。
- 未着手: マップ全体の仕上げ（左マップの余白、マスが歩道からはみ出す部分、損傷した橋の仮モデル等）。

## 0.42 直近の作業（2026-09-23）: 豪雨の氾濫・逆流・雨の強化

- 川の氾濫: 平面6枚の継ぎはぎを、川に沿った1枚の濁流面に置き換えた。濁流の先端が上流から流れ下り、地形の低い所へあふれ、泡立った縁と雨の波紋がつく。堤防がある場合は堤防の内側に収まる。
- 下水の逆流: マンホール3つのふたが吹き飛び、濁った水が噴き上がり、しぶきが落ちて、道路に水たまりが円状に広がる。
- 雨: 太く速く密度の高い雨筋、突風の帯、近景の大粒の雨、濃い霧、稲光を加えた。
- PIE で、氾濫・逆流とも発生から定着までをスクリーンショットで確認済み。修復の演出と、堤防がある場合の氾濫は未確認。

## 0.41 直近の作業（2026-09-23）: 土砂崩れ演出と豪雨演出のクオリティアップ

- 土砂崩れ（豪雨・地震共通）: 茶色の板＋せり上がる岩 → 地形に沿った立体的な土砂の塊（崩れた跡の地層・崖を越える崖錐・麓の扇状地）が上から流れ下り、岩20個・倒木2本が崩れた跡から転がり落ちる。豪雨は小石がこぼれてからゆっくり濡れた泥が流れ、地震は一気に崩れて土ぼこりが立つ。演出カメラは土砂全体が見える位置に変更。修復は土砂が先端から引いていく。
- 豪雨: 雨が上へ昇って見えていたのを修正（ワールド座標で下へ落ちる3層の雨筋、風で少し斜め）。雨の円柱はカメラを中心に囲む方式にし、全景（町全体に雨）→被害地点へカメラが寄る流れに変更。
- PIE で豪雨・地震の土砂崩れ、修復、全景→被害地点の流れを確認済み。**擁壁で防いだとき（小石が崖の手前で止まる）は未確認。**

## 0.40 直近の作業（2026-09-23）: 街区の舗装の作り直し／左マップ右下の道路とローラー

- 街区ピースがばらばらに見える → 旧 `Pave_*`（433枚、ワールド軸の格子＋縁石ピース）を撤去した。代わりに `pave_bands.py` で、歩道の外側に街路と平行な平らな舗装 `Band_*`（280枚）を敷いた。左マップは街区ごとに一続きの舗装面になった。
- 左マップ右下の道路の接続 → 舗装後の車道を、マス6の下で折れる1本の中心線に揃えた（幅1500、角は留め継ぎ）。南の街路とは、街路に直角な連結路でT字に接続した。岩と海の方へ飛び出していた部品も解消した（`road_fix_se.py`、元の状態は `road_fix_se_backup.json`）。舗装前の土の道も同じ形に合わせ、吹き出しの車 `Town_Car_3` は行き止まり区間の上に移した。
- ローラーの挙動 → C++（`DoborokuBuiltSwitch`）で、区間の間をベジェ曲線で走り、向きは前後の位置から求めるようにした。経路は、南の街路の角→連結路→車道→川の手前でUターン→歩道→スタート。PIEで毎フレーム記録し、向きの急な振れがないことと、演出後に手番のブロックが解除されることを確認済み。

## 0.39 直近の作業（2026-09-22 夜）: 追加修正とマップ再構成

- ① 道路舗装の「after」吹き出しが舗装前に出る → ルールの IsBuilt は選択した瞬間に立つので、`ADoborokuFacilityBubble` は同じ MajorIndex の
  `ADoborokuBuiltSwitch.bShownBuilt`（演出で実際に切り替わった後）を見るようにした。
- ② 建設メニューがごく小さく出る → レイアウトをテクスチャの `GetSizeX/Y` から計算していた（エディタでテクスチャがコンパイル中だと仮の小サイズ）。素材の実寸を定数で持つよう修正。
- ③ 港とマスの重なり → `Facility_Harbor` を +X に2300移動。
- ④ 耐震補強の対象を青い家→赤い家（`SM_DT3D_House_B2`）に変更（`Town_House_left_13/14`）。
- ⑤ 複数人数のクイズ → `UDoborokuQuizTurnWidget`（`WBP_Quiz`/`WBP_PostGoalQuiz2` の子 `QuizTurn`）が親の `HumanPlayerRef` を
  「未回答の最初の人間」に毎フレーム差し替え、人間2人以上なら「○Pのばん！」を表示（素材 `T_DT_Speech_1..4`）。
- ⑥ 獲得表示のタイミング → `IsTurnInputBlocked`（自分のフラグを除く）が false になってから0.6秒後に表示し、
  表示中は新フラグ `GameState.bScorePopupBlocking`（IsTurnInputBlocked のOR）で次の手番を止める。
- ⑦ ダムが見えない → ダム(幅15000)が幅1500の峡谷に埋まっていた。`set_height_in_region` で下流の谷をダム幅まで掘り、ダムの下は -700 に
  （削るだけ、土砂崩れ現場は元の斜面を復元、浮いた木30本を除去）。元の高さは `Tools/TerrainGen/dam_region_backup.json`。
- マップ: 右マップをU字道路の内側で再構成（`Tools/TerrainGen/plan_right.py` → `rm_plan.json`、適用 `apply_right.py`、生成物は `RM_*`/`HouseLot_right_*`）。
  東西の生活道路2本＋南北道路（北でU字道路に直角合流、南は港へ）、家6軒を敷地付きで道路に向けて配置、2本の道路の間は下水処理場予定地、南に公園。
  平行合流していた北の脇道（`Town_Street_113-120`）ほか旧スタブは削除。中央の島: 連絡路で島の道路と2本の街路を接続し、家3軒を敷地付きで再配置
  （LowPoly 3軒 center_26/27/32 は重なるため削除）、下の街路は海沿いの散歩道に。⑪ `Center_Plaza`/`Center_Parking` を通りまで延長、`Lot_Base_Bld_00` に小道。
  **未着手**: 左マップの余白・森との境界の段階的な緑地・川沿い遊歩道の追加。

## 0.38 直近の作業（2026-09-22 後半）: 不具合修正まとめ（災害/ミニゲーム/ゴール/結果画面/一人称/赤い家）

- **テスト用の道具**: `UDoborokuDebugLibrary`（C++）の `SetPropertyByName(obj, name, "値")` / `GetPropertyByName` —
  PIE中にPythonの `set_editor_property` が「cannot be edited on instances」で拒否するBP変数も書ける。
  `GameState.DebugFixedDice`（int, 0=ランダム）で `RollDice` の出目を固定できる（`SetPropertyByName(gs,"DebugFixedDice","3")`）。
- **①「災害マスで何も起きない」**: 地震の候補「建物の損傷」(DT_Damages 5) と建物の耐震補強 (Prevention 1) に演出が一切無かった。
  新規 `ADoborokuQuakeBuildings`（`Disaster_QuakeBuildings`、対象 `Town_House_left_13/14`、がれき `Quake_Rubble_00..13`）:
  補強完成→赤い耐震住宅(`SM_DT3D_House_Stylized`)へ差し替え／被害→揺れ・傾き・がれき（修復まで残る）／防御→揺れるが無事／修復。
  ブロックフラグ `GameState.bQuakeEventBlocking`（`IsTurnInputBlocked` のOR と `DoborokuShowArbiter` の `GShowFlags` に追加済）。
  地震で起きた土砂崩れ(3)は豪雨アクタが雨なし・揺れで見せるようにした。フリーズ自体は §0.37 の修正後は再現せず。
- **⑨ 赤い家**: 筋交いのある赤い家 = `SM_DT3D_House_Stylized` を耐震補強済みとして扱う（ユーザー指示）。マップ上の9棟は
  LowPoly/B2 に置換し、補強完成時だけ上記2棟が赤い家になる。差し替え時は per-actor の OverrideMaterials を外す（残すと柄が崩れる）。
- **④ ゴール前に結果画面**: ゲーム終了は `TakeTurn`（=サイコロを振った瞬間）で確定し、`OnGameEndHandler` が1.5秒後に `L_Result` を開いていた。
  `WaitGameEndPresentation`（0.3秒ごとに `IsTurnInputBlocked` を確認、60秒で打ち切り）を挟み、演出が全部終わってから
  `bGameEndPending` → `SaveResultsToGameInstance` → `OpenLevel`。
- **② ミニゲーム後の手番**: `SaveStateForMinigame` が `ProcessCellEvent`（=`AdvanceTurn` より前）で呼ばれていたので、戻ると同じ人がもう一度振っていた。
  保存をレベル遷移の直前（到着後の `bMinigameLevelTransitionPending` 分岐、Delay→OpenLevel の前）へ移動。
  **画面2分割**: ミニゲームが追加したローカルプレイヤーを誰も消していなかった。`UDoborokuGameLibrary::RemoveExtraLocalPlayers` を GameMode の BeginPlay 先頭で呼ぶ。
- **③ 橋の車**: `Bridge_Traffic_W/E` の Path が橋の中心線から横に780ずれていた → 橋区間を中心線に、`LaneOffset` 430→380。
- **⑥ 豪雨と堤防**: 仕様どおり「ダム→川の氾濫、堤防→市街地の浸水」（ルールは変更なし）。堤防完成後の川の氾濫は
  水面を堤防の内側幅（横スケール46）に収め、メッセージも「ダムがないので増えたが堤防が町を守った」に。
- **⑤ 結果画面のアニメ**: `PlayAnimation`（ブレンドなし・ループで倒れる動きが繰り返し）→ テンプレートAnimBP `ABP_ResultBlend`（Slotのみ）＋
  `UDoborokuGameLibrary::PlayResultAnimation`（名前に Idle/Clap を含むものはループ、他は1回再生して最後のポーズを保持、拍手へ0.6秒クロスフェード）。
- **⑥ 一人称のカクつき**: `WalkPOVCamera` が駒にアタッチされていて、マスの角で駒の向きがスナップすると同じフレームでカメラも回っていた（1フレーム7〜22°）。
  `bAbsoluteRotation=true` にして RInterp のみで追従（速度5→3）、歩き始めの1フレームだけ駒の向きへスナップ（`bPOVStarted`）。

# 引継ぎメモ（最終更新: 2026-09-22）

- **新規UI（すべてC++のUUserWidget、ウィジェットツリーもコードで構築）**:
  - `UDoborokuDiceTurnWidget`（`WBP_TurnHUD` の子 `DiceTurnUI`、左下）: 旧「いまのばん/でため/サイコロを振る」黒ボックス(`Panel`)は非表示。
    状態は GameState から毎フレーム判定（Hidden / 人間の振る前 / CPU待ち / 回転中 / 出目表示）。クリック=振る→止める→移動確定（既存の Request* を呼ぶだけ）。
    素材 `/Game/Doboroku/UI/DiceTurn/T_DT_*`（結果パネルは焼き込みの「3」とサイコロを消した下地 `*_Base` を作って取り込み）。
    **非表示時に Collapsed にすると Tick が止まって二度と戻らない** → 常に SelfHitTestInvisible＋不透明度0で隠す。
  - `UDoborokuConstructionMenuWidget`（`WBP_ConstructionChoice` の子 `ConstructionMenu`）: 建設モードだけ新UI、グレードアップモードは旧UIのまま。
    行の状態は `GetConstructionOptionInfo`＋`MajorConstructionStates[i].IsBuilt`、決定は `SubmitConstructionChoice(i/-1)` → 親WBPを閉じる（旧ボタンと同じ）。
    マウス（ホバーで選択・クリックで決定）／キー・パッド（上下左右・A=Enter/Space・B=Esc）。素材 `/Game/Doboroku/UI/Construction/T_CM_*`。
  - `UDoborokuScorePopupWidget`（`WBP_PlayerHUD` の子 `ScorePopup`）: 各プレイヤーの `GetTotalTownPoints`/`Coins` の増減を記録し、
    駒が止まってから `Img_Card0..3` の下に「+2 ポイント」「-3 コイン」を浮かべる（2.4秒）。フォントは `F_PipeCleanerJP`。
  - 取り込み時に青っぽいPNGが `TC_NORMALMAP` と誤判定された（緑の四角に見える）。UI用テクスチャは `TC_DEFAULT`＋sRGB を確認すること。
- **マップ**: ⑩ 道路舗装で「マスの通り道」が車道になっていた → 舗装時は `Route_Walk_00..05`（他区間と同じ歩道タイル）に変わる（車道版 `Paved_Town_DirtRoad_*` は削除）。
  ⑧ ゴール左下の孤立車道 `Town_Road_27` と車 `Town_Car_2` を削除。

  ⑦ 歩道/街路タイルが車道(`SM_road_009`)に食い込んでいた13枚を機械判定で修正（長さ方向に切り詰め7・全体が車道上の6枚は削除）。
  判定スクリプトは scratch の `ana.py`/`trim.py` 相当（向き付き矩形のSAT判定）。**残課題**: 右マップ (-35000,9000) 付近の脇道は
  ループ道路にほぼ平行に合流しており、タイル調整では収まらない（今は端に草地の隙間）。④の道路網見直しで接続し直すこと。
  ⑪（区画タイルの孤立: `Center_Plaza`/`Center_Parking`/`Lot_Base_Bld_*`）と ④ 町並み全体の改善は未着手。

## 0.37 直近の作業（2026-09-22）: 災害マスでフリーズする不具合（演出どうしのデッドロック）

- **原因**: マップ演出（橋 `ADoborokuBridge`／豪雨 `ADoborokuRainDisaster`／建設 `ADoborokuBuiltSwitch`）とゴール後クイズは、
  どれも「自分の予約フラグを立てる → **自分のフラグだけ**外して `IsTurnInputBlocked` を見る → false なら開始」という作り。
  災害はサイコロを振った瞬間（`ProcessCellEvent`）に確定するので、駒の歩行やマス説明UIでブロックされている間に
  **別の演出（橋の修復・建設演出・ゴール後クイズの予約など）が同時に予約されると、互いに相手のフラグを見て永遠に待ち合う**。
  PIEで再現: 豪雨＋橋の修復をマス説明UI中に同時予約 → 2つのフラグが立ったまま解除されず、ターンが進まなくなった。
- **修正**: 新規 `Source/doboroku_dev/DoborokuShowArbiter.h/.cpp`。
  - `IsTurnBlockedIgnoringShows`: `bBridgeEventBlocking` / `bRainEventBlocking` / `bConstructionEventBlocking` /
    `bPostGoalQuizQueued` を**全部**一時的に外して `IsTurnInputBlocked` を評価する。
  - 共通の再生枠（`Acquire`/`Release`/`IsSlotFree`）で、同時に再生されるのは1つだけ。旧 `GActiveShow`（建設演出どうしだけの排他）は廃止。
  - ゴール後クイズ（Blueprint）は従来どおり自分の予約フラグだけ外すので、マップ演出がすべて終わってから始まる。クイズ実施中は
    `bPostGoalQuizPending` がブロック条件に入っているので、マップ演出が割り込むことはない。
- **検証（PIE）**: 修正前にデッドロックした条件で、①橋＋堤防の建設演出の同時予約 → 橋 → 堤防 → カットイン → 解除、
  ②豪雨＋ダム建設の同時予約 → ダム → 豪雨 → 解除、のように順番に再生されることを確認。

## 0.36 直近の作業（2026-09-22）: 吹き出しの表示時間／CPU防災マスの結果表示

- **NPCの吹き出し**（`ADoborokuFacilityBubble`・`ADoborokuTrafficCar`）: 「駒が範囲内にいる間ずっと表示」から
  「**範囲内に新しい駒が入った瞬間から `ShowTime`（5秒）だけ表示**」に変更。範囲内の駒を集合（`NearPieces`）で持ち、
  前回のチェックで範囲外だった駒が入ったときだけ表示を始める。居続ける駒では再表示しない。いったん出て再び入れば出る。
  セリフが変わる瞬間（建設完了・橋が開通して車が動き出した瞬間）は、範囲内に駒がいれば一度だけ出す。`LingerTime` は廃止。
  PIE実測: 1P到着→5.0秒で消える→居続けても出ない→2P到着で再び5.0秒。
- **CPUが防災マスで何をしたか表示されないことがある — 原因**: `HandleDisasterPreventionCell` のCPU分岐で、
  防災設備を4つ試して全部建てられなかった場合（コイン不足など）の最後の `else` が、どこにも続かない別の
  `Has Active Damage` ノードに繋がっていて、修復も点検も `SetCPUActionResult` も通らずに終わっていた。
  **修正**: その `else` を、「全部建設済み」の場合に使っている `Has Active Damage → 分岐 → 修復／点検` の流れへ繋ぎ替え
  （孤立した旧ノードは残置）。CPU分岐からの全経路（防災20本・建設12本）が必ず `SetCPUActionResult` を通ることを
  exec経路の総当たりで確認。PIEでコイン0のCPUに防災マスを処理させ、「3P が ぼうさいしせつを てんけんしました」の表示を確認。

## 0.35 直近の作業（2026-09-22）: 灯台／車の吹き出し／堤防を両岸に作り直し

- **灯台** `Facility_Lighthouse` を ×1.5（足元が基準点なので位置はそのまま）。
- **車の吹き出しが車から離れて出る — 原因**: `UDoborokuSpeechBubble` の `SetAlignmentInViewport`（しっぽの先を投影点に合わせる設定）を
  作成時に1回しか呼んでおらず、**`RemoveFromParent` → `AddToViewport` で再表示されると Alignment が (0,0)＝左上角基準に戻る**。
  駒が離れて吹き出しが一度消えた後は、しっぽが車の約100px右下に出ていた。`DoborokuTrafficCar.cpp` / `DoborokuFacilityBubble.cpp` の
  両方で、`AddToViewport` の直後に毎回 `SetAlignmentInViewport` を呼ぶように修正（ビルド成功、PIEで橋西側のバンを指すことを確認）。
- **堤防（大型工事・堤防）を作り直し**: 旧 `Facility_Levee`（コンクリート護岸を1本、川の中に立てただけ）は削除。
  - 地形: `Tools/TerrainGen/levee_terrain.py` が `Water_River_Main` のスプライン（`river_main.json`）基準で、本流の岸を
    「平らな河床（〜1.5w）→ 一定勾配の斜面（〜2.2w）→ 平らな堤防敷（+1200）」に削り直し（`hm2017_deep.png` → `hm2017_levee.png` を
    `import_heightmap`。変化は最大407）。w＝スプライン幅÷5.4＝carve_rivers の半幅。区間はスプライン距離 12000〜41500（峡谷の入口と擁壁の斜面は除外）。
  - メッシュ: `Tools/TerrainGen/build_levee_ue.py`（エディタ内で exec）が GeometryScript のスイープで、岸の上端の線に沿って
    **護岸（斜面のコンクリート）＋堤体（前面・天端コンクリート、高さ600）＋裏法（芝）** を作る。東岸6区間 `Levee_E1..6`（峡谷手前〜橋の手前）、
    西岸4区間 `Levee_W1..4`（擁壁の下流〜`Town_Bld_00` の手前）、フォルダ `Facilities/Levee`、Movable・常時ロード。
    マテリアル `/Game/Doboroku/Map/Materials/Levee/MI_Levee_Concrete|Grass`（M_Dirt の子）。
  - 東岸の遊歩道 `River_Walk_06..13` とベンチ・街灯・木を 140〜420 外側へ移動。川に突き当たる道路2本は堤防の裏で行き止まる形のまま。
  - `BuiltSwitch_Levee`: 位置 (300,7000,0)、`ShowWhenBuilt` = E6,E5,W1,E4,W2,E3,W3,E2,W4,E1（下流から東西交互にせり上がる）、
    カメラ (0,-17000,15000)/pitch -45、RevealSpan 3.0。PIEで建設→せり上がり→完成メッセージ→ブロック解除まで確認。
  - 再生成: `python levee_terrain.py hm2017_deep.png river_main.json hm2017_levee.png levee_plan.json` → import → build_levee_ue.py。

## 0.34 直近の作業（2026-09-22）: 建設・防災で選べない不具合／道路舗装の見た目

**②③建設マス・防災マス（とクイズ）で白いボタンをクリックしても反応しないことがある — 原因**: ターン開始カットイン
`WBP_TurnStart` は `StartNextRound`（ラウンド最後のプレイヤーがサイコロを振った瞬間）で **Z50** で画面に追加され、
その人の演出が終わるまで Root の RenderOpacity=0 で待機する。子の全画面 `BlackOverlay`・`TurnStartPanel`・`TurnNumberImage` が
Visibility=Visible のままだったので、同じ人の建設/防災/クイズ画面（Z0）の上を見えない黒幕が覆い、クリックを全部吸っていた。
1P がラウンドの最後の手番になったときだけ起きる（手番はラウンドごとにずれる）＝「ときどき」。
→ 3つの子を HitTestInvisible に変更（演出専用なのでクリック不要。グラフは Visibility を触らない）。

**①道路舗装の吹き出し**: 吹き出しの判定（`MajorConstructionStates[0].IsBuilt`）は正しかったが、道路舗装を建てても地図の見た目が
変わらなかったため、CPU が建てた後の「舗装後」吹き出しが不自然に見えていた。→ 新規 C++ `ADoborokuBuiltSwitch`
（`Source/doboroku_dev/DoborokuBuiltSwitch.*`）: `MajorIndex` の IsBuilt が true になったら `ShowWhenBuilt` を表示・`HideWhenBuilt` を
非表示。`IsTurnInputBlocked` が false になってから切り替える（CPU が建てたときは結果表示の後に変わる）。初回読み取り（新規・ミニゲーム
復帰）は即反映。`ShowWhenBuilt` はエディタでは一時非表示（OnConstruction）。レベルに `BuiltSwitch_RoadPaving`（MajorIndex 0）と、
土の平面8枚（`Town_DirtRoad_00..05`・`Route_CarDirt_06`・`Town_DirtShoulder_Paving`）に重ねた `Paved_*`（SM_road_009、幅=平面幅、
長さ=平面長、yaw=平面yaw−90、z=平面z+8、フォルダ `Town/PavedAfterBuild`）を配置。PIE で BuildMajorConstruction(0) → 次のTickで
土→舗装路に切り替わることを確認。
**気づいた仕様差（未対応）**: 仕様§7.1「CPUは実行可能な候補からランダムに選択」だが、`HandleConstructionCell` の CPU 分岐は候補を先頭
（道路舗装）から順に試すので、序盤の CPU はほぼ道路舗装を建てる。


## 0.33 直近の作業（2026-09-21）: クイズ不具合4件の修正（通常クイズ・ゴール後クイズ）

**①選んでいないのに答えが出る／②選べない — 原因**: 20秒タイムアウトとCPUの回答が `StartRegularQuiz`（サイコロを振った瞬間）から
始まっていた。駒の歩行・マス説明UI（ボタンで閉じるまで待つ）の間に時間切れで解決し、クイズ画面が出た時点で既に発表済みになっていた。
しかもタイムアウトは通常の `Delay(20)`（2回目の呼び出しは無視される）で、前のクイズのタイマーが次のクイズを打ち切ることもあった。
- `GameState::BeginQuizAnswering`（新規関数）= 参加者ループでCPU回答開始 → `QuizTimeoutWatcher`。GameMode がクイズ画面を
  `AddToViewport` → `Set bQuizWidgetVisible` した直後に呼ぶ。`StartRegularQuiz` 側の旧ループは切り離し（死に配線）。
- `QuizTimeoutWatcher` の `Delay` → `RetriggerableDelay(20)`。
- `SubmitQuizAnswer` の受付条件に「`QuizParticipants` に含まれる AND 未解決」を追加（ゴール済み人間の押下が回答数に数えられ、
  CPUが答える前に打ち切られるのを防ぐ）。
- `WBP_Quiz` Tick のボタン無効化条件に「参加者でない OR 解決済み」を追加。**しかも分岐の先が D ボタンにしか繋がっておらず、
  A〜C の SetIsEnabled は孤立していた**ので A→B→C→D に繋ぎ直した。
- `StartRegularQuiz` の冒頭で全プレイヤー（ゴール済み含む）の `CurrentQuizAnswerIndex` を -1 に戻す（前のクイズのバッジが残るため）。
- `WBP_Quiz` に案内帯 `NoteBorder`/`TXT_Note` を追加。人間が参加者でないとき「ゴールしたので みているだけ です」を表示。

**③全員回答後に1秒止めてから発表**: `GameState::QuizRevealPause`(1.0) と Custom Event `QuizRevealAfterPause`
（`RetriggerableDelay(QuizRevealPause)` → 未解決なら `bQuizNeedsResolve=true`）。`SubmitQuizAnswer` の全員回答時はこれを呼ぶ。

**④ゴール後クイズ**:
- UI: `WBP_Quiz` を複製した `WBP_PostGoalQuiz2` に差し替え（問題名・解決フラグ・参加者・Submit・Close・Bind をゴール後クイズ用に付け替え、
  案内帯は常時表示「ゴールごクイズ　ゴールした人だけが こたえるよ（せいかいで ちしき＋1）」）。GameMode は
  `PostGoalQuizWidgetRef2` に保持。旧 `WBP_PostGoalQuiz` は未使用。
- 実施タイミング: 以前はラウンド最後の演出が終わった瞬間に「0.4秒ポーリングの開始」と「次ラウンドの手番・カットイン」が競合していた。
  `bPostGoalQuizQueued` を新設し `IsTurnInputBlocked` に OR、`TryStartPostGoalQuiz` の入口で true、判定直前だけ false にして
  `IsTurnInputBlocked` を見る（橋・豪雨演出と同じ方式）。`InitializeGame` でリセット。→ 仕様§13どおり「ゴール後クイズ → 次ラウンド」。
- `SubmitPostGoalQuizAnswer` に参加者チェックを追加し、全員回答時は `PostGoalRevealAfterPause`（1秒後に `ResolvePostGoalQuizResults`）。
- `StartPostGoalQuiz` で全プレイヤーの `CurrentQuizAnswerIndex` を -1 にリセット（参加しないCPUの前回バッジが残るため）。

**PIE検証**: 通常クイズを起動して17秒放置 → 回答数0のまま（画面が出るまで進まない）→ 画面を開いてからCPU回答 → ちょうど20秒後に発表。
4人目の回答から約1秒後に発表。ゴール後クイズ: 予約で進行停止 → 新デザインで表示 → 1Pが正解で知識+1・コイン変化なし・回答数+1 →
閉じた後に次ラウンド（2P）開始。ゴール済み1Pの通常クイズのクリックは受け付けない。
**追加修正（2026-09-22、ユーザー再報告「まだ選んでいないのに答えが出ることがある」）**: タイマー開始を画面表示時に遅らせた結果、
**前のクイズAの20秒タイマーが、次のクイズBの開始（`bQuizResolved=false`）後・画面表示前に切れて、Bを打ち切っていた**
（`RetriggerableDelay` は次の呼び出しでしかリセットされないので、Bの画面が出るまでAのタイマーが生き残る）。
→ `QuizSerial`（`StartRegularQuiz` で+1）と `QuizTimerSerial`（`BeginQuizAnswering` で `=QuizSerial`）を追加し、
`QuizTimeoutWatcher` は `AND(NOT bQuizResolved, QuizTimerSerial==QuizSerial)` のときだけ解決する。
ゴール後クイズのタイムアウトも `Delay` → `RetriggerableDelay`（開始と同時に張るので番号は不要）。
PIE: Aを全員回答で早期終了→閉じた直後にBを起動（画面は出さない）→Aのタイマー満了(85.1)を過ぎてもBは未解決のまま、を確認。
**発表の見せ方**: 正解ボタンに金色の太枠（`Glow_A〜D`、`BtnBox_X` 内の Border、発表時だけ表示）＋`BtnBox_X` を1.08倍、
不正解は Opacity 0.3、パネル上の帯に「せいかいは X ！」。**正解ボタンが灰色にくすんでいた原因は、回答後に SetIsEnabled(false) で
無効化していたこと**（無効ウィジェットは Slate が減色描画する）。Tick の無効化条件を「(回答済み OR 非参加者) AND 未発表」に変え、
発表後は通常表示に戻す（クリックは GameState 側が解決済みで拒否）。WBP_Quiz / WBP_PostGoalQuiz2 の両方に適用。
**タイマー表示（2026-09-22）**: `TXT_TimerLabel`（残り時間）を Collapsed。`TXT_TimerCount` のスロットを
VAlign=Top・Padding.Top=26（中央揃えにすると日本語フォントの行高で下にずれる）にして円の中心へ。Tick の残り秒 `SetText` の手前に
`Branch(OR(解決済み, 回答数 >= 参加人数))` を挟み、全員回答以降は数字を止める（then は元の続きへ直結）。WBP_Quiz / WBP_PostGoalQuiz2 両方。
PIE: 全員回答時「6」で停止 → 発表後も「6」のまま。
**未確認**: 実プレイでゴール済み1Pが通常クイズを見る画面のボタン表示（A〜Dの配線修正後）。なお PIE のゲーム内時間は実時間より速く進む
（10秒待つ間に約17秒）ため、タイマー表示も速く減って見える。

## 0.32 直近の作業（2026-09-21）: 泳ぎの開始・終了のタイミングと地面へのめり込みを修正

ユーザー報告「泳ぎはじめが早くて地面に少しめり込む。泳ぎ終わりが遅く、そこでも地面にめり込む」。

**原因**: 泳ぐかどうかを固定の箱 `SwimZone` だけで判定していた。箱が両岸の陸地まではみ出していたため（開始側約1,900、終了側約400）、
陸の上で泳ぎに切り替わり、腰を水面の高さ（z=-150）に合わせる処理で体が地面に埋まっていた。

**修正**（`Source/doboroku_dev/DoborokuBridge.*`、C++、ビルド成功）:
- 足元の地面が水面より `SwimMinDepth`(150) 以上深いときだけ泳ぐ（Landscape をライントレースで取得）。
- 岸に上がる動きは「駒の移動速度×動きの長さ（0.8秒）先の地面が浅い」で開始。上がり終わりがちょうど水際になる。
- 泳ぎのポーズは足が後ろに、上がる動きは手と頭が前に大きく伸びるので、泳ぎ始めは体を少し前から始めて戻し（飛び込み）、
  上がる動きの間は少し後ろへ下げる（減速して岸をつかむ）。前に出す量はモデルごとに違うので、泳ぎ始めのフレームで実測している。
- 泳ぎに切り替えた最初のフレームで基準ポーズ（直立）が一瞬出ていたのも修正。

**PIE検証**: マス6→7の横断で、泳ぎの開始は水際（地面-340）、終了も水際（地面-234）。毎フレーム手・頭・足先の真下の地面と高さを比較し、
手番の駒では上がる動きの間のめり込み0、泳ぎ始めも水深約800の川底で3フレーム足先が触れるだけ。飛び込み直後と上がり終わり直前の
スクリーンショットでも岸へのめり込みがないことを確認。

調整用パラメータ（橋アクタ `Facility_Bridge` の Bridge|Swim）: `SwimMinDepth` / `SwimEntryMargin` / `SwimEntryTime` / `SwimExitPullback`。


## 0.31 直近の作業（2026-09-21）: ミニゲーム復帰時にゲーム開始説明画面が出る不具合を修正

`BP_DoborokuGameMode::StartGameEvent` は新規ゲームとミニゲーム復帰の両方で通る。末尾の `Delay` の後が
`Call ShowGameStartExplanation` に直結されていたため、復帰のたびに説明画面が出ていた。`Delay.then → Branch(bWasRestoringGame)`
を挿入し、復帰時は説明を飛ばして既存の `Schedule Next Turn` へ、新規時だけ `ShowGameStartExplanation` へ進むようにした。
PIEで確認：新規ゲームでは説明画面が表示され、`SaveStateForMinigame` → `OpenLevel(Doboroku_Main)` の復帰経路では
説明ウィジェットが生成されず、1Pがそのままサイコロを振れる状態で再開する。


## 0.30 直近の作業（2026-09-19）: 【重大】ゴール判定の誤判定・ゴール人数の過剰カウントを修正

ユーザー報告「通常モードでゴールした人数のカウントが壊れている。ゴールしていないのにゴール判定をすることがあり、
最終的にプレイヤーの人数よりゴールした人数が多くなる」。

**原因**: `BP_DoborokuPlayerState::MoveAndCheckGoal` の戻り値 `ReachedGoal` が、`Branch` と共有の純粋式
`(BoardPosition + DiceValue) >= 28` に直結されていた。Blueprint の純粋ノードは消費ノードが実行されるたびに
再評価されるため、Return ノードの実行時（`Set BoardPosition` で移動後）に**移動後の位置＋出目**で再計算されていた。
例：位置19で出目5 → 位置24に移動（ゴールしていない）なのに `24+5=29 ≥ 28` で `ReachedGoal=true`。`TakeTurn` は
これで `RegisterPlayerGoal` を呼ぶので、同じプレイヤーがゴール前に何度もカウントされ、`GoaledCount` が人数を超えていた。
誤登録されたプレイヤーには `GoalOrder` も付くため、最終順位（`GetPlayerRankKey`）にも影響していた。

**修正**:
1. `MoveAndCheckGoal` の `ReachedGoal` を新しい純粋式 `BoardPosition >= 28`（移動後の位置で判定）に付け替え。
2. `GameState::RegisterPlayerGoal` の先頭に `Branch(Player.GoalOrder == 0)` を追加し、同じプレイヤーの二重登録を無視。

**PIE検証**: 修正前に `MoveAndCheckGoal` を出目 6,6,6,5 で呼んで `(24, True)` が返ることを再現。修正後は同じ手順で
`(24, False)`、さらに出目2で `(26, False)`、出目6で `(28, True)`・`HasGoaled=True`。`RegisterPlayerGoal` を同じ
プレイヤーに2回呼んでも `GoaledCount` は1のまま、別プレイヤーは `GoalOrder=2` になることを確認。
`BP_DoborokuPlayerState` / `BP_DoborokuGameState` ともに `BS_UP_TO_DATE`・保存済み。


## 0.29 直近の作業（2026-09-17）: CPUがマスに止まった時の行動結果UI（`WBP_CPUActionResult`）を新規追加

ユーザー報告「今現在の実装だとCPUがマスに止まった際のイベントマスのUIがクイズマス以外でてこない」への対応。

**原因は不具合ではなく設計上の欠落**: `BP_DoborokuGameState::HandleConstructionCell` /
`HandleDisasterPreventionCell` はどちらも関数の先頭が `Branch(Player.IsCPUPlayer)` で、CPU側の分岐は
候補を順に試す自動解決チェーン（`BuildMajorConstruction` / `UpgradeMajorConstruction` /
`BuildDisasterPrevention` / `RepairDamage` / `InspectDisasterPrevention`）を同期実行して終わるだけ。
ディスパッチャ放送も pending フラグのセットも一切ないため、`OnCellScreenConfirmedGameModeHandler` の
分岐チェーンに到達せずUIが構造的に出なかった。クイズマスだけCPUでもUIが出るのは、クイズが「止まった人が
誰であれ未ゴール全員が同時回答する」設計だから。ミニゲームマスは別原因（デバッグ用の
`bDebugSkipMinigame` が既定ON、開発中はこのまま維持する方針）。

**採用方針（ユーザー選択）**: 選択操作を伴わない「結果表示専用UI」を1枚新設。既存の
`WBP_ConstructionChoice` / `WBP_DisasterPreventionChoice` には手を入れない。

**実装内容**
- GameState に `CPUActionResultText` / `ScratchCPUActionText` / `CPUActionResultPlayer` /
  `bCPUActionResultPending` / `bCPUActionResultWidgetOpen` / `CPUActionResultDisplayTime`(既定2.5秒) を追加。
- 新関数 `SetCPUActionResult(Player, Kind:int, RowName:FName)` — Kind(1=主要建設 / 2=グレードアップ /
  3=防災建設 / 4=修復 / 5=点検 / 6=何もできなかった)で分岐し、対応DTから `DisplayName` を引いて
  `「2P が 堤防 を たてました」` のような文言を組み立てて保存し pending を立てる。DT引きを関数内に集約した
  ので、呼び出し側24箇所はノード1つ足すだけで済む。
- 新関数 `CloseCPUActionResult()` — 2つのフラグをクリア。
- 呼び出しを、各 Build/Upgrade/Repair の `Success` を受ける `Branch` の**未使用だった `then`**（計20箇所）、
  `Inspect` の `then`（1箇所）、各チェーン末尾 `Branch` の**未使用だった `else`**（失敗時、計3箇所）に挿入。
  既存の配線は一切切っていない。24ノードすべてが CPU 分岐からのみ到達可能であることを、exec到達可能性の
  DFSで機械的に検証済み（人間の点検で誤発火しないことの確認）。
- ゲート: `IsTurnInputBlocked` に pending と widgetOpen の**両方**をOR、`IsCellScreenVisible`（カメラ凍結）
  には **widgetOpen のみ**をOR（pending は `TakeTurn` 同期時点で立つため、凍結条件に使うと駒が歩く前から
  カメラが固まる — §23 の教訓）。`InitializeGame` の先頭で両フラグをリセット。
- GameMode に `CPUActionResultWidgetRef` を追加。`OnMoveConfirmedGameModeHandler` が
  `bCellScreenConfirmPending` を立てる OR チェーンに `bCPUActionResultPending` を追加し、
  `OnCellScreenConfirmedGameModeHandler` の else チェーン末尾に新ブランチ → pending クリア →
  `CreateWidget` → `AddToViewport` → widgetOpen=true を接続。
- `WBP_CPUActionResult`: RootCanvas > PanelBorder（角丸24px・金色アウトライン・濃紺 A=0.86、画面下部の帯）
  > Txt_Message（40px・中央・白）。Construct で GameState の `CPUActionResultText` を読んで表示し、
  `RetriggerableDelay(CPUActionResultDisplayTime)` 後に自力で閉じる。ディスパッチャ購読ではなく保存値の
  読み取りなので、遅延生成でも「購読前の放送を取り逃がす」問題が起きない。

**PIE検証済み**: 建設マス・防災マスを実際の到着シグナル経路（`ProcessCellEvent` →
`OnMoveConfirmedGameModeHandler` → `RequestConfirmCellScreen`）で走らせ、マス説明UIの後に正しく開く →
正しい文言（「2P が 堤防 を たてました」「3P が 建物の耐震補強 を たてました」）→ 2.5秒で自力クローズ →
両フラグクリア → ターン再開 まで確認。6種類の Kind すべての文言も個別に確認。

**未対応（要判断）**: 表示時間の `WBP_DebugSettings` へのスライダー追加、資金マス／災害マスの結果表示
（spec §12.2 の獲得演出）。


## 0.28 直近の作業（2026-09-16）: 「7ターンモード」ボタンの白文字透過を修正(2回目、真因判明)

§0.27の直後、ユーザーから「白文字がまだ透過されている」と再報告。原因調査したところ、**§0.27で
「白文字修正版」として差し替えたファイル自体に不具合が残っていた**——画像の外周(背景)は正しく
アルファ0だったが、**白文字の内部ピクセルがA=0〜2(ほぼ完全透明)のままRGBだけ255,255,255**という
局所的な不具合で、これは自分が行った「コーナー1点だけのアルファチェック」では検出できていなかった。
ユーザー提供の2回目の修正版(`7ターンモード_丁寧切り抜き_統一サイズ_完全白文字版.png`)を、今度は
**文字が描画されている座標を実際にピクセルサンプリングしてA=255であることを確認してから**
インポート。クロップ後のサイズは前回と同一(443×126)のためアンカーボックス変更は不要。
`capture_preview`で白文字が正しく不透明に表示されることを確認済み。詳細な教訓はCLAUDE.md/AGENTS.mdの
該当箇所を参照。

## 0.27 直近の作業（2026-09-16）: ユーザー提供の「統一サイズ」素材に差し替え、§0.26のクロップ回避策を解消

ユーザーが§0.26で報告したサイズ不一致を受けて、`通常モード`/`7ターンモード`ボタンと人数アイコン
(1人〜4人)について、**きちんと統一されたサイズで作り直した**新素材(`*_丁寧切り抜き_統一サイズ.png`、
`Docs/モード選択画面/`と`Docs/プレイヤー人数・cpu選択画面/`に格納)を提供いただいたため差し替え。

新素材は6点とも同じ460×620キャンバスで、本物のアルファ(チェッカー柄焼き込みなし)。ただし可視
コンテンツの余白比率はキャンバス全体には対応していない(バナー系は上下に大きな余白)ため、既存の
「アルファbboxでクロップしてから使う」手順を踏襲——クロップした結果、`通常モード`(aspect 3.492)と
`7ターンモード`(aspect 3.516)がほぼ完全に一致(差0.7%)することを確認、§0.26で受け入れていた
歪み(クロップ後アスペクト比とボックスのアスペクト比の不一致による軽い縦伸び)が不要になったため、
両ボタンのアンカーボックスの高さを新しいアスペクト比に合わせて再計算(幅はパネル列の幅のまま据え置き、
上端Y座標も据え置きなので高さが少し縮み、次の要素との間に若干の余白ができるのみ)。人数アイコン4点も
同様にクロップ→各アイコン自身のアスペクト比でボックス幅を再計算。

`capture_preview`で両画面とも歪みゼロ・サイズ完全一致を確認、実PIEでもクリック動作を確認済み。

## 0.26 直近の作業（2026-09-15）: 「7ターンモード」ボタンのサイズをモックアップに合わせて修正

`Docs/モード選択画面/モード選択画面.png`と比較して、`通常モード`(緑)ボタンに対して`7ターーンモード`
(青)ボタンが明らかに小さく見える不具合を修正。両ボタンの`CanvasPanelSlot`アンカーは既に完全に同一
だったため、原因は**テクスチャ内部の可視コンテンツ(ピル形状)がキャンバス全体に対して占める余白比率
の違い**——前セクション(§0.25)で差し替えた新しい`T_ModeSevenTurn`ソース画像は、上下に大きな透明余白
が焼き込まれており(可視部分は高さの55%のみ)、`通常モード`側(可視部分は高さの80%)より明らかに縮んで
見えていた。

PowerShellでalpha bbox(実際の可視ピクセルの外接矩形)を実測してキャンバスに対する比率を比較し原因を
特定、`T_ModeSevenTurn`の元画像をそのbboxでクロップして再インポート(ボックス自体は変更せず)。クロップ
後の画像アスペクト比はボックスと完全一致しないため多少の縦方向の引き伸ばしは残るが、`capture_preview`
での拡大確認では気にならないレベルで、通常モードとほぼ同じ大きさ・見た目にそろった。実PIEでも
`Btn_Start`クリックまで確認(モード選択パネル自体はエディタのContent Browserパネルにビューポートが
隠れて画面キャプチャできなかったが、`capture_preview`は本物のSlate描画パスと同一なので視覚確認として
十分と判断)。詳細はCLAUDE.md/AGENTS.mdの該当箇所を参照。

## 0.25 直近の作業（2026-09-15）: プレイヤー人数・CPU選択画面＋7ターンモードボタンの素材差し替え

`Docs/プレイヤー人数・cpu選択画面/プレイ設定_UIパーツ_修正版/`の7点で、以下のテクスチャを差し替え:
`T_PIcon1〜4`(1〜4人アイコン、それぞれオレンジ/青/赤/緑の色分けに一新)、`T_PlayerCountHeader`/
`T_CPUStrengthHeader`(緑/青のバナー見た目を刷新)、`T_ModeSevenTurn`(タイトル画面の「7ターンモード」
ボタン)。

**7点中4点(`1人.png`/`2人.png`/`7ターンモード.png`/`プレイヤーの人数.png`)がチェッカー柄をRGBに
直接焼き込んだ非透過ファイル**(以前`T_TitleLogoOnly`等で発覚したのと同じAI生成画像特有の問題)
だったため、新しい色ベースの一括判定スクリプトで透過化してから再インポート(詳細はCLAUDE.md/
AGENTS.mdの末尾を参照 — 境界フラッドフィルでは届かない"完全に囲まれた隙間"のチェッカー柄も
正しく透過できる方式に改良)。

新素材はアスペクト比が旧素材と異なっていたため(アイコン: 0.75→0.833、ヘッダーバナー: 4.68→2.88)、
`WBP_PlayerSetup`の該当`CanvasPanelSlot`のアンカー幅を中心X・高さ据え置きで再計算(既存の「ボックス
アスペクト比を画像アスペクト比に合わせて歪み無しにする」方式を踏襲)。`T_ModeSevenTurn`はアスペクト
差が2%程度と小さかったためアンカー変更なし。

`capture_preview`と実PIE(タイトル→モード選択→プレイヤー設定画面)の両方で見た目を確認、崩れ・
チェッカー柄の残留なし。`WBP_TitleScreen`のプレビュー用デザイン時デフォルト値の一時変更は、
確認後に「はじめる/おわる」の正しい初期状態へ確実に戻し、保存済み(過去にこれを戻し忘れて起動時
バグを出した教訓が本ファイル§0.24以前にあるため、毎回明示的に確認)。

## 0.24 直近の作業（2026-09-14）: プレイヤー人数・CPU強さ選択画面(WBP_PlayerSetup)実装完了・PIE検証済み

モード選択の次に遷移する「プレイヤーの人数」「CPUの強さ」設定画面を、
`Docs/プレイヤー人数・cpu選択画面/`のモックアップとUIパーツ一式を元に実装。

**見た目**: `WBP_PlayerSetup`を`Border`(暗紺色半透明オーバーレイ)→`Canvas`(FILL固定、後述の
BorderSlotの罠を回避)→ロゴ・ヘッダー・2枚のカード(プレイヤー人数/CPUの強さ)・矢印ボタン・
数値表示・人数アイコン列・CPU直接選択ボタン・キャプション・もどる/これではじめるボタンの構成で
再構築。UIパーツZIPの18枚のPNG(すべて本物のアルファ、フラッドフィル不要)をそのままテクスチャ
インポート。「選択表示」画像2点は現在値のテキストが焼き込まれていて動的表示に使えないため、
単色`Border`+別の`TextBlock`に置き換え。人数アイコンの色分け(1人だけオレンジ)による動的
ハイライトは、対応する塗り分け違いの素材が揃っていないため今回は見送り(将来の任意対応)。

**ロジック**(全てPIEで実機確認済み):
- `Btn_PCountLeft`/`Right`: `SelectedHumanCount`を1〜4でクランプしながら増減、
  「{n} 人」表示を更新
- `Btn_CPULeft`/`Right`: `SelectedCPUStrength`を0〜2でクランプしながら増減。表示文字
  (やさしい/ふつう/つよい)は左右矢印共通の3分岐チェーンで更新(Left/Rightの`Set`ノードの
  `then`を両方ともこの共有チェーンの入口に接続 — 実行ピンは複数接続を受け付けるため可能)
- `Btn_CPUEasy2`/`Normal2`/`Hard2`: 直接選択、値と表示文字を同時に設定
- `Btn_BackSetup`: GameModeの新規`ReturnToModeSelect`カスタムイベント経由でタイトル画面の
  モード選択パネルに戻る
- `Btn_ConfirmStart`: 既存の`ConfirmPlayerSetup(HumanCount, CPUStrengthLevel)`を呼び出し、
  実際の盤面ゲームが正しい設定で開始することを確認
- `Construct`: `SelectedHumanCount`を1に初期化、初期表示「1 人」を設定
  (CDOのデフォルト値書き込みが環境側でブロックされたため、Construct時点のSetノードで対応)

**副次的に発見・修正したバグ**: 検証中、`BP_DoborokuGameMode`が実はコンパイルエラー状態になって
おり(`Set TitleScreenWidgetRef`ノードに不要な未接続`self`ピンが付いていた)、PIE開始時に
「ブループリントアセットコンパイルエラー」モーダルでエディタがフリーズする状態だった。ノードを
削除し正しいSPAWNキー(`SPAWN K2Node_VariableSet|Set Title Screen Widget Ref` — 変数の
生の名前ではなくスペース入りの表示名で検索する必要がある)で再作成して解決。

**教訓の詳細はCLAUDE.md/AGENTS.mdの末尾に今回分をまとめて追記済み**(BorderSlotのFILL罠、
CDO書き込みブロック、ウィジェットBP宛てのクロスブループリント呼び出しはフルアセットパスが必要、
FormatTextはピュアノード、SetText/FormatTextのテキストピンのset_node_pin_value不信頼性、
`build_graph`のvariable_setが不正なselfピンを生むことがある件、エディタがウェッジした際の
安全な診断・復旧手順、bindインデックス探索ループが実際にボタンを押してしまう副作用について)。

現時点で「プレイヤー人数・CPU選択画面」は既知の問題なし。次にやるとすれば人数アイコンの
動的ハイライト(現在は1人固定のオレンジ表示のまま)だが、優先度は低い。

## 0.23 直近の作業（2026-09-14）: 新しい結合済みタイトル画像で解決

ユーザーから新しい画像`タイトル一体版.png`(2103×748、本物のアルファチャンネル、タイトル文字と
サブタイトルが再び1枚に結合)を提供いただき、`T_TitleLogo`として再インポート。`IMG_Logo`のアンカー
ボックスを新しい画像のアスペクト比(2.812)に合わせて再計算(左端・幅は据え置き、高さのみ調整)。

**結果: 完全にクリーン。** 前回の分割画像で発生していた砂嵐ノイズは再現せず、かつ以前の結合画像に
あった「タイトルとサブタイトルの間の隙間のチェッカー柄」も、この新しい画像では発生していない。
`capture_preview`・実PIEの両方で確認済み、ログエラーなし。

不要になった分割時代の残骸(`IMG_Subtitle`ウィジェット要素、`T_TitleLogoOnly`/`T_SubtitleBanner`
テクスチャ)は削除済み。タイトル画面の見た目は現時点で既知の問題なし。

## 0.22 直近の作業（2026-09-13）: タイトルロゴ/サブタイトル分離を試みたが未解決の不具合により元に戻した

ユーザーから、タイトルロゴとサブタイトルの間の切り抜きが粗かったとのことで、それぞれ別々に透過処理した
2枚の新しい画像(`土木すごろく_タイトルロゴ_透明背景.png`/`みんなでつくろう安全なまち_サブタイトル_
透明背景.png`)を提供いただき、`IMG_Logo`を2枚に分割する形で実装を試みた。

しかしインポートした両テクスチャとも、**本来透明であるべき背景全体にグレーの「砂嵐」ノイズが乗る**
という問題が発生。ロゴ本体の絵柄自体は完全にクリアに描画されるにもかかわらず、その周囲の透明部分
だけが砂嵐状になる。PIE・オフスクリーンプレビュー・コンテンツブラウザのサムネイルの全てで再現。

**考えられる原因を一つずつ潰したが、全て否定された**(詳細はCLAUDE.md末尾の同名gotcha参照):
RGBチャンネルのアルファ0部分のノイズ(修正したが変化なし)、アルファチャンネル自体のノイズ(全画素
スキャンで皆無と確認)、インポート設定の相違(正常に動く同サイズテクスチャと全プロパティ完全一致)、
PNG構造の相違(チャンクリストも完全一致)、アンカーボックスのアスペクト比/ラップサンプリング(単独の
フルスクリーンテスト用ウィジェットでも再現、無関係と判明)、テクスチャストリーミングのタイミング
(強制ロードコマンド+待機後も変化なし)、画像解像度(縮小しても再現)、自作の修正スクリプト自体の
バグ(正常に動く別の画像に同じスクリプトをかけたところ問題なく綺麗に表示された→スクリプトは無罪)。

**結論**: 原因を特定できず。実害とのバランスを考え、`IMG_Logo`を実績のある結合済み`T_TitleLogo`
テクスチャ(タイトル文字とサブタイトルが1枚に焼き込まれた既存のもの)に戻した。分割によって解決したかった
「タイトルとサブタイトルの間の隙間のチェッカー柄」は軽微な見た目の問題として残るが、今回発生した
「画面全体が砂嵐になる」問題よりはるかに軽微なため、こちらを優先した。`IMG_Subtitle`要素自体は
ウィジェットツリーに残したまま非表示(Collapsed)にしてある(将来再挑戦する場合のため)。

ユーザーには、この2枚の新しい画像で原因不明のUnreal側インポート不具合に遭遇し、より安全な既存の
結合ロゴに戻したことを直接説明済み。

## 0.21 直近の作業（2026-09-13）: タイトル画面のコントロールパネルを「モード選択」表示に変形させる方式に再設計

ユーザーから仕様変更: 従来のように「はじめる」を押したら別画面(`WBP_StartScreen`)へ遷移するのではなく、
**タイトル画面(ロゴ・背景)はそのまま残し、コントロールパネル部分だけが「はじめる/おわる」から
「モード選択(通常モード/7ターンモード/もどる)」に切り替わる**方式に変更したいとの要望。
`Docs/モード選択画面/`にモックアップ画像と、実際に使う透過PNG3枚(モード選択ヘッダー・通常モード
ボタン・7ターンモードボタン、いずれも本物のアルファチャンネル付き、Gemini生成→透過処理済みで
そのままインポート可能)を用意してもらい実装。

**実装内容**(`WBP_TitleScreen`に追加):
- 新規テクスチャ`T_ModeHeader`/`T_ModeNormal`/`T_ModeSevenTurn`をインポート(3枚とも既に本物の
  アルファチャンネル持ち、`remove_white_bg`系スクリプトでの後処理は不要だった)。
- 新規ウィジェット: `PanelBG_Mode`(モード選択時用の縦長パネル背景、既存`T_ControlPanel`を再利用)、
  `TXT_BackLabel`(「← はじめる」)、`IMG_ModeHeader`、`TXT_ModeSubtitle`、`Btn_ModeNormal`、
  `Btn_ModeSevenTurn`、`Btn_ModeBack`(独自画像なし、プレーンな暗いグレーのButtonスタイル)。
- `Btn_Start.OnClicked`から旧`GetGameMode→Cast→Call ShowStartScreen→RemoveFromParent`チェーンを
  削除し、代わりに「`Btn_Start`/`Btn_End`/`Glow_Start`/`Glow_End`/`PanelBG`を`Collapsed`、
  `PanelBG_Mode`+モード選択群7要素を`Visible`」という12連続`SetVisibility`チェーンに置き換え。
  `Btn_ModeBack.OnClicked`はその逆方向のチェーン。
- `Btn_ModeNormal`/`Btn_ModeSevenTurn`の`OnClicked`は、既存`WBP_StartScreen::OnExperienceClicked`/
  `OnNormalClicked`と全く同じパターン(`GetGameMode→Cast to BP_DoborokuGameMode→Call ShowPlayerSetup
  (Mode=NewEnumerator1/NewEnumerator0)→RemoveFromParent`)を再現——`WBP_StartScreen`はこのフローでは
  もう使われなくなった(削除はしていない、資産としては残存)。
- 3ボタン全てに既存の押し込み演出(`SetRenderTranslation`/`SetRenderScale`on Pressed/Released)を
  同じパターンで追加。

**ハマった点**:
1. **縦長パネル背景の見た目**: 既存の`T_ControlPanel`(元々ほぼ正方形に近い比率で作られたテクスチャ)
   を大きく縦長のアンカーボックスに引き伸ばすと、テクスチャ内部の余白/角丸部分が不均等に伸びて、
   指定したアンカー範囲より内側に小さく表示される(上下に見えない隙間ができ、`もどる`ボタンが
   パネルの外にはみ出す)。`capture_preview`で確認しながらアンカー範囲を実際に見えている範囲より
   一回り広げる(上下に約±0.05)ことで帳尻を合わせた——UMGにこのテクスチャの「本当の9-slice」的な
   均等引き伸ばしをさせる標準機能は無いので、この種の使い回しは常にプレビューで実際の見え方を
   確認しながらの手動調整が必要。
2. **サブタイトルの折り返し崩れ→原因はPIEを止め忘れていたこと**: `TXT_ModeSubtitle`(長い日本語の
   案内文)がCenter揃え+`AutoWrapText`を設定しても左にはみ出す不具合に見えたが、原因は**編集中に
   PIEを停止し忘れていた**ことだった——PIE実行中は`does_asset_exist`が`False`を返す・`save_asset`が
   `False`で失敗する、という既知の症状に加え、`find_object`経由のプロパティ変更(`Text`をテスト用に
   変更してすぐ`capture_preview`)が反映されない/古い内容のままレンダリングされるという**新たな
   症状**も確認した。`StopPIE`→`compile_blueprint`→`save_asset`(成功を確認)→`capture_preview`と
   やり直したら、それまでの全ての編集(`WrapTextAt`・`Justification`含む)が正しく反映された。
   **教訓: `capture_preview`や`find_object`ベースの編集ループの結果が「なぜか変化しない」ときは、
   真っ先に`IsPIERunning`を疑うこと** — 単に`does_asset_exist`が偽になる程度の分かりやすい症状だけ
   でなく、編集そのものが(エラーも出さず)反映されないという厄介な形でも現れる。
3. **`WrapTextAt`は明示的なピクセル値が必要**: `AutoWrapText=True`だけでは`CanvasPanelSlot`の
   ストレッチ済みアンカー幅を自動検出してくれず、長文がボックス幅を無視して伸び続ける。
   `TextBlock::WrapTextAt`(ピクセル単位)を明示的に設定して初めて期待通りに折り返された。

**検証**: PIEで`Btn_Start`実クリック→パネルが正しく切り替わることを`Visibility`データで確認、
`Btn_ModeNormal`/`Btn_ModeSevenTurn`実クリック→`GameMode.SelectedMode`が正しい値になり
`PlayerSetupWidgetRef`に実ウィジェットが入り、タイトル画面が消えることを確認、`Btn_ModeBack`
実クリック→はじめる/おわるパネルに正しく戻ることを確認。全てログエラーなし。

## 0.20 直近の作業（2026-09-13）: ミニゲーム後の駒リスポーン位置バグ修正

ユーザー報告「ミニゲーム後の駒の位置について、前回いた位置にリスポーンするようにして」を受けて調査・修正。

**原因1（駒の移動ロジック自体）**: `BP_PlayerPiece::MoveToCellIndex`は瞬間移動ではなく、`CurrentCellIndex`(現在地)から目標セルまで盤面の経路に沿って歩く補間移動。ミニゲーム復帰時の駒配置は`MoveToCellIndex(BoardPosition)`を呼んでいたが、駒は新規Spawn直後で`CurrentCellIndex`が初期値のままだったため、スタート地点から目的地まで律儀に歩いてしまっていた（実際にはActor自体のTransformもSpawn時のデフォルト位置のままで、正しい位置に一切いなかった）。**Fix**: `BP_DoborokuGameMode::StartGameEvent`内の4体の駒配置処理に分岐を追加し、復元時は`Set Piece.CurrentCellIndex = BoardPosition` → `GetCellLocationByIndex(BoardPosition)` → `K2_SetActorLocation`で直接テレポートするよう変更（新規ゲーム開始時は既存の`MoveToCellIndex(0)`のまま）。

**原因2（見つけて直したはずが再発、根本原因）**: 修正1回目のテストで4人中1人しか正しくテレポートされなかった。原因は、復元判定に使った`bHasSavedGame`変数を`RestoreStateFromMinigame`の最後で`false`にクリアしていたため、その"後"に実行される4体の駒配置ループがこの値を読んだ時点で既に`false`になっており、正しく判定できていなかった（クリアされるタイミングと駒配置ループの実行タイミングの前後関係を見落としていた）。**Fix**: `BP_DoborokuGameMode`に新規スクラッチ変数`bWasRestoringGame`を追加し、`StartGameEvent`の復元判定(`Branch`)の直前に`bWasRestoringGame = bHasSavedGame`で値を確定・保存。4体の駒配置Branchの条件はこの確定値を参照するよう変更（`RestoreStateFromMinigame`が後から`bHasSavedGame`自体をクリアしても影響を受けない）。

修正後、PIEで4人全員の`CurrentCellIndex`/`ActorLocation`が`BoardPosition`と一致することを数値・スクリーンショットの両方で確認済み。

**教訓**: 「クリアされるフラグ」を、そのクリア処理より後で実行される別の判定に使い回すと、実行順序次第で意図しない結果になる。フラグを立てた後どこかで自動的にクリアされる設計の場合、それを参照する全ての箇所が「クリアされる前」に評価されることを保証できないなら、専用の確定値（スナップショット）を別変数に持たせること。

## 0.19 直近の作業（2026-09-13）: ミニゲーム(重機レース)統合 — 実装完了、PIE検証は未実施

**担当チャットの役割**: 別チャットで作り込まれた重機レースミニゲーム(`Docs/ミニゲーム関連/重機レース/DobokuGame_0913.zip`、別UEプロジェクト)を、メインの`doboroku_dev`プロジェクトへ実際に統合する作業。仕様書は`Docs/ミニゲーム関連/重機レース/重機レース_仕様書_v1_1.md`、統合の窓口仕様は`Docs/ミニゲーム関連/ミニゲーム統合ガイド.md`。

**やったこと**:
1. zipのContentフォルダ(Blueprints/Materials/Meshes/UI/Input/Maps、Backup・個人用Collectionsは除外)を、フォルダ構造を保ったままファイルコピーで`doboroku_dev/Content`直下に統合(`/Game/Blueprints/`, `/Game/Materials/`, `/Game/Meshes/`, `/Game/UI/`, `/Game/Input/`, `/Game/Maps/Lvl_RaceTest`)。ロード・コンパイルで相互参照が壊れていないことを確認済み。
2. **レベル遷移でGameState/GameModeが全消去される問題**への対応として、新規`BP_DoborokuGameInstance`(GameInstance)を作成しプロジェクト設定に登録。すごろく側の全プレイヤーデータ・盤面状態を保存/復元する仕組みを`BP_DoborokuGameState`に実装(`SaveStateForMinigame`/`RestoreStateFromMinigame`/`FindPlayerInArrayByNumber`/`ConsumeMinigameResultIfPending`)。
3. `BP_DoborokuGameMode`に`OnMinigameStarted`購読(→状態保存→`OpenLevel(Lvl_RaceTest)`)と、復帰用`RestoreGameAfterMinigame`(既存`StartGameEvent`を保存値で呼び出し、`InitializeGame`呼び出しと駒の初期配置だけを`bHasSavedGame`で分岐)を実装。
4. レース側`BP_GM_RaceTest`: `ReportResult`に結果集計を実装(同着でも一意な順位になるよう`FinishMiniGame`の比較ロジックを修正)、`OpenLevel`の戻り先を誤った`Lv_MainBoard`から実際の`Doboroku_Main`に修正、`NumHumanPlayers`をdoboroku仕様(人間1人固定)で初期化。
5. **既存の`HandleMinigameCell`が暫定UI(`WBP_MinigameResult`用の`BuildRandomMinigameRanking`+`OnMinigameResultReady`)を無条件発火していたため、新フローと二重動作しないよう削除**(重要、統合ガイドには明記されていなかった罠)。

全アセットはコンパイルエラー0件・保存済み。詳細な設計判断・ハマった点(パラメータ付きディスパッチャへのbind方法、Custom Eventの呼び出し方、`get_graph_definition`/`get_nodes_in_graph`のインデックス対応の罠、同着対応の順位計算など)は`CLAUDE.md`末尾の同名gotcha参照。

**PIE検証済み(2026-09-13追記)**: 「タイトル→モード選択→人数決定→ミニゲームマスに止まる(`HandleMinigameCell`直接呼び出し)→レース遷移→レース走行→`NextRound`連打でGameOver→`RequestFinish`→盤面へ自動復帰→コイン/ポイント/手番表示が正しく復元→実際にサイコロを振って駒が移動」の一連をPIEで通しで確認し、正常動作を確認した。検証中に2件のバグを発見し修正済み:
- **`DisplayedTurnPlayer`が復元処理で未設定のままだった** — 「いまのばん: -」と表示され、サイコロボタンが押せなくなるバグ。`RestoreStateFromMinigame`の末尾(`bHasSavedGame=false`をセットする直前)に`DisplayedTurnPlayer = GetCurrentPlayer()`を追加して修正。
- **`BP_GM_RaceTest::bReturnToBoard`をtrueにする処理がどこにも無かった** — 手動でセットしない限り、レース終了後`OpenLevel(Doboroku_Main)`が永久に呼ばれないバグ(統合時に見落としていた)。`ReceiveBeginPlay`の`NumHumanPlayers=1`設定の直後に`bReturnToBoard=true`を自動セットするよう追加して修正。
- 修正後、`bReturnToBoard`を手動セットせず最初から最後まで通しで再検証し、正常動作を再確認済み。

**まだ未検証(次回以降でよい、優先度低)**:
- 実際のドラフトUI(`IMC_Draft`の4パッド入力)は今回`HandleMinigameCell`直接呼び出し+`NextRound`連打というショートカットで進めたため未検証。CPU任せの自動選択だけは機能している(NumHumanPlayers=1が正しく伝わり、レースが実際に3D空間で完走した)。
- ミニゲーム統合ガイド§3の「未確定・要相談の項目」(ゴール済みプレイヤーの扱い、同着処理)は今回は暫定対応(同着はPlayerIndex若い順)で進めた。仕様として問題ないか要確認。

## 0.18 直近の作業（2026-09-13）: パネルを半透明に+ボタンのホバー/コントローラーフォーカス表示+押し込み演出

ユーザーから2点の演出依頼: (1)コントロールパネルの背景を完成時は透けるようにしたい、(2)はじめる/おわる
ボタンをマウス・コントローラーどちらで選択しても分かりやすく、押し込みのような演出が欲しい。

(1)は「画面全体の背景」か「パネル画像自体」のどちらを指すか曖昧だったため確認したところ、**パネル画像
自体を半透明にして背後のタイトル画面の背景がうっすら透けて見えるようにしたい**という回答だった。

**実装**:
- `PanelBG`(`T_ControlPanel`)のBackgroundブラシの`tint_color`のアルファ値を調整。PIE中にライブ
  ウィジェットインスタンスを直接編集して複数の値(0.82→0.55→0.68)を試し、その都度スクリーンショットで
  確認する高速ループで決定 → **最終値0.68**。アセット本体にも同じ値を書き戻してcompile+save。
- `Btn_Start`/`Btn_End`の背後(パネルより前・ボタンより後ろ)に`Glow_Start`/`Glow_End`という`Image`を
  追加。`WidgetService.reorder_component(widget_path, component_name, new_index)`でz順を調整(既存の
  remove_child+add_child再追加トリックより簡単な正式なAPI)。
- `Tick`で毎フレーム `KismetMathLibrary::BooleanOR(Widget::IsHovered(), Widget::HasKeyboardFocus())`
  を評価し、`Glow_X`の`Visibility`をVisible/Collapsedに切り替え。**`UButton`標準のHovered/Pressed
  スタイルはマウスホバーにしか反応せず、コントローラー/キーボードのナビゲーションフォーカスには反応
  しない**ため、この専用チェックが必要だった。
- 最初のグロー実装(8px外側に拡張・アルファ0.9)は**パネルのテクスチャを完全に覆い隠し、`Btn_End`では
  パネルの角丸を突き破って背景にまではみ出す**という失敗だった。PIEスクリーンショットの該当箇所を
  切り抜き2倍拡大して確認し発見。**修正: 拡張幅3px・アルファ0.4**に縮小 → パネルの金属質感を保ちつつ
  柔らかい金色のハイライトとして自然に見えるようになった。
- 「押し込み」演出: `Btn_Start`/`Btn_End`に`OnPressed`/`OnReleased`をバインドし、押下時に
  `SetRenderTranslation((0,4))` + `SetRenderScale((0.96,0.96))`、離した時に`(0,0)`/`(1,1)`に戻す。
  この2つのイベントはコントローラー/キーボードの確定ボタンでも(フォーカスが当たっていれば)マウス
  クリックと同様に発火するため、追加の分岐なしで両入力方式に対応できた。

**検証方法**: 実マウス・実コントローラーが無い環境のため、`unreal.Widget.set_focus()`(discover_python_class
で見つけたPythonネイティブメソッド、BPノードではない)でライブウィジェットにキーボード/コントローラー
相当のフォーカスを与え、`has_keyboard_focus()`で確認 → スクリーンショットでグロー表示を確認。押し込みは
生成される`BndEvt__..._OnButtonPressedEvent__.../OnButtonReleasedEvent__...`を直接`call_method`で
呼び出し、`render_transform`の値が期待通り変化→リセットされることを確認。

詳細はCLAUDE.md末尾の同名gotcha参照。

## 0.17 直近の作業（2026-09-13）: `WBP_TitleScreen`を実際の起動フローに接続+ボタン配線完了

ユーザーが自分でPIEしてもタイトル画面が見えない、と報告(「一度こちらの方で確認したいんですが、
こちらでPIEしても、タイトル画面が確認できません。」)。原因は`WBP_TitleScreen`がこれまで
`spawn_widget_in_pie`による手動デバッグ表示でしか確認されておらず、**`BP_DoborokuGameMode`の
実際の起動チェーンは直接`WBP_StartScreen`を作成していた**ため(=タイトル画面自体はバグではなく、
単に本番フローに未接続だった)。

**`BP_DoborokuGameMode::EventGraph`の起動チェーンを変更**:
- 旧: `Create WBP_DebugHUD → AddToViewport(DebugHUD) → Create WBP_StartScreen → Set
  StartScreenWidgetRef → AddToViewport(StartScreen)` が起動時に自動実行。
- 新: `... → AddToViewport(DebugHUD)` の`then`の接続先を、新規追加した
  `Create WBP_TitleScreen → Set TitleScreenWidgetRef(新規オブジェクト変数) →
  AddToViewport(TitleScreen)` に付け替え。旧`Create WBP_StartScreen`以降のチェーンはそのまま
  残し、新規パラメータ無しCustom Event `ShowStartScreen`の`then`から呼べるようにした(＝
  「オンデマンドで元のチェーンを再実行する」形。`disconnect_pin`+`connect_nodes`で既存リンクを
  付け替え、`build_graph`で新規ノード追加、という組み合わせ)。

**`WBP_TitleScreen`にクリックハンドラを実装**:
- `Btn_Start.OnClicked` → `GameplayStatics::GetGameMode`(pure) → `Cast To BP_DoborokuGameMode`
  → (成功時) `Call ShowStartScreen`(castの戻り値を`self`に) → `RemoveFromParent`(selfピン未接続
  =暗黙の自分自身でOK、コンパイルエラーなし)。
- `Btn_End.OnClicked` → `KismetSystemLibrary::QuitGame`(`SpecificPlayer`未接続でも動作 =
  内部で最初のローカルPlayerControllerにフォールバックする)。

**検証方法**(このプロジェクトで確立済みの「`*WidgetRef`経由で実ハンドラを呼ぶ」パターンを使用):
`BP_DoborokuGameMode`に新規`TitleScreenWidgetRef`オブジェクト変数(`add_object_variable`で作成
— 既存の"objectリファレンス変数はprimitive型しか作れない"という古いgotchaは誤りで、
`add_object_variable`なら一発で作れる)を追加し、CreateWidgetの戻り値をSetするノードを挿入。
PIE起動後、`gm.get_editor_property("TitleScreenWidgetRef")`で実ウィジェットを取得し、
`call_method("BndEvt__WBP_TitleScreen_Btn_Start_K2Node_ComponentBoundEvent_0_..._DelegateSignature")`
/ `Btn_End`版(index=1)を直接呼び出して確認:
- はじめる → タイトル画面が消え、`WBP_StartScreen`のモード選択画面(体験モード/通常モード)が
  正しく表示された(スクリーンショットで確認)。
- おわる → 別のPIEセッションで呼び出し、`IsPIERunning`が`False`に変化(ゲームが正しく終了)。

通常の`StartPIE`(手動操作なし)でもタイトル画面が自動表示されることをスクリーンショットで確認済み
— これでユーザー自身のPIEでも最初にタイトル画面が見えるようになった。

**まだ残っている**(任意/軽微): タイトルロゴの小さなチェッカー柄の焼き込み(メインタイトルと
サブタイトル帯の間の隙間)。

## 0.16 直近の作業（2026-09-13）: 背景除去スクリプトを滑らかに改良+パネル実装完了

ユーザーから「切り抜きの部分が粗い」との指摘。原因は背景除去スクリプトが**アルファ値を0か255かの
二択(ハードエッジ)で決めていた**ため。これを、境界付近のピクセルの白さに応じて滑らかにアルファを
変化させる方式(連続的なランプ)に改良し、角の丸み等がなめらかに見えるようにした(境界を横切る
アルファ値が`0→26→26→51→89→255`と段階的に変化することを確認)。

あわせてユーザーから、修正版の「左コントロールパネル」(チェッカー柄問題を解消した白背景版)と、
「おわるボタン」(下の余計な影を除去した版)を受け取り、改良スクリプトで処理・タイトクロップして
`T_ControlPanel`(1364×767)・`T_BtnEnd`(1364×766)として再インポート。`WBP_TitleScreen`の
仮グレー矩形パネルを実際のパネル画像に、`Btn_End`のスタイルも新しいテクスチャに差し替え。

PIEで確認 — 本物の金属パネル(角丸・ネジ・ヘアライン加工)の上に両ボタンが正しく配置され、
影の問題も解消済み。見た目は`配置図.jpg`とほぼ一致。

**まだ残っている作業**: ボタンのクリック処理(はじめる→モード選択画面へ、おわる→ゲーム終了)と
GameModeの起動フロー変更(現在も直接`WBP_StartScreen`を表示している)は未実装。タイトルロゴの
小さなチェッカー柄の焼き込み(メインタイトルとサブタイトル帯の間の隙間)も任意で残っている。

詳細は`CLAUDE.md`末尾の同名gotcha参照(改良版スクリプトのアルゴリズム詳細)。

## 0.15 直近の作業（2026-09-13）: 「はじめる」「おわる」ボタン実装(スクリプトで背景除去)

これまで3回試して失敗していた透過PNG問題の根本原因が判明: **Gemini等の画像生成AIに「透明背景で」と
指示しても、AIはアルファチャンネルを出力できず、チェッカー柄という「絵」を描いてしまう。** PNG形式で
保存しても、フォーマット上はアルファチャンネルがあるのに実際の値はほぼ全域が不透明(255)で、RGB側に
チェッカー柄の色(明るいグレーと暗いグレーの交互)が焼き込まれているだけ、という状態だった。

**対策**: プロンプトを「単色の白背景で」に変更してもらい、生成された画像(白背景、チェッカー柄なし)を
`はじめるボタン.jpg`/`おわるボタン.jpg`として受け取り、**自作のPowerShellスクリプトで背景除去**
(画像の外周から白色ピクセルをBFS(幅優先探索)で塗りつぶし、外周と繋がっていない白(文字の内部など)は
保護する方式)。誤って文字の中身まで透明にしてしまう問題を回避しつつ、確実に透過PNG化できた。
背景除去後、実際のコンテンツの外接矩形でタイトクロップしてからインポート:
`T_BtnStart`(1296×496)、`T_BtnEnd`(1034×526)。

`WBP_TitleScreen`に`PanelBG`(仮のグレー矩形、`左コントロールパネル`の本番画像待ち)・`Btn_Start`・
`Btn_End`を追加し、`配置図.jpg`をピクセル解析(ASCIIアートで濃淡マップ化)して求めた比率で配置。
PIEで見た目を確認済み — ボタンは正しく透過して表示され、配置図とほぼ一致する位置に収まった。

**小さな見落としを発見**: タイトルロゴ(`T_TitleLogo`)にも、メインタイトルとサブタイトル帯の間の
狭い隙間に、小さなチェッカー柄の焼き込みが残っていた(スクリーンショットを拡大して発見)。全体には
ほぼ影響しない程度の小さな箇所のため、修正するかどうかはユーザー判断待ち。

**まだ未対応**:
- `左コントロールパネル`画像はまだチェッカー柄問題が未解決(同じ「白背景で生成→スクリプトで除去」の
  流れで対応予定)。届き次第、`PanelBG`のプレースホルダーと差し替える。
- ボタンのクリック処理(はじめる→モード選択画面表示、おわる→ゲーム終了)とGameModeの起動フロー変更は
  まだ未実装。

詳細は`CLAUDE.md`末尾の同名gotcha参照(背景除去スクリプトの実装詳細、ロゴの見落とし発見方法など)。

## 0.14 直近の作業（2026-09-13）: 新規`WBP_TitleScreen`にロゴを実装(ボタンは保留)

タイトル画面を「はじめる/おわる」の専用画面として別途作る方針(以前の設計相談でB案として合意)に
基づき、`/Game/Doboroku/Blueprints/UI/WBP_TitleScreen`を新規作成。

- `解像度＿高.png`(1243×417、高解像度版ロゴ、透過確認済み)を`T_TitleLogo`に上書きインポート。
- `WBP_StartScreen`への一時的な組み込み(前回のセッションで解像度確認のためだけに追加した
  `IMG_TitleLogo`と非表示化した`TXT_Title`/`TXT_Subtitle`)は元に戻し済み — ロゴの本来の置き場所は
  この新しい`WBP_TitleScreen`。
- `WBP_TitleScreen`は`CanvasPanel`ルート + 背景`Border`(仮の水色、マップ完成までの仮置き) +
  ロゴ`Image`。ロゴの配置は`タイトル画面案.png`(1672×941)を目視で分析し、ロゴの外接矩形を
  画面全体に対する比率(x: 28%〜78%, y: 4.8%〜34.6%)として算出、`CanvasPanelSlot`の
  Anchorsをその比率でストレッチ指定(オフセット0)することで、解像度に依存せず同じ比率の位置に
  常に配置されるようにした。比率は画像自体のアスペクト比(1243:417)とも一致するよう選定して
  いるため、歪みは発生しない。
- PIEで表示確認し、モックアップと近い位置・大きさになっていることを確認済み。

**「はじめる」「おわる」ボタンはまだ未実装** — ユーザーが用意した画像が`.jpg`でアルファチャンネルを
持てないため、PNGでの再保存待ち。ボタン画像が揃い次第、同じ`WBP_TitleScreen`に追加し、
`はじめる`クリックで既存の`WBP_StartScreen`(モード選択画面)へ遷移、`おわる`でゲーム終了、という
導線を実装する予定。GameModeの起動フロー自体もまだ`WBP_StartScreen`を直接表示する現状のままで、
`WBP_TitleScreen`を最初に表示するようには未接続(ボタンが揃ってから配線する)。

詳細は`CLAUDE.md`末尾の同名gotcha参照(`CanvasPanelSlot`の比率アンカーの組み方、
`capture_image`のPIE埋め込み時のエディタUI映り込みなど)。

## 0.13 直近の作業（2026-09-12）: タイトルロゴ画像の透過確認→インポート

`Docs/タイトル画面案.png`(AI生成のタイトル画面モックアップ)からロゴ文字部分を切り抜いて
Widgetに組み込みたいという要望に対応。

- ユーザーの1回目の保存(`Gemini_Generated_Image_....jpeg`)は見た目上チェッカー柄で透明そうに
  見えたが、**拡張子が`.jpeg`でそもそもアルファチャンネルを持てない形式**だった。PowerShellで
  `[System.Drawing.Image]::FromFile($path).PixelFormat`を確認したところ`Format24bppRgb`(アルファ
  なし)であることが判明し、チェッカー柄は実は不透明な灰色/白のピクセルとして焼き込まれていた。
- 2回目の保存(`title_logo_transparent_cropped.png`)は`Format32bppArgb`で、実際にピクセルの
  アルファ値をグリッドサンプリングして背景側が`A=0`、ロゴ本体が`A=255`になっていることを確認 —
  正しく透過PNGだった。
- `/Game/Doboroku/UI/Textures/T_TitleLogo`としてインポート(`TEXTUREGROUP_UI`に設定)。
- 使い捨てのテストWidget(青い背景の上にロゴ画像を重ねただけのもの)をPIEで表示し、透過が正しく
  描画される(灰色の四角や縁が出ない)ことをスクリーンショットで確認してから削除。

詳細・ハマったポイント(`WidgetService.add_component`の引数順、`SlateBrush.image_size`が
Pythonから直接設定しづらい件など)は`CLAUDE.md`末尾の同名gotcha参照。

## 0.12 直近の作業（2026-09-12）: 待機中の駒がカメラの方を向くように(→顔が見える向きに修正)

ユーザー要望「idle状態で駒はカメラに向かって正面を向くようにして(正対するようにして)」に対応。
`BP_PlayerPiece::Tick`の既存`Branch(bIsMoving)`の`else`(未移動=待機時)が今まで何も繋がっていな
かったため、そこにカメラの方を向く処理を追加した(`GetPlayerCameraManager→GetCameraLocation`と
自身の`GetActorLocation`を`FindLookAtRotation`に渡し、Yawだけ取り出して`SetActorRotation`)。

**最初の実装は逆向き(背中がカメラ側)だった**。ユーザー指摘「逆向きです。idle時に顔をみえるように
して」を受けて調査したところ、待機用メッシュ(`PieceIdleSkeletalMesh`、以前の黒表示バグ対応で
コンポーネントにYaw=90の補正が入っている)はアクターのローカル+X軸が「背中側」、−X軸が「顔側」に
対応していることが判明。`BreakRotator`の`Yaw`出力に180度を足す(`Add_DoubleDouble`)ことで
どちらの軸がカメラを向くかを反転させ、顔側がカメラを向くように修正した。

検証時の教訓: 最初にカメラの視点からの引きの1枚のスクリーンショットだけで「正面向き」と判断した
のは誤りだった(このキャラクターのフード・襟は前後どちらから見てもそれっぽく見えてしまう)。
今回は駒の片側・反対側の両方から寄ったアングルで確認し、片方は後頭部(顔なし)、もう片方は
上着の胸ポケットと笑顔の一部が見えることを確認して初めて正しいと判断した。

詳細は`CLAUDE.md`末尾の同名gotcha参照(`build_graph`の正しいPython呼び出し形もあわせて記録)。

## 0.10 直近の作業（2026-09-11）: 影側の暗さをライティングで解決(SkyLight強度アップ)

0.9までのテクスチャ明るさ調整後も「光の当たり方なのか若干暗く見えます」とのフィードバック —
これは色ではなく、`DirectionalLight`の反対側(影になる面)が暗いという**ライティングの問題**と
判断。

- 同じ駒を光が当たる面/影になる面の両方からスクリーンショットで比較し、影側が明確に暗いことを確認。
- 第一候補として`Config/DefaultEngine.ini`に既にあった`r.LocalExposure.ShadowContrastScale`
  (Local Exposureのローカルトーンマッピング機能)を0.8→0.05まで下げて試したが、**見た目にほぼ
  変化なし**(このゲームのようなフラットで低ダイナミックレンジのシーンでは効果が薄いと判明)。
- 第二候補の`SkyLight`強度を上げる方法に切り替え。PIE中に`SkyLight`アクターの
  `light_component.intensity`を直接書き換えてリアルタイムに試し(1.0→3→8→15→20→35と段階的に
  上げてスクリーンショット比較)、**20.0**で影側にも自然な色・グラデーションが出て、かつ
  盤面全体(床・他の駒)も白飛びしないバランスと判断。
- Editorワールドの実アクター(`EditorActorSubsystem.get_all_level_actors()`で取得、PIE中の
  インスタンスではない)に同じ値を設定し、`LevelEditorSubsystem.save_current_level()`で保存。
  新規PIEセッションで値が20.0のまま反映されていることを確認済み。
- テクスチャ側の`adjust_brightness`等(2.05/1.4/0.2、全4色)はそのまま維持。

詳細は`CLAUDE.md`末尾の同名gotcha参照。

## 0.9 直近の作業（2026-09-11）: 明るさ調整の追加チューニング＋全色適用

0.8で黄色に適用した明るさ調整(1.35/1.15)では「未だに黒っぽいです」とのフィードバック。
1色ずつ試す方針で、まず1P(赤)だけをより強く(1.8/1.3/彩度0.15)調整してPIEで確認 →
ユーザーから「あと少しだけ明るくしてそれを全体適用して」と了承をもらったため、
最終的に`adjust_brightness=2.05`, `adjust_saturation=1.4`, `adjust_vibrance=0.2`を
4色すべて(各色のConstructionWorker/idle、計8テクスチャ)に適用。赤・青・緑はPIEで
明るく鮮やかになったことを確認済み(黄色は前段階の確認で確認済み)。

## 0.8 直近の作業（2026-09-11）: 黄色駒の明るさ改善 + 頭上の色球削除

ユーザーから2点の指摘・依頼:
1. 「黄色だけを用いていたときはもっと明るかったです」— 3P(黄色)の駒が以前より暗く見える。
2. 「頭上の色球は削除して」— `PieceColorMarker`（各プレイヤーの体が別モデルになった今は冗長な、
   頭上の色識別用の小球）を削除してほしい。

**明るさ調査**: レベルの露出設定(`PostProcessVolume PPV_Global`のオートエクスポージャー、
`DirectionalLight`強度25000)を疑い、`ShowFlag.EyeAdaptation 0`で無効化してみたところ画面全体が
白飛びしたため、オートエクスポージャーは「正しく明るいシーンを補正している」だけで犯人ではないと判明。
4色のマテリアルインスタンスのパラメータ(DiffuseColorMapWeight, AmbientColor等)もすべて色間で完全に
同一だったため、マテリアル設定の問題でもない。唯一の違いは各色のベースカラーテクスチャそのもの
（赤・青・緑は`_r`/`_b`/`_g`サフィックス付きの後発インポート版、黄色だけ元のサフィックスなしテクスチャ
＝色分け前からある無加工のオリジナル）。**対処**: 黄色のベースカラーテクスチャ（歩行・待機の両方）に
`adjust_brightness=1.35`, `adjust_saturation=1.15`, `adjust_vibrance=0.1`を設定。レベル全体の照明を
変えず、対象アセットのみに限定した可逆的な調整。PIEのビフォーアフタースクリーンショットで明るさ向上を
確認済み。

**色球削除**: `PieceColorMarker`はグラフ内で`SetPieceColor`(4色分、各色の
`SetSkeletalMeshAsset`呼び出しの直前に挟まっていたため削除後に再配線が必要だった)と
`SetFrontFocus`(こちらは末端ノードだったため再配線不要)の計12ノードから参照されていたため、
先にそれらのノードを削除・再配線してからコンポーネント本体を`remove_component`で削除。
コンパイルエラーなし、PIEで色球が表示されないことを確認済み。

詳細は`CLAUDE.md`末尾の同名gotcha、および`project_player_piece_walk_animation.md`の
「2026-09-11 follow-up 2」セクション参照。

## 0.7 直近の作業（2026-09-11）: 待機状態(idle)が真っ黒になるバグの修正

ユーザー報告「確認したところ待機状態(idle)のときが真っ黒です」（歩行時は正常、idle時のみ）を調査・修正。
原因は2つ重なっていた:

1. **アイドルメッシュの正面向きが歩行メッシュと90度ズレていた。** 単独の検証用Blueprintでアイドル
   メッシュだけ配置し、歩行メッシュで正しく映ったカメラ角度から撮ると横/背面が映ることを確認。
   `RelativeRotation`の`Yaw`を試行錯誤し、`Yaw=90`で正面(顔)が正しく明るく映ることを確認。
   `PieceIdleSkeletalMesh`の`RelativeRotation`を`(Pitch=0,Yaw=90,Roll=0)`に設定（色に依存しない
   固定値、赤・青で確認済み、他2色も同一パイプライン由来のため同様と判断）。
2. **本当の主原因**: `PieceSkeletalMesh`と`PieceIdleSkeletalMesh`の両コンポーネントに、ユーザーが
   以前行った失敗済みの色変更実験の残骸`M_Idle_Red_Test`マテリアルが`OverrideMaterials`として
   Blueprint CDOレベルで残っていた。これはBlueprintのグラフのどこにも現れない(=`SetMaterial`
   ノード等が一切無い)、コンポーネントのプロパティとして直接埋め込まれた上書きで、正しい色別
   `tripo_material_*`を静かに覆い隠していた。`set_component_property(bp, comp, "OverrideMaterials",
   "()")`で両コンポーネントともクリアし、コンパイル・保存。PIEで4Pの`PieceIdleSkeletalMesh`の
   `override_materials`が空配列になったこと、および実際に緑色で正しく表示されることを確認済み。

**教訓**: メッシュ自体のマテリアルアセットを確認しても正常なのに描画が黒い/おかしい場合、
コンポーネントの`OverrideMaterials`プロパティ自体を疑うこと（グラフ監査では発見できない）。
詳細は`CLAUDE.md`末尾の同名gotcha、および`project_player_piece_walk_animation.md`の
「2026-09-11 follow-up」セクション参照。

## 0.6 直近の作業（2026-09-11）: プレイヤーごとの色モデル適用

`/Game/Characters/{red,blue,yellow,green}` にユーザーが色ごとの完全な3Dモデル一式（歩行メッシュ・
アイドルメッシュ・アニメ・独自スケルトン・専用マテリアル）をインポート済みだったのを、1P=赤/2P=青/
3P=黄/4P=緑（`WBP_PlayerHUD`の配色と一致）に正しく適用した。作業中に判明した重要事項:

- **`SetPieceColor`はユーザーが前回エディタで直接いじった痕跡（黄色を別の色にしようとした失敗実験
  `SetVectorParameterValueOnMaterials`約20個、空の`SetMaterial`）が残っていたため削除して整理した。**
  また`PieceIdleSkeletalMesh`という新規コンポーネント（ユーザーが既に追加済み、アイドル時のメッシュ
  表示切り替えロジックもBeginPlay/Tick/MoveToCellIndexに既に配線済み）があったが、`PlayAnimation`の
  アニメ指定ピンが3箇所とも空だった。今回、色ごとに`PieceSkeletalMesh`/`PieceIdleSkeletalMesh`の
  メッシュと`CurrentWalkAnim`/`CurrentIdleAnim`（新規オブジェクト参照変数）を切り替えるようにし、
  空だったアニメ指定ピンも埋めた。各色は専用スケルトンを使っているため、黄色のアニメを他の色の
  メッシュに再生すると壊れる可能性があった点に注意。
- **新発見**: `unreal.BlueprintService.add_object_variable`でオブジェクト参照型のBlueprint変数を
  問題なく追加できる（`CLAUDE.md`の古いgotchaは`add_variable`単体の話で誤って「不可能」と一般化して
  いた）。
- 検証中、新しい色のメッシュがPIEでもエディタビューポートでも真っ黒に見えて焦ったが、**単なる逆光**
  だった（カメラを反対側に回すと正しい色が見えた）。
- `PieceColorMarker`（頭上の色球、旧単色モデル時代の識別用）は今や冗長。削除はしていない（未依頼のため）。
  ユーザーに確認の余地あり。

詳細・全経緯は `project_player_piece_walk_animation.md` の「2026-09-11」セクション参照。

# 引継ぎメモ（最終更新: 2026-09-07）

新しいチャットを始めたら、**このファイル → `CLAUDE.md`（同フォルダ）の順に読むこと。**
`CLAUDE.md` には VibeUE / Blueprint 操作の罠が時系列で蓄積されている（末尾の gotcha 群が最重要）。
Codex等、Claude Code以外のツールで作業を引き継ぐ場合は `CLAUDE.md` の代わりに **`AGENTS.md`**（同一内容）を読むこと。

## 0.5 直近の作業（2026-09-07）: 駒モデル刷新 + 歩行アニメーション + 経路追従移動

`/Game/Doboroku/Blueprints/Board/BP_PlayerPiece` を作業員モデルに刷新し、歩行アニメーション・経路追従移動を実装済み。
詳細は memory の `project_player_piece_walk_animation.md` を参照。要点:

- 駒モデル: 旧コーン(プレースホルダー)→ `/Game/Characters/ConstructionWorker/Standard_Walk` スケルタルメッシュ
  （新規コンポーネント `PieceSkeletalMesh`、スケール**900**）。プレイヤー色識別は頭上の小球
  `PieceColorMarker`（既存の `MI_PlayerColor_*` を流用）に変更。旧`PieceMesh`は削除せず非表示化。
- **移動ロジックを瞬間移動→経路追従の補間移動に全面書き換え。** 盤面はスネーク状（1-7が+X、8-14が-X…と
  90度で折れ曲がる7セグメント構造）なので、単純な直線補間だと角を斜めに突っ切ってしまう
  （ユーザー報告「駒の移動方向と体の向きが正しくない」で発覚）。新規変数
  `CurrentCellIndex`/`MoveWaypoints`（配列）/`MoveWaypointIndex`/`TargetCellIndexForMove` と新規関数
  `GetCellLocationByIndex(Index)` を追加し、`MoveToCellIndex` は現在地の次のマスから目標マスまでの
  ウェイポイント列を組み立てて`Tick`で1区間ずつ歩くようにした。歩行アニメーションは
  `Standard_Walk_Anim` をループ再生、`MoveDuration`（1区間あたりの秒数、既定**1.8秒**）ごとに次の区間へ。
- 同一マスに複数駒がいる時の分散配置 `SetFrontFocus` が非表示化した旧`PieceMesh`をクラス指定で
  探していて無効化されていたのを新メッシュ向けに修正、分散幅の定数もスケール変更（150→900）に合わせて
  6倍に比例更新。あわせて駒が地面から浮いていたバグ（旧コーン用の高さオフセットを引きずっていた）も修正。
- **重大インシデント**: 移動完了待ちに `while piece.get_editor_property("bIsMoving"): time.sleep(0.1)` を
  Unreal組み込みPython内で実行し、**ゲームスレッドを完全にデッドロックさせてエディタが応答不能になった**
  （`Tick`とそのループが同一スレッドを奪い合うため）。`BuildAndLaunchGame.ps1 -SkipBuild` で復旧。
  **今後絶対にやらないこと**: エンジン駆動の状態変化をUnreal内Pythonの `while`/`time.sleep()` で
  待ってはいけない。別々の `execute_python_code` 呼び出しの間に、ホスト側（Bashツール等）で `sleep`
  すること。

## 0. 最初に確認すること

1. **`unreal-mcp` MCPサーバーの接続** — 失敗していることが何度かあった。Unreal側の作業前に必ず確認する。
   接続失敗は「機能が無い」のではなく接続の問題なので、ユーザーに再接続を依頼すること。
2. **PIEテスト前に** `unreal.PerformanceService.set_background_throttling(False)`、終わったら `True` に戻す。
3. **トークン節約ルール**（`CLAUDE.md` §10）に従うこと。研究室のTeamプランを**全員で共有**しているため、
   使いすぎると他の人の枠を奪う（超過課金は発生しない＝止める必要はないが、無駄遣いは避ける）。
4. **今後の実装方針（2026-09-06 ユーザー指示）**: これまで全機能をBlueprintのみで作ってきたが、
   **C++の方が実装しやすい部分（複雑な分岐ロジック・値の対応表・配線ミスが起きやすい処理など）は今後C++で書くこと。**
   `Source/doboroku_dev/` にはまだボイラープレートしかない（ゲームプレイクラスはゼロ）。UMG/Slateを
   C++から触るなら `doboroku_dev.Build.cs` に `Slate`/`SlateCore` の追加が必要。C++変更後は
   `BuildAndLaunchGame.ps1` でビルドし `lastBuild.status == "succeeded"` を確認するまで完了扱いにしない
   （`CLAUDE.md` 冒頭の Environment/evidence 節を参照）。単純な配線・ディスパッチャ購読・Widgetレイアウト
   は引き続きBlueprintの方が早いことが多いので、都度どちらが適切か判断する。

---

## 1. プロジェクト概要

「土木すごろく」— 土木を題材にした4人対戦型すごろくゲーム。Unreal Engine 5.8 + VibeUE の Python API で開発。

- **確定仕様書**: `Docs/土木すごろく_ゲーム仕様書_確定版_v1.0.md`（本書の §番号 はこの文書のもの）
- **プレイヤー構成**: P1 = 人間、P2〜P4 = CPU（`BP_DoborokuGameMode` にハードコード）。
  「1Pの番しかサイコロを振れない」のは**正しい動作**（`CanHumanRoll` が非CPUを要求している）。
- **主要アセット**:
  - `/Game/Doboroku/Blueprints/Core/` — `BP_DoborokuGameState` / `BP_DoborokuGameMode` / `BP_DoborokuPlayerState` / `BP_BoardCamera`
  - `/Game/Doboroku/Blueprints/UI/` — 各ウィジェット
  - `/Game/Doboroku/Blueprints/Board/` — `BP_PlayerPiece` / `BP_BoardCell`
  - `/Game/Doboroku/Data/` — DataTable・構造体・Enum

---

## 2. 最重要の設計原則 — ゲームロジックと表示の分離

**`TakeTurn` はサイコロ〜マス効果〜手番交代まで全部を同期的に解決する。**
一方、駒の移動・カメラ・UI は遅れて演出される。そのため **表示系が生のゲーム状態を直接読むと必ずズレる。**
実際にユーザーから3回連続で「ズレている」と報告を受け、その都度この原則で直した。

| 用途 | 参照するもの |
|---|---|
| ゲームロジック（判定・加点・進行） | `GetCurrentPlayer()` など**生の状態** |
| カメラの注視先 | `OnNextTurnReady` → `TurnTransitionDelay + CellUIDelay` 待ち |
| 「いまのばん」ラベル | `DisplayedTurnPlayer`（`PromoteDisplayedTurn` が `OnDiceStopped` 解禁後に更新、後述） |
| サイコロを振るボタンの有効/無効 | `CanHumanRoll()`（`DisplayedTurnPlayer == GetCurrentPlayer` を含む） |
| 物理サイコロの停止・出目表示・駒の移動 | 人間の手番は `OnDiceStopped`（スペース再押下）待ち、CPUは `TurnTransitionDelay` 後に自動（後述） |
| 各マスのUI生成 | `TurnTransitionDelay + CellUIDelay` 待ち |

**ただしブロック用フラグ（`b*Pending` 系）は即座に立てること。** 演出だけ遅らせ、ガードは遅らせない。
次に「〜がズレている」と言われたら、まずそこが生の状態を読んでいないかを疑うこと。

### サイコロの「目押し」停止（2026-09-06 追加）

サイコロは振ってから**人間の手番なら押した瞬間まで**回り続ける（タイマーで自動停止しない）。CPUの手番だけ
`TurnTransitionDelay` 後に自動停止する。`bDiceStopPending` / `OnDiceStopped`（GameState）が唯一の合図で、
`BP_Dice`・`BP_PlayerPiece`（駒移動）・`WBP_TurnHUD`（出目表示）は全員これを購読して同時に反応する。
詳細な設計・ハマった点は memory の `project_dice_roll_animation.md` を参照（`IsTurnInputBlocked` に
`bDiceStopPending` を足さないとCPUターンが人間の未確定ロールを追い越して進んでしまう、等）。

### ターン進行まわりの主要メンバー（`BP_DoborokuGameState`）

- **入力ガード**: `IsTurnInputBlocked()` = `bConstructionChoicePending` OR `bPreventionChoicePending`
  OR `bMinigamePending` OR `bPostGoalQuizPending` OR `bQuizWidgetOpen` OR（クイズ進行中）OR `bDiceStopPending`
- **ターン駆動**: `RequestHumanRoll()` → `CanHumanRoll()` → Custom Event `ExecuteTurn` → `ScheduleNextTurn`
  （`ScheduleNextTurn` はブロック中は自分を呼び直してポーリングし、解除されたらCPUなら続行・人間なら停止）
- **表示用**: `DisplayedTurnPlayer` / `PromoteDisplayedTurn` / `LastDiceValue` / `bDiceStopPending`
- **ディスパッチャ**: `OnDiceRolled` / `OnDiceStopped` / `OnNextTurnReady` / `OnConstructionChoiceRequested` /
  `OnPreventionChoiceRequested` / `OnMinigameResultReady` / `OnPostGoalQuizStarted` / `OnPostGoalQuizResolved`
  （いずれも引数なし。ウィジェット側が GameState から必要な値を直接読む方式）

---

## 3. 完成している機能

### ゲームシステム（仕様書の穴はすべて塞がった）

- **ターン進行** — `WBP_TurnHUD`（画面下中央）。「いまのばん: 1P（あなた）/ 4P（CPU）」「でため」「サイコロを振る」。
  CPUの手番は `ScheduleNextTurn` が自動進行し、選択待ち中は自動でポーズする。
  **スペースキーの入力経路は `BP_BoardCamera`（プレイヤーPawn）の1本だけ**で、同じ `RequestHumanRoll` ガードを通る。
- **クイズマス**（§7.4）`WBP_Quiz` — 4人同時回答、CPU自動回答（2〜7秒・正解率60%）、速度順位でコイン配分、20秒でタイムアウト。
- **建設マス**（§7.1）`WBP_ConstructionChoice` — 手番プレイヤー単独の選択。主要建設5種／全完成後はグレードアップ。
  費用不足・建設済み・強化済みは自動グレーアウト。
- **防災マス**（§7.2）`WBP_DisasterPreventionChoice` — 防災建設4種／被害の修復／点検を1リストに統合し状況で出し分け。
  **可変長リストを固定11スロット**（0-3 = 防災建設 / 4-9 = 修復 / 10 = 点検）で扱う設計。
- **ミニゲームマス**（§7.6）`WBP_MinigameResult` — 中身は §14 で対象外のため **順位ランダム＋報酬配布の暫定実装**。
  画面に「※ミニゲームの中身はこれから作ります」と明記。本実装は既存の `OnMinigameStarted` に繋げばよい（未使用で温存）。
- **ゴール後クイズ**（§7.5）`WBP_PostGoalQuiz` — ゴール済み・回答3問未満のみ。正解で知識+1（コインなし）。
  通常クイズとは**別の状態変数**を使う（同時に開きうるため）。開始は他UIが閉じるまで待つ。
- **災害マス・資金マス** — 既存実装（`TriggerDisaster` / `HandleFundCell`）。
- **結果画面** `WBP_ResultsScreen` — 合計まちづくりポイント順にソート表示。
- **スタート画面** `WBP_StartScreen` — 体験モード／通常モード選択。

### 演出・補助

- **カメラ** `BP_BoardCamera` — 桃鉄風の2段階演出。**ターンが回ってきた時点で（振る前に）その駒を参照**し、移動したら追従する。
- **駒** `BP_PlayerPiece` — 作業員モデル（`Standard_Walk`スケルタルメッシュ）が歩行アニメーション付きで
  盤面のスネーク経路をマス単位で歩く（2026-09-07実装、詳細は上記「0.5」参照）。同一マス上ではX/Yスロットで
  重ならないよう配置。
- **デバッグ設定画面** `WBP_DebugSettings` — PIE中に **Tabキー**で開閉。下記パラメータを実行中に調整できる。

---

## 4. 調整可能なパラメータ（Tabキーのデバッグ画面）

| 表示名 | 変数 | 既定値 | 意味 |
|---|---|---|---|
| Pitch / Yaw / Distance | — | — | カメラ位置 |
| FollowSpeed | `FocusInterpSpeed` | 2.0 | カメラが目標へ追いつく速さ |
| ターン遷移速度 | `TurnTransitionDelay` | 1.0 | 振ってから駒が動くまで |
| マス効果まち | `CellUIDelay` | 1.5 | 駒が着いてからマスUI・表示が切り替わるまで |
| CPUかんかく | `CPUTurnDelay` | 3.0 | CPUの手番間隔（**上2つの合計2.5秒より長く保つこと**） |

- ゲーム開始時は `StartGameEvent` で **1.5秒**待ってから最初のターンが始まる（盤面を見せるため）。
- **既定値は `BP_DoborokuGameMode::StartGameEvent` が実行時にセットしている。**
  デバッグ画面のスライダーは BeginPlay 時点の値しか読めないため、スライダー側のデザイン時の値と揃えること
  （揃っていないと表示が食い違う。詳細は `CLAUDE.md` の該当 gotcha）。
- 「まだ表示が早い／遅い」と言われたら、まず **マス効果まち** を動かしてもらうのが手っ取り早い。

---

## 5. 次にやるべきこと（優先度順）

> **システム的な穴は全て塞がっている。** 全マス種別と §13 のラウンド進行の各ステップが実際に動く。
> 残っているのは見た目・演出・コンテンツのみ。

1. ~~サイコロアセット~~ — **完了（2026-09-06、複数回の追加修正あり）**。`BP_Dice`
   （`/Game/Doboroku/Blueprints/Board/BP_Dice`）を実装済み。当初 `/Game/Fab/Classic_dice/dicemodel` を
   使う予定だったが、目の配置が1〜6の正しい対応になっていないことが判明したため、
   `/Engine/BasicShapes/Cube` + 21個の `Sphere` から自作。`OnTurnStarted`/`OnNextTurnReady` で駒の隣に
   事前移動。**「目押し」対応**: 振った後は人間の手番なら**スペースキーを再度押すまでタイマーなしで回り続け**、
   押した瞬間に `LastDiceValue` に対応する回転で着地・駒移動・HUD表示が同時に確定する（CPUの手番だけ
   `TurnTransitionDelay` 後に自動）。`GameState::OnDiceStopped` が唯一の合図で `BP_Dice`/`BP_PlayerPiece`/
   `WBP_TurnHUD` 全員がこれを購読。詳細・ハマった点（`IsTurnInputBlocked` に足さないとCPUが追い越す等、
   ノード削除後の繋ぎ直し忘れでサイコロが全く回転しなかった話も含む）は memory の
   `project_dice_roll_animation.md` と `CLAUDE.md` 末尾gotchaを参照。レベルに1体配置済み
   （`BP_Dice_Instance`）。**新規セッションでまず「サイコロ動く？」だけでも一度PIEで実際に見てから次に
   進むこと**（過去に配線切れが2週間分のデータチェックをすり抜けた実績あり）。
2. **タイトル画面** — 現状は `WBP_StartScreen`（モード選択）が最初。タイトルはその手前に挟む想定（§14 で正式名称は未定）。
3. **§12.1 常時表示HUD** — 4人分の合計ポイント／コイン、手番プレイヤーの強調。現状は開発用 `WBP_DebugHUD`（生テキスト）のみ。
4. **§12.2 ポイント獲得演出** — 獲得理由・種類・増加量の一時表示と数え上げ。現在は即時加算のみ。
5. ~~駒の最終モデルと歩行アニメーション~~ — **完了（2026-09-07）**。上記「0.5 直近の作業」参照。
   `project_player_piece_walk_animation.md` に全経緯あり。
6. **ミニゲーム3種の中身** — §14 で対象外。暫定実装で穴は塞いである。

### 既知の制限

- `GetHumanPostGoalParticipant` は**人間1人前提**。§2.1 は人間2〜4人も許容しているが、GameMode が
  1人 + CPU3体をハードコードしているため現状は問題なし。人間を増やすならゴール後クイズUIも
  `WBP_Quiz` と同じ4人分パネル方式にする必要がある。
- 「何も選べません」系のメッセージなど、§14 で保留になっている分岐は暫定文言のまま。

---

## 6. PIEでの検証レシピ

```python
# 1) PIE開始（StopPIE と StartPIE は別コールに分けること。同一コールだと失敗する）
unreal.PerformanceService.set_background_throttling(False)
vibeue.exec_tool("EditorToolset.EditorAppToolset", "StartPIE")

# 2) ゲーム開始（スタート画面の実ボタンハンドラを叩く）
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
gm = unreal.GameplayStatics.get_game_mode(world)
gm.get_editor_property("StartScreenWidgetRef").call_method("OnExperienceClicked")

# 3) サイコロを振る（inject_key は Actor の InputKey に届かない。生成ハンドラを直接呼ぶ）
# ※ 最初の1P（人間）とは限らない。手番の順序はゲーム開始時のサイコロで決まるので、
#   事前に gs.get_editor_property("DisplayedTurnPlayer").get_editor_property("PlayerNumber") で確認すること。
pawn = unreal.GameplayStatics.get_player_pawn(world, 0)
k = unreal.Key(); k.import_text("SpaceBar")
pawn.call_method("InpActEvt_SpaceBar_K2Node_InputKeyEvent_1", args=(k,))
# 人間の手番はここでサイコロが回転し始めるだけで止まらない（bDiceStopPending=True）。
# もう一度同じ呼び出しをすると「止める」判定になり、その瞬間の LastDiceValue に対応する回転で確定する。
# 回転演出自体を確認したい場合は、この直後と1秒後の dice.get_actor_rotation() を比較すること
# （bRolling が True のままかつ回転値が変化していることを見る＝過去に配線切れで無反応だった実績あり）。

# 4) ウィジェットのボタンを押す（GameMode の *WidgetRef から実ハンドラを呼ぶ）
w = gm.get_editor_property("ConstructionWidgetRef")
w.call_method("BndEvt__WBP_ConstructionChoice_Btn_Option0_K2Node_ComponentBoundEvent_0_OnButtonClickedEvent__DelegateSignature")

# 5) テスト用に手番を進めたいときは内部APIを直接（ガードの内側）
gs = unreal.GameplayStatics.get_game_state(world)
gs.call_method("ExecuteTurn")
```

- **ガードは必ず両方向で確認する**（ブロック中は動かない ＋ 非ブロック時はちゃんと動く）。
  片方だけだと「そもそも呼べていなかった」のを見逃す（実際に一度見逃しかけた）。
- 自動クローズするパネルはMCPの往復より短命。見た目を見たいときは一時的に Duration を伸ばす。
- 状態で判定できることはスクリーンショットを撮らない（トークン節約）。多カラムのレイアウトだけは実機スクショ必須。

---

## 7. 参照すべきメモリファイル

`C:\Users\kinosita\.claude\projects\C--Users-kinosita-Documents-Unreal-Projects-doboroku-dev\memory\` 配下:

- `MEMORY.md` — 全メモリのインデックス。まずこれ。
- `project_dice_roll_animation.md` — **サイコロ実装の全経緯（Fabアセット断念→自作→サイズ調整→重なり回避→
  目押し化→回転が動かないバグの発見と修正）。サイコロ絡みの作業前に必読。**
- `project_turn_input_and_minigame.md` — **ターン送り・CPU自動進行・入力ガード・演出タイミング3段階の修正履歴（サイコロアセットを足す前に必読）**
- `project_post_goal_quiz.md` — ゴール後クイズ（通常クイズと状態を分けた理由・開始を遅延させた理由）
- `project_construction_cell_ui.md` — 建設マスUIの設計判断
- `project_disaster_prevention_cell_ui.md` — 防災マスUI（可変長リストを固定11スロットで扱う設計）
- `project_quiz_cell_implementation.md` — クイズマス実装の経緯と重大バグ3件
- `project_results_screen.md` — 結果画面／スタート画面
- `project_piece_and_camera_roadmap.md` — 駒・カメラの設計判断（旧プレースホルダー時代の記録。解決済み）
- `project_player_piece_walk_animation.md` — **駒モデル刷新・歩行アニメーション・経路追従移動の全経緯
  （2026-09-07）。今後駒の見た目・移動に触るなら必読。**
- `feedback_debug_settings_screen_pattern.md` — デバッグ設定画面への項目追加パターン

---

## 8. 特に踏みやすい罠（全文は `CLAUDE.md` 末尾）

**Blueprint編集を始める前に `CLAUDE.md` の gotcha 群に目を通すこと。** 特に危険なもの:

- `build_graph` の `variable_set` は `params` の `"value"` を**エラーも出さず無視する**。必ず `set_node_pin_value` で設定し readback で確認する。
- `build_graph` の `spawner_key` は `SPAWN ...` キーを受け付けない → `create_node_by_key` を使う（キーは日本語ローカライズ。必ず `discover_nodes` から取る）。
- 別クラスのメンバーへの Set は `create_node_by_key` の `SPAWN K2Node_VariableSet|Set <名前>` か `member_set`。`variable_set` は `class` 指定を無視する。
- クラス型・オブジェクト型のピン既定値は `get_node_details` に**表示されない**。設定失敗と誤判断しないこと。
- 同一オブジェクトから同じ `Delay` 入り Custom Event を複数回呼ぶと、後のDelayが前を潰す → 呼び出し元インスタンスごとに分ける。
- 手作業で「4人分を4回展開」した複雑な配線は、コンパイルが通るのに実行が不安定になることがある → `ForEachLoop` に書き直すと直る。
- 「全員が条件を満たしたか」は `ForEachLoopWithBreak` より**カウンタと配列長の比較**の方が確実。
- HorizontalBox / VerticalBox の子スロットは既定 `Automatic` で横並びが左に潰れる → `find_object` で `Slot` を掴んで `SlateChildSize(FILL)`。
- 入力にガードを足す前に**全Blueprintで同じキーのバインドを洗う**（実際に発火するのは所持Pawn側）。
- `InputService.inject_key` は Actor の InputKey に届かない（`handled_down:true` でも発火していない）。
- クリックハンドラは**自前の表示更新を先、ゲーム側の呼び出しを後**に書く（逆だと結果表示を上書きしてしまう）。
- `LogsToolset.GetLogEntries` は必ず `category:"LogBlueprint", pattern:"Error"` に絞る（広いと自分のPython出力を拾って大量にトークンを消費する）。
- PIEでの `Delay` は指定時間の約2倍かかる（原因未特定・実害は軽微）。
- `StopPIE` は非同期。同一コール内で `StartPIE` すると失敗する。
- PIE中・停止直後は `get_nodes_in_graph` などが `None` / 空を返すことがある → `scan_paths_synchronous(force_rescan=True)` して読み直す。
- `KismetMathLibrary::Add_FloatFloat` は存在しない（`Add_DoubleDouble` を使う）。関数名を1つ間違えると、それを参照する接続すべてが別々の失敗として報告される。
- `capture_image {"source":"editor"}` はレベルエディタが複数ペイン構成（`ViewportService.get_viewport_info().layout != "OnePane"`）だと**別ペインの古い画面を撮り続けることがある**。撮り直す前に一度 `set_viewport_layout("OnePane")` + `set_viewport_type("perspective")` + `set_realtime(True)`。
- Fabの「ダイス」的アセットは**目の配置が1〜6と対応している保証がない**（このプロジェクトの`Classic_dice`は実際に対応が壊れていた）。ゲームロジックに使う前に全6面を目視確認すること。
- **`delete_node` でexecチェーン途中のノードを消したら、その手前のノードの `then` を次のノードへ明示的に繋ぎ直す。** `disconnect_pin`で隣接ピンを掃除しただけでは自動的には繋がらない。コンパイルは通り、データ状態のチェックも通ってしまうため、実際にPIEで**視覚的に**（例: 1秒間隔で2回actorの回転値をサンプリングするなど）確認しないと見逃す。実際にサイコロの回転演出がまるごと死んでいたのに気づかなかった実績あり。
## 0.92 直近の作業（2026-09-27）: ポーズ画面（＋ボタン）と音量設定

- 新規 C++ `Source/doboroku_dev/DoborokuPauseMenu.*`（Widget Blueprint なし）。
  - `UDoborokuPauseMenu`（GameInstanceSubsystem）: 入力プロセッサを `EInputPreProcessorType::PreGame` で登録し、盤面の全プロセッサ（サイコロHUD・建設メニュー・クイズ）より先に動く。
  - 開く: プロコン＋（`Gamepad_Special_Right`、XInput の Start も同じ）／キーボード P／パッケージ版のみ Escape（エディタでは Escape が PIE 停止なので使わない）。誰のパッドでも開ける・操作できる。
  - 開ける条件: `Doboroku_Main` で、ゲームが始まっている（`ActiveTurnOrder` か `TurnOrderPlayers` が空でない）とき。タイトル・人数設定・ミニゲーム・結果画面では開かない。
  - 開いている間は `SetGamePaused(true)`（Delay・クイズタイマー・歩行・演出がすべて止まる）で、キー入力はすべてポーズ画面が消費する。
- 画面（`UDoborokuPauseMenuWidget`、ZOrder 1000）: 全画面を黒 55% で暗くし、中央のパネルに3ページ。
  - ポーズ: 「せってい」「タイトルへ もどる」。
  - せってい: 「ぜんたい／BGM／こうかおん」のスライダー（パッド左右で10%刻み、マウスでドラッグ可）＋「もどる」。
  - タイトルへ もどる？: 「はい／いいえ」（初期カーソルは いいえ）。はい → ポーズ解除 → GameInstance `bHasSavedGame=false` → `OpenLevel(Doboroku_Main)` でタイトル画面へ。
  - 操作: 上下で選択、A/Enter/Space で決定、B/BackSpace で1つ戻る、＋/P でどのページからでもゲームに戻る。マウスはホバーで選択が追従。
- 音量: `SaveGame` スロット `DoborokuSettings`（`Saved/SaveGames/`）に保存し、ワールドごとに適用。ぜんたい＝オーディオデバイスの `SetTransientPrimaryVolume`、BGM＝`SC_BGM`、こうかおん＝`SC_SE`＋`SC_UI`（サウンドミックスのクラス上書き）。
  - ミニゲームの BGM 2曲・`/Game/BGM/*` 3曲を `SC_BGM` に、ミニゲームの効果音4つを `SC_SE` に割り当てた（未設定だった）。雨音（マーケットのCue）は `UDoborokuAudioDirector` が `SoundClassOverride=SC_SE` を付ける。
  - `UDoborokuAudioDirector` の BGM を `bIsUISound=true` にした（ポーズ中も流れ続け、音量を聞きながら調整できる）。ほかの音はポーズ中は止まる（エンジン仕様）。
- `UDoborokuDiceTurnWidget`: ポーズ中はマウスを食べない。ポーズ中は CPU マス説明の自動クローズとパッドA中継を止める（ウィジェットはポーズ中も Tick するため）。
- PIE 検証: タイトルで＋が無反応 → ゲーム開始後に 2P のパッド＋で開いてポーズ → 下/A で確認画面 → B で戻る → 設定で左右キーで音量が変わる → 4P の＋で閉じてポーズ解除 → P で開いて「はい」でタイトル画面・新規状態に戻る、まで確認。ポーズ中に A を押してもサイコロは回らない。音量はテスト後 100 に戻して保存した。
- 追加（同日）: 設定画面を「おと／ゲーム／がめん」の3区分7行にした。
  - ゲーム: 「CPU ばいそく」（オン／オフ）と「CPU のはやさ」（1.5〜2.0倍、0.1刻み）。Tab パネルの「CPU 倍速」と同じ `UDoborokuCPUFastMode` を操作し、Tab パネル側のチェックボックス／スライダーも同期する（`SyncFromMode`）。セーブデータにも保存するので、起動をまたいで残る。
  - がめん: 「ウィンドウ／フルスクリーン」（ボーダーレス）と「がしつ」（ひくい／ふつう／たかい＝エンジンの Scalability 1/2/3。0 は Lumen が切れるので使わない）。`UGameUserSettings` に書いて保存する。**エディタではエディタ自体が変わってしまうので適用しない**（値の表示と切り替えだけ）。パッケージ版で要確認。
  - 選択肢の行はパッドの左右（または A）で切り替え、マウスは行の ◀ ▶ をクリック。
  - PIE でパッド操作で全行を変更 → Tab パネルのチェックも連動 → 元の値に戻して保存、まで確認。
- 修正（同日、ユーザー報告「設定画面で操作が正常に行えないことがある」）: マウスが乗っている項目を毎フレーム選択していたため、カーソル（ゲーム中も表示されている）がパネル上に止まっていると、パッド／キーで動かした選択が次のフレームでカーソル下へ戻っていた（上下が効かない、左右で別の行が変わる）。マウスが実際に動いたフレームだけホバーで選択するようにした。PIE でパッド操作を再確認。
- 未確認: 実機プロコンの＋、耳での音量確認、パッケージ版での Escape・画面モード・画質。

## 0.91 直近の作業（2026-09-27）: 【重大】盤面で 2P 以降が自分のコントローラーでサイコロを振れない

- 原因
  - 2P 以降のパッドは Slate のユーザー 1〜3 として登録されている（`DoborokuHidGamepad` の `EnsureMapped`）。同時回答のクイズが、誰の入力かを見分けるためにこれを使っている。
  - 盤面のローカルプレイヤーは 1P だけなので、ユーザー 1〜3 の入力はゲーム（`BP_BoardCamera` の SpaceBar / パッドA の確認チェーン）に届かず捨てられていた。
  - その結果、サイコロを振る・止める・移動確定・マス説明を閉じる・開始説明を閉じる、のすべてが 1P のパッドでしかできなかった。
- 修正（`UDoborokuDiceTurnWidget`。盤面の間ずっと表示されている HUD）
  - 入力プロセッサが、ユーザー 1 以上のパッドA を見たら `QueuePadConfirm` を呼び、次の Tick で `ReplayPadConfirm` がポーンの `InpActEvt_SpaceBar_*` を呼ぶ。1P のパッドA と全く同じ処理を通る。
  - 受け付けるのは、表示中の手番（`DisplayedTurnPlayer.PlayerNumber`）がユーザー番号＋1 のときと、ゲーム開始説明中だけ。
  - 建設/防災メニュー・クイズ・パッドメニューが表示中なら中継しない（それらがそのボタンを自分で処理するため）。
  - 実行時にも同じ手番かを再確認する。入力は消費しないので、クイズやメニューには従来どおり届く。
- テスト用: `UDoborokuDebugLibrary::SimulateUserKey(UserIndex, KeyName)`
  - Slate の実際の入力経路で、指定ユーザーとしてキーを押す。
  - ユーザーごとに入力デバイスを割り当てて登録する。`FKeyEvent` のユーザー番号コンストラクタはユーザー番号をそのままデバイス ID に使い、それが 1P に割り当たっていると 1P の入力になってしまう（最初の検証で誤って「2P のボタンで 1P が振れた」ように見えた）。
  - 手順は `Tools/Test/pad_roll_test.py`（`press(user)` / `state()`）。
- PIE 検証（4 人とも人間）
  - 2P のパッドで開始説明を閉じられた。
  - 1P の手番では 2P〜4P のパッドは何も起こさなかった。1P のパッドで振る→止める→移動確定→マス説明を閉じる、ができた。
  - 2P の手番では 4P のパッドは何も起こさなかった。2P のパッドで振る→止める→移動確定→マス説明を閉じる、ができ、2P の駒が進んだ。
  - クイズの回答はこの変更の経路外で、再検証していない（タイムアウトに間に合わなかった）。

## 0.90 直近の作業（2026-09-27）: 道路舗装の演出でローラーがバックする／舗装後の車道の種類をそろえる

- マス6脇の行き止まりの土の路肩（`Town_DirtShoulder_Paving`）を削除し、`Paved_Town_DirtShoulder_Paving` を最初から舗装済み（常に表示）にした。
  - `BuiltSwitch_RoadPaving` の両リストから外し、`RollerPathCount` は 13 → 12。
  - 行き止まりの枝が無くなったので、ローラーは後退しない。
- `Paved_Route_Gap` と `Paved_Route_CarDirt_06` を、車線付きの `SM_road_009` から平らなアスファルトの単位メッシュ（`SM_Strip_RouteGapPaved` / `SM_Strip_CarDirt06Paved`）に替えた。
  - つながる `Strip_CarRoad_2_6` と舗装済みの路肩に種類をそろえるため。
  - `Tools/TerrainGen/paving_unify.py`（`apply` / `undo`、バックアップは `paving_unify_backup.json`）。
- C++ `ADoborokuBuiltSwitch::BuildRollerPath` / `RollerPointRaw`: 重なった部品のつなぎ目で、ローラーが一瞬後ろへ跳ねていた。
  - 次の部品には、前の部品の終点を投影した位置から入る。
  - 横方向のずれは 1500 かけて消す（`FRollerTile.Enter` / `Span` / `EnterOffset`）。
  - ビルドは成功。
- PIE 検証: `Tools/Test/paving_roller_test.py` で2回実施し、逆走・横滑りのフレームは 0。舗装後の見た目も確認した。

## 0.90 直近の作業（2026-09-27 夜）: 下水道管【24】仕様書 07 の実装、【23】Niagara の調査

確認はコンパイル（`WBP_PipeCleanerCommonHUD` は `BS_UP_TO_DATE`）と、スクリーンショット2枚だけ。画像は `Saved/MinigameUI_Screens/0927_b5/`。盤面側（/Game/Doboroku/）と C++ は変えていない。

### 【24】「のこり N こ」と「下水がくるぞ！」（`WBP_PipeCleanerCommonHUD`）
- 取り込み：`2_Import/Import_MinigameUITextures_v3.py` だけを実行した（v1・v2 は実行していない）。
  - `/Game/UI/Minigame/T_Pipe_DirtRemain`（678×240）と `T_Pipe_SewageWarning`（1422×616）。大きさは registry と一致した。
- 置いたもの（1920×1080 での値）
  - `Img_DirtRemain`：上中央アンカー、x790 y152、339×120、`T_Pipe_DirtRemain`
  - `SB_DirtRemain`：ScaleBox（ScaleToFit・DownOnly＝大きすぎるときだけ縮める）、x953 y182、76×55
    - 中に `Txt_DirtRemain` を置いた。フォント・色・中央ぞろえ・影は `Txt_TimeRemain` からコピーした。ScaleBox の中では上ぞろえにして、残り時間の数字と同じ高さに出るようにした。
  - `Img_SewageWarning`：アンカー (0.5, 0.5)・Alignment (0.5, 0.5)・位置 (0, 0)、711×308、`T_Pipe_SewageWarning`。最初の不透明度は 0。
  - 古い `Txt_Dirt`（「よごれ N こ」）と `Txt_WaveWarn`（「なみがくるぞ！」）は Collapsed にした。Tick の中の古い処理は残したが、画面には出ない。
- Tick の最後（`Txt_WaveWarn` の不透明度を設定した後）に次を足した。
  - `WavePhase == 1` になった瞬間と、1 でなくなった瞬間（`UpdateWave` が 2＝波が動き出す、にしたとき）のゲーム時間を、`WarnShowT` と `WarnHideT` に記録する。どちらも既定値は −100。
  - 前のフレームの状態は `bWarnPrev` に持つ。
  - 出ている間の大きさ：0〜0.2 秒で 0 → 1.1、0.2〜0.3 秒で 1.1 → 1.0（MapRangeClamped）。不透明度は 1。
  - 消すとき：大きさは 1 のまま、0.3 秒で不透明度 1 → 0。
  - 残りのよごれの数（`RemainingDirtCount`）を数字だけで `Txt_DirtRemain` に入れる。
- 確認
  - 人間4人の下水道管で、開始直後の「のこり 117 こ」（3けた）：`24_pipe_dirt_remain_117_4p.png`。3けたでも白い枠に収まり、縮めずに出ている。
  - `WavePhase` を 1 にして強制表示した「下水がくるぞ！」：`24_pipe_sewage_warning_4p.png`
  - 消える動き：`WavePhase` を 0 に戻したあと、画像の不透明度が 1.0 → 0.0 になったことを、ウィジェットの値を読んで確かめた。
  - 出るときの弾む動き（0 → 1.1 → 1.0）は確かめられなかった。2回目に `WavePhase` を 1 にしたとき、同じフレームで `UpdateWave` が 2 に進めてしまい、ウィジェットが 1 を見なかったため。

### 【23】Niagara で波のエフェクトを作れるかの調査（調べただけ。作っていない）
- **(a) プラグイン**
  - `.uproject` には書かれていないが、エンジンの既定で有効。Water プラグインも Niagara を使っている。
  - エディタで有効なもの：`Niagara`、`NiagaraSimCaching`、`NiagaraInsights`、`NiagaraPreviewContent`、`ChaosNiagara`。
- **(b) プロジェクトの中の Niagara システム**（`/Game` に 15 個。盤面側 `/Game/Doboroku/` には1つも無い）
  - 水に使えそうなもの
    - `/Game/_SplineVFX/NS/NS_Spline_WaterSplash`（水しぶき）
      - スプラインに沿って出すパック用のもので、`BP_SplineVFX_WaterSplash` のタイムラインが `Progress` を 0 → 1 にして初めて出る（CLAUDE.md の既知の注意）。
  - 煙・土ぼこり（濁流の飛沫の代わりに使える可能性はある）
    - `/Game/Downwash_Dust_FX/Niagara/NS_Downwash_Dust`、`NS_Ground_Dust`、`NS_Thruster_SmokeTrail`
  - そのほか（水には向かない）
    - `NS_Spline_ElectricLightning`・`EnergyLoop`・`Fire`・`Frost`・`Holy`・`Magic`・`MiasmaBoil`・`ParticleFollow`・`Wind`
    - `/Game/BluBlu/FreeLowpolyPack/FX/NS_Fire`・`NS_Firefly`
  - 雨に使えるものは無い（盤面の豪雨も、Niagara ではなくメッシュとマテリアルで作っている）。
  - エンジン・Water プラグインのテンプレート
    - システム：`/Niagara/DefaultAssets/Templates/Systems/` の FountainLightweight・DirectionalBurst(Lightweight)・RadialBurst・SimpleExplosion・MinimalLightweight など、`/Water/Effects/Niagara/Shoreline/NiagaraShore_System`（岸の波しぶき）
    - エミッター：`/Niagara/DefaultAssets/Templates/Emitters/` の Fountain・DirectionalBurst・OmnidirectionalBurst・SimpleSpriteBurst・UpwardMeshBurst・BlowingParticles など 42 個、`/Water/Effects/Niagara/Shoreline/NiagaraShore`
- **(c) 今の道具でできること**（関数があるかを調べただけ。実際には試していない）

  | すること | できるか | 手段 |
  |---|---|---|
  | テンプレートから新しいシステムを作る | できない | `NiagaraSystemFactoryNew` を Python から使えるが、テンプレートやエミッターを指定する設定が出ていない（空のシステムしか作れない）。VibeUE の `NiagaraService` の説明では、システム作成・エミッター追加・コンパイルは Epic の `NiagaraToolsets.NiagaraToolset_System` の役目だが、この環境には登録されていない（`vibeue.list_toolset_names()` に無い）。 |
  | 値（出す数・速さ・色・大きさ・寿命）を変える | 条件つきでできる | `NiagaraService.list_rapid_iteration_params` / `set_rapid_iteration_param(_by_stage)`：モジュールの入力が定数（rapid iteration parameter）になっているものだけ。`NiagaraEmitterService.set_color_tint` / `shift_color_hue` / `set_color_curve_keys`：色。システムの User パラメータなら、実行中に `NiagaraComponent.set_variable_float` / `linear_color` / `vec3` などで変えられる。Lightweight（stateless）のテンプレートは、以前このやり方で値が一覧に出なかった（CLAUDE.md の既知の注意）。 |
  | システムをコピーしてミニゲームのフォルダに置く | できる | `EditorAssetLibrary.duplicate_asset`（アセットの種類を問わない一般の複製）。盤面側や他のパックのものも、コピー元として見るだけで使える。 |
  | Blueprint から決まった位置・向きに出して動かす | できる | `build_graph` で `NiagaraFunctionLibrary.SpawnSystemAtLocation` / `SpawnSystemAttached` を呼ぶ。または `BlueprintService.add_component` で `NiagaraComponent` を付けて Asset を設定し、`Activate` / `Deactivate`、`SetWorldLocation` / `SetRelativeLocation`、`SetVariable*` を呼ぶ。 |

  - `NiagaraScratchPadService` は、既存のシステムの中にある自作モジュールのグラフ（Custom HLSL など）を編集するためのもので、システムを作ったり、エミッターを足したりはできない。
- **(d) 今の「水の盛り上がり」（`BP_PipeWave`：`Hump` と `Trail` の2枚のメッシュ ＋ `M_PipeWave`。`WavePhase` と `WaveTimer` で位置を動かし、表示を切り替える）を作り変える案**
  - **案1：人が手でシステムを1つ作り、あとを自動にする（おすすめ）**
    - 人が作るもの：`/Game/MiniGames/PipeCleaner/FX/NS_PipeWaveSplash`
      - Niagara エディタで Fountain と DirectionalBurst のエミッター（ステートフル）から作る。目安 10〜20 分。
      - 波の前に沿って横長の箱からしぶきを上と前へ飛ばす。泡のスプライトを少し残す。
      - 幅・出す数・色は User パラメータ（例 `User.Width`、`User.SpawnRate`、`User.Color`）として外に出しておく。
      - 見た目の判断（大きさ・明るさ・この場所の露出）も人がする。
    - 自動でできること
      - `BP_PipeWave` に `NiagaraComponent` を付け、アセットを設定し、`Hump` の前側に置く。
      - `WavePhase == 2` の間だけ Activate し、それ以外は Deactivate する。
      - 管の幅に合わせて `SetVariableFloat(User.Width)` を設定する。
      - rapid iteration parameter と User パラメータを、Python から調整する。
      - `Hump`（盛り上がり）は残すか、薄くして重ねる。
    - コピー元は、エンジンの `/Niagara/DefaultAssets/Templates/Emitters/Fountain`・`DirectionalBurst`。見た目の参考に `/Water/Effects/Niagara/Shoreline/NiagaraShore_System`。
  - **案2：今あるシステムをコピーして使う（人の作業が少ない代わりに、見た目の保証が弱い）**
    - 自動でできること
      - `NS_Spline_WaterSplash`（水しぶき）または `NiagaraShore_System` を `duplicate_asset` でミニゲームのフォルダへコピーする。
      - `BP_PipeWave` に `NiagaraComponent` で付けて、位置・オン／オフを制御する。
      - 定数と色を `NiagaraService` / `NiagaraEmitterService` で変える。
    - 人が手ですること
      - `NS_Spline_WaterSplash` はスプラインと `Progress` を前提にしているので、スプライン無しで出るように Niagara エディタでエミッターの設定を直す必要がありそう。
      - `NiagaraShore_System` は岸の形に合わせる作りなので、横長の波の前に合うかは見てみないと分からない。
      - どちらも、このプロジェクトでは粒が暗く小さく見えやすい（CLAUDE.md の既知の注意：露出・粒の大きさ・初回のコンパイル待ち）。そのため、明るさと大きさの調整は人が画面を見て行う必要がある。

### 変えたアセット
- 取り込み：`/Game/UI/Minigame/T_Pipe_DirtRemain`、`/Game/UI/Minigame/T_Pipe_SewageWarning`
- `/Game/MiniGames/PipeCleaner/UI/WBP_PipeCleanerCommonHUD`
  - 部品：`Img_DirtRemain`、`SB_DirtRemain`、`Txt_DirtRemain`、`Img_SewageWarning`
  - 変数：`bWarnPrev`、`WarnShowT`、`WarnHideT`
  - Tick に処理を追加。`Txt_Dirt` と `Txt_WaveWarn` は Collapsed

### 未確認
1. 「下水がくるぞ！」が出るときの弾む動き（0 → 1.1 → 1.0、0.3 秒）。消える動きは値で確かめた。
2. 実際のゲームの流れで、波の3秒前に出て、波が動き出す瞬間に消えること（今回は `WavePhase` を手で書き換えた）。
3. 「のこり N こ」が、よごれを取ったときに減ること、波で置き直す間に数が変わらないこと（走らせていない）。
4. 人間1〜3人のときの「のこり N こ」と「下水がくるぞ！」の位置（撮ったのは人間4人だけ）。
5. 【23】(c) で「できる」とした手段は、関数があることを確かめただけで、実際には試していない。

## 0.89 直近の作業（2026-09-27 夜）: 依頼【20】ほかのプレイヤーが選んだ重機も選べるようにする

確認はコンパイル（`BP_GS_Race`・`WBP_Draft` とも `BS_UP_TO_DATE`）と、スクリーンショット1枚だけ。画像は `Saved/MinigameUI_Screens/0927_b4/`。盤面側（/Game/Doboroku/）と C++ は変えていない。**§0.86 の【1】(b)（取られた重機を選べない・暗くする）と §0.87 の【13】（名前プレートを揺らす）は取り消した。**

### (a) 選び方（`BP_GS_Race`）
- `ConfirmPick` から「その重機がまだ取られていないか」の分岐（`TakenByPlayer[CursorIndex] == -1`）と、その else 側の `Set RejectMachine`・`Set RejectTime` を削除した。
  - 今の流れは「ドラフト中か → 自分の番か → `ApplyPick`」だけ。
  - 変数 `RejectMachine`・`RejectTime` も削除した（ほかに参照は無い）。
- `ApplyPick` は元のまま。`PickOfPlayer[プレイヤー] = 重機` と `TakenByPlayer[重機] = プレイヤー` を書く。
  - 同じ重機を何人かが選ぶと、`TakenByPlayer` には最後に選んだ人が入る。
  - 「−1＝空いている」という意味は保たれるので、CPU と時間切れの自動選択（`BestFreeMachine`）は元のまま、空いている重機から選ぶ。
- レースで重機を出す処理（`BP_GM_RaceTest.SpawnVehicleForPlayer`）は `PickOfPlayer` を読んでいるので、同じ重機が何台あっても変更は要らない。

### (b) 見た目（`WBP_Draft.UpdateMachine`）
- 名前プレートを暗くする処理（`Select Color` → `Set Color and Opacity`）を削除した。
- 名前プレートを揺らす処理（`Set Render Translation` と、その計算のノード14個）を削除した。

### (c) 「取った人」の札を全員分出す
- 1台につき4枚：`Img_DraftTaken<i>`（元の1枚）と、新しく追加した `Img_DraftTaken<i>_1`〜`_3`。作成・配置は `Tools/UI/draft_ui.py` の `taken_slots(w, h)`。
- 並べ方
  - 2列×2段。選んだ順に、上段の左 → 上段の右 → 下段の左 → 下段の右。
  - 列の間 8px、段の間 4px。2列の横の中心は重機の中心（258 / 752 / 1202 / 1667）。上段の上端は y=416。
- **札の大きさを 146×56 から 91×35 に小さくした**（同じ縦横比。下段の下端は y=490）。
  - 146×56 のままだと下段の下端が y=532 になる。重機の上端は、ダンプトラックの荷台が約 y=494、ロードローラーの運転席の屋根が約 y=495 なので、約40px 重なった（ホイールローダーとブルドーザーは約 y=532 で、ほぼ接する）。
  - 重機の上端は、レースのカメラの画面に y=470〜520 の線を引いて読んだ。そこから 4px あけて y=490 以内に収まる最大の大きさにした。
  - 146×56 のときの画像：`20_draft_4p_size146x56_overlap.png`。右上に数字などが写っているのは、テストのためにドラフトを途中から始め直した影響。
- `UpdateMachine` の処理
  - 引数に `Taken1`〜`Taken3`（Image）を追加し、4つの呼び出し（EventGraph）にそれぞれの画像をつないだ。
  - 最初に4枚とも不透明度 0 にし、`TakenSlotCount`（新しいメンバ変数）を 0 にする。
  - `GS.PickOrder` を ForEach で回す。そのプレイヤーの `PickOfPlayer` がこの重機なら、`TakenSlotCount` 番目の札に `NameTextures[プレイヤー]` を貼って不透明度 1 にし、`TakenSlotCount` を 1 増やす。
  - 何番目の札かは、Branch を3段つないで選ぶ（0 / 1 / 2 / それ以外）。
  - `PickOrder` はピックの順番なので、札も選んだ順に並ぶ。
- 確認画像：`20_draft_4p_same_machine.png`
  - 人間4人。3人は `ConfirmPick` で、すでに取られたダンプトラックを選んだ。4人目は `PickOfPlayer` を直接書いた（4人目の決定でドラフトが終わり、画面が閉じるため）。
  - ピック順 1P → 4P → 2P → 3P のとおりに並んだ。
  - 名前プレートは暗くなっていない。
  - 下段と荷台のあいだにすき間がある。

### 変えたアセット
- `/Game/Blueprints/BP_GS_Race`（`ConfirmPick`、変数 `RejectMachine`・`RejectTime` を削除）
- `/Game/UI/WBP_Draft`（`UpdateMachine`、`Img_DraftTaken<i>_1`〜`_3` を追加、`Img_DraftTaken<i>` の位置と大きさ、変数 `TakenSlotCount`）
- `Tools/UI/draft_ui.py`（`taken_slots` を追加）

### 未確認
1. 実際のキーボード・パッドの決定ボタンで、取られた重機を選んで確定する流れ（今回は `ConfirmPick` を直接呼んだ）。
2. 同じ重機を何人かが選んだまま始まったレースで、その重機が人数分出て、正しく走ること。
3. 人間の決定と CPU・時間切れの自動選択が混ざったときの札の並び。
4. 旧テキスト表示用の関数 `WBP_Draft.RefreshSlot` は、まだ `TakenByPlayer` を読んでいる。表示（`MainBox`）は Collapsed なので見た目には出ないが、中身は確かめていない。
5. 16:9 以外の画面の比率での、札と重機の位置関係。

## 0.88 直近の作業（2026-09-27 夕方）: 依頼【15】〜【17】（S字の天井・雪の障害物・テスト素材の削除）

確認は、変えた Blueprint のコンパイル（`BS_UP_TO_DATE`）と、下のスクリーンショットだけ。画像は `Saved/MinigameUI_Screens/0927_b3/`。盤面側（/Game/Doboroku/）と C++ は変えていない。

### 【15】S字の天井を灰色にした
- **§0.87 の「S字の天井は直線と同じ見た目で、空が映り込んでいるだけ」という結論は誤りだった。** エディタのビューポートでは直線もS字も同じ暗い紺色に見えたので、そう判断した。PIE では見え方が違った。
- 修正前の見え方（人間1人、スタート直後のレースのカメラ。重機を各コースのスタート位置 (200, 中心−900) に移して撮った）
  - 砂利：天井がほぼ黒い（`15_before_gravel.png`）
  - 泥：天井がほぼ黒い（`15_before_mud.png`）
  - 雪：天井は灰色（`15_before_snow.png`）
- 原因は2つ。
  1. **マテリアルが使われていなかった。** S字の天井は、`BP_RaceCourse` が Nanite のメッシュ `SM_RaceArch_1000` を並べたスプラインメッシュで、`MI_Wall` を使っていた。その親 `/Engine/BasicShapes/BasicShapeMaterial` は「スプラインメッシュで使用」が無効なので、エンジンの既定のマテリアル（暗い市松模様）で描かれていた。
     - PIE で、つやを消した MI（Roughness 1.0）や自発光を強めたものに差し替えても、見た目がまったく変わらなかったことで分かった。
     - 同じ `MI_Wall` でも、壁（Nanite ではない `Cube` のスプラインメッシュ）は正しく描かれていた。
  2. **マテリアルを直しても暗い。** 直線の天井（静的メッシュ `Arch_*`）には明るい床からの照り返しが当たっているが、S字の天井には当たらない。
- したこと
  - `/Game/Materials/M_RaceCeilingMatte`（新規）
    - Base Color = `Color`、Specular 0、Roughness 1、Emissive = `Color × EmissiveBoost`
    - 「スプラインメッシュで使用」と「Nanite で使用」を有効にした
  - `/Game/Materials/MI_Wall_SCeiling`（新規、上の子）：`Color` (0.33, 0.33, 0.31)＝`MI_Wall` と同じ色、`EmissiveBoost` 0.25
    - 0.25 は、PIE で 0 / 0.25 / 0.4 / 1 / 3 を比べて決めた。天井の4点の明るさ（sRGB）は 166 / 156 / 153 / 184 で、雪の天井の 160 / 142 / 149 / 183 とほぼ同じ。
  - `BP_RaceCourse` の UserConstructionScript で、天井の `BuildAlong`（ノード `E4004379…`、Scale 1,1、CenterLine）の Material を `MI_Wall_SCeiling` にした。
    - このブループリントのメッシュは泥と砂利のコースだけが作るので、変わるのはこの2コースの天井（各50個）だけ。
    - 直線のコースの天井（`Arch_*` と両端のふた）と、S字の両端のふた（`ArchStartCap/EndCap_Mud/Gravel`）は `MI_Wall` のまま。
- 修正後（同じ位置から）：`15_after_gravel.png`、`15_after_mud.png`。どちらも灰色になった。

### 【16】雪の障害物を 2.0 倍にした
- `Tools/Race/obstacle_scale_snow_v3.py` で計算し、`Saved/race_course/obstacle_scale_snow_v3.json` に書き出した。それを `Lvl_RaceTest` に反映して保存した。
- 計算のしかた
  - 大きさは元の大きさ（`obstacles_0927.json`）の k 倍。横方向にだけ動かし、道に沿った位置・向き・各列の左右の順番は変えない。
  - 壁とのすき間が 804 未満になるものは、壁につける。
  - 隣どうしのすき間が 804 未満なら、両方を半分ずつ外へ動かす（壁につけたものは動かさず、相手が全部動く）。余裕として 806 にした。
- **倍率は 2.0**（アスファルトと同じ。以前は 1.12）。
- 動かした量（横方向。障害物と、その AvoidHint は同じだけ動かした）

  | 障害物 | 道に沿った位置 x | 中心からの横位置（前→後） | 移動量 | AvoidHint |
  |---|---|---|---|---|
  | `Obstacle_Snow_00` | 3000 | −600 → −733.5 | −133.5 | `AvoidHint_Snow_1` |
  | `Obstacle_Snow_01` | 3000 | +600 → +733.5 | +133.5 | `AvoidHint_Snow_2` |
  | `Obstacle_Snow_02` | 5200 | −600 | 0 | `AvoidHint_Snow_3`（動かしていない） |
  | `Obstacle_Snow_03` | 5800 | +2184.5 → +2015.2（右の壁につけたまま） | −169.3 | `AvoidHint_Snow_7` |
  | `Obstacle_Snow_04` | 7400 | +600 | 0 | `AvoidHint_Snow_4`（動かしていない） |
  | `Obstacle_Snow_05` | 7800 | −2177.5 → −2002.6（左の壁につけたまま） | +174.8 | `AvoidHint_Snow_8` |
  | `Obstacle_Snow_06` | 9600 | −600 → −753.6 | −153.6 | `AvoidHint_Snow_5` |
  | `Obstacle_Snow_07` | 9600 | +600 → +753.6 | +153.6 | `AvoidHint_Snow_6` |

  - 壁につけた2つが壁から離れる向きに動いているのは、大きくなった分だけ中心を内側へ寄せて、壁についたままにするため。
- 列ごとのすき間（左の壁から順）
  - [1388.0, 806.0, 1283.9]、[1475.0, 1905.4, 0]、[0, 1796.5, 1391.2]、[1261.2, 806.0, 1330.5]
  - レベルに置いたあとの当たり判定の箱から計算し直した値。
  - 2.0 倍では x 5200 と 5800、x 7400 と 7800 がそれぞれ同じ列になるので、列は4つ。
- 動く雪だるま（`BP_MovingObstacle_Snowman`）は、前回と同じく大きさも位置も変えていない。

### 【17】片付け
- `/Game/Materials/Test/MI_Wall_TwoSidedTest` を削除した。
  - 削除の前に、アセットレジストリで参照しているパッケージが無いことを確かめた。
  - 以前、泥の天井に一時的に貼っていたが、マップを読み直したときと `BP_RaceCourse` を再コンパイルしたときに天井が作り直されたので、残っていなかった。
- 空になった `/Game/Materials/Test` フォルダは残した。

### 変えたアセット
- 新規：`/Game/Materials/M_RaceCeilingMatte`、`/Game/Materials/MI_Wall_SCeiling`
- `/Game/Blueprints/BP_RaceCourse`（天井の Material ピン）
- `/Game/Maps/Lvl_RaceTest`（`Obstacle_Snow_00`〜`07` の大きさと位置、`AvoidHint_Snow_1/2/5/6/7/8` の位置）
- 削除：`/Game/Materials/Test/MI_Wall_TwoSidedTest`
- `Tools/Race/obstacle_scale_snow_v3.py`（新規）

### 【18】S字のコースの壁と床のマテリアル（追加の依頼）
- `BP_RaceCourse` が作るメッシュは4種類。天井以外の3種類も、元のマテリアルがスプラインメッシュ用に設定されていなかった。

  | 部品 | メッシュ | 元の MI | 元の親マテリアル | スプラインメッシュで使用 |
  |---|---|---|---|---|
  | 床 | `Cube` | `MI_Mud` / `MI_Gravel`（コースの `RoadMaterial`） | `/Game/Materials/M_Surface` | 無効 |
  | 左右の壁 | `Cube` | `MI_Wall` | `/Engine/BasicShapes/BasicShapeMaterial` | 無効 |
  | 天井 | `SM_RaceArch_1000` | `MI_Wall_SCeiling`（【15】で作ったもの） | `M_RaceCeilingMatte` | 有効 |

  - つなぎ目用のメッシュは無かった。
  - 床と壁は Nanite ではない `Cube` なので、PIE では描かれていた（直す前の画像で色が出ている）。ただし、スプラインメッシュ用の設定が無いマテリアルは、描かれる保証がない。そのため、天井と同じやり方で直した。
- したこと（元のマテリアルとエンジン標準のマテリアルは変えていない）
  - 複製して「スプラインメッシュで使用」を有効にした：`/Game/Materials/M_BasicShape_Spline`（エンジン標準の `BasicShapeMaterial` の複製）、`/Game/Materials/M_Surface_Spline`（`M_Surface` の複製）
  - 複製して親だけ付け替えた：`MI_Wall_Spline`（親 `M_BasicShape_Spline`）、`MI_Mud_Spline`・`MI_Gravel_Spline`（親 `M_Surface_Spline`）
    - パラメータ（色・Roughness・ノイズ）は元の MI と同じ値。読み戻して確かめた。
  - `BP_RaceCourse`：壁の `BuildAlong` 2つ（ノード `CE04CCFE…`・`F3D41DC0…`）の Material を `MI_Wall_Spline` にした。コンパイルは `BS_UP_TO_DATE`。
  - `Lvl_RaceTest`：`RaceCourse_Mud.RoadMaterial` を `MI_Mud_Spline`、`RaceCourse_Gravel.RoadMaterial` を `MI_Gravel_Spline` にした。レベルは保存済み。
- 確認
  - 作り直された部品のマテリアル：泥・砂利とも、床50個 = `MI_*_Spline`、壁100個 = `MI_Wall_Spline`、天井50個 = `MI_Wall_SCeiling`。
  - スプラインの点の数（各51）は変わっていない。
  - 見た目は、直す前と後で同じ色。
    - 直す前：`18_before_gravel.png`、`18_before_mud.png`
    - 直した後：`18_after_gravel.png`、`18_after_mud.png`
- 直線のコース（アスファルト・雪）は `BP_RaceCourse` がメッシュを作らないので、影響しない。

### 【19】動く雪だるまと雪の障害物（寸法での確認）
- `BP_MovingObstacle_Snowman` の動き方
  - 置いた位置の Y（`CenterY`）を中心に、`CurrentOffset` を ±`OscillationRange` のあいだで往復させ、Y だけを動かす。
  - 速さは `MoveSpeed` 200。
  - `OscillationRange` は既定値の 1200 で、2体とも同じ。
- 当たり判定は `CollisionBox` で、半分の大きさが x 101・y 61（道に沿って ±101、横に ±61）。
- 寸法での計算

  | 雪だるま | 置いた位置 | 道に沿った範囲 x | 横に動く範囲（中心から） |
  |---|---|---|---|
  | `Snowman_00` | (4300, 7000) | 4199〜4401 | −1261〜+1261 |
  | `Snowman_01` | (8600, 7000) | 8499〜8701 | −1261〜+1261 |

  - 2.0 倍にした障害物の列は、道に沿って x 2691〜3395・4851〜6197・6991〜8205・9231〜9968 にある。
  - 雪だるまと、道に沿って重なる列は無い。いちばん近い列とのすき間は、`Snowman_00` が 450（x 4851 の列まで）、`Snowman_01` が 294（x 8205 の列まで）と 530（x 9231 の列まで）。
  - 横にどこまで動いても、障害物の当たり判定とは重ならない。壁（±2400）にも届かない。
  - **`OscillationRange` は変えていない。**
- 雪のコースのスクリーンショット（人間1人、スタート直後のレースのカメラ）：`19_snow.png`

### 未確認
1. S字の天井の、スタート直後以外の場所（S字の曲がりの途中・ゴール付近）と、人間2〜4人の分割画面での見え方。
   - 【18】の床・壁も、スタート直後以外の場所の見え方は確かめていない。
2. パッケージしたゲームでの、S字のコースの床・壁・天井の見え方。
3. 雪の障害物を大きくして動かしたあとの、CPU の走り方と当たり判定（走らせていない）。
4. 雪だるまと障害物の間の、道に沿ったすき間（294〜530）を重機が通るときの動き（走らせていない）。重なりは寸法で確かめた（【19】）。
5. 雪だるまが見える向き・位置での見た目（`19_snow.png` では奥の障害物に隠れて一部しか写っていない）。

## 0.87 直近の作業（2026-09-27 午後）: 追加の依頼【11】〜【13】（名前と順位の画像・朝の確認への回答・取られた重機の名札を揺らす）

確認はコンパイル（すべて `BS_UP_TO_DATE`）と、変えた画面ごとのスクリーンショット1枚だけ。画像は `Saved/MinigameUI_Screens/0927_b2/`。盤面側（/Game/Doboroku/）と C++ は変えていない。

### 【11】仕様書 06（名前と順位の画像）
- 取り込み：`2_Import/Import_MinigameUITextures_v2.py` だけを実行した（古い `Import_MinigameUITextures.py` は実行していない）。`/Game/UI/Minigame/` に9枚。
  - `T_Result_Name_1P`〜`4P`（468×180）
  - `T_Result_Name_CPU`（296×112）
  - `T_Race_GoalRank_1`〜`4`（616×360）
  - 大きさは取り込み後に読み戻して確認した。
- **1. 結果画面のプレイヤー名と CPU マーク**（`WBP_RaceResult`・`WBP_PipeCleanerResult`）
  - 元の名前の表示 `Ov_Player0`〜`3` は Collapsed にした。
  - 各行に `Img_Name0`〜`3`（x 600〜834、行の中心 ±45）と `Img_CPU0`〜`3`（x 846〜994、行の中心 ±28、最初は不透明度 0）を置いた。
  - 行の中心の Y
    - レース：366 / 538 / 713 / 892
    - 下水道管：344.0 / 505.6 / 670.1 / 838.3（背景を縦 0.94 倍にした分を合わせた値）
  - 関数 `UpdateNameRow(Row, NameImg, CpuImg)` を Tick の最初で4回呼ぶ。
    - その行の順位のプレイヤー p を `FinalRanks` から探し、`NameTextures[p]` を貼る。
    - p が人間の人数以上なら CPU マークを出す。
    - 人間の人数は、レースは `NumHumanPlayers`、下水道管は `HumanPlayerCount`。
    - `FinalRanks` の数え方は、レースは 0 始まり、下水道管は 1 始まり。
  - 画像：`11-1_race_result_names_1p.png`、`11-1_pipe_result_names_1p.png`（どちらも人間1人）
- **2. ゴールしたときの順位**（`WBP_GoalCelebration`）
  - `Text_Rank` は Collapsed にした。
  - `SB_Rank`（ScaleBox、ScaleToFit・Both）と、その子の `Img_Rank`（308×180）を置いた。
  - `ShowGoalCelebration` の最初で `RankTextures[Clamp(Rank-1, 0, 3)]` を貼る（変数 `RankTextures` = `T_Race_GoalRank_1`〜`4`）。
  - **範囲を変えた：アンカーの最大 Y を 0.42 → 0.38 にした。** 最小 (0.35, 0.25)、最大 (0.65, 0.38)。
    - ゴールの表示（`Image_Logo`）の「GOAL!」の文字の上端が、区画の高さの約 0.395 にあった（4人の分割画面で実測）。
    - そこから 8px 上（区画の高さ 540px で約 0.015）なので 0.38。
    - 表示の後ろの放射状の光は、区画の約 0.20 から描かれるので、指定の範囲全体と重なる。そのため、光ではなく「GOAL!」の文字の上端を基準にした。
    - 最初はテクスチャの不透明な部分の上端から計算して 0.355 にしたが、画面では小さすぎたので、画面での実測に合わせて直した。
  - 出し方・消し方のアニメーションは、`Text_Rank` 単独ではなくウィジェット全体（`RootCanvas`）にかかっていた。そのため `SB_Rank` も同じように出て消え、付け替えは必要なかった。
  - 結果画面が出ている間の隠す処理（前回の【8】）は、ウィジェットごと Collapsed にするので、`SB_Rank` にも効く。
  - 画像：`11-2_goal_rank_4p.png`（人間4人）
    - 撮影のため、ゴールしていない状態で `ShowGoalCelebration` を直接呼び、表示を強制した。
- **3. 重機選択画面の「取った人」**（`WBP_Draft`）
  - `Txt_DraftTaken0`〜`3` は Collapsed にした。
  - `Img_DraftTaken0`〜`3`（146×56、上端 y416、各重機の中心 X 258 / 752 / 1202 / 1667 に中央揃え）を置いた。
  - `UpdateMachine` の最後で、次の2つを行う。
    - `NameTextures[max(取った人, 0)]` を貼る。
    - 取った人がいれば不透明度 1、いなければ 0 にする。
  - 画像：`11-3_draft_taken_4p.png`（人間4人。4P・1P・3P が取った状態）

### 【12】朝に確認への回答
- (17)（泥のロードローラーを「ふつう」）と (19)（結果画面の縦 0.94 倍）は、前回の変更のまま。
- **(18) 直線コースの障害物**（`Tools/Race/obstacle_scale_v2.py` → `Saved/race_course/obstacle_scale_v2.json`、`Lvl_RaceTest` に反映して保存）
  - 決め方
    - 元の大きさ（`obstacles_0927.json`）で壁とのすき間が 804 未満のものを、壁につけた（すき間 0）。
    - そのうえで、どの列でも、すき間が 0 か 804 以上になる最大の倍率 k（2 まで）を求めた。列は、道に沿って重なる障害物をひとまとめにしたもの。
    - 当たり判定の箱の相対位置も計算に入れた。
    - 大きさは、元の大きさ × k で設定した。
  - アスファルト：**k = 1.76 → 2.0**
    - `Crack_5800_900` を +428.8 動かした（中心からの横位置 2228.8）。対応する `AvoidHint_Asphalt_5800_900` も 2228.8 に合わせた。
    - `Crack_7800_-900` を −428.8 動かした（−2228.8）。`AvoidHint_Asphalt_7800_-900` も合わせた。
  - 雪：**k = 1.12（変わらず）**
    - x 3000 と x 9600 の列の障害物どうしのすき間（829.8・807.4）で、これ以上大きくできない。
    - `Obstacle_Snow_03` を +384.5 動かした（2184.5）。`AvoidHint_Snow_7` も合わせた。
    - `Obstacle_Snow_05` を −377.5 動かした（−2177.5）。`AvoidHint_Snow_8` も合わせた。
  - 列ごとのすき間（左の壁から順）
    - アスファルト：[1628.8, 857.6, 1628.8]、[1628.8, 2828.8]、[4457.6, 0]、[0, 2486.4, 1628.8]、[1628.8, 857.6, 1628.8]
    - 雪：[1644.1, 829.8, 1585.7]、[1618, 2818]、[4369, 0]、[0, 2326, 1571.1]、[1584.3, 807.4, 1623.1]
- **(20) S字の天井**
  - **前回の報告（「内側の面が描かれず、空が見えている」）は誤りだった。** S字の天井は描かれていて、直線コースの天井と同じ見た目になっている。直す必要は無かったので、変更していない。
  - 確かめ方：エディタで、同じ位置・同じ向きから、天井のスプラインメッシュを表示したときと隠したときを比べた。
    - 表示：暗い紺色に、雲の形のぼやけた模様（`12-20_ceiling_S_mud_inside.png`）
    - 隠す：明るい空と白い雲（`12-20_ceiling_S_mud_hidden.png`）
  - 直線コースの天井 `Arch_Asphalt` も中から見ると同じ暗い紺色と雲の模様だった（`12-20_ceiling_straight.png`、砂利の S字は `12-20_ceiling_S_gravel.png`）。
    - `MI_Wall` の内側に空が映り込んでいるため、空のように見えていた。前回はこれを空そのものと見誤った。
    - PIE のデバッグカメラでも、天井の面（法線は下向き＝内向き）に当たることを確認した。
  - 直線コースとの違い（見た目には影響していない）

    | | 直線コース | S字 |
    |---|---|---|
    | 作り | StaticMeshComponent 1個（Static、X スケール 15.1） | `BP_RaceCourse` の SplineMeshComponent 50個（Movable） |
    | 共通 | メッシュ `SM_RaceArch_1000`（Nanite 有効）、マテリアル `MI_Wall`（片面）、影を落とさない | 同左 |

  - Nanite を使わない経路（`r.Nanite.AllowSplineMeshes 0`）で黒くなる件
    - 今回エディタで切り替えたところ、黒い表示は出なかった（リアルタイム描画でないビューポートなので、確かではない）。
    - 原因は確かめられていない。考えられるのは、スプラインメッシュの変形が距離フィールドに反映されず、Lumen の影が変形前の形で計算されること。
    - 今の設定（Nanite のスプラインメッシュ有効、プロジェクトの既定値）では関係しない。Nanite が使えない環境で問題になった場合の案は2つ。
      - 天井を、曲線に沿って回した静的メッシュの区間で作る。
      - 天井の部品だけ距離フィールドの影響を切る（`affect_distance_field_lighting` を false）。
  - 両面表示を試すために `/Game/Materials/Test/MI_Wall_TwoSidedTest` を作った。どこにも使っていないので、消してよい。
  - 天井を空の映り込みの無い灰色にしたい場合は、`MI_Wall` の反射を弱めることになる。見た目の判断が要るので、変えていない。

### 【13】取られた重機で決定を押したときに名札を揺らす
- `BP_GS_Race` に変数 `RejectMachine`（int、既定 −1）と `RejectTime`（float、既定 −100）を追加した。
- `ConfirmPick` の「その重機がまだ取られていないか」の分岐の else に、次を追加した。
  - `RejectMachine = CursorIndex`
  - `RejectTime = GetRealTimeSeconds`
- `WBP_Draft.UpdateMachine` の最後で、次を行う。
  - 経過時間 e = 今 − `RejectTime` を求める。
  - この重機が `RejectMachine` で、かつ e < 0.3 秒のあいだ、名札（`NameImg`）を横に `sin(e·62.83)·(0.3−e)·26.67` px 動かす（`SetRenderTranslation`）。10Hz で、最初は ±8px、0.3 秒で 0 になる。
  - それ以外のときは 0。
  - 音は鳴らさない。
  - 時間は実時間（GetRealTimeSeconds）なので、時間の遅れや速さの影響を受けない。
- 確認（PIE、人間4人）
  - 取られた重機にカーソルを置き、手番のプレイヤーで `ConfirmPick` を直接呼んだ。
  - `RejectMachine` が入り、選択は変わらなかった。
  - 名札の横位置を毎フレーム記録した結果、+7.3 → −6.0 → +4.7 → … と揺れ、0.30 秒で 0 に戻った。
  - 手番でないプレイヤーの決定では揺れない（最初の分岐で止まる）。

### 変えたアセット
- `/Game/UI/WBP_RaceResult`
- `/Game/MiniGames/PipeCleaner/UI/WBP_PipeCleanerResult`
- `/Game/UI/WBP_GoalCelebration`
- `/Game/UI/WBP_Draft`
- `/Game/Blueprints/BP_GS_Race`
- `/Game/Maps/Lvl_RaceTest`（障害物4個とその AvoidHint、アスファルトの障害物の大きさ）
- テクスチャ9枚（上記）
- テスト用 `/Game/Materials/Test/MI_Wall_TwoSidedTest`（未使用）
- `Tools/Race/obstacle_scale_v2.py`（新規）

### 未確認
1. 名札の揺れを、実際のキーボード・パッドの決定ボタンで押したとき（`ConfirmPick` を直接呼んで確かめた）。
2. ゴール順位の画像が、実際にゴールしたときの流れで出て消えること（`ShowGoalCelebration` を直接呼び、表示を強制して撮った）。人間2〜3人の分割画面での大きさ。
3. 結果画面の名前と CPU マークが、実際のレース・下水道管の終わりから出た画面で正しいこと（ウィジェットを直接出し、順位は手で入れた）。人間2〜3人のときの CPU マーク。
4. 大きくした障害物（アスファルト k=2.0）と壁につけた4個で、CPU の走り方と当たり判定に問題が無いこと（走らせていない）。
5. S字の天井の、レース中のカメラからの見え方（エディタと PIE のデバッグカメラで確認）。Nanite が使えない環境での見え方。

## 0.86 直近の作業（2026-09-27 昼）: 朝の依頼【1】〜【10】（重機選択 UI・分割画面・合計点・下水道管のカウントダウンと共通 HUD・障害物・豆知識・ゴール順位の文字・調査・汚れの配置と波）

確認はコンパイルと、各画面のスクリーンショット1枚だけ（依頼のとおり）。動作は「未確認」の節にまとめた。画像は `Saved/MinigameUI_Screens/`。

### 【1】重機選択画面（`WBP_Draft`）
- 旧表示 `MainBox`（`TxtHeader`・`Txt0`〜`Txt3`）を Collapsed。
- 置いたもの（位置は 1920×1080 の設計値。アンカーは上中央 (0.5, 0) なので、16:9 の3D画面に合わせて左右の黒帯の内側に来る）

| 部品 | 位置・大きさ | 内容 |
|---|---|---|
| `Img_TurnBanner` | x690 y40 540×180 | `T_Draft_Turn_1P`〜`4P`（`PickOrder[CurrentTurn]` で切り替え） |
| `Img_DraftName0`〜`3` | 各重機の中心 X（258 / 752 / 1202 / 1667）に中央揃え、y230、350×80 | `T_Draft_Name_*`（0 ダンプ、1 ホイールローダー、2 ブルドーザー、3 ロードローラー） |
| `Img_DraftAff0`〜`3` | プレートの下 8px、横中央、119×100 | 相性のバッジ（`T_Race_Affinity_Good/Normal/Bad`） |
| `Txt_DraftTaken0`〜`3` | バッジの下 4px（y422）、中心 ±80、高さ 44、30pt、縁取り3 | 取った人「1P」〜「4P」をプレイヤーの色で（取られていなければ空） |
| `Img_DraftCursor` | 選択中のプレートの左 8px、64×64 | `T_Draft_Cursor`。振れ幅 ±6.5px（計13px）、周期1秒で左右に揺れる |
| `Img_DraftTime` / `Txt_DraftTime` | x1250 y70 339×120 / x1413 y100 76×55 | `T_HUD_TimeRemain` と残り秒 |

- 表示の更新：新しい関数 `UpdateMachine(Index, NameImg, AffImg, TakenTxt)`（1台分）と `UpdateTopUI`（帯・カーソル・時間・【3】の合計点）を、既存の Tick の `RefreshSlot`×4 の後に呼ぶ。取られた重機のプレートは色を 0.25 倍に暗くする。
- **◎○△ と相性の対応**：`RefreshSlot` の固定の表（路面ごとの4文字）で、◎ = いちばん速い（Good）、○ = ふつう（Normal）、△ = いちばん遅い（Bad）。
- **相性はどのコースに対するものか**：`BP_GS_Race.FieldSurface`＝これから走るレースのコース（`StartDraft` で次のレースのコースが入る）。
- **表と実際の速さの食い違い（1か所）**：泥のロードローラーは表では △ だが、`SpeedMul` は 0.78 で、いちばん遅いのはダンプトラック（0.72）。レース中の HUD の相性バッジ（`SpeedMul` の最速・最遅で決まる）と食い違うので、**バッジはレースの HUD と同じ決め方にした**（新しい変数 `AffinityCodes`、`Tools/UI/draft_ui.py` の `codes()` が `SpeedMul` から作る）。泥のロードローラーは「ふつう」と出る。
- **取られた重機は選べなくする**：「決定しても確定しない」方式にした。`BP_GS_Race.ConfirmPick` の最後の分岐と `ApplyPick` の間に `Branch(TakenByPlayer[CursorIndex] == -1)` を入れた。
  - 理由：今の選び方は、カーソルを %4 で回すだけ（`MoveCursor`）なので、飛ばす処理を入れるとループが要る。決定のときに1か所で確かめる方が変更が小さく、時間切れの自動選択と CPU は、もともと空きだけを選ぶ `BestFreeMachine` を使っている（CPU は変更不要だった）。
- 画像：`draft_h4_images.png`（人間4人。3P・4P が取った重機は暗くなり、下に「3P」「4P」）

### 【2】分割画面
- `BP_GS_Race.StartDraft` の先頭で `SetForceDisableSplitscreen(true)`、`EndDraft` の先頭で `false`。`EndDraft` は最後の人が選んだ直後（`ApplyPick` の中、レースが始まる前）に呼ばれる。
- ゲームパッドの入力はプレイヤーごとの `BP_RacePC`（Enhanced Input）が受けるので、分割をやめても変わらない（変更なし）。
- 画像：`draft_h4_images.png`（人間4人でも1画面）

### 【3】レースとレースの間の合計点
- 調べた結果：4台がゴールした（または時間切れ）フレームに `EndRound` → `NextRound` → `StartRound` → `StartDraft` と進み、次のレースの**重機選択画面**になる。ほかの画面は無い。
- 重機選択画面の下に `Pnl_Totals` と `WBP_PlayerPlate`×4（`DraftPlate0`〜`3`、x327 から 324 間隔、y950）。`UpdateTopUI` で `SetPlate(i, Points[i])`。2戦目以降（`Round > 0`）だけ表示（1戦目は透明）。CPU の点数も出る。
- 画像：`draft_h4_totals.png`（`Round` と `Points` を仮に書き換えて撮影）

### 【4】下水道管のカウントダウン
- **前回（§0.83）の報告の訂正**：`CloseIntro` の `bGameActive=true` のノードは実行の線につながっていない孤立ノードで、実際は `bIntroActive=false` → `bCountdownActive=true` → `CountdownRemaining=3` の順。Tick が 0 になったら `bCountdownActive=false`・`bGameActive=true`。**フラグは初めから仕様書 03 のとおりで、変更は不要だった**。ロボットは `bRoundActive = GS.bGameActive` のときだけ動き、残り時間も `bGameActive` の間だけ減る。
- **本当の問題**：カウントダウンのウィジェット `WBP_PipeCleanerCountdown` は、ゲーム開始時（イントロと同時）に作られる。GameMode は「ウィジェットがある かつ `bCountdownActive` が false」の間に `StartFlashTime`（0.8秒）を減らして消していたので、**イントロ中に消えていて、一度も見えていなかった**。
- 直したこと
  - `BP_GM_PipeCleaner`：消す条件に `NOT bIntroActive` を足した。`StartFlashTime` 0.8 → 2.0（レースのスタート表示 1.5秒＋フェード 0.5秒に合わせた）。
  - `WBP_PipeCleanerCountdown`：イントロ中は透明。数字をレースの `WBP_Countdown` と同じ（Roboto 180pt、縁取り12、中央より80上）に。「スタート！」の文字（`Txt_Go`、Collapsed）をレースと同じ画像 `T_Race_Start`（`Img_Start`、480×127）に替えた。長さ（3秒）はもともとレースと同じ。
- **音（`DoborokuAudioDirector`、コードを読んだだけ）**：スタート音は `bIntroActive` が false になった瞬間（イントロを閉じたとき）に鳴る。これは前から同じで、カウントダウンの始まり。つまり「スタート！」の表示より3秒早く鳴る（前もカウントダウンが見えなかっただけで、同じ3秒前だった）。得点音・結果の曲の切り替えのタイミングは変わらない。

### 【5】下水道管の右上の文字
- 新しい `WBP_PipeCleanerCommonHUD`（全員共通、`BP_GM_PipeCleaner` がカウントダウンのウィジェットの直後に作って AddToViewport、ZOrder 5）
  - `Img_Time` x790 y24、`Txt_TimeRemain` x953 y54（仕様書 03）
  - `Txt_Dirt`「よごれ N こ」x790 y152 339×44（時間の札と横の中心をそろえた）
  - イントロ中と結果が出たあとは透明。
- `WBP_PipeCleanerHUD`：`Txt_Time`・`Txt_Dirt`・順位表 `Txt_P1`〜`Txt_P4` を Collapsed。結果画面の順位は今までどおり。
- 画像：`pipe_h4_start_commonhud.png`（人間4人、「スタート！」と共通の残り時間・よごれの数）

### 【6】障害物
- (a) 直線コース。障害物の位置と数はそのまま、アクターの大きさを倍率で変えた。
  - **倍率：アスファルト 1.76、雪 1.12**。
  - いちばん幅の広い重機はブルドーザー（見た目の幅 402。当たり判定の箱は4台とも幅 300）で、その2台分 804 を条件にした。
  - **もともと 804 未満の壁ぎわのすき間がある**：アスファルト 514×2 か所、雪 408・401。位置を変えないと広げられないので、ここは除いて「もともと 804 以上あるすき間が 804 未満にならない」範囲で最大の倍率にした。
  - 上限の理由：アスファルトは前後 400 しか離れていない2列（x=7287 / 7687）が、1.76 を超えると前後で重なる。雪はもともと大きい障害物（幅約 400）どうしのすき間 849 / 869 が 804 に達する。
  - 倍率を掛けたあとのすき間：アスファルトは 1649 / 899 / 2849 / 4049 と、壁ぎわ 449。雪は 830 / 807 など、壁ぎわ 385 / 377。
  - 計算：`Tools/Race/obstacle_scale.py`。変更前の値：`Saved/race_course/obstacles_0927.json`。
- (b) S字（泥・砂利）。道具は `Tools/Race/s_obstacles_v2.py`、変更前の値は `Saved/race_course/s_obst_v2_backup.json`。
  - 2か所の列：作業3の案 C（岩3個×4.21、外側のすき間 1800、ヒントは車の中心 X=800 で −1500、5300 で +800、7200 で +1500）。
  - 足した岩：3個（×2.5）。どれも壁にぴったりつけた（すき間なし）。
    - x=1600：+Y の壁。CPU の目標は −1500。
    - x=6500：−Y の壁。CPU の目標は +800。
    - x=10500：−Y の壁。CPU の目標は +1500。
    - どれも、そのとき CPU が向かっている側の反対側なので、進路を変えずに通れる。
  - 足した岩のヒント：それぞれの手前に、そのときと同じ目標値のヒントを置いた（中心 x=1500 で −1500、6250 で +800、10200 で +1500）。
  - 岩は各コース14個 → 9個（5個削除）、ヒントは3個 → 6個（3個複製）。
  - `Tools/Race/course_s_items.py` の `HINTS` は古い値のまま。今の配置の元は `s_obstacles_v2.py`。

### 【7】下水道管の結果画面の豆知識
- 右側の札 `Pnl_Trivia` を Collapsed。`Txt_Trivia` をレースの `TxtMsg` と同じ文字の設定にし、画面の下の中央に置いた（24pt、濃い茶色、中央揃え、y920〜1076）。
- 文章は指示の2行。ふりがなは今と同じく、下水道管・有毒・危険に付けた。
- 2行（約157px）が入らなかったので、背景 `Img_ResultBG` を縦に 0.94 倍（高さ 1015、上端はそのまま）にして、順位の行を約 58px 上に詰めた。
  - 行の部品（`Ov_*`・`Img_Lot*`）のアンカーも 0.94 倍。
  - 下にできた帯は、同じ画像を全画面で後ろに敷いた `Img_BGBottom` の地面の部分で埋めた。
  - 看板のふりがなは切れていない。
- 画像：`pipe_result_trivia.png`（1回目の `pipe_result_trivia_v1.png` は看板が切れていたので直した）

### 【8】レースの結果画面に残るゴール順位の文字
- 部品：`WBP_GoalCelebration` の `Text_Rank`（「1い」〜「4い」、64pt、アンカー (0.40, 0.20)〜(0.60, 0.30)。その人の分割画面の中の、上中央）。
- 表示時間：ポップイン 0.2秒 → 保持 1.5秒 → フェード 0.5秒。ゴールした車ごと・プレイヤーの画面ごとに出る。
- 同じ場所に出るほかの文字：`Text_Timeout`「じかんぎれ」（48pt、(0.25, 0.38)〜(0.75, 0.56)）。ほかに画像 `Image_Light`・`Image_FlagL/R`・`Image_Logo` も同じウィジェットにある。
- 直したこと：`WBP_RaceResult` の Tick の最後で、`GetAllWidgetsOfClass(WBP_GoalCelebration)` をすべて Collapsed にする。
- 画像：`race_result_after.png`（ゴール演出が残っている状態は作っていない）

### 【9】調査（直していない）
- (a) 同点でもくじが使われなかった理由：`BP_GS_Race.ComputeFinalRanks` の順番が、合計点 → **最後のレースの着順** → くじ だから（仕様書 04 §4.4 のとおり）。最後のレースで全員に着順が付けば（時間切れでも着順は付く）くじは使われず、バッジも出ない。3P・1P・4P の順は、最後のレースの着順。
- (b) 天井が黒い
  - 泥も同じ状態。S字の天井は `BP_RaceCourse` がアーチのメッシュ `SM_RaceArch_1000`（Nanite 有効）をスプラインメッシュとして 50 個並べたもので、**内側の面が描かれない**。そのため空（上の方は暗い紺色）が見えている。
  - エディタでも PIE でも、泥・砂利とも中から見ると空が見える。上から見ると天井はある。
  - `r.Nanite.AllowSplineMeshes 0` にすると天井は描かれるが、真っ黒で縞模様になる（光の当たり方もおかしい）。
  - 直線コースは同じメッシュを普通の形で置いているので、灰色に見える。
  - 画像：`ceiling_mud_pie.png`・`ceiling_gravel_pie.png`・`ceiling_mud_nanite_spline_off.png`・`ceiling_mud_from_above.png`
  - 直すなら：Nanite を切ったアーチの複製を S字用にし、法線／向きを確かめる。または両面のマテリアルにする。

### 【10】下水道管の汚れと波
- 制限時間：60秒（`RemainingTime` の既定値）。30秒を超えるので波を作った。30秒はカウントダウンのあとから数える（`RemainingTime` が 30 になったとき）。
- 区間の分け方（`BP_GS_PipeCleaner` の `SecX0/X1/Y0/Y1/SecCols/SecRows`）
  - 本管：x700〜12500 を6等分（1区間 1967）、y −950〜950、升目 4×2。
  - 枝管：x=3150（+Y）・6300（−Y）・9450（+Y）の3本。各 x±600、y 1750〜4450（長さ 2700）、升目 2×12。
- 汚れの数と点数

| | 前 | 後 |
|---|---|---|
| 全体 | 122個・252点 | 117個（−4%）・252点（±0%） |
| 種類 | 油44・土砂40・ごみ26・木の根12 | 油45・土砂42・ごみ15・木の根15 |
| 本管 | 東西で26点差 | 各区間 17点（木の根1・油3・土砂3・ごみ1）、東西 51点ずつ |
| 枝管 | 各 32点 | 各 50点（木の根3・油9・土砂8・ごみ3） |

  - 枝管の長さあたりの点数は本管の 2.14 倍。種類の割合（点数）の本管と枝管の差は最大 1.6 ポイント。
  - レベルでは、木の根 +3・油 +1・土砂 +2 を複製し、ごみ 11 個を削除した。汚れに `SectionIndex`・`CellIndex`（インスタンスで編集可能）を振った。
- 置き方（毎ゲーム）
  - `CloseIntro` の最後で `LayoutAllDirt`。区間ごとに升目の割り当てをランダムにずらし（`SecShift`）、`PlaceDirt` が升目の中でランダムな点を選ぶ（余白 80）。
  - ロボットから 600 以上離れた点が出るまで、20回ランダム＋升目の四隅4点を試し、いちばん遠い点を使う。
  - スタートのロボットが区間 0・5 の升目の境目に乗っているので、形の上で 700 は無理だった（届く最大が約 660）。そのため 600 にした。300回の試算で最短 598。
  - 壁の中・ロボットが入れない所には置かない（すべて床の上、z=0）。油の「壁に貼り付いた」置き方は無くなった。
- スタート位置から、いちばん近い枝管の入口（本管の壁 y=±1250）までの距離
  - 1P (1200, −600)：2688（x=3150 の枝管）
  - 2P (11400, −600)：2688（x=9450）
  - 3P (1200, 600)：2055（x=3150）
  - 4P (11400, 600)：2055（x=9450）
  - 3P・4P の方が 633 近い。
- 上から見た図：`Saved/race_course/pipe_dirt_v2.png`（レベルに置いた最初の配置＝この図。作成は `Tools/Race/pipe_dirt_v2.py`）
- 波（`BP_GS_PipeCleaner.UpdateWave`、Tick で残り時間が 0 より大きい間）
  - 残り 33秒：`WavePhase=1`。共通 HUD に「なみがくるぞ！」（`Txt_WaveWarn`、72pt）。
  - 残り 30秒：`WavePhase=2`。残っている汚れをすべて `bRelocating=true`（`TryRemove` で取れない）。
  - 3秒後：`WavePhase=3`。`LayoutAllDirt`（新しい升目の割り当てと点）で置き直し、`bRelocating=false`。`ResetCPUGoals`（`CPUGoal` を空、`CPUThinkTimer=0`）。
  - 数と点数は変えない（`RemainingDirtCount`・`PlayerScores` には触れていない）。
- 波の見た目：新しい `/Game/MiniGames/PipeCleaner/Wave/BP_PipeWave`（盛り上がり＝球 800×2500×500、後ろの水面＝箱 3000×2400）と `M_PipeWave`（半透明・Unlit・水色、Brightness 2、Opacity 0.45＋フレネル）。
  - `WavePhase=2` の間だけ表示し、x=12700 → 500 へ3秒で通る。
  - BeginPlay で当たり判定を切るので、ロボットは押されない。レベルに1個（`PipeWave`）置いた。
- 音：付けていない。付けるなら `UpdateWave` で `WavePhase` が 1 になるとき（予告）と 2 になるとき（波）。または `BP_PipeWave` が表示された瞬間。
- CPU：`CPUPickGoal` の比較を「距離」から「距離 ÷ 汚れの点数」に変えた。木の根（6点）の多い枝管にも向かう。移動は今までどおりナビメッシュの経路（`FindPathToLocationSynchronously`）。波のあとは `ResetCPUGoals` で選び直す。
- 画像（波のあとまで進めた PIE）：波は `WavePhase=3` まで進んだ（データで確認）。波が通る様子は撮っていない。

### 未確認（あとで本体担当と一緒に確かめること）
1. 【1】人間が実際に取られた重機でボタンを押したとき、何も起きないことが分かるか（音や表示の反応は無い）。カーソルの揺れの見た目。
2. 【2】分割をやめている間の、2〜4P のゲームパッドでの選択。
3. 【3】実際に2戦目以降に入ったときの合計点の表示（今回は値を書き換えて撮った）。
4. 【4】カウントダウンの 3・2・1 の数字の見た目（撮れたのは「スタート！」だけ）。
5. 【6】大きくした障害物で、CPU が詰まらないか（直線コースのヒントは変えていない）。S字の新しい列と足した岩での CPU の走り。
6. 【8】ゴール演出が出ている最中に結果画面が開いたとき、本当に消えるか。
7. 【10】波の見た目（明るさ・大きさ）。予告の文字。波のあとの汚れの位置、CPU の向かい直し、波の間に取れないこと。
8. 【10】CPU が枝管の奥まで入れるか（ナビメッシュが枝管の床にあるか）。
9. 【10】時間の倍率を 12 倍にすると CPU が1つも取れなかった（4倍では取れた）。テストで早回しするときは 4 倍以下にすること。

### 朝に確認してほしいこと（追加分）
17. 【1】泥のロードローラーの相性を、レースの HUD に合わせて「ふつう」にした（元の表は △）。これでよいか。
18. 【6】直線コースの壁ぎわのすき間（アスファルト 514→449、雪 408→385・401→377）は、重機2台分より狭い。位置を動かして壁につけるか、今のままでよいか。
19. 【7】結果画面の背景を縦に 0.94 倍にした（少しつぶれて見える）。この方法でよいか。
20. 【9b】S字の天井の直し方（Nanite を切った複製にする／両面マテリアルにする、など）。

### 変更したアセット
- 【1】【3】`/Game/UI/WBP_Draft`（部品の追加、`MainBox` の Collapsed、関数 `UpdateMachine`・`UpdateTopUI`、変数 `AffinityCodes`・`PlayerColors`・`CursorOffsetX`・`AffinityTextures`・`TurnTextures`）、`/Game/Blueprints/BP_GS_Race`（`ConfirmPick`・`StartDraft`・`EndDraft`）
- 【4】`WBP_PipeCleanerCountdown`、`BP_GM_PipeCleaner`
- 【5】新規 `WBP_PipeCleanerCommonHUD`、`WBP_PipeCleanerHUD`、`BP_GM_PipeCleaner`
- 【6】`/Game/Maps/Lvl_RaceTest`（障害物の倍率、S字の岩・ヒント）
- 【7】`WBP_PipeCleanerResult`
- 【8】`/Game/UI/WBP_RaceResult`
- 【10】`BP_GS_PipeCleaner`（変数・関数 `MinRobotDist`・`PlaceDirt`・`LayoutAllDirt`・`SetDirtRelocating`・`UpdateWave`・`ResetCPUGoals`、`CloseIntro`・Tick）、`BP_Dirt_Base`（変数、`TryRemove`）、`BP_CleanerRobot`（`CPUPickGoal`）、新規 `Wave/BP_PipeWave`・`Wave/M_PipeWave`、`WBP_PipeCleanerCommonHUD`（`Txt_WaveWarn`）、`/Game/MiniGames/PipeCleaner/Maps/Lvl_PipeCleaner`（汚れ・`PipeWave`）
- 道具：`Tools/UI/draft_ui.py`、`Tools/Race/obstacle_scale.py`、`s_obstacles_v2.py`、`pipe_dirt_v2.py`

## 0.85 直近の作業（2026-09-27 夜・8）: 作業9 通しプレイ5回（何も直していない）

### やり方
- 道具：`Tools/Test/playtest.py`（`autoplay.py` を土台にした自動プレイ）。状況は `Saved/playtest_batch.json`、表示は `python Tools/Test/pt_show.py` / `pt_res.py <番号>`。
- **入力の方法**
  - 盤面で人間がする操作（ゲーム開始の説明、サイコロを振る・止める、移動の確定、マスの説明、建設・防災メニュー、クイズ）は、`InputService.inject_key` でゲームパッドの A ボタン（クイズは十字キーでずらしてから A）を押した。
  - 押して 3秒たっても進まないときだけ、そのボタンが呼ぶ関数を直接呼んだ（「直接呼び出し」として数えた）。
  - タイトル・モード選択・人数設定：ボタンのクリック処理を直接呼び、人数は開始後に `IsCPUPlayer` で設定した（autoplay と同じ）。
  - ミニゲームのイントロと結果：A ボタンの注入。
  - 重機選択：人間の番に十字キーと A を注入。
  - レースの人間の車と、下水道管の人間のロボット：CPU の運転に切り替えた（`bIsCPU` を true）。注入したキーは P1 にしか届かず、ハンドル操作もできないため。
- 速さ：盤面は時間 5倍、ミニゲームは 2倍。
- 7ターンモードで、4ラウンド目までに両方のミニゲームに入っていないときは、その番の人のサイコロの目を固定して、ミニゲームのマスに止めた（`DebugFixedDice`）。最後の2ラウンドでは固定しない（既知の停止を避けるため）。
- 60秒進まなければ「止まった」として記録する設定にした。

### 結果
| 試合 | モード・人間 | 結果画面まで | 時間 | ミニゲーム | 止まった | ログのエラー | ボタン注入 / 直接呼び出し |
|---|---|---|---|---|---|---|---|
| 1 | 7ターン・1人 | 到達 | 455秒 | 下水道管→レース→下水道管 | なし | なし | 49 / 0 |
| 2 | 7ターン・2人 | 到達 | 451秒 | レース→下水道管→レース（2回とも目を固定） | なし | なし | 84 / 2（メニュー1、重機選択1） |
| 3 | 7ターン・3人 | 到達 | 390秒 | 下水道管→レース（レースは目を固定） | なし | なし | 102 / 0 |
| 4 | 7ターン・4人 | 到達 | 539秒 | 下水道管→レース→下水道管→レース（2回は目を固定） | なし | なし | 147 / 18（メニュー3、重機選択15） |
| 5 | 通常・2人 | 到達 | 681秒 | 下水道管→レース を3回 | なし | なし | 109 / 10（メニュー1、重機選択9） |

- **既知の停止（7ターンの最終ラウンドで最後の人がミニゲームのマス）**：5試合とも起きなかった（最終ラウンドの最後の人がミニゲームのマスに止まらなかった）。
- **ミニゲームの報酬**（往復18回、1位 3点＋2コイン … 4位 なし）
  - ポイント（`MinigameBonusPoints`）：18回すべて正しかった。
  - コイン：6回、期待と違った（−3、−2、−2、+3、+3、−1）。この計測は「出る直前」と「戻って 2.5秒後（時間 5倍なので盤面の 12.5秒後）」の差なので、戻った直後の建設や防災でコインが動いた分が混ざる。ポイントが正しい上に差が建設の費用などと合うので、報酬の誤りとは判断していないが、確かめきれていない。
- **同点の決め方**：下水道管で 21点の2人が並んだ回は「先に届いた順」で、レースで 11点の3人が並んだ回は「最後のレースの着順」で決まり、どちらも仕様どおりだった（くじは使われなかった）。
- **結果画面の点数**：5試合 × 4人、全員「各行の和（安全・便利・発展・知識・ミニゲーム・のこりコイン）＋じゅんい」が合計と一致した。
- **止まらない音**：盤面で「駒が歩いていないのに足音が 2秒以上鳴っている」を毎秒調べた（試合4・5）。1回も無かった。ミニゲームから戻った 4秒後に足音が鳴っていたこと（試合2・3・5）は、その駒が実際に歩いていたため。
- **UIの重複・欠け**：通しプレイの中では見つからなかった（作業7で直した下水道管の結果画面を除く）。
- 結果画面のスクリーンショット：`Saved/Screenshots/WindowsEditor/playtest_2_result.png`（3Dのみ）、`ScreenShot00000.png`（試合3）、`ScreenShot00001.png`（試合4）、`ScreenShot00002.png`（試合5）

### 不具合の表
| 番号 | 場所 | 重さ(A/B/C) | 症状 | 何回中何回 | 再現手順 | 原因と思われる場所 |
|---|---|---|---|---|---|---|
| 1 | 最終結果画面（盤面側） | B | 各カードの上の「じゅんい +N」が、プレイヤー名（1P など）の文字に重なっている | UI付きで撮れた3回中3回（試合3・4・5） | 7ターンモードを最後まで遊ぶ → 結果画面 | `UDoborokuResultPanelExtras` の RankBonus の文字の位置（ヘッダーの名前と同じ高さ） |
| 2 | 最終結果画面の3Dの表彰台（盤面側） | B | 3位の台のキャラクターが背中を向けている（緑・青・黄、色によらない） | はっきり写った3回中3回（試合2 緑、試合4 緑、試合5 黄。試合3 の青もたぶん同じ） | 同上 | 3位用の結果アニメーション（`PlayResultAnimation` に渡す3位のアニメ）か、3位の台のキャラクターの向き。`L_Result` |
| 3 | 下水道管 | C | 全員 CPU だと、毎回ほぼ同じ点数・同じ順位になる（[16,21,13,23]、4P 1位・3P 最下位） | 9回中8回（残り1回も順位は同じ） | 人間のロボットを CPU にして遊ぶ | CPU の動きに乱数が無いことと、スタート位置による汚れの偏り（作業6：西113点・東139点） |
| 4 | 盤面の建設・防災メニュー | C | A ボタンを押しても決まらず、3秒たっても開いたままのことがある | 27回中5回 | 人間の番に建設・防災のマスに止まり、A を押す | 未確認。最初に選ばれている項目が、コイン不足などで選べないものの可能性 |
| 5 | レース（効果音） | C | 時間切れのとき、ゴール音が鳴る | コードを読んで確認（作業8） | レースで時間切れにする | `UDoborokuAudioDirector::WatchMinigame` が `FinishOrder` の増加をゴールと見なす。時間切れの `ForceFinishRemaining` も `FinishOrder` を増やす |
| 6 | 下水道管の HUD | B | 右上の「のこり N びょう」「よごれ N こ」が、右側のプレート（人間4人のときの 2P・4P）に重なる | 4人のとき毎回 | 人間4人で下水道管 | `WBP_PipeCleanerHUD` の `Txt_Time` / `Txt_Dirt`（作業7の朝に確認 14） |
| 7 | 下水道管 | C | カウントダウンが無く、イントロを閉じた瞬間に始まる | 毎回 | 下水道管のイントロを閉じる | `BP_GS_PipeCleaner.CloseIntro` が `bGameActive` と `bCountdownActive` を同時に true にする（作業7の朝に確認 13） |

- テスト側の制約（不具合ではない）：P2〜P4 の重機選択は、注入したキー（P1 のパッド）では選べず、選択の制限時間による自動選択で決まった。

### 変更したアセット（作業9）
- なし（ゲームには手を入れていない）
- テスト用の道具（新規）：`Tools/Test/playtest.py`, `pt_show.py`, `pt_wait.py`, `pt_res.py`

## 0.84 直近の作業（2026-09-27 夜・7）: 作業8 ミニゲームの効果音を入れる場所の調査（変更なし）

### いま音を鳴らしている仕組み
- ミニゲームの Blueprint は**音を1つも鳴らしていない**（音のノードも、音のアセットへの参照も無い）。
- 鳴っている音はすべて C++ の `UDoborokuAudioDirector`（`Source/doboroku_dev/DoborokuAudioDirector.cpp`、GameInstanceSubsystem）が、毎フレーム GameState を読んで鳴らしている。すべて 2D の音（`PlaySound2D` と BGM 用の AudioComponent 1つ）。
  - BGM：`レースゲームBGM`（レースと下水道管の両方で同じ曲）。結果が出たら `ミニゲーム結果発表_BGM` に切り替え（レース `ResultActive`、下水道管 `bResultsFinalized`）。
  - スタート音 `レースゲーム_開始ボタン`：イントロが閉じたとき（レース `IntroActive`、下水道管 `bIntroActive` が false になった瞬間）。
  - ゴール音 `レースゴール`：レースの `FinishOrder` の人数が増えたとき。
  - 得点音 `得点音`：下水道管の `PlayerScores` の合計が増えたとき（盤面の得点ポップアップも同じ音を使う）。
  - 同じ種類の音は 0.25秒に1回まで（`PlaySE` の間引き）。
- 使われていない音：`/Game/MiniGames/racegame/sound/gorl/下水道_最低得点`（どこからも参照されていない）。

### 場面ごとの一覧
| ミニゲーム | 場面 | 処理の場所 | 全員共通/プレイヤーごと | 今鳴っている音 |
|---|---|---|---|---|
| レース | カウントダウン（3・2・1） | `BP_GM_RaceTest.HandleCountdownTick`（毎フレーム。`Ceil` した数字が変わった所で `SetText`） | 全員共通 | なし |
| レース | スタート | 同じ関数の終わり（`SetAllVehiclesInputEnabled` → 全車両の `ShowCaption("スタート")`） | 全員共通（表示はプレイヤーごと） | なし（※下の注意1） |
| レース | ゴール | `BP_GoalTrigger` の GoalBox の重なり → `BP_GS_Race.RegisterFinish`、車両の `ShowGoalCelebration` | プレイヤーごと（1台ずつ） | `レースゴール`（C++、FinishOrder の増加） |
| レース | 障害物・壁への衝突 | **処理が無い**。車両 `BP_VehicleBase` に Event Hit / OnComponentHit が無い。`BP_RaceObstacle` の ActorBeginOverlap は空 | プレイヤーごと | なし |
| レース | 車両どうしの衝突 | 同上（処理が無い） | プレイヤーごと（2台） | なし |
| レース | 時間切れ | `BP_GS_Race.TickRace`（残り 0）→ `BP_GM_RaceTest.ForceFinishRemaining`（残った車を順に `RegisterFinish`） | 全員共通 | `レースゴール`が1回鳴る（※注意2） |
| レース | レースの切り替え | `BP_GM_RaceTest.EndRound` → `BP_GS_Race.NextRound` → `StartRound` | 全員共通 | なし |
| レース | 重機を選ぶ | カーソル `BP_GS_Race.MoveCursor`、決定 `ConfirmPick`（人間）／`AutoPickForCurrent`（CPU）→ `ApplyPick` | 全員共通（選ぶのは順番に1人ずつ） | なし |
| レース | リザルト | `BP_GS_Race.ShowResult`（`ResultActive`） | 全員共通 | `ミニゲーム結果発表_BGM`（C++） |
| 下水道管 | カウントダウン | **無い**。`BP_GS_PipeCleaner.CloseIntro` が `bGameActive` と `bCountdownActive` を同時に true にし、すぐに残り時間が減り始める（作業7の朝に確認 13） | 全員共通 | なし |
| 下水道管 | スタート | `BP_GS_PipeCleaner.CloseIntro`（ロボットの入力から呼ばれる） | 全員共通 | `レースゲーム_開始ボタン`（C++） |
| 下水道管 | そうじ中（押しっぱなし） | `BP_CleanerRobot` の Tick（`bCleaning` → `CleanProgress` を増やす → `BP_Dirt_Base.ReportProgress`）。人間は `IA_Clean` で、CPU は Tick で `bCleanHeld` を立て、どちらもこの同じ処理を通る | プレイヤーごと | なし |
| 下水道管 | よごれを取った（種類別） | `BP_Dirt_Base.TryRemove(PlayerIndex)` → `AddScore` → `NotifyDirtRemoved`。種類は子クラス（`BP_Dirt_Sediment` / `Grease` / `Debris` / `Root`）で分かる | プレイヤーごと | `得点音`（C++、種類に関係なく同じ音） |
| 下水道管 | 時間切れ | `BP_GS_PipeCleaner` の Tick（`RemainingTime` が 0）→ `FinalizeRanks` | 全員共通 | なし（すぐ結果の BGM になる） |
| 下水道管 | リザルト | `bResultsFinalized` が true → `WBP_PipeCleanerResult` | 全員共通 | `ミニゲーム結果発表_BGM`（C++） |

### 分割画面で音が重なるおそれがある所
- 2D の音は画面の数に関係なく、呼んだ回数だけ鳴る。重なるのは「プレイヤーごとの物が、同じ瞬間にそろって同じ処理を呼ぶ」場合。
- **注意1：レースの「スタート」**。`ShowCaption` は全車両（CPU も含めて4台）に対して呼ばれる。ここ（車両や `WBP_RaceCaption`）にスタート音を付けると4回鳴る。音はカウントダウンの終わり（`HandleCountdownTick`、1回だけ通る）に付けること。
- **注意2：時間切れ**。`ForceFinishRemaining` が残った車を1フレームでまとめてゴールにするので、C++ はこれを「ゴール」と見て `レースゴール` を1回鳴らす（間引きで1回になる）。時間切れの音を別に作るなら、C++ のゴール判定から時間切れの分を外す必要がある。
- 注意3：プレイヤーごとの HUD（`WBP_RaceHUD`、`WBP_PipeCleanerHUD`）の Tick に音を付けると、人間の人数分だけ鳴る。HUD に付けてよいのは「その人だけの音」だが、2D の音は全員に聞こえる（左右や上下の画面ごとに聞き分けられない）。
- 3D の音（`PlaySoundAtLocation`、車両に付けた AudioComponent）は、分割画面では一番近いプレイヤーの位置で1回だけ聞こえるので、重ならない。

### ループの音（エンジン音・ロボットの走行音）を始める所と止める所
- **レースのエンジン音**：車両ごとに AudioComponent を付けるのがよい（3D）。
  - 始める：車両ができたとき（`BP_GM_RaceTest.SpawnVehicleForPlayer` の後、または `BP_VehicleBase` の BeginPlay）。音量と高さは Tick で速度に合わせる。
  - 止める：ゴールしたとき（`ShowGoalCelebration`、時間切れの `ForceFinishRemaining` もここを通る）。車両は `EndRound` で `Destroy` されるので、付けた AudioComponent も一緒に消える（止め忘れが起きない）。
- **下水道管のロボットの走行音**：ロボットごとに AudioComponent（3D）。
  - 始める：ロボットの Tick で速さがしきい値を超えたとき。
  - 止める：速さがしきい値を下回ったときと、`bGameActive` が false になったとき（ロボットはレベルに残るので、ここで止めないと結果画面の間も鳴り続ける）。
- **そうじ中の音**：ロボットの Tick で `bCleaning` が true の間。`TryRemove` の後と、`bGameActive` が false になったときに止める。

### 変更したアセット（作業8）
- なし（調査のみ）
- 調査用のスクリプト：`Tools/Audio/mini_se_scan.py`（新規、読むだけ）

## 0.83 直近の作業（2026-09-27 夜・6）: 作業7 下水道管の UI（仕様書 03・04の4章）

### 先に調べたこと
- **3つのフラグ**：`BP_GS_PipeCleaner.CloseIntro` は `bGameActive` と `bCountdownActive` を**両方** true にする。Tick は `bGameActive` の間ずっと `RemainingTime` を減らすので、カウントダウン用の分岐は通らない。仕様書の前提（カウントダウン中は bCountdownActive だけ true、終わってから bGameActive）と違う。
  → 指示どおり、**全員共通の残り時間の表示は作らなかった**（朝に確認 13）。プレイヤーごとの残り時間 `Txt_Time` は、そのまま表示している（いちど Collapsed にしたが、代わりの表示が無く残り時間がどこにも出なくなったので、元に戻した）。
- **ロボットの色**：`MI_RobotBody_P1〜P4` の TintColor は 赤・青・黄・緑。仕様どおりなので、プレートを作った。

### 作ったもの
- **ポイントプレート**（`WBP_PipeCleanerHUD`）：`Plate_L`（左上 24,24）と `Plate_R`（右上 −24,24）。中身はレースと同じ `WBP_PlayerPlate`。関数 `UpdatePlate` を Event Tick の先頭に入れ、自分の番号と `PlayerScores[自分]` を出す。左右は、自分の画面が全体の右半分にあるかで決める（レースと同じ）。
- **リザルト画面**（`WBP_PipeCleanerResult`）：背景 `T_MinigameResultBG`、4行（順位・プレイヤー表記・「N てん」）、くじバッジ。中身は `FinalRanks`（1始まりの順位）・`PlayerScores`・`DecidedByLot`・`HumanPlayerCount` から Tick で入れる。C++ の `ResultBoard` は Tick のたびに Collapsed にする（レースと同じ理由：自分で表示に戻るため）。
- **豆知識**（`Txt_Trivia`）：仕様書に決まりが無い。元の位置では1位〜4位の行に重なり、4位の下の余白（123px）にはルビ付き3行（約150px）が入らないので、行の右側（x 1508〜1892、y 330〜710）に白い半透明の札 `Pnl_Trivia` を敷き、その上に折り返して表示した（朝に確認 16）。

### 直した不具合（今回の作業中に見つけたもの）
- リザルトの1位の行が「0P 0てん」になり、2〜4位が1行ずつずれていた。`FinalRanks` は 1始まりなのに、行 r の検索に 0〜3 を渡していた。1〜4 に直した。

### 確かめたこと（PIE、盤面から `SaveStateForMinigame` → `Lvl_PipeCleaner`。道具 `Tools/Test/pipe_ui_test.py`）
| 人間 | プレート | リザルト |
|---|---|---|
| 1人 | 1P 赤、左上 | 修正前に行ずれを発見（上記）。修正後は2人・4人で確認 |
| 2人 | 上下の分割なので、1P・2P とも左上。色は赤・青 | 4P（CPU）21 / 3P（CPU）19 / 1P 0 くじ / 2P 0 くじ。`FinalRanks` [3,4,2,1] と一致。くじは同点の2人だけ |
| 4人 | 1P・3P 左上、2P・4P 右上。色は赤・青・黄・緑 | 全員 0点 → 4人ともくじ。順位は `FinalRanks` [4,1,3,2] と一致 |

画像：`Saved/MinigameUI_Screens/pipe_h1_play.png`, `pipe_h1_result_before_fix.png`, `pipe_h2_play.png`, `pipe_h2_result.png`, `pipe_h4_play.png`, `pipe_h4_result_lottery.png`

### Collapsed にしたもの（仕様書 04 §4.4）
- `WBP_PipeCleanerHUD`：`Txt_MyScore`（プレートと同じ内容）
- `WBP_PipeCleanerResult`：`ResultBoard`（C++ の旧結果）、`Img_BG`、`Pnl_Dim`、`Txt_Title`、`Txt_R1`〜`Txt_R4`
- 残した（指示どおり触っていない）：残りのよごれの数 `Txt_Dirt`、画面左下の 1P〜4P の順位表

### 朝に確認してほしいこと（追加分）
13. 下水道管のフラグの意味が仕様書と違う（上記）。全員共通の残り時間は作っていない。`CloseIntro` と Tick を仕様書に合わせて直すか、今の作りに合わせて共通の時間表示を作るか、決めてほしい。
14. 右上の `Txt_Time`「のこり N びょう」と `Txt_Dirt`「よごれ N こ」が、右側のプレート（人間4人のときの 2P・4P）に重なる。指示どおり触っていない。どこへ動かすか。
15. `Txt_MyScore`（自分の点数）はプレートと同じ内容なので Collapsed にした。これでよいか。
16. 豆知識をリザルトの右側の札に移した。この置き方でよいか（元の位置は行に重なっていた）。

### 変更したアセット（作業7）
- `/Game/MiniGames/PipeCleaner/UI/WBP_PipeCleanerHUD`（`Plate_L`・`Plate_R` を追加、関数 `UpdatePlate`、Event Tick の先頭に `UpdatePlate` を挿入、`Txt_MyScore` を Collapsed）
- `/Game/MiniGames/PipeCleaner/UI/WBP_PipeCleanerResult`（`Img_ResultBG`、`Ov_Rank0〜3`・`Ov_Player0〜3`・`Ov_Score0〜3`・`Img_Lot0〜3`・`Pnl_Trivia` を追加、`Txt_Trivia` の位置・大きさ・折り返し、Tick の表示処理、上記の Collapsed）
- `Tools/Test/pipe_ui_test.py`（新規・テスト用）

## 0.82 直近の作業（2026-09-27 夜・5）: 作業6 下水道管の改修の設計案（変更なし）

- 計算は `Tools/Race/pipe_plan.py`（ホスト側）。
- 上面図は `Saved/race_course/pipe_top.png`、断面図は `pipe_section.png`、汚れの一覧は `pipe_dirt.json`。

### 1. 管の天井を下げる
- **今のレベルを実測した値：**
  - 本管：内側の半径 1250（壁の板22枚の中心は 1300、板の厚さ 100）、管の中心の高さ 350、天井 1600。床は z=0 で、床の幅は ±1200。
  - 枝管：内側の半径 1000、中心の高さ 600、天井 1600、床の幅は ±800。
  - **以前に試算した値（本管 1250・350、枝管 1000・600）は、今のレベルとすでに同じ。** その値で作り直しても、変わるところは無い（→ 朝に確認 11）。
- 天井を実際に下げる場合の例として、床の幅を変えない最も低い形を計算した。床の端を通る半円で、本管は半径 1200・中心 0（天井 1200）、枝管は半径 800・中心 0（天井 800）。断面図の赤い線。
- **管の形を変えるときに直す必要があるもの（どの値にしても共通）：**
  1. `BP_PipeStraight`（Wall_00〜21）・`BP_PipeBranch`（Wall_00〜23）の壁の板の並び。板の位置・回転・幅を、新しい円周に合わせて置き直す。床 `Floor` の幅も合わせる。
  2. `BP_PipeJoint`（Seg_00〜13）の継ぎ目の輪。今は半径約1240に置いてある。
  3. `BP_Manhole` の開口部：
     - 本管側：`WallMainNeg/Pos_L/R/Top`。今は幅 ±1200・高さ 700 の四角い口で、その上の z 700〜1650 は壁。
     - 枝管側：`WallBranch_L/R/Top`。幅 ±850・高さ 1200。
     - 室の天井 `Ceil_*` は z 1650。管の天井を下げるなら、口の高さと室の天井も合わせる。
  4. 壁に付いた汚れ：油14個が z≈240 にあり、継ぎ目の横の壁面に置いてある。壁が内側へ寄ると、壁に埋まるか浮くので、置き直す。床の汚れ108個は z=0 なので影響しない。
  5. `BlockingWall_StartMargin`（x 550、高さ 2800、幅 2800）。天井より上に出るだけなので、実害は無い。
  6. NavMesh（`NavBounds_PipeCleaner`、z −100〜2500）。形を変えたら作り直す（CPU が `Find Path to Location Synchronously` を使っている）。
  7. PipeVolume（管の中にいるかを判定する箱）という名前の部品は、今のレベルには無い。ロボットの `CurrentPipeYaw` による管の切り替えは、別の方法で行っている。管の形を変えるなら、その判定で使う位置が変わらないかを確かめる。
  8. カメラ（下の計算）。
- **カメラ（SpringArm）の計算：**
  - 設定：支点はロボットの上 350（ロボットの中心 z 70 → 支点 z 420）、腕の長さ 700、下向き 28°、衝突あり（プローブ 60、Camera チャンネル）、遅れ（Lag）あり。
  - カメラの位置：後ろへ 618、上へ 329 で、z≈749。
  - **今の形**：天井 1600 まで 851 空く。壁ぎわ（ロボットが y=±1000）でも、その位置の天井は z 1100 なので当たらない。
  - **半円の例（本管 天井1200）**：
    - 道の中央では 1200−749 = 451 空く。
    - ロボットが壁ぎわ（y=±1000）にいると、その位置の天井は z 663 で、カメラ（749）より低い。プローブが当たって腕が縮む（カメラが支点の方へ寄り、真上に近い低い視点になる）。
  - **半円の例（枝管 天井800）**：中央でも 800−749 = 51 しか空かず、プローブ 60 より狭い。枝管にいる間、腕はずっと縮んだままになる。支点の高さを下げる（例 350 → 200）か、腕の角度を浅くする必要がある。

### 2. ロボットが管の壁を駆け上がる問題
- **再現を試みた（PIE、Lvl_PipeCleaner を直接起動、1秒ごとではなく毎フレーム記録）：**
  - 1P を真横へ押し続けた：y −1040（壁に接した位置）で止まった。z は 70 のまま。
  - 前と横へ斜めに押し続けた（継ぎ目・マンホールを通過）：z は 70 のまま。
  - 4台すべて（CPU を含む）を約20秒記録した：z はずっと 70.0。
  - **いまのビルドでは再現できなかった。**
- **理由：**
  - `BP_CleanerRobot` の Tick の最初で、`SetActorLocation(X, Y, Z=70)`（Teleport、Sweep なし）を毎フレーム行っている。
  - 動きは `FloatingPawnMovement`（重力なし、面の制約なし）。これだけだと、曲がった壁に押し付けたときに斜面に沿って上へ滑る（駆け上がる）作りになっている。それを、Tick で z を戻すことで止めている。
  - 以前の報告は、この z を戻す処理が入る前のものだった可能性がある（→ 朝に確認 12）。
- **対策の案**（今の「毎フレーム z を戻す」を、より確かな方法に置き換える場合）：
  - **A. 見えない壁（BlockingVolume）を、床の端（管の縦の壁）に沿って置く。**
    - 良い点：ロボットの処理を変えずに済む。曲がった壁に触れなくなるので、上に滑ることが起きない。
    - 心配な点：管の数だけ置く必要がある（本管4区間、枝管3本、マンホール）。マンホールの口や枝管の分かれ目で、すき間やでっぱりが出やすい。壁に付いた油（z 240）に届かなくなることがある。
  - **B. `FloatingPawnMovement` の面の制約（`bConstrainToPlane`、法線 Z、高さ 70）を使う。**
    - 良い点：動かす処理の中で高さが固定される。Teleport と違い、Sweep で当たりが正しく解決される。
    - 心配な点：地面の高さが違う場所（将来、段差や坂を作った場合）に対応できない。今は床がすべて z 0 なので問題ない。
  - **C. 今の Tick の z を戻す処理を残し、Teleport をやめて Sweep にする。**
    - 良い点：変更が小さい。
    - 心配な点：動いた後に位置を戻すので、1フレームの間は高い位置で描かれうる。当たった壁の中に押し戻されることがある。
  - **D. `CharacterMovement` に替え、重力をかけて、歩ける斜面の角度を小さく（例 30°）する。**
    - 良い点：曲がった壁は「歩けない斜面」になり、自然に止まる。
    - 心配な点：作り替えが大きい。CPU の動き・カメラ・当たり判定の調整がやり直しになる。
  - 私の案は B（変更が小さく、Sweep で正しく止まる）。

### 3. 汚れの配置の見直し
- **今の汚れ：** 122個、全部取ると 252点。そうじの時間の合計は 181秒。

| 種類 | 数 | 点数 | 時間 |
|---|---|---|---|
| 土砂（Sediment） | 40 | 1 | 1.0秒 |
| 油（Grease） | 44（うち14個は壁 z≈240） | 2 | 1.5秒 |
| ゴミ（Debris） | 26 | 2 | 1.5秒 |
| 木の根（Root） | 12 | 6 | 3.0秒 |

  - 本管に 98個。枝管3本に 8個ずつ。木の根は枝管に多い。
- **出発位置から見た偏り：**
  - 出発位置は、P1 (1200,−600)、P3 (1200,600)、P2 (11400,−600)、P4 (11400,600)。西の端に2人、東の端に2人。
  - 管を4つに分けた点数は、東+Y 81点、西+Y 65点、東−Y 58点、西−Y 48点。
    - 東側（P2・P4）が 139点、西側（P1・P3）が 113点。
    - 一番多い区域と少ない区域で 1.7倍の差がある。
  - 真ん中の枝管（x 6300、−Y、木の根3本）は、P1 と P2 から同じ距離にある。
- **60秒で1人が取れる点数（シミュレーション）：**
  - 速さ 600、汚れから 150 以内でそうじできる、点数÷（移動＋そうじの時間）が大きい順に取る。
  - 1人だけのとき：49〜52点（19〜27個）。
- **4人で取り合ったとき：**
  - 1人 40〜49点（「点数÷時間」の順に取る場合）、または 36〜43点（近い順に取る場合。ゲームの CPU はこちら）。
  - 残るのは 24〜51個（78〜92点）。**取り尽くされない**（そうじの時間の合計 181秒 に移動が加わり、4人×60秒 では足りない）。
- **改善の案：**
  1. 東西・±Y で対称に置く。各区域の点数を同じにする（例：4区域×約50点）。真ん中の枝管の木の根は、2人から同じ距離にあるので、1本ずつ両側の枝管に分ける。
  2. 総量を、4人で8割ほど取れる量に減らす（例：総そうじ時間を 181秒 → 120秒ほど。土砂と油を減らす）。最後まで取り合いが続き、終盤に取り尽くして引き分けになるのも防げる。
  3. 壁の油14個（z 240）を床に下ろすか、届く範囲かを確かめる（1 の対策 A にすると届かなくなる）。
  4. 木の根（6点）は、各プレイヤーから同じ距離に1本ずつ置く（今は西の +Y の枝管に4本が集まっている）。

### 朝に確認してほしいこと（追加分）
11. 管の天井を下げる試算値（本管 1250・350、枝管 1000・600）は、今のレベルと同じ値だった。別の値（もっと低くする）を意図していたか。
12. ロボットの壁の駆け上がりは、いまのビルドでは再現できなかった（Tick で z を 70 に戻している）。まだ起きる状況があれば、どの場面かを教えてほしい。

### 変更したアセット（作業6）
- なし（調査のみ。PIE で一時的に入力を書き換えたが、保存していない）

## 0.81 直近の作業（2026-09-27 夜・4）: 作業5 重機選択画面の調査（変更なし）

### 仕様書 02 の「2. 実装前の確認」6項目
1. **PadNav**：`WBP_Draft` には付いていない。
   - 構成：RootCanvas → MainBox(VerticalBox) → TxtHeader、Row(HorizontalBox) → Txt0〜Txt3。
2. **重機の名前を表示している部品**：`Txt0`〜`Txt3`（TextBlock、26pt、中央揃え、HorizontalBox の Automatic のスロット、Padding 14）。
   - `MainBox` の位置は、アンカー (0.5, 0)、Alignment (0.5, 0)、y=60、Size To Content オン。上部の中央に、4つが横に並ぶ。
   - 中身は `RefreshSlot` が毎フレーム書き換える。
     - 1行目：重機名
     - 2行目：路面との相性の記号（◎○△）
     - 3行目：選んだ人がいれば「Pn も選んだ」
     - カーソルが合っている重機は、文字の色を変えている。
   - `TxtHeader` には「PLAYER n の番　残り n 秒」と出る。
3. **選択の入力の経路**：
   - `BP_RacePC` の Enhanced Input（`IMC_Draft`）：
     - `IA_NavLeft`：Left、Gamepad_DPad_Left、Gamepad_LeftStick_Left
     - `IA_NavRight`：Right、Gamepad_DPad_Right、Gamepad_LeftStick_Right
     - `IA_Confirm`：Enter、SpaceBar、Gamepad_FaceButton_Bottom
   - NavLeft / NavRight は `GS.MoveCursor(±1)`、Confirm は `GS.ConfirmPick` → `ApplyPick(CursorIndex)`。
   - どちらも「今の手番 `PickOrder[CurrentTurn]` が自分か」を確かめてから動く。
4. **4台の重機の画面上の位置**：下の「座標」の節。
5. **ほかのプレイヤーが選んだ重機を選べなくする処理**：無い。
   - `ApplyPick` は `TakenByPlayer[重機]` を上書きするだけなので、同じ重機を何人でも選べる。
   - 表示は、名前の下の「Pn も選んだ」だけ（実際に 1人のときに「P3 も選んだ」「P4 も選んだ」が出ていた。`Saved/MinigameUI_Screens/race_h1_draft.png`）。
   - CPU は `BestFreeMachine` で、空いている重機のうち路面に強いものを選ぶ。
6. **CPU の手番**：演出は無く、すぐに決まる。
   - `StartTurn` で `PickOrder[CurrentTurn] >= NumHumanPlayers`（CPU）なら、その場で `AutoPickForCurrent` を呼ぶ。
   - 人間の手番は `PickTimeRemaining` が 0 になると、自動で選ばれる（`TickDraft`）。
   - 手番の順は `StartDraft` でシャッフルされ、重機選択はレースごとに行われる。

### 座標（1920×1080、ShowroomCam からの投影）
- カメラ：`Cam_Showroom`（タグ ShowroomCam）。位置 (1800, −6000, 470)、pitch −6°、yaw 180°。FOV 90（水平）、アスペクト 16:9 に固定（Constrain Aspect Ratio オン）。
- 重機のメッシュのローカルの境界を、アクターの変換で回してから投影した値（画面の左上が原点、単位 px）：

| 重機（アクター） | 左 | 上 | 右 | 下 | 中心 X | 上端 Y |
|---|---|---|---|---|---|---|
| ダンプトラック（Showroom_DumpTruck、×7） | 126 | 482 | 391 | 750 | 258 | 482 |
| ホイールローダー（Showroom_WheelLoader、×7） | 617 | 507 | 887 | 749 | 752 | 507 |
| ブルドーザー（Showroom_Bulldozer、×6） | 1009 | 517 | 1396 | 745 | 1202 | 517 |
| ロードローラー（Showroom_RoadRoller、×7） | 1407 | 486 | 1926 | 751 | 1667 | 486 |

- 境界の箱の中心を投影すると、X は 287 / 736 / 1184 / 1632 になる。人間1人のときのスクリーンショットでも、ほぼこの位置に映っていた。
- 名前プレート（350×80）を各重機の「真上」に置く場合、プレートの中心 X を上の「中心 X」に合わせ、下端を「上端 Y」より少し上（例：上端 Y − 20）にすると、上の段は y=380〜400 あたりになる。
  - 今の名前の Txt は y≈60〜220 にあり、重機からかなり離れている。
- **ロードローラーの右端は 1926 で、画面の外へ 6px はみ出す。**
- **注意（人間が2人以上のとき）**
  - 重機選択の3D画面は、プレイヤーごとの分割画面それぞれに映る。しかもアスペクト固定のため、左右に黒い帯が入る。例：2人のとき、上下に 960×540 の絵が2つ並ぶ（`race_h2_draft.png`）。
  - 一方、`WBP_Draft` は全員共通の1枚（AddToViewport）。そのため、画面全体の座標に置いた名前プレートは、2人以上のときは重機の上に来ない。
  - 分割画面の中の座標は、表の値を「倍率 s = min(分割画面の幅/1920, 高さ/1080)」で縮めて、分割画面の中央に寄せたものになる。

| 人数 | 分割画面 | 絵の位置と倍率 |
|---|---|---|
| 1人 | そのまま | 表の値のまま |
| 2人 | 上下（1920×540） | 各画面の x=480〜1440、s=0.5 |
| 3人 | 上が1P の全幅、下の段が左右に2つ | 上の段：x=480〜1440、s=0.5。下の段：各 960×540、s=0.5 |
| 4人 | 4分割 | 各 960×540、s=0.5 |

### 朝に確認してほしいこと（追加分）
9. 重機選択で同じ重機を何人でも選べる（選べなくする処理が無い）。仕様書 02 の 5番の決定に使ってほしい。
10. 人間が2人以上のとき、重機選択の3D画面が分割され、全員共通の名前プレートと位置が合わない。重機選択の間だけ分割画面をやめる（1画面にする）か、プレートをプレイヤーごとにするか、決めてほしい。

### 変更したアセット（作業5）
- なし（調査のみ）

## 0.80 直近の作業（2026-09-27 夜・3）: 作業4 レースの UI（仕様書 SourceArt/UI/MinigameUI の 01・04の4章・05）

### 結果：完了
- スクリーンショットは `Saved/MinigameUI_Screens/`（PIE の別ウィンドウ 1914×994 で撮影。タイトルバーの分だけ 1920×1080 より小さい）。

### 実装前に調べたこと
- テクスチャ：`Import_MinigameUITextures.py` で26枚を取り込んだ。サイズはすべて registry と一致した。
  - `T_PipeCleanerBG` は既存のものを上書きした。`T_RaceIntroBG` と `T_MinigameResultBG` は新規。
- `FieldOrder`：StartGame で設定される。実際に走った順は アスファルト → じゃり → どろ → ゆき で、仕様どおり。
- `SpeedMul` の実測値（CDO）。◎＝その路面で最も速い、×＝最も遅い。どの路面も、最速と最遅が1台ずつに決まった。

| 重機 | アスファルト | じゃり | どろ | ゆき |
|---|---|---|---|---|
| ダンプ | 1.00 ◎ | 0.88 | 0.72 × | 0.84 |
| ロードローラー | 0.84 | 1.00 ◎ | 0.78 | 0.78 × |
| ブルドーザー | 0.76 × | 0.86 | 1.00 ◎ | 0.92 |
| ホイールローダー | 0.88 | 0.82 × | 0.84 | 0.96 ◎ |

- 仕様 01 の 2.3 の各場面に当たる処理（`GM` は BP_GM_RaceTest、`GS` は BP_GS_Race）：
  - 説明画面：`GS.IntroActive`
  - 重機選択：`GS.DraftActive`（重機選択はレースごとにある）
  - カウントダウン：`GM.StartRace` から `CountdownWidget` が有効な間
  - レース中：`GM.RaceStarted`
  - 終了：`GM.EndRound` で `RaceStarted` が false になる
  - リザルト：`GS.ResultActive`
- スタートの文字を出す仕組み（仕様 05 の第0段階）：
  - 表示の流れ：`GM.HandleCountdownTick` → `BP_VehicleBase.ShowCaption` → `WBP_RaceCaption.ShowCaption(Message)`
  - `WBP_RaceCaption` の構成：RootCanvas → CaptionOverlay（画面いっぱい）→ CaptionText
  - `BP_GoalTrigger` も、同じ `ShowCaption` で順位（例「2い」）を出している。つまり、スタート以外の表示にも使われている。
  - 透け具合と消え方：不透明度 0.7。1.5秒たったら、Tick の中で 0.5秒かけて薄くし、最後に Collapsed にする。
  - プレイヤーごとに1つずつ（`AddToPlayerScreen`）。PadNav は付いていない。

### 作ったもの・変えたもの
- **全員共通の HUD `/Game/UI/WBP_RaceCommonHUD`（新規）**
  - 構成：RootCanvas → Content → Img_Course / Txt_CourseNo / Img_Time / Txt_TimeRemain（位置は仕様書の表どおり）。
  - Tick で次をする：
    - 表示する条件：RaceStarted かつ、ResultActive・DraftActive・IntroActive のどれでもない。それ以外は Content を Collapsed にする（ウィジェット本体は隠さない）。
    - コースの画像：FieldSurface で選ぶ。
    - 数字：Round＋1。
    - 残り時間：Ceil(RaceTimeRemaining) を整数で出す。
  - `BP_GM_RaceTest.StartGameFlow` の中で、InfoWidget の直後に1回だけ `AddToViewport`（ZOrder 5）で追加する。
- **ポイントプレート `/Game/UI/WBP_PlayerPlate`（新規・両ミニゲーム共通）**
  - 構成：SizeBox(294×100) → Canvas → Img_Plate / Txt_Score（189, 54, 80×28）。
  - 関数 `SetPlate(PlayerIndex, Score)`：配列 `PlateTextures` からそのプレイヤーの色を選ぶ。
- **`WBP_RaceHUD`（既存、プレイヤーごと）**
  - `TxtRating`（相性の文字）と `TxtCount`（残り時間）を Collapsed にした。
  - `CornerCanvas` を追加し、その中に、左上用の組（Plate_L / Img_Affinity_L）と右上用の組（Plate_R / Img_Affinity_R）を置いた。
  - 関数 `UpdateCorner` を Tick の最後で呼ぶ。中身は次のとおり。
    - プレートには、`GS.Points[PlayerIndex]` を出す。
    - 相性バッジは、車の CurrentSpeedMul が「その路面の最速値−0.001」以上なら とくい、「最遅値＋0.001」以下なら にがて、それ以外は ふつう。
      - 最速値・最遅値は `SurfaceBest` / `SurfaceWorst`（値は `Tools/UI/race_affinity.py` が CDO から書き込む。SpeedMul を変えたら再実行する）。
      - 同じ重機を複数のプレイヤーが選べるので、場にいる車だけでは比べられない。そのため、4台の値の表を使う。
    - 左右の判定：分割画面の左上の点を画面の座標（LocalToViewport の PixelPosition）に直し、X が画面の幅の半分以上なら右側とする。右側なら右上の組を、左側なら左上の組を見せる。
- **`WBP_RaceInfo`**：`TxtRound`（「3回戦中 N回目」）、`TxtField`（路面の名前）、`PointsRow`（全員の点数）を Collapsed にした（削除はしていない）。
- **`WBP_RaceCaption`（スタートの表示）**
  - `Img_Start`（T_Race_Start、480×127、中央、初期値は Collapsed）を CaptionOverlay に追加した。
  - `ShowCaption` の中で、Message が「スタート」のときだけ `Img_Start` を出して文字を隠す。それ以外（順位の字幕など）は、今までどおり文字を出して画像を隠す。
  - 表示・不透明度・消え方のノードの対象を CaptionText から CaptionOverlay に替えた。仕組みと値は変えていない。
- **`BP_GS_Race`**：関数 `ComputeFinalRanks` を追加した（`FinalRanks` にプレイヤーごとの最終順位 0〜3 を入れる）。
  - 決め方は `FinishMiniGame` と同じ：合計点 → 最後のレースの着順 → くじ。
- **`WBP_RaceResult`**
  - `ResultBoard`（C++ の旧ボード）と、旧 BgImage・TxtTitle・TxtP1〜4 を Collapsed にした。
    - ResultBoard は、実行中に自分を HitTestInvisible に戻して、順位の文字「4い」が透けて見えていた。そのため Tick でも毎フレーム Collapsed にしている。
  - `Img_ResultBG`（T_MinigameResultBG）を画面いっぱいに置き、各行に Ov_Rank / Ov_Player / Ov_Score / Img_Lot を置いた。
    - 位置は背景に対する割合（アンカー）で指定したので、16:9 でない画面でも背景とずれない。
  - Construct の流れ：`ComputeFinalRanks` → `MarkLotTies` → 各行に「NP」（CPU なら「（CPU）」を付ける）、「N てん」、くじバッジ（DecidedByLot）を入れる。
- **`BP_GM_RaceTest`**
  - (a) の Branch（§0.79）。
  - WBP_RaceCommonHUD の追加。
  - リザルト画面の AddToViewport の ZOrder を 0 → 100 にした。
- **使ったツール**：`Tools/UI/mgui.py`（UMG の配置）、`Tools/UI/race_affinity.py`。

### 確かめたこと（人間1人・2人・3人・4人）
- 全員共通の HUD：
  - 1つだけ出る。重機選択とリザルトでは出ない。
  - カウントダウン中は 35 のまま止まる（コース表示は次の路面になっている）。
  - コースの数字と路面は、4レースとも正しかった。
- プレートと相性バッジ：各プレイヤーの画面に1つずつ、プレイヤーの色で出た。4人のときは、右側の2画面では右上に出た。
  - 相性バッジは、1人のときの2レース（ブルドーザー×アスファルト＝にがて、ロードローラー×じゃり＝とくい）で表と一致した。
  - 2〜4人のとき（アスファルト）も、4種の重機すべてで一致した。
- 人間3人のときの分かれ方：1P が上の段いっぱい、2P が左下、3P が右下。
  - 右上の角にプレートを置いたのは 3P だけ（右下の画面の右上）。
  - 画面全体の右上の角には、何も置かれない（1P の画面が全幅なので、左上に置かれる）。
- スタートの画像：画面の中央に1つ出る。文字は同時に出ない。透け具合 0.7 と、1.5秒＋0.5秒で消える点は今までどおり。消えたあとは Collapsed になる。
  - 順位の字幕（例「2い」）は、今までどおり文字で出る。
  - スタートの瞬間の画面は、1人のときだけ撮った。2〜4人のときも、同じウィジェットが各画面に1つずつ出る仕組み（撮影はしていない）。
- リザルト：
  - 行・順位・プレイヤー表記・てん が背景の枠に収まった（`race_h4_result.png`）。
  - 同点で最後のレースの着順もない状態を作ると、くじバッジが同点の3行に出た（`race_result_lottery_badges.png`）。
- 数字が枠からはみ出していないこと、画像の角に四角い枠が出ていないことを、スクリーンショットで確認した。

### 気づいたこと（朝に確認してほしいこと・追加分）
6. 人間の数より少ない人数分しかプレートが出ないため、CPU の点数はレース中どこにも表示されなくなった（`WBP_RaceInfo` の全員の点数を Collapsed にしたため）。これでよいか。
7. レースのくじバッジが出るのは、最後のレースで着順が付かなかった場合だけ。レースは時間切れでも全員に着順が付くので、実際のプレイではまず出ない。
8. 3人のときの右上の角：画面全体の右上の角にはプレートが来ない（上の画面は 1P の全幅）。この置き方でよいか。

### 変更したアセット（作業4）
- 新規：`/Game/UI/WBP_RaceCommonHUD`、`/Game/UI/WBP_PlayerPlate`
- 新規（取り込み）：`/Game/UI/Minigame/` の T_* 23枚、`/Game/UI/T_RaceIntroBG`、`/Game/UI/T_MinigameResultBG`
- 上書き（取り込み）：`/Game/MiniGames/PipeCleaner/UI/T_PipeCleanerBG`
- 変更：`/Game/UI/WBP_RaceHUD`、`WBP_RaceInfo`、`WBP_RaceCaption`、`WBP_RaceResult`、`/Game/Blueprints/BP_GS_Race`（ComputeFinalRanks・FinalRanks・ScratchRank）、`BP_GM_RaceTest`（CommonHUD の追加・リザルトの ZOrder）

## 0.79 直近の作業（2026-09-27 夜・2）: CPU の時間切れの修正（(a)＋(c)）、ヒントの数値照合、作業3（障害物を大きくする案）

### 修正1：CPU の時間切れ（(a) と (c)。(b)(d) はしていない）
- (a) 残り時間はカウントダウンが終わってから減らし始める（4コース共通）。
  - 変更は `BP_GM_RaceTest` の EventGraph。`Tick → HandleCountdownTick → TickRace` の間に `Branch(IsValid(CountdownWidget))` を入れ、false のときだけ `TickRace` を呼ぶ。
  - `CountdownWidget` は、カウントダウン中だけ有効になる。`StartRace` から、同じフレームの中で作られる。そしてカウントダウンが 0 になったら、`HandleCountdownTick` が外して None にする。
  - カウントダウン中は `RaceTimeRemaining` が 35 のまま止まる（仕様書 01 の 2.3 と一致）。
  - 実測では、タイマーが減り始めてから CPU が動き出すまでが 3.2秒 から 0.23秒 に縮んだ。
- (c) 関門Bの手前で CPU を早めに左へ寄せる（泥・砂利）。
  - `AvoidHint_*_2`：(6650, C+2868, yaw 42.4, SafeOffset 0) → (6250, C+2500, yaw 42.74, SafeOffset +1400)。車の中心 X 5000 で発動する。
  - `AvoidHint_*_3`：SafeOffset を +1400 → +1600。
  - `Tools/Race/course_s_items.py` の HINTS も更新した。
- 修正後の確認：人間1人・CPU3人で5シリーズ。泥・砂利の S字は計10レース（CPU 30走）。
  - 時間切れは 1回（シリーズ5の砂利の P4。X 9553 までで時間切れ）。途中で3秒以上止まった場面は 0回。
  - ほかの29走はすべて時間内。遅い走りは 29.0 / 29.2 / 31.1 / 32.0 / 33.9 / 34.3秒（タイマー開始から。カウントダウンは含まない）。
  - 結果は `Saved/race_course/s_check_fix_1..5.json`。
  - 修正前（§0.78）は27走中3回が時間切れで、うち1回は関門Bでの詰まりだった。

### 修正2：ヒントの数値の照合
- アスファルト・雪の16個：「SafeOffset＋中心 Y」が SafeY と一致した（16/16）。
- 泥・砂利の元の16個（S字にする前）：
  - 泥は `mud_before_s.json` の SafeY と、8/8 一致した。
  - 砂利は `widen_backup.json` の拡幅前の SafeY を拡幅の式（26000＋(SafeY−9000)×2）で換算した値と、8/8 一致した。
- いまの泥・砂利の6個は S字用に置き直したもので、SafeY は使っていない（古い値のまま残っている）。

### 岩の向き
- S字の岩14個は 0° のまま（指示どおり）。

### 作業3：障害物を大きくする案（レベルとアセットは変更していない）
- 計算は `Tools/Race/obstacle_plan.py`、結果は `Saved/race_course/obst_plans.json`。
- 上面図は `Saved/race_course/obst_A.png` / `obst_B.png` / `obst_C.png`（今のレベルは `obst_now.png`）。
- 車の幅は300（当たり判定 700×300）。「比」は、そのすき間の幅を車の幅で割った値。
- 難しさは「各列で通れるすき間の幅」で比べた。

**道幅を広げる前と今（直線コース、各列の通れるすき間）**

| 列 X | 広げる前 | 今 |
|---|---|---|
| 3000 / 9600 | 814・429・814（最大 2.71倍） | 1714・1029・1714（5.71倍） |
| 5200 / 7400 | 814・1414（4.71倍） | 1714・2914（9.71倍） |
| 5800 / 7800 | 2014（6.71倍） | 4114（13.71倍） |

今は、広げる前の約2倍の余裕がある。

**直線コース（アスファルト＝ひび割れ、雪＝雪の山）**
- 置き方：列の X は今のまま。すき間の中心を、広げる前の位置（今の半分）に置く。すき間以外は、障害物を横にだけ伸ばしてふさぐ。
- 雪も、アスファルトと同じすき間の形にする。雪の山を回転させない（向き 0°）。雪だるま（動く障害物）は今のまま。
- すき間の中心を今の位置（2倍）にした案も試した。列と列の横のずれが2倍になり、CPU のハンドルでは曲がりきれなかったので、採らなかった。
- この置き方では、CPU のスタート位置とヒントの横の位置も、広げる前の位置（今の半分）に戻す必要がある。

| 案 | すき間（列 3000 / 5200 / 5800） | 最大の比 | 障害物の大きさ（横の倍率） | CPU（9通り） |
|---|---|---|---|---|
| A 広げる前と同じ | 814・429・814 / 814・1414 / 2014 | 2.71〜6.71 | 真ん中 ×1.0、両側 ×7.0〜9.3 | 接触なし |
| B 少し難しい（すき間×0.9） | 733・386・733 / 733・1273 / 1813 | 2.44〜6.04 | ×1.4〜9.9 | かするだけ（めり込み 最大12〜14） |
| C 少しやさしい（壁側のすき間を外へ25%広げる） | 1018・429・1018 / 1018・1768 / 2518 | 3.39〜8.39 | ×1.0〜9.3 | 接触なし |

- C で、すき間をその中心から広げると、間の障害物（幅171）が消えて1本の広いすき間になる。そこで C は、壁側のすき間だけを外側へ広げた。
- 雪の横の倍率は、A が ×0.62〜5.79、B が ×0.85〜6.15、C が ×0.62〜5.79。

**S字のコース（泥・砂利）：関門を大きな岩3個にする**
- 小さな岩7個の列に代えて、関門ごとに大きな岩3個を置く。
- 岩の間は150空ける。車（幅300）は通れない。内側の壁との間も150空ける。
- 岩の向きは道の向きにそろえる。大きさは縦横とも同じ倍率にする。

| 案 | 外側のすき間 | 比 | 岩の倍率 | 岩の中心（泥、X, Y） | CPU のヒント（発動する車の中心 X → SafeOffset） | CPU（9通り） |
|---|---|---|---|---|---|---|
| A | 1400 | 4.67 | ×4.87（838×984） | 関門A (3071,16145) (3670,15183) (4269,14221)／関門B (9429,16855) (8830,17817) (8231,18779) | 800→−1700、5300→+1700、6400→+1700 | 接触なし（壁まで最小362） |
| B | 1200 | 4.0 | ×5.2 | 関門A (3088,16117) (3723,15098) (4357,14079)／関門B (9412,16883) (8777,17902) (8143,18921) | 800→−1800、5300→+1800、6400→+1800 | 接触なし（壁まで最小262） |
| C | 1800 | 6.0 | ×4.21 | 関門A (3036,16202) (3564,15353) (4092,14504)／関門B (9464,16798) (8936,17647) (8408,18496) | 800→−1500、5300→+800、7200→+1500 | 接触なし（壁まで最小569） |

- 砂利は Y に +12000。
- A のすき間（1400）は、広げる前の直線コースで最大のすき間の中央の値（1414）に合わせた。
- すき間を 800 や 640 にすると、CPU が外側の壁ぎわを通ることになり、関門の岩にぶつかった（シミュレーション）。
- A・B・C のどれでも、S字を直線で近道できる線は0本（今のレベルと同じ）。
- 900 の速さでゴールまで 18.2〜19.7秒 と見込まれる（カウントダウンを除く）。

**シミュレーションの前提**
- 車はゲームと同じハンドルの式で動かす。ヒントは箱に入った瞬間に目標が切り替わる（ゲームの OnBeginOverlap と同じ）。
- 当たりは長方形どうしの重なりで判定した。
- スタート位置は −300 / +300 / +900（直線コースはその半分）、速さは 900 / 1100 / 1600。
- 今のレベル（今の障害物と今のヒント）で同じシミュレーションをすると接触0で、実際の走りと合っている。
- 車どうしの押し合い、減速、雪だるまは入っていない。

### 朝に確認してほしいこと（追加分）
4. 修正後も時間切れが1回残った（砂利、CPU 30走中1回）。止まったのではなく遅かっただけなので、作業は止めずに進めた。対策が要るか。
5. 作業3の直線コースの案は、CPU の走る位置（スタートとヒント）を道幅を広げる前の位置に戻すことが前提。道が広がったのに走る場所は同じ、になってよいか。

### 変更したアセット（この節）
- 修正1 (a)：`/Game/Blueprints/BP_GM_RaceTest`（EventGraph に Branch と IsValid と CountdownWidget の読み取りを追加）
- 修正1 (c)：`/Game/Maps/Lvl_RaceTest` の `AvoidHint_Mud_2/3`・`AvoidHint_Gravel_2/3`
- 作業3：変更なし（ツールと画像のみ）

## 0.78 直近の作業（2026-09-27 夜）: 重機レース 第3段階B（パート1の小修正4件＋S字）— CPU の時間切れで全作業を停止

### 状況
- パート1（4件）：完了・確認済み。
- パート2（S字）：泥・砂利とも作った。当たり判定・カメラ・つなぎ目の確認は通った。
- CPU の完走の確認が通らなかった。S字のコースで CPU 27走中3回が時間切れになり、そのうち1回は関門Bの岩で詰まった。
- 夜の指示「S字の確認のどれかが通らなかったら全部の作業を止める」に従い、ここで止めた。作業3（障害物を大きくする案）と作業4（レースUI）は手を付けていない。
- レベル `Lvl_RaceTest` は、泥・砂利とも S字にした状態で保存してある。元に戻す手順は下の「元に戻すとき」を参照。

### パート1：小修正4件（完了）
1. 同点のくじ引き
   - `BP_GS_Race` と `BP_GS_PipeCleaner` に `LotNumbers`（float 配列）と `DecidedByLot`（bool 配列）を追加。関数 `DrawLots` と `MarkLotTies` も追加した。
   - くじはミニゲームの開始時に1回引く（レースは StartGame、下水道管は InitScoring）。
   - 下水道管の `IsBetterThan` は、スコア → 時間 → くじの順で比べる（以前の「番号の小さい方」をくじに置き換え）。
   - レースの時間切れの順位（`ForceFinishRemaining`）は、X → くじの順。X の比較は NearlyEqual（0.5）で、変数 `ForceBestIdx` を追加。
   - レースの最終順位（`BP_GM_RaceTest.FinishMiniGame`）は、合計点 → 最後のレースの着順 → くじの順。
   - `DecidedByLot` は、最終順位をくじで決めたときだけ、同点グループ全員を true にする。MinigameFinalOrder には入れていない。UI もまだ無い。
   - 確認：人間4人が何もしない状態で、各ミニゲーム5回ずつ試した。
     - レースの1位は P4、P1、P2、P4、P2。下水道管の1位は P2、P1、P2、P1、P1。どの回も順位がくじの小さい順と一致した。
     - `by_lot` は、下水道管がすべて true、レースがすべて false。
   - レースの合計点をわざと同点（10,10,10,10）にした試験：最終順位 [4,2,3,1] は最後のレースの着順 [3,1,2,0]+1 と一致した。くじの順（3,1,4,2）ではない。`by_lot` はすべて false。
   - 試験のために書き換えた値は元に戻した。
2. `Lvl_RaceTest` のスタート・ゴール・レーンの線 11本
   - Z スケールを 0 → 0.01 にした（NoCollision はそのまま）。
   - 泥・砂利のゴール線を動かした後も 0.01 のままであることを確認した。マップチェックは 0/0。
3. `M_CleanerRobot`（MI_RobotBody_P1〜P4 の親）
   - Used with Nanite をオンにした。色は変わっていない（スクリーンショットで確認）。
   - この親を使う MI は P1〜P4 の4つだけ。
4. CastFailed に赤い PrintString（画面とログ、10秒）を17か所に付けた。流れは変えていない。
   - `BP_GM_RaceTest`：EventGraph（GS_Race／GameInstance）、ReportResult（GI）、EndRound・EnsurePlayer・SpawnVehicleForPlayer（BP_RacePC）
   - `BP_GoalTrigger`（GS_Race）
   - `BP_RacePC` ×3（GS_Race）
   - `BP_VehicleBase`（PlayerController）
   - `BP_CleanerRobot`（PC、GS_PipeCleaner）
   - `BP_Dirt_Base`（GS）
   - `BP_GM_PipeCleaner`（GS、GI）
   - `WBP_RaceIntro`（GS）
   - 付けていないもの：表示だけのウィジェットの Cast、孤立した CleanerRobot の Cast、重機かどうかを見分けるための Cast。

### パート2：S字（途中で停止）
- ステップ1：新しい BP `/Game/Blueprints/BP_RaceCourse` を作った。
  - 中身：スプライン CenterLine／WallL／WallR、関数 `GetCenterAtX(X)→CenterY, RoadYaw`、`BuildAlong`（スプライン沿いに SplineMesh を並べる）、コンストラクションスクリプト。
  - 4コースに1つずつ置いた：`RaceCourse_Asphalt/Snow/Mud/Gravel`、位置 (0,C,0)、タグは路面名。
- ステップ2：CPU の式を変えた。
  - `BP_VehicleBase` に Course・TargetOffset・CourseCenterY・CourseRoadYaw と `SetTargetOffset` を追加。
  - ハンドル = (CenterY+TargetOffset−Y)×Gain − NormalizeAxis(Yaw−RoadYaw)×Damp。
  - `SetCPU` は TargetOffset = Y − CenterY。`SpawnVehicleForPlayer` がタグで Course を渡す。
  - `BP_AvoidHint` に SafeOffset を追加し、SetTargetOffset を呼ぶようにした。
  - レベルの32個のヒントを SafeOffset = SafeY − C で移した。
- ステップ3：アスファルト・雪の走りを変更前後で比べた（CPU の速さの乱数を 0.9 に固定）。
  - 変更前と変更後の位置の差は最大 670。ただし変更前どうしでも、2回走らせると 388〜576 ずれる。
    - 原因：開始が実時間の瞬間で決まり、最初に動くフレームが 0.1〜0.2 ずれる。それが車どうしの接触で大きくなる。
    - 固定フレームレートでも直らなかった（試して元に戻した）。
  - 代わりに、実機で「式の中身」を確かめた。CPU 17,973 フレームすべてで CenterY が C そのもの、RoadYaw が 0 だった。直線では式が変更前と同じになる。
  - 変更前後の差は、変更前どうしの差と同じ大きさなので、移し方の誤りではないと判断した（→ 朝に確認 1）。
- ステップ4：泥と砂利を S字にした。
  - CenterLine 51点（302 間隔）、壁は中心から ±2425 の平行曲線、SplineMesh 200本（路面・アーチ・左右の壁）。
  - 岩は14個（8個を動かし、6個を複製）。ヒントは3個に減らし、道幅いっぱいの箱を道の向きに回した（残りは削除）。
  - 旧 Road・Wall_L・Wall_R・Arch を削除。ゴール側6個を Y +5000 に動かし、FieldBox を広げた。
- 制限時間：`BP_GS_Race.RaceTimeLimit` を 25 → 35 にした。ほかに書き換えている所は無い（読んでいるのは BeginRaceTimer の Get だけ）。GraceSeconds は変えていない。
- 確認の結果：
  - 当たり判定（`race_s_check.wall_sweep`）：泥・砂利とも合格。
    - 13か所で、車を道の中心から左右の壁へスイープさせた。車の角は、壁の内側の面の 4〜10 手前で止まった（すり抜けなし）。
    - 上にスイープさせると z 1830 でアーチに止まった。
  - カメラ（`cam_probe`、35の姿勢）：泥・砂利とも合格。
    - 壁を背にするとアームが 1200 → 382〜387 に縮み、カメラは壁の面から 24〜29 で止まった。
    - ニアクリップ面の余裕は最小 31。支点からカメラまでの線は、どの姿勢でも壁を通り抜けていない。
    - トレースを止めたのは `BP_RaceCourse`（曲げた壁）自身。
  - つなぎ目：コースの中からのスクリーンショット（直線部と曲がり角）と上からの図で、すき間や光漏れは無かった。
  - CPU の完走：不合格。人間1人・CPU3人で、S字のレースを合計9回（CPU は27走）。時間は GO（CPU が動き出した時点）からの秒数。
    - 泥（石・砂利がまだ直線だったとき）3回：全員完走。GO からの時間は 11.6〜22.4。
    - シリーズ1：砂利 14.1 / 15.8 / 19.2、泥 14.7 / 16.0 / 17.1。
    - シリーズ2：砂利 12.7 / 15.1 / 30.5、泥 17.1 / **時間切れ** / **時間切れ**。
      - P3 は関門Bの左端の岩（8368, 18560）の手前、(7903, 18489) で 6.2秒と 5.5秒止まり、X 7910 まで。P4 は X 9053 まで。
    - シリーズ3：砂利 15.9 / 20.8 / **時間切れ**（X 10927 まで）、泥 13.7 / 15.2 / 30.1。
    - 3回目のレースでは時間切れぎりぎり（33.3 と 33.8、タイマー開始から）もあった。
    - 直線のコース（アスファルト・雪）の CPU は、どれも GO から 24.5 以内に完走した。
  - 考えられる原因（調べただけで、何も直していない）：
    1. 制限時間の中にカウントダウンが入っている。
       - タイマーはカウントダウンの前から減り、CPU が動き出すのはその 3.2秒後。実際に走れるのは 35 − 3.2 = 31.8秒で、時間切れの車はちょうど GO から 31.8 で止められていた。
       - これは S字以前からの仕様。
    2. S字はスタートからゴールまでの道のりが 13195 で、直線の 11600 より 13.8% 長い。遅い CPU は直線でも 24秒台かかるので、S字では 31.8秒ぎりぎりになる。
    3. 関門Bでの詰まり。
       - 設計のシミュレーション（`s_design.py sim`）では、岩との間は最小 565 空くはずだった。
       - 実機では、ヒント3（SafeOffset +1400）で左へ寄り切る前に左端の岩の角に当たった。
       - シミュレーションは1台だけで、速さ一定。3台が同じ SafeOffset に集まって押し合うことと、泥の減速は入っていない。

### 元に戻すとき
- 泥：`Saved/race_course/mud_before_s.json`。砂利：`gravel_before_s.json`。
  - どちらも元の Road・Wall・Arch・ゴール側・岩8個・ヒント8個・FieldBox の位置・スケール・マテリアル・SafeOffset が入っている。
- 変更後の値は `s_items_Mud.json` と `s_items_Gravel.json`。
- S字をやめるだけなら：`RaceCourse_Mud/Gravel` の bBuildMeshes を false にし、`course_place.place_all()` で直線に戻す。そのうえで上の json から削除したアクターを置き直す。

### 作ったツール
- `Tools/Race/course_place.py`
  - `make_s(surf, mat)`：初回は壁のスプラインが 2点に戻されるので、自動で書き直してもう一度組み直す。
- `Tools/Race/course_s_items.py`：S字に合わせてゴール側・岩・ヒント・FieldBox を動かす。
- `Tools/Test/race_s_check.py`
  - レース中に毎フレーム、車の角と壁の内側の面との正確な距離、止まった時間、Z を記録する。
  - `wall_sweep`、`cam_probe`、`auto_series(n)`（盤面から自動でレースを n 回繰り返す）。
- `Tools/Test/pie_status.py`：PIE の状態を1秒ごとに `Saved/race_course/pie_status.txt` に書く（ホストのシェルで待つため）。
- 結果：`Saved/race_course/s_check_g_1..3.json`、`s_check_series3.json`、`traj_*.json`、`shadow_after1.json`。

### 朝に確認してほしいこと
1. アスファルト・雪の変更前後の比較
   - 位置は最大 670 ずれた。ただし、変更前どうしでも 388〜576 ずれるので、差の大きさで「同じ」とは言えない。
   - 代わりに、式の入力が変更前と同じになることを実機の値で確かめて進めた。この判断でよいか。
2. CPU の時間切れの直し方。どれにするか。
   - (a) タイマーをカウントダウンの後から減らし始める（BP_GS_Race の BeginRaceTimer の開始時刻を変える。直線コースにも効く）。
   - (b) 制限時間をさらに延ばす（例 38〜40秒）。
   - (c) 関門Bのヒントを手前に移す、または SafeOffset を +1600 にして、早めに寄せる。
   - (d) S字の横ずれ（5000）を小さくする。
   - 私の案は (a)＋(c)。(a) だけでも、時間切れ3回のうち2回（GO から 31.8 で止められた分）は時間内に入る見込み。ただし関門Bの詰まりは (c) が無いと残る。
3. 岩の向き：S字の岩14個は向きを 0° に揃えた。以前はランダムな向きだった。見た目のためにランダムに戻すか。

### 手を付けていない作業（夜の指示の「全部止める」に従った）
- 作業3（障害物を大きくする案）、作業4（レースUI）、作業5（重機選択画面の調査）、作業6（下水道管の改修の設計案）、作業7（下水道管のUI）、作業8（効果音の場所の調査）、作業9（通しテストプレイ5回）。
- 作業3・5・6・8は変更をしない調査で、S字の結果とは切り離せる。止める決まりを緩めてよければ、すぐに始められる。

### 変更したアセット（作業ごと）
- パート1-1（くじ）：`/Game/Blueprints/BP_GS_Race`、`BP_GM_RaceTest`、`/Game/MiniGames/PipeCleaner/…/BP_GS_PipeCleaner`
- パート1-2（線の Z スケール）：`/Game/Maps/Lvl_RaceTest` の線11本
- パート1-3（Nanite）：`M_CleanerRobot`
- パート1-4（CastFailed のログ）：`BP_GM_RaceTest`、`BP_GoalTrigger`、`BP_RacePC`、`BP_VehicleBase`、`BP_CleanerRobot`、`BP_Dirt_Base`、`BP_GM_PipeCleaner`、`WBP_RaceIntro`
- パート2（S字）
  - 新規：`/Game/Blueprints/BP_RaceCourse`
  - 変更：`BP_VehicleBase`（CPU の式・Course・SetTargetOffset。以前の ShowGoalCelebration の Pawn Ignore も含む）、`BP_GM_RaceTest`（SpawnVehicleForPlayer で Course を渡す）、`BP_AvoidHint`（SafeOffset）、`BP_GS_Race`（RaceTimeLimit 35）
  - レベル `Lvl_RaceTest` の変更
    - RaceCourse を4つ追加
    - ヒント32個の SafeOffset を設定（泥・砂利の分は、その後3個ずつに減らした）
    - 泥・砂利の旧 Road・Wall_L・Wall_R・Arch とヒント5個ずつを削除
    - 岩を6個ずつ追加
    - ゴール側6個・岩・ヒント・Field を移動（前後の座標は `Saved/race_course/s_items_*.json`）
- `Config/DefaultEngine.ini` は、固定フレームレートを試した後、バックアップから元に戻した（差分なし）。

## 0.77 直近の作業（2026-09-26）: 重機レース 第3段階A（S字の設計案のみ、何も作っていない）

- 設計の計算は `Tools/Race/s_design.py`（ホスト側の Python）。
  サブコマンド：`stats`、`lines`（近道の数）、`check`、`robust`（障害物を±100ずらして近道を数え直す）、`sim`（CPU の走り）、`draw`。
  上面図は `Saved/race_course/s_design_Mud.png` と `s_design_Gravel.png`。
- 案の中身：
  - 障害物は岩を14個。関門A（X 4000、道の中心からのずれ d −300〜+2100、1つ目のカーブの内側）に7個、関門B（X 8500、d −2150〜+250、2つ目のカーブの内側）に7個。
  - ヒントは SafeOffset（道の中心からの横のずれ）で持つ。車の中心 X が 800 で −1400、5400 で 0、6400 で +1400 に切り替える。
  - CPU のハンドル = Clamp((CenterY(X)+TargetOffset−Y)×SteerGain − (Yaw−RoadYaw(X))×YawDamp, −1, 1)。
- 懸念：
  - S字の区間は道が長くなり、CPU のゴールまでの時間が約25%延びる。今の制限時間（約25秒）では時間切れが増える見込み。
  - カーブの内側 1800 を通る道筋は半径 1128 になり、最高速のままでは曲がれない（中心線なら 2928）。

## 0.76 直近の作業（2026-09-26）: ゴールした車の当たり判定 ＋ ミニゲームのエラーチェック（調査のみ）

- `BP_VehicleBase::ShowGoalCelebration` の先頭に処理を追加：`GetComponentsByClass(PrimitiveComponent)` → ForEach → `SetCollisionResponseToChannel(Pawn, Ignore)`。
  ゴールした時とタイムアウトの両方の経路がここを通る。ほかのチャンネルは不変。
  - `Tools/Test/race_series.py`：毎フレーム「ゴール済み=Ignore／未ゴール=Block」を検査する。3回×4レースで違反は0件。
  - CPU の時間切れは36回中2回。どちらもふさがれたのではなく、遅くて時間内に届かなかった（1回は位置を記録していないため原因は不明）。
- 重機選択画面のカメラは BP_RaceCamera ではない。タグ `ShowroomCam` の CameraActor で、位置 (1800,−6000,470)、yaw 180、pitch −6、水平画角 90、16:9 固定。
  今回足したものは画角の外で、いちばん近いスタート側のふたで 0.8° 外れている。
- ミニゲームの往復を確かめるツール：`Tools/Test/mini_check.py`（`arm` / `land_minigame` / `set_humans` / `report`）。
  盤面からの往復を13回行い、報酬・音・その後の進行はすべて正常だった。
- 見つかった問題（未修正）：
  - `UDoborokuGameLibrary::GetBoardHumanPlayerCount` が `Clamp(Humans,1,4)` なので、人間0人でも1Pが人間扱いになる。
  - `WBP_RaceInfo` の「3回戦中」が固定の文字で、実際は4レースある。
  - 下水道管の分割画面では、共通の表示が人数分重複する。
  - 同点は番号の若い順で決まるので、全員0点でも1Pが1位の報酬を得る。
  - Map Check：ライン類の DrawScale Z が 0 で11件。
  - `Town_AmbientTraffic` が削除済みの街路5枚を参照している。

## 0.75 直近の作業（2026-09-26）: 重機レース コース改修 第2段階（道幅2倍・アーチ天井など）

- 並べ直し：`Tools/Race/course_widen.py`（`plan()` / `apply()` / `restore()`）。道の内幅 ±2400、中心 Y はアスファルト 0 / 雪 7000 / 泥 14000 / 砂利 26000。
  118アクターを移動。障害物・ヒントの横の位置は2倍、SafeY = 新中心 + (元SafeY − 元中心)×2。FieldBox / GoalBox の Y は 2400。床は Y −3500〜35000。
  移動前の座標は `Saved/race_course/widen_backup.json`。
- 雪だるまの `OscillationRange` 600→1200。インスタンスでは編集不可なので、`BP_MovingObstacle_Snowman` の BP デフォルトを変更。
- 天井：`Ceiling_Asphalt/Mud/Snow/Gravel` を削除。`Arch_<コース>`（SM_RaceArch_1000、X −1600、X スケール 15.1）と、`ArchEndCap_<コース>`（X 13475）・`ArchStartCap_<コース>`（X −1650）を置いた。
  スタート側は開いていたので `StartWall*`（X −1650..−1600、Z 0..800）も追加。コリジョン BlockAll、影なし、マテリアル MI_Wall。
- `M_GoalChecker` の TexCoord VTiling 12→24（MI_GoalChecker と MI_GoalChecker_Snow の2つだけが使う）。
- `BP_GM_RaceTest::ForceFinishRemaining`：先頭に ForLoop を追加。まだゴールしていない車のうち X が最大のもの（`ForceBestVehicle` / `ForceBestX`）を1台ずつ登録し、お祝いを出す。
  そのあとは元の ForEach で入力を止める処理が走る。強制タイムアウトで確認：X 10919 / 9445 / 3000 → FinishOrder [3(既にゴール), 2, 1, 0]。
- 色：`MI_Obstacle_Snowman` の TintColor (0.8,0.22,0.1)→(0.8,0.8,0.8)、`MI_Obstacle_Snow` の TintColor (0.26,0.36,0.58)→(0.55,0.55,0.55)。
  親・岩・ひび割れ・ライトは不変。画面の RGB：雪だるまの体 (243,157,113)→(240,237,235)、雪の障害物 (180,201,226)→(222,224,229)、雪の道 (247,246,245)。
- カメラ（`Tools/Test/race_cam_test.py` を新しい幅とアーチに合わせて更新）：第1段階の対策は保たれている。
  - 壁から200で横を向くと、アームは 1°あたり最大 114.3 縮む（第1段階と同じ）。Y −1000 ではどの向きでも縮まない。
  - アーチまで最小 220。
- 未解決：CPU2（ブルドーザー）が4コースとも時間切れ。先にゴールしてゴールライン上に止まった CPU（同じ車線、SafeY +1800 側）に、ちょうど 702 後ろでふさがれている。
  古い道幅でも同じ仕組みなので既存の不具合の可能性が高い（未確認）。直し方は未決定。
- 人間1人と人間4人で4レースずつ最後まで走行し、ボードへ戻ることを確認。

## 0.74 直近の作業（2026-09-26 深夜）: 重機レース コース改修 第1段階（カメラの壁抜け対策）

仕様書 `Docs/ミニゲーム関連/重機レース/仕様書/RaceCourse_Spec.md`。第0段階の調査結果は同じ日の会話の報告にある（コースは Y=0 アスファルト / 3000 泥 / 6000 雪 / 9000 砂利）。
- `BP_VehicleBase` の SpringArm：`bDoCollisionTest`=true、ProbeSize 12→25（ProbeChannel は元から Camera）。4種の子クラスは SpringArm を上書きしていない。
- Camera チャンネルだけを Ignore にした（他のチャンネルは不変）：`BP_VehicleBase.CollisionBox`（プロファイル名は Pawn→Custom、ObjectType は Pawn のまま）、
  4種の子クラスのコリジョン付きメッシュ（BodyMesh・CabMesh・車輪・ブレード等。これが Block のままだと後ろの重機にカメラが寄る）、
  `BP_RaceObstacle.CollisionBox`、`BP_MovingObstacle_Snowman.CollisionBox`、**`Lvl_RaceTest` に置かれた障害物・雪だるま34個のコンポーネント**
  （レベルのインスタンスが値を保存していて、BP を変えても反映されなかった）。壁・天井・EndWall は Block のまま。
- PIE 確認（`Tools/Test/race_cam_test.py`）：第0段階の4つの状況を含む10通りで、カメラは壁の内側（壁まで 25＝Probe）、ニアプレーンの四隅も壁の内側（最小 22.9）。
  障害物の真後ろ・真横、ほかの重機が 500〜1000 後ろでもアームは 1200 のまま。壁ぞいに滑るときの揺れはなし。壁へ向きを変えると 1°あたり最大 114 縮む（連続的）。
  エディタ最小化のためスクリーンショットは未取得。

## 0.75 直近の作業（2026-09-26 深夜）: クイズ問題25問の内容修正・ルビ統一

- **問題内容の修正**（`DT_QuizQuestions`、ユーザーとの対話で1問ずつレビューして修正）：
  - Q02：選択肢の「水門」→「下水処理場」（水門も"川の水を町に入れない"機能を持ち紛らわしいため、`DT_MajorConstructions`の枠内で統一）。
  - Q03：「川をわたるために人や車が通るものは？」（答えが自明で簡単すぎる）→「橋を作る前に地面の強さや地盤を調べることを何というでしょうか？」（地質調査）に全面差し替え。ユーザーの要望「ゲーム仕様に寄せず実際の土木知識で」を反映。Q12「測量」（高さ・形）とは別工程として区別。
  - Q05：選択肢の「工事」表記の有無が不統一（耐震補強/舗装**工事**/掘削/点検）だったのを全選択肢とも名称のみに統一。ゲーム内表記（`DT_DisasterPreventions`）は一貫して「耐震補強」のみで「耐震工事」という表記はプロジェクト内に存在しないことを確認した上で判断。
  - Q07：選択肢の「ダム」（ダムも水をせき止める機能があり紛らわしい）を除去し、問題文も「門を開けたり閉めたりして水の量を調整する」という水門固有の構造を明示する形に変更。Q06（ダム＝貯水）とテーマが近すぎるという指摘への対応。
  - Q10：旧「地震のあと安全確認をすることは？」（答え=点検、他の点検系問題と重複気味）→「ダムには貯水以外にどんな役割があるか」（答え=電気、水力発電）に全面差し替え。
  - Q16：「土を運ぶために使われる車」（答え=ダンプトラック、選択肢のブルドーザーと紛らわしい）→「荷台に土や砂を積んで、遠くまで運ぶための車」（荷台の有無で区別）。
  - Q21：「土をすくったり穴をほったりする重機」（答え=ショベルカー、同様にブルドーザーと紛らわしい）→一度「うでの先についたバケットで土をすくい」という案を提示したが、ユーザーから「答えを知らないと"うで"の意味を理解できない」との指摘を受け、部品名を使わず動作だけで表現する「土を深くほって、すくいあげることができる重機」に再修正。
  - Q22〜Q25を新規追加（21問→**25問**）：土砂崩れ（Disaster、Q9と同じ4択の正解違い版）／下水処理場の放流先＝川や海（MajorConstruction）／防災の定義（Disaster、選択肢が防災/復興/避難/救助という災害関連語で統一——最初の案「観光/貿易/農業」は簡単すぎると却下）／水門は大雨のとき閉まる（DisasterPrevention）。
- **ルビの見落とし修正**：ユーザー指摘「地震の`震`は小4までで習わないのでルビが必要」を機に、Web検索で学年別漢字配当表を確認（震・盤＝学年配当外、機＝小4、災・害＝小4、策・閉＝小6）。地震（Q05/Q09選択肢/Q22選択肢/Q24）・重機（Q21）・災害（Q22/Q24）・対策（Q24）・閉める/閉まる（Q07/Q25）のルビ抜けを修正。
  Q16の「(にだい)」という丸括弧表記がリッチテキストの`<ruby>`タグ形式になっておらず他の全問題と表示方式が異なっていた（実際のふりがな表示にならない）ため`<ruby text="にだい">荷台</>`に統一。Q22の「くずれて」もQ08/Q18の「崩れる」＋ルビのスタイルに合わせて統一。
- **PIE確認**：タイトル→モード選択→プレイヤー設定→ゲーム開始説明確認→`StartRegularQuiz`→`OnMoveConfirmedGameModeHandler`→`RequestConfirmCellScreen`を繰り返し、全25問のテキストを1問ずつ確認（8問ずつのバッチに分割）。全問`bQuizWidgetOpen=True`で正常表示、シャッフル・ルビとも問題なし。
  - **テスト手法の注意点**：`StartRegularQuiz`/`CloseRegularQuiz`を1回の呼び出し内で20回以上連続して呼び続けると、内部状態（`bQuizWidgetOpen`等）が乱れ、ウィジェットが表示されないまま`bQuizResolved=True`になる現象が発生した（`QuizRemainingPool`が尽きるタイミング付近で起きやすい）。実際のプレイでは起こらない、高速連続テスト特有の副作用。8問程度のバッチに区切り、都度`bQuizWidgetOpen`を確認しながら進めると安定した。

## 0.74 直近の作業（2026-09-26 夜）: 損傷した橋の渡り方（橋の横を泳ぐ）＋損傷後の橋モデル

- **仕様（ユーザー決定）**: 地震で橋が損傷しているあいだ、マス6→7の区間を進む駒は、折れた床の上を通らない。橋の横（カメラ側、橋のローカル +Y に3000）へ寄り、川を泳いで渡り、対岸でルートに戻る。橋がまだ無い場合は今まで通り、ルートの線上を泳ぐ。
- **実装**: `ADoborokuBridge::UpdateDetour`（`Source/doboroku_dev/DoborokuBridge.*`）。駒の BP は毎フレーム `Lerp(MoveStartLocation, MoveTargetLocation)` で位置を置くので、橋アクターが駒の後（`AddTickPrerequisiteActor`）に横のオフセットを足し、向きを進む方向に合わせる。盤面カメラ（プレイヤー0のポーン）は橋の後に動くように設定している。
  - 回り道にするのは、橋の中心線に沿って川をまたぐ区間で、その区間を歩き始めた時点で `ShownState == Damaged` のときだけ。駒が止まるたびに記録を消すので、次の移動では改めて判定する。
  - 寄る・戻るの範囲: `DetourOutStart`（区間の始点から1500）〜`DetourOutEnd`（橋のローカル X −3800）で寄り、`DetourInStart`（+8200）〜区間の終点で戻る。川は橋に対して斜めに流れているので、非対称になっている。
  - 回り道の線上では `SwimZone` の箱の外まで水があるので、回り道中の駒は箱の判定を省き、水深だけで泳ぐかどうかを決める。岸の水の中では、地面に沿って歩いて入る。
- **モデル**: `橋_損傷後.zip` → `/Game/Doboroku/Map/Models/Bridge_Damaged2/SM_DT3D_Bridge_Damaged2`（10000に焼き込み）。`Facility_Bridge.DamagedMesh` の相対位置 z −2560、スケール (1.09, 1.254, 1.09)（両端の床の高さと幅を通常の橋に合わせた）。仮モデル `SM_DT3D_Bridge_Damaged` は元に戻せるよう残してある。
- **PIE 検証**: `Tools/Test/bridge_detour_test.py`（setup→build→damage→cross→report）。
  - マス6→7で、駒が横へ3000寄り、水に入る時点で寄り切っていた（向きは169°＝橋と平行）。
  - 泳いでいるあいだ腰は −160（水面）、上陸後は地面から最大32の高さで歩き、マス7に到着した。
  - 同じ区間を2回目に渡るときも回り道になった。
  - ユーザーは「損傷した橋の上を歩いてしまう」と報告していたが、今回の検証では損傷中は必ず泳いでいた（再現しなかった）。
- 検証中に PIE が一度停止・再開した（ログ 09:36:29）。原因はわからない。今回の変更に PIE を再起動する処理はない。

## 0.73 直近の作業（2026-09-26 深夜）: クイズの正解・不正解の効果音（SourceArt/Audio/QuizSE_UE の仕様書）

- 取り込み：`/Game/Audio/SE/Quiz/SE_Quiz_Correct`（1.79秒）、`SE_Quiz_Wrong`（1.22秒）。どちらもループなし・`SC_SE`。
- 正解の発表 = `BP_DoborokuGameState` の `ResolveQuizResults`（通常クイズ）／`ResolvePostGoalQuizResults`（ゴール後クイズ）。どちらも Blueprint。
  全員の回答がそろったとき（`QuizRevealAfterPause`／`PostGoalRevealAfterPause` の約1秒の間のあと）も、時間切れ（`QuizTimeoutWatcher`／
  `PostGoalQuizTimeoutWatcher`）も同じ関数を通る。関数の先頭の「解決済みなら何もしない」分岐で1問1回に限られる。
- 挟んだ場所（2か所、`Tools/Audio/quiz_se_insert.py`）：既存の For Each Loop（得点を加える方）の Completed と `Call On Quiz Resolved`／
  `Call On Post Goal Quiz Resolved` の間。
  `Set QuizSEAnyCorrect=false` → ForEachLoop（`QuizParticipants`／`PostGoalQuizParticipants`）で `IsPlayerQuizCorrect`／`IsPostGoalQuizCorrect` が
  true なら `Set QuizSEAnyCorrect=true` → Branch(QuizSEAnyCorrect)：Play Sound 2D `SE_Quiz_Correct`（1.0）／`SE_Quiz_Wrong`（Volume Multiplier 0.25、ノードのピン）
  → 元の `Call On ... Resolved`。新しい変数は `BP_DoborokuGameState.QuizSEAnyCorrect`（bool）だけ。得点・判定・順番は変えていない。
- 得点音との関係：`UDoborokuScorePopupWidget` は `IsTurnInputBlocked` が解けるまで待つ（クイズ画面の表示中は `bQuizWidgetVisible` で止まっている）ので、
  得点のポップアップと得点音は画面が閉じてから 0.6 秒後。正解の音（発表の瞬間）とは重ならない（コードで確認。耳では未確認）。
- PIE 確認（`Tools/Test/quiz_se_test.py`、開始説明を開いたまま進行を止めて関数を直接呼ぶ）：人間だけ正解→正解、CPU だけ正解→正解、全員不正解→不正解、
  全員時間切れ（20秒、-1のまま）→不正解、ゴール後の正解・全員不正解→正解・不正解。どれも発表は最後の回答の約1秒後に1回だけで、回答した瞬間には発表されない。
  音そのものは Python から観測できないので、同じ実行線上で分岐を決める `QuizSEAnyCorrect` の値で確認した。`/Game/Doboroku` の Blueprint 35個がエラー・警告なし。

## 0.72 直近の作業（2026-09-26 深夜）: 盤面の効果音（SourceArt/Audio/BoardSE_UE の仕様書）

- 取り込み：`/Game/Audio/SE/Board/`（SE_Board_GameStart / Footsteps / DiceRoll / DiceStop、SE_UI_Button。Looping と SC_SE・SC_UI は仕様書どおり）。
- 既存の実行線に「挟む」形で追加（元の処理の順番は不変、C++ 変更なし）。挟み込みは `Tools/Audio/board_se_insert.py`、毎フレームの確認は `Tools/Audio/se_monitor.py`。
  - 開始音：`WBP_PlayerSetup` の `On Clicked (Btn_ConfirmStart)` の直後（Cast To GameMode の前）。
  - ボタン音：`WBP_TitleScreen`（Btn_Start / ModeNormal / ModeSevenTurn / ModeBack）、`WBP_PlayerSetup`（ConfirmStart 以外の8つ）、`WBP_Result`（PlayAgain / TitleBack）の OnClicked の直後。
    `WBP_Result` の2つだけは直後に OpenLevel するので、Play Sound 2D ではなく **Spawn Sound 2D（Persist Across Level Transition = true）**（2026-09-26 変更）。
    ワールドを持たない AudioComponent になり、レベル切り替えで止まらない（PIE で、押した直後に再生中・長いループ音で切り替え後も再生中を確認）。
    `BP_DoborokuGameMode.OnGameStartExplanationConfirmed`（IsValid 分岐の then の直後）、`OnTileExplanationConfirmed`（先頭。表示中の手番が CPU なら鳴らさない）。
    `BP_DoborokuGameState.SubmitQuizAnswer` / `SubmitPostGoalQuizAnswer`（受理の分岐の then の直後。`Player.IsCPUPlayer` なら鳴らさない）、
    `SubmitConstructionChoice` / `SubmitPreventionChoice`（pending の分岐の then の直後。呼び出し元は人間の UI だけ）。
  - 足音：`BP_PlayerPiece.MoveToCellIndex` の `Set bIsMoving=true` の直後で `FootstepAudio` にループ開始（再生中なら何もしない）、EventGraph の `Set bIsMoving=false` の直後で Stop。
  - サイコロ：`BP_Dice` の `OnDiceRolledHandler`（`Set bRolling=true` の直後）で `DiceRollAudio` にループ開始、`ResolveDiceLanding` の `Set bRolling=false` の直後で Stop → DiceStop。
- PIE 確認：7ターン（人間1）と通常（人間2）。回転・足音のループが状態と毎フレーム一致（人間14回・CPU28回、同時再生は常に1つ）、ミニゲーム往復後も同じ。
  単発の音は Python から観測できない（`au.DumpActiveSounds` はエディタ側のデバイスを見る）ので、実行経路で確認した。耳での確認は未実施。
- 見つけた既存の不具合（未修正・原因特定済み、2026-09-26）：7ターンモードで**最終ラウンドの最後の手番のプレイヤーがミニゲームのマスに止まる**と、
  ミニゲームから戻ったあと進行が止まる。再現：`Tools/Test/repro_final_minigame.py`（`R.go(minigame=True)`、CPU4人・CurrentRound=7・出目2固定で4Pだけミニゲームマス4へ）。
  対照（`minigame=False`）は L_Result に到達する。原因は盤面側：`TakeTurn` の中で `AdvanceTurn`（CurrentTurnIndex=人数）→ `RunRoundEndSequence` →
  `CheckGameEnd`=true → `OnGameEnd`（`TurnResultGameEnded`=true）まで同期で決まるが、GameMode の `WaitGameEndPresentation` は入力ブロック解除を待つ間に、
  到着後のミニゲーム遷移（`OnCellScreenConfirmedGameModeHandler` → `SaveStateForMinigame` → OpenLevel）が先に走る。
  保存にはゲーム終了の状態が含まれず（CurrentRound=7・CurrentTurnIndex=4 だけ）、復帰後は `GetCurrentPlayer`=None のまま
  `ScheduleNextTurn` が何もせず、ゲーム終了もラウンド終了も誰も呼ばない。ミニゲーム側（`ReportResult` / PipeCleaner）は順位と `bMinigameResultPending` だけを書く。

## 0.71 直近の作業（2026-09-26 深夜）: グレードアップ防御の演出／丘の斜面の舗装／WP参照エラー／ミニゲームの人数

- **「災害マスで何も起きない」**：橋をグレードアップしていると、次の災害を1回だけ防ぐ（DT_GradeUps で DefendsAgainstDisaster=1 は橋だけ）。
  `ProcessDisasterCandidate` のグレードアップ防御の5経路が安全ポイントを足すだけで `DisasterDefendedScratch` を立てていなかったため、
  被害も「防いだ」演出も出ず、何も起きないように見えた。各経路の末尾に `Set DisasterDefendedScratch=true` → `Set DisasterDefenderPlayerNumScratch=UpgradedByPlayer` を追加。
  演出側（橋・豪雨・地震の建物）は、自分の施設ではなくグレードアップで防いだときに「グレードアップのおかげ」「グレードアップした施設が守ったよ」を出す。
  PIE で橋のグレードアップ→地震（橋）、橋のグレードアップ→豪雨（内水氾濫）の両方で演出メッセージが出るのを確認。
- **丘の斜面の舗装**：`town_fill.py` の `SLOPE_NEAR_WATER` を 3.0→0.35 にし、Fill を再生成（変更チャンク54、`Fill_09_10` 削除。変更前は
  `town_fill_plan_all.before_slope.json`）。川上流の両岸などで舗装が斜面にかぶらないことを PIE の上空撮影で確認。
- **WP 参照エラー**（`BuiltSwitch_RoadPaving` → `Prop_Work_06R` ほか）：参照される `Prop_Work_06R/06L` を `is_spatially_loaded=False` に。
  `ADoborokuHouseLot` のメッシュ未設定の部品は Cube の仮メッシュ＋非表示にして MapCheck の「NULL StaticMesh」警告を解消。MAP CHECK は 0 エラー
  （残る2警告は `WaterBodyOcean` のメッシュキャッシュで既存のもの）。
- **ミニゲームの人数**：`UDoborokuGameLibrary::GetBoardHumanPlayerCount`（GameInstance の SavedPlayers のうち CPU でない人数）を
  `BP_GM_RaceTest`（`NumHumanPlayers`）と `BP_GM_PipeCleaner`（`GetHumanPlayerCount`）が読む。PIE で人間2人→両ミニゲームとも2人操作を確認。

## 0.70 直近の作業（2026-09-26 夜）: 通しプレイ20回／ミニゲーム結果画面／最終結果の内訳／マップ100区画点検

- **通しプレイの自動運転**（`Tools/Test/autoplay.py`）：エディタ内の Slate tick コールバックが、タイトル→モード選択→開始→開始説明→
  （人間役の）サイコロ・停止・移動確定・マス説明・建設/防災メニュー（`DebugAutoChoose`）・クイズ回答→ミニゲームの開始画面・結果画面の決定→
  最終結果（`L_Result`）までを操作し、90秒進まなければ「停止」として状態を記録する。`batch([dict(mode, humans, skip_minigame, speed, mini_speed)...])`
  で結果画面に着くたびに PIE を止めて次を開始。状況は `Saved/autoplay_status.json`／`autoplay_batch.json`、その回のログのエラーは `errors()`。
  - 通常モード10回・7ターンモード10回（人間0/1人、ミニゲームあり/スキップ）を実行し、**全20回が結果画面まで到達、停止0・エラー0**（盤面5倍速・ミニゲーム2倍速）。
  - 1回目で見つけて直した不具合：(1) `BP_BoardCamera` の BeginPlay で、ミニゲームから戻った直後（まだ Pawn を操作していない）に
    `GetController→SetControlRotation` が空の参照を読んでいた → `IsValid` の分岐を追加。(2) 新しい防災メニューが持ち主 WBP の構築中に
    兄弟ウィジェット（旧 `PadNav`）を親から外し「Array has changed during ranged-for iteration」の Ensure → 外さず非表示にし、`PadNav` はアセットから削除。
  - レースの結果画面は「決定待ち」の仕様（押さないと止まる）。運転役が押すようにした。
- **ミニゲームの結果画面を資料どおりに作り直し**（C++ `UDoborokuMinigameResultBoard`）：`WBP_RaceResult` と `WBP_PipeCleanerResult` は
  「遊び方」の画像の上に `P1 8点` を並べただけの仮画面だった。`Docs/ミニゲーム関連/リザルト画面/リザルト画面.png`（`T_MGResult_BG`）を背景に、
  順位順の4行へ 共通アセットのプレイヤー帯（`T_MGResult_Bar_1P..4P`）・点数・「Nい」を表示。点数は GameState の `Points`（レース）／`PlayerScores`
  （パイプ掃除）を毎フレーム読む。パイプ掃除は同点を時間で順位付けするので `FinalRanks` が矛盾なく使えるときはそれに従う。両 WBP の先頭の子として追加
  （旧背景・文字行は非表示、豆知識の行はそのまま上に出る）。
- **最終結果パネルの内訳を仕様書12.3どおりに**（C++ `UDoborokuResultPanelExtras`、`WBP_PlayerResultPanel` に重ねる）：「獲得コイン」行に所持コイン枚数が出て、
  順位ボーナスがどこにも無く、各行の和が「合計」と合わなかった。パネル画像は変えず、行の見出しを「のこりコイン」に被せ、値を余りコインのポイント（3枚=1、最大3）に、
  ヘッダーに「じゅんい +N」（合計−他の全項目）を表示。`SetResult` が再度走っても崩れないよう、元の `TXT_Coins` は隠して自前の文字で出す。PIE で4人とも和が一致。
- **マップ100区画点検**（`Tools/TerrainGen/map_sweep.py` の `pie_sweep(range(100))`：PIE のカメラを10×10の区画へ順に動かして HighResShot。
  SceneCapture は白飛びして使えない。一覧は `sweep_sheets.py`）。見つけて直したもの：
  - 海の岩（`SeaRock_*`）と岩のフォリッジが真っ白 → 新しい `M_RockSolid`（灰褐色＋上向き面は苔色）を割り当て。ゴール前の舗装に食い込んでいた `SeaRock_5` を削除。
  - ゴール右の岸に高さ約2000の丘があり、舗装（`Fill_*`）がその上にかぶさっていた → 地形をならし（変更前 `goal_mound_backup.json`）、`ground_all.json` の該当部分を更新し、
    `Fill` のチャンク 01_00/01_01/02_00/02_01 を再生成。
  - 陸上・舗装・川の中にあったフォリッジの岩10個を削除（川面の明るい楕円は水面下の岩だった）。
  - 北の森の枯れ木 `FT_Tree_07` 455本のうち8割を `FT_Tree_01/02` に置き換え（元の位置は `deadtree_backup.json`）。
  - 支流が舗装の真ん中から丸い端で突然始まっていた → 暗渠の吐き口（`Tools/TerrainGen/culvert_head.py`、`Culvert_*`：頭壁・暗い開口・袖壁・天井スラブ）。
  - ゴール周辺・海沿い・川沿いの何も無い広い舗装 → ポケットパーク11か所（`plan_plazas.py`→`build_plazas.py`、`Plaza_NN_*`：芝生・テーブル・ベンチ・植え込み、
    ゲームカメラの視界（マスの南）では木を置かない）。
  - 未対応：丘の斜面にかぶさった舗装（川上流の両岸など、既知）、海の水際が段々に見える所、北の丘のもや。
- 仕様書 §7.1 にも改訂（2026-09-26、グレードアップは完成した施設からいつでも）を追記。

## 0.69 直近の作業（2026-09-26 夜）: BGM・効果音／新しい建設・防災メニュー（MasuMenu v1.0）／高層ビル差し替え／マスの台座

- **BGM・効果音（C++ `UDoborokuAudioDirector`、GameInstanceSubsystem＋FTickableGameObject）**：これまでタイトル・盤面・ミニゲームのBGMはどこからも鳴っていなかった。
  レベルと GameState を毎フレーム見て曲を選び、クロスフェードする。`Doboroku_Main`＝`GameState.ActiveTurnOrder`/`TurnOrderPlayers` が空なら `T_BGM_Title`、
  それ以外は `T_BGM_Map`。`Lvl_RaceTest`/`Lvl_PipeCleaner`＝`レースゲームBGM`（アセットを looping=True に変更）、結果（`ResultActive`/`bResultsFinalized`）で
  `ミニゲーム結果発表_BGM`。`L_Result` は従来どおり `BP_ResultGameMode` が鳴らす（このサブシステムは何もしない）。
  効果音：得点ポップアップ（`UDoborokuScorePopupWidget`、増えたとき）とパイプ掃除の得点で `得点音`、ミニゲーム開始で `レースゲーム_開始ボタン`、レースのゴールで `レースゴール`。
  豪雨の演出中は `Rain_Heavy_Ext_Cue`（`ADoborokuRainDisaster::SetRain` から `SetRainAmbient`）。PIE で タイトル→盤面→豪雨（雨音あり→止まる）→パイプ掃除→結果ジングル→盤面 を確認。
- **仕様書**：`Docs/土木すごろく_ゲーム仕様書_確定版_v1.0.md` の冒頭に「改訂履歴」を追加し、§4.1（席順）・§4.4/§7.5（ゴール後クイズ上限なし）・§10.4/§11.1（防災成功＋2）に【変更】を追記。
  さらに 2026-09-26 合意の §7.1 変更（完成した施設は他が未完成でもグレードアップ可、1回に1つ）も実装した（下記）。
- **ガラス高層ビル6棟を差し替え**（`Tools/TerrainGen/tower_swap2.py`、元の値は `tower_swap2_backup.json`、`undo()` で戻る）：`Town_Bld_01/02/04/06/10/12` を Tripo の中層建物に。
  道路の方を向け、道路・家・敷地・公園・木と重ならない最大の大きさ（0.6〜1.0）と位置（最大1600移動）を探索。04・06 は 0.65 と小さめ。PIE で見た目確認済み。
  現在のガラスタワー自体が隣の建物や木に食い込んでいた所もあった。
- **マスが芝にはみ出す所に舗装の台座**（`Tools/TerrainGen/cell_pads.py`、アクター `CellPad_*`、フォルダ Board/CellPads）：マスの外周直下にレイを落として芝（Landscape）が出る
  マス 1・5・14・15・19・20・21・22 に、歩道と同じタイル（`M_Tile_1_Dark`）の円盤（半径1480、STARTは4500角）を敷いた。舗装前の区間（START・マス5）は砂利の台座 `CellPad_NN_Dirt` を
  `BuiltSwitch_RoadPaving.HideWhenBuilt`、タイルの台座を `ShowWhenBuilt` に追加（道路舗装で切り替わる）。敷設後、同じレイ検査で芝の突き抜け 0。
- **建設マス・防災マスのメニューを MasuMenu v1.0 に作り直した**（`SourceArt/UI/MasuMenu/` に資料一式を展開。依頼文①②）
  - C++ `Source/doboroku_dev/DoborokuMasuMenu.*`：共通の行 `UDoborokuOptionRow`（`/Game/UI/Common/WBP_OptionRow`）、`UDoborokuPlayerPanel`（`WBP_PlayerPanel`）、
    `UDoborokuWarningBar`（`WBP_WarningBar`）、画面 `UDoborokuBuildMenu`（`/Game/UI/BuildMenu/WBP_BuildMenu`）・`UDoborokuDisasterMenu`（`/Game/UI/DisasterMenu/WBP_DisasterMenu`）。
    Enum `EOptionRowState/EOptionRowMark/EOptionRowTagStyle/EFacilityState`、行構造体 `FBuildOption`/`FDisasterOption`（C++）と DataTable `DT_BuildOptions`/`DT_DisasterOptions`（CSV 取り込み）。
    テクスチャ35枚は付属スクリプトで `/Game/UI/Common/Textures/` に取り込み（「完了: 35/35」、サイズエラーなし）。
  - 座標・サイズ・色・文字サイズは仕様書の表どおり。背景は `Img_Dim`（黒55%）のみ、テクスチャは半分のサイズで Draw As Image、メニュー表示中は名前に "HUD" を含む常時表示ウィジェットを Collapsed、
    入力モードは開くとき UI Only、閉じたら Game And UI。上下（十字キー・スティック・W/S・矢印）で選べる行と「何もしない」だけを移動、A/Enter/Space で決定、マウスのホバー・クリックも可。
  - ゲームへの組み込み：`WBP_ConstructionChoice` の旧 `ConstructionMenu`（`UDoborokuConstructionMenuWidget`）と `WBP_DisasterPreventionChoice` の旧 `DisasterMenu` を外し、
    それぞれ `WBP_BuildMenu`/`WBP_DisasterMenu` を `MasuMenu` という名前で追加。GameMode の開閉の流れは変えていない（`bBindToGame` で GameState から Setup し、決定は
    `SubmitConstructionChoice` / `SubmitPreventionChoice` を呼んで持ち主の WBP を閉じる）。旧 C++ クラスは残してある（未使用）。
    （追記 2026-09-26 19:45：`WBP_DisasterPreventionChoice` には旧 `DisasterMenu`（`UDoborokuDisasterMenuWidget`）が保存後も残っていて、
    `MasuMenu` と互いの兄弟を非表示にし合っていた（構築順で MasuMenu が後なので動いてはいた）。旧 `DisasterMenu` を削除して保存し、Root は `BG`＋`MasuMenu` のみ。
    PIE で防災マスのメニューが MasuMenu で開くことを確認。続けて未使用の旧クラス `DoborokuDisasterMenuWidget.*` と取り込みスクリプト
    `Tools/UI/import_disaster_menu.py` を `Saved/RemovedCode/2026-09-26_DisasterMenuWidget/` へ退避（ビルド成功を確認）、
    旧テクスチャ `/Game/Doboroku/UI/DisasterMenu/`（19枚、参照なし、元PNGは `UI_DisasterMenu.zip` に残る）を削除。
    同じPIEで修復・点検も実操作で確認：豪雨で「市街地の浸水」→ 防災メニューの5行目に「市街地の浸水の修復」→ A で コイン−2・安全+1・被害解除。
    橋＋防災4種完成・被害なし → 4行「かんせいずみ」＋「点検」→ A で コイン−1・安全+1・InspectionCount+1（点検演出へ）。）
    （追記：`GetDamageRepairOptionInfo`／`GetInspectOptionInfo`／`GetPreventionBuildOptionInfo` が、`PreventionChoicePlayer` 未設定時に
    `Get Coins` を読んで「アクセスはありません」のランタイムエラーを出していた（純粋ノードの AND は短絡しない）。3関数とも `Get Coins` を
    新しい C++ `UDoborokuGameLibrary::GetPlayerCoinsSafe(Player)`（None なら0）に置き換え。PIE で未設定時にエラー0、設定時の選択可否が従来どおりを確認。）
    （追記：修復6種・点検の専用アイコンを作成。`Tools/UI/make_repair_icons.ps1`＋`RepairIcons.cs`（System.Drawing で合成）→ `SourceArt/UI/RepairIcons/` →
    `/Game/UI/Common/Textures/T_Icon_Repair_{Dam,UrbanFlood,Sewage,Landslide,Bridge,Building}` と `T_Icon_Inspect`（各 `_Disabled` 付き、既存アイコンと同じ UI/ミップなし設定）。
    修復＝関係施設の絵＋右下にスパナとハンマーのオレンジのバッジ、点検＝楕円枠の中を空と丘に描き直してチェック表と虫めがね＋緑のチェックバッジ。
    `_Disabled` は T_Icon_Levee→_Disabled の画素から当てはめた変換（R≈0.77×輝度＋0.14×元色）で作るので既存の無効表示とそろう。
    `DoborokuMasuMenu.cpp` の `MMRepairs` と点検行の画像名を差し替え。PIE で修復5行（1行はコイン不足で灰色）と点検行の表示を確認。
    修復で行が増えて `Layout()` が行を縮小（上辺中央を軸）したとき、▶カーソルが x=290・高さ+12 の固定のままで左下にずれていた →
    `UDoborokuMasuMenu::RowScale` を保存し、カーソルを縮小後の行の左端・縦中央に合わせて大きさも縮める（縮小なしなら従来と同じ位置）。PIE の9行表示で確認。）
  - 建設：1つのリストで「未完成→建設」「完成→グレードアップ」「強化済み→グレードアップずみ（灰色）」。グレードアップを選んだときは `bConstructionUpgradeMode` をその行に合わせてから Submit する。
    ルール側も合わせて、`UpgradeMajorConstruction` の「主要建設物がすべて完成」条件を外した（AND の B を true に固定）。CPU は `HandleConstructionCell` の CPU 分岐を
    新しい `UDoborokuGameLibrary::CPUConstructionTurn`（建設とグレードアップの支払える候補からランダムに1つ、CPU 行動結果 Kind 1/2/6 を記録）に付け替えた。
  - 防災：仕様書どおり防災建設4行（鍵＋「橋ができてから」、「かんせいずみ」）。仕様書の要確認#1（修復・点検）は、ゲーム仕様書7.2の行動が消えないよう、
    ルールが提示するときだけ修復行（関係する施設のアイコン）と点検行を下に追加している（行が多いときは間隔を詰めて縮小）。
  - モック C・D・E（建設）、A・B・C（防災）は `UDoborokuMasuMenu::OpenMasuMenuMock(World, bBuild, "C")` で開ける（テスト用。`/Game/UI/*/Test/WBP_*_Mock*` は
    エディタのプレビュー用）。PIE を 1914×994 の別ウィンドウで撮って `3_Tools/crop_content.py`（Content の16:9部分を切り出して1920×1080に）→ `compare_screenshot.py` で比較。
    画像部品はモックと完全一致。差が出たのは選択肢名の文字だけ（丸ゴシック体が無く BIZ UDゴシック Bold で代用しているため）。
  - 実プレイで 1P が建設マスに止まり、十字キー下→A で堤防を建設（コイン3→0）、メニューが閉じて HUD が戻ることを確認。
  - 自動テスト用に `DebugAutoChoose()`（ランダムに選べる行を決定）がある。

## 0.68 直近の作業（2026-09-26）: 結果BGMのループ／橋の上の濁流／NPC車の挙動と接触／デバッグ表示の二重表示

- **結果BGM**：`T_BGM_Result` を `looping=True` にして保存。
- **橋の上の濁流（豪雨・川の氾濫）**：濁流の水面 `Flood_RiverSurge`（`SM_FloodRiver`）は z=190 の平面で、橋の路面（z≈40、
  `SM_DT3D_Bridge_Normal` をレイで実測。半幅≈1850・半長≈5450）より上にあった。`Tools/TerrainGen/flood_build.py` の
  `build_river_mesh()` で、橋の周りだけ水面を z=−60 まで沈め（橋の幅+150 の内側は完全に、そこから川沿いに1200・橋の長さ方向に1000で
  190 へ戻す）、濁流が橋の下を流れるようにした（`BRIDGE_*` 定数、`_surface_z`）。PIE で橋を建設→氾濫させて、路面が乾いていることを確認。
- **NPC車（`ADoborokuAmbientTraffic`、C++）**
  - 「とんでもない挙動」の原因：道路網を「タイル同士の距離 < 1850 ならつながる」で作っていたので、交差点の扇形タイル・すき間埋め・
    重複タイル（`062`/`062g` など）が密集し、1点から最大9本の枝が出ていた。「来た道以外ならどれでも」選ぶので、真後ろに近い枝を選ぶと
    Uターン用の大きな弧でくるくる回っていた。→ 900未満の点を1つの交差点にまとめ（198タイル→178点）、110°を超えて折り返す枝は行き止まり以外では選ばない。
  - 接触：前方41°の円錐内しか見ていなかった。→ 各車の先2600の経路をサンプルし、車体を実寸の箱（`GetActorBounds` の実測、余裕 前後150・左右40）
    で重ねて判定。重なる所へ先に着く車が通り、もう一方は `StopGap`(250) 手前で止まる（決定はその2台の経路が離れるまで固定）。
    最後の安全策として、他の車の車体に重なる位置へは絶対に進まない。全員が互いに待つ輪になったら、番号の小さい車から進む。
  - 車線を片側 330→380 に（最大幅633の車どうしが中心間660だとすき間約30しかなかった）。
  - 向き：320先の点ではなく「通ってきた軌跡上の車体後部→これからの経路上の車体前部」の方向にし、毎秒200°で制限。
  - 検証（PIE、3倍速で約3分×2回、毎フレーム記録）：車体の重なり 0、瞬間移動 0、立ち往生は最長2.5秒（譲り合い）、向きの変化は毎秒200°以内
    （修正前は1フレーム最大56°）。進行方向と車体の向きのずれが30°を超えたのは全体の0.1%（行き止まりのUターンの瞬間のみ）。
- **デバッグ表示（左上）が2つ出る**：`WBP_DebugHUD` の `RootCanvas` に同じ `BG` が**2回登録されていた**（スロットが2つ、片方は (0,0)、片方は (0,300)）。
  `get_hierarchy` では1つにしか見えず、`find_object(...RootCanvas).get_children_count()` が 2 を返すことで判明。全スロットを外して
  `add_child_to_canvas(BG)` で (0,300)・自動サイズの1つだけに登録し直した。
  - あわせて、既定を非表示に（`GameState.bDebugHUDVisible` 既定 false）。Tab を押すと設定パネルと一緒に表示、もう一度で非表示（Tab の処理は元からそうなっていた）。
  - Tick がウィジェット**自身**を Collapsed にしていたため、一度消えると Tick が止まり、Tab でも二度と出てこなかった。表示・非表示の対象を中の `BG` に変更
    （表示時は HitTestInvisible でクリックを邪魔しない）。PIE で Tab→表示1つ／Tab→非表示／Tab→再表示 を確認。

## 0.67 直近の作業（2026-09-26）: 住民をマスの近くへ／水門の吹き出し／橋の吹き出しをルビ版へ

- **住民の配置を「駒が通るマスの近く」に作り直した**（ユーザー指示：建設場所の近くである必要はない）。
  `Tools/NPC/ring_dump.py`（エディタ：各マスの周囲の輪 1900〜3600・15°おきの地面高さ）→ `python plan_npc.py`（ホスト：
  道路・車線・駒の歩道・水・建物/小物/駐車車両/木（余白300）を避け、ルートから1500以上、マスの南側＝カメラと駒の間は避ける）→
  `place_npc.apply_plan()`（計画にない `Resident_*` は削除）。17人：`Resident_Levee`（マス7）、`Resident_WaterGate`（マス9の北東）、
  `Resident_C<マス番号>_*`（1・3・6・8・11・14・18・20・22・24・26）。歩く人はマスの周りの弧を往復する。
  東側のマス2・4・5は、車道・駒の歩道・駐車場で空きが無く、近くのマス（3・6）に回した。
- **水門の吹き出し**：`Docs/マップ/建設マス/水門/水門建設前.png`・`水門建設後.png` を `T_WaterGateBubble_Before/After` に取り込み、
  `Bubble_WaterGate`（`ADoborokuFacilityBubble`、話し手 `Resident_WaterGate`）を追加。
  C++：`ADoborokuFacilityBubble` に `StateArray`（既定 MajorConstructionStates）を追加し、水門は `DisasterPreventionStates[2]` を読む。
  水門そのものはマス9の西だが、西側には空き地が無いので話し手はマス9の北東（`PieceRange` 4500）。
- **橋の吹き出しをルビ版に差し替え**：`Docs/マップ/建設マス/橋/橋建設前1.png`・`橋建設済み1.png`・`橋実装後_災害1.png` は
  **透明ではなくRGB画像**（前・災害はチェッカー柄、建設済みは黒背景が焼き込み）だったので、`Tools/UI/key_checker_bubble.py`
  （縁取りの彩度の高い線を壁として、外側を透明化）で切り抜き、`Saved/BubbleImages/` 経由で `T_BridgeBubble_*` に上書き取り込み。
- 堤防・水門の吹き出しの「完成後」セリフの表示時間 `AfterTime` を 12→90 秒にした（12秒では演出が終わった時点で切れていて、
  次の駒が近くを歩くまでに消えていたため）。堤防の `PieceRange` は 3500（橋を渡る間の橋の吹き出しと重ならないように）。
- PIE 確認：6→7 で新しい橋の吹き出し、7→8 で堤防、8→10 で水門（建設前）、水門を建てた後に 8→10 で完成後の吹き出し。
  マス1・3・11・22 付近の住民がゲームの視点で見えること。

## 0.67 直近の作業（2026-09-26）: 結果画面のBGMで「CallFunc_SpawnSound2D_ReturnValue … アクセスはありません」エラー

- 症状：`L_Result` を開くたびに `BP_ResultGameMode` の `Fade In` ノードでランタイムエラー。結果BGMも鳴っていなかった。
- 原因1：BeginPlay が `GameInstance.CurrentBGM` を `Spawn Sound 2D` に渡していたが、`CurrentBGM` に値を入れる処理がプロジェクトのどこにも無い（初期値も空）。音源が空だと `Spawn Sound 2D` は None を返し、`Fade In` が None を読んでいた。
- 原因2：`Spawn Sound 2D` の `VolumeMultiplier` が 0.0 だった。`Fade In` は「VolumeMultiplier × FadeVolumeLevel(0.5)」まで上げるので、0 だと無音のまま止まる。
- 修正（`BP_ResultGameMode` EventGraph）：`Cast To BP_DoborokuGameInstance` → `Branch(IsValid(CurrentBGM))`、空なら `Set CurrentBGM = T_BGM_Result` → `Spawn Sound 2D`（VolumeMultiplier 1.0）→ `Branch(IsValid(ReturnValue))` → `Fade In`／無効ならそのまま `Set Actor Hidden In Game` へ。
- 確認（PIE）：`L_Result` を開いてエラーなし、`T_BGM_Result` が再生中。
- 未対応：`T_BGM_Result` はループしない（約90秒）。タイトル／マップの BGM（`T_BGM_Title` / `T_BGM_Map`）はどこからも再生されていない（BGMの仕組みは作りかけ）。

## 0.66 直近の作業（2026-09-26）: 町の住民NPC（15人）と堤防の担当NPC

> **注意（2026-09-26 別セッションが復元）：この節は、別セッションの HANDOFF 書き込み事故で消えた後、表示済みだった先頭部分だけを復元したもの。以降の内容（配置・堤防担当NPC・確認結果など）は欠落している。§0.66 を書いたセッションで書き直すこと。**

- 仕様：`Docs/マップ/建設マス/堤防/Doboroku_Levee_UE_Implementation_Guide_Fixed_NPC.md`（固定担当NPC方式、町に約15人）。
  ユーザー決定：普段の住民は一部だけ歩道を歩く／担当NPCは堤防だけ（道路舗装は車のまま）／大きさは駒と同じくらい。
- 素材：`Docs/NPC/アニメーション` の Mixamo FBX（メッシュ入り）8人分を `/Game/Doboroku/NPC/<Girl|Boy|Woman|Man|Man2|OldWoman|OldWoman2|OldMan>/`
  に取り込み（`Tools/NPC/import_npc.py`。1本目をメッシュ＋骨、残りを同じ骨のアニメとして）。アニメ名は `A_<id>_<Idle|Talk|Walk|Sit|...>`。
  歩きアニメは腰（hips）が前へ進むルートモーション入りだったので、`Tools/NPC/inplace_walk.py` でその場歩きに直した（歩幅速度 1.2〜1.5m/s）。
  マテリアルは駒と同じ設定（`AmbientColor` 0、`EmissiveColorMap`＝ディフューズ、`EmissiveColorMapWeight` 1、`EmissiveColor` 100）。
- C++ `ADoborokuResidentNPC`（`Source/doboroku_dev/DoborokuResidentNPC.*`）：モード Stand / Chat / Sit / Walk。`ABP_ResultBlend` でアニメをクロスフェード。
  歩行は `Waypoints` を往復、地面は「ウェイポイントの舗装高さ ±（+90/−250）」の範囲の面だけを採用（ベンチや植木鉢に乗らない）、
  前に人や駒がいれば待ち、2秒ふさがれたら引き返す。`SetSpeaking(true)` の間はカメラの方を向いて会話アニメ。
- `ADoborokuFacilityBubble`：吹き出しを出している間、話し手が `ADoborokuResidentNPC` なら `SetSpeaking` を呼ぶ。
- （2026-09-26 夜に `Docs/AI開発メモリ_引継ぎ用.md` §53 から復元した後半）
  - 担当NPCは堤防だけ（`Resident_Levee`、`Bubble_Levee` の `Speaker`）。道路舗装・橋は吹き出しの内容が車の話なので車が話す。
    下水処理場・ダムの吹き出し画像が届いたら、`ADoborokuFacilityBubble` を置いて `Speaker` に Stand の住民を指定するだけでよい。
  - 住民の配置は §0.67 で「駒が通るマスの近く」に全面的に置き直した（`Tools/NPC/ring_dump.py` → `python plan_npc.py` → `place_npc.apply_plan()`）。
  - 既知の問題：顔・髪・服の背面や側面のまだら模様は Tripo のテクスチャ自体に描かれている（UV・法線・影・マテリアルは問題なし）。
  - PIE 確認：住民の待機・会話・座り・歩行、吹き出しを出している間の会話アニメ、堤防の吹き出し（7→8）。

## 0.65 直近の作業（2026-09-26）: クイズの問題文の左端がパネルの縁にめり込む

- 原因：問題文 `TXT_Question` の左端が、パネル画像の白い問題欄の縁とぴったり同じ位置にあった（余白 0）。2行になる長い問題（Q02・Q10 など35〜36文字）では、1行目が欄の幅いっぱいまで広がるので、左上の角の丸みにめり込んで見えた。
- 修正：`WBP_Quiz` と `WBP_PostGoalQuiz2` の `TXT_Question` のスロットに、左右の余白 40 を足した。
- 続けて依頼された対応：2行になったときの2行目が選択肢に少しかかっていた。上の余白を -8（16 上へ）にし、行間 `line_height_percentage` を 0.92 にした。スロットの余白は現在 (40,-8,40,0)。
- PIE で確認：
  - 通常クイズ：最も長い Q10 と短い Q16 を表示した。
  - ゴール後クイズ：1P をゴール済みにして `RunPostGoalQuizPhase` で実際に出題させた。
  - どちらも、左右が白い欄の内側に収まり、2行目と選択肢の間に隙間がある。ふりがなも欄の内側に入っている。

## 0.64 直近の作業（2026-09-26）: 結果画面の抜け／ゴール後クイズのタイマー／ミニゲームのランダム化／浸水演出の作り直し

1. **結果画面で2位・4位の枠がデバッグ用の初期値（1P／385点）のまま、台座にキャラもいなかった**
   - ログに `Attempted to set an invalid index on array ScratchResultData [4/3]` と `[6/3]` があった。
   - 原因：`GameState::SaveStateForMinigame` が、GameInstance の `SavedPlayers`・`SavedTurnOrderNumbers`・`SavedActiveTurnOrderNumbers` を空にせずに追加していた。ミニゲームを2回往復すると `TurnOrderPlayers` が8人分（同じ人が2回ずつ）になる。その結果、順位が 1・3・5・7 になり、5位・7位は書き込めず、2位・4位の枠が空いた。2回目以降の復帰では、同じ人が1ラウンドに2回手番を持っていた可能性もある。
   - 修正：保存の前に3つの配列を `Array_Clear` で空にした。`FindPlayerInArrayByNumber` も、先頭でスクラッチ変数を空にするようにした（見つからないときに前回の結果を返していた）。
   - PIE で確認：2回往復した後も4人のまま、順位は 1〜4。
2. **ゴール後クイズのタイマーが問題文と重なる**：`WBP_PostGoalQuiz2.TimerBorder` の縦位置が 0.365〜0.59 に下がっていた。通常クイズと同じ 0.28〜0.505 に戻した。PIE で確認済み。
3. **ミニゲームのランダム化**
   - それまでは常に `Lvl_RaceTest` を開いていた。新しい `UDoborokuGameLibrary::PickMinigameLevel()` がレースとパイプ掃除（`/Game/MiniGames/PipeCleaner/Maps/Lvl_PipeCleaner`）から選ぶ。直前と同じものは選ばないので、2種では交互になる。直前の選択は静的変数に持つ。
   - `GameMode.EventGraph` の `Delay → OpenLevel` の間に、このノードを挟んだ。
   - PIE で確認：CPU だけで4マス目に止め、パイプ掃除が開いた。そのまま時間切れまで進めると盤面に戻り、ボーナス 3/2/1/0 が付いて次の手番へ進んだ。
   - あわせて、デバッグの「ミニゲームスキップ」の既定を OFF にした（ユーザー決定）。`GameState.bDebugSkipMinigame` と `WBP_DebugSettings.CheckBox_SkipMinigame` の両方を変更した。左上のデバッグ文字列（`bDebugHUDVisible`）は既定 ON のまま。
4. **豪雨「町が水びたし」（被害1）の演出を作り直した**
   - 旧：ベージュの平面が下からせり上がるだけ。砂に見え、縁はぼかした楕円だった。
   - 新：川の東岸 `CityBreach`(2600,7000) から濁流が越水し、町へ広がっていく。
     - `Flood_City` は z=110 の1枚の平面（27000×16000）で、新しいマテリアル `/Game/Doboroku/Map/Disaster/M_CityFlood`（`Tools/TerrainGen/city_flood_build.py`）を使う。
     - マテリアルの内容：`Reveal` は決壊地点からの半径（UU）。前縁は波打ち、泡が立つ。水深（SceneDepth − PixelDepth）で、建物・縁石・坂に沿った柔らかい水際になり、浅い所は泡立つ。決壊地点から離れる向きの流れ（2相フローマップで、時間がたっても筋が伸びない）、雨の波紋、低い角度で見たときの灰色の照り返しも入れた。
   - C++（`ADoborokuRainDisaster`, `Rain|CityFlood`）：
     - 岸を映すカメラ `CityCameraStart` から、Views[1] のカメラへ引いていく。
     - 岸に茶色のしぶき（`SpawnPuff`）を出す。
     - 木箱・パレット・樽・タイヤ・段ボール・丸太 18個を、NPC 車の道路タイルの上に浮かべて漂わせる。
     - 浸水域の NPC 車は止まって揺れる（`ADoborokuAmbientTraffic::FloodCenter/FloodRadius`）。
     - 雨の間だけ水の明るさを `CityRainDim`(0.3) 倍にする。晴れているときの基準は Brightness 1200。
   - `Disaster_Rain.Views[1].RiseHeight` を 420 から 60 にした。修復のときは、水が決壊地点へ引いていく。
   - PIE で、雨の中と晴れた後の両方を確認した。

## 0.60 直近の作業（2026-09-26）: CPU倍速を1.5〜2.0倍でプレイヤーが選べるように

- Tabパネルの行を「CPU 倍速 ☑ [スライダー] 数値」に変更（`WBP_DebugSettings.Row_CPUFast`）。チェックでオン/オフ、スライダーで 1.5〜2.0（0.1刻み、初期値1.5）。
- スライダーは C++ の `UDoborokuCPUFastSlider`（`DoborokuCPUFastMode.*`）。`UDoborokuCPUFastMode::CPUSpeedScale` を書き換え、同じ行の `Value_CPUFast` に数値を出す。BP側の配線はない。
- CPUの手番中にスライダーを動かすと、その場で速さが変わる（`UpdateCPUFastMode` は目標値が変わったときに掛け直す）。
- PIE確認: 2.0に設定すると、CPUの手番（2P〜4P）で 2.0、クイズ画面で 1.0。

## 0.59 直近の作業（2026-09-26）: Tabの詳細パネルに「CPU 1.5倍速」

デバッグや時間短縮のためのモード。オンにすると、CPUの手番の間だけ世界の時間を1.5倍速にする（global time dilation）。
- 速くなるもの: サイコロ、歩行、演出、Blueprint の Delay など。すべて同じ比率で速くなるので、互いのタイミングはずれない。
- 通常速度のままにするもの: 人間の手番、クイズ画面が出ている間（`bQuizWidgetVisible`）、ゴール後クイズ（`bPostGoalQuizPending`/`Queued`）。クイズは人間もCPUの手番中に答えるため。
- 設定の保存先: `UDoborokuCPUFastMode`（GameInstanceSubsystem、`Source/doboroku_dev/DoborokuCPUFastMode.*`）。セッション中はミニゲームから戻っても残る。
- 時間の切り替え: `UDoborokuDiceTurnWidget::UpdateCPUFastMode` が毎フレーム行う。CPUのマス説明を自動で閉じるタイマーも同じ倍率で進める。
- パネルの行: `WBP_DebugSettings` の `Row_CPUFast`（ミニゲームスキップの下）。チェックボックスはC++の `UDoborokuCPUFastCheckBox` で、BP側の配線はない。
- PIE確認（1P人間＋CPU3人）: CPUの手番で1.5、クイズ画面が出た瞬間に1.0、クイズの後のCPU手番で再び1.5、1Pの手番で1.0。

## 0.63 直近の作業（2026-09-26）: 「GameStartExplanationWidgetRef の読み取り…アクセスはありません」エラー

- 原因：`ShowGameStartExplanation` は「`bGameStartExplanationActive=true` → カメラ移動 → `RetriggerableDelay(ExplanationCameraPanTime)` → 画面を作る」の順だった。待ち時間の間はフラグが立っているのに画面がまだ無い。そこで A／Space（`BP_BoardCamera` の決定チェーン）が押されると、`OnGameStartExplanationConfirmed` が空の参照に `RemoveFromParent` を呼んでいた。そのままゲームが始まり、あとから説明画面だけが出て残る状態にもなっていた。
- 修正：`OnGameStartExplanationConfirmed` の先頭に `Branch(IsValid(GameStartExplanationWidgetRef))` を入れた。画面が出る前の決定は無視する。
- PIE で確認：開始直後に確定を呼ぶと無視され（フラグは True のまま、参照は None）、画面が出てから確定すると閉じてフラグが False になる。エラーは出ない。

## 0.62 直近の作業（2026-09-26）: 重機レースの開始画面で進めない

- 原因：開始画面 `/Game/UI/WBP_RaceIntro` には、コントローラー用の `PadNav`（`UDoborokuPadMenuWidget`）が埋め込まれている。これが決定キー（A／Enter／Space）を消費し、画面上の `BtnStart` の `OnClicked` を呼ぶ。しかし `BtnStart` には何も繋がっていなかった。本来画面を閉じる経路（`BP_RacePC` の `IA_Confirm` → `BP_GS_Race.CloseIntro`）まで決定キーが届かず、進めなくなっていた。§0.49 のコントローラー対応で `PadNav` を埋め込んだときからの不具合。
- 修正：`BtnStart` の OnClicked に「GetGameState → Cast To BP_GS_Race → IntroActive なら CloseIntro」を追加した。マウスのクリックでも閉じられる。
- PIE で確認：盤面からの実際の遷移経路（`OnMinigameStartedHandler` → 到着 → `OpenLevel(Lvl_RaceTest)`）で開始画面を出し、パッドの A を送ると、`IntroActive` が false になって重機の選択・カウントダウン・レースへ進んだ。
- 教訓：`UDoborokuPadMenuWidget` を埋め込む画面では、画面上のボタンが**実際に処理に繋がっているか**を先に確認すること。部品は決定キーを消費するので、繋がっていないボタンがあると、それまで効いていた別経路の決定入力まで止まってしまう。

## 0.61 直近の作業（2026-09-26）: 目線カメラのボタンの見切れ／プロコンが効かない

- **目線カメラのボタン**（`UDoborokuDiceTurnWidget`）：Slate のフォントサイズはポイント指定（17pt≒22.7px）なので、11文字で約250pxになり、幅232のボタンからはみ出していた。15pt・幅262に変更した（右隣の演出画像 x≈275 より手前に収まる）。
- **Steam から起動してもプロコンが効かない**：プロコンは Bluetooth の汎用 HID（057E:2009）で、UE は XInput しか読まない。Steam から起動したエディタ（Steam オーバーレイは注入済み）でも、エディタのプロセスから `XInputGetState` を呼ぶと4スロットとも未接続だった。Steam Input による変換が効いていなかった。
  - 新規 C++ `DoborokuHidGamepad.*` を追加し、ゲームモジュール `FDoborokuGameModule` の起動時に `FWindowsApplication::AddExternalInputDevice` で登録する。
  - HID から直接読み、XInput プラグインと同じ `Gamepad_*` キーとして `MessageHandler` に送る。そのため、既存のメニュー・決定チェーン・ミニゲームの Enhanced Input は変更なしで使える。
  - 対応機種：Switch Pro コントローラー（標準モード 0x3F は HidP で解析、Steam 等が切り替えるフル入力モード 0x30 は独自に解析）、DualShock 4（054C:05C4/09CC/0BA0、仕様書 §2.2）。
  - ボタンは表記どおりに割り当てる：プロコンは A＝決定（FaceButton_Bottom）、B＝戻る、X＝FaceButton_Left、Y＝FaceButton_Top。DS4 は ×＝決定、〇＝戻る。ZL/ZR はトリガー（アナログ値 0/1）。
  - XInput のパッド（Steam Input の変換を含む）が見えている間は、二重入力を避けるため HID の読み取りを止める。2秒ごとに確認している。
  - Build.cs に `ApplicationCore`、`InputDevice`、`hid.lib`、`setupapi.lib` を追加した。
- 確認できたこと：ログ `LogDoborokuHidPad` に「pad 0 connected: Switch Pro Controller」「report id 0x3F」が出て、接続中でも誤入力はなかった。**実際にボタンを押しての確認はユーザー待ち**（私からは押せない）。DS4 は手元に無いので未確認。

## 0.60 直近の作業（2026-09-26）: マップ修正5件（ユーザーのスクリーンショット）

地形・タイル関係は `Tools/TerrainGen/map_fix_0926.py`（変更前の値は `map_fix_0926_backup.json`、`undo("road_bed"|"mound")`）。
1. **左端（x≈47500 の南北道路 `Link_E_*`）のギザギザ**：平らな道路タイルが階段状に並んでいるのに、地形は一定の勾配で削ってあり、各タイルの上り側の端で芝が突き抜けていた。`road_bed()` でタイルごとに地面を「上面−25」まで下げた（1695頂点）。
2. **左下の盛り上がり**（44000,−18000、高さ約1600の丘がタイルを突き抜けていた）：`flatten_mound()` で周囲の高さから補間した面まで下げた。さらに、海岸のタイルから頭を出していたフォリッジの岩 `SM_Rock_07` を1個取り除いた。
3. **PIE を止める（一時停止してエディタ表示にする）と濁流・雨が見える**：演出用アクターは「ゲーム中の非表示（bHidden）」だけで隠していたが、エディタ表示ではこれが無視される。新しい `DoborokuShows::SetHidden`（`DoborokuShowArbiter.h`）で、エディタ上の一時非表示も同時に切り替えるようにした（橋・建設・地震・豪雨の全呼び出しを置換）。
   - `Rain_Curtain` は BeginPlay で非表示にしていなかったので、非表示にした。
   - エディタ上で `Flood_RiverSurge` の非表示が外れていたので、`ADoborokuRainDisaster` が読み込み後の最初のエディタ Tick で非表示をかけ直す。
   - PIE で、豪雨の演出中は表示され、終わると非表示に戻ることを確認した。
4. **左マップ中央の交差点（15000,4500）**：街路 030〜 が街路 092〜094 の横腹に53°で当たる T 字路で、扇形の回転タイル3枚＋すき間埋め2枚＋ラスタから輪郭を取った平板（縁が階段状）が重なっていた。`bend()` でそれらを削除し、B を A の縁まで延ばした台形の口 `Patch_Bend_030` を1枚置いた。重なっていたマンホール `NYC_Manhole_031` も削除した（復元用の値はバックアップにある）。
   - 敷地 `HouseLot_*` の幅300未満の部品（玄関までの通路など）がタイルと同じ高さでちらついていた。`seam_dump.py` でこれらを舗装として数えるようにし、`Fill_*` がその下に潜るようにした。
5. **左マップ右上だけタイルの色が違う**：`Fill_*` のメッシュが接線を再計算しない設定（`recompute_tangents=False`）で、タイルの法線マップが正しく効かず、帯タイル `Band_*`（同じマテリアル）より白っぽく見えていた。`town_fill_build.set_tangents` でビルド時に設定するようにし、`fix_tangents()` で `/Game/Doboroku/Map/Patches` 配下の既存の全メッシュ（Fill・Seams・Patches、計216個）を直した。
- `Fill_*` は `ground_dump` → `seam_dump` → `python town_fill.py all` → `build(…, "all")` で作り直した（132チャンク）。
- 残り：丘のすそに貼ったタイル（例：本流東岸の北端 x≈7000, y≈22500）は、斜面が日光を正面から受けて明るく見える。これは水辺の護岸として意図的に舗装している部分なので、変えていない。
- 未使用の `/Game/Doboroku/Map/Materials/CC/MI_Tile_Fill`（明るさ調整の実験用）が残っている。どこからも参照されていない。

## 0.59 別アカウントへの引継ぎ（2026-09-25 セッション末）

- [`Docs/AI開発メモリ_引継ぎ用.md`](Docs/AI開発メモリ_引継ぎ用.md) を、この HANDOFF の §0.51〜§0.58（ルール変更2件、点検演出、下水処理場放流の増量、CPU間隔短縮とマス説明の自動クローズ、サイコロHUDのパネル比率統一、水門・吹き出し・港の島・止まれ標識・一人称の駒の向きの各種修正、右トンネル／途切れた道路の接続／外周車道のゴール延長／砂州削除／川沿い北区間接続などの道路網完成、そして一人称視点のプレイヤーごと選択式化）まで反映した（新規 §49、§0 の未解決課題テーブルと §24 も更新）。**別アカウントで続きを始めるときは、まず同ファイルの「§0 別アカウントで続きを始めるときに」を読むこと。**
- 未解決のまま残っている主な事項（詳細は同ファイル §0 のテーブル）：マップ全体の仕上げ（マスが歩道からはみ出す所、損傷した橋の仮モデル）、ガラス高層ビル6棟の差し替え、倉庫の設置場所、水門の設置場所（仕様上は河口だが現在は支流中流）、NPC車の交差点重なり、実機キーボード操作の確認、人間2人以上での一人称視点プレイの確認。

## 0.58 直近の作業（2026-09-25）: 人間プレイヤーの一人称視点を選択式に

ユーザーの指定は3点：プレイヤーごとに選べる、ゲーム中いつでも切り替えられる、初期値はオフ。
- **設定の保存先** `UDoborokuFirstPersonSettings`（新規C++、GameInstanceSubsystem、`Source/doboroku_dev/DoborokuFirstPersonSettings.*`）。1P〜4Pのフラグを持つ。
  - `OnWorldInitializedActors`（どのBeginPlayよりも前）の時点で、Doboroku_Main が `bHasSavedGame=false` で開かれたら全員オフに戻す（タイトル・もういちど）。ミニゲームから戻ったときはそのまま保つ。
  - BPから使う関数：`DoborokuGameLibrary.IsFirstPersonEnabled(PlayerNumber)` / `SetFirstPersonEnabled`。
- **切り替えの操作** サイコロHUD（`UDoborokuDiceTurnWidget`）のパネル左上に「目線カメラ：オン/オフ［V］」ボタンを追加した。人間の手番でパネルが出ている間だけ表示される。
  - キーボードの V、パッドの Y（FaceButton_Top）でも切り替わる（IInputProcessor、消費するのはこの2キーだけ）。
  - 切り替わるのは DisplayedTurnPlayer のフラグ。CPUの手番では何も起きない。
- **カメラ（BP_BoardCamera EventGraph）**
  - `bFocusedPieceIsTestSubject` = NOT IsCPUPlayer AND IsFirstPersonEnabled(PlayerNumber)。以前は「1Pの人間」固定だった。
  - 終了条件に「NOT bFocusedPieceIsTestSubject」をORで追加した。歩いている途中でオフにすると、盤面カメラへ戻る。
  - 開始条件から「NOT bWasFocusedPieceMoving」を外した。歩いている途中でオンにすると、その場で一人称になる。
- **PIEで確認した内容**（1P人間＋CPU3人）
  - 初期値オフのまま1Pを歩かせると、盤面カメラのまま。
  - Vでオンにすると次の歩行が一人称になる。歩行中にオフで盤面へ、歩行中にオンで一人称へ切り替わる。到着すると盤面へ戻る。
  - ミニゲームの復帰経路（`SaveStateForMinigame`→`open_level`）を通しても設定が残り、新しい盤面を開くと全員オフに戻る。
  - 2P〜4Pのフラグは1Pを変えても変わらなかった。ただし、人間2人以上での実プレイは未確認。

## 0.57 直近の作業（2026-09-25）: 川沿いの北の区間をつなぎ、つなぎ目を仕上げ

- **家33の移設**：川沿いの道路の北の区間（16→095）は、`Town_House_center_33` と `HouseLot_center_33` がかかっていた。
  - 近くには、道路の通り道を避けて家を置ける空き地が無かった（`house33_move.py`。隣の家と一緒にずらしても家35にぶつかる）。
  - ユーザーの選択で、スタート付近の `Town_Street_016` 沿いの空き区画へ、元の大きさのまま移した。敷地は `DA_Lot_Tight`・前庭250（奥行き2615）、家の高さは敷地−740（元の関係のまま）。元の位置は `house33_move_backup.json`。
  - ゲーム開始時のカメラでスタートのマスを隠さないことを確認した。
  - **注意**：空き区画の探索は、`seam_dump.py`（平らな舗装＋名前の決まった建物）だけでは市役所 `Town_Cityhall_left_49` を見落とした。全部の物を拾う `obstacle_dump.py` を使うこと。
- **北の区間**：`Link_R2_*`（9172）を通した。
  - 道路にかかる植え込み・飾りのマンホール・ごみ箱・木 `River_Tree_2` は脇へずらした。
  - 095の転回広場は削除した。
  - T字路にかぶさっていた `River_Tree_1` も移した。
- **つなぎ目の仕上げ**（`road_finish.py`）：
  - `trim_to_line`：斜めに交わる所で、道路の端の1枚の角が相手の道路の向こう側の縁を越えないよう、長さを縮めた。対象は095、16、085、東端の南北の角。
  - `clip`：角の平板を、その縁の線で切り取った。
  - `cut_crossings`：新しい道路の上を横切る、道路より高い歩道（明るい帯に見える）を、道路の縁で切り分けた。元の値は `cut_crossings_backup.json`。
- 下地タイルを作り直し（132チャンク）、NPC車の道路網を取り直した（203枚）。
- PIE で確認済み：スタートの画面、16のT字路（NPC車が通行）、095の交差点。

## 0.56 直近の作業（2026-09-25）: 外周の車道をゴールまで／交差点・行き止まりの仕上げ

- **外周の車道をゴールまで延長**（`Tools/TerrainGen/goal_road.py` → `road_link_build.polyline("Town_Road_G", "goal_road_plan.json", "Town_Road_235")`、生成物は `Town_Road_G00〜22`）。
  - 車道はルートの左2000を通っているが、マス25〜27の東側は港の水面なので、元の計画（`plan_corridor.py`）はそこで車道を作っていなかった。
  - 新しい経路：`Town_Road_235` の向きのまま800直進 → マス25と26の間でS字に歩道を横切る → 内側（西）を並走 → マス27の83°の角は半径2200の円弧 → ゴールの手前。
  - 折れ線を細かい直線部品に切り、曲がる継ぎ目は `半幅×tan(曲がり角/2)` だけ延ばし、高さを交互に+1して重ねている。マスの円からの余白は既存の車道と同じ（縁から約700）。
  - 終点には転回広場 `Patch_Circle_Goal` を置いた。ゴールのマスにかからないよう、終点の1200手前・ルートから離れる側へ500ずらしている。
- **交差点の仕上げ**（`junction_mouths.py`（ホスト）→ `road_finish.py`（エディタ）、平板はすべて `M_Asphalt_Dark_Gray_Dark`、`Patch_*`、フォルダ Town/Patches）。
  - 口：`SM_road_009` は車線の両側に縁石と歩道の帯が一体なので、街路が道路の横腹に突き当たる所では、車道に縁石の壁がある見た目になる。口の部分の縁石と歩道の帯を、縁石の上面+1の平板で覆った。5か所：既存の2か所（`RM_Street_IslandA_00`、`RM_Street_S2_00`）と、今回つないだ11・19・24。
  - 角：斜めに交わる街路タイルは目地の線がちぐはぐに交差するので、2枚をまとめて1枚の平板で覆った（`Patch_Corner_*`）。東端の道路の南北の角、島の街路（18）、川沿いの道路の両端。
- **川沿いの道路**：本流の東岸の街路085と16を、南北の街路 `Link_R_*`（9138）でつないだ。道路にかかる木2本・植え込み・ごみ箱は脇へずらした。16→095の区間は家（`Town_House_center_33`）がかかるので通していない。
- **転回広場**（`road_finish.circle_end`）：つなぐ先の無い行き止まりの先に、半径1250の円を置いた。029（広場の前）、075・084（島の水辺の手前）、095（川沿い）、049（トンネル横の丘。地面を削った）の5か所。
  - 円の高さは、周りの歩道の上面+1にそろえた（歩道の端が円の縁で止まって見えるように）。
  - 049の脇で丘の上に54高く乗っていた `Town_Sidewalk_203` は、反対側の歩道と同じ高さに下げた。
- **そのままにした行き止まり**：
  - トンネルの奥、橋の予定地
  - `RM_Street_C_00`（岸壁の手前。円を置く場所が無い）
  - `Town_Street_063`（先が土砂崩れの演出の現場と公園）
  - スタート付近の土の歩道（車道ではない。`road_ends.py` はこれも行き止まりとして数えてしまう）
- 地形と道路が変わったので、下地タイル `Fill_*` を作り直し（131チャンク）、NPC車の道路網を取り直した（195枚）。
- PIE で確認済み：ゴールまでの車道と転回広場、19の口、東端の角、島の角、川沿いの道路、049の転回広場。

## 0.55 直近の作業（2026-09-25）: 右トンネルの中まで道路／途切れた道路をつないだ

- **右トンネル**（`Tools/TerrainGen/tunnel_r_build.py`）：`Facility_Tunnel_R` は左と同じモデルで、道路の終わり方も左の延長前と同じだったので、左の配置をトンネル基準の座標でそのまま写した。
  - 屋根の下の地形を道路の勾配どおりに掘った（240頂点、元の高さは `tunnel_r_dig_backup.json`）。
  - 道路 `Town_TunnelRoad_04b` を局所 x −2500〜−849 に足した。勾配は5.3%で、手前の道路の下に30潜り込ませて継ぎ目を隠している。
  - 突き当たりに暗い板 `Tunnel_R_Dark` を立てた。
- **途切れた道路の洗い出し**：`road_ends_dump.py`（エディタ）→ `python road_ends.py`（ホスト、`road_ends.json`）→ `python road_ends_map.py`（`road_ends_map.png` に番号付きで描く）。行き止まりは27か所。つながなくてよいと判断したのは次の端：トンネルの奥、スタート、橋の予定地の川岸、川岸・海岸で終わる街路、路肩の待避所。
- **つないだ所**（`road_link_build.py` の `link(番号, 長さ, 相手)` / `segment(...)`、生成物は `Link_*`、フォルダ Town/Links、地形の元の高さは `road_link_backup.json`、`undo(番号)` で戻せる）：
  - 24：右トンネルの道路 → 外周のルート車道（2300）
  - 19・11：右マップの街路の西端・北端 → 外周のルート車道（500・600）
  - 18：右マップの島の街路 → 隣の街路（800）
  - 16：左マップの街路 → 川沿いの遊歩道（8200）。道路にかかる木 `River_Tree_1` は脇へ1150ずらした。
  - 20・17：左マップ東端の2本の通りを東へ1650延ばし、南北の道路 `Link_E_*`（7649）で結んだ。ビル `Town_Bld_07` と公園 `Park_22` を避けるため東へ900ずらし、丘を削って45°の法面にした。削った範囲にあった森の木（フォリッジ）は取り除いた。
- **つながなかった所**：13（広場で終わる街路。つなぐとボードのルートのすぐ横をスタートまで並走する）、22（外周のルート車道の南端。延ばすとゴールまでのマス3つのすぐ横を通る）、12（山を越える）。
- 地形を変えたので、下地タイル `Fill_*` を作り直した（131チャンク）。NPC車の道路網に `Link_*` の街路タイルを加えた（`town_cars.STREET_PREFIX`、187枚）。
- PIE で確認済み：右トンネル、24、16、東端の道路（NPC車も走行）。

## 0.54 直近の作業（2026-09-25）: 防波堤へ続く砂州を削除

- ゴールの岬の付け根（x≈−29000, y≈−27500）から防波堤 `Facility_Breakwater` の南端（x≈−14000, y≈−23000）まで斜めに延びていた砂州（地形の盛り上がり）を、ユーザーの指示で海底まで下げて消した。防波堤は海の中に立つ形になった。
- 手順：エディタで `get_height_in_region("Landscape", 698, 703, 186, 101)`（x −31000〜−12500、y −30500〜−20500）を読んで `Tools/TerrainGen/spit_remove_backup.json` に保存 → `python spit_remove.py`（ホスト）→ `spit_remove_new.json` を `set_height_in_region` で書き込み。
- 下げ方：z>−300 の頂点のうち、タイル `Fill_*` の下でない所を下げる。タイルの縁から100までは元の高さのまま、そこから700かけて海底の高さ −650 へ下げる。高くすることはない。2676頂点で、最大671下げた。
- 海 `Water_Ocean` は y≈−5000 より北の陸を囲む線の外側を水にする仕組みで、砂州はその外側だったため、地形を下げるだけで海になった（輪郭線は変更していない）。
- 元に戻すときは `spit_remove_backup.json` を同じ範囲に `set_height_in_region` で書き戻す。
- PIE で確認済み：砂州は消え、岬の縁もタイルから直接海になった。

## 0.53 直近の作業（2026-09-25）: 川沿い・海沿いに残っていた芝もタイルに（左右まとめて作り直し）

- ユーザー指摘「川沿いなど不自然に緑が残っている」。原因は、タイルの範囲が「町の輪郭（舗装・敷地・建物を半径3500でまとめた範囲）」の内側だけで、町と水の間の帯（本流の両岸・支流・海沿い）が輪郭の外になっていたこと。町の中でも、低い土地（z<−40）と急な坂（30%超）は芝で残していた。
- 左右を1つの計画 `python town_fill.py all` にまとめ、`town_fill_build.build(start, count, "all")` で作り直した。生成物は `Fill_*`（130チャンク）。旧 `Fill_*` 53個と §0.52 の `FillR_*` 53個は削除した。左右を分けたままだと、境目の x=3000 付近の本流の岸がどちらの計画にも入らないため。タイル模様の向きは、本流より東が左マップの向き（16°）、西が右マップの向き（90°）。
- 水辺の追加ルール（`all` のときだけ有効）:
  - 追加する所：町から6000以内・水から5000以内・z<250（丘と森は除く）・水面の直前（z≧−135）まで。町と地続きの所だけにして、湾の岩のまわりを除いた。
  - 水から2000以内なら、上限を3000延ばして水際まで届かせる（西の岸に細い芝の帯が残ったため）。
  - 水辺では坂の上限を外す（岸の斜面が護岸のようになる）。
  - 水辺を足した後に輪郭をかけ直す（元の輪郭と水辺の帯の間のすき間が残ったため。マス6の南にあったくさび形の芝）。輪郭処理は、距離の近似計算で縁を削ることがあったので、元の範囲を必ず残すようにした。
  - タイルの縁は、今あるタイルから2マス以内に限り、水面の下（z=−175）まで伸ばす（土手の面が水際に見えないように）。
- 診断用に `FILL_DBG="x,y;x,y" python town_fill.py all` を追加。その点がなぜ芝か（町の範囲／公園／障害物／舗装の下／水辺か／高さ）を表示する。
- PIE で確認済み：本流の両岸、マス6の南、ゴール付近の岬、西の岸、全景。芝が残っているのは町の外だけ（防波堤へ続く砂州、左マップ東端の海岸、湾の岩、森との境目）。
- 未整理：使わなくなったメッシュのアセット（旧 `SM_FillR_*` 53個など、`/Game/Doboroku/Map/Patches/Fill`）が残っている。どこからも参照されていない。

## 0.52 直近の作業（2026-09-25）: 右マップを全面タイル化

- 左マップ（§0.46）と同じ方針で、右マップ（本流の西、x<3500）の町を地面に沿わせたタイルのメッシュ `FillR_xx_yy`（53チャンク、`MI_Tile_Block`、フォルダ Town/Fill）で覆った。芝を残すのは、公園・住宅の庭と敷地・低い土地（水辺）・急な坂（本流の西岸の堤防 `Levee_W` の土手など）・町の外だけ。
- 流れ: `seam_dump.dump()` と `ground_dump.dump("ground_right.json", -48000,-28000,3200,28000,200)`（エディタ）→ `python town_fill.py right`（ホスト。`town_fill_plan_right.json`、プレビュー `town_fill_preview_right.png`、マスク `town_fill_plan_right_mask.json`）→ `town_fill_build.build(start, count, "right")`（エディタ、1回20チャンクで約10秒）。元に戻すときは `town_fill_build.clear("right")`。
- スクリプトの変更（元のファイルは `*.bak_20260925`）:
  - `town_fill.py` に左右の切り替え（`SIDES`）を追加。右は x≥3000 を切り捨てて、左の `Fill_*`（x≥3000）と重ねない。
  - **計画範囲を町の外へ `TOWN_R×2+3000` 広げた。** これまでは範囲の端で輪郭の収縮が効かず、町が範囲の端に接すると一直線の帯が残っていた（右マップの最初の計画で発覚。左マップは作り直していない）。
  - `seam_dump.py` に `toggle` を追加：非表示の平らな部品と、BuiltSwitch の `HideWhenBuilt` に入っている平らな部品。右マップでは、その下は奥まで敷き、高さは重なる部品のうち一番低い面の下に抑える。下水処理場は、建設前の工事現場 `Site_Sewage_00` と建設後の敷地 `Sewage_Site_Base` の形が違うため、この処理が無いと建設の前後どちらかで芝の線が出る。
  - `seam_dump.py` の障害物に `Town_Mid`（中層ビル）・`SF_Bakery`・`SF_ConvenienceStore` を追加（`_Apron` は舗装のまま）。
- 右マップの古いすき間埋め `Seam_*` 57個のうち、新しいタイルで完全に覆われる44個を削除した（名前は `Tools/TerrainGen/seams_right_remove.json`）。残した13個は芝の上にはみ出している物で、高さは「足元の最高点＋3」の平らな板なので新しいタイル（地面＋2）より常に上にあり、チラつかない。
- PIE で確認済み: 右マップ全景・支流と本流の間の島・下水処理場のまわり（建設前と、`BuildMajorConstruction(p,3,"SewageTreatmentPlant")` で建てた後の両方）。芝のすき間や一直線の縁は無し。

## 0.56 直近の作業（2026-09-25）: サイコロHUDの縦つぶれ

- 配布のパネル画像（`doboroku_dice_ui_ue_ready_v2.zip` の 480×120＝4:1）は、元のアトラス（`99_Source_Atlas.png`）から切り出すときに縦が縮められていた。アトラス上の比率は、手番パネル 約2.55:1（上のきらきら込み）、CPU・結果パネル 約3.45:1。
- 画像は作り直さず、`UDoborokuDiceTurnWidget::LayoutPanel` で状態ごとに表示枠をその比率にした。経緯：まず元の比率どおり（手番 480×188、CPU・結果 480×139）→「大きさが違いすぎる」→ 外枠の高さを揃える（手番 401×157）→「横幅も揃えて」。2種類のパネルは元の絵の比率が違う（手番の外枠 約2.9:1、ほか 約3.45:1）ので、幅・高さ・ゆがみなしは同時に満たせない。ユーザーの選択で**全パネルの外枠を 401×128 に統一**（手番は縦−8%、ほかは縦＋10% のゆがみを許容。手番の画像はきらきら込みで 401×145、外枠は画像の高さの88.5%）。重ねるサイコロ・数字・効果画像は枠に対する割合で配置、数字のフォントは46。`WBP_TurnHUD` の `DiceTurnUI` の枠は 401×201（上端 −251）。PIE で手番・振っている最中の両方を確認。

## 0.55 直近の作業（2026-09-25）: 点検演出／下水処理場の放流を増量／CPU手番の自動進行

- 点検演出（新規 C++ `ADoborokuInspectionShow`、レベルの `Show_Inspection`）：`InspectDisasterPrevention` の成功時に `GameState.InspectionCount` を+1 するようにし、その増加で再生する。カメラが 橋の耐震補強 → 建物の耐震補強 → 水門 → 擁壁 を順に巡り（カメラ位置は各施設の既存演出と同じ）、施設を光らせて「異常なし！」、最後に「点検完了！ 町の防災施設はどこも異常なし／安全ポイント +1」。全体で約11秒。ターンの停止は新しい `bInspectionEventBlocking`（`IsTurnInputBlocked` の OR と `GShowFlags` に追加）、ほかの演出とは `DoborokuShowArbiter` で順番待ち。PIE で開始〜停止解除まで確認。
- 下水処理場の放流（`outfall_plume.py` の `rebuild_outfall()`）：旧水路は地面と敷地の床板に埋もれ、水は 12×7m の板だけだった。処理場の壁から平らな水路（幅14m、水面12m）→ 海岸の斜面に沿った放流路（約25°）→ 海に入った所から泡の帯、の順に作り直した（`Sewage_Outfall_Chute` を新規、`ShowWhenBuilt` に追加）。泡の帯の起点も移した（`MOUTH` / `YAW` −100）。
- CPU の間隔：`BP_DoborokuGameMode` がゲーム開始時に設定する `CPUTurnDelay` を 5.0→3.5、デバッグ設定の `Slider_CPUDelay` の初期値も 3.5。
- CPU の手番のマス説明：`UDoborokuDiceTurnWidget::UpdateCPUTileExplanation` が、表示中の手番（`DisplayedTurnPlayer`）が CPU なら 3.5 秒（`CPUTileExplanationTime`）で `GameMode.OnTileExplanationConfirmed`（ボタンと同じ処理）を呼んで閉じる。人間の手番はボタン待ちのまま（PIE で、人間の手番では閉じないことを確認）。

## 0.54 直近の作業（2026-09-25）: 通常クイズの正解発表のルビ／下水逆流の説明文／点検の仕様確認

- 通常クイズ `WBP_Quiz`：正解発表の帯 `TXT_Note` を RichTextBlock に差し替え（`Tools/UI/ruby_text.py`、ゴール後クイズ §0.51 と同じ手順）、「せいかいは A ！」×4 を「正解〈せいかい〉は A！」に、初期文言を「ゴールしたので見ているだけです」に。帯 `NoteBorder` は縦 0.295〜0.405。PIE で表示を確認済み。
- 豪雨・下水の逆流の被害メッセージ（`DoborokuRainDisaster.cpp` の `DamageMain/DamageSub` の2番）：「マンホールから水がふき出した！」／「川の水が下水管を逆流してきた！　水門がなかったので、防げなかった」。PIE で確認済み。
- 点検（仕様書 §7.2・§9.2・§11.1）：実装 `InspectDisasterPrevention` は仕様どおり（条件：防災建設4種すべて完成・被害なし・コイン1枚以上 → コイン−1、安全＋1、フラグなし）。**§9.2 の「短い点検演出」は未実装**（得点の表示だけ）。

## 0.53 直近の作業（2026-09-25）: ルール変更2件（ユーザー決定、確定版仕様書からの変更）と CPU 行動結果の文言

- **ゴール後クイズの参加上限（仕様書 §4.4／§7.5「各プレイヤー最大3問」）を撤廃**：ゴール後の待ち時間対策。`BP_DoborokuGameState::RunPostGoalQuizPhase` の `PostGoalQuizAnsweredCount < 3` の比較4か所を `< 999999` にした（回数の記録 `RecordPostGoalQuizResult` はそのまま）。PIE で、5問答えたゴール済みプレイヤーが次の問題の参加者に入ることを確認。
- **防災成功ボーナス（仕様書 §10.4「安全＋1」）を＋2に**：`ProcessDisasterCandidate` の `SafetyPoints + 1` 6か所（主要建設・防災建設・グレードアップ防御）を `+ 2` に。演出メッセージの「安全ポイント +1」3か所（`DoborokuBridge.cpp` / `DoborokuQuakeBuildings.cpp` / `DoborokuRainDisaster.cpp`）も「+2」に。PIE で、堤防が浸水を防いだとき安全ポイントが 2→4 になることを確認。1回の災害で入るのは1か所だけなので、上限は1災害あたり2点。
- CPU 行動結果：「道路舗装を建てました」「〜の耐震補強を建てました」を「〜を行いました」に（`UDoborokuGameLibrary::AddAutoRuby` の固定フレーズ）。建物・施設（下水処理場・水門など）は「建てました」のまま。
- 仕様書（`Docs/土木すごろく_ゲーム仕様書_確定版_v1.0.md`）の本文は書き換えていない。

## 0.52 直近の作業（2026-09-25）: 放流・水門・吹き出し・港の島・止まれ標識・一人称の駒の向き

- 下水処理場の放流（`Tools/TerrainGen/outfall_plume.py`）：`MI_Outfall_Water` を Speed 0.7→2.6・FoamStart 0.8→0.35 に。放流口から海へ広がる泡の帯 `Sewage_Outfall_Plume`（新規 `M_OutfallPlume`、Unlit 半透明の Custom HLSL）を追加し、`BuiltSwitch_SewagePlant.ShowAfterBuilt` の最後に入れた（演出の最後に放流口から伸びる）。向きは yaw −108（港のクレーンの陰を避け、桟橋と砂浜の間の水面へ）、高さ −95（−142 だと PIE の波に埋もれた）。放流の板 `Sewage_Outfall_Water_1` も −110 に上げた。演出カメラ（CameraOffset (1000,−8900,6485)、Rotation pitch −38 / yaw 75）を、処理場と放流の両方が入る位置に変えた。
- 水門（`Tools/TerrainGen/watergate_channel.py`、変更前は `watergate_channel_backup.json`、`restore()` で戻せる）：水門は川の中心から西へ600ずれていた。東岸は道路（川の中心から+1425）が川べりに沿っているので水門を動かせず、水門の前後±5000の区間で川筋（地形）を600西へ寄せて、水門に対して左右対称にした。`Water_River_Branch` のスプライン点1・2の川幅を+900（寄せた西岸まで水面が届くように）。**仕様上の水門の建設予定地は「河口」**（マップ生成手順 v1.1 §5）で、今の位置は支流の中流。移設するかはユーザーに確認中。
- 吹き出し（`ADoborokuFacilityBubble` / `ADoborokuTrafficCar`）：近くで駒が歩いている（`bIsMoving`）間だけ表示し、止まったら同じフレームで消す。旧 `ShowTime`（新しく近づいた駒に5秒）は廃止し、`MovingHoldTime`（既定0）に置き換えた。PIE で、止まっている間に表示されるフレームが0であることを確認済み。
- 港の離れ島2つ（(-23700,-21250) と船の先の (-26000,-16600)）を海底の高さ（約−550）まで下げた。変更前は `harbor_islands_backup.json`。港の南を東西に横切る細長い陸地は本土とつながっているので残した。
- 止まれ標識：工事マス横の `SF_StopSign_00`〜`06`（ルートから0.7〜2.4m）を削除。`street_furniture.py` も、旧 US 標識の位置には置かないように変えた。T字路の7本（07〜13）は残した。
- 一人称の駒の向き：`UDoborokuGameLibrary::GetPieceFacingTarget`（新規）。一人称のとき（視点がどれかの駒）は、待機中の駒が全体カメラ（プレイヤーのポーンのカメラ）の方を向く。それ以外は今までどおり、今のカメラの方を向く。`BP_PlayerPiece::Tick` の `GetPlayerCameraManager→GetCameraLocation` を、この関数に置き換えた。

## 0.51 直近の作業（2026-09-25）: サイコロHUDの揺れ／ゴール後クイズの説明／マス説明の改行

- サイコロHUD（`UDoborokuDiceTurnWidget::NativeTick`）：フェード計算が `Target > Op ? +Step : -Step` だったため、表示中（Op=1）に毎回1段下がり、不透明度 1.0⇔0.93・拡大率 1.0⇔0.996 を2〜3フレームごとに往復していた。これが「ずっと小刻みに揺れる」の真因（§0.50 のアイコン揺れ撤去とは別）。`FMath::FInterpConstantTo` に変更。PIE で表示中80フレーム連続で 1.0 一定を確認。
- ゴール後クイズ（`WBP_PostGoalQuiz2`）：説明帯 `TXT_Note` をルビ付き RichTextBlock に差し替え（`Tools/UI/ruby_text.py`）、文言を「ゴール後クイズ　ゴールした人だけが答えるよ（正解〈せいかい〉で知識〈ちしき〉＋1）」に。帯 `NoteBorder` を縦 0.300〜0.405 に広げて枠内に収めた。結果表示「せいかいは A ！」×4 も「正解〈せいかい〉は A！」に（隠し `TXT_Timer` 経由で `TXT_Note` に写される作り）。PIE で表示確認済み（結果表示の見た目は未確認）。
- マス説明（`WBP_TileExplanation`）：`TXT_Description` の自動折り返しが実寸より狭い幅で働き、手動改行の行を途中で切っていた（「選ん／で、」）。自動折り返しを OFF にし、全文を1行24字以内・2行に書き直した（`Tools/UI/tile_texts.py` の `apply()`）。PIE で建設マスが2行で表示されることを確認。

## 0.49 直近の作業（2026-09-24）: 水門を Tripo モデルに差し替え

- ユーザー提供の `Docs/マップ/3Dモデル/水門.zip`（OBJ）を取り込んだ。ファイル名が日本語なので、展開後に ASCII 名（watergate.*）へ変え、.obj の mtllib と .mtl の map_Kd も書き換えてから `import_models.run(["WaterGate"], src)` → `bake_models.bake("WaterGate")`（全幅7300で焼き込み）。
- 配置は `Facility_WaterGate`（フォルダ Facilities、Movable、常時ロード）。支流の y≈6500、今までの場所から門の軸方向に600ずらし、倍率0.62、底 z=−350、yaw −169.6（正面＝下流＝南のカメラ側）。
  - 倍率と位置の決め方：西岸の道路（`Town_Road_128`〜`135`）とガードレールが川べりに沿っているので、両岸の道路・遊歩道に当たらない最大の大きさに合わせた。支流のほかの場所は、どこも片岸がすぐ道路か遊歩道で、河口は川幅が広すぎた。
  - **モデルの底は画像の「地面」なので、川底（−760）ではなく岸の高さの少し下（−350）に置く。** 川底に置くと下半分と袖壁が水に沈み、浮いて見えた。
- `BuiltSwitch_WaterGate.ShowWhenBuilt` を新しいモデル1体に差し替え、基本形状の仮の水門（`WaterGate_*` 34部品）は削除した。元に戻すときは `watergate_build.build()`（部品を作り直し、ShowWhenBuilt にも登録し直す）→ `Facility_WaterGate` を削除。
- PIE で確認済み：開始時は非表示、`BuildDisasterPrevention(p, 2, "FloodGate")` で演出が始まり、演出カメラに川をまたぐ水門が映る。演出後、手番のブロックが解除される。

## 0.50 直近の作業（2026-09-25）: 修正6件の続き

- サイコロ HUD：
  - 回転中のサイコロの絵を ±12°・約5Hz で左右に振っていたのをやめた。これが「揺れ」の原因だった。効果線の点滅もゆるやかにした。
  - 1の目の画像で、赤い点が上の縁に描かれていたのを直した。PowerShell の配列が平坦化されていた。
- マス説明：
  - 名札をルビ付きの画像 `T_Supervisor_Name_Ruby` に差し替えた。
  - 説明文は、意味の切れ目に手で改行を入れ、すべて2行以内にした（`Tools/UI/tile_texts.py` の `apply()`、折り返し幅 1150）。
- CPU の行動結果：`AddAutoRuby` → `ExpandRuby` を通して RichTextBlock に表示する（例：「2Pが橋の耐震補強（たいしんほきょう）を建（た）てました」）。
- 駒の顔の黒つぶれ：駒のマテリアル全14個に、基本色による弱い自己発光（100）を加えた。
- 下水処理場の水面：Niagara では作れないため、動くマテリアルで表現した（`Tools/TerrainGen/plant_water.py`）。
  - 沈殿池2つは、波紋・回るかき寄せ機の腕・縁のあふれ泡。反応槽は、泡。
  - 建設演出では、本体の直後に現れる。

## 0.49 直近の作業（2026-09-24 夜）: UI・操作・演出の修正10件

- タイトル画面：選択中ボタンの黄色い縁取り（`Glow_Start`/`Glow_End`）を `RenderOpacity 0` で非表示にした。
- 人数・CPU強さの設定画面：中央の値表示を作り直した。
  - 角丸パネルと下の厚み（`*ValueDepth`）を付け、フォントを BIZ UDゴシック Bold（`/Game/Doboroku/UI/Fonts/F_BIZUDGothicB`）にして、文字を中央に置いた。
  - パネルの色は選択に連動する（Tick の `SetBrushColor`）。人数は黄・青・赤・緑、CPUの強さは緑・青・赤。
- ゲーム開始説明の「ゲームスタート！」ボタン：枠を画像と同じ 3:1 にして、縦のつぶれを直した。
- クイズの回答者バッジと、サイコロ HUD の画像：2のべき乗サイズとミップマップで作り直した。サイコロの目の画像は端が切れていたので描き直した。
- サイコロ HUD（`UDoborokuDiceTurnWidget`）：状態が切り替わる前に 0.35 秒の猶予を入れて、揺れとチカチカを止めた。
- マス説明 UI：現場監督の名札を人物の下へ移し、説明文を上下中央に置いた。
- 演出メッセージを、ひらがなの分かち書きから漢字＋ルビに書き換えた。
  - 対象は橋・地震・豪雨・建設の各演出。書き方は `{漢字|よみ}` で、`SetWidgetText` の中でルビ用の書式に変換する。
- 下水処理場：`Tools/TerrainGen/sewage_site.py` で敷地を作った。
  - 暗い色の敷地・車道からの進入路・植え込みを加え、演出を段階的にした（敷地 → 本体 → 放流路 → 植え込み）。
  - 模型の明るさは 0.072。本体の中に食い込んでいた公園 `Park_00` の小物は、北へ 900 ずらした。
- パン屋：マス8の北（-10290, 4062）に移し、正面を南（カメラ側）に向けた。
- 一人称視点：カメラの近くにいる他の駒を一時的に非表示にするようにした。赤・緑の泳ぎ用メッシュに青のマテリアルが付いていたのも直した。
- キーボード：次の3つを直した。
  - パッド用メニューが、押せるボタンの無いときもキーを消費していた。
  - パッド用メニューが、ボタンにフォーカスを移していた。
  - サイコロ HUD のボタンが、クリックでフォーカスを奪っていた。
- 未確認：
  - キーボードでの実際の操作。Python からは Pawn のキー入力を送れないため。
  - 一人称視点で他の駒の色がおかしくなる現象そのもの。再現できず、原因と考えられる状況への対策を入れた。

## 0.48 直近の作業（2026-09-24）: ガードレール・止まれ標識・コンビニ・パン屋

- ユーザーが `Docs/マップ/3Dモデル/` に追加した4点（コンビニ.zip / パン屋.zip / ガードレール.zip / 止まれの標識.zip、いずれも Tripo の OBJ）を取り込んだ。
  - 取り込み `import_models.run([...], src)`（取り込み元フォルダを引数で渡せるようにした）→ 焼き込み `bake_models.bake(lid)`。
  - 大きさ：ガードレール 長さ1500×高さ347、標識 高さ1300、コンビニ 4200×2810、パン屋 3000×2060。アセットは `/Game/Doboroku/Map/Models/<ID>/SM_DT3D_<ID>`。
  - **正面はほかの Tripo モデルと同じローカル +Y**（yaw = 向けたい方向の角度 − 90）。パン屋の背面は真っ白なので、正面は南（カメラ側）に向ける。
- 配置は `Tools/TerrainGen/street_furniture.py`（`plan()` で確認、`clear()` → `build()` で作り直し）。生成物は `SF_*`（フォルダ Town/StreetFurniture）。
  - 止まれ標識14本：工事マス横の米国式 STOP 標識 `Prop_Sign_*` 7本を削除して同じ位置に置き換え（南向き）。ほかに T 字路の側道側の左の路肩に7本（接近する車の方を向く。カメラからは裏が見えるものもある）。小物と重なる所には置かない。
  - ガードレール20枚：道路の外側の地面が大きく下がる（水辺・坂）所に沿って置く。主に支流沿いの道路と港の脇の道。マス・ベンチなどの小物の近くは除外。
  - パン屋：トンネルへ向かう道（`Town_TunnelRoad_03`）の脇、南東向き。コンビニ：ルートの U ターン道路の内側（`Town_Road_144`）、道路向き。どちらも足元に舗装の板（パン屋はベージュ、コンビニはアスファルト）。コンビニは水路と歩道に挟まれて駐車場を置く奥行きが無い。駐車場付きの配置（`SHOPS` の `lot=True`）は、場所ができたら使える。
- 未確認：PIE での見た目（エディタのビューポートで確認済み。マテリアルは既存の DT3D 住宅と同じ `M_DT3D`）。

## 0.47 別アカウントへの引継ぎ（2026-09-24）

- **別のアカウントの Claude が続きを行う。最初に [`Docs/AI開発メモリ_引継ぎ用.md`](Docs/AI開発メモリ_引継ぎ用.md) の「§0 別アカウントで続きを始めるときに」を読むこと。** 作業環境、ユーザーとの約束（日本語で返答、報告の最後に不足アセットの一覧、トークン節約）、未解決の課題、ユーザー確認待ちの事項をまとめてある。自動メモリはアカウントごとに別なので引き継がれない。その内容は同ファイルの §1〜§47 に写してある。
- この HANDOFF に記録が無かった 2026-09-24 の作業（別セッションで実施）：
  - コントローラー対応（Switch Pro）：`UDoborokuPadMenuWidget` を各画面に埋め込み、`BP_BoardCamera` にゲームパッドの A ボタンを追加。ミニゲームの入力割り当ても追加（引継ぎ用 md §44、CLAUDE.md「2026-09-24 コントローラー」）。
  - 説明 UI のふりがな：マス説明・演出メッセージ・ミニゲームの説明と結果・ゲーム開始説明の画像（引継ぎ用 md §45、CLAUDE.md 末尾）。
- 次の候補：右マップの全面タイル化（§0.46 と同じ手順）、マップ全体の仕上げ。そのほか、ユーザー確認待ちの3件がある（ガラス高層ビル6棟の差し替え、倉庫の設置場所、STOP 標識の削除）。

## 0.46 直近の作業（2026-09-24）: 左マップを全面タイル化、道路の抜け、トンネル

- 全面タイル化の流れ: `seam_dump.py` と `ground_dump.dump("ground_left.json", 3000,-26000,50000,26000,200)`（どちらもエディタ）→ `python town_fill.py`（ホスト）→ `town_fill_build.build(start,count)`（エディタ、1回16チャンク程度）。
  - 左マップ（x>3500）の町の範囲（舗装・敷地・建物を半径3500でクロージングした輪郭）を、地面に沿わせたメッシュ `Fill_xx_yy`（53チャンク、`MI_Tile_Block`）で覆った。
  - 芝を残すのは次の場所だけ：公園（小物の外接箱＋450）、住宅の庭と敷地、地面が−40未満の所、傾き30%を超える所、町の外。
  - 頂点は「地面＋2」の高さに置く。ただし既存の舗装の下では、その舗装面より1.5下に抑えるので、既存の物は必ず上に見える。
  - 左マップの旧 `Seam_*` は削除した（60個）。元に戻すときは `town_fill_build.clear()`。
- 道路: 北・中央・南の通りの東端がタイル1枚ぶん抜けていたので、坂に合わせて傾けたタイル `Town_Street_010g/048g/062g` を追加した（高さの誤差は1未満）。NPC車の道路網は `town_cars.traffic()` で取り直した（167枚）。
- トンネル（`Facility_Tunnel_L`）:
  - モデルは丘に貼り付いた入口で、奥（ローカル x −2200 から後ろ）は屋根で覆われている。穴の中は丘の地形がせり上がっていて、芝が見えていた。
  - 屋根の下の地形を道路の勾配どおりに掘った（元の高さは `tunnel_dig_backup.json`）。
  - 道路 `Town_TunnelRoad_00b` を1620延ばした。
  - 突き当たり（ローカル x=−850）に暗い板 `Tunnel_L_Dark`（`M_TunnelDark`、Unlit）を立てた。

## 0.45 直近の作業（2026-09-24）: 町のタイルの細かい継ぎ目

- 流れ: `seam_dump.py`（エディタ内で平らな舗装・敷地・建物の向き付き矩形を `seam_dump.json` に書き出す）→ `python pave_seams.py`（ホストで実行。ラスタ化とクロージングで、幅2000未満の芝のすき間を検出し、`pave_seams_plan.json` と `pave_seams_preview.png` を出力）→ `pave_seams_build.py` の `build(start, count)`（エディタ内で1回40個ずつ）。
- `Seam_NNN`（120個）: すき間を埋める `MI_Tile_Block` の平板。舗装の下に300潜り込ませている。タイル模様は、いちばん多く接している舗装と同じ向き。
- `SeamCorner_*`（3個）: 道路タイルを扇形に回して作っていた曲がり角（`Town_Street_Corner_050/030`、`Fix_StreetGap_*`、`Town_Street_076`）を、上から1枚のアスファルトで覆ったもの。
- 除外: 公園の小物から1500以内、マスから1350以内、土の道のまわり。地面が水面より低いものは作らない（3か所を除外）。
- 元に戻すときは `pave_seams_build.clear()`。既存のアクターは消していない。
- 見つけた別の問題: NPC 車（`ADoborokuAmbientTraffic`）は前方の車しか見ていないので、交差点で交差する車どうしが重なる。

## 0.44 直近の作業（2026-09-24）: ねじれたガラスタワーの差し替えと追加アセットの評価

- `Town_Bld_05/07/09/11`（TwistedTower）を Tripo の建物に差し替えた。元の値は `Tools/TerrainGen/tower_swap_backup.json`。同じ系統のガラス高層 `Eco_Building_Grid`（`Town_Bld_01/02/04/06/10/12`）は残っている。
- 追加アセットの評価: 使ったのは `Modular_Rural_Cabin` の `Picnic_Table`（×5、公園23か所中11か所に `Park_NN_Picnic`、`park_tables.py`）。倉庫 `SM_Warehouse_Building`（×4）は見た目は合うが、道路につながる空き地が無く未配置（`warehouse_yard.py` は準備済み。どの候補も私道が家にかかる）。
- 使わなかったもの: Rural の松・キャンピングカー（リアル調）、Old West の商品（小さすぎる）、Procedural Building Generator（リアルなスラム調）、`Power_Pole`（仕様書§11で電柱は禁止）、`Road_Sign`（米国式のひし形標識）。
- 工事マス横の `Prop_Sign_02..26`（米国式の STOP 八角形標識、7本）も同じ理由で世界観に合わない。消すかはユーザー確認待ち。

## 0.43 直近の作業（2026-09-24）: 演出・マップの品質アップ（第1弾）

- 災害: 修理（水が引く・ふたが戻る）と防御（堤防があるときの氾濫・擁壁で防いだ土砂崩れ）を PIE で確認した。川の修理は、水が引きながら徐々に薄くなるよう修正。地震で建物が壊れるとき、家を包む土ぼこりが立ち、がれきが上から落ちて跳ねるようにした。
- 建設: 部品がせり上がるときに足元から土ぼこり、ロードローラーの後ろにも土ぼこり（共通部品 `ADoborokuPuff`）。水門を川をまたぐ本格的な形に作り直した。
- 右マップ: 支流西岸に遊歩道（ベンチ・街灯・並木）を追加。家を追加できる空き区画は無かった。
- 未着手: マップ全体の仕上げ（左マップの余白、マスが歩道からはみ出す部分、損傷した橋の仮モデル等）。

## 0.42 直近の作業（2026-09-23）: 豪雨の氾濫・逆流・雨の強化

- 川の氾濫: 平面6枚の継ぎはぎを、川に沿った1枚の濁流面に置き換えた。濁流の先端が上流から流れ下り、地形の低い所へあふれ、泡立った縁と雨の波紋がつく。堤防がある場合は堤防の内側に収まる。
- 下水の逆流: マンホール3つのふたが吹き飛び、濁った水が噴き上がり、しぶきが落ちて、道路に水たまりが円状に広がる。
- 雨: 太く速く密度の高い雨筋、突風の帯、近景の大粒の雨、濃い霧、稲光を加えた。
- PIE で、氾濫・逆流とも発生から定着までをスクリーンショットで確認済み。修復の演出と、堤防がある場合の氾濫は未確認。

## 0.41 直近の作業（2026-09-23）: 土砂崩れ演出と豪雨演出のクオリティアップ

- 土砂崩れ（豪雨・地震共通）: 茶色の板＋せり上がる岩 → 地形に沿った立体的な土砂の塊（崩れた跡の地層・崖を越える崖錐・麓の扇状地）が上から流れ下り、岩20個・倒木2本が崩れた跡から転がり落ちる。豪雨は小石がこぼれてからゆっくり濡れた泥が流れ、地震は一気に崩れて土ぼこりが立つ。演出カメラは土砂全体が見える位置に変更。修復は土砂が先端から引いていく。
- 豪雨: 雨が上へ昇って見えていたのを修正（ワールド座標で下へ落ちる3層の雨筋、風で少し斜め）。雨の円柱はカメラを中心に囲む方式にし、全景（町全体に雨）→被害地点へカメラが寄る流れに変更。
- PIE で豪雨・地震の土砂崩れ、修復、全景→被害地点の流れを確認済み。**擁壁で防いだとき（小石が崖の手前で止まる）は未確認。**

## 0.40 直近の作業（2026-09-23）: 街区の舗装の作り直し／左マップ右下の道路とローラー

- 街区ピースがばらばらに見える → 旧 `Pave_*`（433枚、ワールド軸の格子＋縁石ピース）を撤去した。代わりに `pave_bands.py` で、歩道の外側に街路と平行な平らな舗装 `Band_*`（280枚）を敷いた。左マップは街区ごとに一続きの舗装面になった。
- 左マップ右下の道路の接続 → 舗装後の車道を、マス6の下で折れる1本の中心線に揃えた（幅1500、角は留め継ぎ）。南の街路とは、街路に直角な連結路でT字に接続した。岩と海の方へ飛び出していた部品も解消した（`road_fix_se.py`、元の状態は `road_fix_se_backup.json`）。舗装前の土の道も同じ形に合わせ、吹き出しの車 `Town_Car_3` は行き止まり区間の上に移した。
- ローラーの挙動 → C++（`DoborokuBuiltSwitch`）で、区間の間をベジェ曲線で走り、向きは前後の位置から求めるようにした。経路は、南の街路の角→連結路→車道→川の手前でUターン→歩道→スタート。PIEで毎フレーム記録し、向きの急な振れがないことと、演出後に手番のブロックが解除されることを確認済み。

## 0.39 直近の作業（2026-09-22 夜）: 追加修正とマップ再構成

- ① 道路舗装の「after」吹き出しが舗装前に出る → ルールの IsBuilt は選択した瞬間に立つので、`ADoborokuFacilityBubble` は同じ MajorIndex の
  `ADoborokuBuiltSwitch.bShownBuilt`（演出で実際に切り替わった後）を見るようにした。
- ② 建設メニューがごく小さく出る → レイアウトをテクスチャの `GetSizeX/Y` から計算していた（エディタでテクスチャがコンパイル中だと仮の小サイズ）。素材の実寸を定数で持つよう修正。
- ③ 港とマスの重なり → `Facility_Harbor` を +X に2300移動。
- ④ 耐震補強の対象を青い家→赤い家（`SM_DT3D_House_B2`）に変更（`Town_House_left_13/14`）。
- ⑤ 複数人数のクイズ → `UDoborokuQuizTurnWidget`（`WBP_Quiz`/`WBP_PostGoalQuiz2` の子 `QuizTurn`）が親の `HumanPlayerRef` を
  「未回答の最初の人間」に毎フレーム差し替え、人間2人以上なら「○Pのばん！」を表示（素材 `T_DT_Speech_1..4`）。
- ⑥ 獲得表示のタイミング → `IsTurnInputBlocked`（自分のフラグを除く）が false になってから0.6秒後に表示し、
  表示中は新フラグ `GameState.bScorePopupBlocking`（IsTurnInputBlocked のOR）で次の手番を止める。
- ⑦ ダムが見えない → ダム(幅15000)が幅1500の峡谷に埋まっていた。`set_height_in_region` で下流の谷をダム幅まで掘り、ダムの下は -700 に
  （削るだけ、土砂崩れ現場は元の斜面を復元、浮いた木30本を除去）。元の高さは `Tools/TerrainGen/dam_region_backup.json`。
- マップ: 右マップをU字道路の内側で再構成（`Tools/TerrainGen/plan_right.py` → `rm_plan.json`、適用 `apply_right.py`、生成物は `RM_*`/`HouseLot_right_*`）。
  東西の生活道路2本＋南北道路（北でU字道路に直角合流、南は港へ）、家6軒を敷地付きで道路に向けて配置、2本の道路の間は下水処理場予定地、南に公園。
  平行合流していた北の脇道（`Town_Street_113-120`）ほか旧スタブは削除。中央の島: 連絡路で島の道路と2本の街路を接続し、家3軒を敷地付きで再配置
  （LowPoly 3軒 center_26/27/32 は重なるため削除）、下の街路は海沿いの散歩道に。⑪ `Center_Plaza`/`Center_Parking` を通りまで延長、`Lot_Base_Bld_00` に小道。
  **未着手**: 左マップの余白・森との境界の段階的な緑地・川沿い遊歩道の追加。

## 0.38 直近の作業（2026-09-22 後半）: 不具合修正まとめ（災害/ミニゲーム/ゴール/結果画面/一人称/赤い家）

- **テスト用の道具**: `UDoborokuDebugLibrary`（C++）の `SetPropertyByName(obj, name, "値")` / `GetPropertyByName` —
  PIE中にPythonの `set_editor_property` が「cannot be edited on instances」で拒否するBP変数も書ける。
  `GameState.DebugFixedDice`（int, 0=ランダム）で `RollDice` の出目を固定できる（`SetPropertyByName(gs,"DebugFixedDice","3")`）。
- **①「災害マスで何も起きない」**: 地震の候補「建物の損傷」(DT_Damages 5) と建物の耐震補強 (Prevention 1) に演出が一切無かった。
  新規 `ADoborokuQuakeBuildings`（`Disaster_QuakeBuildings`、対象 `Town_House_left_13/14`、がれき `Quake_Rubble_00..13`）:
  補強完成→赤い耐震住宅(`SM_DT3D_House_Stylized`)へ差し替え／被害→揺れ・傾き・がれき（修復まで残る）／防御→揺れるが無事／修復。
  ブロックフラグ `GameState.bQuakeEventBlocking`（`IsTurnInputBlocked` のOR と `DoborokuShowArbiter` の `GShowFlags` に追加済）。
  地震で起きた土砂崩れ(3)は豪雨アクタが雨なし・揺れで見せるようにした。フリーズ自体は §0.37 の修正後は再現せず。
- **⑨ 赤い家**: 筋交いのある赤い家 = `SM_DT3D_House_Stylized` を耐震補強済みとして扱う（ユーザー指示）。マップ上の9棟は
  LowPoly/B2 に置換し、補強完成時だけ上記2棟が赤い家になる。差し替え時は per-actor の OverrideMaterials を外す（残すと柄が崩れる）。
- **④ ゴール前に結果画面**: ゲーム終了は `TakeTurn`（=サイコロを振った瞬間）で確定し、`OnGameEndHandler` が1.5秒後に `L_Result` を開いていた。
  `WaitGameEndPresentation`（0.3秒ごとに `IsTurnInputBlocked` を確認、60秒で打ち切り）を挟み、演出が全部終わってから
  `bGameEndPending` → `SaveResultsToGameInstance` → `OpenLevel`。
- **② ミニゲーム後の手番**: `SaveStateForMinigame` が `ProcessCellEvent`（=`AdvanceTurn` より前）で呼ばれていたので、戻ると同じ人がもう一度振っていた。
  保存をレベル遷移の直前（到着後の `bMinigameLevelTransitionPending` 分岐、Delay→OpenLevel の前）へ移動。
  **画面2分割**: ミニゲームが追加したローカルプレイヤーを誰も消していなかった。`UDoborokuGameLibrary::RemoveExtraLocalPlayers` を GameMode の BeginPlay 先頭で呼ぶ。
- **③ 橋の車**: `Bridge_Traffic_W/E` の Path が橋の中心線から横に780ずれていた → 橋区間を中心線に、`LaneOffset` 430→380。
- **⑥ 豪雨と堤防**: 仕様どおり「ダム→川の氾濫、堤防→市街地の浸水」（ルールは変更なし）。堤防完成後の川の氾濫は
  水面を堤防の内側幅（横スケール46）に収め、メッセージも「ダムがないので増えたが堤防が町を守った」に。
- **⑤ 結果画面のアニメ**: `PlayAnimation`（ブレンドなし・ループで倒れる動きが繰り返し）→ テンプレートAnimBP `ABP_ResultBlend`（Slotのみ）＋
  `UDoborokuGameLibrary::PlayResultAnimation`（名前に Idle/Clap を含むものはループ、他は1回再生して最後のポーズを保持、拍手へ0.6秒クロスフェード）。
- **⑥ 一人称のカクつき**: `WalkPOVCamera` が駒にアタッチされていて、マスの角で駒の向きがスナップすると同じフレームでカメラも回っていた（1フレーム7〜22°）。
  `bAbsoluteRotation=true` にして RInterp のみで追従（速度5→3）、歩き始めの1フレームだけ駒の向きへスナップ（`bPOVStarted`）。

# 引継ぎメモ（最終更新: 2026-09-22）

- **新規UI（すべてC++のUUserWidget、ウィジェットツリーもコードで構築）**:
  - `UDoborokuDiceTurnWidget`（`WBP_TurnHUD` の子 `DiceTurnUI`、左下）: 旧「いまのばん/でため/サイコロを振る」黒ボックス(`Panel`)は非表示。
    状態は GameState から毎フレーム判定（Hidden / 人間の振る前 / CPU待ち / 回転中 / 出目表示）。クリック=振る→止める→移動確定（既存の Request* を呼ぶだけ）。
    素材 `/Game/Doboroku/UI/DiceTurn/T_DT_*`（結果パネルは焼き込みの「3」とサイコロを消した下地 `*_Base` を作って取り込み）。
    **非表示時に Collapsed にすると Tick が止まって二度と戻らない** → 常に SelfHitTestInvisible＋不透明度0で隠す。
  - `UDoborokuConstructionMenuWidget`（`WBP_ConstructionChoice` の子 `ConstructionMenu`）: 建設モードだけ新UI、グレードアップモードは旧UIのまま。
    行の状態は `GetConstructionOptionInfo`＋`MajorConstructionStates[i].IsBuilt`、決定は `SubmitConstructionChoice(i/-1)` → 親WBPを閉じる（旧ボタンと同じ）。
    マウス（ホバーで選択・クリックで決定）／キー・パッド（上下左右・A=Enter/Space・B=Esc）。素材 `/Game/Doboroku/UI/Construction/T_CM_*`。
  - `UDoborokuScorePopupWidget`（`WBP_PlayerHUD` の子 `ScorePopup`）: 各プレイヤーの `GetTotalTownPoints`/`Coins` の増減を記録し、
    駒が止まってから `Img_Card0..3` の下に「+2 ポイント」「-3 コイン」を浮かべる（2.4秒）。フォントは `F_PipeCleanerJP`。
  - 取り込み時に青っぽいPNGが `TC_NORMALMAP` と誤判定された（緑の四角に見える）。UI用テクスチャは `TC_DEFAULT`＋sRGB を確認すること。
- **マップ**: ⑩ 道路舗装で「マスの通り道」が車道になっていた → 舗装時は `Route_Walk_00..05`（他区間と同じ歩道タイル）に変わる（車道版 `Paved_Town_DirtRoad_*` は削除）。
  ⑧ ゴール左下の孤立車道 `Town_Road_27` と車 `Town_Car_2` を削除。

  ⑦ 歩道/街路タイルが車道(`SM_road_009`)に食い込んでいた13枚を機械判定で修正（長さ方向に切り詰め7・全体が車道上の6枚は削除）。
  判定スクリプトは scratch の `ana.py`/`trim.py` 相当（向き付き矩形のSAT判定）。**残課題**: 右マップ (-35000,9000) 付近の脇道は
  ループ道路にほぼ平行に合流しており、タイル調整では収まらない（今は端に草地の隙間）。④の道路網見直しで接続し直すこと。
  ⑪（区画タイルの孤立: `Center_Plaza`/`Center_Parking`/`Lot_Base_Bld_*`）と ④ 町並み全体の改善は未着手。

## 0.37 直近の作業（2026-09-22）: 災害マスでフリーズする不具合（演出どうしのデッドロック）

- **原因**: マップ演出（橋 `ADoborokuBridge`／豪雨 `ADoborokuRainDisaster`／建設 `ADoborokuBuiltSwitch`）とゴール後クイズは、
  どれも「自分の予約フラグを立てる → **自分のフラグだけ**外して `IsTurnInputBlocked` を見る → false なら開始」という作り。
  災害はサイコロを振った瞬間（`ProcessCellEvent`）に確定するので、駒の歩行やマス説明UIでブロックされている間に
  **別の演出（橋の修復・建設演出・ゴール後クイズの予約など）が同時に予約されると、互いに相手のフラグを見て永遠に待ち合う**。
  PIEで再現: 豪雨＋橋の修復をマス説明UI中に同時予約 → 2つのフラグが立ったまま解除されず、ターンが進まなくなった。
- **修正**: 新規 `Source/doboroku_dev/DoborokuShowArbiter.h/.cpp`。
  - `IsTurnBlockedIgnoringShows`: `bBridgeEventBlocking` / `bRainEventBlocking` / `bConstructionEventBlocking` /
    `bPostGoalQuizQueued` を**全部**一時的に外して `IsTurnInputBlocked` を評価する。
  - 共通の再生枠（`Acquire`/`Release`/`IsSlotFree`）で、同時に再生されるのは1つだけ。旧 `GActiveShow`（建設演出どうしだけの排他）は廃止。
  - ゴール後クイズ（Blueprint）は従来どおり自分の予約フラグだけ外すので、マップ演出がすべて終わってから始まる。クイズ実施中は
    `bPostGoalQuizPending` がブロック条件に入っているので、マップ演出が割り込むことはない。
- **検証（PIE）**: 修正前にデッドロックした条件で、①橋＋堤防の建設演出の同時予約 → 橋 → 堤防 → カットイン → 解除、
  ②豪雨＋ダム建設の同時予約 → ダム → 豪雨 → 解除、のように順番に再生されることを確認。

## 0.36 直近の作業（2026-09-22）: 吹き出しの表示時間／CPU防災マスの結果表示

- **NPCの吹き出し**（`ADoborokuFacilityBubble`・`ADoborokuTrafficCar`）: 「駒が範囲内にいる間ずっと表示」から
  「**範囲内に新しい駒が入った瞬間から `ShowTime`（5秒）だけ表示**」に変更。範囲内の駒を集合（`NearPieces`）で持ち、
  前回のチェックで範囲外だった駒が入ったときだけ表示を始める。居続ける駒では再表示しない。いったん出て再び入れば出る。
  セリフが変わる瞬間（建設完了・橋が開通して車が動き出した瞬間）は、範囲内に駒がいれば一度だけ出す。`LingerTime` は廃止。
  PIE実測: 1P到着→5.0秒で消える→居続けても出ない→2P到着で再び5.0秒。
- **CPUが防災マスで何をしたか表示されないことがある — 原因**: `HandleDisasterPreventionCell` のCPU分岐で、
  防災設備を4つ試して全部建てられなかった場合（コイン不足など）の最後の `else` が、どこにも続かない別の
  `Has Active Damage` ノードに繋がっていて、修復も点検も `SetCPUActionResult` も通らずに終わっていた。
  **修正**: その `else` を、「全部建設済み」の場合に使っている `Has Active Damage → 分岐 → 修復／点検` の流れへ繋ぎ替え
  （孤立した旧ノードは残置）。CPU分岐からの全経路（防災20本・建設12本）が必ず `SetCPUActionResult` を通ることを
  exec経路の総当たりで確認。PIEでコイン0のCPUに防災マスを処理させ、「3P が ぼうさいしせつを てんけんしました」の表示を確認。

## 0.35 直近の作業（2026-09-22）: 灯台／車の吹き出し／堤防を両岸に作り直し

- **灯台** `Facility_Lighthouse` を ×1.5（足元が基準点なので位置はそのまま）。
- **車の吹き出しが車から離れて出る — 原因**: `UDoborokuSpeechBubble` の `SetAlignmentInViewport`（しっぽの先を投影点に合わせる設定）を
  作成時に1回しか呼んでおらず、**`RemoveFromParent` → `AddToViewport` で再表示されると Alignment が (0,0)＝左上角基準に戻る**。
  駒が離れて吹き出しが一度消えた後は、しっぽが車の約100px右下に出ていた。`DoborokuTrafficCar.cpp` / `DoborokuFacilityBubble.cpp` の
  両方で、`AddToViewport` の直後に毎回 `SetAlignmentInViewport` を呼ぶように修正（ビルド成功、PIEで橋西側のバンを指すことを確認）。
- **堤防（大型工事・堤防）を作り直し**: 旧 `Facility_Levee`（コンクリート護岸を1本、川の中に立てただけ）は削除。
  - 地形: `Tools/TerrainGen/levee_terrain.py` が `Water_River_Main` のスプライン（`river_main.json`）基準で、本流の岸を
    「平らな河床（〜1.5w）→ 一定勾配の斜面（〜2.2w）→ 平らな堤防敷（+1200）」に削り直し（`hm2017_deep.png` → `hm2017_levee.png` を
    `import_heightmap`。変化は最大407）。w＝スプライン幅÷5.4＝carve_rivers の半幅。区間はスプライン距離 12000〜41500（峡谷の入口と擁壁の斜面は除外）。
  - メッシュ: `Tools/TerrainGen/build_levee_ue.py`（エディタ内で exec）が GeometryScript のスイープで、岸の上端の線に沿って
    **護岸（斜面のコンクリート）＋堤体（前面・天端コンクリート、高さ600）＋裏法（芝）** を作る。東岸6区間 `Levee_E1..6`（峡谷手前〜橋の手前）、
    西岸4区間 `Levee_W1..4`（擁壁の下流〜`Town_Bld_00` の手前）、フォルダ `Facilities/Levee`、Movable・常時ロード。
    マテリアル `/Game/Doboroku/Map/Materials/Levee/MI_Levee_Concrete|Grass`（M_Dirt の子）。
  - 東岸の遊歩道 `River_Walk_06..13` とベンチ・街灯・木を 140〜420 外側へ移動。川に突き当たる道路2本は堤防の裏で行き止まる形のまま。
  - `BuiltSwitch_Levee`: 位置 (300,7000,0)、`ShowWhenBuilt` = E6,E5,W1,E4,W2,E3,W3,E2,W4,E1（下流から東西交互にせり上がる）、
    カメラ (0,-17000,15000)/pitch -45、RevealSpan 3.0。PIEで建設→せり上がり→完成メッセージ→ブロック解除まで確認。
  - 再生成: `python levee_terrain.py hm2017_deep.png river_main.json hm2017_levee.png levee_plan.json` → import → build_levee_ue.py。

## 0.34 直近の作業（2026-09-22）: 建設・防災で選べない不具合／道路舗装の見た目

**②③建設マス・防災マス（とクイズ）で白いボタンをクリックしても反応しないことがある — 原因**: ターン開始カットイン
`WBP_TurnStart` は `StartNextRound`（ラウンド最後のプレイヤーがサイコロを振った瞬間）で **Z50** で画面に追加され、
その人の演出が終わるまで Root の RenderOpacity=0 で待機する。子の全画面 `BlackOverlay`・`TurnStartPanel`・`TurnNumberImage` が
Visibility=Visible のままだったので、同じ人の建設/防災/クイズ画面（Z0）の上を見えない黒幕が覆い、クリックを全部吸っていた。
1P がラウンドの最後の手番になったときだけ起きる（手番はラウンドごとにずれる）＝「ときどき」。
→ 3つの子を HitTestInvisible に変更（演出専用なのでクリック不要。グラフは Visibility を触らない）。

**①道路舗装の吹き出し**: 吹き出しの判定（`MajorConstructionStates[0].IsBuilt`）は正しかったが、道路舗装を建てても地図の見た目が
変わらなかったため、CPU が建てた後の「舗装後」吹き出しが不自然に見えていた。→ 新規 C++ `ADoborokuBuiltSwitch`
（`Source/doboroku_dev/DoborokuBuiltSwitch.*`）: `MajorIndex` の IsBuilt が true になったら `ShowWhenBuilt` を表示・`HideWhenBuilt` を
非表示。`IsTurnInputBlocked` が false になってから切り替える（CPU が建てたときは結果表示の後に変わる）。初回読み取り（新規・ミニゲーム
復帰）は即反映。`ShowWhenBuilt` はエディタでは一時非表示（OnConstruction）。レベルに `BuiltSwitch_RoadPaving`（MajorIndex 0）と、
土の平面8枚（`Town_DirtRoad_00..05`・`Route_CarDirt_06`・`Town_DirtShoulder_Paving`）に重ねた `Paved_*`（SM_road_009、幅=平面幅、
長さ=平面長、yaw=平面yaw−90、z=平面z+8、フォルダ `Town/PavedAfterBuild`）を配置。PIE で BuildMajorConstruction(0) → 次のTickで
土→舗装路に切り替わることを確認。
**気づいた仕様差（未対応）**: 仕様§7.1「CPUは実行可能な候補からランダムに選択」だが、`HandleConstructionCell` の CPU 分岐は候補を先頭
（道路舗装）から順に試すので、序盤の CPU はほぼ道路舗装を建てる。


## 0.33 直近の作業（2026-09-21）: クイズ不具合4件の修正（通常クイズ・ゴール後クイズ）

**①選んでいないのに答えが出る／②選べない — 原因**: 20秒タイムアウトとCPUの回答が `StartRegularQuiz`（サイコロを振った瞬間）から
始まっていた。駒の歩行・マス説明UI（ボタンで閉じるまで待つ）の間に時間切れで解決し、クイズ画面が出た時点で既に発表済みになっていた。
しかもタイムアウトは通常の `Delay(20)`（2回目の呼び出しは無視される）で、前のクイズのタイマーが次のクイズを打ち切ることもあった。
- `GameState::BeginQuizAnswering`（新規関数）= 参加者ループでCPU回答開始 → `QuizTimeoutWatcher`。GameMode がクイズ画面を
  `AddToViewport` → `Set bQuizWidgetVisible` した直後に呼ぶ。`StartRegularQuiz` 側の旧ループは切り離し（死に配線）。
- `QuizTimeoutWatcher` の `Delay` → `RetriggerableDelay(20)`。
- `SubmitQuizAnswer` の受付条件に「`QuizParticipants` に含まれる AND 未解決」を追加（ゴール済み人間の押下が回答数に数えられ、
  CPUが答える前に打ち切られるのを防ぐ）。
- `WBP_Quiz` Tick のボタン無効化条件に「参加者でない OR 解決済み」を追加。**しかも分岐の先が D ボタンにしか繋がっておらず、
  A〜C の SetIsEnabled は孤立していた**ので A→B→C→D に繋ぎ直した。
- `StartRegularQuiz` の冒頭で全プレイヤー（ゴール済み含む）の `CurrentQuizAnswerIndex` を -1 に戻す（前のクイズのバッジが残るため）。
- `WBP_Quiz` に案内帯 `NoteBorder`/`TXT_Note` を追加。人間が参加者でないとき「ゴールしたので みているだけ です」を表示。

**③全員回答後に1秒止めてから発表**: `GameState::QuizRevealPause`(1.0) と Custom Event `QuizRevealAfterPause`
（`RetriggerableDelay(QuizRevealPause)` → 未解決なら `bQuizNeedsResolve=true`）。`SubmitQuizAnswer` の全員回答時はこれを呼ぶ。

**④ゴール後クイズ**:
- UI: `WBP_Quiz` を複製した `WBP_PostGoalQuiz2` に差し替え（問題名・解決フラグ・参加者・Submit・Close・Bind をゴール後クイズ用に付け替え、
  案内帯は常時表示「ゴールごクイズ　ゴールした人だけが こたえるよ（せいかいで ちしき＋1）」）。GameMode は
  `PostGoalQuizWidgetRef2` に保持。旧 `WBP_PostGoalQuiz` は未使用。
- 実施タイミング: 以前はラウンド最後の演出が終わった瞬間に「0.4秒ポーリングの開始」と「次ラウンドの手番・カットイン」が競合していた。
  `bPostGoalQuizQueued` を新設し `IsTurnInputBlocked` に OR、`TryStartPostGoalQuiz` の入口で true、判定直前だけ false にして
  `IsTurnInputBlocked` を見る（橋・豪雨演出と同じ方式）。`InitializeGame` でリセット。→ 仕様§13どおり「ゴール後クイズ → 次ラウンド」。
- `SubmitPostGoalQuizAnswer` に参加者チェックを追加し、全員回答時は `PostGoalRevealAfterPause`（1秒後に `ResolvePostGoalQuizResults`）。
- `StartPostGoalQuiz` で全プレイヤーの `CurrentQuizAnswerIndex` を -1 にリセット（参加しないCPUの前回バッジが残るため）。

**PIE検証**: 通常クイズを起動して17秒放置 → 回答数0のまま（画面が出るまで進まない）→ 画面を開いてからCPU回答 → ちょうど20秒後に発表。
4人目の回答から約1秒後に発表。ゴール後クイズ: 予約で進行停止 → 新デザインで表示 → 1Pが正解で知識+1・コイン変化なし・回答数+1 →
閉じた後に次ラウンド（2P）開始。ゴール済み1Pの通常クイズのクリックは受け付けない。
**追加修正（2026-09-22、ユーザー再報告「まだ選んでいないのに答えが出ることがある」）**: タイマー開始を画面表示時に遅らせた結果、
**前のクイズAの20秒タイマーが、次のクイズBの開始（`bQuizResolved=false`）後・画面表示前に切れて、Bを打ち切っていた**
（`RetriggerableDelay` は次の呼び出しでしかリセットされないので、Bの画面が出るまでAのタイマーが生き残る）。
→ `QuizSerial`（`StartRegularQuiz` で+1）と `QuizTimerSerial`（`BeginQuizAnswering` で `=QuizSerial`）を追加し、
`QuizTimeoutWatcher` は `AND(NOT bQuizResolved, QuizTimerSerial==QuizSerial)` のときだけ解決する。
ゴール後クイズのタイムアウトも `Delay` → `RetriggerableDelay`（開始と同時に張るので番号は不要）。
PIE: Aを全員回答で早期終了→閉じた直後にBを起動（画面は出さない）→Aのタイマー満了(85.1)を過ぎてもBは未解決のまま、を確認。
**発表の見せ方**: 正解ボタンに金色の太枠（`Glow_A〜D`、`BtnBox_X` 内の Border、発表時だけ表示）＋`BtnBox_X` を1.08倍、
不正解は Opacity 0.3、パネル上の帯に「せいかいは X ！」。**正解ボタンが灰色にくすんでいた原因は、回答後に SetIsEnabled(false) で
無効化していたこと**（無効ウィジェットは Slate が減色描画する）。Tick の無効化条件を「(回答済み OR 非参加者) AND 未発表」に変え、
発表後は通常表示に戻す（クリックは GameState 側が解決済みで拒否）。WBP_Quiz / WBP_PostGoalQuiz2 の両方に適用。
**タイマー表示（2026-09-22）**: `TXT_TimerLabel`（残り時間）を Collapsed。`TXT_TimerCount` のスロットを
VAlign=Top・Padding.Top=26（中央揃えにすると日本語フォントの行高で下にずれる）にして円の中心へ。Tick の残り秒 `SetText` の手前に
`Branch(OR(解決済み, 回答数 >= 参加人数))` を挟み、全員回答以降は数字を止める（then は元の続きへ直結）。WBP_Quiz / WBP_PostGoalQuiz2 両方。
PIE: 全員回答時「6」で停止 → 発表後も「6」のまま。
**未確認**: 実プレイでゴール済み1Pが通常クイズを見る画面のボタン表示（A〜Dの配線修正後）。なお PIE のゲーム内時間は実時間より速く進む
（10秒待つ間に約17秒）ため、タイマー表示も速く減って見える。

## 0.32 直近の作業（2026-09-21）: 泳ぎの開始・終了のタイミングと地面へのめり込みを修正

ユーザー報告「泳ぎはじめが早くて地面に少しめり込む。泳ぎ終わりが遅く、そこでも地面にめり込む」。

**原因**: 泳ぐかどうかを固定の箱 `SwimZone` だけで判定していた。箱が両岸の陸地まではみ出していたため（開始側約1,900、終了側約400）、
陸の上で泳ぎに切り替わり、腰を水面の高さ（z=-150）に合わせる処理で体が地面に埋まっていた。

**修正**（`Source/doboroku_dev/DoborokuBridge.*`、C++、ビルド成功）:
- 足元の地面が水面より `SwimMinDepth`(150) 以上深いときだけ泳ぐ（Landscape をライントレースで取得）。
- 岸に上がる動きは「駒の移動速度×動きの長さ（0.8秒）先の地面が浅い」で開始。上がり終わりがちょうど水際になる。
- 泳ぎのポーズは足が後ろに、上がる動きは手と頭が前に大きく伸びるので、泳ぎ始めは体を少し前から始めて戻し（飛び込み）、
  上がる動きの間は少し後ろへ下げる（減速して岸をつかむ）。前に出す量はモデルごとに違うので、泳ぎ始めのフレームで実測している。
- 泳ぎに切り替えた最初のフレームで基準ポーズ（直立）が一瞬出ていたのも修正。

**PIE検証**: マス6→7の横断で、泳ぎの開始は水際（地面-340）、終了も水際（地面-234）。毎フレーム手・頭・足先の真下の地面と高さを比較し、
手番の駒では上がる動きの間のめり込み0、泳ぎ始めも水深約800の川底で3フレーム足先が触れるだけ。飛び込み直後と上がり終わり直前の
スクリーンショットでも岸へのめり込みがないことを確認。

調整用パラメータ（橋アクタ `Facility_Bridge` の Bridge|Swim）: `SwimMinDepth` / `SwimEntryMargin` / `SwimEntryTime` / `SwimExitPullback`。


## 0.31 直近の作業（2026-09-21）: ミニゲーム復帰時にゲーム開始説明画面が出る不具合を修正

`BP_DoborokuGameMode::StartGameEvent` は新規ゲームとミニゲーム復帰の両方で通る。末尾の `Delay` の後が
`Call ShowGameStartExplanation` に直結されていたため、復帰のたびに説明画面が出ていた。`Delay.then → Branch(bWasRestoringGame)`
を挿入し、復帰時は説明を飛ばして既存の `Schedule Next Turn` へ、新規時だけ `ShowGameStartExplanation` へ進むようにした。
PIEで確認：新規ゲームでは説明画面が表示され、`SaveStateForMinigame` → `OpenLevel(Doboroku_Main)` の復帰経路では
説明ウィジェットが生成されず、1Pがそのままサイコロを振れる状態で再開する。


## 0.30 直近の作業（2026-09-19）: 【重大】ゴール判定の誤判定・ゴール人数の過剰カウントを修正

ユーザー報告「通常モードでゴールした人数のカウントが壊れている。ゴールしていないのにゴール判定をすることがあり、
最終的にプレイヤーの人数よりゴールした人数が多くなる」。

**原因**: `BP_DoborokuPlayerState::MoveAndCheckGoal` の戻り値 `ReachedGoal` が、`Branch` と共有の純粋式
`(BoardPosition + DiceValue) >= 28` に直結されていた。Blueprint の純粋ノードは消費ノードが実行されるたびに
再評価されるため、Return ノードの実行時（`Set BoardPosition` で移動後）に**移動後の位置＋出目**で再計算されていた。
例：位置19で出目5 → 位置24に移動（ゴールしていない）なのに `24+5=29 ≥ 28` で `ReachedGoal=true`。`TakeTurn` は
これで `RegisterPlayerGoal` を呼ぶので、同じプレイヤーがゴール前に何度もカウントされ、`GoaledCount` が人数を超えていた。
誤登録されたプレイヤーには `GoalOrder` も付くため、最終順位（`GetPlayerRankKey`）にも影響していた。

**修正**:
1. `MoveAndCheckGoal` の `ReachedGoal` を新しい純粋式 `BoardPosition >= 28`（移動後の位置で判定）に付け替え。
2. `GameState::RegisterPlayerGoal` の先頭に `Branch(Player.GoalOrder == 0)` を追加し、同じプレイヤーの二重登録を無視。

**PIE検証**: 修正前に `MoveAndCheckGoal` を出目 6,6,6,5 で呼んで `(24, True)` が返ることを再現。修正後は同じ手順で
`(24, False)`、さらに出目2で `(26, False)`、出目6で `(28, True)`・`HasGoaled=True`。`RegisterPlayerGoal` を同じ
プレイヤーに2回呼んでも `GoaledCount` は1のまま、別プレイヤーは `GoalOrder=2` になることを確認。
`BP_DoborokuPlayerState` / `BP_DoborokuGameState` ともに `BS_UP_TO_DATE`・保存済み。


## 0.29 直近の作業（2026-09-17）: CPUがマスに止まった時の行動結果UI（`WBP_CPUActionResult`）を新規追加

ユーザー報告「今現在の実装だとCPUがマスに止まった際のイベントマスのUIがクイズマス以外でてこない」への対応。

**原因は不具合ではなく設計上の欠落**: `BP_DoborokuGameState::HandleConstructionCell` /
`HandleDisasterPreventionCell` はどちらも関数の先頭が `Branch(Player.IsCPUPlayer)` で、CPU側の分岐は
候補を順に試す自動解決チェーン（`BuildMajorConstruction` / `UpgradeMajorConstruction` /
`BuildDisasterPrevention` / `RepairDamage` / `InspectDisasterPrevention`）を同期実行して終わるだけ。
ディスパッチャ放送も pending フラグのセットも一切ないため、`OnCellScreenConfirmedGameModeHandler` の
分岐チェーンに到達せずUIが構造的に出なかった。クイズマスだけCPUでもUIが出るのは、クイズが「止まった人が
誰であれ未ゴール全員が同時回答する」設計だから。ミニゲームマスは別原因（デバッグ用の
`bDebugSkipMinigame` が既定ON、開発中はこのまま維持する方針）。

**採用方針（ユーザー選択）**: 選択操作を伴わない「結果表示専用UI」を1枚新設。既存の
`WBP_ConstructionChoice` / `WBP_DisasterPreventionChoice` には手を入れない。

**実装内容**
- GameState に `CPUActionResultText` / `ScratchCPUActionText` / `CPUActionResultPlayer` /
  `bCPUActionResultPending` / `bCPUActionResultWidgetOpen` / `CPUActionResultDisplayTime`(既定2.5秒) を追加。
- 新関数 `SetCPUActionResult(Player, Kind:int, RowName:FName)` — Kind(1=主要建設 / 2=グレードアップ /
  3=防災建設 / 4=修復 / 5=点検 / 6=何もできなかった)で分岐し、対応DTから `DisplayName` を引いて
  `「2P が 堤防 を たてました」` のような文言を組み立てて保存し pending を立てる。DT引きを関数内に集約した
  ので、呼び出し側24箇所はノード1つ足すだけで済む。
- 新関数 `CloseCPUActionResult()` — 2つのフラグをクリア。
- 呼び出しを、各 Build/Upgrade/Repair の `Success` を受ける `Branch` の**未使用だった `then`**（計20箇所）、
  `Inspect` の `then`（1箇所）、各チェーン末尾 `Branch` の**未使用だった `else`**（失敗時、計3箇所）に挿入。
  既存の配線は一切切っていない。24ノードすべてが CPU 分岐からのみ到達可能であることを、exec到達可能性の
  DFSで機械的に検証済み（人間の点検で誤発火しないことの確認）。
- ゲート: `IsTurnInputBlocked` に pending と widgetOpen の**両方**をOR、`IsCellScreenVisible`（カメラ凍結）
  には **widgetOpen のみ**をOR（pending は `TakeTurn` 同期時点で立つため、凍結条件に使うと駒が歩く前から
  カメラが固まる — §23 の教訓）。`InitializeGame` の先頭で両フラグをリセット。
- GameMode に `CPUActionResultWidgetRef` を追加。`OnMoveConfirmedGameModeHandler` が
  `bCellScreenConfirmPending` を立てる OR チェーンに `bCPUActionResultPending` を追加し、
  `OnCellScreenConfirmedGameModeHandler` の else チェーン末尾に新ブランチ → pending クリア →
  `CreateWidget` → `AddToViewport` → widgetOpen=true を接続。
- `WBP_CPUActionResult`: RootCanvas > PanelBorder（角丸24px・金色アウトライン・濃紺 A=0.86、画面下部の帯）
  > Txt_Message（40px・中央・白）。Construct で GameState の `CPUActionResultText` を読んで表示し、
  `RetriggerableDelay(CPUActionResultDisplayTime)` 後に自力で閉じる。ディスパッチャ購読ではなく保存値の
  読み取りなので、遅延生成でも「購読前の放送を取り逃がす」問題が起きない。

**PIE検証済み**: 建設マス・防災マスを実際の到着シグナル経路（`ProcessCellEvent` →
`OnMoveConfirmedGameModeHandler` → `RequestConfirmCellScreen`）で走らせ、マス説明UIの後に正しく開く →
正しい文言（「2P が 堤防 を たてました」「3P が 建物の耐震補強 を たてました」）→ 2.5秒で自力クローズ →
両フラグクリア → ターン再開 まで確認。6種類の Kind すべての文言も個別に確認。

**未対応（要判断）**: 表示時間の `WBP_DebugSettings` へのスライダー追加、資金マス／災害マスの結果表示
（spec §12.2 の獲得演出）。


## 0.28 直近の作業（2026-09-16）: 「7ターンモード」ボタンの白文字透過を修正(2回目、真因判明)

§0.27の直後、ユーザーから「白文字がまだ透過されている」と再報告。原因調査したところ、**§0.27で
「白文字修正版」として差し替えたファイル自体に不具合が残っていた**——画像の外周(背景)は正しく
アルファ0だったが、**白文字の内部ピクセルがA=0〜2(ほぼ完全透明)のままRGBだけ255,255,255**という
局所的な不具合で、これは自分が行った「コーナー1点だけのアルファチェック」では検出できていなかった。
ユーザー提供の2回目の修正版(`7ターンモード_丁寧切り抜き_統一サイズ_完全白文字版.png`)を、今度は
**文字が描画されている座標を実際にピクセルサンプリングしてA=255であることを確認してから**
インポート。クロップ後のサイズは前回と同一(443×126)のためアンカーボックス変更は不要。
`capture_preview`で白文字が正しく不透明に表示されることを確認済み。詳細な教訓はCLAUDE.md/AGENTS.mdの
該当箇所を参照。

## 0.27 直近の作業（2026-09-16）: ユーザー提供の「統一サイズ」素材に差し替え、§0.26のクロップ回避策を解消

ユーザーが§0.26で報告したサイズ不一致を受けて、`通常モード`/`7ターンモード`ボタンと人数アイコン
(1人〜4人)について、**きちんと統一されたサイズで作り直した**新素材(`*_丁寧切り抜き_統一サイズ.png`、
`Docs/モード選択画面/`と`Docs/プレイヤー人数・cpu選択画面/`に格納)を提供いただいたため差し替え。

新素材は6点とも同じ460×620キャンバスで、本物のアルファ(チェッカー柄焼き込みなし)。ただし可視
コンテンツの余白比率はキャンバス全体には対応していない(バナー系は上下に大きな余白)ため、既存の
「アルファbboxでクロップしてから使う」手順を踏襲——クロップした結果、`通常モード`(aspect 3.492)と
`7ターンモード`(aspect 3.516)がほぼ完全に一致(差0.7%)することを確認、§0.26で受け入れていた
歪み(クロップ後アスペクト比とボックスのアスペクト比の不一致による軽い縦伸び)が不要になったため、
両ボタンのアンカーボックスの高さを新しいアスペクト比に合わせて再計算(幅はパネル列の幅のまま据え置き、
上端Y座標も据え置きなので高さが少し縮み、次の要素との間に若干の余白ができるのみ)。人数アイコン4点も
同様にクロップ→各アイコン自身のアスペクト比でボックス幅を再計算。

`capture_preview`で両画面とも歪みゼロ・サイズ完全一致を確認、実PIEでもクリック動作を確認済み。

## 0.26 直近の作業（2026-09-15）: 「7ターンモード」ボタンのサイズをモックアップに合わせて修正

`Docs/モード選択画面/モード選択画面.png`と比較して、`通常モード`(緑)ボタンに対して`7ターーンモード`
(青)ボタンが明らかに小さく見える不具合を修正。両ボタンの`CanvasPanelSlot`アンカーは既に完全に同一
だったため、原因は**テクスチャ内部の可視コンテンツ(ピル形状)がキャンバス全体に対して占める余白比率
の違い**——前セクション(§0.25)で差し替えた新しい`T_ModeSevenTurn`ソース画像は、上下に大きな透明余白
が焼き込まれており(可視部分は高さの55%のみ)、`通常モード`側(可視部分は高さの80%)より明らかに縮んで
見えていた。

PowerShellでalpha bbox(実際の可視ピクセルの外接矩形)を実測してキャンバスに対する比率を比較し原因を
特定、`T_ModeSevenTurn`の元画像をそのbboxでクロップして再インポート(ボックス自体は変更せず)。クロップ
後の画像アスペクト比はボックスと完全一致しないため多少の縦方向の引き伸ばしは残るが、`capture_preview`
での拡大確認では気にならないレベルで、通常モードとほぼ同じ大きさ・見た目にそろった。実PIEでも
`Btn_Start`クリックまで確認(モード選択パネル自体はエディタのContent Browserパネルにビューポートが
隠れて画面キャプチャできなかったが、`capture_preview`は本物のSlate描画パスと同一なので視覚確認として
十分と判断)。詳細はCLAUDE.md/AGENTS.mdの該当箇所を参照。

## 0.25 直近の作業（2026-09-15）: プレイヤー人数・CPU選択画面＋7ターンモードボタンの素材差し替え

`Docs/プレイヤー人数・cpu選択画面/プレイ設定_UIパーツ_修正版/`の7点で、以下のテクスチャを差し替え:
`T_PIcon1〜4`(1〜4人アイコン、それぞれオレンジ/青/赤/緑の色分けに一新)、`T_PlayerCountHeader`/
`T_CPUStrengthHeader`(緑/青のバナー見た目を刷新)、`T_ModeSevenTurn`(タイトル画面の「7ターンモード」
ボタン)。

**7点中4点(`1人.png`/`2人.png`/`7ターンモード.png`/`プレイヤーの人数.png`)がチェッカー柄をRGBに
直接焼き込んだ非透過ファイル**(以前`T_TitleLogoOnly`等で発覚したのと同じAI生成画像特有の問題)
だったため、新しい色ベースの一括判定スクリプトで透過化してから再インポート(詳細はCLAUDE.md/
AGENTS.mdの末尾を参照 — 境界フラッドフィルでは届かない"完全に囲まれた隙間"のチェッカー柄も
正しく透過できる方式に改良)。

新素材はアスペクト比が旧素材と異なっていたため(アイコン: 0.75→0.833、ヘッダーバナー: 4.68→2.88)、
`WBP_PlayerSetup`の該当`CanvasPanelSlot`のアンカー幅を中心X・高さ据え置きで再計算(既存の「ボックス
アスペクト比を画像アスペクト比に合わせて歪み無しにする」方式を踏襲)。`T_ModeSevenTurn`はアスペクト
差が2%程度と小さかったためアンカー変更なし。

`capture_preview`と実PIE(タイトル→モード選択→プレイヤー設定画面)の両方で見た目を確認、崩れ・
チェッカー柄の残留なし。`WBP_TitleScreen`のプレビュー用デザイン時デフォルト値の一時変更は、
確認後に「はじめる/おわる」の正しい初期状態へ確実に戻し、保存済み(過去にこれを戻し忘れて起動時
バグを出した教訓が本ファイル§0.24以前にあるため、毎回明示的に確認)。

## 0.24 直近の作業（2026-09-14）: プレイヤー人数・CPU強さ選択画面(WBP_PlayerSetup)実装完了・PIE検証済み

モード選択の次に遷移する「プレイヤーの人数」「CPUの強さ」設定画面を、
`Docs/プレイヤー人数・cpu選択画面/`のモックアップとUIパーツ一式を元に実装。

**見た目**: `WBP_PlayerSetup`を`Border`(暗紺色半透明オーバーレイ)→`Canvas`(FILL固定、後述の
BorderSlotの罠を回避)→ロゴ・ヘッダー・2枚のカード(プレイヤー人数/CPUの強さ)・矢印ボタン・
数値表示・人数アイコン列・CPU直接選択ボタン・キャプション・もどる/これではじめるボタンの構成で
再構築。UIパーツZIPの18枚のPNG(すべて本物のアルファ、フラッドフィル不要)をそのままテクスチャ
インポート。「選択表示」画像2点は現在値のテキストが焼き込まれていて動的表示に使えないため、
単色`Border`+別の`TextBlock`に置き換え。人数アイコンの色分け(1人だけオレンジ)による動的
ハイライトは、対応する塗り分け違いの素材が揃っていないため今回は見送り(将来の任意対応)。

**ロジック**(全てPIEで実機確認済み):
- `Btn_PCountLeft`/`Right`: `SelectedHumanCount`を1〜4でクランプしながら増減、
  「{n} 人」表示を更新
- `Btn_CPULeft`/`Right`: `SelectedCPUStrength`を0〜2でクランプしながら増減。表示文字
  (やさしい/ふつう/つよい)は左右矢印共通の3分岐チェーンで更新(Left/Rightの`Set`ノードの
  `then`を両方ともこの共有チェーンの入口に接続 — 実行ピンは複数接続を受け付けるため可能)
- `Btn_CPUEasy2`/`Normal2`/`Hard2`: 直接選択、値と表示文字を同時に設定
- `Btn_BackSetup`: GameModeの新規`ReturnToModeSelect`カスタムイベント経由でタイトル画面の
  モード選択パネルに戻る
- `Btn_ConfirmStart`: 既存の`ConfirmPlayerSetup(HumanCount, CPUStrengthLevel)`を呼び出し、
  実際の盤面ゲームが正しい設定で開始することを確認
- `Construct`: `SelectedHumanCount`を1に初期化、初期表示「1 人」を設定
  (CDOのデフォルト値書き込みが環境側でブロックされたため、Construct時点のSetノードで対応)

**副次的に発見・修正したバグ**: 検証中、`BP_DoborokuGameMode`が実はコンパイルエラー状態になって
おり(`Set TitleScreenWidgetRef`ノードに不要な未接続`self`ピンが付いていた)、PIE開始時に
「ブループリントアセットコンパイルエラー」モーダルでエディタがフリーズする状態だった。ノードを
削除し正しいSPAWNキー(`SPAWN K2Node_VariableSet|Set Title Screen Widget Ref` — 変数の
生の名前ではなくスペース入りの表示名で検索する必要がある)で再作成して解決。

**教訓の詳細はCLAUDE.md/AGENTS.mdの末尾に今回分をまとめて追記済み**(BorderSlotのFILL罠、
CDO書き込みブロック、ウィジェットBP宛てのクロスブループリント呼び出しはフルアセットパスが必要、
FormatTextはピュアノード、SetText/FormatTextのテキストピンのset_node_pin_value不信頼性、
`build_graph`のvariable_setが不正なselfピンを生むことがある件、エディタがウェッジした際の
安全な診断・復旧手順、bindインデックス探索ループが実際にボタンを押してしまう副作用について)。

現時点で「プレイヤー人数・CPU選択画面」は既知の問題なし。次にやるとすれば人数アイコンの
動的ハイライト(現在は1人固定のオレンジ表示のまま)だが、優先度は低い。

## 0.23 直近の作業（2026-09-14）: 新しい結合済みタイトル画像で解決

ユーザーから新しい画像`タイトル一体版.png`(2103×748、本物のアルファチャンネル、タイトル文字と
サブタイトルが再び1枚に結合)を提供いただき、`T_TitleLogo`として再インポート。`IMG_Logo`のアンカー
ボックスを新しい画像のアスペクト比(2.812)に合わせて再計算(左端・幅は据え置き、高さのみ調整)。

**結果: 完全にクリーン。** 前回の分割画像で発生していた砂嵐ノイズは再現せず、かつ以前の結合画像に
あった「タイトルとサブタイトルの間の隙間のチェッカー柄」も、この新しい画像では発生していない。
`capture_preview`・実PIEの両方で確認済み、ログエラーなし。

不要になった分割時代の残骸(`IMG_Subtitle`ウィジェット要素、`T_TitleLogoOnly`/`T_SubtitleBanner`
テクスチャ)は削除済み。タイトル画面の見た目は現時点で既知の問題なし。

## 0.22 直近の作業（2026-09-13）: タイトルロゴ/サブタイトル分離を試みたが未解決の不具合により元に戻した

ユーザーから、タイトルロゴとサブタイトルの間の切り抜きが粗かったとのことで、それぞれ別々に透過処理した
2枚の新しい画像(`土木すごろく_タイトルロゴ_透明背景.png`/`みんなでつくろう安全なまち_サブタイトル_
透明背景.png`)を提供いただき、`IMG_Logo`を2枚に分割する形で実装を試みた。

しかしインポートした両テクスチャとも、**本来透明であるべき背景全体にグレーの「砂嵐」ノイズが乗る**
という問題が発生。ロゴ本体の絵柄自体は完全にクリアに描画されるにもかかわらず、その周囲の透明部分
だけが砂嵐状になる。PIE・オフスクリーンプレビュー・コンテンツブラウザのサムネイルの全てで再現。

**考えられる原因を一つずつ潰したが、全て否定された**(詳細はCLAUDE.md末尾の同名gotcha参照):
RGBチャンネルのアルファ0部分のノイズ(修正したが変化なし)、アルファチャンネル自体のノイズ(全画素
スキャンで皆無と確認)、インポート設定の相違(正常に動く同サイズテクスチャと全プロパティ完全一致)、
PNG構造の相違(チャンクリストも完全一致)、アンカーボックスのアスペクト比/ラップサンプリング(単独の
フルスクリーンテスト用ウィジェットでも再現、無関係と判明)、テクスチャストリーミングのタイミング
(強制ロードコマンド+待機後も変化なし)、画像解像度(縮小しても再現)、自作の修正スクリプト自体の
バグ(正常に動く別の画像に同じスクリプトをかけたところ問題なく綺麗に表示された→スクリプトは無罪)。

**結論**: 原因を特定できず。実害とのバランスを考え、`IMG_Logo`を実績のある結合済み`T_TitleLogo`
テクスチャ(タイトル文字とサブタイトルが1枚に焼き込まれた既存のもの)に戻した。分割によって解決したかった
「タイトルとサブタイトルの間の隙間のチェッカー柄」は軽微な見た目の問題として残るが、今回発生した
「画面全体が砂嵐になる」問題よりはるかに軽微なため、こちらを優先した。`IMG_Subtitle`要素自体は
ウィジェットツリーに残したまま非表示(Collapsed)にしてある(将来再挑戦する場合のため)。

ユーザーには、この2枚の新しい画像で原因不明のUnreal側インポート不具合に遭遇し、より安全な既存の
結合ロゴに戻したことを直接説明済み。

## 0.21 直近の作業（2026-09-13）: タイトル画面のコントロールパネルを「モード選択」表示に変形させる方式に再設計

ユーザーから仕様変更: 従来のように「はじめる」を押したら別画面(`WBP_StartScreen`)へ遷移するのではなく、
**タイトル画面(ロゴ・背景)はそのまま残し、コントロールパネル部分だけが「はじめる/おわる」から
「モード選択(通常モード/7ターンモード/もどる)」に切り替わる**方式に変更したいとの要望。
`Docs/モード選択画面/`にモックアップ画像と、実際に使う透過PNG3枚(モード選択ヘッダー・通常モード
ボタン・7ターンモードボタン、いずれも本物のアルファチャンネル付き、Gemini生成→透過処理済みで
そのままインポート可能)を用意してもらい実装。

**実装内容**(`WBP_TitleScreen`に追加):
- 新規テクスチャ`T_ModeHeader`/`T_ModeNormal`/`T_ModeSevenTurn`をインポート(3枚とも既に本物の
  アルファチャンネル持ち、`remove_white_bg`系スクリプトでの後処理は不要だった)。
- 新規ウィジェット: `PanelBG_Mode`(モード選択時用の縦長パネル背景、既存`T_ControlPanel`を再利用)、
  `TXT_BackLabel`(「← はじめる」)、`IMG_ModeHeader`、`TXT_ModeSubtitle`、`Btn_ModeNormal`、
  `Btn_ModeSevenTurn`、`Btn_ModeBack`(独自画像なし、プレーンな暗いグレーのButtonスタイル)。
- `Btn_Start.OnClicked`から旧`GetGameMode→Cast→Call ShowStartScreen→RemoveFromParent`チェーンを
  削除し、代わりに「`Btn_Start`/`Btn_End`/`Glow_Start`/`Glow_End`/`PanelBG`を`Collapsed`、
  `PanelBG_Mode`+モード選択群7要素を`Visible`」という12連続`SetVisibility`チェーンに置き換え。
  `Btn_ModeBack.OnClicked`はその逆方向のチェーン。
- `Btn_ModeNormal`/`Btn_ModeSevenTurn`の`OnClicked`は、既存`WBP_StartScreen::OnExperienceClicked`/
  `OnNormalClicked`と全く同じパターン(`GetGameMode→Cast to BP_DoborokuGameMode→Call ShowPlayerSetup
  (Mode=NewEnumerator1/NewEnumerator0)→RemoveFromParent`)を再現——`WBP_StartScreen`はこのフローでは
  もう使われなくなった(削除はしていない、資産としては残存)。
- 3ボタン全てに既存の押し込み演出(`SetRenderTranslation`/`SetRenderScale`on Pressed/Released)を
  同じパターンで追加。

**ハマった点**:
1. **縦長パネル背景の見た目**: 既存の`T_ControlPanel`(元々ほぼ正方形に近い比率で作られたテクスチャ)
   を大きく縦長のアンカーボックスに引き伸ばすと、テクスチャ内部の余白/角丸部分が不均等に伸びて、
   指定したアンカー範囲より内側に小さく表示される(上下に見えない隙間ができ、`もどる`ボタンが
   パネルの外にはみ出す)。`capture_preview`で確認しながらアンカー範囲を実際に見えている範囲より
   一回り広げる(上下に約±0.05)ことで帳尻を合わせた——UMGにこのテクスチャの「本当の9-slice」的な
   均等引き伸ばしをさせる標準機能は無いので、この種の使い回しは常にプレビューで実際の見え方を
   確認しながらの手動調整が必要。
2. **サブタイトルの折り返し崩れ→原因はPIEを止め忘れていたこと**: `TXT_ModeSubtitle`(長い日本語の
   案内文)がCenter揃え+`AutoWrapText`を設定しても左にはみ出す不具合に見えたが、原因は**編集中に
   PIEを停止し忘れていた**ことだった——PIE実行中は`does_asset_exist`が`False`を返す・`save_asset`が
   `False`で失敗する、という既知の症状に加え、`find_object`経由のプロパティ変更(`Text`をテスト用に
   変更してすぐ`capture_preview`)が反映されない/古い内容のままレンダリングされるという**新たな
   症状**も確認した。`StopPIE`→`compile_blueprint`→`save_asset`(成功を確認)→`capture_preview`と
   やり直したら、それまでの全ての編集(`WrapTextAt`・`Justification`含む)が正しく反映された。
   **教訓: `capture_preview`や`find_object`ベースの編集ループの結果が「なぜか変化しない」ときは、
   真っ先に`IsPIERunning`を疑うこと** — 単に`does_asset_exist`が偽になる程度の分かりやすい症状だけ
   でなく、編集そのものが(エラーも出さず)反映されないという厄介な形でも現れる。
3. **`WrapTextAt`は明示的なピクセル値が必要**: `AutoWrapText=True`だけでは`CanvasPanelSlot`の
   ストレッチ済みアンカー幅を自動検出してくれず、長文がボックス幅を無視して伸び続ける。
   `TextBlock::WrapTextAt`(ピクセル単位)を明示的に設定して初めて期待通りに折り返された。

**検証**: PIEで`Btn_Start`実クリック→パネルが正しく切り替わることを`Visibility`データで確認、
`Btn_ModeNormal`/`Btn_ModeSevenTurn`実クリック→`GameMode.SelectedMode`が正しい値になり
`PlayerSetupWidgetRef`に実ウィジェットが入り、タイトル画面が消えることを確認、`Btn_ModeBack`
実クリック→はじめる/おわるパネルに正しく戻ることを確認。全てログエラーなし。

## 0.20 直近の作業（2026-09-13）: ミニゲーム後の駒リスポーン位置バグ修正

ユーザー報告「ミニゲーム後の駒の位置について、前回いた位置にリスポーンするようにして」を受けて調査・修正。

**原因1（駒の移動ロジック自体）**: `BP_PlayerPiece::MoveToCellIndex`は瞬間移動ではなく、`CurrentCellIndex`(現在地)から目標セルまで盤面の経路に沿って歩く補間移動。ミニゲーム復帰時の駒配置は`MoveToCellIndex(BoardPosition)`を呼んでいたが、駒は新規Spawn直後で`CurrentCellIndex`が初期値のままだったため、スタート地点から目的地まで律儀に歩いてしまっていた（実際にはActor自体のTransformもSpawn時のデフォルト位置のままで、正しい位置に一切いなかった）。**Fix**: `BP_DoborokuGameMode::StartGameEvent`内の4体の駒配置処理に分岐を追加し、復元時は`Set Piece.CurrentCellIndex = BoardPosition` → `GetCellLocationByIndex(BoardPosition)` → `K2_SetActorLocation`で直接テレポートするよう変更（新規ゲーム開始時は既存の`MoveToCellIndex(0)`のまま）。

**原因2（見つけて直したはずが再発、根本原因）**: 修正1回目のテストで4人中1人しか正しくテレポートされなかった。原因は、復元判定に使った`bHasSavedGame`変数を`RestoreStateFromMinigame`の最後で`false`にクリアしていたため、その"後"に実行される4体の駒配置ループがこの値を読んだ時点で既に`false`になっており、正しく判定できていなかった（クリアされるタイミングと駒配置ループの実行タイミングの前後関係を見落としていた）。**Fix**: `BP_DoborokuGameMode`に新規スクラッチ変数`bWasRestoringGame`を追加し、`StartGameEvent`の復元判定(`Branch`)の直前に`bWasRestoringGame = bHasSavedGame`で値を確定・保存。4体の駒配置Branchの条件はこの確定値を参照するよう変更（`RestoreStateFromMinigame`が後から`bHasSavedGame`自体をクリアしても影響を受けない）。

修正後、PIEで4人全員の`CurrentCellIndex`/`ActorLocation`が`BoardPosition`と一致することを数値・スクリーンショットの両方で確認済み。

**教訓**: 「クリアされるフラグ」を、そのクリア処理より後で実行される別の判定に使い回すと、実行順序次第で意図しない結果になる。フラグを立てた後どこかで自動的にクリアされる設計の場合、それを参照する全ての箇所が「クリアされる前」に評価されることを保証できないなら、専用の確定値（スナップショット）を別変数に持たせること。

## 0.19 直近の作業（2026-09-13）: ミニゲーム(重機レース)統合 — 実装完了、PIE検証は未実施

**担当チャットの役割**: 別チャットで作り込まれた重機レースミニゲーム(`Docs/ミニゲーム関連/重機レース/DobokuGame_0913.zip`、別UEプロジェクト)を、メインの`doboroku_dev`プロジェクトへ実際に統合する作業。仕様書は`Docs/ミニゲーム関連/重機レース/重機レース_仕様書_v1_1.md`、統合の窓口仕様は`Docs/ミニゲーム関連/ミニゲーム統合ガイド.md`。

**やったこと**:
1. zipのContentフォルダ(Blueprints/Materials/Meshes/UI/Input/Maps、Backup・個人用Collectionsは除外)を、フォルダ構造を保ったままファイルコピーで`doboroku_dev/Content`直下に統合(`/Game/Blueprints/`, `/Game/Materials/`, `/Game/Meshes/`, `/Game/UI/`, `/Game/Input/`, `/Game/Maps/Lvl_RaceTest`)。ロード・コンパイルで相互参照が壊れていないことを確認済み。
2. **レベル遷移でGameState/GameModeが全消去される問題**への対応として、新規`BP_DoborokuGameInstance`(GameInstance)を作成しプロジェクト設定に登録。すごろく側の全プレイヤーデータ・盤面状態を保存/復元する仕組みを`BP_DoborokuGameState`に実装(`SaveStateForMinigame`/`RestoreStateFromMinigame`/`FindPlayerInArrayByNumber`/`ConsumeMinigameResultIfPending`)。
3. `BP_DoborokuGameMode`に`OnMinigameStarted`購読(→状態保存→`OpenLevel(Lvl_RaceTest)`)と、復帰用`RestoreGameAfterMinigame`(既存`StartGameEvent`を保存値で呼び出し、`InitializeGame`呼び出しと駒の初期配置だけを`bHasSavedGame`で分岐)を実装。
4. レース側`BP_GM_RaceTest`: `ReportResult`に結果集計を実装(同着でも一意な順位になるよう`FinishMiniGame`の比較ロジックを修正)、`OpenLevel`の戻り先を誤った`Lv_MainBoard`から実際の`Doboroku_Main`に修正、`NumHumanPlayers`をdoboroku仕様(人間1人固定)で初期化。
5. **既存の`HandleMinigameCell`が暫定UI(`WBP_MinigameResult`用の`BuildRandomMinigameRanking`+`OnMinigameResultReady`)を無条件発火していたため、新フローと二重動作しないよう削除**(重要、統合ガイドには明記されていなかった罠)。

全アセットはコンパイルエラー0件・保存済み。詳細な設計判断・ハマった点(パラメータ付きディスパッチャへのbind方法、Custom Eventの呼び出し方、`get_graph_definition`/`get_nodes_in_graph`のインデックス対応の罠、同着対応の順位計算など)は`CLAUDE.md`末尾の同名gotcha参照。

**PIE検証済み(2026-09-13追記)**: 「タイトル→モード選択→人数決定→ミニゲームマスに止まる(`HandleMinigameCell`直接呼び出し)→レース遷移→レース走行→`NextRound`連打でGameOver→`RequestFinish`→盤面へ自動復帰→コイン/ポイント/手番表示が正しく復元→実際にサイコロを振って駒が移動」の一連をPIEで通しで確認し、正常動作を確認した。検証中に2件のバグを発見し修正済み:
- **`DisplayedTurnPlayer`が復元処理で未設定のままだった** — 「いまのばん: -」と表示され、サイコロボタンが押せなくなるバグ。`RestoreStateFromMinigame`の末尾(`bHasSavedGame=false`をセットする直前)に`DisplayedTurnPlayer = GetCurrentPlayer()`を追加して修正。
- **`BP_GM_RaceTest::bReturnToBoard`をtrueにする処理がどこにも無かった** — 手動でセットしない限り、レース終了後`OpenLevel(Doboroku_Main)`が永久に呼ばれないバグ(統合時に見落としていた)。`ReceiveBeginPlay`の`NumHumanPlayers=1`設定の直後に`bReturnToBoard=true`を自動セットするよう追加して修正。
- 修正後、`bReturnToBoard`を手動セットせず最初から最後まで通しで再検証し、正常動作を再確認済み。

**まだ未検証(次回以降でよい、優先度低)**:
- 実際のドラフトUI(`IMC_Draft`の4パッド入力)は今回`HandleMinigameCell`直接呼び出し+`NextRound`連打というショートカットで進めたため未検証。CPU任せの自動選択だけは機能している(NumHumanPlayers=1が正しく伝わり、レースが実際に3D空間で完走した)。
- ミニゲーム統合ガイド§3の「未確定・要相談の項目」(ゴール済みプレイヤーの扱い、同着処理)は今回は暫定対応(同着はPlayerIndex若い順)で進めた。仕様として問題ないか要確認。

## 0.18 直近の作業（2026-09-13）: パネルを半透明に+ボタンのホバー/コントローラーフォーカス表示+押し込み演出

ユーザーから2点の演出依頼: (1)コントロールパネルの背景を完成時は透けるようにしたい、(2)はじめる/おわる
ボタンをマウス・コントローラーどちらで選択しても分かりやすく、押し込みのような演出が欲しい。

(1)は「画面全体の背景」か「パネル画像自体」のどちらを指すか曖昧だったため確認したところ、**パネル画像
自体を半透明にして背後のタイトル画面の背景がうっすら透けて見えるようにしたい**という回答だった。

**実装**:
- `PanelBG`(`T_ControlPanel`)のBackgroundブラシの`tint_color`のアルファ値を調整。PIE中にライブ
  ウィジェットインスタンスを直接編集して複数の値(0.82→0.55→0.68)を試し、その都度スクリーンショットで
  確認する高速ループで決定 → **最終値0.68**。アセット本体にも同じ値を書き戻してcompile+save。
- `Btn_Start`/`Btn_End`の背後(パネルより前・ボタンより後ろ)に`Glow_Start`/`Glow_End`という`Image`を
  追加。`WidgetService.reorder_component(widget_path, component_name, new_index)`でz順を調整(既存の
  remove_child+add_child再追加トリックより簡単な正式なAPI)。
- `Tick`で毎フレーム `KismetMathLibrary::BooleanOR(Widget::IsHovered(), Widget::HasKeyboardFocus())`
  を評価し、`Glow_X`の`Visibility`をVisible/Collapsedに切り替え。**`UButton`標準のHovered/Pressed
  スタイルはマウスホバーにしか反応せず、コントローラー/キーボードのナビゲーションフォーカスには反応
  しない**ため、この専用チェックが必要だった。
- 最初のグロー実装(8px外側に拡張・アルファ0.9)は**パネルのテクスチャを完全に覆い隠し、`Btn_End`では
  パネルの角丸を突き破って背景にまではみ出す**という失敗だった。PIEスクリーンショットの該当箇所を
  切り抜き2倍拡大して確認し発見。**修正: 拡張幅3px・アルファ0.4**に縮小 → パネルの金属質感を保ちつつ
  柔らかい金色のハイライトとして自然に見えるようになった。
- 「押し込み」演出: `Btn_Start`/`Btn_End`に`OnPressed`/`OnReleased`をバインドし、押下時に
  `SetRenderTranslation((0,4))` + `SetRenderScale((0.96,0.96))`、離した時に`(0,0)`/`(1,1)`に戻す。
  この2つのイベントはコントローラー/キーボードの確定ボタンでも(フォーカスが当たっていれば)マウス
  クリックと同様に発火するため、追加の分岐なしで両入力方式に対応できた。

**検証方法**: 実マウス・実コントローラーが無い環境のため、`unreal.Widget.set_focus()`(discover_python_class
で見つけたPythonネイティブメソッド、BPノードではない)でライブウィジェットにキーボード/コントローラー
相当のフォーカスを与え、`has_keyboard_focus()`で確認 → スクリーンショットでグロー表示を確認。押し込みは
生成される`BndEvt__..._OnButtonPressedEvent__.../OnButtonReleasedEvent__...`を直接`call_method`で
呼び出し、`render_transform`の値が期待通り変化→リセットされることを確認。

詳細はCLAUDE.md末尾の同名gotcha参照。

## 0.17 直近の作業（2026-09-13）: `WBP_TitleScreen`を実際の起動フローに接続+ボタン配線完了

ユーザーが自分でPIEしてもタイトル画面が見えない、と報告(「一度こちらの方で確認したいんですが、
こちらでPIEしても、タイトル画面が確認できません。」)。原因は`WBP_TitleScreen`がこれまで
`spawn_widget_in_pie`による手動デバッグ表示でしか確認されておらず、**`BP_DoborokuGameMode`の
実際の起動チェーンは直接`WBP_StartScreen`を作成していた**ため(=タイトル画面自体はバグではなく、
単に本番フローに未接続だった)。

**`BP_DoborokuGameMode::EventGraph`の起動チェーンを変更**:
- 旧: `Create WBP_DebugHUD → AddToViewport(DebugHUD) → Create WBP_StartScreen → Set
  StartScreenWidgetRef → AddToViewport(StartScreen)` が起動時に自動実行。
- 新: `... → AddToViewport(DebugHUD)` の`then`の接続先を、新規追加した
  `Create WBP_TitleScreen → Set TitleScreenWidgetRef(新規オブジェクト変数) →
  AddToViewport(TitleScreen)` に付け替え。旧`Create WBP_StartScreen`以降のチェーンはそのまま
  残し、新規パラメータ無しCustom Event `ShowStartScreen`の`then`から呼べるようにした(＝
  「オンデマンドで元のチェーンを再実行する」形。`disconnect_pin`+`connect_nodes`で既存リンクを
  付け替え、`build_graph`で新規ノード追加、という組み合わせ)。

**`WBP_TitleScreen`にクリックハンドラを実装**:
- `Btn_Start.OnClicked` → `GameplayStatics::GetGameMode`(pure) → `Cast To BP_DoborokuGameMode`
  → (成功時) `Call ShowStartScreen`(castの戻り値を`self`に) → `RemoveFromParent`(selfピン未接続
  =暗黙の自分自身でOK、コンパイルエラーなし)。
- `Btn_End.OnClicked` → `KismetSystemLibrary::QuitGame`(`SpecificPlayer`未接続でも動作 =
  内部で最初のローカルPlayerControllerにフォールバックする)。

**検証方法**(このプロジェクトで確立済みの「`*WidgetRef`経由で実ハンドラを呼ぶ」パターンを使用):
`BP_DoborokuGameMode`に新規`TitleScreenWidgetRef`オブジェクト変数(`add_object_variable`で作成
— 既存の"objectリファレンス変数はprimitive型しか作れない"という古いgotchaは誤りで、
`add_object_variable`なら一発で作れる)を追加し、CreateWidgetの戻り値をSetするノードを挿入。
PIE起動後、`gm.get_editor_property("TitleScreenWidgetRef")`で実ウィジェットを取得し、
`call_method("BndEvt__WBP_TitleScreen_Btn_Start_K2Node_ComponentBoundEvent_0_..._DelegateSignature")`
/ `Btn_End`版(index=1)を直接呼び出して確認:
- はじめる → タイトル画面が消え、`WBP_StartScreen`のモード選択画面(体験モード/通常モード)が
  正しく表示された(スクリーンショットで確認)。
- おわる → 別のPIEセッションで呼び出し、`IsPIERunning`が`False`に変化(ゲームが正しく終了)。

通常の`StartPIE`(手動操作なし)でもタイトル画面が自動表示されることをスクリーンショットで確認済み
— これでユーザー自身のPIEでも最初にタイトル画面が見えるようになった。

**まだ残っている**(任意/軽微): タイトルロゴの小さなチェッカー柄の焼き込み(メインタイトルと
サブタイトル帯の間の隙間)。

## 0.16 直近の作業（2026-09-13）: 背景除去スクリプトを滑らかに改良+パネル実装完了

ユーザーから「切り抜きの部分が粗い」との指摘。原因は背景除去スクリプトが**アルファ値を0か255かの
二択(ハードエッジ)で決めていた**ため。これを、境界付近のピクセルの白さに応じて滑らかにアルファを
変化させる方式(連続的なランプ)に改良し、角の丸み等がなめらかに見えるようにした(境界を横切る
アルファ値が`0→26→26→51→89→255`と段階的に変化することを確認)。

あわせてユーザーから、修正版の「左コントロールパネル」(チェッカー柄問題を解消した白背景版)と、
「おわるボタン」(下の余計な影を除去した版)を受け取り、改良スクリプトで処理・タイトクロップして
`T_ControlPanel`(1364×767)・`T_BtnEnd`(1364×766)として再インポート。`WBP_TitleScreen`の
仮グレー矩形パネルを実際のパネル画像に、`Btn_End`のスタイルも新しいテクスチャに差し替え。

PIEで確認 — 本物の金属パネル(角丸・ネジ・ヘアライン加工)の上に両ボタンが正しく配置され、
影の問題も解消済み。見た目は`配置図.jpg`とほぼ一致。

**まだ残っている作業**: ボタンのクリック処理(はじめる→モード選択画面へ、おわる→ゲーム終了)と
GameModeの起動フロー変更(現在も直接`WBP_StartScreen`を表示している)は未実装。タイトルロゴの
小さなチェッカー柄の焼き込み(メインタイトルとサブタイトル帯の間の隙間)も任意で残っている。

詳細は`CLAUDE.md`末尾の同名gotcha参照(改良版スクリプトのアルゴリズム詳細)。

## 0.15 直近の作業（2026-09-13）: 「はじめる」「おわる」ボタン実装(スクリプトで背景除去)

これまで3回試して失敗していた透過PNG問題の根本原因が判明: **Gemini等の画像生成AIに「透明背景で」と
指示しても、AIはアルファチャンネルを出力できず、チェッカー柄という「絵」を描いてしまう。** PNG形式で
保存しても、フォーマット上はアルファチャンネルがあるのに実際の値はほぼ全域が不透明(255)で、RGB側に
チェッカー柄の色(明るいグレーと暗いグレーの交互)が焼き込まれているだけ、という状態だった。

**対策**: プロンプトを「単色の白背景で」に変更してもらい、生成された画像(白背景、チェッカー柄なし)を
`はじめるボタン.jpg`/`おわるボタン.jpg`として受け取り、**自作のPowerShellスクリプトで背景除去**
(画像の外周から白色ピクセルをBFS(幅優先探索)で塗りつぶし、外周と繋がっていない白(文字の内部など)は
保護する方式)。誤って文字の中身まで透明にしてしまう問題を回避しつつ、確実に透過PNG化できた。
背景除去後、実際のコンテンツの外接矩形でタイトクロップしてからインポート:
`T_BtnStart`(1296×496)、`T_BtnEnd`(1034×526)。

`WBP_TitleScreen`に`PanelBG`(仮のグレー矩形、`左コントロールパネル`の本番画像待ち)・`Btn_Start`・
`Btn_End`を追加し、`配置図.jpg`をピクセル解析(ASCIIアートで濃淡マップ化)して求めた比率で配置。
PIEで見た目を確認済み — ボタンは正しく透過して表示され、配置図とほぼ一致する位置に収まった。

**小さな見落としを発見**: タイトルロゴ(`T_TitleLogo`)にも、メインタイトルとサブタイトル帯の間の
狭い隙間に、小さなチェッカー柄の焼き込みが残っていた(スクリーンショットを拡大して発見)。全体には
ほぼ影響しない程度の小さな箇所のため、修正するかどうかはユーザー判断待ち。

**まだ未対応**:
- `左コントロールパネル`画像はまだチェッカー柄問題が未解決(同じ「白背景で生成→スクリプトで除去」の
  流れで対応予定)。届き次第、`PanelBG`のプレースホルダーと差し替える。
- ボタンのクリック処理(はじめる→モード選択画面表示、おわる→ゲーム終了)とGameModeの起動フロー変更は
  まだ未実装。

詳細は`CLAUDE.md`末尾の同名gotcha参照(背景除去スクリプトの実装詳細、ロゴの見落とし発見方法など)。

## 0.14 直近の作業（2026-09-13）: 新規`WBP_TitleScreen`にロゴを実装(ボタンは保留)

タイトル画面を「はじめる/おわる」の専用画面として別途作る方針(以前の設計相談でB案として合意)に
基づき、`/Game/Doboroku/Blueprints/UI/WBP_TitleScreen`を新規作成。

- `解像度＿高.png`(1243×417、高解像度版ロゴ、透過確認済み)を`T_TitleLogo`に上書きインポート。
- `WBP_StartScreen`への一時的な組み込み(前回のセッションで解像度確認のためだけに追加した
  `IMG_TitleLogo`と非表示化した`TXT_Title`/`TXT_Subtitle`)は元に戻し済み — ロゴの本来の置き場所は
  この新しい`WBP_TitleScreen`。
- `WBP_TitleScreen`は`CanvasPanel`ルート + 背景`Border`(仮の水色、マップ完成までの仮置き) +
  ロゴ`Image`。ロゴの配置は`タイトル画面案.png`(1672×941)を目視で分析し、ロゴの外接矩形を
  画面全体に対する比率(x: 28%〜78%, y: 4.8%〜34.6%)として算出、`CanvasPanelSlot`の
  Anchorsをその比率でストレッチ指定(オフセット0)することで、解像度に依存せず同じ比率の位置に
  常に配置されるようにした。比率は画像自体のアスペクト比(1243:417)とも一致するよう選定して
  いるため、歪みは発生しない。
- PIEで表示確認し、モックアップと近い位置・大きさになっていることを確認済み。

**「はじめる」「おわる」ボタンはまだ未実装** — ユーザーが用意した画像が`.jpg`でアルファチャンネルを
持てないため、PNGでの再保存待ち。ボタン画像が揃い次第、同じ`WBP_TitleScreen`に追加し、
`はじめる`クリックで既存の`WBP_StartScreen`(モード選択画面)へ遷移、`おわる`でゲーム終了、という
導線を実装する予定。GameModeの起動フロー自体もまだ`WBP_StartScreen`を直接表示する現状のままで、
`WBP_TitleScreen`を最初に表示するようには未接続(ボタンが揃ってから配線する)。

詳細は`CLAUDE.md`末尾の同名gotcha参照(`CanvasPanelSlot`の比率アンカーの組み方、
`capture_image`のPIE埋め込み時のエディタUI映り込みなど)。

## 0.13 直近の作業（2026-09-12）: タイトルロゴ画像の透過確認→インポート

`Docs/タイトル画面案.png`(AI生成のタイトル画面モックアップ)からロゴ文字部分を切り抜いて
Widgetに組み込みたいという要望に対応。

- ユーザーの1回目の保存(`Gemini_Generated_Image_....jpeg`)は見た目上チェッカー柄で透明そうに
  見えたが、**拡張子が`.jpeg`でそもそもアルファチャンネルを持てない形式**だった。PowerShellで
  `[System.Drawing.Image]::FromFile($path).PixelFormat`を確認したところ`Format24bppRgb`(アルファ
  なし)であることが判明し、チェッカー柄は実は不透明な灰色/白のピクセルとして焼き込まれていた。
- 2回目の保存(`title_logo_transparent_cropped.png`)は`Format32bppArgb`で、実際にピクセルの
  アルファ値をグリッドサンプリングして背景側が`A=0`、ロゴ本体が`A=255`になっていることを確認 —
  正しく透過PNGだった。
- `/Game/Doboroku/UI/Textures/T_TitleLogo`としてインポート(`TEXTUREGROUP_UI`に設定)。
- 使い捨てのテストWidget(青い背景の上にロゴ画像を重ねただけのもの)をPIEで表示し、透過が正しく
  描画される(灰色の四角や縁が出ない)ことをスクリーンショットで確認してから削除。

詳細・ハマったポイント(`WidgetService.add_component`の引数順、`SlateBrush.image_size`が
Pythonから直接設定しづらい件など)は`CLAUDE.md`末尾の同名gotcha参照。

## 0.12 直近の作業（2026-09-12）: 待機中の駒がカメラの方を向くように(→顔が見える向きに修正)

ユーザー要望「idle状態で駒はカメラに向かって正面を向くようにして(正対するようにして)」に対応。
`BP_PlayerPiece::Tick`の既存`Branch(bIsMoving)`の`else`(未移動=待機時)が今まで何も繋がっていな
かったため、そこにカメラの方を向く処理を追加した(`GetPlayerCameraManager→GetCameraLocation`と
自身の`GetActorLocation`を`FindLookAtRotation`に渡し、Yawだけ取り出して`SetActorRotation`)。

**最初の実装は逆向き(背中がカメラ側)だった**。ユーザー指摘「逆向きです。idle時に顔をみえるように
して」を受けて調査したところ、待機用メッシュ(`PieceIdleSkeletalMesh`、以前の黒表示バグ対応で
コンポーネントにYaw=90の補正が入っている)はアクターのローカル+X軸が「背中側」、−X軸が「顔側」に
対応していることが判明。`BreakRotator`の`Yaw`出力に180度を足す(`Add_DoubleDouble`)ことで
どちらの軸がカメラを向くかを反転させ、顔側がカメラを向くように修正した。

検証時の教訓: 最初にカメラの視点からの引きの1枚のスクリーンショットだけで「正面向き」と判断した
のは誤りだった(このキャラクターのフード・襟は前後どちらから見てもそれっぽく見えてしまう)。
今回は駒の片側・反対側の両方から寄ったアングルで確認し、片方は後頭部(顔なし)、もう片方は
上着の胸ポケットと笑顔の一部が見えることを確認して初めて正しいと判断した。

詳細は`CLAUDE.md`末尾の同名gotcha参照(`build_graph`の正しいPython呼び出し形もあわせて記録)。

## 0.10 直近の作業（2026-09-11）: 影側の暗さをライティングで解決(SkyLight強度アップ)

0.9までのテクスチャ明るさ調整後も「光の当たり方なのか若干暗く見えます」とのフィードバック —
これは色ではなく、`DirectionalLight`の反対側(影になる面)が暗いという**ライティングの問題**と
判断。

- 同じ駒を光が当たる面/影になる面の両方からスクリーンショットで比較し、影側が明確に暗いことを確認。
- 第一候補として`Config/DefaultEngine.ini`に既にあった`r.LocalExposure.ShadowContrastScale`
  (Local Exposureのローカルトーンマッピング機能)を0.8→0.05まで下げて試したが、**見た目にほぼ
  変化なし**(このゲームのようなフラットで低ダイナミックレンジのシーンでは効果が薄いと判明)。
- 第二候補の`SkyLight`強度を上げる方法に切り替え。PIE中に`SkyLight`アクターの
  `light_component.intensity`を直接書き換えてリアルタイムに試し(1.0→3→8→15→20→35と段階的に
  上げてスクリーンショット比較)、**20.0**で影側にも自然な色・グラデーションが出て、かつ
  盤面全体(床・他の駒)も白飛びしないバランスと判断。
- Editorワールドの実アクター(`EditorActorSubsystem.get_all_level_actors()`で取得、PIE中の
  インスタンスではない)に同じ値を設定し、`LevelEditorSubsystem.save_current_level()`で保存。
  新規PIEセッションで値が20.0のまま反映されていることを確認済み。
- テクスチャ側の`adjust_brightness`等(2.05/1.4/0.2、全4色)はそのまま維持。

詳細は`CLAUDE.md`末尾の同名gotcha参照。

## 0.9 直近の作業（2026-09-11）: 明るさ調整の追加チューニング＋全色適用

0.8で黄色に適用した明るさ調整(1.35/1.15)では「未だに黒っぽいです」とのフィードバック。
1色ずつ試す方針で、まず1P(赤)だけをより強く(1.8/1.3/彩度0.15)調整してPIEで確認 →
ユーザーから「あと少しだけ明るくしてそれを全体適用して」と了承をもらったため、
最終的に`adjust_brightness=2.05`, `adjust_saturation=1.4`, `adjust_vibrance=0.2`を
4色すべて(各色のConstructionWorker/idle、計8テクスチャ)に適用。赤・青・緑はPIEで
明るく鮮やかになったことを確認済み(黄色は前段階の確認で確認済み)。

## 0.8 直近の作業（2026-09-11）: 黄色駒の明るさ改善 + 頭上の色球削除

ユーザーから2点の指摘・依頼:
1. 「黄色だけを用いていたときはもっと明るかったです」— 3P(黄色)の駒が以前より暗く見える。
2. 「頭上の色球は削除して」— `PieceColorMarker`（各プレイヤーの体が別モデルになった今は冗長な、
   頭上の色識別用の小球）を削除してほしい。

**明るさ調査**: レベルの露出設定(`PostProcessVolume PPV_Global`のオートエクスポージャー、
`DirectionalLight`強度25000)を疑い、`ShowFlag.EyeAdaptation 0`で無効化してみたところ画面全体が
白飛びしたため、オートエクスポージャーは「正しく明るいシーンを補正している」だけで犯人ではないと判明。
4色のマテリアルインスタンスのパラメータ(DiffuseColorMapWeight, AmbientColor等)もすべて色間で完全に
同一だったため、マテリアル設定の問題でもない。唯一の違いは各色のベースカラーテクスチャそのもの
（赤・青・緑は`_r`/`_b`/`_g`サフィックス付きの後発インポート版、黄色だけ元のサフィックスなしテクスチャ
＝色分け前からある無加工のオリジナル）。**対処**: 黄色のベースカラーテクスチャ（歩行・待機の両方）に
`adjust_brightness=1.35`, `adjust_saturation=1.15`, `adjust_vibrance=0.1`を設定。レベル全体の照明を
変えず、対象アセットのみに限定した可逆的な調整。PIEのビフォーアフタースクリーンショットで明るさ向上を
確認済み。

**色球削除**: `PieceColorMarker`はグラフ内で`SetPieceColor`(4色分、各色の
`SetSkeletalMeshAsset`呼び出しの直前に挟まっていたため削除後に再配線が必要だった)と
`SetFrontFocus`(こちらは末端ノードだったため再配線不要)の計12ノードから参照されていたため、
先にそれらのノードを削除・再配線してからコンポーネント本体を`remove_component`で削除。
コンパイルエラーなし、PIEで色球が表示されないことを確認済み。

詳細は`CLAUDE.md`末尾の同名gotcha、および`project_player_piece_walk_animation.md`の
「2026-09-11 follow-up 2」セクション参照。

## 0.7 直近の作業（2026-09-11）: 待機状態(idle)が真っ黒になるバグの修正

ユーザー報告「確認したところ待機状態(idle)のときが真っ黒です」（歩行時は正常、idle時のみ）を調査・修正。
原因は2つ重なっていた:

1. **アイドルメッシュの正面向きが歩行メッシュと90度ズレていた。** 単独の検証用Blueprintでアイドル
   メッシュだけ配置し、歩行メッシュで正しく映ったカメラ角度から撮ると横/背面が映ることを確認。
   `RelativeRotation`の`Yaw`を試行錯誤し、`Yaw=90`で正面(顔)が正しく明るく映ることを確認。
   `PieceIdleSkeletalMesh`の`RelativeRotation`を`(Pitch=0,Yaw=90,Roll=0)`に設定（色に依存しない
   固定値、赤・青で確認済み、他2色も同一パイプライン由来のため同様と判断）。
2. **本当の主原因**: `PieceSkeletalMesh`と`PieceIdleSkeletalMesh`の両コンポーネントに、ユーザーが
   以前行った失敗済みの色変更実験の残骸`M_Idle_Red_Test`マテリアルが`OverrideMaterials`として
   Blueprint CDOレベルで残っていた。これはBlueprintのグラフのどこにも現れない(=`SetMaterial`
   ノード等が一切無い)、コンポーネントのプロパティとして直接埋め込まれた上書きで、正しい色別
   `tripo_material_*`を静かに覆い隠していた。`set_component_property(bp, comp, "OverrideMaterials",
   "()")`で両コンポーネントともクリアし、コンパイル・保存。PIEで4Pの`PieceIdleSkeletalMesh`の
   `override_materials`が空配列になったこと、および実際に緑色で正しく表示されることを確認済み。

**教訓**: メッシュ自体のマテリアルアセットを確認しても正常なのに描画が黒い/おかしい場合、
コンポーネントの`OverrideMaterials`プロパティ自体を疑うこと（グラフ監査では発見できない）。
詳細は`CLAUDE.md`末尾の同名gotcha、および`project_player_piece_walk_animation.md`の
「2026-09-11 follow-up」セクション参照。

## 0.6 直近の作業（2026-09-11）: プレイヤーごとの色モデル適用

`/Game/Characters/{red,blue,yellow,green}` にユーザーが色ごとの完全な3Dモデル一式（歩行メッシュ・
アイドルメッシュ・アニメ・独自スケルトン・専用マテリアル）をインポート済みだったのを、1P=赤/2P=青/
3P=黄/4P=緑（`WBP_PlayerHUD`の配色と一致）に正しく適用した。作業中に判明した重要事項:

- **`SetPieceColor`はユーザーが前回エディタで直接いじった痕跡（黄色を別の色にしようとした失敗実験
  `SetVectorParameterValueOnMaterials`約20個、空の`SetMaterial`）が残っていたため削除して整理した。**
  また`PieceIdleSkeletalMesh`という新規コンポーネント（ユーザーが既に追加済み、アイドル時のメッシュ
  表示切り替えロジックもBeginPlay/Tick/MoveToCellIndexに既に配線済み）があったが、`PlayAnimation`の
  アニメ指定ピンが3箇所とも空だった。今回、色ごとに`PieceSkeletalMesh`/`PieceIdleSkeletalMesh`の
  メッシュと`CurrentWalkAnim`/`CurrentIdleAnim`（新規オブジェクト参照変数）を切り替えるようにし、
  空だったアニメ指定ピンも埋めた。各色は専用スケルトンを使っているため、黄色のアニメを他の色の
  メッシュに再生すると壊れる可能性があった点に注意。
- **新発見**: `unreal.BlueprintService.add_object_variable`でオブジェクト参照型のBlueprint変数を
  問題なく追加できる（`CLAUDE.md`の古いgotchaは`add_variable`単体の話で誤って「不可能」と一般化して
  いた）。
- 検証中、新しい色のメッシュがPIEでもエディタビューポートでも真っ黒に見えて焦ったが、**単なる逆光**
  だった（カメラを反対側に回すと正しい色が見えた）。
- `PieceColorMarker`（頭上の色球、旧単色モデル時代の識別用）は今や冗長。削除はしていない（未依頼のため）。
  ユーザーに確認の余地あり。

詳細・全経緯は `project_player_piece_walk_animation.md` の「2026-09-11」セクション参照。

# 引継ぎメモ（最終更新: 2026-09-07）

新しいチャットを始めたら、**このファイル → `CLAUDE.md`（同フォルダ）の順に読むこと。**
`CLAUDE.md` には VibeUE / Blueprint 操作の罠が時系列で蓄積されている（末尾の gotcha 群が最重要）。
Codex等、Claude Code以外のツールで作業を引き継ぐ場合は `CLAUDE.md` の代わりに **`AGENTS.md`**（同一内容）を読むこと。

## 0.5 直近の作業（2026-09-07）: 駒モデル刷新 + 歩行アニメーション + 経路追従移動

`/Game/Doboroku/Blueprints/Board/BP_PlayerPiece` を作業員モデルに刷新し、歩行アニメーション・経路追従移動を実装済み。
詳細は memory の `project_player_piece_walk_animation.md` を参照。要点:

- 駒モデル: 旧コーン(プレースホルダー)→ `/Game/Characters/ConstructionWorker/Standard_Walk` スケルタルメッシュ
  （新規コンポーネント `PieceSkeletalMesh`、スケール**900**）。プレイヤー色識別は頭上の小球
  `PieceColorMarker`（既存の `MI_PlayerColor_*` を流用）に変更。旧`PieceMesh`は削除せず非表示化。
- **移動ロジックを瞬間移動→経路追従の補間移動に全面書き換え。** 盤面はスネーク状（1-7が+X、8-14が-X…と
  90度で折れ曲がる7セグメント構造）なので、単純な直線補間だと角を斜めに突っ切ってしまう
  （ユーザー報告「駒の移動方向と体の向きが正しくない」で発覚）。新規変数
  `CurrentCellIndex`/`MoveWaypoints`（配列）/`MoveWaypointIndex`/`TargetCellIndexForMove` と新規関数
  `GetCellLocationByIndex(Index)` を追加し、`MoveToCellIndex` は現在地の次のマスから目標マスまでの
  ウェイポイント列を組み立てて`Tick`で1区間ずつ歩くようにした。歩行アニメーションは
  `Standard_Walk_Anim` をループ再生、`MoveDuration`（1区間あたりの秒数、既定**1.8秒**）ごとに次の区間へ。
- 同一マスに複数駒がいる時の分散配置 `SetFrontFocus` が非表示化した旧`PieceMesh`をクラス指定で
  探していて無効化されていたのを新メッシュ向けに修正、分散幅の定数もスケール変更（150→900）に合わせて
  6倍に比例更新。あわせて駒が地面から浮いていたバグ（旧コーン用の高さオフセットを引きずっていた）も修正。
- **重大インシデント**: 移動完了待ちに `while piece.get_editor_property("bIsMoving"): time.sleep(0.1)` を
  Unreal組み込みPython内で実行し、**ゲームスレッドを完全にデッドロックさせてエディタが応答不能になった**
  （`Tick`とそのループが同一スレッドを奪い合うため）。`BuildAndLaunchGame.ps1 -SkipBuild` で復旧。
  **今後絶対にやらないこと**: エンジン駆動の状態変化をUnreal内Pythonの `while`/`time.sleep()` で
  待ってはいけない。別々の `execute_python_code` 呼び出しの間に、ホスト側（Bashツール等）で `sleep`
  すること。

## 0. 最初に確認すること

1. **`unreal-mcp` MCPサーバーの接続** — 失敗していることが何度かあった。Unreal側の作業前に必ず確認する。
   接続失敗は「機能が無い」のではなく接続の問題なので、ユーザーに再接続を依頼すること。
2. **PIEテスト前に** `unreal.PerformanceService.set_background_throttling(False)`、終わったら `True` に戻す。
3. **トークン節約ルール**（`CLAUDE.md` §10）に従うこと。研究室のTeamプランを**全員で共有**しているため、
   使いすぎると他の人の枠を奪う（超過課金は発生しない＝止める必要はないが、無駄遣いは避ける）。
4. **今後の実装方針（2026-09-06 ユーザー指示）**: これまで全機能をBlueprintのみで作ってきたが、
   **C++の方が実装しやすい部分（複雑な分岐ロジック・値の対応表・配線ミスが起きやすい処理など）は今後C++で書くこと。**
   `Source/doboroku_dev/` にはまだボイラープレートしかない（ゲームプレイクラスはゼロ）。UMG/Slateを
   C++から触るなら `doboroku_dev.Build.cs` に `Slate`/`SlateCore` の追加が必要。C++変更後は
   `BuildAndLaunchGame.ps1` でビルドし `lastBuild.status == "succeeded"` を確認するまで完了扱いにしない
   （`CLAUDE.md` 冒頭の Environment/evidence 節を参照）。単純な配線・ディスパッチャ購読・Widgetレイアウト
   は引き続きBlueprintの方が早いことが多いので、都度どちらが適切か判断する。

---

## 1. プロジェクト概要

「土木すごろく」— 土木を題材にした4人対戦型すごろくゲーム。Unreal Engine 5.8 + VibeUE の Python API で開発。

- **確定仕様書**: `Docs/土木すごろく_ゲーム仕様書_確定版_v1.0.md`（本書の §番号 はこの文書のもの）
- **プレイヤー構成**: P1 = 人間、P2〜P4 = CPU（`BP_DoborokuGameMode` にハードコード）。
  「1Pの番しかサイコロを振れない」のは**正しい動作**（`CanHumanRoll` が非CPUを要求している）。
- **主要アセット**:
  - `/Game/Doboroku/Blueprints/Core/` — `BP_DoborokuGameState` / `BP_DoborokuGameMode` / `BP_DoborokuPlayerState` / `BP_BoardCamera`
  - `/Game/Doboroku/Blueprints/UI/` — 各ウィジェット
  - `/Game/Doboroku/Blueprints/Board/` — `BP_PlayerPiece` / `BP_BoardCell`
  - `/Game/Doboroku/Data/` — DataTable・構造体・Enum

---

## 2. 最重要の設計原則 — ゲームロジックと表示の分離

**`TakeTurn` はサイコロ〜マス効果〜手番交代まで全部を同期的に解決する。**
一方、駒の移動・カメラ・UI は遅れて演出される。そのため **表示系が生のゲーム状態を直接読むと必ずズレる。**
実際にユーザーから3回連続で「ズレている」と報告を受け、その都度この原則で直した。

| 用途 | 参照するもの |
|---|---|
| ゲームロジック（判定・加点・進行） | `GetCurrentPlayer()` など**生の状態** |
| カメラの注視先 | `OnNextTurnReady` → `TurnTransitionDelay + CellUIDelay` 待ち |
| 「いまのばん」ラベル | `DisplayedTurnPlayer`（`PromoteDisplayedTurn` が `OnDiceStopped` 解禁後に更新、後述） |
| サイコロを振るボタンの有効/無効 | `CanHumanRoll()`（`DisplayedTurnPlayer == GetCurrentPlayer` を含む） |
| 物理サイコロの停止・出目表示・駒の移動 | 人間の手番は `OnDiceStopped`（スペース再押下）待ち、CPUは `TurnTransitionDelay` 後に自動（後述） |
| 各マスのUI生成 | `TurnTransitionDelay + CellUIDelay` 待ち |

**ただしブロック用フラグ（`b*Pending` 系）は即座に立てること。** 演出だけ遅らせ、ガードは遅らせない。
次に「〜がズレている」と言われたら、まずそこが生の状態を読んでいないかを疑うこと。

### サイコロの「目押し」停止（2026-09-06 追加）

サイコロは振ってから**人間の手番なら押した瞬間まで**回り続ける（タイマーで自動停止しない）。CPUの手番だけ
`TurnTransitionDelay` 後に自動停止する。`bDiceStopPending` / `OnDiceStopped`（GameState）が唯一の合図で、
`BP_Dice`・`BP_PlayerPiece`（駒移動）・`WBP_TurnHUD`（出目表示）は全員これを購読して同時に反応する。
詳細な設計・ハマった点は memory の `project_dice_roll_animation.md` を参照（`IsTurnInputBlocked` に
`bDiceStopPending` を足さないとCPUターンが人間の未確定ロールを追い越して進んでしまう、等）。

### ターン進行まわりの主要メンバー（`BP_DoborokuGameState`）

- **入力ガード**: `IsTurnInputBlocked()` = `bConstructionChoicePending` OR `bPreventionChoicePending`
  OR `bMinigamePending` OR `bPostGoalQuizPending` OR `bQuizWidgetOpen` OR（クイズ進行中）OR `bDiceStopPending`
- **ターン駆動**: `RequestHumanRoll()` → `CanHumanRoll()` → Custom Event `ExecuteTurn` → `ScheduleNextTurn`
  （`ScheduleNextTurn` はブロック中は自分を呼び直してポーリングし、解除されたらCPUなら続行・人間なら停止）
- **表示用**: `DisplayedTurnPlayer` / `PromoteDisplayedTurn` / `LastDiceValue` / `bDiceStopPending`
- **ディスパッチャ**: `OnDiceRolled` / `OnDiceStopped` / `OnNextTurnReady` / `OnConstructionChoiceRequested` /
  `OnPreventionChoiceRequested` / `OnMinigameResultReady` / `OnPostGoalQuizStarted` / `OnPostGoalQuizResolved`
  （いずれも引数なし。ウィジェット側が GameState から必要な値を直接読む方式）

---

## 3. 完成している機能

### ゲームシステム（仕様書の穴はすべて塞がった）

- **ターン進行** — `WBP_TurnHUD`（画面下中央）。「いまのばん: 1P（あなた）/ 4P（CPU）」「でため」「サイコロを振る」。
  CPUの手番は `ScheduleNextTurn` が自動進行し、選択待ち中は自動でポーズする。
  **スペースキーの入力経路は `BP_BoardCamera`（プレイヤーPawn）の1本だけ**で、同じ `RequestHumanRoll` ガードを通る。
- **クイズマス**（§7.4）`WBP_Quiz` — 4人同時回答、CPU自動回答（2〜7秒・正解率60%）、速度順位でコイン配分、20秒でタイムアウト。
- **建設マス**（§7.1）`WBP_ConstructionChoice` — 手番プレイヤー単独の選択。主要建設5種／全完成後はグレードアップ。
  費用不足・建設済み・強化済みは自動グレーアウト。
- **防災マス**（§7.2）`WBP_DisasterPreventionChoice` — 防災建設4種／被害の修復／点検を1リストに統合し状況で出し分け。
  **可変長リストを固定11スロット**（0-3 = 防災建設 / 4-9 = 修復 / 10 = 点検）で扱う設計。
- **ミニゲームマス**（§7.6）`WBP_MinigameResult` — 中身は §14 で対象外のため **順位ランダム＋報酬配布の暫定実装**。
  画面に「※ミニゲームの中身はこれから作ります」と明記。本実装は既存の `OnMinigameStarted` に繋げばよい（未使用で温存）。
- **ゴール後クイズ**（§7.5）`WBP_PostGoalQuiz` — ゴール済み・回答3問未満のみ。正解で知識+1（コインなし）。
  通常クイズとは**別の状態変数**を使う（同時に開きうるため）。開始は他UIが閉じるまで待つ。
- **災害マス・資金マス** — 既存実装（`TriggerDisaster` / `HandleFundCell`）。
- **結果画面** `WBP_ResultsScreen` — 合計まちづくりポイント順にソート表示。
- **スタート画面** `WBP_StartScreen` — 体験モード／通常モード選択。

### 演出・補助

- **カメラ** `BP_BoardCamera` — 桃鉄風の2段階演出。**ターンが回ってきた時点で（振る前に）その駒を参照**し、移動したら追従する。
- **駒** `BP_PlayerPiece` — 作業員モデル（`Standard_Walk`スケルタルメッシュ）が歩行アニメーション付きで
  盤面のスネーク経路をマス単位で歩く（2026-09-07実装、詳細は上記「0.5」参照）。同一マス上ではX/Yスロットで
  重ならないよう配置。
- **デバッグ設定画面** `WBP_DebugSettings` — PIE中に **Tabキー**で開閉。下記パラメータを実行中に調整できる。

---

## 4. 調整可能なパラメータ（Tabキーのデバッグ画面）

| 表示名 | 変数 | 既定値 | 意味 |
|---|---|---|---|
| Pitch / Yaw / Distance | — | — | カメラ位置 |
| FollowSpeed | `FocusInterpSpeed` | 2.0 | カメラが目標へ追いつく速さ |
| ターン遷移速度 | `TurnTransitionDelay` | 1.0 | 振ってから駒が動くまで |
| マス効果まち | `CellUIDelay` | 1.5 | 駒が着いてからマスUI・表示が切り替わるまで |
| CPUかんかく | `CPUTurnDelay` | 3.0 | CPUの手番間隔（**上2つの合計2.5秒より長く保つこと**） |

- ゲーム開始時は `StartGameEvent` で **1.5秒**待ってから最初のターンが始まる（盤面を見せるため）。
- **既定値は `BP_DoborokuGameMode::StartGameEvent` が実行時にセットしている。**
  デバッグ画面のスライダーは BeginPlay 時点の値しか読めないため、スライダー側のデザイン時の値と揃えること
  （揃っていないと表示が食い違う。詳細は `CLAUDE.md` の該当 gotcha）。
- 「まだ表示が早い／遅い」と言われたら、まず **マス効果まち** を動かしてもらうのが手っ取り早い。

---

## 5. 次にやるべきこと（優先度順）

> **システム的な穴は全て塞がっている。** 全マス種別と §13 のラウンド進行の各ステップが実際に動く。
> 残っているのは見た目・演出・コンテンツのみ。

1. ~~サイコロアセット~~ — **完了（2026-09-06、複数回の追加修正あり）**。`BP_Dice`
   （`/Game/Doboroku/Blueprints/Board/BP_Dice`）を実装済み。当初 `/Game/Fab/Classic_dice/dicemodel` を
   使う予定だったが、目の配置が1〜6の正しい対応になっていないことが判明したため、
   `/Engine/BasicShapes/Cube` + 21個の `Sphere` から自作。`OnTurnStarted`/`OnNextTurnReady` で駒の隣に
   事前移動。**「目押し」対応**: 振った後は人間の手番なら**スペースキーを再度押すまでタイマーなしで回り続け**、
   押した瞬間に `LastDiceValue` に対応する回転で着地・駒移動・HUD表示が同時に確定する（CPUの手番だけ
   `TurnTransitionDelay` 後に自動）。`GameState::OnDiceStopped` が唯一の合図で `BP_Dice`/`BP_PlayerPiece`/
   `WBP_TurnHUD` 全員がこれを購読。詳細・ハマった点（`IsTurnInputBlocked` に足さないとCPUが追い越す等、
   ノード削除後の繋ぎ直し忘れでサイコロが全く回転しなかった話も含む）は memory の
   `project_dice_roll_animation.md` と `CLAUDE.md` 末尾gotchaを参照。レベルに1体配置済み
   （`BP_Dice_Instance`）。**新規セッションでまず「サイコロ動く？」だけでも一度PIEで実際に見てから次に
   進むこと**（過去に配線切れが2週間分のデータチェックをすり抜けた実績あり）。
2. **タイトル画面** — 現状は `WBP_StartScreen`（モード選択）が最初。タイトルはその手前に挟む想定（§14 で正式名称は未定）。
3. **§12.1 常時表示HUD** — 4人分の合計ポイント／コイン、手番プレイヤーの強調。現状は開発用 `WBP_DebugHUD`（生テキスト）のみ。
4. **§12.2 ポイント獲得演出** — 獲得理由・種類・増加量の一時表示と数え上げ。現在は即時加算のみ。
5. ~~駒の最終モデルと歩行アニメーション~~ — **完了（2026-09-07）**。上記「0.5 直近の作業」参照。
   `project_player_piece_walk_animation.md` に全経緯あり。
6. **ミニゲーム3種の中身** — §14 で対象外。暫定実装で穴は塞いである。

### 既知の制限

- `GetHumanPostGoalParticipant` は**人間1人前提**。§2.1 は人間2〜4人も許容しているが、GameMode が
  1人 + CPU3体をハードコードしているため現状は問題なし。人間を増やすならゴール後クイズUIも
  `WBP_Quiz` と同じ4人分パネル方式にする必要がある。
- 「何も選べません」系のメッセージなど、§14 で保留になっている分岐は暫定文言のまま。

---

## 6. PIEでの検証レシピ

```python
# 1) PIE開始（StopPIE と StartPIE は別コールに分けること。同一コールだと失敗する）
unreal.PerformanceService.set_background_throttling(False)
vibeue.exec_tool("EditorToolset.EditorAppToolset", "StartPIE")

# 2) ゲーム開始（スタート画面の実ボタンハンドラを叩く）
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
gm = unreal.GameplayStatics.get_game_mode(world)
gm.get_editor_property("StartScreenWidgetRef").call_method("OnExperienceClicked")

# 3) サイコロを振る（inject_key は Actor の InputKey に届かない。生成ハンドラを直接呼ぶ）
# ※ 最初の1P（人間）とは限らない。手番の順序はゲーム開始時のサイコロで決まるので、
#   事前に gs.get_editor_property("DisplayedTurnPlayer").get_editor_property("PlayerNumber") で確認すること。
pawn = unreal.GameplayStatics.get_player_pawn(world, 0)
k = unreal.Key(); k.import_text("SpaceBar")
pawn.call_method("InpActEvt_SpaceBar_K2Node_InputKeyEvent_1", args=(k,))
# 人間の手番はここでサイコロが回転し始めるだけで止まらない（bDiceStopPending=True）。
# もう一度同じ呼び出しをすると「止める」判定になり、その瞬間の LastDiceValue に対応する回転で確定する。
# 回転演出自体を確認したい場合は、この直後と1秒後の dice.get_actor_rotation() を比較すること
# （bRolling が True のままかつ回転値が変化していることを見る＝過去に配線切れで無反応だった実績あり）。

# 4) ウィジェットのボタンを押す（GameMode の *WidgetRef から実ハンドラを呼ぶ）
w = gm.get_editor_property("ConstructionWidgetRef")
w.call_method("BndEvt__WBP_ConstructionChoice_Btn_Option0_K2Node_ComponentBoundEvent_0_OnButtonClickedEvent__DelegateSignature")

# 5) テスト用に手番を進めたいときは内部APIを直接（ガードの内側）
gs = unreal.GameplayStatics.get_game_state(world)
gs.call_method("ExecuteTurn")
```

- **ガードは必ず両方向で確認する**（ブロック中は動かない ＋ 非ブロック時はちゃんと動く）。
  片方だけだと「そもそも呼べていなかった」のを見逃す（実際に一度見逃しかけた）。
- 自動クローズするパネルはMCPの往復より短命。見た目を見たいときは一時的に Duration を伸ばす。
- 状態で判定できることはスクリーンショットを撮らない（トークン節約）。多カラムのレイアウトだけは実機スクショ必須。

---

## 7. 参照すべきメモリファイル

`C:\Users\kinosita\.claude\projects\C--Users-kinosita-Documents-Unreal-Projects-doboroku-dev\memory\` 配下:

- `MEMORY.md` — 全メモリのインデックス。まずこれ。
- `project_dice_roll_animation.md` — **サイコロ実装の全経緯（Fabアセット断念→自作→サイズ調整→重なり回避→
  目押し化→回転が動かないバグの発見と修正）。サイコロ絡みの作業前に必読。**
- `project_turn_input_and_minigame.md` — **ターン送り・CPU自動進行・入力ガード・演出タイミング3段階の修正履歴（サイコロアセットを足す前に必読）**
- `project_post_goal_quiz.md` — ゴール後クイズ（通常クイズと状態を分けた理由・開始を遅延させた理由）
- `project_construction_cell_ui.md` — 建設マスUIの設計判断
- `project_disaster_prevention_cell_ui.md` — 防災マスUI（可変長リストを固定11スロットで扱う設計）
- `project_quiz_cell_implementation.md` — クイズマス実装の経緯と重大バグ3件
- `project_results_screen.md` — 結果画面／スタート画面
- `project_piece_and_camera_roadmap.md` — 駒・カメラの設計判断（旧プレースホルダー時代の記録。解決済み）
- `project_player_piece_walk_animation.md` — **駒モデル刷新・歩行アニメーション・経路追従移動の全経緯
  （2026-09-07）。今後駒の見た目・移動に触るなら必読。**
- `feedback_debug_settings_screen_pattern.md` — デバッグ設定画面への項目追加パターン

---

## 8. 特に踏みやすい罠（全文は `CLAUDE.md` 末尾）

**Blueprint編集を始める前に `CLAUDE.md` の gotcha 群に目を通すこと。** 特に危険なもの:

- `build_graph` の `variable_set` は `params` の `"value"` を**エラーも出さず無視する**。必ず `set_node_pin_value` で設定し readback で確認する。
- `build_graph` の `spawner_key` は `SPAWN ...` キーを受け付けない → `create_node_by_key` を使う（キーは日本語ローカライズ。必ず `discover_nodes` から取る）。
- 別クラスのメンバーへの Set は `create_node_by_key` の `SPAWN K2Node_VariableSet|Set <名前>` か `member_set`。`variable_set` は `class` 指定を無視する。
- クラス型・オブジェクト型のピン既定値は `get_node_details` に**表示されない**。設定失敗と誤判断しないこと。
- 同一オブジェクトから同じ `Delay` 入り Custom Event を複数回呼ぶと、後のDelayが前を潰す → 呼び出し元インスタンスごとに分ける。
- 手作業で「4人分を4回展開」した複雑な配線は、コンパイルが通るのに実行が不安定になることがある → `ForEachLoop` に書き直すと直る。
- 「全員が条件を満たしたか」は `ForEachLoopWithBreak` より**カウンタと配列長の比較**の方が確実。
- HorizontalBox / VerticalBox の子スロットは既定 `Automatic` で横並びが左に潰れる → `find_object` で `Slot` を掴んで `SlateChildSize(FILL)`。
- 入力にガードを足す前に**全Blueprintで同じキーのバインドを洗う**（実際に発火するのは所持Pawn側）。
- `InputService.inject_key` は Actor の InputKey に届かない（`handled_down:true` でも発火していない）。
- クリックハンドラは**自前の表示更新を先、ゲーム側の呼び出しを後**に書く（逆だと結果表示を上書きしてしまう）。
- `LogsToolset.GetLogEntries` は必ず `category:"LogBlueprint", pattern:"Error"` に絞る（広いと自分のPython出力を拾って大量にトークンを消費する）。
- PIEでの `Delay` は指定時間の約2倍かかる（原因未特定・実害は軽微）。
- `StopPIE` は非同期。同一コール内で `StartPIE` すると失敗する。
- PIE中・停止直後は `get_nodes_in_graph` などが `None` / 空を返すことがある → `scan_paths_synchronous(force_rescan=True)` して読み直す。
- `KismetMathLibrary::Add_FloatFloat` は存在しない（`Add_DoubleDouble` を使う）。関数名を1つ間違えると、それを参照する接続すべてが別々の失敗として報告される。
- `capture_image {"source":"editor"}` はレベルエディタが複数ペイン構成（`ViewportService.get_viewport_info().layout != "OnePane"`）だと**別ペインの古い画面を撮り続けることがある**。撮り直す前に一度 `set_viewport_layout("OnePane")` + `set_viewport_type("perspective")` + `set_realtime(True)`。
- Fabの「ダイス」的アセットは**目の配置が1〜6と対応している保証がない**（このプロジェクトの`Classic_dice`は実際に対応が壊れていた）。ゲームロジックに使う前に全6面を目視確認すること。
- **`delete_node` でexecチェーン途中のノードを消したら、その手前のノードの `then` を次のノードへ明示的に繋ぎ直す。** `disconnect_pin`で隣接ピンを掃除しただけでは自動的には繋がらない。コンパイルは通り、データ状態のチェックも通ってしまうため、実際にPIEで**視覚的に**（例: 1秒間隔で2回actorの回転値をサンプリングするなど）確認しないと見逃す。実際にサイコロの回転演出がまるごと死んでいたのに気づかなかった実績あり。

---
## 【下水道ミニゲーム】水が来る演出を作り直し（2026-09-29）
- **C++ `ADoborokuSewerSurge`**（`Source/doboroku_dev/DoborokuSewerSurge.*`、`Lvl_PipeCleaner` のアクター `Show_SewerSurge`）。演出だけで、ルールは `BP_GS_PipeCleaner` の `UpdateWave` のまま。`WavePhase` が 2 になった瞬間に開始し、`WaveDuration`（3秒）で流れ切る。旧 `BP_PipeWave` は BeginPlay で隠して Tick も止めている（アクターは残してある）。
- **水は全部の場所に届く**：本管の両端・3本の枝管の奥の計5か所から流れ込み、両端の出口と枝管の奥は滝、マンホール3本からは水柱。予告（WavePhase 1）の間は滝がちょろちょろ落ちる。
- **見た目**：流れる水の板（`/Game/MiniGames/PipeCleaner/Wave/M_SewerSurge`：流れの筋、泡立つ波頭、先頭はギザギザ、WPO で盛り上がる）、水しぶき粒（ISM）、霧（`ADoborokuPuff`）、流水音（River02、SC_SE）。
- **Niagara**：メインマップのダムの滝と同じ `BP_SplineVFX_WaterSplash` アクターを、流れごとに2〜3本、滝の足元に1本（マンホールは十字に2本）、計23本出す。スプラインを流れの経路に置き換え、`GrowSpeed`=1/流れる時間 にすると、しぶきが波の先頭と一緒に伸びる。**素の NiagaraComponent に Progress=1 を入れても描画されない**。アクターの BeginPlay のタイムラインが Progress を 0→1 に上げる必要がある。
- アセット作成と配置は `Tools/Minigame/sewer_surge.py`（`update_code()` はマテリアルのコードだけを書き換える。`build_material()` で既存マテリアルを作り直すと、`!IsRooted()` のアサートでエディタが不安定になった）。
- PIE で確認済み：説明を閉じて自然に進めると、残り13秒で予告、残り10秒で波が来た。本管と枝管に水が入り、滝・水柱・しぶきが出る。Niagara のアクター23本すべてが active。テストは `Show_SewerSurge.call_method("DebugStart")` で任意に起こせる。

## 【下水道ミニゲーム】泥水の色・下水道らしい見た目・端を暗いトンネルに（2026-09-29 続き）
- **壁のマテリアル** `/Game/MiniGames/PipeCleaner/Materials/M_SewerWall`（`Tools/Minigame/sewer_look.py`）。レンガ積み（ワールド座標の三面投影）、床ぎわの泥汚れと水位の跡、垂れた筋、床ぎわだけ濡れて光る。`Mode` 0=レンガ／1=錆びた鉄／2=泥／3=黒。明るい遊び場（x 0..12614、|y|<=4600）の外側では距離に応じて黒くなる（`DarkLen` 1400）。`MI_PipeWall`（Tint 0.62,0.57,0.5）・`MI_PipeJoint`・`MI_PipeCap` をこの親に付け替え、`MI_SewerSludge`／`MI_SewerIron`／`MI_SewerBlack` を新設。
- **泥水**: 床 `MI_PipeFloor`、しぶき粒 `M_SewerDrop`、流れる水の板 `M_SewerSurge`（トンネルの奥では暗くなる）、`ADoborokuSewerSurge` の既定色（WaterColor／FoamColor／MistColor）。
- **水の出どころ**: 本管の両端と枝管3本の奥の暗いトンネルから床を流れてくる。端の天井からの滝は廃止（マンホールの水柱3本だけ残す）。Niagara のしぶきは水の先頭が明るい遊び場に入ってから出す（`SurgeEntryDist`）。Niagara のしぶきの色はパック側の粒子色でダムの滝と共通なので白いまま。
- **端のトンネル・小物** `Tools/Minigame/sewer_dress.py`（ラベル `SD_*`、フォルダ SewerDress、当たり判定なし）: 本管は両端に2区間（約4600）、枝管は奥へ3000延長し、継ぎ目の輪と奥の黒い蓋を置いた。壁ぞいの配管（本管両側2本ずつ＋枝管1本ずつ）と留め金具、壁の排水口9か所、マンホールのたて穴のはしご。作り直しは `D.clear()` → `tunnels()` → `rings()` → `props()` → `save()`。
- **端の蓋**（`MainSeg_A.CapStart`／`MainSeg_D.CapEnd`／`Branch_1..3.CapEnd`）は非表示・当たり判定は残した（ロボットは今までどおり端で止まる）。BP に構築スクリプトは無いので、インスタンスの非表示はそのまま保存される。
- テスト用の一時アクター `TEMP_NiagaraTest` は削除した。
- PIE で確認済み: 泥色の床、レンガ・錆びた配管・排水口の見た目、残り10秒で波が来てマンホールの水柱と泥色の水の板が流れること、端のトンネルが暗闇へ続いて見えること（エディタ画面）。
- **注意**: Custom ノードの HLSL で変数名に `line` を使うとコンパイルエラーになり、既定マテリアル（白）で描かれる（`line` は HLSL のキーワード）。

## 1.32 直近の作業（2026-12-24）: 4つ目のミニゲーム「トンネルほり」を本番へ

- 順番は すごろくを始めるたびに変わる（`UDoborokuGameLibrary::PickMinigameLevel`）。4つを一巡するまで同じ物は出ない。最初の1つは前のゲームの最初と必ず違う。試験で最初を決めるのは `-DoborokuFirstMinigame=0..3`（レース/下水道/橋/トンネル）。
- A（スペース）連打でほる、天井が赤くなったら B（Enter）でささえる。落ちるまでの時間は毎回ちがうが、赤くなってすぐ押せば必ず間に合う。出口に近いほど、その時間が短くなる。
- 難しさを変える所: エディタの「編集 → プロジェクト設定 → ゲーム → トンネルほり」。コードは変えなくてよい。exe に入れるには作り直しがいる。
- 自動プレイで通しを確認。人が遊んだときの難しさ・音・実物のコントローラーは未確認。
- 同じ日に直した物: 擁壁の2枚の間のV字のすき間（`Tools/TerrainGen/retaining_wall_close_gap.py`）、クイズの問題文の箱と答えの重なり（`WBP_Quiz`・`WBP_PostGoalQuiz2`）、レースの影側が真っ黒だった所（空の光 1.0→2.4、`Tools/Minigame/race_sky.py`）、舗装のロードローラーの色飛び（`DoborokuBuiltSwitch.cpp` の `CalmRollerPaint`）。
- 通しプレイの道具: `Tools/Test/fullplay.ps1`（全部自動で遊んで1fpsで録画）と `fullplay_report.sh`（ログの要点）。外付けGPUで同時に動かすのは2つまで。

### 1.32b 画面のテイストの統一と結果発表（2026-12-24）

- 結果発表前の「準備中」は木の看板・表彰台・4人の絵（依頼者の承認済み）。絵の台本 `Saved/ChatRoles/loading_tips/make_result2.py`、取り込み `Tools/UI/import_loading_result.py`。
- 「3 2 1」「おわり！」「ピカピカ！」「つぎの はしへ」などは立体的な字の絵。C++ の `UDoborokuPopText`（文字が決まった言葉のときだけ絵に替わる `UTextBlock`）。絵は `SourceArt/UI/Pop/make_pop.py`、置き場所は `/Game/UI/Minigame/T_Pop_*`（`DefaultGame.ini` の DirectoriesToAlwaysCook に入れた）。
- お知らせの箱（盤面・CPUの行動・クイズの正解・下水道の案内）は、黄色いわく＋しま模様の `T_Pop_Panel` にそろえた。まとめて当てる台本は `Tools/UI/ui_style_20261224.py`（何度動かしてもよい。`-skipart` で絵の取り込みを省く）。
- 結果発表で3位の人の顔が下を向いて見えなかった・1位の顔がつばの影で暗かった: `Tools/UI/result_faces.py`（3位の動きの首を起こす。**重ねがけ禁止**）と `result_light.py`（正面からの光）。16:10 は `DoborokuFitResultCamera` と `result_backdrop.py`。
- レースの町側の日かげが黒くつぶれていた: SkyLight がマップを開いた瞬間（空の絵の読み込み前）に一度だけ空を取り込んでいた。`DoborokuRetakeSky`（DoborokuAudioDirector.cpp）が遊び方の画面の間に取り込み直す。
- スタートの横と左のトンネルの横で焼け跡のように見えた枝だけの茂み（`SM_Bush_05`、`Edge_Bush_01/04/07`）を `SM_Bush_01` に替えた: `Tools/TerrainGen/bare_bushes_to_leafy.py`。山の中の葉のない木（`SM_Tree_07`、91本）も葉のある `SM_Tree_01` に替えた: `Tools/TerrainGen/bare_trees_to_leafy.py`（保存は `-treesave`）。元のファイルは `C:\doboroku_backup\before_bare_trees_20261224`。
- 1行の案内は「Ⓐ または スペース エンター　スタート」の順（前は「または」が最後に来ていた）。
- マニュアル6ページの写真を今の画面に差し替え（元は `C:\doboroku_backup\before_manual_photos_20261224`）。
- 通しプレイ: p1・p2・q1・q2・r1・r2（1〜4人、7ターン・通常、1600×900 と 1280×800）すべて完走。
- 配る exe: `Packaged_1224d`（Shipping、2026-12-24 07:11）。試験用 `PackagedDev_1224d`。zip は `C:\doboroku_backup\exe\doboroku_1224d.zip` と Box の `土木すごろく_バックアップ\20261224_exe\`（SHA256 05bda7a2…）。
- 内蔵GPU（研究室のPCの Intel Graphics、exe の Development 版、1280×800）の通し x1・x2・x3 も完走。x1（録画なし）の平均fps: 盤面66〜95、レース98〜102、トンネル123〜127、下水道148、橋331〜338、結果発表162〜165。x3 は最後の直し（茂み）を入れた exe。
- 未確認: 学校のノートPC、実物のコントローラー、音、人が遊んだトンネルほりの難しさ、本物の場面での「ピカピカ！」「つぎの はしへ」。
