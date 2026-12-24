#include "DoborokuHouseLot.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"

namespace
{
	UInstancedStaticMeshComponent* MakeISM(AActor* Owner, USceneComponent* Root, const TCHAR* Name, bool bShadow)
	{
		UInstancedStaticMeshComponent* C = Owner->CreateDefaultSubobject<UInstancedStaticMeshComponent>(Name);
		C->SetupAttachment(Root);
		C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		C->SetCastShadow(bShadow);
		C->SetMobility(EComponentMobility::Static);
		return C;
	}

	UStaticMesh* FallbackPlane()
	{
		static TWeakObjectPtr<UStaticMesh> Cached;
		if (!Cached.IsValid()) Cached = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Plane.Plane"));
		return Cached.Get();
	}

	void Setup(UInstancedStaticMeshComponent* C, UStaticMesh* Mesh, UMaterialInterface* Mat)
	{
		C->ClearInstances();
		// an unused slot keeps a placeholder mesh with no instances: a null mesh made Map Check warn for every lot
		// (weak: a plain static pointer dangled once the mesh was collected on a level change - crash on 2026-12-23)
		static TWeakObjectPtr<UStaticMesh> Placeholder;
		if (!Placeholder.IsValid()) Placeholder = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Cube.Cube"));
		const bool bUnused = Mesh == nullptr;
		if (bUnused) Mesh = Placeholder.Get();
		C->SetVisibility(!bUnused);
		if (C->GetStaticMesh() != Mesh) C->SetStaticMesh(Mesh);
		C->SetMaterial(0, Mat);   // null restores the mesh's own material
	}
}

ADoborokuHouseLot::ADoborokuHouseLot()
{
	PrimaryActorTick.bCanEverTick = false;
	Root = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
	RootComponent = Root;
	Root->SetMobility(EComponentMobility::Static);
	BaseISM = MakeISM(this, Root, TEXT("Base"), false);
	GardenISM = MakeISM(this, Root, TEXT("Garden"), false);
	ParkingISM = MakeISM(this, Root, TEXT("Parking"), false);
	EntranceISM = MakeISM(this, Root, TEXT("Entrance"), false);
	FenceISM = MakeISM(this, Root, TEXT("Fence"), true);
	for (int32 i = 0; i < 4; ++i)
		ShrubISMs.Add(MakeISM(this, Root, *FString::Printf(TEXT("Shrub%d"), i), true));
}

void ADoborokuHouseLot::ReadHouseFootprint(float& OutW, float& OutD) const
{
	OutW = HouseWidth; OutD = HouseDepth;
	if ((OutW > 0.f && OutD > 0.f) || !House) return;
	if (const UStaticMeshComponent* M = House->FindComponentByClass<UStaticMeshComponent>())
	{
		if (const UStaticMesh* SM = M->GetStaticMesh())
		{
			const FVector Size = SM->GetBoundingBox().GetSize() * M->GetComponentScale();
			if (OutW <= 0.f) OutW = Size.X;
			if (OutD <= 0.f) OutD = Size.Y;
		}
	}
}

