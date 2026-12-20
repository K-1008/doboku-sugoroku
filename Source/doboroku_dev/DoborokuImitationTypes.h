// Imitation-learning CPU (2026-09-27, Docs/模倣学習CPU_実装手順.md): the shared description of ONE decision.
//
// First target = the construction cell menu (spec 7.1 + 2026-09-26 change): 11 exclusive actions
//   0..4  build major construction i      (MajorConstructionStates order: RoadPaving, Levee, Bridge, SewageTreatmentPlant, Dam)
//   5..9  grade up major construction i-5
//   10    do nothing
// The same code turns the live game state into the observation for (a) the human demonstration log, (b) the
// recording used for training and (c) CPU inference, so the three can never drift apart.
//
// Legality comes from the RULE data (DT_MajorConstructions / DT_GradeUps costs, MajorConstructionStates, the
// player's Coins), never from the UI. Execution goes through the game's own BuildMajorConstruction /
// UpgradeMajorConstruction, so the rules still refuse anything illegal.
#pragma once

#include "CoreMinimal.h"

namespace DoborokuImitation
{
	/** Bump when the log line format changes (old logs are then kept out of training by the tools). */
	constexpr int32 LogSchemaVersion = 1;
	/** Bump when the observation features or their order / scaling change (changes the network input). */
	constexpr int32 ConstructionObsVersion = 1;

	constexpr int32 FacilityNum = 5;
	constexpr int32 ConstructionActionNum = 11;
	constexpr int32 ActionDoNothing = 10;

	/** Rule row names, index = MajorConstructionStates index. */
	extern const TCHAR* const FacilityRows[FacilityNum];

	/** "build_RoadPaving", "upgrade_Dam", "do_nothing". */
	FString ConstructionActionName(int32 Action);
	int32 ConstructionActionFromName(const FString& Name);

	/** One observed decision point (state just before the choice). */
	struct FConstructionSample
	{
		/** Named raw feature values, in the fixed order of ConstructionFeatureNames(). */
		TArray<float> Features;
		bool Legal[ConstructionActionNum] = {};
		int32 Seat = 0;
		int32 Coins = 0;
		int32 Round = 0;
		bool bExperienceMode = false;

		int32 LegalCount() const { int32 N = 0; for (bool B : Legal) N += B ? 1 : 0; return N; }
	};

	/** Feature names in vector order (ConstructionObsVersion). */
	const TArray<FString>& ConstructionFeatureNames();

	/** Raw feature -> network input (fixed per-feature scaling). Same length as the features. */
	void ConstructionFeaturesToVector(const TArray<float>& Features, TArray<float>& OutVector);

	/** Reads GameState (BP_DoborokuGameState) + Player (BP_DoborokuPlayerState). False when something is missing. */
	bool GatherConstructionSample(UObject* GameState, UObject* Player, FConstructionSample& Out);

	/** Rule-side cost of an action (build / grade-up), -1 if unknown, 0 for do-nothing. */
	int32 ConstructionActionCost(UObject* GameState, int32 Action);

	/** Runs the action through the game rules (BuildMajorConstruction / UpgradeMajorConstruction). Do-nothing returns
	 *  true without touching anything. Returns the rule's success. */
	bool ExecuteConstructionAction(UObject* GameState, UObject* Player, int32 Action);

	/** After a submit: did the game actually apply this action? (built / upgraded flag flipped, or do-nothing). */
	bool WasConstructionActionApplied(UObject* GameState, int32 Action, const FConstructionSample& Before);

	// ------------------------------------------------------------------ disaster-prevention cell (2026-09-27, recording only)
	// 12 exclusive actions, numbered exactly like SubmitPreventionChoice / the disaster menu rows:
	//   0..3  build prevention i   (DisasterPreventionStates order: BridgeSeismic, BuildingSeismic, FloodGate, RetainingWall)
	//   4..9  repair damage i-4    (DamageStates order: RiverFloodOverflow, UrbanFlooding, SewageBackflow, Landslide,
	//                               BridgeDamage, BuildingDamage)
	//   10    inspect
	//   11    do nothing           (always offered, like in the construction menu)
	// Legality comes from the GameState's own GetPreventionBuildOptionInfo / GetDamageRepairOptionInfo /
	// GetInspectOptionInfo (the same rule answers the menu uses).
	constexpr int32 PreventionObsVersion = 1;
	constexpr int32 PreventionNum = 4;
	constexpr int32 DamageNum = 6;
	constexpr int32 PreventionActionNum = 12;
	constexpr int32 PreventionActionInspect = 10;
	constexpr int32 PreventionActionDoNothing = 11;

	/** "build_BridgeSeismic", "repair_Landslide", "inspect", "do_nothing". */
	FString PreventionActionName(int32 Action);

	struct FPreventionSample
	{
		TArray<float> Features;
		bool Legal[PreventionActionNum] = {};
		int32 Seat = 0;
		int32 Coins = 0;
		int32 Round = 0;
		bool bExperienceMode = false;
		// snapshot for WasPreventionActionApplied
		bool PreventionBuilt[PreventionNum] = {};
		bool DamageActive[DamageNum] = {};
		int32 InspectionCount = 0;

		int32 LegalCount() const { int32 N = 0; for (bool B : Legal) N += B ? 1 : 0; return N; }
	};

	/** Shared board features (the construction ones without their legal_ flags) + legal_<prevention action>. */
	const TArray<FString>& PreventionFeatureNames();

	/** Call while GameState.PreventionChoicePlayer is the chooser (the option-info functions read it). */
	bool GatherPreventionSample(UObject* GameState, UObject* Player, FPreventionSample& Out);

	/** After SubmitPreventionChoice: built / repaired flag flipped, InspectionCount went up, or do-nothing. */
	bool WasPreventionActionApplied(UObject* GameState, int32 Action, const FPreventionSample& Before);

	int32 PreventionActionFromName(const FString& Name);

	/** Raw prevention features -> network input (the shared part scaled like the construction features). */
	void PreventionFeaturesToVector(const TArray<float>& Features, TArray<float>& OutVector);

	/** Data-table row of a build (DT_DisasterPreventions) or repair (DT_Damages) action, NAME_None otherwise. */
	FName PreventionDataRow(int32 Action);

	/** Runs the action through the game rules (BuildDisasterPrevention / RepairDamage / InspectDisasterPrevention).
	 *  Do-nothing returns true without touching anything. Returns the rule's success. */
	bool ExecutePreventionAction(UObject* GameState, UObject* Player, int32 Action);
}
