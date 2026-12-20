#include "DoborokuGlowFx.h"

#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Materials/MaterialInterface.h"

namespace
{
	UMaterialInterface* GlowMat(bool bShell)
	{
		static TWeakObjectPtr<UMaterialInterface> Shell, Spark;
		TWeakObjectPtr<UMaterialInterface>& M = bShell ? Shell : Spark;
		if (!M.IsValid())
			M = LoadObject<UMaterialInterface>(nullptr, bShell ? TEXT("/Game/Doboroku/Map/Materials/Fx/M_GlowShell.M_GlowShell")
				: TEXT("/Game/Doboroku/Map/Materials/Fx/M_GlowSpark.M_GlowSpark"));
		return M.Get();
	}

	// margin of the rim shell outside the mesh, in the mesh's own units
	constexpr float ShellMargin = 45.f;
}

void FDoborokuMeshGlow::Begin(const TArray<AActor*>& Actors, const FLinearColor& Color)
{
	TArray<UStaticMeshComponent*> All;
	for (AActor* A : Actors)
	{
		if (!A) continue;
		TArray<UStaticMeshComponent*> Comps;
		A->GetComponents(Comps);
		for (UStaticMeshComponent* C : Comps)
			if (C && C->IsVisible() && C->GetStaticMesh()) All.Add(C);
	}
	BeginComponents(All, Color);
}

void FDoborokuMeshGlow::BeginComponents(const TArray<UStaticMeshComponent*>& Comps, const FLinearColor& Color)
{
	End();
	UMaterialInterface* ShellMat = GlowMat(true);
	for (UStaticMeshComponent* C : Comps)
	{
		if (!C || !C->GetStaticMesh() || !C->GetOwner()) continue;
		Box += C->Bounds.GetBox();
		for (int32 I = 0; I < C->GetNumMaterials(); ++I)
		{
			UMaterialInterface* M = C->GetMaterial(I);
			float B = 0.f;
			if (!M || !M->GetScalarParameterValue(FHashedMaterialParameterInfo(TEXT("Brightness")), B)) continue;
			FEntry E;
			E.Comp = C; E.Slot = I; E.Original = M; E.Base = B;
			UMaterialInstanceDynamic* MID = UMaterialInstanceDynamic::Create(M, C->GetOwner());
			E.MID = MID;
			C->SetMaterial(I, MID);
			Entries.Add(E);
		}
		if (!ShellMat) continue;
		UStaticMeshComponent* S = NewObject<UStaticMeshComponent>(C->GetOwner(), NAME_None, RF_Transient);
		S->SetMobility(EComponentMobility::Movable);
		S->SetStaticMesh(C->GetStaticMesh());
		S->SetForceDisableNanite(true);   // additive material: Nanite can't draw it
		S->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		S->SetCastShadow(false);
		S->SetCanEverAffectNavigation(false);
		S->SetupAttachment(C);
		const FBox LB = C->GetStaticMesh()->GetBoundingBox();
		const FVector Ext = LB.GetSize().ComponentMax(FVector(1.f));
		const FVector Scale(1.f + 2.f * ShellMargin / Ext.X, 1.f + 2.f * ShellMargin / Ext.Y, 1.f + 2.f * ShellMargin / Ext.Z);
		S->SetRelativeTransform(FTransform(FQuat::Identity, LB.GetCenter() * (FVector::OneVector - Scale), Scale));
		UMaterialInstanceDynamic* SM = UMaterialInstanceDynamic::Create(ShellMat, C->GetOwner());
		SM->SetVectorParameterValue(TEXT("Color"), Color);
		SM->SetScalarParameterValue(TEXT("Alpha"), 0.f);
		for (int32 I = 0; I < S->GetNumMaterials(); ++I) S->SetMaterial(I, SM);
		S->RegisterComponent();
		FShell Sh; Sh.Comp = S; Sh.MID = SM;
		Shells.Add(Sh);
	}
}

void FDoborokuMeshGlow::Set(float Amount, float BrightBoost)
{
	Amount = FMath::Clamp(Amount, 0.f, 1.f);
	for (FEntry& E : Entries)
		if (UMaterialInstanceDynamic* M = E.MID.Get()) M->SetScalarParameterValue(TEXT("Brightness"), E.Base * (1.f + (BrightBoost - 1.f) * Amount));
	for (FShell& S : Shells)
	{
		if (UMaterialInstanceDynamic* M = S.MID.Get()) M->SetScalarParameterValue(TEXT("Alpha"), Amount);
		if (UStaticMeshComponent* C = S.Comp.Get()) C->SetVisibility(Amount > 0.001f);
	}
}