ADoborokuHouseLot::FLayout ADoborokuHouseLot::ComputeLayout() const
{
	const UDoborokuLotPreset* P = Preset ? Preset.Get() : GetDefault<UDoborokuLotPreset>();
	FLayout L;
	ReadHouseFootprint(L.HW, L.HD);
	if (L.HW <= 0.f) L.HW = 2400.f;
	if (L.HD <= 0.f) L.HD = 2400.f;

	L.Parking = Parking == ELotParking::FromPreset ? P->DefaultParking : Parking;
	if (L.Parking == ELotParking::FromPreset) L.Parking = ELotParking::None;
	if (L.Parking == ELotParking::Front && HouseSetback < P->ParkingDepth + 100.f) L.Parking = ELotParking::Side;
	L.Garden = Garden == ELotGarden::FromPreset ? P->DefaultGarden : Garden;
	if (L.Garden == ELotGarden::FromPreset) L.Garden = ELotGarden::None;

	const float Side = L.Garden == ELotGarden::Standard ? P->SideMargin : L.Garden == ELotGarden::Small ? P->SideMargin * 0.5f : P->MinMargin;
	const float BackM = L.Garden == ELotGarden::Standard ? P->BackMargin : L.Garden == ELotGarden::Small ? P->BackMargin * 0.5f : P->MinMargin;
	const float Pad = L.Parking == ELotParking::Side ? P->ParkingGap + P->ParkingWidth + P->MinMargin
	                : L.Parking == ELotParking::SideDouble ? P->ParkingGap + 2.f * P->ParkingWidth + P->MinMargin : 0.f;
	L.HouseL = HouseOffset - L.HW * 0.5f;
	L.HouseR = HouseOffset + L.HW * 0.5f;
	L.Left = L.HouseL - FMath::Max(Side, P->MinMargin);
	L.Right = L.HouseR + FMath::Max(Side, P->MinMargin);
	if (Pad > 0.f)
	{
		if (bParkingOnRight) L.Right = L.HouseR + Pad; else L.Left = L.HouseL - Pad;
	}
	L.HouseFront = -HouseSetback;
	L.HouseBack = -HouseSetback - L.HD;
	L.Back = L.HouseBack - FMath::Max(BackM, P->MinMargin);
	return L;
}

FVector4 ADoborokuHouseLot::GetLotRect() const
{
	const FLayout L = ComputeLayout();
	return FVector4(L.Back, 0.f, L.Left, L.Right);
}

void ADoborokuHouseLot::AddFlat(UInstancedStaticMeshComponent* ISM, float X0, float X1, float Y0, float Y1, float Z) const
{
	if (!ISM || !ISM->GetStaticMesh() || !ISM->IsVisible() || X1 - X0 < 1.f || Y1 - Y0 < 1.f) return;
	const FVector Size = ISM->GetStaticMesh()->GetBoundingBox().GetSize();
	const FVector S((X1 - X0) / FMath::Max(Size.X, 1.f), (Y1 - Y0) / FMath::Max(Size.Y, 1.f), 1.f);
	ISM->AddInstance(FTransform(FRotator::ZeroRotator, FVector((X0 + X1) * 0.5f, (Y0 + Y1) * 0.5f, Z), S));
}

