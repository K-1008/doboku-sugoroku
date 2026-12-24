// Swaps level actors when a major construction is built (e.g. the dirt road becomes a paved road, the levee /
// dam / sewage plant appears), and plays a short construction show for it.
// Like ADoborokuBridge this only presents rule data: GameState.MajorConstructionStates[MajorIndex].IsBuilt.
// Show: the camera moves to the site, the ShowWhenBuilt actors appear one after another rising out of the ground
// (HideWhenBuilt[i] disappears together with ShowWhenBuilt[i] when both lists have the same length), then a
// completion message with the points. Turn input is held with GameState.bConstructionEventBlocking meanwhile.
#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "DoborokuBuiltSwitch.generated.h"

class UNiagaraComponent;
class UNiagaraSystem;

class UUserWidget;
class ACameraActor;
class AStaticMeshActor;
class UStaticMesh;
class UMaterialInterface;
class UWidgetComponent;
class UMaterialInstanceDynamic;
class UMeshComponent;

UCLASS()
class DOBOROKU_DEV_API ADoborokuBuiltSwitch : public AActor
{
	GENERATED_BODY()

public:
	ADoborokuBuiltSwitch();
	virtual void Tick(float DeltaSeconds) override;
	virtual void OnConstruction(const FTransform& Transform) override;

	/** Index into GameState.<StateArray> (MajorConstructionStates: 0 paving, 1 levee, 2 bridge, 3 sewage plant, 4 dam;
	 *  DisasterPreventionStates: 0 bridge seismic, 1 building seismic, 2 water gate, 3 retaining wall). */
	UPROPERTY(EditAnywhere, Category = "BuiltSwitch") int32 MajorIndex = 0;
	/** Which GameState array holds the IsBuilt flag: MajorConstructionStates or DisasterPreventionStates. */
	UPROPERTY(EditAnywhere, Category = "BuiltSwitch") FName StateArray = TEXT("MajorConstructionStates");
	/** Shown only once the construction is built (hidden in the editor so the map shows the "before" state).
	 *  During the show they appear in this order. */
	UPROPERTY(EditAnywhere, Category = "BuiltSwitch") TArray<TObjectPtr<AActor>> ShowWhenBuilt;
	/** Hidden once the construction is built. */
	UPROPERTY(EditAnywhere, Category = "BuiltSwitch") TArray<TObjectPtr<AActor>> HideWhenBuilt;
	/** Set level (pitch/roll 0) when built, e.g. the car that was rattling on the dirt road. */
	UPROPERTY(EditAnywhere, Category = "BuiltSwitch") TArray<TObjectPtr<AActor>> LevelWhenBuilt;
	/** Without a show: wait until GameState.IsTurnInputBlocked() is false before switching. */
	UPROPERTY(EditAnywhere, Category = "BuiltSwitch") bool bWaitForTurnUnblocked = true;

	UPROPERTY(EditAnywhere, Category = "BuiltSwitch|Show") bool bPlayShow = true;
	UPROPERTY(EditAnywhere, Category = "BuiltSwitch|Show") TSubclassOf<UUserWidget> MessageWidgetClass;
	UPROPERTY(EditAnywhere, Category = "BuiltSwitch|Show") FString StartMessage;
	UPROPERTY(EditAnywhere, Category = "BuiltSwitch|Show") FString DoneMessage;
	UPROPERTY(EditAnywhere, Category = "BuiltSwitch|Show") FString PointsMessage;
	/** Camera during the show, relative to this actor's location (world axes). */
	UPROPERTY(EditAnywhere, Category = "BuiltSwitch|Show") FVector CameraOffset = FVector(0.f, -15000.f, 13000.f);
	UPROPERTY(EditAnywhere, Category = "BuiltSwitch|Show") FRotator CameraRotation = FRotator(-40.f, 90.f, 0.f);
	UPROPERTY(EditAnywhere, Category = "BuiltSwitch|Show") float CameraBlendTime = 1.2f;
	/** Seconds over which the ShowWhenBuilt actors start appearing (first at 0, last at RevealSpan). */
	UPROPERTY(EditAnywhere, Category = "BuiltSwitch|Show") float RevealSpan = 2.0f;
	/** How far below its place each actor starts, and how long it takes to rise. */
	UPROPERTY(EditAnywhere, Category = "BuiltSwitch|Show") float RiseDepth = 1500.f;
	UPROPERTY(EditAnywhere, Category = "BuiltSwitch|Show") float RiseTime = 1.2f;
	UPROPERTY(EditAnywhere, Category = "BuiltSwitch|Show") float MessageTime = 3.5f;
	/** The build sound starts this many seconds before the completion message (2026-09-29: it felt late). */
	UPROPERTY(EditAnywhere, Category = "BuiltSwitch|Show") float BuildSELead = 0.5f;

