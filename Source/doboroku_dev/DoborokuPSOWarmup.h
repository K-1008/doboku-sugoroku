// PSO warm-up (2026-09-29, load reduction step 3: first-time hitches in a packaged build).
//
// UE 5.8 precaches the pipeline states (PSOs) of every component that is loaded with the level, and by default
// delays drawing a component until its PSOs are ready (r.PSOPrecache.ProxyCreationStrategy=1), so level objects do
// not hitch. What that misses are the things created while playing: the board pieces and their per-colour / swim
// meshes, the town traffic cars, dust puffs, the sewer geyser, the near rain... Their PSOs are only requested when
// they spawn, so they pop in a few frames late the first time.
//
// This actor registers one hidden component per mesh / material listed below at BeginPlay. Registering a primitive
// component is what requests its PSOs (UStaticMeshComponent / USkinnedMeshComponent::OnRegister), so the compile
// happens behind the title screen instead of in the middle of a show. The components are destroyed again after
// KeepSeconds. The lists are filled by Tools/Perf/pso_warmup.py (from the actor classes that are spawned at runtime).
//
// Component PSO precaching is disabled in the editor (IsComponentPSOPrecachingEnabled checks !GIsEditor), so this
// only does anything in a packaged / -game build. In PIE it just logs that it is idle.
#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "DoborokuPSOWarmup.generated.h"

class UStaticMesh;
class USkeletalMesh;
class UMaterialInterface;
class UPrimitiveComponent;

USTRUCT(BlueprintType)
struct FDoborokuPSOWarmupMesh
{
	GENERATED_BODY()
	/** A static or skeletal mesh. */
	UPROPERTY(EditAnywhere, Category = "PSO") TObjectPtr<UObject> Mesh;
	/** Materials the mesh is drawn with at runtime (per slot). Empty = the mesh's own materials. */
	UPROPERTY(EditAnywhere, Category = "PSO") TArray<TObjectPtr<UMaterialInterface>> Materials;
};

UCLASS()
class DOBOROKU_DEV_API ADoborokuPSOWarmup : public AActor
{
	GENERATED_BODY()

public:
	ADoborokuPSOWarmup();

	/** Mesh + material combinations that are only created while playing. */
	UPROPERTY(EditAnywhere, Category = "PSO") TArray<FDoborokuPSOWarmupMesh> Meshes;
	/** Actor classes spawned while playing: every mesh component template they carry (native and Blueprint) is
	 *  warmed up with the materials it is set up with. */
	UPROPERTY(EditAnywhere, Category = "PSO") TArray<TSubclassOf<AActor>> ActorClasses;
	/** The warm-up components are removed after this many seconds (the compiles themselves keep going). */
	UPROPERTY(EditAnywhere, Category = "PSO") float KeepSeconds = 15.f;

	/** Number of PSO precache compiles still running (0 = everything requested so far is ready). */
	UFUNCTION(BlueprintPure, Category = "Doboroku|PSO") static int32 GetPendingPSOPrecacheCount();

protected:
	virtual void BeginPlay() override;
	virtual void Tick(float DeltaSeconds) override;

private:
	void AddMesh(UObject* Mesh, const TArray<UMaterialInterface*>& Materials);
	void GatherClass(UClass* Cls);

	UPROPERTY(Transient) TArray<TObjectPtr<UPrimitiveComponent>> Warm;
	float Age = 0.f;
	bool bLoggedDone = false;
};
