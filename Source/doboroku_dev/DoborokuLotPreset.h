// A reusable house-lot type (Small / Medium / Large ...). A lot actor (ADoborokuHouseLot) reads its
// margins, parking size and the meshes/materials of every piece from one of these, so a new house model
// only needs a lot actor pointing at a preset - nothing is baked into the house itself.
#pragma once

#include "CoreMinimal.h"
#include "Engine/DataAsset.h"
#include "DoborokuLotPreset.generated.h"

class UStaticMesh;
class UMaterialInterface;

UENUM(BlueprintType)
enum class ELotParking : uint8
{
	FromPreset,
	None,
	Side,        // one car beside the house
	SideDouble,  // two cars beside the house
	Front        // one car in the front yard (needs a deep enough setback)
};

UENUM(BlueprintType)
enum class ELotGarden : uint8
{
	FromPreset,
	None,        // paved lot, only a planting strip
	Small,       // garden behind the house
	Standard     // garden beside and behind the house (and in front when there is room)
};

USTRUCT(BlueprintType)
struct FLotShrub
{
	GENERATED_BODY()
	UPROPERTY(EditAnywhere, BlueprintReadOnly) TObjectPtr<UStaticMesh> Mesh;
	/** Optional material override for slot 0 (empty = the mesh's own material). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly) TObjectPtr<UMaterialInterface> Material;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) float MinScale = 2.0f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) float MaxScale = 2.6f;
};

UCLASS(BlueprintType)
class DOBOROKU_DEV_API UDoborokuLotPreset : public UPrimaryDataAsset
{
	GENERATED_BODY()

public:
	// ---- layout (cm) ----
	/** Free ground beside the house on the side without parking (Standard garden; Small uses half). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Layout") float SideMargin = 700.f;
	/** Ground behind the house (Standard garden; Small uses half). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Layout") float BackMargin = 600.f;
	/** Margin used on a side/back when there is no garden there. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Layout") float MinMargin = 150.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Layout") float ParkingWidth = 1200.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Layout") float ParkingDepth = 2300.f;
	/** Gap between the house wall and the parking pad. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Layout") float ParkingGap = 150.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Layout") float EntranceWidth = 500.f;
	/** How far the driveway/entrance continue in front of the lot, across the sidewalk to the road. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Layout") float AccessLength = 300.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Layout") ELotParking DefaultParking = ELotParking::Side;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Layout") ELotGarden DefaultGarden = ELotGarden::Standard;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Layout") int32 ShrubCount = 3;

	// ---- looks ----
	/** Flat piece used for base / garden / parking / access (a 1x1 plane; scaled to size). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Looks") TObjectPtr<UStaticMesh> GroundMesh;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Looks") TObjectPtr<UMaterialInterface> BaseMaterial;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Looks") TObjectPtr<UMaterialInterface> GardenMaterial;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Looks") TObjectPtr<UMaterialInterface> ParkingMaterial;
	/** Stone path from the road to the door (a flat tile; scaled to size). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Looks") TObjectPtr<UStaticMesh> EntranceMesh;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Looks") TObjectPtr<UMaterialInterface> EntranceMaterial;
	/** Fence segment: its length must run along local Y. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Looks") TObjectPtr<UStaticMesh> FenceMesh;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Looks") TObjectPtr<UMaterialInterface> FenceMaterial;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Looks") float FenceScale = 3.5f;
	/** Up to four shrub kinds are used by one lot. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Looks") TArray<FLotShrub> Shrubs;
};