	/** Road roller (paving show): when RollerMesh is set, the first RollerPathCount ShowWhenBuilt actors are long tiles
	 *  (length along local Y, 1500 per unit of scale Y) laid end to end; the roller drives along them and each tile
	 *  grows out behind it instead of rising. Other ShowWhenBuilt / HideWhenBuilt actors switch when the roller passes
	 *  the point of the path nearest to them (litter, potholes, ... disappear as it rolls over them). */
	UPROPERTY(EditAnywhere, Category = "BuiltSwitch|Roller") TObjectPtr<UStaticMesh> RollerMesh;
	UPROPERTY(EditAnywhere, Category = "BuiltSwitch|Roller") int32 RollerPathCount = 0;
	UPROPERTY(EditAnywhere, Category = "BuiltSwitch|Roller") float RollerSpeed = 4500.f;
	UPROPERTY(EditAnywhere, Category = "BuiltSwitch|Roller") float RollerYawOffset = 0.f;
	UPROPERTY(EditAnywhere, Category = "BuiltSwitch|Roller") FVector RollerScale = FVector(1.f);
	UPROPERTY(EditAnywhere, Category = "BuiltSwitch|Roller") float RollerZOffset = 0.f;
	/** The show camera follows the roller from this offset (world axes). */
	UPROPERTY(EditAnywhere, Category = "BuiltSwitch|Roller") FVector RollerCameraOffset = FVector(0.f, -7000.f, 5500.f);
	UPROPERTY(EditAnywhere, Category = "BuiltSwitch|Roller") FRotator RollerCameraRotation = FRotator(-35.f, 90.f, 0.f);

	/** Hidden while the show runs and restored when it ends: the player pieces (which always stand on a cell, so the
	 *  roller would drive through them) and any level actors listed here (parked cars on the route, ...). */
	/** Dust kicked up under the drum while the roller paves (Downwash_Dust_FX). Attached to the roller, so it
	 *  follows it along the path; stopped with the show. */
	UPROPERTY(EditAnywhere, Category = "BuiltSwitch|Roller") TObjectPtr<UNiagaraSystem> RollerDust;
	UPROPERTY(EditAnywhere, Category = "BuiltSwitch|Roller") FVector RollerDustOffset = FVector(700.f, 0.f, 60.f);   // world units, in the roller's own frame
	UPROPERTY(EditAnywhere, Category = "BuiltSwitch|Roller") float RollerDustScale = 1.f;

	UPROPERTY(EditAnywhere, Category = "BuiltSwitch|Roller") bool bHidePiecesDuringShow = false;
	UPROPERTY(EditAnywhere, Category = "BuiltSwitch|Roller") TArray<TObjectPtr<AActor>> HideDuringShow;

	/** Shown after the construction has appeared, growing along their local +X from the -X end (e.g. the water the dam
	 *  lets out down its spillways), with AfterMessage. Stay visible while built. */
	UPROPERTY(EditAnywhere, Category = "BuiltSwitch|After") TArray<TObjectPtr<AActor>> ShowAfterBuilt;
	UPROPERTY(EditAnywhere, Category = "BuiltSwitch|After") FString AfterMessage;
	UPROPERTY(EditAnywhere, Category = "BuiltSwitch|After") FString AfterSubMessage;
	UPROPERTY(EditAnywhere, Category = "BuiltSwitch|After") float AfterGrowTime = 1.6f;
	UPROPERTY(EditAnywhere, Category = "BuiltSwitch|After") float AfterStagger = 0.45f;
	UPROPERTY(EditAnywhere, Category = "BuiltSwitch|After") float AfterMessageTime = 4.0f;

