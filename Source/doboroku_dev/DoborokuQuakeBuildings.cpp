#include "DoborokuQuakeBuildings.h"
#include "DoborokuGameLibrary.h"
#include "DoborokuShowArbiter.h"
#include "DoborokuAudioDirector.h"
#include "DoborokuPuff.h"

#include "Blueprint/UserWidget.h"
#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Components/TextBlock.h"
#include "Engine/StaticMesh.h"
#include "Engine/StaticMeshActor.h"
#include "GameFramework/GameStateBase.h"
#include "GameFramework/PlayerController.h"
#include "Kismet/GameplayStatics.h"

namespace
{
	bool GetBoolProp(const UObject* Obj, FName Name, bool& Out)
	{
		if (!Obj) return false;
		if (const FBoolProperty* P = FindFProperty<FBoolProperty>(Obj->GetClass(), Name)) { Out = P->GetPropertyValue_InContainer(Obj); return true; }
		return false;
	}
	void SetBoolProp(UObject* Obj, FName Name, bool bValue)
	{
		if (!Obj) return;
		if (const FBoolProperty* P = FindFProperty<FBoolProperty>(Obj->GetClass(), Name)) P->SetPropertyValue_InContainer(Obj, bValue);
	}
	bool GetIntProp(const UObject* Obj, FName Name, int32& Out)
	{
		if (!Obj) return false;
		if (const FIntProperty* P = FindFProperty<FIntProperty>(Obj->GetClass(), Name)) { Out = P->GetPropertyValue_InContainer(Obj); return true; }
		return false;
	}
	bool GetByteProp(const UObject* Obj, FName Name, int32& Out)
	{
		if (!Obj) return false;
		if (const FByteProperty* P = FindFProperty<FByteProperty>(Obj->GetClass(), Name)) { Out = P->GetPropertyValue_InContainer(Obj); return true; }
		if (const FEnumProperty* E = FindFProperty<FEnumProperty>(Obj->GetClass(), Name))
		{
			Out = static_cast<int32>(E->GetUnderlyingProperty()->GetSignedIntPropertyValue(E->ContainerPtrToValuePtr<void>(Obj)));
			return true;
		}
		return false;
	}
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
				if (const FBoolProperty* B = CastField<FBoolProperty>(*It)) { Out = B->GetPropertyValue_InContainer(Elem); return true; }
		}
		return false;
	}
	float Smooth(float A) { A = FMath::Clamp(A, 0.f, 1.f); return A * A * (3.f - 2.f * A); }
	/** 0..1..0 envelope with a quick attack, used for the shaking. */
	float ShakeEnvelope(float T, float Len) { if (Len <= 0.f) return 0.f; const float A = FMath::Clamp(T / Len, 0.f, 1.f); return FMath::Min(1.f, A * 6.f) * (1.f - A); }
}

ADoborokuQuakeBuildings::ADoborokuQuakeBuildings()
{
	PrimaryActorTick.bCanEverTick = true;
	Root = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
	RootComponent = Root;
}

#if WITH_EDITOR
void ADoborokuQuakeBuildings::OnConstruction(const FTransform& Transform)
{
	Super::OnConstruction(Transform);
	for (AActor* A : RubbleActors)
		if (A && !A->IsTemporarilyHiddenInEditor()) A->SetIsTemporarilyHiddenInEditor(true);
}
#endif

