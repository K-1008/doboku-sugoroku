#include "DoborokuRainDisaster.h"
#include "DoborokuGameLibrary.h"
#include "DoborokuShowArbiter.h"
#include "DoborokuAudioDirector.h"
#include "DoborokuAudioDirector.h"
#include "DoborokuAmbientTraffic.h"
#include "EngineUtils.h"

#include "Components/TextBlock.h"
#include "Blueprint/UserWidget.h"
#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "Components/LightComponent.h"
#include "Components/SkyLightComponent.h"
#include "Engine/DirectionalLight.h"
#include "Engine/SkyLight.h"
#include "GameFramework/GameStateBase.h"
#include "GameFramework/PlayerController.h"
#include "Kismet/GameplayStatics.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "LandscapeProxy.h"
#include "Engine/StaticMeshActor.h"
#include "Engine/ExponentialHeightFog.h"
#include "Components/ExponentialHeightFogComponent.h"
#include "Materials/MaterialInterface.h"

namespace
{
	// ---- reflection helpers: the rules live in Blueprint classes and user-defined structs ----
	bool GetBoolProp(const UObject* Obj, FName Name, bool& Out)
	{
		if (!Obj) return false;
		if (const FBoolProperty* P = FindFProperty<FBoolProperty>(Obj->GetClass(), Name))
		{
			Out = P->GetPropertyValue_InContainer(Obj);
			return true;
		}
		return false;
	}
	void SetBoolProp(UObject* Obj, FName Name, bool bValue)
	{
		if (!Obj) return;
		if (const FBoolProperty* P = FindFProperty<FBoolProperty>(Obj->GetClass(), Name))
		{
			P->SetPropertyValue_InContainer(Obj, bValue);
		}
	}
	bool GetIntProp(const UObject* Obj, FName Name, int32& Out)
	{
		if (!Obj) return false;
		if (const FIntProperty* P = FindFProperty<FIntProperty>(Obj->GetClass(), Name))
		{
			Out = P->GetPropertyValue_InContainer(Obj);
			return true;
		}
		return false;
	}
	/** A Blueprint "byte"/enum variable (E_DisasterType: 0 = heavy rain, 1 = earthquake). */
	bool GetByteProp(const UObject* Obj, FName Name, int32& Out)
	{
		if (!Obj) return false;
		if (const FByteProperty* P = FindFProperty<FByteProperty>(Obj->GetClass(), Name))
		{
			Out = P->GetPropertyValue_InContainer(Obj);
			return true;
		}
		if (const FEnumProperty* E = FindFProperty<FEnumProperty>(Obj->GetClass(), Name))
		{
			const void* Ptr = E->ContainerPtrToValuePtr<void>(Obj);
			Out = static_cast<int32>(E->GetUnderlyingProperty()->GetSignedIntPropertyValue(Ptr));
			return true;
		}
		return false;
	}
	// Array<UserDefinedStruct>[Index].Field - user-defined struct fields are named "Field_<n>_<GUID>".
	bool GetStructArrayBool(const UObject* Obj, FName ArrayName, int32 Index, const FString& Field, bool& Out)
	{
		if (!Obj) return false;
		const FArrayProperty* AP = FindFProperty<FArrayProperty>(Obj->GetClass(), ArrayName);
		if (!AP) return false;
		const FStructProperty* SP = CastField<FStructProperty>(AP->Inner);
		if (!SP) return false;
		FScriptArrayHelper Helper(AP, AP->ContainerPtrToValuePtr<void>(Obj));
		if (!Helper.IsValidIndex(Index)) return false;
		const uint8* Elem = Helper.GetRawPtr(Index);
		for (TFieldIterator<FProperty> It(SP->Struct); It; ++It)
		{
			const FString N = It->GetName();
			if (N == Field || N.StartsWith(Field + TEXT("_")))
			{
				if (const FBoolProperty* B = CastField<FBoolProperty>(*It))
				{
					Out = B->GetPropertyValue_InContainer(Elem);
					return true;
				}
			}
		}
		return false;
	}
	float Smooth(float A) { A = FMath::Clamp(A, 0.f, 1.f); return A * A * (3.f - 2.f * A); }

	/** Fallen trees in the landslide slide and topple instead of rolling (by mesh: labels do not exist in a packaged game). */
	bool IsTreeActor(const AActor* A)
	{
		const UStaticMeshComponent* C = A ? A->FindComponentByClass<UStaticMeshComponent>() : nullptr;
		return C && C->GetStaticMesh() && C->GetStaticMesh()->GetName().Contains(TEXT("Tree"));
	}

	constexpr int32 NumRainDamages = 4;

	// 災害実装手順書 §15-§19: what the player is told when a damage happens.
	const TCHAR* DamageMain(int32 I)
	{
		switch (I)
		{
		case 0: return TEXT("川があふれた！");
		case 1: return TEXT("町が水びたし！");
		case 2: return TEXT("マンホールから水がふき出した！");
		default: return TEXT("がけがくずれた！");
		}
	}
	const TCHAR* DamageSub(int32 I)
	{
		switch (I)
		{
		case 0: return TEXT("ダムがなかったので、水が{増|ふ}えてしまった！");
		case 1: return TEXT("{堤防|ていぼう}がなかったので、水が入ってきた！");
		// the geyser alone does not say what happened (user 2026-09-25): name the manhole and the backflow
		case 2: return TEXT("川の水が{下水管|げすいかん}を{逆流|ぎゃくりゅう}してきた！\n水門がなかったので、{防|ふせ}げなかった");
		default: return TEXT("{擁壁|ようへき}がなかったので、土がくずれた！");
		}
	}
	// §21: the facility that stopped it is named, so the player learns what it is for.
	const TCHAR* DefendMain(int32 I)
	{
		switch (I)
		{
		case 0: return TEXT("町は{大丈夫|だいじょうぶ}！\nダムが水をためてくれたよ！");
		case 1: return TEXT("町は{大丈夫|だいじょうぶ}！\n{堤防|ていぼう}が水をせき止めたよ！");
		case 2: return TEXT("町は{大丈夫|だいじょうぶ}！\n水門が{逆流|ぎゃくりゅう}を{防|ふせ}いだよ！");
		default: return TEXT("がけは{大丈夫|だいじょうぶ}！\n{擁壁|ようへき}ががけを{支|ささ}えたよ！");
		}
	}
	const TCHAR* RepairMain(int32 I)
	{
		return I == 3 ? TEXT("がけを直した！") : TEXT("水が引いた！");
	}
}

ADoborokuRainDisaster::ADoborokuRainDisaster()
{
	PrimaryActorTick.bCanEverTick = true;
	Root = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
	RootComponent = Root;
	Views.SetNum(NumRainDamages);
	ShownDamage.Init(false, NumRainDamages);
}

#if WITH_EDITOR
void ADoborokuRainDisaster::OnConstruction(const FTransform& Transform)
{
	Super::OnConstruction(Transform);
	HideDamageActorsInEditor();
}

void ADoborokuRainDisaster::HideDamageActorsInEditor()
{
	for (const FDoborokuDamageView& V : Views)
	{
		for (AActor* A : V.Actors)
		{
			if (A && !A->IsTemporarilyHiddenInEditor()) A->SetIsTemporarilyHiddenInEditor(true);
		}
	}
	if (RainActor && !RainActor->IsTemporarilyHiddenInEditor()) RainActor->SetIsTemporarilyHiddenInEditor(true);
}
#endif

