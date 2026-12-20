// Sewer-pipe minigame: the "sewage comes" flood (2026-09-29). Presentation only — it reads BP_GS_PipeCleaner's
// WavePhase / WaveDuration and never touches the rules (dirt relocation stays in UpdateWave).
//
// Water rushes in from BOTH ends of the main pipe and from the far end of all three branch pipes, and pours down the
// three manhole shafts, so every part of the sewer floods. Each stream is a stretched water sheet (M_SewerSurge: flow
// streaks, a foaming crest raised by WPO) whose front runs from its source to its end; the falls are vertical sheets.
// Spray is droplets (instanced spheres with simple ballistics) plus soft mist puffs (ADoborokuPuff).
// Niagara: the pack's BP_SplineVFX_WaterSplash (the same actor the board's dam waterfalls use) runs along every stream
// and at the foot of every fall. A bare NiagaraComponent with Progress forced to 1 draws nothing (2026-09-27); the
// actor's own BeginPlay timeline (Progress 0 -> 1) must drive it.
#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "DoborokuSewerSurge.generated.h"

class UStaticMesh;
class UStaticMeshComponent;
class UInstancedStaticMeshComponent;
class UMaterialInterface;
class UMaterialInstanceDynamic;
class UNiagaraSystem;
class USoundBase;
class UAudioComponent;

/** One water stream: its front travels from Start to End (floor points). */
USTRUCT(BlueprintType)
struct FDoborokuSurgeStream
{
	GENERATED_BODY()
	UPROPERTY(EditAnywhere, Category = "Surge") FVector Start = FVector::ZeroVector;
	UPROPERTY(EditAnywhere, Category = "Surge") FVector End = FVector(1000.f, 0.f, 0.f);
	/** sheet width (wider than the floor: the part beyond the walls is hidden by the pipe) */
	UPROPERTY(EditAnywhere, Category = "Surge") float Width = 3400.f;
	/** half-width of the floor where spray is thrown */
	UPROPERTY(EditAnywhere, Category = "Surge") float SprayHalfWidth = 1100.f;
	UPROPERTY(EditAnywhere, Category = "Surge") float CrestHeight = 280.f;
	/** seconds after the wave starts */
	UPROPERTY(EditAnywhere, Category = "Surge") float StartDelay = 0.f;
	/** sideways offsets of the Niagara splash lanes (one BP_SplineVFX_WaterSplash per lane) */
	UPROPERTY(EditAnywhere, Category = "Surge") TArray<float> SplashLanes;
};

/** A vertical sheet of falling water (pipe outlet, manhole shaft). */
USTRUCT(BlueprintType)
struct FDoborokuSurgeFall
{
	GENERATED_BODY()
	UPROPERTY(EditAnywhere, Category = "Surge") FVector Top = FVector(0.f, 0.f, 1200.f);
	UPROPERTY(EditAnywhere, Category = "Surge") FVector Bottom = FVector(0.f, 0.f, 40.f);
	/** horizontal direction across the sheet */
	UPROPERTY(EditAnywhere, Category = "Surge") FVector Across = FVector(0.f, 1.f, 0.f);
	UPROPERTY(EditAnywhere, Category = "Surge") float Width = 1400.f;
	UPROPERTY(EditAnywhere, Category = "Surge") float StartDelay = 0.f;
	/** also add a second sheet at 90 degrees (a round column of water) */
	UPROPERTY(EditAnywhere, Category = "Surge") bool bCross = false;
	/** trickles during the warning (WavePhase 1) */
	UPROPERTY(EditAnywhere, Category = "Surge") bool bTrickleDuringWarning = true;
};

UCLASS()
class DOBOROKU_DEV_API ADoborokuSewerSurge : public AActor
{
	GENERATED_BODY()

public:
	ADoborokuSewerSurge();
	virtual void BeginPlay() override;
	virtual void Tick(float DeltaSeconds) override;

	UPROPERTY(EditAnywhere, Category = "Surge") TArray<FDoborokuSurgeStream> Streams;
	UPROPERTY(EditAnywhere, Category = "Surge") TArray<FDoborokuSurgeFall> Falls;

	/** water surface height above the floor points */
	UPROPERTY(EditAnywhere, Category = "Surge") float WaterLevel = 45.f;
	/** after all fronts arrived: keep the flood this long, then drain over DrainTime */
	UPROPERTY(EditAnywhere, Category = "Surge") float HoldTime = 1.0f;
	UPROPERTY(EditAnywhere, Category = "Surge") float DrainTime = 2.6f;
	/** used when the GameState has no WaveDuration */
	UPROPERTY(EditAnywhere, Category = "Surge") float DefaultFlowTime = 3.0f;
	/** ease of the front (1 = constant speed, same as the Niagara splash's linear Progress; >1 = fast start) */
	UPROPERTY(EditAnywhere, Category = "Surge") float FrontEase = 1.0f;

