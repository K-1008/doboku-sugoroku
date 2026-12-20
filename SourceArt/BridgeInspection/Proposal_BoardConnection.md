# 橋の点検ミニゲームを盤面につなぐ：C++ の変更と、下水道管の開始音の修正案（2026-09-28 夜の作業【47】）

元のファイルの控え：`SourceArt/BridgeInspection/Backup_Cpp/`（DoborokuGameLibrary.cpp/.h、DoborokuAudioDirector.cpp/.h。変える前に写した）

## (a)(b) 変えたところ（**残した**。エディタを閉じずに Live Coding でコンパイルでき、エラー・警告は無し）

- `Source/doboroku_dev/DoborokuGameLibrary.cpp` の `UDoborokuGameLibrary::PickMinigameLevel()`（196〜200 行目）。前回と同じレベルを除いて、3つから選ぶ（選び方は前のまま）。

  ```cpp
  // 変更前
  	static const FName Levels[] = {
  		FName(TEXT("/Game/Maps/Lvl_RaceTest")),
  		FName(TEXT("/Game/MiniGames/PipeCleaner/Maps/Lvl_PipeCleaner")) };
  // 変更後
  	static const FName Levels[] = {
  		FName(TEXT("/Game/Maps/Lvl_RaceTest")),
  		FName(TEXT("/Game/MiniGames/PipeCleaner/Maps/Lvl_PipeCleaner")),
  		FName(TEXT("/Game/MiniGames/BridgeInspection/Maps/Lvl_BridgeInspection")) };
  ```

- `Source/doboroku_dev/DoborokuAudioDirector.cpp` の `UDoborokuAudioDirector::Tick`（178〜183 行目）。橋の点検にも、パイプと同じ BGM・開始音・得点音・結果のジングルが付く。

  ```cpp
  // 変更前
  	else if (Map == TEXT("Lvl_PipeCleaner"))
  	{
  		if (GS) WatchMinigame(World, GS, false);
  	}
  // 変更後
  	else if (Map == TEXT("Lvl_PipeCleaner") || Map == TEXT("Lvl_BridgeInspection"))
  	{
  		// the bridge inspection GameState has the pipe cleaner's flags (bIntroActive, PlayerScores, bResultsFinalized),
  		// so it gets the same BGM, start / score sounds and result jingle (2026-09-28, request 47)
  		if (GS) WatchMinigame(World, GS, false);
  	}
  ```

  - `BP_GS_BridgeInspection` には `bIntroActive`・`PlayerScores`・`bResultsFinalized` がある（パイプの GS と同じ名前）。そのため、今の `WatchMinigame` をそのまま使える。
  - 「ゴール音」は、パイプの経路では鳴らさない（レースだけ）。パイプと同じにしたので、橋の点検でも鳴らない。
- ビルド:
  - 2026-09-28 の夜に `LiveCoding.Compile` を2回実行した。
  - `%LOCALAPPDATA%/UnrealBuildTool/Log.txt`: 36ファイルをコンパイルして `Result: Succeeded`。エラー・警告は0件。
  - **ただし Live Coding は2回とも「no code changes detected」と言い、動いているエディタに差し替えなかった。** `DoborokuGameLibrary.pick_minigame_level()` を30回呼んでも、レースとパイプしか出なかった。
  - 次にエディタを起動するとき（通常のビルドのあと）に効く。
- 元に戻すとき: `SourceArt/BridgeInspection/Backup_Cpp/` の2つの .cpp を `Source/doboroku_dev/` に書き戻して、ビルドする。

## (e) 下水道管の開始音が「スタート！」より3秒早く鳴る（直していない）

> **2026-09-28 追記：開始の音が説明画面を閉じたときに鳴るのは、わざとそうしている（不具合ではない）。下の修正案は使わないこと。**（HANDOFF §0.98）

### 原因
- `Source/doboroku_dev/DoborokuAudioDirector.cpp` の `UDoborokuAudioDirector::WatchMinigame`（129〜131 行目）が、開始音を「説明画面が閉じた瞬間」に鳴らしている。
  - 説明画面が閉じた瞬間 = `bIntroActive` が true から false に変わったとき（レースは `IntroActive`）。

  ```cpp
  const bool bIntro = DoborokuRefl::GetBool(GS, bRace ? TEXT("IntroActive") : TEXT("bIntroActive"), false);
  if (bPrevIntro && !bIntro) PlaySE(World, EDoborokuSE::Start);
  bPrevIntro = bIntro;
  ```
- 下水道管は、説明画面を閉じたあと3秒のカウントダウンがあり、その終わりに「スタート！」が出る。
  - `BP_GS_PipeCleaner.CloseIntro` が `bCountdownActive` を true にする。
  - `WBP_PipeCleanerCountdown` は、3・2・1 のあとに「スタート！」の画像を出す。
- そのため、開始音はカウントダウンの始まり（「3」が出る瞬間）に鳴り、「スタート！」より約3秒早い。
- 橋の点検も同じ作り（説明画面 → 3秒のカウントダウン → 開始）なので、下の【47】(b) でパイプと同じ扱いにしたことで、同じく約3秒早く鳴る。

### 修正案（パイプと橋の点検だけを変える。レースは変えない）
- 開始音を鳴らすきっかけを、パイプ系（`bRace == false`）では「カウントダウンが終わった瞬間（`bCountdownActive` が true から false に変わったとき）」にする。
- 変更前（`DoborokuAudioDirector.cpp` 129〜131 行目）：

  ```cpp
  	const bool bIntro = DoborokuRefl::GetBool(GS, bRace ? TEXT("IntroActive") : TEXT("bIntroActive"), false);
  	if (bPrevIntro && !bIntro) PlaySE(World, EDoborokuSE::Start);
  	bPrevIntro = bIntro;
  ```

- 変更後：

  ```cpp
  	// race: the start sound when the intro closes (as before).
  	// pipe cleaner / bridge inspection: when their 3 s countdown ends, i.e. with "スタート！"
  	const bool bIntro = bRace ? DoborokuRefl::GetBool(GS, TEXT("IntroActive"), false)
  	                          : (DoborokuRefl::GetBool(GS, TEXT("bIntroActive"), false) ||
  	                             DoborokuRefl::GetBool(GS, TEXT("bCountdownActive"), false));
  	if (bPrevIntro && !bIntro) PlaySE(World, EDoborokuSE::Start);
  	bPrevIntro = bIntro;
  ```

  - 説明画面かカウントダウンのどちらかが出ている間は「まだ始まっていない」と見なす。両方が終わった瞬間に1回だけ鳴る。
  - 注意：下水道管の `CloseIntro` は `bGameActive` と `bCountdownActive` を同時に true にする。カウントダウン中も残り時間が減っている（HANDOFF の作業7の朝の確認 13）。`bCountdownActive` が false に戻る時刻が「スタート！」の時刻と合っているかは、直すときに PIE で確かめる必要がある。
  - ヘッダ（.h）は変えなくてよい。