void ADoborokuRainDisaster::BeginPlay()
{
	Super::BeginPlay();
	Views.SetNum(NumRainDamages);
	ShownDamage.Init(false, NumRainDamages);

	// remember where each damage actor really sits, then hide them all
	for (const FDoborokuDamageView& V : Views)
	{
		for (AActor* A : V.Actors)
		{
			if (!A) continue;
			RestLocations.Add(A, A->GetActorLocation());
			RestScales.Add(A, A->GetActorScale3D());
			RestRotations.Add(A, A->GetActorRotation());
			DoborokuShows::SetHidden(A, true);
		}
	}
	if (LandslideDebris)
		if (UStaticMeshComponent* C = LandslideDebris->FindComponentByClass<UStaticMeshComponent>())
			DebrisMID = C->CreateAndSetMaterialInstanceDynamic(0);
	if (DebrisMID) DebrisBrightness = DebrisMID->K2_GetScalarParameterValue(TEXT("Brightness"));
	if (RainActor)
	{
		DoborokuShows::SetHidden(RainActor, true);   // only on screen while it rains (was drawn in an ejected PIE view)
		RainBaseScale = RainActor->GetActorScale3D();
		if (UStaticMeshComponent* C = RainActor->FindComponentByClass<UStaticMeshComponent>())
		{
			RainMID = C->CreateAndSetMaterialInstanceDynamic(0);
			// a second, near curtain of big fast drops right round the camera: depth, and the "downpour" feel
			FActorSpawnParameters NP;
			NP.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
			NP.ObjectFlags |= RF_Transient;
			RainNear = GetWorld()->SpawnActor<AStaticMeshActor>(RainActor->GetActorLocation(), FRotator::ZeroRotator, NP);
			if (RainNear)
			{
				RainNear->SetMobility(EComponentMobility::Movable);
				UStaticMeshComponent* NC = RainNear->GetStaticMeshComponent();
				NC->SetStaticMesh(C->GetStaticMesh());
				NC->SetCollisionEnabled(ECollisionEnabled::NoCollision);
				NC->SetCastShadow(false);
				RainNearMID = NC->CreateDynamicMaterialInstance(0, C->GetMaterial(0));
				if (RainNearMID)
				{
					RainNearMID->SetScalarParameterValue(TEXT("ColScale"), 0.5f);
					RainNearMID->SetScalarParameterValue(TEXT("Density"), 0.3f);
					RainNearMID->SetScalarParameterValue(TEXT("Speed"), 5.2f);
					RainNearMID->SetScalarParameterValue(TEXT("Opacity"), 0.3f);
				}
				DoborokuShows::SetHidden(RainNear, true);
			}
		}
	}
	if (const AExponentialHeightFog* Fog = Cast<AExponentialHeightFog>(FogActor))
		FogRest = Fog->GetComponent()->FogDensity;
	// flood / sewer water: dynamic instances for Reveal, MaxAcross and sky dimming
	for (const int32 I : { 0, CityIndex, SewerIndex })
	{
		if (!Views.IsValidIndex(I)) continue;
		for (AActor* A : Views[I].Actors)
		{
			UStaticMeshComponent* C = A ? A->FindComponentByClass<UStaticMeshComponent>() : nullptr;
			UMaterialInterface* Mat = C ? C->GetMaterial(0) : nullptr;
			float Dummy = 0.f;
			if (!Mat || !Mat->GetScalarParameterValue(FHashedMaterialParameterInfo(TEXT("Reveal")), Dummy)) continue;
			UMaterialInstanceDynamic* M = C->CreateAndSetMaterialInstanceDynamic(0);
			if (!M) continue;
			FloodMIDs.Add(A, M);
			DimBrightness.Add(M, M->K2_GetScalarParameterValue(TEXT("Brightness")));
			if (I == CityIndex) CityMID = M;
			FloodOpacity.Add(M, M->K2_GetScalarParameterValue(TEXT("Opacity")));
		}
	}
	for (AActor* L : SewerManholes) if (L) LidRest.Add(L, L->GetActorTransform());
	BuildCityDebris();
	for (int32 I = 0; I < NumRainDamages; ++I) ApplyDamageVisual(I, false);

	if (const ADirectionalLight* D = Cast<ADirectionalLight>(SunLight)) SunRest = D->GetLightComponent()->Intensity;
	if (const ASkyLight* S = Cast<ASkyLight>(SkyLightActor)) SkyRest = S->GetLightComponent()->Intensity;
	SetBlocking(false);

	FActorSpawnParameters P;
	P.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
	ViewCamera = GetWorld()->SpawnActor<ACameraActor>(GetActorLocation(), FRotator::ZeroRotator, P);
	if (ViewCamera && ViewCamera->GetCameraComponent())
	{
		ViewCamera->GetCameraComponent()->bConstrainAspectRatio = false;
	}
}

void ADoborokuRainDisaster::EndPlay(const EEndPlayReason::Type Reason)
{
	HideMessage();
	ClearPuffs();
	ClearGeysers();
	SetCityExtras(0.f);
	for (FFloatDebris& D : CityDebris) if (D.Actor.IsValid()) D.Actor->Destroy();
	CityDebris.Reset();
	SetRain(false);
	SkyAlpha = 0.f;
	if (AExponentialHeightFog* Fog = Cast<AExponentialHeightFog>(FogActor))
		if (FogRest > 0.f) Fog->GetComponent()->SetFogDensity(FogRest);
	if (ADirectionalLight* D = Cast<ADirectionalLight>(SunLight))
	{
		if (SunRest > 0.f) D->GetLightComponent()->SetIntensity(SunRest);
	}
	if (ASkyLight* S = Cast<ASkyLight>(SkyLightActor))
	{
		if (SkyRest > 0.f) S->GetLightComponent()->SetIntensity(SkyRest);
	}
	if (Running != ERainSequence::Idle || Queued != ERainSequence::Idle) SetBlocking(false);
	DoborokuShows::Release(this);
	Super::EndPlay(Reason);
}

bool ADoborokuRainDisaster::ReadDamage(int32 Index, bool& bActive) const
{
	const AGameStateBase* GS = GetWorld() ? GetWorld()->GetGameState() : nullptr;
	return GetStructArrayBool(GS, TEXT("DamageStates"), Index, TEXT("IsActive"), bActive);
}

void ADoborokuRainDisaster::ApplyDamageVisual(int32 Index, bool bVisible, float Alpha)
{
	if (!Views.IsValidIndex(Index)) return;
	const FDoborokuDamageView& V = Views[Index];
	const bool bNarrow = Index == 0 && bVisible && IsLeveeBuilt();
	for (AActor* A : V.Actors)
	{
		if (!A) continue;
		DoborokuShows::SetHidden(A, !bVisible);
		if (TObjectPtr<UMaterialInstanceDynamic>* FM = FloodMIDs.Find(A))
		{
			// the river flood stays inside the levee line once the levee is built; the sewer pool spreads from its manhole
			(*FM)->SetScalarParameterValue(TEXT("MaxAcross"), bNarrow ? LeveeMaxAcross : 99.f);
			// (urban flooding: the flooded radius around the breach, in UU)
			(*FM)->SetScalarParameterValue(TEXT("Reveal"), !bVisible ? 0.f : (Index == SewerIndex ? FMath::Clamp(Alpha, 0.f, 1.f)
				: Index == CityIndex ? CityFloodRadius * FMath::Clamp(Alpha, 0.f, 1.f) : 1.1f));
			// the river water thins out as it drains (the surge front covers the way in)
			if (const float* Op = FloodOpacity.Find(*FM))
				(*FM)->SetScalarParameterValue(TEXT("Opacity"), *Op * ((Index == SewerIndex || Index == CityIndex) ? 1.f : FMath::Clamp(Alpha * 2.2f, 0.f, 1.f)));
		}
		else if (const FVector* S = RestScales.Find(A))
		{
			// with the levee built the river still rises (only the dam stops that), but it no longer spills into town
			A->SetActorScale3D(bNarrow ? FVector(S->X, FMath::Min(S->Y, LeveeFloodWidthScale), S->Z) : *S);
		}
		if (Index == LandslideIndex && A == LandslideDebris)
		{
			// the debris never moves: it is revealed down the slope (and retreats up it when repaired)
			SetDebrisReveal(bVisible ? 1.1f * FMath::Clamp(Alpha, 0.f, 1.f) : 0.f, -1.f);
			continue;
		}
		if (const FRotator* R = RestRotations.Find(A)) A->SetActorRotation(*R);
		if (const FVector* Rest = RestLocations.Find(A))
		{
			// water wells up from below while it appears, and sinks back while it drains
			A->SetActorLocation(*Rest - FVector(0.f, 0.f, V.RiseHeight * (1.f - FMath::Clamp(Alpha, 0.f, 1.f))));
		}
	}
	if (Index == SewerIndex && !bLidAnimating) SetLidDisplaced(bVisible);
	if (Index == CityIndex) SetCityExtras(bVisible ? CityFloodRadius * FMath::Clamp(Alpha, 0.f, 1.f) : 0.f);
}

/** Was the rain / landslide damage at Index stopped by its own facility (dam, levee, water gate, retaining wall)?
 *  false = a grade-up's one-time defence did it. */
static bool RDDefenderBuilt(const UObject* GS, int32 Index)
{
	bool b = false;
	switch (Index)
	{
	case 0: return GetStructArrayBool(GS, TEXT("MajorConstructionStates"), 4, TEXT("IsBuilt"), b) && b;      // dam
	case 1: return GetStructArrayBool(GS, TEXT("MajorConstructionStates"), 1, TEXT("IsBuilt"), b) && b;      // levee
	case 2: return GetStructArrayBool(GS, TEXT("DisasterPreventionStates"), 2, TEXT("IsBuilt"), b) && b;     // water gate
	case 3: return GetStructArrayBool(GS, TEXT("DisasterPreventionStates"), 3, TEXT("IsBuilt"), b) && b;     // retaining wall
	default: return true;
	}
}

bool ADoborokuRainDisaster::IsLeveeBuilt() const
{
	bool bBuilt = false;
	const AGameStateBase* GS = GetWorld() ? GetWorld()->GetGameState() : nullptr;
	return GetStructArrayBool(GS, TEXT("MajorConstructionStates"), LeveeMajorIndex, TEXT("IsBuilt"), bBuilt) && bBuilt;
}