void ADoborokuHouseLot::OnConstruction(const FTransform& Transform)
{
	Super::OnConstruction(Transform);
	const UDoborokuLotPreset* P = Preset ? Preset.Get() : GetDefault<UDoborokuLotPreset>();
	UStaticMesh* Ground = P->GroundMesh ? P->GroundMesh.Get() : FallbackPlane();
	Setup(BaseISM, Ground, P->BaseMaterial);
	Setup(GardenISM, Ground, P->GardenMaterial);
	Setup(ParkingISM, Ground, P->ParkingMaterial);
	Setup(EntranceISM, P->EntranceMesh ? P->EntranceMesh.Get() : Ground, P->EntranceMaterial);
	Setup(FenceISM, P->FenceMesh, P->FenceMaterial);
	for (int32 i = 0; i < ShrubISMs.Num(); ++i)
	{
		const bool bUse = P->Shrubs.IsValidIndex(i) && P->Shrubs[i].Mesh;
		Setup(ShrubISMs[i], bUse ? P->Shrubs[i].Mesh.Get() : nullptr, bUse ? P->Shrubs[i].Material.Get() : nullptr);
	}

	const FLayout L = ComputeLayout();
	LotWidth = L.Right - L.Left;
	LotDepth = -L.Back;
	const bool bRight = bParkingOnRight;
	const bool bSidePark = L.Parking == ELotParking::Side || L.Parking == ELotParking::SideDouble;

	// ---- base: the whole lot ----
	AddFlat(BaseISM, L.Back, 0.f, L.Left, L.Right, 2.f);

	// ---- parking pad ----
	float PX0 = 0, PX1 = 0, PY0 = 0, PY1 = 0;
	if (bSidePark)
	{
		const float W = P->ParkingWidth * (L.Parking == ELotParking::SideDouble ? 2.f : 1.f);
		PX0 = FMath::Max(-P->ParkingDepth, L.Back); PX1 = 0.f;
		if (bRight) { PY0 = L.HouseR + P->ParkingGap; PY1 = PY0 + W; }
		else        { PY1 = L.HouseL - P->ParkingGap; PY0 = PY1 - W; }
	}
	else if (L.Parking == ELotParking::Front)
	{
		PX0 = -P->ParkingDepth; PX1 = 0.f;
		if (bRight) { PY0 = HouseOffset + P->EntranceWidth * 0.5f + 100.f; PY1 = PY0 + P->ParkingWidth; }
		else        { PY1 = HouseOffset - P->EntranceWidth * 0.5f - 100.f; PY0 = PY1 - P->ParkingWidth; }
	}
	const bool bHasPark = PY1 > PY0;
	ParkingCenter = bHasPark ? GetActorTransform().TransformPosition(FVector((PX0 + PX1) * 0.5f, (PY0 + PY1) * 0.5f, 5.f)) : FVector::ZeroVector;
	if (bHasPark) AddFlat(ParkingISM, PX0, PX1, PY0, PY1, 5.f);

	// ---- gardens: they run to the lot edge, so the lot reads as ground, not as a frame ----
	const float G = 60.f;
	const bool bGardenLeft = !(bSidePark && !bRight);    // side without the parking pad
	if (L.Garden == ELotGarden::Standard)
	{
		if (bGardenLeft) AddFlat(GardenISM, L.Back, 0.f, L.Left, L.HouseL - G, 4.f);
		if (!bSidePark || !bGardenLeft) AddFlat(GardenISM, L.Back, 0.f, L.HouseR + G, L.Right, 4.f);
		if (HouseSetback >= 500.f)
		{
			const float E = P->EntranceWidth * 0.5f + G;
			// front yard on the side of the entrance away from a front parking pad
			if (L.Parking != ELotParking::Front || bRight) AddFlat(GardenISM, L.HouseFront + G, 0.f, L.HouseL, HouseOffset - E, 4.f);
			if (L.Parking != ELotParking::Front || !bRight) AddFlat(GardenISM, L.HouseFront + G, 0.f, HouseOffset + E, L.HouseR, 4.f);
		}
	}
	if (L.Garden == ELotGarden::Standard || L.Garden == ELotGarden::Small)
	{
		float Y0 = L.Left, Y1 = L.Right;
		if (bHasPark && PX0 < L.HouseBack - G) { if (bRight) Y1 = PY0 - G; else Y0 = PY1 + G; }
		AddFlat(GardenISM, L.Back, L.HouseBack - G, Y0, Y1, 4.f);
	}

	// ---- entrance path and the access across the sidewalk ----
	const float EZ = 7.f;
	const float AZ = (AccessTopZ != 0.f ? AccessTopZ - GetActorLocation().Z : 14.f) + 2.f;
	if (bEntrance && HouseSetback >= 120.f)
		AddFlat(EntranceISM, L.HouseFront, 0.f, HouseOffset - P->EntranceWidth * 0.5f, HouseOffset + P->EntranceWidth * 0.5f, EZ);
	if (bAccess && P->AccessLength > 0.f)
	{
		if (bHasPark) AddFlat(ParkingISM, 0.f, P->AccessLength, PY0, PY1, AZ);
		else if (bEntrance) AddFlat(EntranceISM, 0.f, P->AccessLength, HouseOffset - P->EntranceWidth * 0.5f, HouseOffset + P->EntranceWidth * 0.5f, AZ);
	}

	// ---- fence segments along the chosen edges ----
	if (FenceISM->GetStaticMesh() && FenceISM->IsVisible())
	{
		const float Seg = FenceISM->GetStaticMesh()->GetBoundingBox().GetSize().Y * P->FenceScale;
		auto Run = [&](FVector A, FVector B)
		{
			const float Len = FVector::Dist(A, B);
			const int32 N = FMath::FloorToInt(Len / FMath::Max(Seg, 1.f));
			if (N <= 0) return;
			const FVector D = (B - A).GetSafeNormal();
			const float Yaw = FMath::RadiansToDegrees(FMath::Atan2(D.Y, D.X)) - 90.f;   // local Y along the edge
			const FVector Start = A + D * (Len - N * Seg) * 0.5f;
			for (int32 i = 0; i < N; ++i)
				FenceISM->AddInstance(FTransform(FRotator(0.f, Yaw, 0.f), Start + D * Seg * (i + 0.5f), FVector(P->FenceScale)));
		};
		const float FrontStop = -FMath::Min(HouseSetback, 300.f);   // leave the front open
		if (bFenceLeft && !(bSidePark && !bRight)) Run(FVector(L.Back, L.Left, 0), FVector(FrontStop, L.Left, 0));
		if (bFenceRight && !(bSidePark && bRight)) Run(FVector(L.Back, L.Right, 0), FVector(FrontStop, L.Right, 0));
		if (bFenceBack) Run(FVector(L.Back, L.Left, 0), FVector(L.Back, L.Right, 0));
	}

	// ---- shrubs at garden corners (deterministic per Seed) ----
	const int32 Want = ShrubCount >= 0 ? ShrubCount : P->ShrubCount;
	int32 Kinds = 0;
	for (const TObjectPtr<UInstancedStaticMeshComponent>& C : ShrubISMs) if (C && C->GetStaticMesh() && C->IsVisible()) ++Kinds;
	if (Want > 0 && Kinds > 0)
	{
		TArray<FVector2D> Spots;
		const float I = 260.f;
		if (bGardenLeft && L.HouseL - L.Left > 2 * I) { Spots.Add({L.Back + I, L.Left + I}); Spots.Add({-I, L.Left + I}); }
		if ((!bSidePark || !bGardenLeft) && L.Right - L.HouseR > 2 * I) { Spots.Add({L.Back + I, L.Right - I}); Spots.Add({-I, L.Right - I}); }
		if (L.HouseBack - L.Back > 2 * I) { Spots.Add({L.Back + I, HouseOffset - L.HW * 0.3f}); Spots.Add({L.Back + I, HouseOffset + L.HW * 0.3f}); }
		if (HouseSetback > 2 * I) { Spots.Add({-I, L.HouseL + I}); }
		FRandomStream R(Seed);
		for (int32 i = Spots.Num() - 1; i > 0; --i) Spots.Swap(i, R.RandRange(0, i));
		int32 k = 0;
		for (int32 i = 0; i < FMath::Min(Want, Spots.Num()); ++i)
		{
			while (!ShrubISMs[k % ShrubISMs.Num()]->IsVisible()) ++k;
			const int32 Kind = k % ShrubISMs.Num(); ++k;
			const FLotShrub& S = P->Shrubs[Kind];
			const float Sc = R.FRandRange(S.MinScale, S.MaxScale);
			ShrubISMs[Kind]->AddInstance(FTransform(FRotator(0.f, R.FRandRange(0.f, 360.f), 0.f), FVector(Spots[i].X, Spots[i].Y, 0.f), FVector(Sc)));
		}
	}
}