	/** グレードアップ show (建設・グレードアップUI手順書 §17-19): plays when MajorConstructionStates[MajorIndex].IsUpgraded turns
	 *  true. No model swap: the camera moves in, the facility does a short move of its own (the roller drives the road
	 *  again / UpgradeTargets shake and settle / the ShowAfterBuilt water runs again), everything glows yellow-white,
	 *  the up-arrow icon and 「グレードアップ完了！」 appear, and a small shield icon stays above the facility. */
	UPROPERTY(EditAnywhere, Category = "BuiltSwitch|Upgrade") bool bUpgradeShow = false;
	/** Glowing / shaking actors (empty = ShowWhenBuilt). */
	UPROPERTY(EditAnywhere, Category = "BuiltSwitch|Upgrade") TArray<TObjectPtr<AActor>> UpgradeTargets;
	UPROPERTY(EditAnywhere, Category = "BuiltSwitch|Upgrade") bool bUpgradeRoller = false;
	UPROPERTY(EditAnywhere, Category = "BuiltSwitch|Upgrade") bool bUpgradeShake = false;
	UPROPERTY(EditAnywhere, Category = "BuiltSwitch|Upgrade") bool bUpgradeRegrowAfter = false;
	UPROPERTY(EditAnywhere, Category = "BuiltSwitch|Upgrade") TObjectPtr<UMaterialInterface> UpgradeGlowMaterial;
	UPROPERTY(EditAnywhere, Category = "BuiltSwitch|Upgrade") FString UpgradeStartMessage;
	UPROPERTY(EditAnywhere, Category = "BuiltSwitch|Upgrade") FString UpgradeDoneMessage;
	UPROPERTY(EditAnywhere, Category = "BuiltSwitch|Upgrade") FString UpgradePointsMessage;
	/** Where the shield icon floats, relative to this actor (world axes). */
	UPROPERTY(EditAnywhere, Category = "BuiltSwitch|Upgrade") FVector UpgradeIconOffset = FVector(0.f, 0.f, 3000.f);
	UPROPERTY(VisibleAnywhere, Category = "BuiltSwitch|Upgrade") TObjectPtr<UWidgetComponent> UpgradeIcon;
	UPROPERTY(VisibleInstanceOnly, BlueprintReadOnly, Category = "BuiltSwitch") bool bShownUpgraded = false;

	/** What the site currently looks like (lags the rules until the show has played). */
	UPROPERTY(VisibleInstanceOnly, BlueprintReadOnly, Category = "BuiltSwitch") bool bShownBuilt = false;

	// ---- Town finale (DoborokuTownFinale, 2026-09-29): after everybody has reached the goal the town is shown "before" and
	// each facility then rises again, one at a time. While held, this actor no longer follows the rules on its own.
	void FinaleHold(bool bOn) { bFinaleHold = bOn; }
	/** The "before" look (nothing built), at once. */
	void FinaleShowBefore();
	/** Alpha 0..1: the facility rises out of the ground piece by piece (the dam's water then runs). 1 = the built look. */
	void FinaleReveal(float Alpha);
	/** Camera for this site (the same one the build show uses). */
	void GetFinaleCamera(FVector& OutLoc, FRotator& OutRot) const { OutLoc = GetActorLocation() + CameraOffset; OutRot = CameraRotation; }

protected:
	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type Reason) override;

