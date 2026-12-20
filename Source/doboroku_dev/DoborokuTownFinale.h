// Town finale (2026-09-29): after everybody has reached the goal, before the result level opens, the 現場監督 walks the
// players through the town they built together.
//   1. the town is shown as it was at the start (every facility site back to its "before" look),
//   2. each facility that was built rises again, one after another, with the builder's name and what it does,
//   3. the disasters the town survived are shown ("○Pが つくった ダムが、川の氾濫を 2回 ふせいだよ！"),
//   4. a look at the whole town, then the result level opens.
// The talking uses the tile explanation widget (WBP_TileExplanation: 現場監督 picture + speech bubble, rich text with ruby).
// This only presents rule data (GameState.MajorConstructionStates / DisasterPreventionStates); it never changes the rules.
//
// How it is entered: BP_DoborokuGameMode.WaitGameEndPresentation polls until the turn is no longer blocked. It now asks
// UDoborokuTownFinaleLibrary::TownFinaleShouldHold(bTurnBlocked); the first call with bTurnBlocked == false spawns the
// finale, which keeps answering "hold" until it is over.
#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Kismet/BlueprintFunctionLibrary.h"
#include "Subsystems/GameInstanceSubsystem.h"
#include "Tickable.h"
#include "Widgets/SWidget.h"
#include "DoborokuTownFinale.generated.h"

class ACameraActor;
class UUserWidget;
class UTexture2D;
class ADoborokuBuiltSwitch;
class ADoborokuBridge;
class ADoborokuQuakeBuildings;

/** Remembers which disasters the town's facilities stopped. The GameState only keeps the LAST disaster (its "scratch"
 *  values), and the board level is reloaded after every minigame, so this lives in the GameInstance. */
UCLASS()
class DOBOROKU_DEV_API UDoborokuTownLog : public UGameInstanceSubsystem, public FTickableGameObject
{
	GENERATED_BODY()
public:
	static UDoborokuTownLog* Get(const UObject* WorldContextObject);

	/** DT_Damages order: 0 river flood (dam), 1 city flooding (levee), 2 sewer backflow (water gate), 3 landslide (retaining wall),
	 *  4 bridge damage (bridge seismic), 5 building damage (building seismic). */
	static constexpr int32 NumDamageTypes = 6;
	int32 DefendedCount[NumDamageTypes] = { 0, 0, 0, 0, 0, 0 };
	/** Player number (1..4) of the one whose facility did it last; 0 = unknown. */
	int32 DefenderPlayer[NumDamageTypes] = { 0, 0, 0, 0, 0, 0 };
	int32 TotalEvents = 0;

	void Clear();
	int32 TotalDefended() const { int32 N = 0; for (int32 C : DefendedCount) N += C; return N; }

	// FTickableGameObject
	virtual void Tick(float DeltaTime) override;
	virtual TStatId GetStatId() const override { RETURN_QUICK_DECLARE_CYCLE_STAT(UDoborokuTownLog, STATGROUP_Tickables); }
	virtual ETickableTickType GetTickableTickType() const override { return IsTemplate() ? ETickableTickType::Never : ETickableTickType::Always; }
	virtual bool IsTickableWhenPaused() const override { return true; }
	virtual UWorld* GetTickableGameObjectWorld() const override;

private:
	TWeakObjectPtr<const UObject> WatchedGameState;
	int32 LastEventCount = 0;
	/** A facility was seen built: when none is built any more, a new game has started and the history is dropped. */
	bool bSawBuilt = false;
};

UCLASS()
class DOBOROKU_DEV_API ADoborokuTownFinale : public AActor
{
	GENERATED_BODY()
public:
	ADoborokuTownFinale();
	virtual void Tick(float DeltaSeconds) override;

	/** Reads the rules and starts the first beat. */
	void Begin();
	bool IsFinished() const { return bFinished; }