bool ADoborokuRainDisaster::IsOtherwiseBlocked() const
{
	// ignores every queued map show (not just this one) and waits for the shared show slot — see DoborokuShowArbiter.h
	return !DoborokuShows::IsSlotFree(this) || DoborokuShows::IsTurnBlockedIgnoringShows(GetWorld());
}

void ADoborokuRainDisaster::SetBlocking(bool bOn) const
{
	SetBoolProp(GetWorld() ? GetWorld()->GetGameState() : nullptr, TEXT("bRainEventBlocking"), bOn);
}

void ADoborokuRainDisaster::QueueSequence(ERainSequence Seq, int32 DamageIndex)
{
	Queued = Seq;
	QueuedIndex = DamageIndex;
	SetBlocking(true);
}

void ADoborokuRainDisaster::Tick(float DeltaSeconds)
{
#if WITH_EDITOR
	if (!GetWorld() || !GetWorld()->IsGameWorld())
	{
		if (!bEditorHideDone) { bEditorHideDone = true; HideDamageActorsInEditor(); }
		return;
	}
#endif
	Super::Tick(DeltaSeconds);
	DoborokuShows::TickBeforeGameState(this);
	TickSky(DeltaSeconds);
	TickPuffs(DeltaSeconds);
	TickCityDebris(DeltaSeconds);

	if (Running != ERainSequence::Idle)
	{
		TickSequence(DeltaSeconds);
		UpdateRainActor();   // after the camera moved this frame
		return;
	}

	const UObject* GS = GetWorld() ? GetWorld()->GetGameState() : nullptr;
	bool bActive0 = false;
	if (!ReadDamage(0, bActive0)) return;   // title screen / rules not initialised yet

	if (!bInitialized)
	{
		// first valid read (new game, or a return from a minigame level): adopt the state with no show
		bInitialized = true;
		for (int32 I = 0; I < NumRainDamages; ++I)
		{
			bool bActive = false;
			ReadDamage(I, bActive);
			ShownDamage[I] = bActive;
			ApplyDamageVisual(I, bActive);
		}
		GetIntProp(GS, TEXT("DisasterEventCount"), LastDisasterCount);
		LastNoDamageSerial = DoborokuShows::GetNoDamageSerial();
		return;
	}

	// a levee finished while the river is still flooded: the water pulls back between the levees
	if (IsLeveeBuilt() != bLastLevee)
	{
		bLastLevee = !bLastLevee;
		if (ShownDamage[0]) ApplyDamageVisual(0, true);
	}

	// a disaster the town survived: the rules report it through the last disaster processed
	if (Queued == ERainSequence::Idle)
	{
		int32 Count = 0;
		if (GetIntProp(GS, TEXT("DisasterEventCount"), Count) && Count != LastDisasterCount)
		{
			LastDisasterCount = Count;
			int32 DamageType = -1, DisasterType = 1;
			bool bDefended = false;
			GetIntProp(GS, TEXT("LastDisasterDamageType"), DamageType);
			GetBoolProp(GS, TEXT("DisasterDefendedScratch"), bDefended);
			GetByteProp(GS, TEXT("LastDisasterType"), DisasterType);
			bLastEventQuake = DisasterType == 1;
			// a landslide is a candidate for the earthquake too: then this actor presents it with shaking instead of rain
			if (bDefended && DisasterType == 0 && DamageType >= 0 && DamageType < NumRainDamages)
			{
				QueueSequence(ERainSequence::Defended, DamageType);
			}
			else if (bDefended && DisasterType == 1 && DamageType == 3)
			{
				QueueSequence(ERainSequence::Defended, DamageType);
				bQueuedQuake = true;
			}
		}
	}

	// heavy rain with nothing left to damage (the quake presenter handles the earthquake case)
	if (Queued == ERainSequence::Idle && DoborokuShows::GetNoDamageSerial() != LastNoDamageSerial)
	{
		LastNoDamageSerial = DoborokuShows::GetNoDamageSerial();
		int32 DisasterType = 1;
		GetByteProp(GS, TEXT("LastDisasterType"), DisasterType);
		if (DisasterType == 0)
		{
			int32 Where = 0;
			for (int32 I = 0; I < NumRainDamages; ++I) { bool bA = false; if (ReadDamage(I, bA) && bA) { Where = I; break; } }
			QueueSequence(ERainSequence::NoDamage, Where);
		}
	}

	// a damage appeared (not prevented) or disappeared (repaired)
	if (Queued == ERainSequence::Idle)
	{
		for (int32 I = 0; I < NumRainDamages; ++I)
		{
			bool bActive = false;
			if (!ReadDamage(I, bActive) || bActive == ShownDamage[I]) continue;
			QueueSequence(bActive ? ERainSequence::Damage : ERainSequence::Repair, I);
			if (bActive && I == 3) bQueuedQuake = bLastEventQuake;   // landslide from an earthquake: no rain
			break;
		}
	}

	// play the queued show once nothing else (piece walking, dice, cell screens, ...) holds the turn
	if (Queued != ERainSequence::Idle && !IsOtherwiseBlocked())
	{
		StartSequence();
	}
}

void ADoborokuRainDisaster::StartSequence()
{
	DoborokuShows::Acquire(this);
	Running = Queued;
	RunningIndex = QueuedIndex;
	bRunningQuake = bQueuedQuake;
	bQueuedQuake = false;
	Queued = ERainSequence::Idle;
	Phase = 0;
	PhaseTime = 0.f;
	bJustEntered = true;
	CameraIn(RunningIndex);
	// a disaster (rain or quake) opens on the whole town; a repair goes straight to the place
	if (Running != ERainSequence::Repair && ViewCamera) { FVector L; FRotator R; DoborokuShows::QuakeOverview(L, R); ViewCamera->SetActorLocationAndRotation(L, R); }
}

