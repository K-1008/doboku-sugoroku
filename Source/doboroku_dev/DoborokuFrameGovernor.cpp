#include "DoborokuFrameGovernor.h"
#include "DoborokuPauseMenu.h"

#include "Components/HierarchicalInstancedStaticMeshComponent.h"
#include "Components/PointLightComponent.h"
#include "DynamicRHI.h"
#include "Engine/Engine.h"
#include "Engine/GameInstance.h"
#include "Engine/GameViewportClient.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Kismet/GameplayStatics.h"
#include "Materials/MaterialInterface.h"
#include "Misc/App.h"
#include "Misc/CommandLine.h"
#include "RenderTimer.h"
#include "RHIGlobals.h"
#include "UObject/UObjectIterator.h"

namespace
{
	TWeakObjectPtr<UDoborokuFrameGovernor> GActiveGovernor;
	void SetOverride(const TCHAR* Name, float Value)
	{
		if (IConsoleVariable* V = IConsoleManager::Get().FindConsoleVariable(Name)) V->Set(Value, ECVF_SetByGameOverride);
	}
	void ClearOverride(const TCHAR* Name)
	{
		if (IConsoleVariable* V = IConsoleManager::Get().FindConsoleVariable(Name)) V->Unset(ECVF_SetByGameOverride);
	}
}

UDoborokuFrameGovernor* UDoborokuFrameGovernor::Get(const UObject* WorldContextObject)
{
	const UGameInstance* GI = UGameplayStatics::GetGameInstance(WorldContextObject);
	return GI ? GI->GetSubsystem<UDoborokuFrameGovernor>() : nullptr;
}

UDoborokuFrameGovernor* UDoborokuFrameGovernor::GetActive()
{
	return GActiveGovernor.Get();
}

void UDoborokuFrameGovernor::Initialize(FSubsystemCollectionBase& Collection)
{
	Super::Initialize(Collection);
	if (GIsEditor) return;   // the editor keeps its own frame rate and viewport resolution
	GActiveGovernor = this;
	const TCHAR* Cmd = FCommandLine::Get();
	const bool bLive = FParse::Param(Cmd, TEXT("DoborokuPerfLive"));   // measure with everything below running
	bAutomated = !bLive && (FCString::Strifind(Cmd, TEXT("-DoborokuAutoPlay")) || FParse::Param(Cmd, TEXT("DoborokuBench"))
		|| FCString::Strifind(Cmd, TEXT("-DoborokuPerf=")));
	bPerfBench = !bLive && (FParse::Param(Cmd, TEXT("DoborokuBench")) || FCString::Strifind(Cmd, TEXT("-DoborokuPerf=")));
	MapHandle = FCoreUObjectDelegates::PostLoadMapWithWorld.AddUObject(this, &UDoborokuFrameGovernor::OnMapLoaded);
	LevelHandle = FWorldDelegates::LevelAddedToWorld.AddUObject(this, &UDoborokuFrameGovernor::OnLevelAdded);
	TickHandle = FTSTicker::GetCoreTicker().AddTicker(FTickerDelegate::CreateUObject(this, &UDoborokuFrameGovernor::Tick));
}

void UDoborokuFrameGovernor::Deinitialize()
{
	if (!GIsEditor)
	{
		FTSTicker::GetCoreTicker().RemoveTicker(TickHandle);
		FCoreUObjectDelegates::PostLoadMapWithWorld.Remove(MapHandle);
		FWorldDelegates::LevelAddedToWorld.Remove(LevelHandle);
		ClearOverride(TEXT("r.ScreenPercentage"));
		UpdateSplit(false);
		SetMeasuring(false);
		ClearOverride(TEXT("t.MaxFPS"));
		ClearOverride(TEXT("r.DynamicRes.OperationMode"));
	}
	Super::Deinitialize();
}

void UDoborokuFrameGovernor::SetUserCap(int32 Fps)
{
	UserCap = FMath::Max(0, Fps);
	Update();
}

void UDoborokuFrameGovernor::SetTier(int32 InTier)
{
	if (Tier == InTier || GIsEditor) return;
	Tier = InTier;
	const bool bSplit = bSplitApplied;   // the tiers leave out different things: take the old ones back first
	UpdateSplit(false);
	UpdateSplit(bSplit);
}