void ADoborokuQuakeBuildings::BeginPlay()
{
	Super::BeginPlay();
	Rest.Reset();
	for (int32 I = 0; I < TargetHouses.Num(); ++I)
	{
		FHouseRest R;
		AStaticMeshActor* H = TargetHouses[I];
		if (H && H->GetStaticMeshComponent())
		{
			UStaticMeshComponent* C = H->GetStaticMeshComponent();
			C->SetMobility(EComponentMobility::Movable);
			R.Transform = H->GetActorTransform();
			R.Mesh = C->GetStaticMesh();
			for (UMaterialInterface* M : C->OverrideMaterials) R.Overrides.Add(M);
			if (R.Mesh && DamagedMesh)
			{
				const FBox N = R.Mesh->GetBoundingBox();
				const FBox B = DamagedMesh->GetBoundingBox();
				const FVector S = H->GetActorScale3D();
				const FVector NS = N.GetSize() * S, BS = B.GetSize();
				const float K = FMath::Min(NS.X / FMath::Max(BS.X, 1.f), NS.Y / FMath::Max(BS.Y, 1.f));
				R.DamagedScale = FVector(K);
				const FVector NC = N.GetCenter() * S, BC = B.GetCenter() * K;
				R.DamagedOffset = FVector(NC.X - BC.X, NC.Y - BC.Y, N.Min.Z * S.Z - B.Min.Z * K);
			}
			if (R.Mesh && ReinforcedMesh)
			{
				// fit the braced house into the same footprint, standing on the same ground
				const FBox N = R.Mesh->GetBoundingBox();
				const FBox B = ReinforcedMesh->GetBoundingBox();
				const FVector S = R.Transform.GetScale3D();
				const FVector NS = N.GetSize() * S, BS = B.GetSize();
				const float K = FMath::Min(NS.X / FMath::Max(BS.X, 1.f), NS.Y / FMath::Max(BS.Y, 1.f));
				R.ReinforcedScale = FVector(K);
				const FVector NC = N.GetCenter() * S, BC = B.GetCenter() * K;
				R.ReinforcedOffset = FVector(NC.X - BC.X, NC.Y - BC.Y, N.Min.Z * S.Z - B.Min.Z * K);
			}
		}
		R.LeanSign = (I % 2 == 0) ? 1.f : -1.f;
		Rest.Add(R);
	}
	RubbleRest.Reset();
	for (AActor* A : RubbleActors)
	{
		if (!A) continue;
		RubbleRest.Add(A, A->GetActorLocation());
		DoborokuShows::SetHidden(A, true);
	}
	SetBlocking(false);

	FActorSpawnParameters P;
	P.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
	ViewCamera = GetWorld()->SpawnActor<ACameraActor>(GetActorLocation(), FRotator::ZeroRotator, P);
	if (ViewCamera && ViewCamera->GetCameraComponent()) ViewCamera->GetCameraComponent()->bConstrainAspectRatio = false;
}

void ADoborokuQuakeBuildings::EndPlay(const EEndPlayReason::Type Reason)
{
	HideMessage();
	if (Running != EQuakeSequence::Idle || Queued != EQuakeSequence::Idle) SetBlocking(false);
	DoborokuShows::Release(this);
	Super::EndPlay(Reason);
}

bool ADoborokuQuakeBuildings::ReadRules(bool& bDamaged, bool& bReinforced) const
{
	const AGameStateBase* GS = GetWorld() ? GetWorld()->GetGameState() : nullptr;
	return GetStructArrayBool(GS, TEXT("DamageStates"), DamageIndex, TEXT("IsActive"), bDamaged)
		&& GetStructArrayBool(GS, TEXT("DisasterPreventionStates"), PreventionIndex, TEXT("IsBuilt"), bReinforced);
}