void ADoborokuRainDisaster::TickSequence(float Dt)
{
	PhaseTime += Dt;
	auto Next = [this]() { ++Phase; PhaseTime = 0.f; bJustEntered = true; };
	if (!Views.IsValidIndex(RunningIndex)) { EndSequence(); return; }
	const FDoborokuDamageView& V = Views[RunningIndex];

	// phase 0 of every show: the camera blends over to the place the rain will hit
	if (Phase == 0)
	{
		if (PhaseTime < CameraBlendTime) return;
		Next();
	}
	const bool bEnter = bJustEntered;
	bJustEntered = false;

	switch (Running)
	{
	case ERainSequence::Damage:
	case ERainSequence::Defended:
	case ERainSequence::NoDamage:
		if (Phase == 1)
		{
			// the cause is shown before the effect: the sky darkens and it rains, or (earthquake) the ground shakes
			if (bRunningQuake)
			{
				// the whole town shakes first, then the camera flies to the slope
				FVector OL; FRotator OR;
				DoborokuShows::QuakeOverview(OL, OR);
				const float Fly = 1.8f;
				if (bEnter)
				{
					ShowMessage(TEXT("{地震|じしん}が来た！"), TEXT("町中が大きくゆれている"));
					UDoborokuAudioDirector::PlaySE(this, EDoborokuSE::BoardQuake);
				}
				if (ViewCamera && PhaseTime < RainIntroTime)
				{
					const float A = FMath::Clamp(PhaseTime / RainIntroTime, 0.f, 1.f);
					const float E = FMath::Min(1.f, A * 6.f) * (1.f - A);
					const float T = GetWorld()->GetTimeSeconds();
					ViewCamera->SetActorLocationAndRotation(OL + FVector(FMath::Sin(T * 41.f), FMath::Sin(T * 53.f + 1.3f), FMath::Sin(T * 47.f + 2.1f) * 0.5f) * 450.f * E,
						OR + FRotator(FMath::Sin(T * 37.f) * 0.8f * E, 0.f, FMath::Sin(T * 43.f + 0.7f) * 1.2f * E));
				}
				else if (ViewCamera && Views.IsValidIndex(RunningIndex))
				{
					HideMessage();
					const float A = FMath::SmoothStep(0.f, 1.f, (PhaseTime - RainIntroTime) / Fly);
					ViewCamera->SetActorLocationAndRotation(FMath::Lerp(OL, Views[RunningIndex].CameraLocation, A), FMath::Lerp(OR, Views[RunningIndex].CameraRotation, A));
				}
				if (PhaseTime >= RainIntroTime + Fly) { HideMessage(); Next(); }
			}
			else
			{
				// heavy rain over the whole town (the sky darkens, the curtain follows the camera), then the camera
				// flies down to the place the rain is about to hit
				FVector OL; FRotator OR;
				DoborokuShows::QuakeOverview(OL, OR);
				if (bEnter) { SetRain(true); ShowMessage(TEXT("{豪雨|ごうう}が来た！"), TEXT("町中にはげしい雨がふっている")); }
				if (ViewCamera && PhaseTime < RainIntroTime)
				{
					// a slow drift over the town while it pours
					const float A = Smooth(PhaseTime / RainIntroTime);
					ViewCamera->SetActorLocationAndRotation(OL + FVector(0.f, 1800.f * A, -900.f * A), OR);
				}
				else if (ViewCamera && Views.IsValidIndex(RunningIndex))
				{
					HideMessage();
					const FVector From = OL + FVector(0.f, 1800.f, -900.f);
					const float A = FMath::SmoothStep(0.f, 1.f, (PhaseTime - RainIntroTime) / OverviewFlyTime);
					// urban flooding opens on the river bank where the water will come over
					const bool bBreach = Running == ERainSequence::Damage && RunningIndex == CityIndex;
					const FVector ToL = bBreach ? CityCameraStart : Views[RunningIndex].CameraLocation;
					const FRotator ToR = bBreach ? CityCameraStartRotation : Views[RunningIndex].CameraRotation;
					ViewCamera->SetActorLocationAndRotation(FMath::Lerp(From, ToL, A), FMath::Lerp(OR, ToR, A));
				}
				if (PhaseTime >= RainIntroTime + OverviewFlyTime) { HideMessage(); Next(); }
			}
		}
		else if (Phase == 2 && Running == ERainSequence::NoDamage)
		{
			if (bEnter) ShowMessage(TEXT("新しい{被害|ひがい}はなかったよ"), TEXT("{被害|ひがい}が出ている場所は{防災|ぼうさい}マスで直そう"));
			if (PhaseTime >= MessageTime) { HideMessage(); SetRain(false); Phase = 4; PhaseTime = 0.f; bJustEntered = true; }
		}
		else if (Phase == 2)
		{
			if (Running == ERainSequence::Defended)
			{
				if (bEnter)
				{
					// its own facility, or a grade-up's one-time defence (game spec 9.3; common since grade-ups are allowed early)
					const bool bOwn = RDDefenderBuilt(GetWorld() ? GetWorld()->GetGameState() : nullptr, RunningIndex);
					UDoborokuAudioDirector::PlaySE(this, EDoborokuSE::BoardDefend);
					if (bRunningQuake) UDoborokuAudioDirector::StopQuakeSE(this, 1.5f);   // the last tremor fades with the stones
					if (!bOwn) ShowMessage(TEXT("町は{大丈夫|だいじょうぶ}！\nグレードアップした{施設|しせつ}が{守|まも}ったよ！"), TEXT("安全ポイント +2"));
					else ShowMessage(bRunningQuake ? TEXT("がけは{大丈夫|だいじょうぶ}！\n{擁壁|ようへき}ががけを{支|ささ}えたよ！") : DefendMain(RunningIndex), TEXT("安全ポイント +2"));
				}
				if (RunningIndex == LandslideIndex)
				{
					// a few loose stones still come down, and stop at the top of the wall
					if (bEnter) BeginSlide(bRunningQuake, true);
					TickSlide(Dt, bRunningQuake);
					if (bRunningQuake) ShakeCamera(0.8f * FMath::Clamp(1.f - PhaseTime / 1.6f, 0.f, 1.f));
				}
				if (PhaseTime >= MessageTime) { HideMessage(); SetRain(false); Next(); }
			}
			else if (RunningIndex == LandslideIndex)
			{
				// the slope gives way: the mud flows down and the rocks tumble after it (see TickSlide)
				if (bEnter) BeginSlide(bRunningQuake, false);
				const bool bDone = TickSlide(Dt, bRunningQuake);
				if (bRunningQuake) ShakeCamera(1.7f * FMath::Clamp(1.f - SlideClock / (QuakeSlideTime + 1.4f), 0.f, 1.f));
				else ShakeCamera(CurrentReveal < 1.09f && SlideClock > RainTrickleTime ? 0.35f : 0.f);
				if (bDone) { ShownDamage[RunningIndex] = true; Next(); }
			}
			else if (RunningIndex == SewerIndex)
			{
				// the manholes blow, dirty water gushes up and spreads over the street (see TickSewer)
				if (bEnter) BeginSewer();
				const bool bDone = TickSewer(Dt);
				ShakeCamera(SewerClock < SewerGushTime ? 0.3f : 0.f);
				if (bDone) { ShownDamage[RunningIndex] = true; Next(); }
			}
			else if (RunningIndex == CityIndex)
			{
				// the river comes over the bank and the muddy water spreads through the town (see TickCityFlood)
				if (bEnter) BeginCityFlood();
				if (TickCityFlood(Dt)) { ShownDamage[RunningIndex] = true; Next(); }
			}
			else
			{
				// the water rises and stays that way until it is repaired; the river flood also surges downstream
				const float A = V.RiseTime > 0.f ? Smooth(PhaseTime / V.RiseTime) : 1.f;
				ApplyDamageVisual(RunningIndex, true, A);
				if (RunningIndex == 0)
				{
					const float R = 1.1f * Smooth(PhaseTime / FMath::Max(V.RiseTime * 0.85f, 0.1f));
					for (AActor* FA : V.Actors)
						if (TObjectPtr<UMaterialInstanceDynamic>* FM = FloodMIDs.Find(FA)) (*FM)->SetScalarParameterValue(TEXT("Reveal"), R);
					ShakeCamera(PhaseTime < V.RiseTime ? 0.3f : 0.f);
				}
				if (PhaseTime >= V.RiseTime) { ShownDamage[RunningIndex] = true; Next(); }
			}
		}
		else if (Phase == 3 && Running == ERainSequence::Damage)
		{
			if (bEnter)
			{
				if (bRunningQuake) UDoborokuAudioDirector::StopQuakeSE(this, 1.0f);   // the slope has come down
				if (bRunningQuake) ShowMessage(TEXT("がけがくずれた！"), TEXT("{地震|じしん}で、{擁壁|ようへき}のないがけがくずれてしまった"));
				else if (RunningIndex == 0 && IsLeveeBuilt()) ShowMessage(TEXT("川の水が{増|ふ}えた！"), TEXT("ダムがないので水が{増|ふ}えたけど、{堤防|ていぼう}が町を守ったよ"));
				else ShowMessage(DamageMain(RunningIndex), DamageSub(RunningIndex));
			}
			if (PhaseTime >= MessageTime) { HideMessage(); SetRain(false); Next(); }
		}
		else
		{
			// the rain has stopped and the sky is bright again, but the damage is still there
			if (bEnter) CameraOut();
			if (PhaseTime >= FMath::Max(SkyFadeTime, CameraBlendTime)) EndSequence();
		}
		break;

	case ERainSequence::Repair:
		if (Phase == 1)
		{
			if (bEnter) ShowMessage(RepairMain(RunningIndex), TEXT("町が元どおりだ！"));
			const float A = V.RiseTime > 0.f ? 1.f - Smooth(PhaseTime / V.RiseTime) : 0.f;
			ApplyDamageVisual(RunningIndex, A > 0.02f, A);
			if (PhaseTime >= MessageTime)
			{
				ApplyDamageVisual(RunningIndex, false);
				ShownDamage[RunningIndex] = false;
				HideMessage();
				CameraOut();
				Next();
			}
		}
		else if (PhaseTime >= CameraBlendTime) EndSequence();
		break;

	default:
		EndSequence();
		break;
	}
}

void ADoborokuRainDisaster::EndSequence()
{
	if (bSlideDefended)
	{
		bSlideDefended = false;
		ApplyDamageVisual(LandslideIndex, ShownDamage.IsValidIndex(LandslideIndex) && ShownDamage[LandslideIndex]);
	}
	SlidePieces.Reset();
	ClearPuffs();
	ClearGeysers();
	if (bLidAnimating)
	{
		bLidAnimating = false;
		SetLidDisplaced(ShownDamage.IsValidIndex(SewerIndex) && ShownDamage[SewerIndex]);
	}
	Running = ERainSequence::Idle;
	RunningIndex = -1;
	HideMessage();
	UDoborokuAudioDirector::StopQuakeSE(this, 0.5f);
	SetRain(false);
	SetBlocking(false);
	DoborokuShows::Release(this);
}

void ADoborokuRainDisaster::ShowMessage(const FString& Main, const FString& Sub)
{
	HideMessage();
	APlayerController* PC = UGameplayStatics::GetPlayerController(this, 0);
	if (!PC || !MessageWidgetClass) return;
	MessageWidget = CreateWidget<UUserWidget>(PC, MessageWidgetClass);
	if (!MessageWidget) return;
	UDoborokuGameLibrary::SetWidgetText(MessageWidget->GetWidgetFromName(TEXT("Txt_Main")), FText::FromString(Main));
	if (UWidget* T = MessageWidget->GetWidgetFromName(TEXT("Txt_Sub")))
	{
		UDoborokuGameLibrary::SetWidgetText(T, FText::FromString(Sub));
		T->SetVisibility(Sub.IsEmpty() ? ESlateVisibility::Collapsed : ESlateVisibility::HitTestInvisible);
	}
	MessageWidget->AddToViewport(40);
}

