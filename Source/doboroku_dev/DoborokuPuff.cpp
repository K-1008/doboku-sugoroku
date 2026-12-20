#include "DoborokuPuff.h"

#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Materials/MaterialInterface.h"

ADoborokuPuff::ADoborokuPuff()
{
	PrimaryActorTick.bCanEverTick = true;
	Mesh = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Mesh"));
	RootComponent = Mesh;
	Mesh->SetMobility(EComponentMobility::Movable);
	Mesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Mesh->SetCastShadow(false);
	Mesh->SetCanEverAffectNavigation(false);
}

ADoborokuPuff* ADoborokuPuff::Spawn(UWorld* World, const FVector& At, float InSize, const FLinearColor& Color, float InLife, float InRise, float InPeak)
{
	if (!World) return nullptr;
	static TWeakObjectPtr<UStaticMesh> Sphere;
	static TWeakObjectPtr<UMaterialInterface> Mat;
	if (!Sphere.IsValid()) Sphere = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Sphere.Sphere"));
	if (!Mat.IsValid()) Mat = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Doboroku/Map/Disaster/M_DustPuff.M_DustPuff"));
	if (!Sphere.IsValid() || !Mat.IsValid()) return nullptr;
	FActorSpawnParameters P;
	P.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
	P.ObjectFlags |= RF_Transient;
	ADoborokuPuff* A = World->SpawnActor<ADoborokuPuff>(At, FRotator(0.f, FMath::FRandRange(0.f, 360.f), 0.f), P);
	if (!A) return nullptr;
	A->Mesh->SetStaticMesh(Sphere.Get());
	A->MID = A->Mesh->CreateDynamicMaterialInstance(0, Mat.Get());
	if (A->MID)
	{
		A->MID->SetScalarParameterValue(TEXT("Fade"), 0.f);
		A->MID->SetVectorParameterValue(TEXT("DustColor"), Color);
	}
	A->Size = InSize;
	A->Life = FMath::Max(InLife, 0.1f);
	A->Rise = InRise;
	A->Peak = InPeak;
	A->SetActorScale3D(FVector(InSize * 0.005f));
	return A;
}

void ADoborokuPuff::Burst(UWorld* World, const FVector& Center, float Radius, int32 Count, float InSize, const FLinearColor& Color, float InLife, float InRise)
{
	for (int32 I = 0; I < Count; ++I)
	{
		const float Ang = (I + FMath::FRandRange(-0.3f, 0.3f)) * 2.f * PI / FMath::Max(Count, 1);
		const FVector Off(FMath::Cos(Ang) * Radius * FMath::FRandRange(0.7f, 1.1f), FMath::Sin(Ang) * Radius * FMath::FRandRange(0.7f, 1.1f), FMath::FRandRange(0.f, 150.f));
		Spawn(World, Center + Off, InSize * FMath::FRandRange(0.75f, 1.25f), Color, InLife * FMath::FRandRange(0.85f, 1.2f), InRise, 0.7f);
	}
}

void ADoborokuPuff::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	Age += DeltaSeconds;
	const float T = Age / Life;
	if (T >= 1.f) { Destroy(); return; }
	// swell fast, drift, fade out (the sphere mesh is 100 across: scale = diameter / 100)
	SetActorScale3D(FVector(Size * (0.5f + 1.3f * FMath::Sqrt(T)) / 100.f));
	AddActorWorldOffset(FVector(0.f, 0.f, Rise * DeltaSeconds));
	if (MID) MID->SetScalarParameterValue(TEXT("Fade"), Peak * FMath::Min(1.f, T * 8.f) * FMath::Pow(1.f - T, 1.4f));
}