private:
	void Apply(bool bBuilt);
	void SetBlocking(bool bOn) const;
	bool IsOtherwiseBlocked() const;
	void StartShow();
	void TickShow(float Dt);
	void EndShow();
	void ShowMessage(const FString& Main, const FString& Sub);
	void HideMessage();

	bool bHaveApplied = false;
	bool bFinaleHold = false;
	int32 FinaleState = 0;   // 0 untouched, 1 rising, 2 fully built
	bool bQueued = false;
	bool bRunning = false;
	int32 Phase = 0;
	float PhaseTime = 0.f;
	bool bJustEntered = false;
	bool bBuildSEPlayed = false;
	int32 UpgradeRollerSE = 0;   // grade-up roller sound: 0 not yet, 1 playing, 2 stopped
	TArray<FVector> RestLocations;
	TArray<FVector> RestScales;
	TArray<bool> Revealed;
	TArray<FVector> AfterRestLocations;
	TArray<FVector> AfterRestScales;

	// roller path (built when the show starts)
	// Gap before a tile (from the previous tile's end to Start) is driven as a cubic Bezier GapFrom-GapC1-GapC2-Start,
	// so the roller curves between pieces (a U-turn at a dead end, a turn into a side road) instead of jumping.
	// bBackGap: the path doubles straight back over the previous piece before this one (a dead-end branch);
	// the roller reverses along that gap facing RevDir, then swings round to Dir over the first TurnLen of the tile
	struct FRollerTile { int32 Index = 0; FVector Start, Dir; float Length = 0.f, S0 = 0.f; FVector GapFrom, GapC1, GapC2; float GapLen = 0.f;
		bool bBackGap = false; FVector RevDir = FVector::ZeroVector;
		// small gap / overlap with the previous piece: the roller joins this piece Enter along it (never backwards)
		// and the sideways offset EnterOffset fades out, instead of a straight hop back to Start (2026-09-26)
		float Enter = 0.f, Span = 0.f; FVector EnterOffset = FVector::ZeroVector; };
	TArray<FRollerTile> RollerTiles;
	TArray<float> ShowParam;     // path distance at which each non-path ShowWhenBuilt actor switches
	TArray<float> HideParam;     // same for each HideWhenBuilt actor (-1 = paired with a path tile)
	float RollerTotal = 0.f;
	float RollerPuffClock = 0.f;
	void BuildRollerPath();
	void StartUpgrade();
	void TickUpgrade(float Dt);
	void EndUpgrade();
	void SetGlow(float Alpha);
	TArray<AActor*> GetUpgradeTargets() const;
	bool bUpgradeInit = false;
	bool bUpgradeQueued = false;
	bool bUpgradeRunning = false;
	TMap<TObjectPtr<AActor>, FVector> ShakeRest;
	// glow on Nanite meshes (overlay materials do not render there): temporary MIDs with a raised Brightness
	struct FGlowSlot { TWeakObjectPtr<UMeshComponent> Comp; int32 Slot = 0; TObjectPtr<UMaterialInterface> Original; TObjectPtr<UMaterialInstanceDynamic> MID; float BaseBrightness = 0.f; };
	TArray<FGlowSlot> GlowSlots;
	UPROPERTY(Transient) TArray<TObjectPtr<UMaterialInstanceDynamic>> GlowMIDs;
	void BeginGlow();
	void EndGlow();
	UPROPERTY(Transient) TObjectPtr<UMaterialInstanceDynamic> GlowMID;
	FVector RollerPoint(float D, FVector& OutDir) const;
	FVector RollerPointRaw(float D) const;
	bool TickRoller(float Dt, bool bEnter);
	void HammerWhile(float Dt, float Length);
	void GrowAfter(int32 I, float Alpha);
	UPROPERTY(Transient) TObjectPtr<AStaticMeshActor> Roller;
	UPROPERTY(Transient) TObjectPtr<UNiagaraComponent> RollerDustComp;
	void SpawnRollerDust();
	void DestroyRoller();
	UPROPERTY(Transient) TArray<TObjectPtr<AActor>> HiddenForShow;
	void HideForShow();
	void RestoreAfterShow();

	UPROPERTY(Transient) TObjectPtr<UUserWidget> MessageWidget;
	UPROPERTY(Transient) TObjectPtr<ACameraActor> ViewCamera;
	UPROPERTY(Transient) TObjectPtr<AActor> PreviousViewTarget;
};
