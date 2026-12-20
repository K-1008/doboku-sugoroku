// A soft dust / spray puff (M_DustPuff on the engine sphere) that swells, drifts and fades by itself, then destroys
// itself. Niagara cannot be authored from this project's tooling and NS_Ground_Dust does not show when spawned at a
// location, so every map show uses these instead: landslide dust, collapsing houses, construction sites, spray.
#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "DoborokuPuff.generated.h"

class UStaticMeshComponent;
class UMaterialInstanceDynamic;

UCLASS(NotPlaceable, Transient)
class DOBOROKU_DEV_API ADoborokuPuff : public AActor
{
	GENERATED_BODY()

public:
	ADoborokuPuff();
	virtual void Tick(float DeltaSeconds) override;

	/** Spawns one puff. Size = final diameter, Rise = upward drift (units/s, negative falls), Peak = max opacity. */
	static ADoborokuPuff* Spawn(UWorld* World, const FVector& At, float Size, const FLinearColor& Color = FLinearColor(0.62f, 0.53f, 0.42f),
		float Life = 1.8f, float Rise = 260.f, float Peak = 0.7f);
	/** A ring of puffs round a point (a building collapsing, a facility landing). */
	static void Burst(UWorld* World, const FVector& Center, float Radius, int32 Count, float Size, const FLinearColor& Color = FLinearColor(0.62f, 0.53f, 0.42f),
		float Life = 1.8f, float Rise = 220.f);

private:
	UPROPERTY() TObjectPtr<UStaticMeshComponent> Mesh;
	UPROPERTY() TObjectPtr<UMaterialInstanceDynamic> MID;
	float Age = 0.f, Life = 1.8f, Size = 1000.f, Rise = 260.f, Peak = 0.7f;
};
