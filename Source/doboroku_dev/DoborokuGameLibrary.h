// Small gameplay helpers that Blueprint cannot do on its own.
#pragma once

#include "CoreMinimal.h"
#include "Kismet/BlueprintFunctionLibrary.h"
#include "DoborokuGameLibrary.generated.h"

class USkeletalMeshComponent;
class UAnimSequenceBase;
class UAnimInstance;
class UWidget;

UCLASS()
class UDoborokuGameLibrary : public UBlueprintFunctionLibrary
{
	GENERATED_BODY()
public:
	/** Removes every local player except the first one. The minigames add local players for their split screen and
	 *  never remove them, so without this the board came back split in two after a minigame (2026-09-22). */
	UFUNCTION(BlueprintCallable, Category = "Doboroku", meta = (WorldContext = "WorldContextObject"))
	static int32 RemoveExtraLocalPlayers(const UObject* WorldContextObject);

	/** Called by GameState.TriggerDisaster when no candidate could be chosen (all already damaged): the rules add no
	 *  damage (spec 10.1), but the map presenters still show the rain / quake so the 災害マス does not look broken. */
	UFUNCTION(BlueprintCallable, Category = "Doboroku", meta = (WorldContext = "WorldContextObject"))
	static void ReportDisasterWithoutDamage(const UObject* WorldContextObject);

	/** Plays Anim on Mesh through a Slot-only anim blueprint (AnimClass, e.g. ABP_ResultBlend), cross-fading from whatever
	 *  was playing over BlendIn seconds. Idle / clapping loops (asset name contains "Idle" or "Clap") loop; one-shot
	 *  motions (victory jump, falling down) play once and hold their last pose instead of snapping back to the start —
	 *  PlayAnimation (single node) did both of those abruptly on the result screen (2026-09-22). */
	UFUNCTION(BlueprintCallable, Category = "Doboroku")
	static void PlayResultAnimation(USkeletalMeshComponent* Mesh, UAnimSequenceBase* Anim, TSubclassOf<UAnimInstance> AnimClass, float BlendIn = 0.5f);

	/** Sets the text of a TextBlock or a RichTextBlock (message widgets were converted to RichTextBlock so they can show
	 *  <ruby text="よみ">漢字</> furigana, 2026-09-24). Returns false if Widget is neither. */
	UFUNCTION(BlueprintCallable, Category = "Doboroku")
	static bool SetWidgetText(UWidget* Widget, const FText& Text);

	/** Short furigana notation "{漢字|よみ}" -> RichText ruby markup (bMarkup) or the plain base text. */
	UFUNCTION(BlueprintPure, Category = "Doboroku")
	static FString ExpandRuby(const FString& In, bool bMarkup);

	/** Player.Coins, or 0 when Player is null. Blueprint AND/OR don't short-circuit, so a pure "Get Coins" on an unset
	 *  choice player logs "Accessed None" (GetDamageRepairOptionInfo etc. read PreventionChoicePlayer.Coins). */
	UFUNCTION(BlueprintPure, Category = "Doboroku")
	static int32 GetPlayerCoinsSafe(const UObject* Player);

	/** CPU action result: rewrites its fixed hiragana phrases in kanji and adds "{漢字|よみ}" to known
	 *  facility / damage names. Feed the result to SetWidgetText (a RichTextBlock shows the ruby). */
	UFUNCTION(BlueprintPure, Category = "Doboroku")
	static FString AddAutoRuby(const FString& In);

	/** Where idle pieces should turn their face to. Normally the current view camera; during the 1P walk POV
	 *  (view target = a piece) it is the board camera instead, so the other pieces keep the pose the overview
	 *  shows (you see their backs when they stand ahead of you) instead of all turning to stare at the POV. */
	UFUNCTION(BlueprintPure, Category = "Doboroku", meta = (WorldContext = "WorldContextObject"))
	static FVector GetPieceFacingTarget(const UObject* WorldContextObject);

	/** First-person walk camera switch of one player (1..4), default OFF (DoborokuFirstPersonSettings). */
	UFUNCTION(BlueprintPure, Category = "Doboroku", meta = (WorldContext = "WorldContextObject"))
	static bool IsFirstPersonEnabled(const UObject* WorldContextObject, int32 PlayerNumber);

	UFUNCTION(BlueprintCallable, Category = "Doboroku", meta = (WorldContext = "WorldContextObject"))
	static void SetFirstPersonEnabled(const UObject* WorldContextObject, int32 PlayerNumber, bool bEnabled);

	/** The minigame level a minigame cell opens: a new order for every game, all four before one comes again
	 *  (2026-12-24; from 2026-09-28 it was a fixed order). Each call advances BP_DoborokuGameInstance.MinigamePickCount,
	 *  which survives the level trips and is reset to 0 on a new game. */
	UFUNCTION(BlueprintCallable, Category = "Doboroku")
	static FName PickMinigameLevel();

	/** Bridge inspection (2026-12-23): which bridge picture (0..Count-1) comes next. Random order, every picture once before
	 *  one comes again, never the same twice in a row; a new game (bNewGame) never starts with the picture the last game
	 *  started with. The order is kept in this process, so it survives reopening the level. */
	UFUNCTION(BlueprintCallable, Category = "Doboroku")
	static int32 NextBridgeArt(int32 Count, bool bNewGame);

