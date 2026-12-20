#include "DoborokuFirstPersonSettings.h"

#include "Engine/GameInstance.h"
#include "Engine/World.h"
#include "Kismet/GameplayStatics.h"

void UDoborokuFirstPersonSettings::Initialize(FSubsystemCollectionBase& Collection)
{
	Super::Initialize(Collection);
	WorldHandle = FWorldDelegates::OnWorldInitializedActors.AddUObject(this, &UDoborokuFirstPersonSettings::OnWorldActorsInitialized);
}

void UDoborokuFirstPersonSettings::Deinitialize()
{
	FWorldDelegates::OnWorldInitializedActors.Remove(WorldHandle);
	Super::Deinitialize();
}

UDoborokuFirstPersonSettings* UDoborokuFirstPersonSettings::Get(const UObject* WorldContextObject)
{
	const UGameInstance* GI = UGameplayStatics::GetGameInstance(WorldContextObject);
	return GI ? GI->GetSubsystem<UDoborokuFirstPersonSettings>() : nullptr;
}

void UDoborokuFirstPersonSettings::OnWorldActorsInitialized(const FActorsInitializedParams& Params)
{
	// runs before any BeginPlay, i.e. before RestoreGameAfterMinigame clears bHasSavedGame
	UWorld* W = Params.World;
	if (!W || W->GetGameInstance() != GetGameInstance() || !W->GetMapName().Contains(TEXT("Doboroku_Main"))) return;
	bool bRestoring = false;
	if (const FBoolProperty* P = FindFProperty<FBoolProperty>(GetGameInstance()->GetClass(), TEXT("bHasSavedGame")))
		bRestoring = P->GetPropertyValue_InContainer(GetGameInstance());
	if (!bRestoring) ResetAll();
}