void ADoborokuQuakeBuildings::ApplyHouses(bool bReinforced, float DamageAlpha, float ShakeOffset)
{
	for (int32 I = 0; I < TargetHouses.Num() && I < Rest.Num(); ++I)
	{
		AStaticMeshActor* H = TargetHouses[I];
		const FHouseRest& R = Rest[I];
		if (!H || !H->GetStaticMeshComponent()) continue;
		UStaticMeshComponent* C = H->GetStaticMeshComponent();
		const bool bBroken = DamageAlpha > 0.f && DamagedMesh && !bReinforced;
		UStaticMesh* Want = bBroken ? DamagedMesh.Get() : (bReinforced && ReinforcedMesh) ? ReinforcedMesh.Get() : R.Mesh.Get();
		if (C->GetStaticMesh() != Want)
		{
			C->SetStaticMesh(Want);
			// the braced house uses its own materials; the normal house gets its overrides back
			C->EmptyOverrideMaterials();
			if (Want == R.Mesh) for (int32 M = 0; M < R.Overrides.Num(); ++M) if (R.Overrides[M]) C->SetMaterial(M, R.Overrides[M]);
		}

		FTransform T = R.Transform;
		if (bBroken)
		{
			T.SetScale3D(R.DamagedScale);
			T.AddToTranslation(R.Transform.GetRotation().RotateVector(FVector(R.DamagedOffset.X, R.DamagedOffset.Y, 0.f)) + FVector(0.f, 0.f, R.DamagedOffset.Z));
		}
		else if (bReinforced && ReinforcedMesh)
		{
			T.SetScale3D(R.ReinforcedScale);
			T.AddToTranslation(R.Transform.GetRotation().RotateVector(FVector(R.ReinforcedOffset.X, R.ReinforcedOffset.Y, 0.f)) + FVector(0.f, 0.f, R.ReinforcedOffset.Z));
		}
		const float A = FMath::Clamp(DamageAlpha, 0.f, 1.f);
		const FQuat Lean(FVector(0.f, 1.f, 0.f), FMath::DegreesToRadians(LeanDegrees * R.LeanSign * A));
		T.SetRotation(Lean * T.GetRotation());
		const float Ph = I * 1.7f;
		T.AddToTranslation(FVector(FMath::Sin(ShakeOffset * 37.f + Ph), FMath::Cos(ShakeOffset * 29.f + Ph), 0.f) * (ShakeAmplitude * 0.4f) * (ShakeOffset > 0.f ? 1.f : 0.f)
			- FVector(0.f, 0.f, SinkDepth * A));
		H->SetActorTransform(T);
	}
}

void ADoborokuQuakeBuildings::ApplyRubble(bool bVisible, float Alpha, bool bDrop)
{
	const float A = FMath::Clamp(Alpha, 0.f, 1.f);
	if (!bShowRubble) bVisible = false;
	int32 I = 0;
	for (auto& P : RubbleRest)
	{
		if (!P.Key) continue;
		DoborokuShows::SetHidden(P.Key, !bVisible);
		if (bDrop)
		{
			// the rubble falls off the breaking house (staggered a little per piece) and lands with a small bounce
			const float D = FMath::Clamp((A - 0.08f * (I % 4)) / (1.f - 0.24f), 0.f, 1.f);
			const float Fall = 900.f * (1.f - D * D);
			const float Bounce = D >= 1.f ? 0.f : 60.f * FMath::Max(0.f, FMath::Sin(PI * FMath::Clamp((D - 0.85f) / 0.15f, 0.f, 1.f)));
			P.Key->SetActorLocation(P.Value + FVector(0.f, 0.f, Fall + Bounce));
		}
		else
		{
			P.Key->SetActorLocation(P.Value - FVector(0.f, 0.f, 400.f * (1.f - A)));
		}
		++I;
	}
}

bool ADoborokuQuakeBuildings::IsOtherwiseBlocked() const
{
	return !DoborokuShows::IsSlotFree(this) || DoborokuShows::IsTurnBlockedIgnoringShows(GetWorld());
}

void ADoborokuQuakeBuildings::SetBlocking(bool bOn) const
{
	SetBoolProp(GetWorld() ? GetWorld()->GetGameState() : nullptr, TEXT("bQuakeEventBlocking"), bOn);
}

void ADoborokuQuakeBuildings::Queue(EQuakeSequence Seq)
{
	Queued = Seq;
	SetBlocking(true);
}