	/** Seconds the camera takes to move to the next place. */
	UPROPERTY(EditAnywhere, Category = "Finale") float CameraMoveTime = 0.9f;
	UPROPERTY(EditAnywhere, Category = "Finale") float IntroTime = 3.6f;
	/** A facility beat: camera move + the facility rising + a rest. */
	UPROPERTY(EditAnywhere, Category = "Finale") float RevealTime = 1.5f;
	/** The build sound plays this long after the camera has arrived (the facility is then nearly up). */
	UPROPERTY(EditAnywhere, Category = "Finale") float BuildSEDelay = 0.9f;
	UPROPERTY(EditAnywhere, Category = "Finale") float FacilityHoldTime = 1.6f;
	UPROPERTY(EditAnywhere, Category = "Finale") float DefendHoldTime = 2.6f;
	UPROPERTY(EditAnywhere, Category = "Finale") float OutroTime = 3.8f;
	/** At most this many "disaster stopped" beats are played (the biggest counts first). */
	UPROPERTY(EditAnywhere, Category = "Finale") int32 MaxDefendBeats = 3;

protected:
	virtual void EndPlay(const EEndPlayReason::Type Reason) override;

private:
	enum class EBeatKind : uint8 { Intro, Facility, Defend, NoDefense, Outro };
	enum class EFace : uint8 { Normal, Smile, Surprised, Worried };

	struct FBeat
	{
		EBeatKind Kind = EBeatKind::Intro;
		int32 Facility = -1;     // index into the facility table (-1: the whole town)
		FString Text;
		EFace Face = EFace::Smile;
		FVector CamLoc = FVector::ZeroVector;
		FRotator CamRot = FRotator::ZeroRotator;
		float MoveTime = 0.f;    // camera travel, at the start of the beat
		float RevealTime = 0.f;  // the facility rises over this long after the camera has arrived
		float Duration = 0.f;
	};

	void BuildBeats();
	void StartBeat(int32 Index);
	void Finish();
	void ShowText(const FString& Text, EFace Face);
	void HideText();
	/** The board's turn HUD (dice / "1Pのばん" / camera button) is hidden while the finale plays. */
	void HideBoardHud();
	/** "A: つぎへ  X: スキップ" in the top right corner. */
	void ShowHint();
	void HideHint();
	bool NextPressed() const;
	bool SkipAllPressed() const;
	FString PlayerLabel(int32 PlayerNumber) const;
	bool FacilityCamera(int32 Facility, FVector& OutLoc, FRotator& OutRot) const;

	TArray<FBeat> Beats;
	int32 BeatIndex = -1;
	float BeatTime = 0.f;
	bool bFinished = false;
	bool bBegun = false;
	bool bSkipWasDown = false;
	bool bSkipAllWasDown = false;
	float HudTimer = 0.f;
	bool bDefendSEPlayed = false;
	TSharedPtr<class SWidget> HintWidget;

	// camera travel
	FVector CamFromLoc = FVector::ZeroVector, CamToLoc = FVector::ZeroVector;
	FRotator CamFromRot = FRotator::ZeroRotator, CamToRot = FRotator::ZeroRotator;

	/** Per facility-table index; null where the site has no BuiltSwitch (the bridge, the buildings). */
	TArray<TWeakObjectPtr<ADoborokuBuiltSwitch>> Switches;
	TArray<TWeakObjectPtr<ADoborokuBuiltSwitch>> AllSwitches;

	UPROPERTY(Transient) TObjectPtr<ACameraActor> ViewCamera;
	UPROPERTY(Transient) TObjectPtr<AActor> PreviousViewTarget;
	UPROPERTY(Transient) TObjectPtr<UUserWidget> Foreman;
};

UCLASS()
class DOBOROKU_DEV_API UDoborokuTownFinaleLibrary : public UBlueprintFunctionLibrary
{
	GENERATED_BODY()
public:
	/** For BP_DoborokuGameMode.WaitGameEndPresentation: true = keep waiting before the result level opens. While the turn
	 *  is still blocked (another show is playing) this just returns true; once it is free the finale plays, then false. */
	UFUNCTION(BlueprintCallable, Category = "Doboroku|Finale", meta = (WorldContext = "WorldContextObject"))
	static bool TownFinaleShouldHold(const UObject* WorldContextObject, bool bTurnBlocked);
};
