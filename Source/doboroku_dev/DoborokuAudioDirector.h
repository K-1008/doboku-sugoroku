// BGM and sound effects for the whole game (2026-09-26: the title / board / minigame BGM assets existed but nothing
// played them — HANDOFF §0.67 "BGMの仕組みは作りかけ").
//
// One GameInstanceSubsystem watches the loaded level and its GameState every frame and picks the BGM:
//   Doboroku_Main  : title BGM until the game is set up (GameState.ActiveTurnOrder is empty), then the board BGM;
//                    when a quiz panel opens (bQuizWidgetVisible / bPostGoalQuizPending) the question jingle
//                    SE_Quiz_Question, then the thinking-time BGM BGM_Board_Quiz while it stays; BGM_Board_FinalTurn in
//                    the last round of the 7-turn mode (2026-09-28, spec add-5)
//   Lvl_RaceTest   : race BGM, then the minigame result jingle once BP_GS_Race.ResultActive turns true
//   Lvl_PipeCleaner / Lvl_BridgeInspection: BGM_Pipe / BGM_Bridge, then the jingle once bResultsFinalized turns true
//   L_Result       : nothing here (BP_ResultGameMode plays T_BGM_Result itself)
// Tracks cross-fade. Minigame sound effects (start, goal, score) are also raised here from GameState changes, so the
// minigame Blueprints need no wiring. Board code calls PlaySE / SetRainAmbient directly.
#pragma once

#include "CoreMinimal.h"
#include "Subsystems/GameInstanceSubsystem.h"
#include "Tickable.h"
#include "DoborokuAudioDirector.generated.h"

class UAudioComponent;
class USoundBase;

UENUM(BlueprintType)
enum class EDoborokuSE : uint8
{
	Score,        // points / coins gained
	Start,        // minigame start button
	Goal,         // race goal
	// 2026-09-29 (SourceArt/Audio/BGM_mp3): played by the C++ map shows at the moment they happen on screen
	BoardBuild,   // a construction / disaster prevention facility is finished (build show)
	BoardUpgrade, // a construction is graded up (upgrade show)
	BoardQuake,   // an earthquake starts (quake show) — long (10.8 s), stop it with StopQuakeSE
	BoardDefend,  // a disaster was stopped by a built facility (defended show)
	BoardPoint,   // board HUD points go up (score popup)
	BoardCoin,    // board coins go up and no points at the same time (score popup)
	RaceStart,    // race countdown 3-2-1-GO (beeps at 0 / 1 / 2 s, long tone at 2.9 s)
	RoadPaving,   // 2026-09-29: the road roller drives (road paving build show) — long (16.7 s), stop it with StopPavingSE
	ResultApplause, // 2026-09-29: the pieces start clapping on the result screen (BP_ResultGameMode.StartClapping)
};

UCLASS()
class DOBOROKU_DEV_API UDoborokuAudioDirector : public UGameInstanceSubsystem, public FTickableGameObject
{
	GENERATED_BODY()
public:
	static UDoborokuAudioDirector* Get(const UObject* WorldContextObject);

	/** One-shot 2D sound effect (rate-limited per kind, so a batch of popups plays one sound). */
	UFUNCTION(BlueprintCallable, Category = "Doboroku|Audio", meta = (WorldContext = "WorldContextObject"))
	static void PlaySE(const UObject* WorldContextObject, EDoborokuSE Kind);

	/** Fades out the earthquake sound (the show moved on to the damage / ended). */
	UFUNCTION(BlueprintCallable, Category = "Doboroku|Audio", meta = (WorldContext = "WorldContextObject"))
	static void StopQuakeSE(const UObject* WorldContextObject, float FadeTime = 1.0f);

	/** Fades out the road roller sound (the roller has finished, or the show was cut short). */
	UFUNCTION(BlueprintCallable, Category = "Doboroku|Audio", meta = (WorldContext = "WorldContextObject"))
	static void StopPavingSE(const UObject* WorldContextObject, float FadeTime = 0.5f);

