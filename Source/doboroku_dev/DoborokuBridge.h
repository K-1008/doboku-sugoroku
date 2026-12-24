// The bridge over the river between cells 6 and 7 (土木すごろく 橋仕様書 v1.1).
// Its look (none / normal / reinforced (v2) / damaged) is derived every frame from the Blueprint GameState's
// rule data, so the game rules stay in Blueprint and this actor only presents them:
//   MajorConstructionStates[MajorIndex].IsBuilt, DisasterPreventionStates[PreventionIndex].IsBuilt,
//   DamageStates[DamageIndex].IsActive.
// State changes are shown as short camera + message sequences once nothing else is on screen, and turn
// input is held (GameState.bBridgeEventBlocking) until they finish.
#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "DoborokuGlowFx.h"
#include "DoborokuBridge.generated.h"

class UStaticMeshComponent;
class UBoxComponent;
class UUserWidget;
class ACameraActor;
class UAnimSequence;
class USkeletalMesh;
class UMaterialInterface;
class USkeletalMeshComponent;

USTRUCT(BlueprintType)
struct FDoborokuSwimSet
{
	GENERATED_BODY()
	UPROPERTY(EditAnywhere, BlueprintReadWrite) TObjectPtr<USkeletalMesh> Mesh;
	/** "Swimming To Edge": strokes first, then reaches the edge. Played by position, not by rate. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite) TObjectPtr<UAnimSequence> Anim;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) TObjectPtr<UMaterialInterface> Material;
};

UENUM(BlueprintType)
enum class EDoborokuBridgeState : uint8
{
	None,
	Normal,
	Reinforced,
	Damaged
};

UENUM()
enum class EBridgeSequence : uint8
{
	Idle,
	Explain,        // はしが ないから くるまが とおれない！
	Build,          // None -> Normal
	Reinforce,      // Normal -> Reinforced
	Damage,         // Normal -> Damaged (earthquake)
	Repair,         // Damaged -> Normal / Reinforced
	QuakeDefended,  // Reinforced bridge survives an earthquake
	Silent          // any other change: apply without a show
};

UCLASS()
class DOBOROKU_DEV_API ADoborokuBridge : public AActor
{
	GENERATED_BODY()

public:
	ADoborokuBridge();
	virtual void Tick(float DeltaSeconds) override;
	virtual void OnConstruction(const FTransform& Transform) override;

	UPROPERTY(VisibleAnywhere, Category = "Bridge") TObjectPtr<USceneComponent> Root;
	/** Holds the three meshes so the build/shake animations can move them together. */
	UPROPERTY(VisibleAnywhere, Category = "Bridge") TObjectPtr<USceneComponent> MeshPivot;
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Bridge") TObjectPtr<UStaticMeshComponent> NormalMesh;
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Bridge") TObjectPtr<UStaticMeshComponent> ReinforcedMesh;
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Bridge") TObjectPtr<UStaticMeshComponent> DamagedMesh;
	/** Extra level actors (steel side trusses) shown only while the bridge is seismically reinforced, so the reinforced
	 *  bridge reads differently from the plain one at a glance. Hidden in the editor. */
	UPROPERTY(EditAnywhere, Category = "Bridge") TArray<TObjectPtr<AActor>> ReinforceExtras;
	/** BridgeProblemTrigger: a piece inside this box (before the bridge exists) gets the one-time explanation. */
	UPROPERTY(VisibleAnywhere, Category = "Bridge") TObjectPtr<UBoxComponent> ProblemTrigger;