void UDoborokuFrameGovernor::SetTierRange(float InMin, float InMax)
{
	MinPercent = InMin;
	MaxPercent = InMax;
	bDynamicOn = false;   // write the new range
	ScalePercent = 0.f;   // start from the tier's own resolution
	ResetResolutionWindow(2);
	TryWait = FirstTryWait;
	FrameBeforeDrop = 0.f;
	NoDropUntil = 0.0;
	if (!GIsEditor) ClearOverride(TEXT("r.ScreenPercentage"));
	Update();
}

void UDoborokuFrameGovernor::OnMapLoaded(UWorld* World)
{
	if (!World || World->GetGameInstance() != GetGameInstance()) return;
	MergedLamps.Reset();   // those of the level that has just been left
	SwappedTrees.Reset();
	ApplyFoliage(World);
	bFoliageDirty = true;   // once more a moment later: right after a load the "no wind" switch did not stick (3 ms on the title)
	ApplyLamps(World);
}

void UDoborokuFrameGovernor::OnLevelAdded(ULevel*, UWorld* World)
{
	if (World && World->GetGameInstance() == GetGameInstance()) bFoliageDirty = true;
}

void UDoborokuFrameGovernor::SetFoliage(float Amount, bool bWind, bool bInSimpleTrees)
{
	if (GIsEditor) return;
	FoliageAmount = FMath::Clamp(Amount, 0.05f, 1.f);
	bFoliageWind = bWind;
	bSimpleTrees = bInSimpleTrees;
	SetOverride(TEXT("foliage.DensityScale"), FoliageAmount);
	// without this the non-Nanite trees keep their wind shader (and the motion vector pass) even with the wind off
	SetOverride(TEXT("r.OptimizedWPO.AffectNonNaniteShaderSelection"), bWind ? 0.f : 1.f);
	const UGameInstance* GI = GetGameInstance();
	ApplyFoliage(GI ? GI->GetWorld() : nullptr);
}

void UDoborokuFrameGovernor::ApplyFoliage(UWorld* World)
{
	if (!World || World->GetGameInstance() != GetGameInstance()) return;
	TArray<UHierarchicalInstancedStaticMeshComponent*> Trees;
	UStaticMesh* Light = nullptr;
	TArray<TObjectPtr<UMaterialInterface>> LightMaterials;
	for (TObjectIterator<UHierarchicalInstancedStaticMeshComponent> It; It; ++It)
	{
		if (It->GetWorld() != World || It->IsTemplate()) continue;
		Trees.Add(*It);
		if (It->GetStaticMesh() && It->GetStaticMesh()->GetFName() == TEXT("SM_Tree_01") && !SwappedTrees.Contains(*It))
		{
			Light = It->GetStaticMesh();
			LightMaterials = It->OverrideMaterials;
		}
	}
	int32 Changed = 0;
	for (UHierarchicalInstancedStaticMeshComponent* C : Trees)
	{
		// Neither tree mesh has LODs. SM_Tree_02 (6224 triangles, 1031 of them) and SM_Tree_01 (2679) share their
		// materials and height, so the light tiers draw every scattered tree as a SM_Tree_01.
		const bool bSwapped = SwappedTrees.Contains(C);
		const bool bHeavy = C->GetStaticMesh() && C->GetStaticMesh()->GetFName() == TEXT("SM_Tree_02");
		if (bSimpleTrees ? (bHeavy && Light) : (bSwapped && HeavyTree))
		{
			if (bHeavy) { HeavyTree = C->GetStaticMesh(); HeavyTreeMaterials = C->OverrideMaterials; }
			C->UnregisterComponent();   // placed foliage is static: its mesh can only be changed while unregistered
			C->SetStaticMesh(bSimpleTrees ? Light : HeavyTree.Get());
			C->OverrideMaterials = bSimpleTrees ? LightMaterials : HeavyTreeMaterials;   // the two meshes order their slots differently
			C->RegisterComponent();
			++Changed;
			if (bSimpleTrees) SwappedTrees.Add(C);
			else SwappedTrees.Remove(C);
		}
		// the instances are only left out of the drawn set: the level data stays, so a higher tier brings them back
		if (!C->bEnableDensityScaling && FoliageAmount < 1.f) C->bEnableDensityScaling = true;
		if (C->bEnableDensityScaling && !FMath::IsNearlyEqual(C->CurrentDensityScaling, FoliageAmount)) { C->UpdateDensityScaling(); ++Changed; }
		C->SetEvaluateWorldPositionOffset(bFoliageWind);
	}
	if (Changed) UE_LOG(LogTemp, Log, TEXT("Doboroku trees: %d of %d groups changed (amount %.2f, light trees %d)"), Changed, Trees.Num(), FoliageAmount, bSimpleTrees ? 1 : 0);
}