void ADoborokuRainDisaster::HideMessage()
{
	if (MessageWidget)
	{
		MessageWidget->RemoveFromParent();
		MessageWidget = nullptr;
	}
}

void ADoborokuRainDisaster::CameraIn(int32 DamageIndex)
{
	APlayerController* PC = UGameplayStatics::GetPlayerController(this, 0);
	if (!PC || !ViewCamera || !Views.IsValidIndex(DamageIndex)) return;
	ViewCamera->SetActorLocationAndRotation(Views[DamageIndex].CameraLocation, Views[DamageIndex].CameraRotation);
	PreviousViewTarget = PC->GetViewTarget();
	PC->SetViewTargetWithBlend(ViewCamera, CameraBlendTime, VTBlend_Cubic);
}

void ADoborokuRainDisaster::CameraOut()
{
	APlayerController* PC = UGameplayStatics::GetPlayerController(this, 0);
	if (!PC) return;
	AActor* Back = PreviousViewTarget ? PreviousViewTarget.Get() : PC->GetPawn();
	if (Back) PC->SetViewTargetWithBlend(Back, CameraBlendTime, VTBlend_Cubic);
}

void ADoborokuRainDisaster::ShakeCamera(float Alpha)
{
	if (!ViewCamera || !Views.IsValidIndex(RunningIndex)) return;
	const float T = GetWorld()->GetTimeSeconds();
	const FVector Off = FVector(FMath::Sin(T * 41.f), FMath::Sin(T * 53.f + 1.3f), FMath::Sin(T * 47.f + 2.1f) * 0.5f) * 120.f * Alpha;
	ViewCamera->SetActorLocation(Views[RunningIndex].CameraLocation + Off);
}

void ADoborokuRainDisaster::SetRain(bool bOn)
{
	if (bRaining != bOn) UDoborokuAudioDirector::SetRainAmbient(this, bOn);
	bRaining = bOn;
	if (!RainActor) return;
	UpdateRainActor();
	DoborokuShows::SetHidden(RainActor, !bOn);
	if (RainNear) DoborokuShows::SetHidden(RainNear, !bOn);
}

void ADoborokuRainDisaster::UpdateRainActor()
{
	if (!bRaining || !RainActor || !ViewCamera) return;
	// in front of the camera, so the rain is always between the player and whatever it is looking at; from below the
	// ground up past the camera (which is 38000 up in the whole-town shot), so the view never looks through a cap
	// The camera stands INSIDE the curtain, at its centre: rain surrounds the view on every side, so no edge of the
	// cylinder ever shows (standing outside it, its silhouette read as a pale band down the screen). The radius grows
	// with the camera height, so in the whole-town shot the wall still stands between the camera and the town.
	const FVector Cam = ViewCamera->GetActorLocation();
	const float Radius = FMath::Clamp(Cam.Z * 0.45f, RainAhead * 0.6f, 17000.f);
	const float Bottom = -1500.f;
	const float Top = FMath::Max(Cam.Z + 4000.f, 17000.f);
	RainActor->SetActorLocation(FVector(Cam.X, Cam.Y, 0.5f * (Top + Bottom)));
	RainActor->SetActorScale3D(FVector(Radius / 50.f, Radius / 50.f, (Top - Bottom) / 100.f));
	if (RainNear)
	{
		RainNear->SetActorLocation(FVector(Cam.X, Cam.Y, 0.5f * (Top + Bottom)));
		RainNear->SetActorScale3D(FVector(RainNearRadius / 50.f, RainNearRadius / 50.f, (Top - Bottom) / 100.f));
		if (RainNearMID)
		{
			RainNearMID->SetScalarParameterValue(TEXT("ZMin"), Bottom + 400.f);
			RainNearMID->SetScalarParameterValue(TEXT("ZMax"), Top);
		}
	}
	if (RainMID)
	{
		RainMID->SetScalarParameterValue(TEXT("ZMin"), Bottom + 400.f);
		RainMID->SetScalarParameterValue(TEXT("ZMax"), Top);
	}
}

void ADoborokuRainDisaster::TickSky(float Dt)
{
	UpdateRainActor();
	const float Target = bRaining ? 1.f : 0.f;
	const float Step = SkyFadeTime > 0.f ? Dt / SkyFadeTime : 1.f;
	const bool bChanging = SkyAlpha != Target;
	SkyAlpha = FMath::Clamp(SkyAlpha + (Target > SkyAlpha ? Step : -Step), 0.f, 1.f);
	if (FMath::Abs(SkyAlpha - Target) < KINDA_SMALL_NUMBER) SkyAlpha = Target;

	// lightning in a downpour: a double flash every few seconds
	float Flash = 0.f;
	if (bLightning && bRaining && SkyAlpha > 0.7f)
	{
		LightningClock -= Dt;
		if (LightningClock <= 0.f) { FlashTime = 0.f; LightningClock = FMath::FRandRange(2.4f, 5.0f); }
	}
	if (FlashTime >= 0.f)
	{
		FlashTime += Dt;
		Flash = FlashTime < 0.07f ? 1.f : (FlashTime > 0.16f && FlashTime < 0.23f ? 0.7f : 0.f);
		if (FlashTime > 0.3f) FlashTime = -1.f;
	}
	if (!bChanging && Flash <= 0.f && FlashTime < 0.f && SkyAlpha == Target && !(SkyAlpha > 0.f && bRaining)) return;

	const float S = Smooth(SkyAlpha);
	const float K = FMath::Lerp(1.f, RainDarkness, S);
	// unlit mud and water: dim them with the sky, or the auto exposure of the dark rain scene washes them out
	if (DebrisMID) DebrisMID->SetScalarParameterValue(TEXT("Brightness"), DebrisBrightness * FMath::Lerp(1.f, 0.5f, S));
	for (const TPair<TObjectPtr<UMaterialInstanceDynamic>, float>& D : DimBrightness)
		if (D.Key) D.Key->SetScalarParameterValue(TEXT("Brightness"), D.Value * FMath::Lerp(1.f, D.Key == CityMID ? CityRainDim : 0.55f, S));
	if (ADirectionalLight* D = Cast<ADirectionalLight>(SunLight))
	{
		if (SunRest > 0.f) D->GetLightComponent()->SetIntensity(SunRest * K * (1.f + 3.0f * Flash));
	}
	if (ASkyLight* Sky = Cast<ASkyLight>(SkyLightActor))
	{
		if (SkyRest > 0.f) Sky->GetLightComponent()->SetIntensity(SkyRest * K * (1.f + 2.0f * Flash));
	}
	// the downpour hides the distance
	if (AExponentialHeightFog* Fog = Cast<AExponentialHeightFog>(FogActor))
		if (FogRest > 0.f) Fog->GetComponent()->SetFogDensity(FogRest * FMath::Lerp(1.f, RainFogMultiplier, S));
}

// ---------------------------------------------------------------------------------------------- urban flooding