	/** The river crossing on the piece route. While the bridge is not standing (none / damaged) a piece walking through this box swims. */
	UPROPERTY(VisibleAnywhere, Category = "Bridge") TObjectPtr<UBoxComponent> SwimZone;
	/** Per player (index = PlayerNumber-1, the last entry is reused beyond that): the swimming worker with its own
	 *  skeleton and colour. While swimming the piece's walk mesh is swapped for it. */
	UPROPERTY(EditAnywhere, Category = "Bridge|Swim") TArray<FDoborokuSwimSet> SwimSets;
	/** Seconds of SwimAnim that loop while the piece is in the middle of the river. */
	UPROPERTY(EditAnywhere, Category = "Bridge|Swim") float SwimLoopStart = 0.4f;
	UPROPERTY(EditAnywhere, Category = "Bridge|Swim") float SwimLoopEnd = 2.6f;
	/** Seconds of SwimAnim played once when the piece nears the far bank (the climb out). */
	UPROPERTY(EditAnywhere, Category = "Bridge|Swim") float SwimExitStart = 2.6f;
	UPROPERTY(EditAnywhere, Category = "Bridge|Swim") float SwimExitEnd = 3.4f;
	/** World Z of the river surface, and where the swimmer's hips sit relative to it. */
	UPROPERTY(EditAnywhere, Category = "Bridge|Swim") float SwimWaterZ = -150.f;
	UPROPERTY(EditAnywhere, Category = "Bridge|Swim") float SwimHipsOffset = -10.f;
	/** A piece only swims where the ground under it is at least this far below the water surface, so it starts and
	 *  stops at the real water's edge instead of at the SwimZone box edge (which reaches onto both banks). */
	UPROPERTY(EditAnywhere, Category = "Bridge|Swim") float SwimMinDepth = 150.f;
	/** The climb-out pose reaches this far ahead of the piece (hands/head ~700). During the climb-out the swimmer is eased
	 *  back by this much so its hands meet the bank as the piece reaches the water's edge, instead of the head and arms
	 *  pushing into the bank slope. Reads as the swimmer slowing down to grab the edge. */
	UPROPERTY(EditAnywhere, Category = "Bridge|Swim") float SwimExitPullback = 650.f;
	/** The swim pose trails its legs behind the piece (how far depends on the swimmer model), so on entry the toes would
	 *  still be over the bank. On the first swim frame the rearmost bone is measured and the swimmer is pushed forward
	 *  (a dive) until that bone is this far past the piece, then eased back to the piece over SwimEntryTime seconds. */
	UPROPERTY(EditAnywhere, Category = "Bridge|Swim") float SwimEntryMargin = 300.f;
	UPROPERTY(EditAnywhere, Category = "Bridge|Swim") float SwimEntryTime = 0.6f;
	/** While the bridge is damaged a piece crossing the river does not go through the broken deck: it steps aside to
	 *  this bridge-local +Y offset (the camera side), swims across beside the bridge and steps back onto the route.
	 *  The sideways ramps are given along the bridge-local X axis (the crossing direction). */
	UPROPERTY(EditAnywhere, Category = "Bridge|Detour") float DetourOffset = 3000.f;
	/** The step aside starts this far after the leg's start cell ... */
	UPROPERTY(EditAnywhere, Category = "Bridge|Detour") float DetourOutStart = 1500.f;
	/** ... and is complete at this bridge-local X (before the water on the detour line). */
	UPROPERTY(EditAnywhere, Category = "Bridge|Detour") float DetourOutEnd = -3800.f;
	/** The step back starts at this bridge-local X (after the far bank on the detour line) ... */
	UPROPERTY(EditAnywhere, Category = "Bridge|Detour") float DetourInStart = 8200.f;
	/** ... and is complete this far before the leg's target cell. */
	UPROPERTY(EditAnywhere, Category = "Bridge|Detour") float DetourInEnd = 0.f;
	/** While the bridge stands the route line lies on the left kerb of the deck, inside the arch ribs of the reinforced
	 *  bridge (user 2026-12-23). A piece crossing it walks this far to the bridge-local +Y of its line, between the ribs
	 *  (inner edge 795) and the cars (Bridge_Traffic paths run at local y 180, lane offset 315). */
	UPROPERTY(EditAnywhere, Category = "Bridge|Detour") float DeckWalkOffset = 350.f;
	/** The step onto that line ends / the step back begins this far from the middle of the bridge. */
	UPROPERTY(EditAnywhere, Category = "Bridge|Detour") float DeckWalkHalf = 6300.f;
	/** Height of the deck above the actor's origin. */
	UPROPERTY(EditAnywhere, Category = "Bridge|Detour") float DeckWalkZ = 19.f;
	/** Pieces on the detour right now (read-only, for checking). */
	UPROPERTY(VisibleInstanceOnly, BlueprintReadOnly, Category = "Bridge|Detour") int32 NumDetouring = 0;
	/** Pieces that are swimming right now (read-only, for checking). */
	UPROPERTY(VisibleInstanceOnly, BlueprintReadOnly, Category = "Bridge|Swim") int32 NumSwimming = 0;

	UPROPERTY(EditAnywhere, Category = "Bridge|Rules") int32 MajorIndex = 2;       // DT_MajorConstructions: Bridge
	UPROPERTY(EditAnywhere, Category = "Bridge|Rules") int32 PreventionIndex = 0;  // DT_DisasterPreventions: BridgeSeismicReinforcement
	UPROPERTY(EditAnywhere, Category = "Bridge|Rules") int32 DamageIndex = 4;      // DT_Damages: BridgeDamage
	UPROPERTY(EditAnywhere, Category = "Bridge|Rules") int32 BuildPoints = 3;      // 便利 +3
	UPROPERTY(EditAnywhere, Category = "Bridge|Rules") int32 ReinforcePoints = 1;  // 安全 +1

	UPROPERTY(EditAnywhere, Category = "Bridge|Presentation") TSubclassOf<UUserWidget> MessageWidgetClass;
	UPROPERTY(EditAnywhere, Category = "Bridge|Presentation") TSubclassOf<AActor> PieceClass;
	/** Camera used while a sequence plays, relative to this actor's location (world axes). */
	UPROPERTY(EditAnywhere, Category = "Bridge|Presentation") FVector CameraOffset = FVector(0.f, -15000.f, 13000.f);
	UPROPERTY(EditAnywhere, Category = "Bridge|Presentation") FRotator CameraRotation = FRotator(-40.f, 90.f, 0.f);
	UPROPERTY(EditAnywhere, Category = "Bridge|Presentation") float CameraBlendTime = 1.0f;
	UPROPERTY(EditAnywhere, Category = "Bridge|Presentation") float MessageTime = 3.5f;
	UPROPERTY(EditAnywhere, Category = "Bridge|Presentation") float BuildRiseTime = 2.5f;
	UPROPERTY(EditAnywhere, Category = "Bridge|Presentation") float BuildRiseDepth = 3000.f;
	UPROPERTY(EditAnywhere, Category = "Bridge|Presentation") float ShakeTime = 2.0f;