void ADoborokuHouseLot::FitToHouse()
{
	if (!House) return;
	Modify();
	float W = 0, D = 0;
	HouseWidth = 0.f; HouseDepth = 0.f;
	ReadHouseFootprint(W, D);
	HouseWidth = W; HouseDepth = D;
	const FVector Local = GetActorTransform().InverseTransformPosition(House->GetActorLocation());
	HouseSetback = FMath::Max(0.f, -Local.X - D * 0.5f);
	HouseOffset = Local.Y;
#if WITH_EDITOR
	RerunConstructionScripts();
#else
	OnConstruction(GetActorTransform()); // RerunConstructionScripts is editor-only
#endif
}

void ADoborokuHouseLot::SnapHouseToLot()
{
	if (!House) return;
	float W = 0, D = 0;
	ReadHouseFootprint(W, D);
	House->Modify();
	const FVector Loc = GetActorTransform().TransformPosition(FVector(-HouseSetback - D * 0.5f, HouseOffset, 0.f));
	House->SetActorLocationAndRotation(Loc, FRotator(0.f, GetActorRotation().Yaw + HouseYawOffset, 0.f));
}

void ADoborokuHouseLot::Rebuild()
{
#if WITH_EDITOR
	RerunConstructionScripts();
#else
	OnConstruction(GetActorTransform()); // RerunConstructionScripts is editor-only
#endif
}