void ADoborokuRainDisaster::BuildCityDebris()
{
	if (!Views.IsValidIndex(CityIndex)) return;
	for (AActor* A : Views[CityIndex].Actors)
		if (const FVector* L = A ? RestLocations.Find(A) : nullptr) { CityWaterZ = L->Z; break; }
	for (const TPair<TObjectPtr<AActor>, TObjectPtr<UMaterialInstanceDynamic>>& F : FloodMIDs)
	{
		if (!F.Value || !Views[CityIndex].Actors.Contains(F.Key)) continue;
		F.Value->SetScalarParameterValue(TEXT("BreachX"), CityBreach.X);
		F.Value->SetScalarParameterValue(TEXT("BreachY"), CityBreach.Y);
		F.Value->SetScalarParameterValue(TEXT("MaxRadius"), CityFloodRadius);
	}
	if (CityDebrisMeshes.Num() == 0)
	{
		static const TCHAR* Paths[] = {
			TEXT("/Game/Modular_Rural_Cabin/Meshes/Props/Wooden_Crate.Wooden_Crate"),
			TEXT("/Game/Modular_Rural_Cabin/Meshes/Props/Wooden_Crate_1.Wooden_Crate_1"),
			TEXT("/Game/Modular_Rural_Cabin/Meshes/Props/Pallet.Pallet"),
			TEXT("/Game/Modular_Rural_Cabin/Meshes/Props/Pallet_Broken.Pallet_Broken"),
			TEXT("/Game/Modular_Rural_Cabin/Meshes/Props/Metal_Barrel.Metal_Barrel"),
			TEXT("/Game/Modular_Rural_Cabin/Meshes/Props/Tire.Tire"),
			TEXT("/Game/Modular_Rural_Cabin/Meshes/Props/Cardboard_Box_1.Cardboard_Box_1"),
			TEXT("/Game/Modular_Rural_Cabin/Meshes/Props/Cardboard_Box_3.Cardboard_Box_3"),
			TEXT("/Game/Modular_Rural_Cabin/Meshes/Props/Log_2.Log_2") };
		for (const TCHAR* P : Paths)
			if (UStaticMesh* M = LoadObject<UStaticMesh>(nullptr, P)) CityDebrisMeshes.Add(M);
	}
	if (CityDebrisMeshes.Num() == 0) return;

	// the junk floats on the streets (the ambient cars' road tiles): no building stands there
	TArray<FVector> Cands;
	for (TActorIterator<ADoborokuAmbientTraffic> It(GetWorld()); It; ++It)
		for (AActor* T : It->StreetTiles)
		{
			if (!T) continue;
			const FVector P = T->GetActorLocation();
			const float D = FVector::Dist2D(P, CityBreach);
			if (D < 2500.f || D > CityFloodRadius * 0.8f || P.Z > CityWaterZ - 50.f) continue;
			Cands.Add(P);
		}
	FRandomStream R(20260925);
	for (int32 I = Cands.Num() - 1; I > 0; --I) Cands.Swap(I, R.RandRange(0, I));

	FActorSpawnParameters SP;
	SP.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
	SP.ObjectFlags |= RF_Transient;
	for (const FVector& C : Cands)
	{
		if (CityDebris.Num() >= CityDebrisCount) break;
		const FVector P = C + FVector(R.FRandRange(-450.f, 450.f), R.FRandRange(-450.f, 450.f), 0.f);
		bool bFar = true;
		for (const FFloatDebris& O : CityDebris) if (FVector::Dist2D(O.Home, P) < 1700.f) { bFar = false; break; }
		if (!bFar) continue;
		UStaticMesh* Mesh = CityDebrisMeshes[CityDebris.Num() % CityDebrisMeshes.Num()];
		AStaticMeshActor* A = GetWorld()->SpawnActor<AStaticMeshActor>(P, FRotator::ZeroRotator, SP);
		if (!A) continue;
		A->SetMobility(EComponentMobility::Movable);
		UStaticMeshComponent* SC = A->GetStaticMeshComponent();
		SC->SetStaticMesh(Mesh);
		SC->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		A->SetActorScale3D(FVector(CityDebrisScale * R.FRandRange(0.85f, 1.15f)));
		// barrels and logs float on their side
		const FString N = Mesh->GetName();
		const float Roll = (N.Contains(TEXT("Barrel")) || N.Contains(TEXT("Tire"))) ? 90.f : 0.f;
		FFloatDebris D;
		D.Actor = A;
		D.Yaw = R.FRandRange(0.f, 360.f);
		A->SetActorRotation(FRotator(0.f, D.Yaw, Roll));
		// about a third of it under the surface
		const FBox B = A->GetComponentsBoundingBox(true);
		D.Home = FVector(P.X, P.Y, CityWaterZ - (B.Min.Z - P.Z) - B.GetSize().Z * 0.35f);
		D.Dir = (P - CityBreach).GetSafeNormal2D();
		D.Spin = R.FRandRange(-9.f, 9.f);
		D.Phase = R.FRandRange(0.f, 6.28f);
		D.Roll = Roll;
		A->SetActorHiddenInGame(true);
		CityDebris.Add(D);
	}
}

void ADoborokuRainDisaster::SetCityExtras(float Radius)
{
	CityRadius = Radius;
	// the ambient cars stall a little behind the front
	for (TActorIterator<ADoborokuAmbientTraffic> It(GetWorld()); It; ++It)
	{
		It->FloodCenter = CityBreach;
		It->FloodRadius = Radius > 0.f ? FMath::Max(Radius - 500.f, 1.f) : 0.f;
	}
}

void ADoborokuRainDisaster::TickCityDebris(float Dt)
{
	if (CityDebris.Num() == 0) return;
	const float T = GetWorld()->GetTimeSeconds();
	for (FFloatDebris& D : CityDebris)
	{
		AStaticMeshActor* A = D.Actor.Get();
		if (!A) continue;
		const bool bWant = CityRadius > 0.f && FVector::Dist2D(D.Home, CityBreach) < CityRadius - 400.f;
		if (!bWant && D.Show <= 0.f) continue;
		D.Show = FMath::Clamp(D.Show + (bWant ? Dt / 0.9f : -Dt / 0.6f), 0.f, 1.f);
		if (bWant) D.Drift = FMath::Min(CityDebrisDrift, D.Drift + Dt * 110.f);
		if (D.Show <= 0.f) { A->SetActorHiddenInGame(true); D.Drift = 0.f; continue; }
		A->SetActorHiddenInGame(false);
		// bobbing and turning slowly as the current carries it away from the breach
		const float S = Smooth(D.Show);
		const FVector Pos = D.Home + D.Dir * D.Drift
			+ FVector(0.f, 0.f, -(1.f - S) * 160.f + FMath::Sin(T * 1.7f + D.Phase) * 12.f);
		A->SetActorLocationAndRotation(Pos, FRotator(FMath::Sin(T * 1.3f + D.Phase) * 5.f,
			D.Yaw + D.Spin * D.Drift / 110.f, D.Roll + FMath::Sin(T * 1.1f + D.Phase * 1.7f) * 6.f));
	}
}

void ADoborokuRainDisaster::BeginCityFlood()
{
	CityClock = 0.f;
	CitySprayClock = 0.f;
	ApplyDamageVisual(CityIndex, true, 0.f);
}

bool ADoborokuRainDisaster::TickCityFlood(float Dt)
{
	CityClock += Dt;
	const FDoborokuDamageView& V = Views[CityIndex];
	// the bank spills first, then the water runs into the town (fast at first, slowing as it spreads out)
	const float Near = 3200.f;
	float Radius;
	if (CityClock < CityOverflowTime) Radius = Near * Smooth(CityClock / CityOverflowTime);
	else
	{
		const float S = FMath::Clamp((CityClock - CityOverflowTime) / CitySpreadTime, 0.f, 1.f);
		Radius = FMath::Lerp(Near, CityFloodRadius, 1.f - FMath::Pow(1.f - S, 2.2f));
	}
	ApplyDamageVisual(CityIndex, true, Radius / CityFloodRadius);

	// muddy spray where the river comes over the bank
	CitySprayClock -= Dt;
	if (CityClock < CityOverflowTime + CitySpreadTime * 0.75f && CitySprayClock <= 0.f)
	{
		CitySprayClock = 0.06f;
		const FVector P = CityBreach + FVector(FMath::FRandRange(-700.f, 400.f), FMath::FRandRange(-CityBreachHalfWidth, CityBreachHalfWidth), CityWaterZ + 30.f);
		SpawnPuff(P, FMath::FRandRange(500.f, 1100.f), FLinearColor(0.36f, 0.29f, 0.19f), 1.2f, FMath::FRandRange(200.f, 450.f), 0.35f);
	}

	// camera: held on the bank while it spills, then it pulls back over the town going under
	if (ViewCamera)
	{
		const float E = Smooth((CityClock - CityOverflowTime * 0.7f) / (CitySpreadTime * 0.85f));
		const float Shake = CityClock < CityOverflowTime + 1.2f ? 1.f - FMath::Clamp((CityClock - CityOverflowTime) / 1.2f, 0.f, 1.f) : 0.f;
		const float T = GetWorld()->GetTimeSeconds();
		const FVector Off = FVector(FMath::Sin(T * 41.f), FMath::Sin(T * 53.f + 1.3f), FMath::Sin(T * 47.f + 2.1f) * 0.5f) * 45.f * Shake;
		ViewCamera->SetActorLocationAndRotation(FMath::Lerp(CityCameraStart, V.CameraLocation, E) + Off,
			FMath::Lerp(CityCameraStartRotation, V.CameraRotation, E));
	}
	return CityClock >= CityOverflowTime + CitySpreadTime + 0.5f;
}

// ---------------------------------------------------------------------------------------------- sewer backflow

FTransform ADoborokuRainDisaster::LidDisplacedPose(const FTransform& Rest) const
{
	// knocked off: lying askew beside the hole
	const FRotator R = Rest.Rotator();
	const FVector Off = FRotator(0.f, R.Yaw, 0.f).RotateVector(FVector(230.f, 150.f, 6.f));
	return FTransform(FRotator(7.f, R.Yaw + 65.f, -10.f), Rest.GetLocation() + Off, Rest.GetScale3D());
}

void ADoborokuRainDisaster::SetLidDisplaced(bool bOn)
{
	for (const TPair<TObjectPtr<AActor>, FTransform>& L : LidRest)
		if (L.Key) L.Key->SetActorTransform(bOn ? LidDisplacedPose(L.Value) : L.Value);
}