void ADoborokuQuakeBuildings::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	DoborokuShows::TickBeforeGameState(this);
	if (Running != EQuakeSequence::Idle) { TickSequence(DeltaSeconds); return; }

	bool bDamaged = false, bReinforced = false;
	if (!ReadRules(bDamaged, bReinforced)) return;
	const UObject* GS = GetWorld()->GetGameState();

	if (!bInitialized)
	{
		// new game or a return from a minigame: adopt the state without a show
		bInitialized = true;
		bShownDamaged = bDamaged;
		bShownReinforced = bReinforced;
		ApplyHouses(bReinforced, bDamaged ? 1.f : 0.f);
		ApplyRubble(bDamaged, 1.f);
		GetIntProp(GS, TEXT("DisasterEventCount"), LastDisasterCount);
		LastNoDamageSerial = DoborokuShows::GetNoDamageSerial();
		return;
	}

	if (Queued == EQuakeSequence::Idle && DoborokuShows::GetNoDamageSerial() != LastNoDamageSerial)
	{
		LastNoDamageSerial = DoborokuShows::GetNoDamageSerial();
		int32 DisasterType = 0;
		GetByteProp(GS, TEXT("LastDisasterType"), DisasterType);
		if (DisasterType == 1) Queue(EQuakeSequence::NoDamage);
	}

	if (Queued == EQuakeSequence::Idle)
	{
		int32 Count = 0;
		if (GetIntProp(GS, TEXT("DisasterEventCount"), Count) && Count != LastDisasterCount)
		{
			LastDisasterCount = Count;
			int32 DamageType = -1, DisasterType = 0;
			bool bDefended = false;
			GetIntProp(GS, TEXT("LastDisasterDamageType"), DamageType);
			GetBoolProp(GS, TEXT("DisasterDefendedScratch"), bDefended);
			GetByteProp(GS, TEXT("LastDisasterType"), DisasterType);
			if (bDefended && DamageType == DamageIndex) Queue(EQuakeSequence::Defended);
		}
	}
	if (Queued == EQuakeSequence::Idle)
	{
		if (bReinforced != bShownReinforced && bReinforced) Queue(EQuakeSequence::Reinforce);
		else if (bDamaged != bShownDamaged) Queue(bDamaged ? EQuakeSequence::Damage : EQuakeSequence::Repair);
		else if (bReinforced != bShownReinforced) { bShownReinforced = bReinforced; ApplyHouses(bReinforced, bShownDamaged ? 1.f : 0.f); }
	}
	if (Queued != EQuakeSequence::Idle && !IsOtherwiseBlocked()) StartSequence();
}

void ADoborokuQuakeBuildings::StartSequence()
{
	DoborokuShows::Acquire(this);
	Running = Queued;
	Queued = EQuakeSequence::Idle;
	Phase = 0;
	PhaseTime = 0.f;
	bJustEntered = true;
	// an earthquake starts on the whole town; the building shows (reinforce / repair) go straight to the houses
	CameraIn(Running == EQuakeSequence::Damage || Running == EQuakeSequence::Defended || Running == EQuakeSequence::NoDamage);
}

