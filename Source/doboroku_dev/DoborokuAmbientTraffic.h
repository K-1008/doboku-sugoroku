// Background town traffic (2026-09-24): NPC cars that wander the side streets on their own.
//
// The street network is the set of street tiles listed in StreetTiles (filled in the editor by
// Tools/TerrainGen/ambient_traffic.py from the Town_Street / RM_Street / Fix_StreetGap tiles, leaving out every tile
// near a board cell, so the cars never cross the pieces' route). Tiles about one tile apart are neighbours. Each car
// drives on the left lane, picks a random way at every junction (a U-turn only at a dead end), rounds corners on a
// curve, and waits when another car is close in front. Cars are transient actors spawned at BeginPlay.
#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "DoborokuAmbientTraffic.generated.h"

UCLASS()
class DOBOROKU_DEV_API ADoborokuAmbientTraffic : public AActor
{
	GENERATED_BODY()

public:
	ADoborokuAmbientTraffic();
	virtual void Tick(float DeltaSeconds) override;

	UPROPERTY(EditAnywhere, Category = "Traffic") TArray<TObjectPtr<AActor>> StreetTiles;
	UPROPERTY(EditAnywhere, Category = "Traffic") TArray<TSubclassOf<AActor>> CarClasses;
	UPROPERTY(EditAnywhere, Category = "Traffic") int32 NumCars = 10;
	UPROPERTY(EditAnywhere, Category = "Traffic") float Speed = 900.f;
	/** Lane centre from the street centre line. The widest car is 633 wide, so 380 leaves oncoming cars ~120 apart. */
	UPROPERTY(EditAnywhere, Category = "Traffic") float LaneOffset = 380.f;
	UPROPERTY(EditAnywhere, Category = "Traffic") float TurnRadius = 620.f;
	UPROPERTY(EditAnywhere, Category = "Traffic") bool bKeepLeft = true;
	UPROPERTY(EditAnywhere, Category = "Traffic") float CarScale = 2.5f;
	/** The Cartoon City cars' nose is local +Y. */
	UPROPERTY(EditAnywhere, Category = "Traffic") float YawOffset = -90.f;
	/** Tile actor origin to road surface (SM_Set_B_Tiles_01 top is +10). */
	UPROPERTY(EditAnywhere, Category = "Traffic") float ZOffset = 12.f;
	/** Neighbour test: tile centres closer than this are connected. */
	UPROPERTY(EditAnywhere, Category = "Traffic") float LinkDistance = 1850.f;
	/** Tiles closer than this (corner fans, gap fillers, duplicated tiles) are merged into one junction node. Without it
	 *  a junction had up to 9 links and cars looped around inside it on U-turn curves. */
	UPROPERTY(EditAnywhere, Category = "Traffic") float MergeDistance = 900.f;
	/** Ways that turn back more than this (degrees) are only taken at a dead end. */
	UPROPERTY(EditAnywhere, Category = "Traffic") float MaxTurnAngle = 110.f;

	/** Collision avoidance (2026-09-26): every car looks LookAhead along its own route; where two routes meet (the car
	 *  bodies, as boxes, would overlap) the car that gets there first goes and the other stops StopGap before that point.
	 *  The decision is kept until the two routes no longer meet. A car never moves into another car's body. */
	UPROPERTY(EditAnywhere, Category = "Traffic") float LookAhead = 2600.f;
	UPROPERTY(EditAnywhere, Category = "Traffic") float StopGap = 250.f;
	UPROPERTY(EditAnywhere, Category = "Traffic") float Decel = 2400.f;
	UPROPERTY(EditAnywhere, Category = "Traffic") float Accel = 800.f;
	/** Extra room around each car body: along its length / across it (oncoming lanes are 2*LaneOffset apart). */
	UPROPERTY(EditAnywhere, Category = "Traffic") float MarginLong = 150.f;
	UPROPERTY(EditAnywhere, Category = "Traffic") float MarginSide = 40.f;
	/** Heading = rear (on the trail behind) to front (on the route ahead), like a real car body on a curve, turned at
	 *  most this fast (deg/s). A point far ahead made cars swing their nose round before the corner. */
	UPROPERTY(EditAnywhere, Category = "Traffic") float MaxYawRate = 200.f;
	/** A car that was not rendered recently has its actor moved only this often (seconds); the simulation itself runs
	 *  every frame. */
	UPROPERTY(EditAnywhere, Category = "Traffic|Performance") float OffscreenMoveInterval = 0.1f;

	/** Urban flooding (ADoborokuRainDisaster): cars within FloodRadius (2D) of FloodCenter stall in the water and rock
	 *  gently. 0 = no flood. */
	FVector FloodCenter = FVector::ZeroVector;
	float FloodRadius = 0.f;

protected:
	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type Reason) override;

private:
	struct FNode { FVector P; TArray<int32> Links; };
	TArray<FNode> Nodes;

	struct FCar
	{
		TWeakObjectPtr<AActor> Actor;
		TArray<FVector> Pts;          // upcoming points, Pts[0] = the one being driven toward
		FVector Pos = FVector::ZeroVector;
		FVector Dir = FVector::ForwardVector;
		int32 Prev = -1, Cur = -1;    // heading from node Prev toward node Cur
		float SpeedNow = 0.f;
		float HalfL = 450.f, HalfW = 250.f;   // body half size (length along the nose, width)
		float Waited = 0.f;           // seconds standing still
		TArray<FVector> Trail;        // recent positions (newest last): where the rear of the car is
		float MoveClock = 0.f;        // off screen: seconds until the actor is moved again
	};
	TArray<FCar> Cars;
	FRandomStream Rng;

	struct FSample { FVector P; FVector D; float S; };
	/** Winner of each pair of cars whose routes meet (key = I * 1024 + J, I < J). */
	TMap<int32, int32> PairWinner;

	void BuildGraph();
	void Extend(FCar& C);
	FVector Side(const FVector& D) const;
	bool IsOnScreen(const AActor* A, float Tolerance) const;
	float PathLength(const FCar& C) const;
	void Sample(const FCar& C, TArray<FSample>& Out) const;
	bool BodiesOverlap(const FVector& PA, const FVector& DA, const FCar& A, const FVector& PB, const FVector& DB, const FCar& B) const;
};