void UDoborokuFrameGovernor::SetMergeLamps(bool bMerge)
{
	if (GIsEditor || bMergeLamps == bMerge) return;
	bMergeLamps = bMerge;
	const UGameInstance* GI = GetGameInstance();
	ApplyLamps(GI ? GI->GetWorld() : nullptr);
}

void UDoborokuFrameGovernor::ApplyLamps(UWorld* World)
{
	for (const FLampState& S : MergedLamps)
	{
		if (UPointLightComponent* L = S.Lamp.Get()) { L->SetIntensity(S.Intensity); L->SetVisibility(true); }
	}
	MergedLamps.Reset();
	if (!World || !bMergeLamps || World->GetGameInstance() != GetGameInstance()) return;
	int32 Before = 0, After = 0;
	for (TActorIterator<AActor> It(World); It; ++It)
	{
		TArray<UPointLightComponent*> Lamps;
		It->GetComponents(Lamps);
		Lamps.RemoveAll([](const UPointLightComponent* L)
		{
			return L->CastShadows || !L->IsVisible() || L->Mobility != EComponentMobility::Movable;
		});
		if (Lamps.Num() < 8) continue;
		// only an even row: same lamp again and again
		const UPointLightComponent* First = Lamps[0];
		if (Lamps.ContainsByPredicate([First](const UPointLightComponent* L)
			{ return L->Intensity != First->Intensity || L->AttenuationRadius != First->AttenuationRadius || L->LightColor != First->LightColor; })) continue;
		FBox Row(ForceInit);
		for (const UPointLightComponent* L : Lamps) Row += L->GetComponentLocation();
		const FVector Size = Row.GetSize();
		if (Size.GetMax() / Lamps.Num() > First->AttenuationRadius * 0.15) continue;   // too far apart to stand in for each other
		const int32 Axis = Size.X >= Size.Y ? 0 : 1;
		Lamps.Sort([Axis](const UPointLightComponent& A, const UPointLightComponent& B)
			{ return A.GetComponentLocation()[Axis] < B.GetComponentLocation()[Axis]; });
		const int32 Groups = Lamps.Num() / 3;
		for (int32 G = 0; G < Groups; ++G)
		{
			const int32 From = G * Lamps.Num() / Groups, To = (G + 1) * Lamps.Num() / Groups;
			const int32 Keep = (From + To - 1) / 2;
			for (int32 i = From; i < To; ++i)
			{
				UPointLightComponent* L = Lamps[i];
				MergedLamps.Add({ L, L->Intensity });
				if (i == Keep) L->SetIntensity(L->Intensity * (To - From));
				else L->SetVisibility(false);
			}
		}
		Before += Lamps.Num();
		After += Groups;
	}
	if (Before) UE_LOG(LogTemp, Log, TEXT("Doboroku lamps: %d drawn as %d"), Before, After);
}

void UDoborokuFrameGovernor::SetMeasuring(bool bOn)
{
	if (GIsEditor || bMeasuring == bOn) return;
	bMeasuring = bOn;
	if (bOn) SetOverride(TEXT("r.VSync"), 0.f);
	else ClearOverride(TEXT("r.VSync"));   // back to the player's setting (GameUserSettings)
	Update();
}

bool UDoborokuFrameGovernor::IsSplitScreen(const UWorld* World)
{
	UGameViewportClient* VC = World ? World->GetGameViewport() : nullptr;
	return VC && VC->GetCurrentSplitscreenConfiguration() != ESplitScreenType::None;
}

bool UDoborokuFrameGovernor::IsQuiet() const
{
	static const bool bAssumeFocus = FParse::Param(FCommandLine::Get(), TEXT("DoborokuAssumeFocus"));   // for tests in the background
	return !(bAssumeFocus || FApp::HasFocus()) || UDoborokuPauseMenu::IsMenuOpen(this);
}

float UDoborokuFrameGovernor::WantedCap() const
{
	if (bAutomated || bMeasuring) return 0.f;
	float Cap = static_cast<float>(UserCap);
	if (IsQuiet()) Cap = Cap > 0.f ? FMath::Min(Cap, QuietCap) : QuietCap;
	return Cap;
}

