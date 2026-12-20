// 地震と建物 (建物の損傷 / 建物の耐震補強) の演出.
// Before this there was no presentation at all for the earthquake's "building damage" candidate (DT_Damages row 5)
// or for the building seismic reinforcement (DT_DisasterPreventions row 1): a player could land on a 災害マス and
// see nothing happen.
//
// Like ADoborokuRainDisaster / ADoborokuBridge this actor only PRESENTS rule data read by reflection from the
// Blueprint GameState (DamageStates[5].IsActive, DisasterPreventionStates[1].IsBuilt, DisasterEventCount,
// LastDisasterDamageType, DisasterDefendedScratch, LastDisasterType) and never changes the rules.
// Shows (one at a time through DoborokuShowArbiter, turn held with GameState.bQuakeEventBlocking):
//   Reinforce - the reinforcement was built: the target houses turn into the braced (seismic) house model
//   Damage    - the quake hit and nothing protected the houses: they shake, lean and rubble appears; stays so
//   Defended  - the quake hit a reinforced town: the houses shake but stand
//   Repair    - a player repaired the damage: the houses stand straight again
#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "DoborokuQuakeBuildings.generated.h"

class UUserWidget;
class ACameraActor;
class UStaticMesh;
class AStaticMeshActor;
class UMaterialInterface;

UENUM()
enum class EQuakeSequence : uint8
{
	Idle,
	Reinforce,
	Damage,
	Defended,
	Repair,
	NoDamage    // an earthquake with every candidate already damaged: shake, then 「あたらしい ひがいは なかった」
};

UCLASS()
class DOBOROKU_DEV_API ADoborokuQuakeBuildings : public AActor
{
	GENERATED_BODY()

public:
	ADoborokuQuakeBuildings();
	virtual void Tick(float DeltaSeconds) override;
#if WITH_EDITOR
	virtual void OnConstruction(const FTransform& Transform) override;
#endif

	UPROPERTY(VisibleAnywhere, Category = "Quake") TObjectPtr<USceneComponent> Root;

	/** Houses that the earthquake hits and that get the seismic reinforcement. */
	UPROPERTY(EditAnywhere, Category = "Quake") TArray<TObjectPtr<AStaticMeshActor>> TargetHouses;
	/** The braced house model the targets turn into once reinforced (fitted to each house's footprint). */
	UPROPERTY(EditAnywhere, Category = "Quake") TObjectPtr<UStaticMesh> ReinforcedMesh;
	/** The damaged house model the targets turn into when the quake breaks them (fitted like ReinforcedMesh); the lean and
	 *  sink of the damage animation are kept on top of it. */
	UPROPERTY(EditAnywhere, Category = "Quake") TObjectPtr<UStaticMesh> DamagedMesh;
	/** Shown while the building damage is active (hidden in the editor). */
	UPROPERTY(EditAnywhere, Category = "Quake") TArray<TObjectPtr<AActor>> RubbleActors;
	/** Rubble rocks next to the broken houses. Off since 2026-09-27 (user: rocks do not belong to a house breaking);
	 *  the actors stay listed (and hidden) so it can be switched back on. */
	UPROPERTY(EditAnywhere, Category = "Quake") bool bShowRubble = false;

	UPROPERTY(EditAnywhere, Category = "Quake") int32 DamageIndex = 5;       // DT_Damages: BuildingDamage
	UPROPERTY(EditAnywhere, Category = "Quake") int32 PreventionIndex = 1;   // DT_DisasterPreventions: BuildingSeismicReinforcement

	UPROPERTY(EditAnywhere, Category = "Quake|Presentation") TSubclassOf<UUserWidget> MessageWidgetClass;
	UPROPERTY(EditAnywhere, Category = "Quake|Presentation") FVector CameraLocation = FVector::ZeroVector;
	UPROPERTY(EditAnywhere, Category = "Quake|Presentation") FRotator CameraRotation = FRotator(-38.f, 90.f, 0.f);
	UPROPERTY(EditAnywhere, Category = "Quake|Presentation") float CameraBlendTime = 1.0f;
	UPROPERTY(EditAnywhere, Category = "Quake|Presentation") float MessageTime = 3.5f;
	UPROPERTY(EditAnywhere, Category = "Quake|Presentation") float ShakeTime = 2.4f;
	/** Seconds the camera takes to fly from the whole-town shot down to the damaged houses. */
	UPROPERTY(EditAnywhere, Category = "Quake|Presentation") float FlyTime = 1.8f;
	UPROPERTY(EditAnywhere, Category = "Quake|Presentation") float ShakeAmplitude = 120.f;
	/** How far the damaged houses lean (degrees) and sink. */
	UPROPERTY(EditAnywhere, Category = "Quake|Presentation") float LeanDegrees = 7.f;
	UPROPERTY(EditAnywhere, Category = "Quake|Presentation") float SinkDepth = 120.f;
	UPROPERTY(EditAnywhere, Category = "Quake|Presentation") int32 ReinforcePoints = 2;

	UPROPERTY(VisibleInstanceOnly, BlueprintReadOnly, Category = "Quake") bool bShownDamaged = false;
	UPROPERTY(VisibleInstanceOnly, BlueprintReadOnly, Category = "Quake") bool bShownReinforced = false;

protected:
	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type Reason) override;

private:
	bool ReadRules(bool& bDamaged, bool& bReinforced) const;
	void ApplyHouses(bool bReinforced, float DamageAlpha, float ShakeOffset = 0.f);
	void ApplyRubble(bool bVisible, float Alpha, bool bDrop = false);
	bool bBurstDone = false;
	bool bLandDone = false;
	bool IsOtherwiseBlocked() const;
	void SetBlocking(bool bOn) const;
	void Queue(EQuakeSequence Seq);
	void StartSequence();
	void TickSequence(float Dt);
	void EndSequence();
	void ShowMessage(const FString& Main, const FString& Sub);
	void HideMessage();
	void CameraIn(bool bOverview = false);
	FVector CamBase = FVector::ZeroVector;
	FRotator CamBaseRot = FRotator::ZeroRotator;
	void CameraOut();
	void ShakeCamera(float Alpha);

	struct FHouseRest
	{
		FTransform Transform;
		TObjectPtr<UStaticMesh> Mesh;
		TArray<TObjectPtr<UMaterialInterface>> Overrides;   // the normal house's per-actor material overrides
		FVector ReinforcedScale = FVector::OneVector;
		FVector ReinforcedOffset = FVector::ZeroVector;
		FVector DamagedScale = FVector::OneVector;
		FVector DamagedOffset = FVector::ZeroVector;
		float LeanSign = 1.f;
	};
	TArray<FHouseRest> Rest;
	TMap<TObjectPtr<AActor>, FVector> RubbleRest;

	bool bInitialized = false;
	int32 LastDisasterCount = -1;
	int32 LastNoDamageSerial = 0;
	EQuakeSequence Queued = EQuakeSequence::Idle;
	EQuakeSequence Running = EQuakeSequence::Idle;
	int32 Phase = 0;
	float PhaseTime = 0.f;
	bool bJustEntered = false;

	UPROPERTY(Transient) TObjectPtr<UUserWidget> MessageWidget;
	UPROPERTY(Transient) TObjectPtr<ACameraActor> ViewCamera;
	UPROPERTY(Transient) TObjectPtr<AActor> PreviousViewTarget;
};