	UPROPERTY(EditAnywhere, Category = "Surge|Look") TObjectPtr<UStaticMesh> SheetMesh;
	UPROPERTY(EditAnywhere, Category = "Surge|Look") TObjectPtr<UMaterialInterface> WaterMaterial;
	UPROPERTY(EditAnywhere, Category = "Surge|Look") TObjectPtr<UStaticMesh> DropMesh;
	UPROPERTY(EditAnywhere, Category = "Surge|Look") TObjectPtr<UMaterialInterface> DropMaterial;
	UPROPERTY(EditAnywhere, Category = "Surge|Look") FLinearColor WaterColor = FLinearColor(0.20f, 0.14f, 0.07f);   // muddy sewage
	UPROPERTY(EditAnywhere, Category = "Surge|Look") FLinearColor FoamColor = FLinearColor(0.60f, 0.52f, 0.38f);
	UPROPERTY(EditAnywhere, Category = "Surge|Look") float Brightness = 1.0f;
	UPROPERTY(EditAnywhere, Category = "Surge|Look") FLinearColor MistColor = FLinearColor(0.00045f, 0.00038f, 0.00028f);   // M_DustPuff multiplies by 1600 (board exposure)
	/** mist puffs: max opacity and size multiplier (the unlit M_DustPuff is very bright under this level's exposure) */
	UPROPERTY(EditAnywhere, Category = "Surge|Look") float MistPeak = 0.3f;
	UPROPERTY(EditAnywhere, Category = "Surge|Look") float MistSizeScale = 0.6f;
	/** droplets per second along a moving front */
	UPROPERTY(EditAnywhere, Category = "Surge|Look") float SprayRate = 140.f;
	UPROPERTY(EditAnywhere, Category = "Surge|Look") int32 MaxDrops = 900;
	UPROPERTY(EditAnywhere, Category = "Surge|Look") float DropSize = 28.f;
	/** Niagara splash, spawned the same way as the dam waterfalls on the board (WaterVFX_*): the pack's
	 *  BP_SplineVFX_WaterSplash actor, whose BeginPlay timeline grows the splash along its spline (Progress 0 -> 1 in
	 *  1 s / GrowSpeed). The spline is set to each stream's path so the splash runs with the front. */
	UPROPERTY(EditAnywhere, Category = "Surge|Niagara") TSubclassOf<AActor> SplashClass;
	UPROPERTY(EditAnywhere, Category = "Surge|Niagara") float SplashScale = 1.5f;
	UPROPERTY(EditAnywhere, Category = "Surge|Niagara") float FallSplashScale = 1.3f;
	/** seconds the splash keeps its particles after it is switched off */
	UPROPERTY(EditAnywhere, Category = "Surge|Niagara") float SplashLinger = 3.f;

	UPROPERTY(EditAnywhere, Category = "Surge|Sound") TObjectPtr<USoundBase> RushSound;
	UPROPERTY(EditAnywhere, Category = "Surge|Sound") float RushVolume = 0.9f;

	/** starts the show without the GameState (testing) */
	UFUNCTION(BlueprintCallable, CallInEditor, Category = "Surge") void DebugStart();

private:
	struct FDrop { FVector P, V; float Age = 0.f, Size = 1.f, FloorZ = 0.f; };
	struct FSheet { TObjectPtr<UStaticMeshComponent> C; TObjectPtr<UMaterialInstanceDynamic> M; };

	void BuildComponents();
	FSheet MakeSheet(bool bVertical);
	void StartShow();
	void UpdateShow(float Dt);
	void EndShow();
	void UpdateWarning(float Dt);
	void EmitSpray(const FVector& At, const FVector& Dir, const FVector& Perp, float HalfWidth, float Crest, float Count, float FloorZ);
	void Burst(const FVector& At, const FVector& Dir, float Radius, int32 Count, float FloorZ);
	void AddDrop(const FVector& P, const FVector& V, float FloorZ);
	void UpdateDrops(float Dt);
	float FlowTime() const;
	AActor* SpawnSplash(const TArray<FVector>& Points, float GrowSpeed, float Scale);
	void StopSplashes();

	UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> StreamComps;
	UPROPERTY() TArray<TObjectPtr<UMaterialInstanceDynamic>> StreamMIDs;
	UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> FallComps;
	UPROPERTY() TArray<TObjectPtr<UMaterialInstanceDynamic>> FallMIDs;
	UPROPERTY() TObjectPtr<UInstancedStaticMeshComponent> Drops;
	UPROPERTY() TObjectPtr<UAudioComponent> Rush;
	UPROPERTY() TWeakObjectPtr<UObject> GS;
	UPROPERTY() TArray<TObjectPtr<AActor>> Splashes;

	TArray<int32> FallOwner;          // FallComps[i] -> Falls index
	TArray<bool> StreamArrived, StreamSplashed, FallSplashed;
	TArray<FDrop> DropList;
	TArray<float> SprayAcc, MistAcc, FallAcc;
	int32 LastPhase = 0;
	bool bActive = false;
	float T = 0.f;                    // seconds since the wave (WavePhase 2) began
	float WarnT = 0.f;
	bool bSplashStopped = false;
	bool bDropsDirty = false;
};