	/** One of the numbered sounds /Game/Audio/SE/<Name>_01.._NN at random, never the same twice in a row (user's sounds 2026-12-24). */
	static void PlayVariant(const UObject* WorldContextObject, const TCHAR* Name, int32 Count, float Volume, float Pitch = 1.f);
	/** The building site of a facility (index of the town finale's list): beat 0 is the hammer, the next ones belong to the facility.
	 *  The machine that runs under it is held for a moment by every call, and fades by itself when the calls stop. */
	static void WorkSite(const UObject* WorldContextObject, int32 Facility, int32 Beat);

	/** Heavy-rain loop for the rain disaster shows. */
	UFUNCTION(BlueprintCallable, Category = "Doboroku|Audio", meta = (WorldContext = "WorldContextObject"))
	static void SetRainAmbient(const UObject* WorldContextObject, bool bOn);

	UPROPERTY(BlueprintReadWrite, Category = "Doboroku|Audio") float BGMVolume = 0.5f;
	UPROPERTY(BlueprintReadWrite, Category = "Doboroku|Audio") float SEVolume = 0.8f;
	UPROPERTY(BlueprintReadWrite, Category = "Doboroku|Audio") float RainVolume = 0.6f;
	/** Board show sounds (build / upgrade / quake / defend) and the race countdown. */
	UPROPERTY(BlueprintReadWrite, Category = "Doboroku|Audio") float BoardSEVolume = 1.0f;

	// FTickableGameObject
	virtual void Tick(float DeltaTime) override;
	virtual TStatId GetStatId() const override { RETURN_QUICK_DECLARE_CYCLE_STAT(UDoborokuAudioDirector, STATGROUP_Tickables); }
	virtual ETickableTickType GetTickableTickType() const override { return IsTemplate() ? ETickableTickType::Never : ETickableTickType::Always; }
	virtual bool IsTickableWhenPaused() const override { return true; }
	virtual UWorld* GetTickableGameObjectWorld() const override;

private:
	enum class ETrack : uint8 { None, Title, Board, BoardQuizIntro, BoardQuiz, BoardFinalTurn, Minigame, PipeGame, BridgeGame, MinigameResult, TunnelGame, BoardDisaster, TownFinale };

	void SwitchTrack(UWorld* World, ETrack Track);
	void WatchRaceHits(UWorld* World);
	void WatchMinigame(UWorld* World, const UObject* GS, bool bRace, ETrack GameTrack);

	UPROPERTY(Transient) TObjectPtr<UAudioComponent> Music;
	/** The board BGM paused while the quiz BGM plays, so it resumes where it was after the quiz (2026-09-28). */
	UPROPERTY(Transient) TObjectPtr<UAudioComponent> Parked;
	ETrack ParkedTrack = ETrack::None;
	/** Quiz start (2026-09-28): the question jingle plays first (board BGM paused, BoardQuizIntro = silence), then the
	 *  thinking-time BGM. */
	bool bPrevQuiz = false;
	double QuizBGMAt = 0.0;
	UPROPERTY(Transient) TObjectPtr<UAudioComponent> Rain;
	UPROPERTY(Transient) TObjectPtr<UAudioComponent> QuakeSE;
	UPROPERTY(Transient) TObjectPtr<UAudioComponent> PavingSE;
	/** Race countdown widget last seen on the race GameMode (a new one = a round's countdown started). */
	TWeakObjectPtr<UObject> PrevCountdown;
	TWeakObjectPtr<UWorld> MusicWorld;
	ETrack Current = ETrack::None;
	TMap<uint8, double> LastSE;
	/** A rain / earthquake show is on: its own music until the show slot has been free for a moment. */
	bool bDisaster = false;
	float DisasterFree = 0.f;
	/** The machine running on the building site. */
	UPROPERTY(Transient) TObjectPtr<UAudioComponent> WorkLoop;
	double WorkLoopUntil = 0.0;
	/** Race: what every machine / pile was doing in the last frame. */
	TMap<TWeakObjectPtr<AActor>, FVector2f> RaceSeen;

	// minigame change detection (reset whenever the world changes)
	TWeakObjectPtr<const UObject> WatchedGS;
	bool bPrevIntro = true;
	int32 PrevFinishCount = 0;
	int32 PrevScoreSum = 0;
};