void ADoborokuRainDisaster::BeginSewer()
{
	SewerClock = 0.f;
	SprayClock = 0.f;
	bLidAnimating = true;
	ClearGeysers();
	if (!GeyserMaterial) GeyserMaterial = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Doboroku/Map/Disaster/M_SewerGeyser.M_SewerGeyser"));
	UStaticMesh* Cyl = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Cylinder.Cylinder"));
	if (!Cyl || !GeyserMaterial) return;
	for (const TPair<TObjectPtr<AActor>, FTransform>& L : LidRest)
	{
		FActorSpawnParameters P;
		P.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
		P.ObjectFlags |= RF_Transient;
		AStaticMeshActor* G = GetWorld()->SpawnActor<AStaticMeshActor>(L.Value.GetLocation(), FRotator::ZeroRotator, P);
		if (!G) continue;
		G->SetMobility(EComponentMobility::Movable);
		UStaticMeshComponent* C = G->GetStaticMeshComponent();
		C->SetStaticMesh(Cyl);
		C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		C->SetCastShadow(false);
		FGeyser GY;
		GY.Actor = G;
		GY.MID = C->CreateDynamicMaterialInstance(0, GeyserMaterial);
		GY.Base = L.Value.GetLocation();
		G->SetActorScale3D(FVector(0.01f));
		Geysers.Add(GY);
	}
}

bool ADoborokuRainDisaster::TickSewer(float Dt)
{
	SewerClock += Dt;
	const float T = SewerClock;
	// lids: blown up, spinning, and down beside the hole
	for (const TPair<TObjectPtr<AActor>, FTransform>& L : LidRest)
	{
		if (!L.Key) continue;
		const float U = FMath::Clamp((T - 0.15f) / 0.75f, 0.f, 1.f);
		const FTransform To = LidDisplacedPose(L.Value);
		FVector P = FMath::Lerp(L.Value.GetLocation(), To.GetLocation(), U);
		P.Z += 520.f * FMath::Sin(PI * U);
		const FQuat Spin = FQuat(FVector::RightVector, 2.f * PI * 1.5f * U);
		const FQuat Q = U < 1.f ? FQuat(FRotator(0.f, L.Value.Rotator().Yaw + 540.f * U, 0.f)) * Spin : To.GetRotation();
		L.Key->SetActorLocationAndRotation(P, Q);
	}
	// geysers: shoot up, pulse, and die down
	float Height = 0.f;
	const float Up = Smooth((T - 0.1f) / 0.4f);
	const float Down = T > SewerGushTime ? FMath::Clamp(1.f - (T - SewerGushTime) / 1.0f, 0.f, 1.f) : 1.f;
	int32 I = 0;
	for (FGeyser& G : Geysers)
	{
		AStaticMeshActor* A = G.Actor.Get();
		if (!A) continue;
		const float Pulse = 1.f + 0.09f * FMath::Sin(T * 17.f + I * 2.1f) + 0.05f * FMath::Sin(T * 29.f + I);
		Height = GeyserHeight * Up * Down * Pulse * (0.85f + 0.15f * (I % 2));
		const float Rad = GeyserRadius * (1.f + 0.12f * FMath::Sin(T * 23.f + I)) * (0.4f + 0.6f * Down);
		DoborokuShows::SetHidden(A, Height < 5.f);
		A->SetActorScale3D(FVector(Rad / 50.f, Rad / 50.f, FMath::Max(Height, 1.f) / 100.f));
		A->SetActorLocation(G.Base + FVector(0.f, 0.f, 0.5f * Height));
		++I;
	}
	// spray falling back around the top, and a churning mist at the foot
	SprayClock += Dt;
	if (SprayClock >= 0.08f && Up * Down > 0.2f)
	{
		SprayClock = 0.f;
		for (const FGeyser& G : Geysers)
		{
			const float H = GeyserHeight * Up * Down;
			const FVector Ring = FRotator(0.f, FMath::FRandRange(0.f, 360.f), 0.f).RotateVector(FVector(FMath::FRandRange(80.f, 260.f), 0.f, 0.f));
			SpawnPuff(G.Base + FVector(0.f, 0.f, H * FMath::FRandRange(0.75f, 1.0f)) + Ring, FMath::FRandRange(260.f, 420.f),
				FLinearColor(0.70f, 0.67f, 0.58f), 0.9f, -420.f, 0.55f);
			if (FMath::FRand() < 0.5f)
				SpawnPuff(G.Base + Ring * 1.6f + FVector(0.f, 0.f, 40.f), FMath::FRandRange(380.f, 600.f), FLinearColor(0.55f, 0.50f, 0.40f), 1.1f, 60.f, 0.4f);
		}
	}
	// the dirty water spreads out over the street
	const float PoolA = Smooth((T - 0.35f) / FMath::Max(Views.IsValidIndex(SewerIndex) ? Views[SewerIndex].RiseTime : 3.f, 0.1f));
	ApplyDamageVisual(SewerIndex, true, PoolA);
	return T >= SewerGushTime + 1.2f && PoolA >= 1.f;
}

void ADoborokuRainDisaster::ClearGeysers()
{
	for (FGeyser& G : Geysers) if (AStaticMeshActor* A = G.Actor.Get()) A->Destroy();
	Geysers.Reset();
}

// ---------------------------------------------------------------------------------------------- landslide

FVector ADoborokuRainDisaster::SlidePoint(float T, float V) const
{
	const FVector P = SlideTop + SlideDir * T + SlideAcross() * V;
	return FVector(P.X, P.Y, SlideGroundZ(FVector(P.X, P.Y, 20000.f)));
}

float ADoborokuRainDisaster::SlideGroundZ(const FVector& P) const
{
	// the landscape, or the debris where the mud has already arrived (the rocks roll on it, not under it)
	FCollisionObjectQueryParams Obj(ECC_WorldStatic);
	TArray<FHitResult> Hits;
	GetWorld()->LineTraceMultiByObjectType(Hits, FVector(P.X, P.Y, 20000.f), FVector(P.X, P.Y, -5000.f), Obj);
	for (const FHitResult& H : Hits)
	{
		const AActor* A = H.GetActor();
		if (!A) continue;
		if (A->IsA<ALandscapeProxy>()) return H.ImpactPoint.Z;
		if (A == LandslideDebris && !bSlideDefended)
		{
			const float T = FVector::DotProduct(H.ImpactPoint - SlideTop, SlideDir) / FMath::Max(SlideLength, 1.f);
			if (T < CurrentReveal - 0.03f) return H.ImpactPoint.Z;
		}
	}
	return P.Z < 19000.f ? P.Z : 0.f;
}

void ADoborokuRainDisaster::SetDebrisReveal(float Reveal, float Wetness)
{
	CurrentReveal = Reveal;
	if (!DebrisMID) return;
	DebrisMID->SetScalarParameterValue(TEXT("Reveal"), Reveal);
	if (Wetness >= 0.f) DebrisMID->SetScalarParameterValue(TEXT("Wetness"), Wetness);
}

float ADoborokuRainDisaster::SlideReveal(bool bQuake) const
{
	// rain: wet mud creeps, then flows; earthquake: the slope drops at once and slows as it spreads
	const float X = bQuake ? SlideClock / FMath::Max(QuakeSlideTime, 0.1f)
		: (SlideClock - RainTrickleTime) / FMath::Max(RainSlideTime, 0.1f);
	const float C = FMath::Clamp(X, 0.f, 1.f);
	return 1.1f * (1.f - FMath::Pow(1.f - C, bQuake ? 2.4f : 1.6f));
}

void ADoborokuRainDisaster::SpawnDust(const FVector& At, float Scale)
{
	SpawnPuff(At, 900.f * Scale * FMath::FRandRange(0.8f, 1.25f), FLinearColor(0.62f, 0.53f, 0.42f), DustPuffLife, 260.f, 0.7f);
}

void ADoborokuRainDisaster::SpawnPuff(const FVector& At, float Size, const FLinearColor& Color, float Life, float Rise, float Peak)
{
	if (!DustPuffMesh) DustPuffMesh = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Sphere.Sphere"));
	if (!DustPuffMaterial) DustPuffMaterial = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Doboroku/Map/Disaster/M_DustPuff.M_DustPuff"));
	if (!DustPuffMesh || !DustPuffMaterial) return;
	FActorSpawnParameters P;
	P.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
	P.ObjectFlags |= RF_Transient;
	AStaticMeshActor* A = GetWorld()->SpawnActor<AStaticMeshActor>(At, FRotator(0.f, FMath::FRandRange(0.f, 360.f), 0.f), P);
	if (!A) return;
	A->SetMobility(EComponentMobility::Movable);
	UStaticMeshComponent* C = A->GetStaticMeshComponent();
	C->SetStaticMesh(DustPuffMesh);
	C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	C->SetCastShadow(false);
	UMaterialInstanceDynamic* M = C->CreateDynamicMaterialInstance(0, DustPuffMaterial);
	if (M)
	{
		M->SetScalarParameterValue(TEXT("Fade"), 0.f);
		M->SetVectorParameterValue(TEXT("DustColor"), Color);
	}
	FDustPuff D;
	D.Actor = A;
	D.MID = M;
	D.Size = Size;
	D.Life = Life;
	D.Rise = Rise;
	D.Peak = Peak;
	A->SetActorScale3D(FVector(D.Size * 0.005f));
	Puffs.Add(D);
}