void UDoborokuFrameGovernor::Update()
{
	if (GIsEditor) return;
	const float Cap = WantedCap();
	// compare with the real value too: GameUserSettings writes its own limit over it (SetWithCurrentPriority) whenever
	// the graphics settings are applied
	static IConsoleVariable* MaxFPS = IConsoleManager::Get().FindConsoleVariable(TEXT("t.MaxFPS"));
	if (Cap != AppliedCap || (!bPerfBench && MaxFPS && MaxFPS->GetFloat() != Cap))
	{
		if (Cap != AppliedCap) UE_LOG(LogTemp, Log, TEXT("Doboroku frame cap: %.0f"), Cap);
		AppliedCap = Cap;
		SetOverride(TEXT("t.MaxFPS"), Cap);
	}
	const bool bWantDynamic = GRHISupportsDynamicResolution && !bMeasuring && !bPerfBench && MinPercent < MaxPercent;
	if (bWantDynamic != bDynamicOn)
	{
		bDynamicOn = bWantDynamic;
		if (bWantDynamic)
		{
			SetOverride(TEXT("r.DynamicRes.MinScreenPercentage"), MinPercent);
			SetOverride(TEXT("r.DynamicRes.MaxScreenPercentage"), MaxPercent);
			// slow and coarse on purpose: half a second between changes, ignore anything under 4% of the resolution
			SetOverride(TEXT("r.DynamicRes.HistorySize"), 30.f);
			SetOverride(TEXT("r.DynamicRes.MinResolutionChangePeriod"), 30.f);
			SetOverride(TEXT("r.DynamicRes.ChangePercentageThreshold"), 4.f);
			SetOverride(TEXT("r.DynamicRes.MaxConsecutiveOverBudgetGPUFrameCount"), 6.f);   // a single slow frame is no reason
		}
		SetOverride(TEXT("r.DynamicRes.OperationMode"), bWantDynamic ? 2.f : 0.f);
	}
	const float Budget = UserCap == 30 ? 33.3f : 16.6f;
	if (bWantDynamic && Budget != AppliedBudget)
	{
		AppliedBudget = Budget;
		SetOverride(TEXT("r.DynamicRes.FrameTimeBudget"), Budget);
	}
}

void UDoborokuFrameGovernor::ResetResolutionWindow(int32 Hold)
{
	GpuSum = GpuTime = GameSum = 0.0;
	GpuFrames = SlowWindows = GoodWindows = 0;
	HoldWindows = Hold;
}

void UDoborokuFrameGovernor::SetScale(float Percent, const TCHAR* Why, float Frame)
{
	UE_LOG(LogTemp, Log, TEXT("Doboroku resolution: %.0f%% -> %.0f%% (%s, frame %.1f ms)"), ScalePercent > 0.f ? ScalePercent : MaxPercent, Percent, Why, Frame);
	ScalePercent = Percent >= MaxPercent ? 0.f : Percent;
	if (ScalePercent > 0.f) SetOverride(TEXT("r.ScreenPercentage"), ScalePercent);
	else ClearOverride(TEXT("r.ScreenPercentage"));
	ResetResolutionWindow(2);   // let the change settle first
}

/** The engine's dynamic resolution needs D3D12. Elsewhere this looks at the average frame twice a second:
 *  late for 1.5 s -> one step down; on time for a while -> one step up as a try. On D3D11 the GPU time includes the wait
 *  for the cap / the vertical sync, so the room left over is unknown there: a try that turns out too slow goes back and the
 *  next one waits twice as long, which is what keeps it from going up and down all the time.
 *  Two steps down that do not help mean something else is the slow part: they are taken back and nothing is lowered for a while. */