void FDoborokuMeshGlow::End()
{
	for (const FEntry& E : Entries)
		if (UStaticMeshComponent* C = E.Comp.Get())
			if (E.Original.IsValid()) C->SetMaterial(E.Slot, E.Original.Get());
	for (const FShell& S : Shells)
		if (UStaticMeshComponent* C = S.Comp.Get()) C->DestroyComponent();
	Entries.Reset();
	Shells.Reset();
	Box = FBox(ForceInit);
}

FBox FDoborokuMeshGlow::Bounds() const { return Box; }

// ---------------------------------------------------------------------------------------------------------------------

ADoborokuSparkle::ADoborokuSparkle()
{
	PrimaryActorTick.bCanEverTick = true;
	Mesh = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Mesh"));
	RootComponent = Mesh;
	Mesh->SetMobility(EComponentMobility::Movable);
	Mesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Mesh->SetCastShadow(false);
	Mesh->SetCanEverAffectNavigation(false);
}

ADoborokuSparkle* ADoborokuSparkle::Spawn(UWorld* World, const FVector& At, float InSize, const FLinearColor& Color, float InLife, float InRise)
{
	if (!World) return nullptr;
	static TWeakObjectPtr<UStaticMesh> Sphere;
	if (!Sphere.IsValid()) Sphere = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Sphere.Sphere"));
	UMaterialInterface* Mat = GlowMat(false);
	if (!Sphere.IsValid() || !Mat) return nullptr;
	FActorSpawnParameters P;
	P.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
	P.ObjectFlags |= RF_Transient;
	ADoborokuSparkle* A = World->SpawnActor<ADoborokuSparkle>(At, FRotator::ZeroRotator, P);
	if (!A) return nullptr;
	A->Mesh->SetStaticMesh(Sphere.Get());
	A->MID = A->Mesh->CreateDynamicMaterialInstance(0, Mat);
	if (A->MID)
	{
		A->MID->SetVectorParameterValue(TEXT("Color"), Color);
		A->MID->SetScalarParameterValue(TEXT("Alpha"), 0.f);
	}
	A->Size = InSize;
	A->Life = FMath::Max(InLife, 0.1f);
	A->Rise = InRise;
	A->Phase = FMath::FRandRange(0.f, 2.f * PI);
	A->SetActorScale3D(FVector(0.01f));
	return A;
}

void ADoborokuSparkle::Burst(UWorld* World, const FBox& Box, int32 Count, float InSize, const FLinearColor& Color, float InLife, float Spread)
{
	if (!Box.IsValid) return;
	const FVector Mn = Box.Min, Mx = Box.Max;
	for (int32 I = 0; I < Count; ++I)
	{
		const FVector At(FMath::FRandRange(Mn.X, Mx.X), FMath::FRandRange(Mn.Y, Mx.Y), FMath::Lerp(Mn.Z, Mx.Z, FMath::FRandRange(0.15f, 0.8f)));
		if (ADoborokuSparkle* S = Spawn(World, At, InSize * FMath::FRandRange(0.7f, 1.3f), Color, InLife * FMath::FRandRange(0.8f, 1.2f), FMath::FRandRange(350.f, 800.f)))
			S->Delay = FMath::FRandRange(0.f, Spread);
	}
}

void ADoborokuSparkle::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	if (Delay > 0.f) { Delay -= DeltaSeconds; return; }
	Age += DeltaSeconds;
	const float T = Age / Life;
	if (T >= 1.f) { Destroy(); return; }
	// pop in, twinkle, shrink away while rising
	const float Pop = FMath::Min(1.f, T * 6.f);
	const float Twinkle = 0.65f + 0.35f * FMath::Sin(Age * 22.f + Phase);
	SetActorScale3D(FVector(Size * Pop * (1.f - 0.6f * T) / 100.f));
	AddActorWorldOffset(FVector(0.f, 0.f, Rise * DeltaSeconds * (1.f - T)));
	if (MID) MID->SetScalarParameterValue(TEXT("Alpha"), Pop * Twinkle * FMath::Pow(1.f - T, 1.2f));
}
