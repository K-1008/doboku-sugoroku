// Imitation learning, step 2: records the HUMAN decisions as demonstrations (2026-09-27).
//
// One JSON Lines file per match: Saved/ImitationLearning/Logs/<match_id>.jsonl
//   match_start  (written lazily with the first decision: mode, seats, rule / build version)
//   decision     (observation just before the choice, legal actions, chosen action, whether the rules applied it)
//   match_end    (final points / goal order / coins / rank per seat, written when the board world goes away after
//                 the game ended)
// The match lives on the GameInstance, so the minigame level trips keep the same match id; a new board
// (Doboroku_Main opened while BP_DoborokuGameInstance.bHasSavedGame is false) starts a new one.
//
// Only human players are recorded (IsCPUPlayer false) and only from the game's own confirm path
// (UDoborokuBuildMenu::Confirm -> SubmitConstructionChoice), so no intent is guessed afterwards.
// Recording can be switched off with the console variable doboroku.ImitationRecord 0.
#pragma once

#include "CoreMinimal.h"
#include "Subsystems/GameInstanceSubsystem.h"
#include "Containers/Ticker.h"
#include "DoborokuImitationTypes.h"
#include "DoborokuImitationRecorder.generated.h"

UCLASS()
class DOBOROKU_DEV_API UDoborokuImitationRecorder : public UGameInstanceSubsystem
{
	GENERATED_BODY()
public:
	virtual void Initialize(FSubsystemCollectionBase& Collection) override;
	virtual void Deinitialize() override;

	static UDoborokuImitationRecorder* Get(const UObject* WorldContextObject);

	/** Directory of the logs (Saved/ImitationLearning/Logs). */
	static FString LogDir();

	/** Called by the construction menu right after the game processed a HUMAN choice. */
	void RecordConstructionDecision(UObject* GameState, UObject* Player, const DoborokuImitation::FConstructionSample& Before, int32 Action, bool bApplied, const TCHAR* Source);

	/** Called by the disaster-prevention menu right after the game processed a HUMAN choice (decision_type "prevention",
	 *  its own decision_index sequence so the construction sequence the tools check stays gap-free). */
	void RecordPreventionDecision(UObject* GameState, UObject* Player, const DoborokuImitation::FPreventionSample& Before, int32 Action, bool bApplied, const TCHAR* Source);

	const FString& GetMatchId() const { return MatchId; }

private:
	void OnWorldActorsInitialized(const FActorsInitializedParams& Params);
	void OnWorldCleanup(UWorld* World, bool bSessionEnded, bool bCleanupResources);
	bool Tick(float DeltaTime);

	void StartNewMatch();
	void EnsureMatchStart(UObject* GameState);
	void AppendLine(const TSharedRef<class FJsonObject>& Obj);
	UObject* FindBoardGameState() const;

	FString MatchId;
	int32 DecisionIndex = 0;
	int32 PreventionDecisionIndex = 0;
	bool bStartWritten = false;
	bool bEndWritten = false;

	// turn counter: counts (round, turn index) changes of the live GameState
	TWeakObjectPtr<UObject> LastGS;
	int32 LastRound = -1;
	int32 LastTurnIndex = -1;
	int32 TurnNumber = 0;

	// final snapshot, refreshed every tick while the game-end presentation runs, written at board world cleanup
	TSharedPtr<class FJsonObject> PendingEnd;

	FDelegateHandle WorldInitHandle, WorldCleanupHandle;
	FTSTicker::FDelegateHandle TickHandle;
};
