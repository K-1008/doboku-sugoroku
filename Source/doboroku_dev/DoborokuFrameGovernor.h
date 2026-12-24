// Keeps the frame rate smooth while playing (2026-12-23, performance work for laptops with integrated graphics).
//
// UDoborokuFrameGovernor (GameInstanceSubsystem, packaged / -game only, never in the editor):
//   - frame rate cap (t.MaxFPS): the player's choice (30 / 60 / none), at most 30 while another window is in front or
//     the pause menu is open. Off during auto play, measurements and the first-launch quality calibration.
//   - dynamic resolution (the engine's own, r.DynamicRes.*): only GPU time drives it, so a CPU-bound frame never
//     lowers the picture. Each graphics tier has its own range (SetTierRange).
//   - split screen: fewer far-away details while two or more views are drawn, restored with one view.
// Everything is a console variable set at "game override" priority and taken back with Unset, so the graphics tier's
// own values come back by themselves.
#pragma once

#include "CoreMinimal.h"
#include "Containers/Ticker.h"
#include "HAL/IConsoleManager.h"
#include "Subsystems/GameInstanceSubsystem.h"
#include "DoborokuFrameGovernor.generated.h"

UCLASS()
class DOBOROKU_DEV_API UDoborokuFrameGovernor : public UGameInstanceSubsystem
{
	GENERATED_BODY()
public:
	virtual void Initialize(FSubsystemCollectionBase& Collection) override;
	virtual void Deinitialize() override;
	static UDoborokuFrameGovernor* Get(const UObject* WorldContextObject);
	/** The one of the running game, null in the editor. */
	static UDoborokuFrameGovernor* GetActive();

	/** Frames per second the player allows (0 = no cap). Applied at once. */
	void SetUserCap(int32 Fps);
	int32 GetUserCap() const { return UserCap; }
	/** While on: no cap, no vertical sync, fixed resolution (the quality calibration measures the real speed). */
	void SetMeasuring(bool bOn);
	/** Graphics tier in force (decides what split screen leaves out). */
	void SetTier(int32 InTier);
	/** Resolution range of the current graphics tier in percent (Min == Max: fixed). */
	void SetTierRange(float MinPercent, float MaxPercent);
	/** Foliage of the current graphics tier: amount (0..1) of the scattered trees, and whether they sway in the wind.
	 *  Applied to the level on screen at once and to every level opened later. */
	void SetFoliage(float Amount, bool bWind, bool bSimpleTrees);
	/** Light tiers: rows of shadowless lamps standing close together (13 per sewer section, each lighting the whole
	 *  screen) are drawn as one lamp per three with the summed brightness. */
	void SetMergeLamps(bool bMerge);
	/** The cap in force now (0 = none). */
	float GetCurrentCap() const { return AppliedCap; }
	/** More than one player view is on screen. */
	static bool IsSplitScreen(const UWorld* World);

private:
	bool Tick(float DeltaTime);
	void Update();
	void UpdateSplit(bool bSplit);
	void ApplyFoliage(UWorld* World);
	void ApplyLamps(UWorld* World);
	void OnMapLoaded(UWorld* World);
	void UpdateResolution(float DeltaTime);
	void SetScale(float Percent, const TCHAR* Why, float Frame);
	void ResetResolutionWindow(int32 Hold);
	float WantedCap() const;
	/** Another window is in front, or the menu is open. */
	bool IsQuiet() const;

	FTSTicker::FDelegateHandle TickHandle;
	int32 UserCap = 60;
	int32 Tier = 3;
	float AppliedCap = -1.f;
	float AppliedBudget = 0.f;
	float MinPercent = 100.f, MaxPercent = 100.f;
	FDelegateHandle MapHandle;
	float FoliageAmount = 1.f;
	bool bFoliageWind = true;
	bool bSimpleTrees = false;
	bool bMergeLamps = false;
	struct FLampState { TWeakObjectPtr<class UPointLightComponent> Lamp; float Intensity = 0.f; };
	TArray<FLampState> MergedLamps;   // what to put back
	TArray<TWeakObjectPtr<class UHierarchicalInstancedStaticMeshComponent>> SwappedTrees;
	UPROPERTY(Transient) TObjectPtr<class UStaticMesh> HeavyTree;
	UPROPERTY(Transient) TArray<TObjectPtr<class UMaterialInterface>> HeavyTreeMaterials;
	// own dynamic resolution, for RHIs without the engine's (D3D11 - which is what Intel iGPUs fall back to)
	float ScalePercent = 0.f;    // 0 = the tier's own value
	/** The board is a partitioned world: its trees arrive a little after the map itself. */
	void OnLevelAdded(ULevel* Level, UWorld* World);
	FDelegateHandle LevelHandle;
	bool bFoliageDirty = false;
	double GpuSum = 0.0, GpuTime = 0.0, GameSum = 0.0, LastFrame = 0.0, LastTry = -100.0, NoDropUntil = 0.0;
	float FrameBeforeDrop = 0.f;
	int32 UselessDrops = 0;
	int32 GpuFrames = 0, SlowWindows = 0, GoodWindows = 0, HoldWindows = 0;   // windows are half a second long
	static constexpr int32 FirstTryWait = 16;    // 8 seconds
	static constexpr int32 MaxTryWait = 240;     // 2 minutes
	int32 TryWait = FirstTryWait;
	bool bAutomated = false;     // auto play / bench: never capped
	bool bPerfBench = false;     // -DoborokuPerf without -DoborokuPerfLive: resolution fixed too
	bool bMeasuring = false;
	bool bDynamicOn = false;
	bool bSplitApplied = false;
	float CheckTime = 0.f;
	static constexpr float ResolutionStep = 6.f;
	static constexpr float QuietCap = 30.f;   // another window in front / menu open
};