	/** CPU on a construction cell (game spec 2.3 + 2026-09-26 change to 7.1): picks at random among the builds of
	 *  unbuilt major constructions AND the grade-ups of built, not yet upgraded ones that it can pay for, runs it through
	 *  the rules (BuildMajorConstruction / UpgradeMajorConstruction) and records the CPU action result (kind 1 build,
	 *  2 grade-up, 6 nothing). GameState = BP_DoborokuGameState, Player = BP_DoborokuPlayerState. */
	UFUNCTION(BlueprintCallable, Category = "Doboroku")
	static void CPUConstructionTurn(UObject* GameState, UObject* Player);

	/** CPU on a disaster-prevention cell, imitation-learning part (2026-09-27): asks the trained prevention policy
	 *  (build x4 / repair x6 / inspect / do nothing), runs the choice through the rules (BuildDisasterPrevention /
	 *  RepairDamage / InspectDisasterPrevention) and records the CPU action result (kind 3 / 4 / 5 / 6). Returns false
	 *  when there is no usable model or the rules refused the choice: HandleDisasterPreventionCell then runs its old CPU
	 *  logic. */
	UFUNCTION(BlueprintCallable, Category = "Doboroku")
	static bool CPUPreventionTurn(UObject* GameState, UObject* Player);

	/** Number of human players of the board game that opened this minigame (GameInstance.SavedPlayers, IsCPUPlayer false;
	 *  the humans are seats 1..N, so minigame players 0..N-1). Fallback when the minigame was opened on its own. */
	UFUNCTION(BlueprintPure, Category = "Doboroku", meta = (WorldContext = "WorldContextObject"))
	static int32 GetBoardHumanPlayerCount(const UObject* WorldContextObject, int32 Fallback = 1);

	/** The round to SHOW (HUD, music). GameState.CurrentRound goes up as soon as the last player of a round has rolled,
	 *  while their piece is still walking; until the "turn start" cut-in of the new round plays, this is the old round. */
	UFUNCTION(BlueprintPure, Category = "Doboroku", meta = (WorldContext = "WorldContextObject"))
	static int32 GetShownRound(const UObject* WorldContextObject);

	/** Called every frame by the dice panel: asks for the cut-in again if a minigame trip destroyed the waiting one. */
	static void WatchTurnCutin(UWorld* World);

	/** Damage (DamageStates index 0..5) that currently forbids building / grading up this facility, or -1 (2026-09-27
	 *  user rule: while a damage is active, the facility that protects against it can't be built or graded up until
	 *  it is repaired). Majors 0..4 = Road/Levee/Bridge/Sewage/Dam, preventions 0..3 = BridgeRetrofit/BuildingRetrofit/
	 *  FloodGate/RetainingWall; pairs follow the spec 10.2/10.3 tables (Dam-flood, Levee-urban flooding, Bridge and
	 *  bridge retrofit-bridge damage, building retrofit-building damage, flood gate-sewage backflow, wall-landslide). */
	UFUNCTION(BlueprintPure, Category = "Doboroku", meta = (DefaultToSelf = "GameState"))
	static int32 GetBlockingDamageIndex(const UObject* GameState, bool bPrevention, int32 Index);

	UFUNCTION(BlueprintPure, Category = "Doboroku", meta = (DefaultToSelf = "GameState"))
	static bool IsBlockedByDamage(const UObject* GameState, bool bPrevention, int32 Index);

	/** Heavy-equipment race draft order (race spec 3.1-3/4, 2026-09-28): round 1 keeps the random PickOrder, from
	 *  round 2 on the players pick from the bottom of the previous round up (last -> 3rd -> 2nd -> 1st). Called by
	 *  BP_GS_Race.StartDraft right after its shuffle; reads Round and the previous round's FinishOrder (StartRound now
	 *  clears FinishOrder after StartDraft) and rewrites PickOrder. Returns false when it left the order random. */
	UFUNCTION(BlueprintCallable, Category = "Doboroku", meta = (DefaultToSelf = "RaceGameState"))
	static bool OrderRaceDraftByLastRound(UObject* RaceGameState);

	/** Final rank with ties (game spec 11.3, 2026-12-23): 1 + number of players whose GetPlayerFinalSortKey (points, then
	 *  goal order / progress, then coins) is higher, so equal players share a rank and the next one is skipped (1,1,3,4).
	 *  GameState.GetPlayerFinalRank stays unique 1..4: it is the place on the result screen, this is the rank shown. */
	UFUNCTION(BlueprintPure, Category = "Doboroku", meta = (DefaultToSelf = "GameState"))
	static int32 GetSharedFinalRank(UObject* GameState, UObject* Player);

	/** Result map: a player who shares a higher rank stands on a podium of that rank's height and colour. Does nothing
	 *  when Rank is the place's own rank. Characters are BP_ResultCharacter (int SlotIndex 1..4). */
	UFUNCTION(BlueprintCallable, Category = "Doboroku")
	static void MatchResultPodium(AActor* Character, int32 Rank);
};