void UDoborokuFrameGovernor::UpdateResolution(float)
{
	const double Now = FPlatformTime::Seconds();
	const float Dt = LastFrame > 0.0 ? static_cast<float>(Now - LastFrame) : 0.f;
	LastFrame = Now;
	const bool bWant = !GRHISupportsDynamicResolution && !bMeasuring && !bPerfBench && MinPercent < MaxPercent;
	if (!bWant)
	{
		if (ScalePercent > 0.f) { ScalePercent = 0.f; ClearOverride(TEXT("r.ScreenPercentage")); }
		ResetResolutionWindow(2);
		TryWait = FirstTryWait;
		return;
	}
	if (IsQuiet() || Dt > 0.25f)   // the low cap says nothing about the speed, neither does a loading hitch
	{
		ResetResolutionWindow(2);
		FrameBeforeDrop = 0.f;
		return;
	}
	GpuSum += FPlatformTime::ToMilliseconds(RHIGetGPUFrameCycles(0));
	GameSum += FPlatformTime::ToMilliseconds(GGameThreadTime);
	GpuTime += Dt;
	++GpuFrames;
	if (GpuTime < 0.5) return;
	const float Frame = static_cast<float>(GpuTime * 1000.0 / GpuFrames);
	const float Gpu = static_cast<float>(GpuSum / GpuFrames);
	const float Game = static_cast<float>(GameSum / GpuFrames);
	GpuSum = GpuTime = GameSum = 0.0;
	GpuFrames = 0;
	if (HoldWindows > 0) { --HoldWindows; return; }
	const float Budget = UserCap == 30 ? 33.3f : 16.7f;
	const float Current = ScalePercent > 0.f ? ScalePercent : MaxPercent;
	if (FrameBeforeDrop > 0.f)
	{
		const bool bHelped = Frame < FrameBeforeDrop * 0.985f || Frame < Budget * 1.05f;
		FrameBeforeDrop = 0.f;
		UselessDrops = bHelped ? 0 : UselessDrops + 1;   // twice in a row: once can be the camera turning to something heavier
		if (UselessDrops >= 2)
		{
			UselessDrops = 0;
			SetScale(FMath::Min(MaxPercent, Current + 2.f * ResolutionStep), TEXT("lowering did not help"), Frame);
			NoDropUntil = Now + 30.0;
			return;
		}
	}
	const bool bLate = Frame > Budget * 1.05f;
	const bool bGpuBound = Gpu > Budget * 0.98f && Game < Frame * 0.7f;
	SlowWindows = bLate && bGpuBound ? SlowWindows + 1 : 0;
	GoodWindows = bLate ? 0 : GoodWindows + 1;
	if (SlowWindows >= 3 && Current > MinPercent && Now > NoDropUntil)
	{
		const bool bFailedTry = Now < LastTry + 8.0;
		TryWait = bFailedTry ? FMath::Min(TryWait * 2, MaxTryWait) : FirstTryWait;
		FrameBeforeDrop = Frame;
		SetScale(FMath::Max(MinPercent, Current - ResolutionStep), bFailedTry ? TEXT("try failed") : TEXT("GPU too slow"), Frame);
	}
	else if (Current < MaxPercent && (GoodWindows >= TryWait || (GoodWindows >= FirstTryWait / 2 && Gpu < Budget * 0.75f)))
	{
		LastTry = Now;
		SetScale(FMath::Min(MaxPercent, Current + ResolutionStep), TEXT("on time"), Frame);
	}
}

void UDoborokuFrameGovernor::UpdateSplit(bool bSplit)
{
	if (bSplit == bSplitApplied) return;
	bSplitApplied = bSplit;
	// the volumetric clouds are ray marched again for every view (6 of 21 ms in the 4 player race); the sky stays
	if (bSplit && Tier <= 2) SetOverride(TEXT("r.VolumetricCloud"), 0.f);
	else ClearOverride(TEXT("r.VolumetricCloud"));
	// light volume for translucent surfaces, again once per view (0.4 - 0.8 ms); water and effects look the same without
	if (bSplit && Tier <= 1) SetOverride(TEXT("r.TranslucencyLightingVolume"), 0.f);
	else ClearOverride(TEXT("r.TranslucencyLightingVolume"));
	UE_LOG(LogTemp, Log, TEXT("Doboroku split screen: %s"), bSplit ? TEXT("lighter") : TEXT("normal"));
}

bool UDoborokuFrameGovernor::Tick(float DeltaTime)
{
	UpdateResolution(DeltaTime);
	if ((CheckTime += DeltaTime) < 0.1f) return true;
	CheckTime = 0.f;
	Update();
	const UGameInstance* GI = GetGameInstance();
	if (bFoliageDirty)
	{
		bFoliageDirty = false;
		ApplyFoliage(GI ? GI->GetWorld() : nullptr);
	}
	UpdateSplit(GI && IsSplitScreen(GI->GetWorld()));
	return true;
}