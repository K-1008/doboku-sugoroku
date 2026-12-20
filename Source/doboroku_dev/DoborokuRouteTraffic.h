// Cars driving back and forth on the board-route carriageway of the right map (2026-09-28 request: the cars
// parked on the road nearest to the route should drive, without hitting each other or the pieces).
//
// Path is the carriageway centre line (Town_Road_106 .. Town_Road_235, 2000 beside the pieces' walk). Each car keeps
// to the left lane of its travel direction. It slows down and stops for anything in its lane ahead: another car
// (these cars, the town's ambient traffic, the bridge cars, parked cars) or a board piece. At either end of the path
// it waits until the lane it will turn into is clear, then turns around slowly into that lane. When two cars block
// each other, the lower index goes first.
#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "DoborokuRouteTraffic.generated.h"

UCLASS()
class DOBOROKU_DEV_API ADoborokuRouteTraffic : public AActor
{
	GENERATED_BODY()

public:
	ADoborokuRouteTraffic();
	virtual void Tick(float DeltaSeconds) override;

	/** The car actors placed in the level (Cartoon City cars). Each starts where it stands. */
	UPROPERTY(EditAnywhere, Category = "Traffic") TArray<TObjectPtr<AActor>> Cars;
	/** Carriageway centre line, world space (Z = road tile height). */
	UPROPERTY(EditAnywhere, Category = "Traffic") TArray<FVector> Path;
	UPROPERTY(EditAnywhere, Category = "Traffic") float Speed = 900.f;
	UPROPERTY(EditAnywhere, Category = "Traffic") float LaneOffset = 360.f;
	/** Mesh yaw correction: Cartoon City cars have their nose on local +Y. */
	UPROPERTY(EditAnywhere, Category = "Traffic") float YawOffset = -90.f;
	UPROPERTY(EditAnywhere, Category = "Traffic") float ZOffset = 6.f;
	UPROPERTY(EditAnywhere, Category = "Traffic") float Accel = 700.f;
	UPROPERTY(EditAnywhere, Category = "Traffic") float Decel = 2000.f;
	/** Look this far ahead in the own lane for other cars / pieces. */
	UPROPERTY(EditAnywhere, Category = "Traffic") float LookAhead = 2600.f;
	/** Half width of the corridor ahead that counts as "in my lane" (the other lane is 2 x LaneOffset away). */
	UPROPERTY(EditAnywhere, Category = "Traffic") float LaneHalfWidth = 480.f;
	/** Stop this far (centre to centre) behind another car / in front of a piece. */
	UPROPERTY(EditAnywhere, Category = "Traffic") float CarStopDistance = 950.f;
	UPROPERTY(EditAnywhere, Category = "Traffic") float PieceStopDistance = 1300.f;
	/** Pieces are looked for in a wider corridor than cars (their meshes stand beside the actor). */
	UPROPERTY(EditAnywhere, Category = "Traffic") float PieceHalfWidth = 900.f;
	UPROPERTY(EditAnywhere, Category = "Traffic") float EndPause = 1.0f;
	UPROPERTY(EditAnywhere, Category = "Traffic") float TurnTime = 2.4f;

protected:
	virtual void BeginPlay() override;

private:
	struct FCarState
	{
		float S = 0.f;          // distance along the path
		float Dir = 1.f;        // +1 towards the last point
		float SpeedNow = 0.f;
		float Pause = 0.f;      // waiting at an end before turning
		float TurnT = -1.f;     // 0..1 while turning around, -1 otherwise
		float Lateral = 0.f;    // current offset along the path's left normal
		float Yaw = 0.f;        // current heading (degrees)
		bool bBlockedByCar = false;
	};

	void PathAt(float S, FVector& OutPos, FVector& OutTangent) const;
	float Project(const FVector& P) const;
	void Place(int32 I) const;
	void GatherObstacles();
	/** Distance ahead (centre to centre) to the nearest car / piece in the corridor, or a big number. */
	float Clearance(int32 I, const FVector& Pos, const FVector& Fwd, bool& bOutPiece, int32& OutCarIndex) const;
	bool TargetLaneClear(int32 I) const;

	TArray<float> Cum;
	TArray<FCarState> State;
	TArray<TWeakObjectPtr<AActor>> OtherCars;       // every car actor in the world that is not ours
	TArray<FVector> PiecePoints;                     // piece actors and their visible meshes
	float GatherLeft = 0.f;
};
