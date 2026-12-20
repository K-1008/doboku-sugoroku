// A house lot: the ground a house stands on (base, garden, parking, entrance path, access across the
// sidewalk, fence, shrubs), built from a UDoborokuLotPreset. It is a separate actor from the house, so any
// house model can be combined with any lot type.
//
// Frame: the actor's +X points at the road. The lot's front edge (the back of the sidewalk) is at X = 0 and
// the lot extends to X = -LotDepth. The house stands HouseSetback behind the front edge, HouseOffset along Y.
// Workflow for a new house: place the house, place a lot, rotate the lot so +X faces the road, set House and
// Preset, press "Fit To House" (reads the house footprint and position) or "Snap House To Lot".
#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "DoborokuLotPreset.h"
#include "DoborokuHouseLot.generated.h"

class UInstancedStaticMeshComponent;

UCLASS()
class DOBOROKU_DEV_API ADoborokuHouseLot : public AActor
{
	GENERATED_BODY()

public:
	ADoborokuHouseLot();
	virtual void OnConstruction(const FTransform& Transform) override;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Lot") TObjectPtr<UDoborokuLotPreset> Preset;
	/** The house standing on this lot (only read for its footprint / moved by Snap House To Lot). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Lot") TObjectPtr<AActor> House;
	/** House footprint along the road (its local X) and away from it (its local Y). 0 = read from House. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Lot") float HouseWidth = 0.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Lot") float HouseDepth = 0.f;
	/** Front edge of the lot -> front wall of the house. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Lot") float HouseSetback = 0.f;
	/** House centre along the road, relative to the lot origin. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Lot") float HouseOffset = 0.f;
	/** Added to the lot yaw so the house's front faces the road (Tripo houses: front = local +Y -> -90). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Lot") float HouseYawOffset = -90.f;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Lot|Parts") ELotParking Parking = ELotParking::FromPreset;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Lot|Parts") bool bParkingOnRight = true;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Lot|Parts") ELotGarden Garden = ELotGarden::FromPreset;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Lot|Parts") bool bEntrance = true;
	/** Continue the driveway / path across the sidewalk. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Lot|Parts") bool bAccess = true;
	/** World Z of the sidewalk top the access pieces sit on (0 = lot level + 14). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Lot|Parts") float AccessTopZ = 0.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Lot|Parts") bool bFenceLeft = false;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Lot|Parts") bool bFenceRight = false;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Lot|Parts") bool bFenceBack = false;
	/** -1 = preset. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Lot|Parts") int32 ShrubCount = -1;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Lot|Parts") int32 Seed = 0;

	/** Resulting size (read only). */
	UPROPERTY(VisibleInstanceOnly, BlueprintReadOnly, Category = "Lot") float LotWidth = 0.f;
	UPROPERTY(VisibleInstanceOnly, BlueprintReadOnly, Category = "Lot") float LotDepth = 0.f;
	/** Parking pad centre in world space (for placing a parked car); zero when there is no pad. */
	UPROPERTY(VisibleInstanceOnly, BlueprintReadOnly, Category = "Lot") FVector ParkingCenter = FVector::ZeroVector;

	/** Read the house's footprint and its position relative to this lot, then rebuild. */
	UFUNCTION(CallInEditor, BlueprintCallable, Category = "Lot") void FitToHouse();
	/** Move/rotate the house onto the lot's house pad (keeps the lot as it is). */
	UFUNCTION(CallInEditor, BlueprintCallable, Category = "Lot") void SnapHouseToLot();
	/** Rebuild the pieces (same as moving the actor). */
	UFUNCTION(CallInEditor, BlueprintCallable, Category = "Lot") void Rebuild();

	/** Lot rectangle in local space: (MinX, MaxX, MinY, MaxY). Same numbers the pieces are built from. */
	UFUNCTION(BlueprintCallable, Category = "Lot") FVector4 GetLotRect() const;

protected:
	UPROPERTY(VisibleAnywhere) TObjectPtr<USceneComponent> Root;
	UPROPERTY(VisibleAnywhere) TObjectPtr<UInstancedStaticMeshComponent> BaseISM;
	UPROPERTY(VisibleAnywhere) TObjectPtr<UInstancedStaticMeshComponent> GardenISM;
	UPROPERTY(VisibleAnywhere) TObjectPtr<UInstancedStaticMeshComponent> ParkingISM;
	UPROPERTY(VisibleAnywhere) TObjectPtr<UInstancedStaticMeshComponent> EntranceISM;
	UPROPERTY(VisibleAnywhere) TObjectPtr<UInstancedStaticMeshComponent> FenceISM;
	UPROPERTY(VisibleAnywhere) TArray<TObjectPtr<UInstancedStaticMeshComponent>> ShrubISMs;

private:
	struct FLayout
	{
		float HW = 0, HD = 0, Left = 0, Right = 0, Back = 0;   // lot edges: Y left/right, X back (front = 0)
		float HouseFront = 0, HouseBack = 0, HouseL = 0, HouseR = 0;
		ELotParking Parking = ELotParking::None;
		ELotGarden Garden = ELotGarden::None;
	};
	FLayout ComputeLayout() const;
	void ReadHouseFootprint(float& OutW, float& OutD) const;
	void AddFlat(UInstancedStaticMeshComponent* ISM, float X0, float X1, float Y0, float Y1, float Z) const;
};