	/** What the bridge currently looks like (lags the rules until its sequence has played). */
	UPROPERTY(VisibleInstanceOnly, BlueprintReadOnly, Category = "Bridge") EDoborokuBridgeState ShownState = EDoborokuBridgeState::None;
	/** Cars may cross. Turns true only after the completion message, false the moment the bridge breaks. */
	UPROPERTY(VisibleInstanceOnly, BlueprintReadOnly, Category = "Bridge") bool bPassable = false;

	UFUNCTION(BlueprintPure, Category = "Bridge") bool IsPassable() const { return bPassable; }
	/** Cars on the bridge deck are hidden during the damage / reinforcement shows and while the bridge stays broken. */
	bool HidesTrafficOnDeck() const
	{
		return Running == EBridgeSequence::Damage || Running == EBridgeSequence::Reinforce || ShownState == EDoborokuBridgeState::Damaged;
	}

protected:
	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type Reason) override;

private:
	void UpdateDetour();
	void UpdateSwimming(float Dt);
	/** Landscape height under a world XY (ignores water bodies, pieces and props). False if no landscape there. */
	bool GetGroundZ(const FVector& At, float& OutZ) const;
	bool ReadRuleState(EDoborokuBridgeState& Out) const;
	void ApplyVisual(EDoborokuBridgeState S);
	bool AnyPieceInTrigger() const;
	bool IsOtherwiseBlocked() const;
	void SetBlocking(bool bOn) const;
	bool GetExplained() const;
	void SetExplained(bool bOn) const;
	void QueueSequence(EBridgeSequence Seq, EDoborokuBridgeState To);
	void StartSequence();
	void TickSequence(float Dt);
	void EndSequence();
	void ShowMessage(const FString& Main, const FString& Sub);
	void HideMessage();
	void CameraIn();
	void CameraOut();
	void ShakeView(float Alpha);
	/** Earthquake intro: whole-town shake, fly to the bridge, shake at the bridge. Returns true when done. */
	bool TickQuakeIntro(float T, bool bEnter);

	// seismic reinforcement show: dust marching along the deck, swap under the dust, glow + sparkles
	FDoborokuMeshGlow ReinforceGlow;
	FVector ReinforceA = FVector::ZeroVector, ReinforceB = FVector::ZeroVector;
	float ReinforceRadius = 800.f;
	int32 ReinforceDust = 0;
	bool bReinforceSwapped = false;
	bool bReinforceDoneMsg = false;

	struct FSwimState
	{
		bool bSwimming = false;
		bool bExiting = false;
		float Pos = 0.f;
		float PrevLX = 0.f;
		FVector PrevLoc = FVector::ZeroVector;
		bool bHavePrev = false;
		TObjectPtr<USkeletalMesh> OrigMesh;
		TObjectPtr<UMaterialInterface> OrigMat;
		int32 SetIndex = 0;
		float OrigRelZ = 0.f;
		FVector OrigRel = FVector::ZeroVector;
		FVector AppliedPull = FVector::ZeroVector;
		FVector LastLoc = FVector::ZeroVector;
		bool bHaveLast = false;
		FVector EntryDir = FVector::ForwardVector;
		float SwimTime = 0.f;
		float EntryPush = 0.f;
		bool bEntryMeasured = false;
		bool bSnapHeight = false;
	};
	struct FDetourState
	{
		FVector LegStart = FVector::ZeroVector;
		FVector LegTarget = FVector::ZeroVector;
		bool bActive = false;
		bool bOnDeck = false;   // over the standing bridge (else beside the broken one)
		bool bHaveSet = false;
		FVector LastBase = FVector::ZeroVector;
		FVector LastSet = FVector::ZeroVector;
	};
	TMap<TWeakObjectPtr<AActor>, FDetourState> Detours;
	bool bCameraOrdered = false;
	TMap<TWeakObjectPtr<AActor>, FSwimState> Swimming;
	bool bInitialized = false;
	int32 LastDisasterCount = -1;
	EBridgeSequence Queued = EBridgeSequence::Idle;
	EDoborokuBridgeState QueuedTo = EDoborokuBridgeState::None;
	EBridgeSequence Running = EBridgeSequence::Idle;
	EDoborokuBridgeState RunningTo = EDoborokuBridgeState::None;
	int32 Phase = 0;
	float PhaseTime = 0.f;
	bool bJustEntered = false;
	FVector PivotRest = FVector::ZeroVector;

	UPROPERTY(Transient) TObjectPtr<UUserWidget> MessageWidget;
	UPROPERTY(Transient) TObjectPtr<ACameraActor> ViewCamera;
	UPROPERTY(Transient) TObjectPtr<AActor> PreviousViewTarget;
};
