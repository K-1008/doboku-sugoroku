#include "DoborokuPSOWarmup.h"

#include "Components/SkeletalMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/BlueprintGeneratedClass.h"
#include "Engine/SCS_Node.h"
#include "Engine/SimpleConstructionScript.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/StaticMesh.h"
#include "Materials/MaterialInterface.h"
#include "PipelineStateCache.h"

DEFINE_LOG_CATEGORY_STATIC(LogDoborokuPSO, Log, All);

ADoborokuPSOWarmup::ADoborokuPSOWarmup()
{
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.TickInterval = 0.5f;
	RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
}

int32 ADoborokuPSOWarmup::GetPendingPSOPrecacheCount()
{
	return (int32)PipelineStateCache::NumActivePrecacheRequests();
}

void ADoborokuPSOWarmup::AddMesh(UObject* Mesh, const TArray<UMaterialInterface*>& Materials)
{
	UMeshComponent* C = nullptr;
	if (UStaticMesh* SM = Cast<UStaticMesh>(Mesh))
	{
		UStaticMeshComponent* S = NewObject<UStaticMeshComponent>(this);
		S->SetStaticMesh(SM);
		C = S;
	}
	else if (USkeletalMesh* SK = Cast<USkeletalMesh>(Mesh))
	{
		USkeletalMeshComponent* K = NewObject<USkeletalMeshComponent>(this);
		K->SetSkeletalMeshAsset(SK);
		K->VisibilityBasedAnimTickOption = EVisibilityBasedAnimTickOption::OnlyTickPoseWhenRendered;
		K->PrimaryComponentTick.bStartWithTickEnabled = false;
		C = K;
	}
	if (!C) return;
	for (int32 I = 0; I < Materials.Num(); ++I)
		if (Materials[I]) C->SetMaterial(I, Materials[I]);
	// the spawned originals are movable and cast shadows; the precache request depends on both, so keep them. The
	// component is never drawn: hidden, no collision, at the actor's location.
	C->SetMobility(EComponentMobility::Movable);
	C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	C->SetGenerateOverlapEvents(false);
	C->SetVisibility(false);
	C->SetHiddenInGame(true);
	C->SetupAttachment(RootComponent);
	C->RegisterComponent();   // OnRegister requests the PSOs
	Warm.Add(C);
}

void ADoborokuPSOWarmup::GatherClass(UClass* Cls)
{
	if (!Cls) return;
	TArray<UMeshComponent*> Templates;
	if (const AActor* CDO = Cls->GetDefaultObject<AActor>())
	{
		TInlineComponentArray<UMeshComponent*> Native;
		CDO->GetComponents(Native);
		Templates.Append(Native);
	}
	for (UBlueprintGeneratedClass* BP = Cast<UBlueprintGeneratedClass>(Cls); BP; BP = Cast<UBlueprintGeneratedClass>(BP->GetSuperClass()))
	{
		if (!BP->SimpleConstructionScript) continue;
		for (USCS_Node* N : BP->SimpleConstructionScript->GetAllNodes())
			if (UMeshComponent* M = N ? Cast<UMeshComponent>(N->ComponentTemplate) : nullptr) Templates.Add(M);
	}
	for (UMeshComponent* T : Templates)
	{
		UObject* Mesh = nullptr;
		if (const UStaticMeshComponent* S = Cast<UStaticMeshComponent>(T)) Mesh = S->GetStaticMesh();
		else if (const USkeletalMeshComponent* K = Cast<USkeletalMeshComponent>(T)) Mesh = K->GetSkeletalMeshAsset();
		if (!Mesh) continue;
		TArray<UMaterialInterface*> Mats;
		for (int32 I = 0; I < T->GetNumMaterials(); ++I) Mats.Add(T->GetMaterial(I));
		AddMesh(Mesh, Mats);
	}
}

void ADoborokuPSOWarmup::BeginPlay()
{
	Super::BeginPlay();
	if (GIsEditor)
	{
		// component PSO precaching is off in the editor, so there is nothing to warm up in PIE
		UE_LOG(LogDoborokuPSO, Log, TEXT("PSO warm-up idle in the editor (component precaching only runs in a packaged build)."));
		SetActorTickEnabled(false);
		return;
	}
	for (const FDoborokuPSOWarmupMesh& M : Meshes)
	{
		TArray<UMaterialInterface*> Mats;
		for (UMaterialInterface* Mat : M.Materials) Mats.Add(Mat);
		AddMesh(M.Mesh, Mats);
	}
	for (const TSubclassOf<AActor>& Cls : ActorClasses) GatherClass(Cls);
	UE_LOG(LogDoborokuPSO, Log, TEXT("PSO warm-up: %d components registered, %d precache compiles pending."),
		Warm.Num(), GetPendingPSOPrecacheCount());
}

void ADoborokuPSOWarmup::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	Age += DeltaSeconds;
	const int32 Pending = GetPendingPSOPrecacheCount();
	if (!bLoggedDone && Pending == 0)
	{
		bLoggedDone = true;
		UE_LOG(LogDoborokuPSO, Log, TEXT("PSO precache done %.1f s after the level started."), Age);
	}
	if (Age >= KeepSeconds && Warm.Num() > 0)
	{
		for (UPrimitiveComponent* C : Warm)
			if (C) C->DestroyComponent();
		Warm.Reset();
	}
	if (Warm.Num() == 0 && bLoggedDone) SetActorTickEnabled(false);
}
