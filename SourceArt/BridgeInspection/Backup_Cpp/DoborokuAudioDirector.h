// BGM and sound effects for the whole game (2026-09-26: the title / board / minigame BGM assets existed but nothing
// played them — HANDOFF §0.67 "BGMの仕組みは作りかけ").
//
// One GameInstanceSubsystem watches the loaded level and its GameState every frame and picks the BGM:
//   Doboroku_Main  : title BGM until the game is set up (GameState.ActiveTurnOrder is empty), then the board BGM
//   Lvl_RaceTest   : minigame BGM, then the minigame result jingle once BP_GS_Race.ResultActive turns true
//   Lvl_PipeCleaner: minigame BGM, then the jingle once BP_GS_PipeCleaner.bResultsFinalized turns true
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

	/** Heavy-rain loop for the rain disaster shows. */
	UFUNCTION(BlueprintCallable, Category = "Doboroku|Audio", meta = (WorldContext = "WorldContextObject"))
	static void SetRainAmbient(const UObject* WorldContextObject, bool bOn);

	UPROPERTY(BlueprintReadWrite, Category = "Doboroku|Audio") float BGMVolume = 0.5f;
	UPROPERTY(BlueprintReadWrite, Category = "Doboroku|Audio") float SEVolume = 0.8f;
	UPROPERTY(BlueprintReadWrite, Category = "Doboroku|Audio") float RainVolume = 0.6f;

	// FTickableGameObject
	virtual void Tick(float DeltaTime) override;
	virtual TStatId GetStatId() const override { RETURN_QUICK_DECLARE_CYCLE_STAT(UDoborokuAudioDirector, STATGROUP_Tickables); }
	virtual ETickableTickType GetTickableTickType() const override { return IsTemplate() ? ETickableTickType::Never : ETickableTickType::Always; }
	virtual bool IsTickableWhenPaused() const override { return true; }
	virtual UWorld* GetTickableGameObjectWorld() const override;

private:
	enum class ETrack : uint8 { None, Title, Board, Minigame, MinigameResult };

	void SwitchTrack(UWorld* World, ETrack Track);
	void WatchMinigame(UWorld* World, const UObject* GS, bool bRace);

	UPROPERTY(Transient) TObjectPtr<UAudioComponent> Music;
	UPROPERTY(Transient) TObjectPtr<UAudioComponent> Rain;
	TWeakObjectPtr<UWorld> MusicWorld;
	ETrack Current = ETrack::None;
	TMap<uint8, double> LastSE;

	// minigame change detection (reset whenever the world changes)
	TWeakObjectPtr<const UObject> WatchedGS;
	bool bPrevIntro = true;
	int32 PrevFinishCount = 0;
	int32 PrevScoreSum = 0;
};