void ADoborokuQuakeBuildings::TickSequence(float Dt)
{
	PhaseTime += Dt;
	auto Next = [this]() { ++Phase; PhaseTime = 0.f; bJustEntered = true; };
	if (Phase == 0)
	{
		// reinforce: the build sound starts a little before the braced houses appear (2026-09-29)
		const float SEAt = FMath::Max(0.f, CameraBlendTime - 0.5f);
		if (Running == EQuakeSequence::Reinforce && PhaseTime >= SEAt && PhaseTime - Dt < SEAt)
			for (int32 B = 0; B < 2; ++B) UDoborokuAudioDirector::WorkSite(this, 7, B);   // hammer and saw together: the show is short
		if (PhaseTime < CameraBlendTime) return;
		Next();
	}
	const bool bEnter = bJustEntered;
	bJustEntered = false;

	switch (Running)
	{
	case EQuakeSequence::Damage:
	case EQuakeSequence::Defended:
	case EQuakeSequence::NoDamage:
		if (Phase == 1)
		{
			// the whole town shakes (seen from high above) so the cause is clear before the damage is shown
			if (bEnter)
			{
				ShowMessage(TEXT("{地震|じしん}が来た！"), TEXT("町中が大きくゆれている"));
				UDoborokuAudioDirector::PlaySE(this, EDoborokuSE::BoardQuake);
			}
			ShakeCamera(ShakeEnvelope(PhaseTime, ShakeTime));
			ApplyHouses(bShownReinforced, bShownDamaged ? 1.f : 0.f, PhaseTime + 0.001f);
			if (PhaseTime >= ShakeTime) { ShakeCamera(0.f); HideMessage(); Next(); }
		}
		else if (Phase == 2)
		{
			// the camera flies down to the houses the quake hit
			FVector OL; FRotator OR;
			DoborokuShows::QuakeOverview(OL, OR);
			const float A = Smooth(PhaseTime / FMath::Max(FlyTime, 0.01f));
			CamBase = FMath::Lerp(OL, CameraLocation, A);
			CamBaseRot = FMath::Lerp(OR, CameraRotation, A);
			if (ViewCamera) ViewCamera->SetActorLocationAndRotation(CamBase, CamBaseRot);
			ApplyHouses(bShownReinforced, bShownDamaged ? 1.f : 0.f, PhaseTime + 0.001f);
			if (PhaseTime >= FlyTime) Next();
		}
		else if (Phase == 3)
		{
			// at the houses: the aftershock breaks the unprotected ones (damaged model, leaning, rubble) / the braced ones stand
			const float Len = 1.6f;
			const float Env = ShakeEnvelope(PhaseTime, Len);
			if (PhaseTime < Len) ShakeCamera(Env * 0.6f);
			const float A = Running == EQuakeSequence::Damage ? Smooth(PhaseTime / Len) : 0.f;
			ApplyHouses(bShownReinforced, Running == EQuakeSequence::Damage ? FMath::Max(A, 0.001f) : (bShownDamaged ? 1.f : 0.f), PhaseTime < Len ? PhaseTime + 0.001f : 0.f);
			if (Running == EQuakeSequence::Damage)
			{
				ApplyRubble(A > 0.05f, A, true);
				// the house gives way in a cloud of dust, and the rubble raises more where it lands
				if (bEnter) { bBurstDone = false; bLandDone = false; }
				if (!bBurstDone && A > 0.12f)
				{
					bBurstDone = true;
					for (int32 H = 0; H < Rest.Num(); ++H)
						ADoborokuPuff::Burst(GetWorld(), Rest[H].Transform.GetLocation() + FVector(0.f, 0.f, 150.f), 1100.f, 8, 1500.f);
				}
				if (!bLandDone && A > 0.9f)
				{
					bLandDone = true;
					if (bShowRubble) for (auto& P : RubbleRest) if (P.Key) ADoborokuPuff::Spawn(GetWorld(), P.Value + FVector(0.f, 0.f, 60.f), 700.f, FLinearColor(0.62f, 0.53f, 0.42f), 1.4f, 180.f);
				}
			}
			if (PhaseTime >= Len && !bJustEntered && PhaseTime - Dt < Len)
			{
				ShakeCamera(0.f);
				UDoborokuAudioDirector::StopQuakeSE(this, 1.0f);   // the aftershock is over
				if (Running == EQuakeSequence::Defended) UDoborokuAudioDirector::PlaySE(this, EDoborokuSE::BoardDefend);
				if (Running == EQuakeSequence::Damage) { ApplyHouses(bShownReinforced, 1.f); ApplyRubble(true, 1.f); bShownDamaged = true; }
				if (Running == EQuakeSequence::Damage) ShowMessage(TEXT("{地震|じしん}で{建物|たてもの}がこわれた！"), TEXT("{耐震補強|たいしんほきょう}をしていなかったので、こわれてしまった"));
				else if (Running == EQuakeSequence::NoDamage) ShowMessage(TEXT("新しい{被害|ひがい}はなかったよ"), TEXT("{被害|ひがい}が出ている場所は{防災|ぼうさい}マスで直そう"));
				else if (!bShownReinforced) ShowMessage(TEXT("{建物|たてもの}は{大丈夫|だいじょうぶ}！\nグレードアップした{施設|しせつ}が{守|まも}ったよ！"), TEXT("安全ポイント +2"));
				else ShowMessage(TEXT("{建物|たてもの}は{大丈夫|だいじょうぶ}！\n{耐震補強|たいしんほきょう}のおかげだよ！"), TEXT("安全ポイント +2"));
			}
			if (PhaseTime >= Len + MessageTime) { HideMessage(); CameraOut(); Next(); }
		}
		else if (PhaseTime >= CameraBlendTime) EndSequence();
		break;

	case EQuakeSequence::Reinforce:
		if (Phase == 1)
		{
			// the houses drop out of sight for a moment and come back braced
			const float Half = 0.6f;
			if (PhaseTime >= Half && !bShownReinforced)
				for (int32 H = 0; H < Rest.Num(); ++H)
					ADoborokuPuff::Burst(GetWorld(), Rest[H].Transform.GetLocation() + FVector(0.f, 0.f, 100.f), 1000.f, 6, 1100.f, FLinearColor(0.72f, 0.70f, 0.66f), 1.4f);
			if (bEnter)
			{
				ShowMessage(TEXT("{建物|たてもの}を{耐震補強|たいしんほきょう}したよ！"), FString::Printf(TEXT("安全ポイント +%d"), ReinforcePoints));
			}
			if (PhaseTime >= Half && !bShownReinforced) { bShownReinforced = true; ApplyHouses(true, bShownDamaged ? 1.f : 0.f); }
			if (PhaseTime >= MessageTime) { HideMessage(); CameraOut(); Next(); }
		}
		else if (PhaseTime >= CameraBlendTime) EndSequence();
		break;

	case EQuakeSequence::Repair:
		if (Phase == 1)
		{
			if (bEnter) ShowMessage(TEXT("{建物|たてもの}を直した！"), TEXT("町が元どおりだ！"));
			const float A = 1.f - Smooth(PhaseTime / 1.5f);
			ApplyHouses(bShownReinforced, A);
			ApplyRubble(A > 0.02f, A);
			if (PhaseTime >= MessageTime)
			{
				bShownDamaged = false;
				ApplyHouses(bShownReinforced, 0.f);
				ApplyRubble(false, 0.f);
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

void ADoborokuQuakeBuildings::EndSequence()
{
	Running = EQuakeSequence::Idle;
	HideMessage();
	ShakeCamera(0.f);
	UDoborokuAudioDirector::StopQuakeSE(this, 0.5f);
	SetBlocking(false);
	DoborokuShows::Release(this);
}

void ADoborokuQuakeBuildings::ShowMessage(const FString& Main, const FString& Sub)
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

void ADoborokuQuakeBuildings::HideMessage()
{
	if (MessageWidget) { MessageWidget->RemoveFromParent(); MessageWidget = nullptr; }
}

void ADoborokuQuakeBuildings::CameraIn(bool bOverview)
{
	APlayerController* PC = UGameplayStatics::GetPlayerController(this, 0);
	if (!PC || !ViewCamera) return;
	if (bOverview) DoborokuShows::QuakeOverview(CamBase, CamBaseRot);
	else { CamBase = CameraLocation; CamBaseRot = CameraRotation; }
	ViewCamera->SetActorLocationAndRotation(CamBase, CamBaseRot);
	PreviousViewTarget = PC->GetViewTarget();
	PC->SetViewTargetWithBlend(ViewCamera, CameraBlendTime, VTBlend_Cubic);
}

void ADoborokuQuakeBuildings::CameraOut()
{
	APlayerController* PC = UGameplayStatics::GetPlayerController(this, 0);
	if (!PC) return;
	AActor* Back = PreviousViewTarget ? PreviousViewTarget.Get() : PC->GetPawn();
	if (Back) PC->SetViewTargetWithBlend(Back, CameraBlendTime, VTBlend_Cubic);
}

void ADoborokuQuakeBuildings::ShakeCamera(float Alpha)
{
	if (!ViewCamera) return;
	const float T = GetWorld()->GetTimeSeconds();
	const FVector Off = FVector(FMath::Sin(T * 41.f), FMath::Sin(T * 53.f + 1.3f), FMath::Sin(T * 47.f + 2.1f) * 0.5f) * ShakeAmplitude * Alpha;
	const FRotator Tilt(FMath::Sin(T * 37.f) * 0.8f * Alpha, 0.f, FMath::Sin(T * 43.f + 0.7f) * 1.2f * Alpha);
	ViewCamera->SetActorLocationAndRotation(CamBase + Off * (CamBase.Z > 30000.f ? 3.f : 1.f), CamBaseRot + Tilt);
}
