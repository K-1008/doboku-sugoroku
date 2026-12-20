// Shared "this facility shines" effect for map shows (2026-09-26): inspection stops, the bridge reinforcement.
// FDoborokuMeshGlow brightens every mesh of some actors (their materials' Brightness scalar through temporary MIDs) and
// wraps each mesh in an additive rim shell (M_GlowShell on a slightly enlarged copy of the mesh). Overlay materials do
// not render on Nanite meshes, so the shell is a separate component with Nanite disabled.
// ADoborokuSparkle is a small additive light mote (M_GlowSpark) that rises, twinkles and fades by itself.
#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "DoborokuGlowFx.generated.h"

class UMaterialInstanceDynamic;
class UMaterialInterface;
class UStaticMeshComponent;

struct DOBOROKU_DEV_API FDoborokuMeshGlow
{
	/** Starts glowing every visible static mesh of these actors (Amount 0 = no change yet). */
	void Begin(const TArray<AActor*>& Actors, const FLinearColor& Color = FLinearColor(0.55f, 0.95f, 1.f));
	/** Starts glowing just these components. */
	void BeginComponents(const TArray<UStaticMeshComponent*>& Comps, const FLinearColor& Color = FLinearColor(0.55f, 0.95f, 1.f));
	/** Amount 0..1: brightness x (1 + (BrightBoost-1) * Amount), shell opacity = Amount. */
	void Set(float Amount, float BrightBoost = 3.f);
	/** Restores the materials and removes the shells. */
	void End();
	bool IsActive() const { return Entries.Num() > 0 || Shells.Num() > 0; }
	/** World bounds of everything glowing (for placing sparkles). */
	FBox Bounds() const;

private:
	struct FEntry
	{
		TWeakObjectPtr<UStaticMeshComponent> Comp;
		int32 Slot = 0;
		TWeakObjectPtr<UMaterialInterface> Original;
		TWeakObjectPtr<UMaterialInstanceDynamic> MID;
		float Base = 1.f;
	};
	struct FShell
	{
		TWeakObjectPtr<UStaticMeshComponent> Comp;
		TWeakObjectPtr<UMaterialInstanceDynamic> MID;
	};
	TArray<FEntry> Entries;
	TArray<FShell> Shells;
	FBox Box = FBox(ForceInit);
};

UCLASS(NotPlaceable, Transient)
class DOBOROKU_DEV_API ADoborokuSparkle : public AActor
{
	GENERATED_BODY()

public:
	ADoborokuSparkle();
	virtual void Tick(float DeltaSeconds) override;

	static ADoborokuSparkle* Spawn(UWorld* World, const FVector& At, float Size, const FLinearColor& Color, float Life = 1.4f, float Rise = 600.f);
	/** Count motes at random points on/around the box (lower two thirds), staggered over Spread seconds. */
	static void Burst(UWorld* World, const FBox& Box, int32 Count, float Size, const FLinearColor& Color = FLinearColor(1.f, 0.92f, 0.55f),
		float Life = 1.4f, float Spread = 0.5f);

private:
	UPROPERTY() TObjectPtr<UStaticMeshComponent> Mesh;
	UPROPERTY() TObjectPtr<UMaterialInstanceDynamic> MID;
	float Age = 0.f, Life = 1.4f, Size = 200.f, Rise = 600.f, Delay = 0.f, Phase = 0.f;
};