void ADoborokuRainDisaster::TickPuffs(float Dt)
{
	for (int32 I = Puffs.Num() - 1; I >= 0; --I)
	{
		FDustPuff& D = Puffs[I];
		AStaticMeshActor* A = D.Actor.Get();
		D.Age += Dt;
		const float T = D.Age / FMath::Max(D.Life, 0.1f);
		if (!A || T >= 1.f)
		{
			if (A) A->Destroy();
			Puffs.RemoveAt(I);
			continue;
		}
		// swell fast, drift up, fade out (the sphere mesh is 100 across: scale = diameter / 100)
		A->SetActorScale3D(FVector(D.Size * (0.5f + 1.3f * FMath::Sqrt(T)) / 100.f));
		A->AddActorWorldOffset(FVector(0.f, 0.f, D.Rise * Dt));
		if (UMaterialInstanceDynamic* M = D.MID.Get())
			M->SetScalarParameterValue(TEXT("Fade"), D.Peak * FMath::Min(1.f, T * 8.f) * FMath::Pow(1.f - T, 1.4f));
	}
}

void ADoborokuRainDisaster::ClearPuffs()
{
	for (FDustPuff& D : Puffs) if (AStaticMeshActor* A = D.Actor.Get()) A->Destroy();
	Puffs.Reset();
}

void ADoborokuRainDisaster::BeginSlide(bool bQuake, bool bDefended)
{
	SlideClock = 0.f;
	DustClock = 0.f;
	bSlideDefended = bDefended;
	SlidePieces.Reset();
	if (!Views.IsValidIndex(LandslideIndex)) return;
	if (!bDefended && LandslideDebris)
	{
		DoborokuShows::SetHidden(LandslideDebris, false);
		SetDebrisReveal(0.f, bQuake ? 0.f : 1.f);
	}

	TArray<AActor*> Movers;
	for (AActor* A : Views[LandslideIndex].Actors)
		if (A && A != LandslideDebris) Movers.Add(A);
	if (bDefended)
	{
		// only the smallest stones come down; the wall holds the rest of the slope
		Movers.RemoveAll([](const AActor* A) { return IsTreeActor(A); });
		Movers.Sort([](const AActor& L, const AActor& R) { return L.GetActorScale3D().X < R.GetActorScale3D().X; });
		Movers.SetNum(FMath::Min(Movers.Num(), 5));
	}

	FRandomStream Rng(bQuake ? 4711 : 1234);
	const FVector Across = SlideAcross();
	const float SD = bQuake ? QuakeSlideTime : RainSlideTime;
	const float Lead = bQuake ? 0.f : RainTrickleTime;
	for (AActor* A : Movers)
	{
		FSlidePiece S;
		S.Actor = A;
		S.bTree = IsTreeActor(A);
		const FVector* RL = RestLocations.Find(A);
		const FRotator* RR = RestRotations.Find(A);
		S.Rest = RL ? *RL : A->GetActorLocation();
		S.RestRot = (RR ? *RR : A->GetActorRotation()).Quaternion();
		FVector Origin, Extent;
		A->GetActorBounds(false, Origin, Extent);
		S.Radius = S.bTree ? 160.f : FMath::Max(40.f, Extent.Z);
		const FVector D = S.Rest - SlideTop;
		float T = FVector::DotProduct(D, SlideDir);
		float V = FVector::DotProduct(D, Across);
		if (bDefended)
		{
			T = SlideEdge - Rng.FRandRange(180.f, 600.f);
			V *= 0.6f;
			const FVector P = SlidePoint(T, V);
			S.Rest = P + FVector(0.f, 0.f, S.Radius * 0.55f);
			S.RestRot = FRotator(Rng.FRandRange(-30.f, 30.f), Rng.FRandRange(0.f, 360.f), Rng.FRandRange(-30.f, 30.f)).Quaternion();
		}
		const float TS = S.bTree ? FMath::Clamp(T - 2800.f, 400.f, 1300.f)
			: Rng.FRandRange(250.f, FMath::Clamp(T - 900.f, 350.f, 1600.f));
		S.Start = SlidePoint(TS, V * 0.55f) + FVector(0.f, 0.f, S.Radius);
		const float Frac = FMath::Clamp(T / FMath::Max(SlideLength, 1.f), 0.1f, 1.f);
		const float Arrive = Lead + SD * Frac * 0.95f + Rng.FRandRange(-0.15f, 0.25f);
		if (bQuake) S.Delay = Rng.FRandRange(0.f, 0.35f);
		else if (T < 2450.f && !S.bTree) S.Delay = Rng.FRandRange(0.f, RainTrickleTime * 0.7f);   // stones trickle first
		else S.Delay = Lead + Rng.FRandRange(0.f, SD * 0.12f);
		S.Duration = FMath::Max(0.7f, Arrive - S.Delay);
		S.Rot = S.bTree ? FRotator(0.f, S.RestRot.Rotator().Yaw, 0.f).Quaternion() : S.RestRot;
		S.StartRot = S.Rot;
		S.Pos = S.Start;
		DoborokuShows::SetHidden(A, true);
		SlidePieces.Add(S);
	}
}

bool ADoborokuRainDisaster::TickSlide(float Dt, bool bQuake)
{
	SlideClock += Dt;
	if (!bSlideDefended) SetDebrisReveal(SlideReveal(bQuake), bQuake ? 0.f : 1.f);

	bool bAllDone = true;
	for (FSlidePiece& S : SlidePieces)
	{
		AActor* A = S.Actor.Get();
		if (!A || S.bDone) continue;
		const float TE = SlideClock - S.Delay;
		if (TE < 0.f) { bAllDone = false; continue; }
		if (!S.bStarted)
		{
			S.bStarted = true;
			S.Vz = 0.f;
			DoborokuShows::SetHidden(A, false);
			A->SetActorLocationAndRotation(S.Pos, S.Rot);
		}
		const float X = TE / S.Duration;
		if (X < 1.f)
		{
			bAllDone = false;
			// accelerate down the slope and arrive still moving
			const float U = X * X * (2.2f - 1.2f * X);
			const FVector Prev = S.Pos;
			FVector P = FMath::Lerp(S.Start, S.Rest, U);
			const float Ground = SlideGroundZ(P) + S.Radius * 0.8f;
			// gravity: off the cliff the rock falls freely, then bounces on the talus
			S.Vz -= 2600.f * Dt;
			float Z = Prev.Z + S.Vz * Dt;
			if (Z < Ground)
			{
				if (S.Vz < -450.f)
				{
					if (bQuake && !S.bTree && S.Vz < -900.f) SpawnDust(FVector(P.X, P.Y, Ground), SlideDustScale * 0.4f);
					S.Vz = -S.Vz * 0.32f;
				}
				else S.Vz = 0.f;
				Z = Ground;
			}
			if (X > 0.85f) Z = FMath::Lerp(Z, S.Rest.Z, Smooth((X - 0.85f) / 0.15f));
			P.Z = Z;
			if (S.bTree)
			{
				// the tree slides with the mud and topples over as it goes
				S.Rot = FQuat::Slerp(S.StartRot, S.RestRot, Smooth((X - 0.1f) / 0.6f));
			}
			else
			{
				FVector Move = P - Prev;
				Move.Z = 0.f;
				const float Dist = Move.Size();
				if (Dist > 0.1f)
				{
					const FVector Axis = FVector::CrossProduct(FVector::UpVector, Move / Dist).GetSafeNormal();
					S.Rot = FQuat(Axis, Dist / FMath::Max(S.Radius, 1.f)) * S.Rot;
				}
			}
			S.Pos = P;
			A->SetActorLocationAndRotation(P, S.Rot);
		}
		else
		{
			const float Settle = Smooth((TE - S.Duration) / 0.3f);
			A->SetActorLocationAndRotation(FMath::Lerp(S.Pos, S.Rest, Settle), FQuat::Slerp(S.Rot, S.RestRot, Settle));
			if (Settle >= 1.f) S.bDone = true;
			else bAllDone = false;
		}
	}

	// earthquake: dust boils up at the front of the slide as it runs out, and a burst where the slope broke
	if (bQuake && !bSlideDefended)
	{
		DustClock += Dt;
		if (SlideClock < Dt * 1.5f)
			for (int32 I = 0; I < 3; ++I) SpawnDust(SlidePoint(300.f + I * 550.f, (I - 1) * 700.f), SlideDustScale);
		if (CurrentReveal < 1.05f && DustClock >= 0.22f)
		{
			DustClock = 0.f;
			const float T = FMath::Min(CurrentReveal, 1.f) * SlideLength * 0.97f;
			for (int32 K = 0; K < 2; ++K)
				SpawnDust(SlidePoint(T - FMath::FRandRange(0.f, 500.f), FMath::FRandRange(-1600.f, 1600.f)) + FVector(0.f, 0.f, 250.f), SlideDustScale);
		}
	}

	const bool bRevealDone = bSlideDefended || CurrentReveal >= 1.099f;
	return bAllDone && bRevealDone;
}
