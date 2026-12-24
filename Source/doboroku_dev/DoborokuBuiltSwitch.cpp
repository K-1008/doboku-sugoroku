#include "DoborokuBuiltSwitch.h"
#include "DoborokuGameLibrary.h"
#include "DoborokuShowArbiter.h"
#include "DoborokuAudioDirector.h"
#include "DoborokuPuff.h"
#include "EngineUtils.h"
#include "GameFramework/GameStateBase.h"
#include "GameFramework/PlayerController.h"
#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "Blueprint/UserWidget.h"
#include "Components/TextBlock.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/StaticMeshActor.h"
#include "Components/WidgetComponent.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Materials/MaterialInterface.h"
#include "Components/MeshComponent.h"
#include "Engine/Texture2D.h"
#include "DoborokuUpgradeFxWidget.h"
#include "Kismet/GameplayStatics.h"
#include "NiagaraComponent.h"
#include "NiagaraFunctionLibrary.h"
#include "NiagaraSystem.h"

/** The board's light is strong: the roller's bright yellow and light grey turned into flat patches. About half as bright keeps
 *  the shading; the race uses the same mesh under a weaker light and stays as it is. */
static void CalmRollerPaint(UStaticMeshComponent* Mesh)
{
	for (int32 I = 0; Mesh && I < Mesh->GetNumMaterials(); ++I)
	{
		if (UMaterialInstanceDynamic* M = Mesh->CreateDynamicMaterialInstance(I))
		{
			M->SetVectorParameterValue(TEXT("DiffuseColor"), FLinearColor::Black);
			M->SetScalarParameterValue(TEXT("DiffuseColorMapWeight"), 0.5f);
		}
	}
}

namespace
{
	// Array<UserDefinedStruct>[Index].Field (user-defined struct fields are named "Field_<n>_<GUID>")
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

	// Calls a Blueprint function with no inputs and one bool output (e.g. GameState.IsTurnInputBlocked).
	bool CallBoolFunction(UObject* Obj, FName FuncName, bool& Out)
	{
		if (!Obj) return false;
		UFunction* F = Obj->FindFunction(FuncName);
		if (!F) return false;
		uint8* Buf = static_cast<uint8*>(FMemory_Alloca(FMath::Max<int32>(F->ParmsSize, 1)));
		FMemory::Memzero(Buf, F->ParmsSize);
		for (TFieldIterator<FProperty> It(F); It && It->HasAnyPropertyFlags(CPF_Parm); ++It) It->InitializeValue_InContainer(Buf);
		Obj->ProcessEvent(F, Buf);
		bool bFound = false;
		for (TFieldIterator<FProperty> It(F); It && It->HasAnyPropertyFlags(CPF_Parm); ++It)
		{
			if (It->HasAnyPropertyFlags(CPF_OutParm))
				if (const FBoolProperty* B = CastField<FBoolProperty>(*It)) { Out = B->GetPropertyValue_InContainer(Buf); bFound = true; }
		}
		for (TFieldIterator<FProperty> It(F); It && It->HasAnyPropertyFlags(CPF_Parm); ++It) It->DestroyValue_InContainer(Buf);
		return bFound;
	}

	void SetBoolProp(UObject* Obj, FName Name, bool bValue)
	{
		if (!Obj) return;
		if (FBoolProperty* P = FindFProperty<FBoolProperty>(Obj->GetClass(), Name)) P->SetPropertyValue_InContainer(Obj, bValue);
	}

}

ADoborokuBuiltSwitch::ADoborokuBuiltSwitch()
{
	PrimaryActorTick.bCanEverTick = true;
	RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
	UpgradeIcon = CreateDefaultSubobject<UWidgetComponent>(TEXT("UpgradeIcon"));
	UpgradeIcon->SetupAttachment(RootComponent);
	UpgradeIcon->SetWidgetSpace(EWidgetSpace::Screen);
	UpgradeIcon->SetDrawSize(FVector2D(117.f, 45.f));
	UpgradeIcon->SetPivot(FVector2D(0.5f, 1.f));
	UpgradeIcon->SetWidgetClass(UDoborokuWorldIconWidget::StaticClass());
	UpgradeIcon->SetVisibility(false);
	UpgradeIcon->SetCollisionEnabled(ECollisionEnabled::NoCollision);
}

void ADoborokuBuiltSwitch::OnConstruction(const FTransform& Transform)
{
	Super::OnConstruction(Transform);
#if WITH_EDITOR
	for (AActor* A : ShowWhenBuilt) if (A) A->SetIsTemporarilyHiddenInEditor(true);
	for (AActor* A : ShowAfterBuilt) if (A) A->SetIsTemporarilyHiddenInEditor(true);
#endif
}

void ADoborokuBuiltSwitch::BeginPlay()
{
	Super::BeginPlay();
	RestLocations.Reset();
	RestScales.Reset();
	for (AActor* A : ShowWhenBuilt)
	{
		RestLocations.Add(A ? A->GetActorLocation() : FVector::ZeroVector);
		RestScales.Add(A ? A->GetActorScale3D() : FVector::OneVector);
	}
	AfterRestLocations.Reset();
	AfterRestScales.Reset();
	for (AActor* A : ShowAfterBuilt)
	{
		AfterRestLocations.Add(A ? A->GetActorLocation() : FVector::ZeroVector);
		AfterRestScales.Add(A ? A->GetActorScale3D() : FVector::OneVector);
	}
	Revealed.Init(false, ShowWhenBuilt.Num());
	Apply(false);
	bHaveApplied = false;
	if (UpgradeIcon)
	{
		UpgradeIcon->SetWorldLocation(GetActorLocation() + UpgradeIconOffset);
		UpgradeIcon->SetVisibility(false);
		UpgradeIcon->InitWidget();
		if (UDoborokuWorldIconWidget* W = Cast<UDoborokuWorldIconWidget>(UpgradeIcon->GetUserWidgetObject()))
			W->SetIcon(LoadObject<UTexture2D>(nullptr, TEXT("/Game/Doboroku/UI/ConstructionV2/T_UG_Effect_Safety.T_UG_Effect_Safety")));
	}   // the rules may not be initialised yet; the first real read applies immediately
	if (bPlayShow || bUpgradeShow)
	{
		FActorSpawnParameters P;
		P.ObjectFlags |= RF_Transient;
		ViewCamera = GetWorld()->SpawnActor<ACameraActor>(ACameraActor::StaticClass(), GetActorLocation() + CameraOffset, CameraRotation, P);
		if (ViewCamera) ViewCamera->GetCameraComponent()->bConstrainAspectRatio = false;
	}
}

void ADoborokuBuiltSwitch::EndPlay(const EEndPlayReason::Type Reason)
{
	HideMessage();
	EndGlow();
	RestoreAfterShow();
	DestroyRoller(); UDoborokuAudioDirector::StopPavingSE(this, 0.3f);
	if (bQueued || bRunning || bUpgradeQueued || bUpgradeRunning) SetBlocking(false);
	DoborokuShows::Release(this);
	Super::EndPlay(Reason);
}

void ADoborokuBuiltSwitch::Apply(bool bBuilt)
{
	for (int32 i = 0; i < ShowWhenBuilt.Num(); ++i)
	{
		AActor* A = ShowWhenBuilt[i];
		if (!A) continue;
		DoborokuShows::SetHidden(A, !bBuilt);
		if (RestLocations.IsValidIndex(i)) A->SetActorLocation(RestLocations[i]);
		if (RestScales.IsValidIndex(i)) A->SetActorScale3D(RestScales[i]);
	}
	for (int32 i = 0; i < ShowAfterBuilt.Num(); ++i)
	{
		AActor* A = ShowAfterBuilt[i];
		if (!A) continue;
		DoborokuShows::SetHidden(A, !bBuilt);
		if (AfterRestLocations.IsValidIndex(i)) A->SetActorLocation(AfterRestLocations[i]);
		if (AfterRestScales.IsValidIndex(i)) A->SetActorScale3D(AfterRestScales[i]);
	}
	for (AActor* A : HideWhenBuilt) if (A) DoborokuShows::SetHidden(A, bBuilt);
	if (bBuilt)
		for (AActor* A : LevelWhenBuilt)
			if (A) { FRotator R = A->GetActorRotation(); R.Pitch = 0.f; R.Roll = 0.f; A->SetActorRotation(R); }
	bShownBuilt = bBuilt;
	bHaveApplied = true;
}

void ADoborokuBuiltSwitch::FinaleShowBefore()
{
	FinaleState = 0;
	Apply(false);
	if (UpgradeIcon) UpgradeIcon->SetVisibility(false);
}

void ADoborokuBuiltSwitch::FinaleReveal(float Alpha)
{
	const int32 N = ShowWhenBuilt.Num();
	Alpha = FMath::Clamp(Alpha, 0.f, 1.f);
	if (FinaleState == 2) return;
	if (FinaleState == 0)
	{
		FinaleState = 1;
		Revealed.Init(false, N);
		Apply(true);   // everything at its place, the old parts hidden; the new parts are pushed back under the ground below
		for (AActor* A : ShowWhenBuilt) if (A) DoborokuShows::SetHidden(A, true);
		for (int32 j = 0; j < ShowAfterBuilt.Num(); ++j) GrowAfter(j, 0.f);
	}
	// the parts rise first; a dam's water then runs out over the second part of the time
	const float Split = ShowAfterBuilt.Num() > 0 ? 0.6f : 1.f;
	const float RiseAlpha = FMath::Clamp(Alpha / Split, 0.f, 1.f);
	for (int32 i = 0; i < N; ++i)
	{
		AActor* A = ShowWhenBuilt[i];
		if (!A || !RestLocations.IsValidIndex(i)) continue;
		const float Start = N > 1 ? 0.5f * i / (N - 1) : 0.f;
		const float T = FMath::Clamp((RiseAlpha - Start) / 0.5f, 0.f, 1.f);
		if (T <= 0.f) continue;
		DoborokuShows::SetHidden(A, false);
		if (Revealed.IsValidIndex(i) && !Revealed[i])
		{
			Revealed[i] = true;
			// construction dust round the foot of the piece, as in the build show
			FVector O, E;
			A->GetActorBounds(false, O, E);
			const float R = FMath::Clamp(FMath::Max(E.X, E.Y), 300.f, 4000.f);
			ADoborokuPuff::Burst(GetWorld(), FVector(O.X, O.Y, RestLocations[i].Z - E.Z * 0.2f), R * 0.85f,
				FMath::Clamp(FMath::RoundToInt(R / 350.f), 4, 10), FMath::Clamp(R * 0.9f, 600.f, 2600.f), FLinearColor(0.70f, 0.64f, 0.55f), 2.0f, 200.f);
		}
		const float Ease = T * T * (3.f - 2.f * T);
		A->SetActorLocation(RestLocations[i] - FVector(0.f, 0.f, RiseDepth * (1.f - Ease)));
	}
	const int32 M = ShowAfterBuilt.Num();
	if (M > 0 && Alpha > Split)
	{
		const float WaterAlpha = (Alpha - Split) / (1.f - Split);
		for (int32 j = 0; j < M; ++j)
		{
			const float Start = M > 1 ? 0.5f * j / (M - 1) : 0.f;
			GrowAfter(j, FMath::Clamp((WaterAlpha - Start) / 0.5f, 0.f, 1.f));
		}
	}
	if (Alpha >= 1.f)
	{
		FinaleState = 2;
		Apply(true);
		if (UpgradeIcon) UpgradeIcon->SetVisibility(bShownUpgraded);
	}
}

void ADoborokuBuiltSwitch::SetBlocking(bool bOn) const
{
	// the flag is shared by every construction show: one show ending must not drop it while another is still queued
	// or running (the other only raises it again on its own Tick, which may come after the GameState's this frame)
	if (!bOn && GetWorld())
		for (TActorIterator<ADoborokuBuiltSwitch> It(GetWorld()); It; ++It)
			if (*It != this && (It->bQueued || It->bRunning || It->bUpgradeQueued || It->bUpgradeRunning)) return;
	SetBoolProp(GetWorld() ? GetWorld()->GetGameState() : nullptr, TEXT("bConstructionEventBlocking"), bOn);
}

bool ADoborokuBuiltSwitch::IsOtherwiseBlocked() const
{
	// ignores every queued map show (not just this one) — see DoborokuShowArbiter.h
	return DoborokuShows::IsTurnBlockedIgnoringShows(GetWorld());
}

void ADoborokuBuiltSwitch::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	DoborokuShows::TickBeforeGameState(this);
	if (bFinaleHold) return;   // the town finale drives this site
	if (bRunning) { SetBlocking(true); TickShow(DeltaSeconds); return; }
	if (bUpgradeRunning) { SetBlocking(true); TickUpgrade(DeltaSeconds); return; }

	AGameStateBase* GS = GetWorld() ? GetWorld()->GetGameState() : nullptr;
	bool bBuilt = false;
	if (!GetStructArrayBool(GS, StateArray, MajorIndex, TEXT("IsBuilt"), bBuilt)) return;

	// grade-up: adopt the state on the first read, then play the show once the facility itself is on screen
	if (bUpgradeShow)
	{
		bool bUp = false;
		GetStructArrayBool(GS, StateArray, MajorIndex, TEXT("IsUpgraded"), bUp);
		if (!bUpgradeInit) { bUpgradeInit = true; bShownUpgraded = bUp; if (UpgradeIcon) UpgradeIcon->SetVisibility(bUp); }
		else if (bUp && !bShownUpgraded && bShownBuilt && !bQueued && !bUpgradeQueued) { bUpgradeQueued = true; SetBlocking(true); }
		else if (!bUp && bShownUpgraded) { bShownUpgraded = false; if (UpgradeIcon) UpgradeIcon->SetVisibility(false); }
		if (bUpgradeQueued)
		{
			SetBlocking(true);
			if (DoborokuShows::IsSlotFree(this) && !IsOtherwiseBlocked()) StartUpgrade();
			return;
		}
	}

	// first read (new game / return from a minigame): show the current state at once
	if (!bHaveApplied) { Apply(bBuilt); return; }

	if (bBuilt != bShownBuilt && !bQueued)
	{
		if (bBuilt && bPlayShow) { bQueued = true; SetBlocking(true); }
		else if (!bWaitForTurnUnblocked) { Apply(bBuilt); return; }
		else
		{
			bool bBlocked = false;
			CallBoolFunction(GS, TEXT("IsTurnInputBlocked"), bBlocked);
			if (!bBlocked) Apply(bBuilt);
			return;
		}
	}

	if (bQueued)
	{
		SetBlocking(true);   // another show ending may have cleared the shared flag
		if (DoborokuShows::IsSlotFree(this) && !IsOtherwiseBlocked()) StartShow();
	}
}

void ADoborokuBuiltSwitch::StartShow()
{
	DoborokuShows::Acquire(this);
	bQueued = false;
	bRunning = true;
	Phase = 0;
	PhaseTime = 0.f;
	bJustEntered = true;
	bBuildSEPlayed = false;
	for (bool& B : Revealed) B = false;
	FVector CamLoc = GetActorLocation() + CameraOffset;
	FRotator CamRot = CameraRotation;
	if (RollerMesh && RollerPathCount > 0)
	{
		HideForShow();
		BuildRollerPath();
		FActorSpawnParameters SP;
		SP.ObjectFlags |= RF_Transient;
		SP.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
		FVector Dir;
		const FVector P0 = RollerPoint(0.f, Dir);
		Roller = GetWorld()->SpawnActor<AStaticMeshActor>(AStaticMeshActor::StaticClass(), P0 + FVector(0.f, 0.f, RollerZOffset), FRotator(0.f, Dir.Rotation().Yaw + RollerYawOffset, 0.f), SP);
		if (Roller)
		{
			Roller->SetMobility(EComponentMobility::Movable);
			Roller->GetStaticMeshComponent()->SetStaticMesh(RollerMesh);
			Roller->GetStaticMeshComponent()->SetCollisionEnabled(ECollisionEnabled::NoCollision);
			CalmRollerPaint(Roller->GetStaticMeshComponent());
			Roller->SetActorScale3D(RollerScale);
			SpawnRollerDust();
		}
		CamLoc = P0 + RollerCameraOffset;
		CamRot = RollerCameraRotation;
	}
	APlayerController* PC = UGameplayStatics::GetPlayerController(this, 0);
	if (PC && ViewCamera)
	{
		ViewCamera->SetActorLocationAndRotation(CamLoc, CamRot);
		PreviousViewTarget = PC->GetViewTarget();
		PC->SetViewTargetWithBlend(ViewCamera, CameraBlendTime, VTBlend_Cubic);
	}
}

void ADoborokuBuiltSwitch::BuildRollerPath()
{
	const int32 N = ShowWhenBuilt.Num();
	const int32 NP = FMath::Min(RollerPathCount, N);
	RollerTiles.Reset();
	ShowParam.Init(-1.f, N);
	HideParam.Init(-1.f, HideWhenBuilt.Num());
	FVector PrevEnd = FVector::ZeroVector;
	float S = 0.f;
	for (int32 i = 0; i < NP; ++i)
	{
		AActor* A = ShowWhenBuilt[i];
		if (!A || !RestLocations.IsValidIndex(i)) continue;
		const FVector C = RestLocations[i];
		FVector Ax = A->GetActorRightVector();   // the tile's length runs along its local Y
		Ax.Z = 0.f;
		Ax.Normalize();
		const float Len = 1500.f * RestScales[i].Y;
		FVector E1 = C - Ax * Len * 0.5f, E2 = C + Ax * Len * 0.5f;
		if (RollerTiles.Num() == 0)
		{
			const FVector NextC = (i + 1 < NP && RestLocations.IsValidIndex(i + 1)) ? RestLocations[i + 1] : E2;
			if (FVector::DistSquared2D(E1, NextC) < FVector::DistSquared2D(E2, NextC)) Swap(E1, E2);
		}
		else
		{
			if (FVector::DistSquared2D(E2, PrevEnd) < FVector::DistSquared2D(E1, PrevEnd)) Swap(E1, E2);
		}
		FRollerTile T;
		T.Index = i;
		T.Start = FVector(E1.X, E1.Y, C.Z);
		T.Dir = (E2 - E1).GetSafeNormal2D();
		if (RollerTiles.Num() > 0)
		{
			// gap between two tiles: curve across it, leaving along the previous piece and arriving along this one
			const FVector PrevDir = RollerTiles.Last().Dir;
			const float Chord = FVector::Dist2D(PrevEnd, T.Start);
			// overlapping (mitred) pieces start behind the previous end, and tiny gaps need no curve: a
			// Bezier there makes a little loop and the roller spins on the spot
			const bool bCurve = Chord > 700.f && FVector::DotProduct((T.Start - PrevEnd).GetSafeNormal2D(), PrevDir) > -0.2f;
			// a dead-end branch: straight back over the piece just paved, then on the other way
			T.bBackGap = Chord > 700.f && FVector::DotProduct((T.Start - PrevEnd).GetSafeNormal2D(), PrevDir) < -0.9f
				&& FVector::DotProduct(T.Dir, PrevDir) < -0.7f;
			T.RevDir = PrevDir;
			if (!bCurve && !T.bBackGap)
			{
				T.Enter = FMath::Clamp(FVector::DotProduct(PrevEnd - T.Start, T.Dir), 0.f, Len * 0.5f);
				T.EnterOffset = PrevEnd - (T.Start + T.Dir * T.Enter);
				T.EnterOffset.Z = 0.f;
			}
			const float H = bCurve ? Chord * 0.55f : 0.f;
			T.GapFrom = PrevEnd;
			T.GapC1 = PrevEnd + PrevDir * H;
			T.GapC2 = T.Start - T.Dir * H;
			float GL = 0.f;
			FVector Q = PrevEnd;
			for (int32 k = 1; k <= 16; ++k)
			{
				const float U = k / 16.f, V = 1.f - U;
				const FVector B = V * V * V * T.GapFrom + 3.f * V * V * U * T.GapC1 + 3.f * V * U * U * T.GapC2 + U * U * U * T.Start;
				GL += FVector::Dist2D(Q, B);
				Q = B;
			}
			T.GapLen = (bCurve || T.bBackGap) ? GL : 0.f;
			S += T.GapLen;
		}
		T.Length = Len;
		T.Span = Len - T.Enter;
		T.S0 = S;
		S += T.Span;
		PrevEnd = E2;
		RollerTiles.Add(T);
	}
	RollerTotal = S;
	auto Nearest = [this](const FVector& P)
	{
		float Best = TNumericLimits<float>::Max(), Param = 0.f;
		for (const FRollerTile& T : RollerTiles)
		{
			const float U = FMath::Clamp(FVector::DotProduct(P - T.Start, T.Dir), 0.f, T.Length);
			const float D = FVector::Dist2D(T.Start + T.Dir * U, P);
			if (D < Best) { Best = D; Param = T.S0 + FMath::Max(0.f, U - T.Enter); }
		}
		return Param;
	};
	for (int32 i = NP; i < N; ++i) if (RestLocations.IsValidIndex(i)) ShowParam[i] = Nearest(RestLocations[i]);
	for (int32 j = 0; j < HideWhenBuilt.Num(); ++j)
		if (HideWhenBuilt[j] && j >= NP) HideParam[j] = Nearest(HideWhenBuilt[j]->GetActorLocation());
}

FVector ADoborokuBuiltSwitch::RollerPointRaw(float D) const
{
	if (RollerTiles.Num() == 0) return GetActorLocation();
	D = FMath::Clamp(D, 0.f, RollerTotal);
	FVector Prev = RollerTiles[0].Start;
	for (const FRollerTile& T : RollerTiles)
	{
		if (D < T.S0 && T.GapLen > 0.f)
		{
			// inside the Bezier gap before this tile: walk the curve to arc length (T.S0 - T.GapLen) .. T.S0
			const float Want = D - (T.S0 - T.GapLen);
			float Acc = 0.f;
			FVector Q = T.GapFrom;
			for (int32 k = 1; k <= 16; ++k)
			{
				const float U = k / 16.f, V = 1.f - U;
				const FVector B = V * V * V * T.GapFrom + 3.f * V * V * U * T.GapC1 + 3.f * V * U * U * T.GapC2 + U * U * U * T.Start;
				const float Seg = FVector::Dist2D(Q, B);
				if (Acc + Seg >= Want)
				{
					const float A = Seg > 0.f ? (Want - Acc) / Seg : 1.f;
					FVector P = FMath::Lerp(Q, B, A);
					P.Z = FMath::Lerp(T.GapFrom.Z, T.Start.Z, (k - 1 + A) / 16.f);
					return P;
				}
				Acc += Seg;
				Q = B;
			}
			return T.Start;
		}
		if (D <= T.S0 + T.Span)
		{
			const float U = FMath::Max(0.f, D - T.S0);
			const float Fade = 1.f - FMath::SmoothStep(0.f, FMath::Min(1500.f, T.Span), U);
			return T.Start + T.Dir * (T.Enter + U) + T.EnterOffset * Fade;
		}
		Prev = T.Start + T.Dir * T.Length;
	}
	return Prev;
}

FVector ADoborokuBuiltSwitch::RollerPoint(float D, FVector& OutDir) const
{
	// heading from a point a little behind to a little ahead: the roller swings round corners instead of
	// snapping to each piece's direction
	OutDir = RollerTiles.Num() > 0 ? RollerTiles[0].Dir : FVector::ForwardVector;
	const float Look = 700.f;
	// around a dead-end reversal: keep facing the branch while driving out to its end and back (the roller
	// reverses), then swing round to the new heading over the first stretch of the next piece
	const float TurnLen = 900.f;
	for (int32 i = 1; i < RollerTiles.Num(); ++i)
	{
		const FRollerTile& T = RollerTiles[i];
		if (!T.bBackGap) continue;
		const FRollerTile& P = RollerTiles[i - 1];
		if (D >= P.S0 + P.Span - Look && D <= T.S0)
		{
			OutDir = T.RevDir;
			return RollerPointRaw(D);
		}
		if (D > T.S0 && D < T.S0 + TurnLen)
		{
			// rotate from RevDir to Dir through the side (the angle is ~180 degrees, so lerping would pass zero)
			const FVector R = T.RevDir;
			float Total = FMath::Atan2(R.X * T.Dir.Y - R.Y * T.Dir.X, R.X * T.Dir.X + R.Y * T.Dir.Y);
			if (FMath::Abs(Total) > PI - 0.01f) Total = PI;
			const float Ang = Total * FMath::SmoothStep(0.f, 1.f, (D - T.S0) / TurnLen);
			OutDir = FVector(R.X * FMath::Cos(Ang) - R.Y * FMath::Sin(Ang), R.X * FMath::Sin(Ang) + R.Y * FMath::Cos(Ang), 0.f).GetSafeNormal2D();
			return RollerPointRaw(D);
		}
	}
	const FVector Ahead = RollerPointRaw(D + Look), Behind = RollerPointRaw(D - Look);
	const FVector H = (Ahead - Behind).GetSafeNormal2D();
	if (!H.IsNearlyZero()) OutDir = H;
	return RollerPointRaw(D);
}

bool ADoborokuBuiltSwitch::TickRoller(float Dt, bool bEnter)
{
	if (bEnter) ShowMessage(StartMessage, TEXT(""));
	if (PhaseTime >= 2.2f) HideMessage();
	const float Lead = 0.5f;
	const float D = FMath::Max(0.f, PhaseTime - Lead) * RollerSpeed;
	const int32 N = ShowWhenBuilt.Num();

	// the paved tiles grow out behind the roller; the dirt under each one goes once it is fully paved
	for (const FRollerTile& T : RollerTiles)
	{
		AActor* A = ShowWhenBuilt[T.Index];
		if (!A) continue;
		const float P = FMath::Clamp((D - T.S0 + T.Enter) / FMath::Max(T.Length, 1.f), 0.f, 1.f);
		if (P <= 0.f) continue;
		if (!Revealed[T.Index]) { Revealed[T.Index] = true; DoborokuShows::SetHidden(A, false); }
		FVector Sc = RestScales[T.Index];
		Sc.Y *= FMath::Max(P, 0.01f);
		A->SetActorScale3D(Sc);
		A->SetActorLocation(T.Start + T.Dir * (T.Length * P * 0.5f));
		if (P >= 1.f && HideWhenBuilt.IsValidIndex(T.Index) && HideWhenBuilt[T.Index]) DoborokuShows::SetHidden(HideWhenBuilt[T.Index], true);
	}
	// everything else switches when the roller passes it
	bool bDone = D >= RollerTotal;
	for (int32 i = 0; i < N; ++i)
	{
		if (!ShowParam.IsValidIndex(i) || ShowParam[i] < 0.f) continue;
		AActor* A = ShowWhenBuilt[i];
		if (!A) continue;
		const float Start = Lead + ShowParam[i] / FMath::Max(RollerSpeed, 1.f);
		if (PhaseTime < Start) { bDone = false; continue; }
		if (!Revealed[i]) { Revealed[i] = true; DoborokuShows::SetHidden(A, false); }
		const float T = FMath::Clamp((PhaseTime - Start) / FMath::Max(RiseTime, 0.01f), 0.f, 1.f);
		if (T < 1.f) bDone = false;
		A->SetActorLocation(RestLocations[i] - FVector(0.f, 0.f, RiseDepth * FMath::Pow(1.f - T, 3.f)));
	}
	for (int32 j = 0; j < HideWhenBuilt.Num(); ++j)
		if (HideParam.IsValidIndex(j) && HideParam[j] >= 0.f && D >= HideParam[j] && HideWhenBuilt[j]) DoborokuShows::SetHidden(HideWhenBuilt[j], true);

	FVector Dir;
	const float DD = FMath::Min(D, RollerTotal);
	const FVector P = RollerPoint(DD, Dir);
	if (Roller && D < RollerTotal)
	{
		// a trail of dust behind the drum while it paves
		RollerPuffClock += Dt;
		if (RollerPuffClock >= 0.12f)
		{
			RollerPuffClock = 0.f;
			const FVector Back = P - Dir * 500.f + FVector(Dir.Y, -Dir.X, 0.f) * FMath::FRandRange(-350.f, 350.f);
			ADoborokuPuff::Spawn(GetWorld(), Back + FVector(0.f, 0.f, 80.f), FMath::FRandRange(500.f, 800.f), FLinearColor(0.66f, 0.60f, 0.52f), 1.3f, 120.f, 0.5f);
		}
	}
	if (Roller)
	{
		const float Buzz = D < RollerTotal ? FMath::Sin(PhaseTime * 45.f) * 5.f : 0.f;   // the vibrating drum
		Roller->SetActorLocationAndRotation(P + FVector(0.f, 0.f, RollerZOffset + Buzz), FRotator(0.f, Dir.Rotation().Yaw + RollerYawOffset, 0.f));
	}
	if (ViewCamera)
	{
		ViewCamera->SetActorLocation(FMath::VInterpTo(ViewCamera->GetActorLocation(), P + RollerCameraOffset, Dt, 2.5f));
		ViewCamera->SetActorRotation(RollerCameraRotation);
	}
	return bDone && D >= RollerTotal + 1500.f;
}

void ADoborokuBuiltSwitch::HammerWhile(float Dt, float Length)
{
	// four hammer blows (1.26 s). They used to come once, at the completion message, so the whole rise was silent and the
	// sound felt late (user 2026-12-23): now from the first moment, again and again until the facility stands.
	const float Before = PhaseTime - Dt;
	for (float T = 0.f; T == 0.f || T <= Length - 0.9f; T += 1.3f)
		if (PhaseTime >= T && (Before < T || (T == 0.f && Before <= 0.f)))
			UDoborokuAudioDirector::WorkSite(this, StateArray == TEXT("MajorConstructionStates") ? MajorIndex : MajorIndex + 3, FMath::RoundToInt(T / 1.3f));
}

void ADoborokuBuiltSwitch::GrowAfter(int32 I, float Alpha)
{
	AActor* A = ShowAfterBuilt.IsValidIndex(I) ? ShowAfterBuilt[I].Get() : nullptr;
	if (!A || !AfterRestLocations.IsValidIndex(I)) return;
	float Half = 50.f;
	if (const AStaticMeshActor* SMA = Cast<AStaticMeshActor>(A))
		if (const UStaticMesh* M = SMA->GetStaticMeshComponent()->GetStaticMesh()) Half = M->GetBoundingBox().GetExtent().X;
	Half *= AfterRestScales[I].X;
	const float K = FMath::Clamp(Alpha, 0.01f, 1.f);
	FVector Sc = AfterRestScales[I];
	Sc.X *= K;
	DoborokuShows::SetHidden(A, Alpha <= 0.f);
	A->SetActorScale3D(Sc);
	A->SetActorLocation(AfterRestLocations[I] - A->GetActorForwardVector() * Half * (1.f - K));
}

void ADoborokuBuiltSwitch::TickShow(float Dt)
{
	PhaseTime += Dt;
	const bool bEnter = bJustEntered;
	bJustEntered = false;
	auto Next = [this]() { ++Phase; PhaseTime = 0.f; bJustEntered = true; };
	const int32 N = ShowWhenBuilt.Num();
	const bool bPaired = HideWhenBuilt.Num() == N;

	switch (Phase)
	{
	case 0:   // camera blends over to the site
		if (PhaseTime >= CameraBlendTime) Next();
		break;

	case 1:   // the facility appears piece by piece (or the roller paves the road)
	{
		if (RollerTiles.Num() > 0)
		{
			// the road roller's sound runs from the moment it starts to drive until it has finished (user 2026-09-29)
				if (bEnter) UDoborokuAudioDirector::PlaySE(this, EDoborokuSE::RoadPaving);
				if (TickRoller(Dt, bEnter)) { UDoborokuAudioDirector::StopPavingSE(this, 0.5f); Next(); }
			break;
		}
		if (bEnter)
		{
			ShowMessage(StartMessage, TEXT(""));
			if (!bPaired) for (AActor* A : HideWhenBuilt) if (A) DoborokuShows::SetHidden(A, true);
		}
		for (int32 i = 0; i < N; ++i)
		{
			AActor* A = ShowWhenBuilt[i];
			if (!A || !RestLocations.IsValidIndex(i)) continue;
			const float Start = N > 1 ? RevealSpan * i / (N - 1) : 0.f;
			if (PhaseTime < Start) continue;
			if (!Revealed[i])
			{
				Revealed[i] = true;
				DoborokuShows::SetHidden(A, false);
				if (bPaired && HideWhenBuilt[i]) DoborokuShows::SetHidden(HideWhenBuilt[i], true);
				// construction dust round the foot of the piece as it comes up out of the ground
				FVector O, E;
				A->GetActorBounds(false, O, E);
				const float R = FMath::Clamp(FMath::Max(E.X, E.Y), 300.f, 4000.f);
				ADoborokuPuff::Burst(GetWorld(), FVector(O.X, O.Y, RestLocations[i].Z - E.Z * 0.2f), R * 0.85f,
					FMath::Clamp(FMath::RoundToInt(R / 350.f), 4, 10), FMath::Clamp(R * 0.9f, 600.f, 2600.f), FLinearColor(0.70f, 0.64f, 0.55f), 2.0f, 200.f);
			}
			const float T = FMath::Clamp((PhaseTime - Start) / FMath::Max(RiseTime, 0.01f), 0.f, 1.f);
			const float Ease = 1.f - FMath::Pow(1.f - T, 3.f);
			A->SetActorLocation(RestLocations[i] - FVector(0.f, 0.f, RiseDepth * (1.f - Ease)));
		}
		if (PhaseTime >= 1.8f) HideMessage();
		HammerWhile(Dt, RevealSpan + RiseTime + 0.3f);
		if (PhaseTime >= RevealSpan + RiseTime + 0.3f) Next();
		break;
	}

	case 2:   // what the new facility does (e.g. the dam lets water out down its spillways)
	{
		if (ShowAfterBuilt.Num() == 0) { Next(); break; }
		if (bEnter)
		{
			Apply(true);
			for (int32 i = 0; i < ShowAfterBuilt.Num(); ++i) GrowAfter(i, 0.f);
			ShowMessage(AfterMessage.Replace(TEXT("\\n"), TEXT("\n")), AfterSubMessage);
		}
		for (int32 i = 0; i < ShowAfterBuilt.Num(); ++i)
		{
			const float T = (PhaseTime - 0.3f - AfterStagger * i) / FMath::Max(AfterGrowTime, 0.01f);
			if (T > 0.f) GrowAfter(i, 1.f - FMath::Pow(1.f - FMath::Clamp(T, 0.f, 1.f), 2.f));
		}
		const float AfterEnd = FMath::Max(AfterMessageTime, 0.3f + AfterStagger * ShowAfterBuilt.Num() + AfterGrowTime + 0.5f);
		if (PhaseTime >= AfterEnd) { HideMessage(); Next(); }
		break;
	}

	case 3:   // completed
		if (bEnter)
		{
			Apply(true);
			ShowMessage(DoneMessage, PointsMessage);
		}
		if (PhaseTime >= MessageTime)
		{
			HideMessage();
			APlayerController* PC = UGameplayStatics::GetPlayerController(this, 0);
			AActor* Back = PreviousViewTarget ? PreviousViewTarget.Get() : (PC ? PC->GetPawn() : nullptr);
			if (PC && Back) PC->SetViewTargetWithBlend(Back, CameraBlendTime, VTBlend_Cubic);
			Next();
		}
		break;

	default:  // camera blends back
		if (PhaseTime >= CameraBlendTime) EndShow();
		break;
	}
}

TArray<AActor*> ADoborokuBuiltSwitch::GetUpgradeTargets() const
{
	TArray<AActor*> Out;
	for (AActor* A : (UpgradeTargets.Num() > 0 ? UpgradeTargets : ShowWhenBuilt)) if (A) Out.Add(A);
	return Out;
}

void ADoborokuBuiltSwitch::BeginGlow()
{
	EndGlow();
	for (AActor* A : GetUpgradeTargets())
	{
		TArray<UStaticMeshComponent*> Comps;
		A->GetComponents<UStaticMeshComponent>(Comps);
		for (UStaticMeshComponent* C : Comps)
		{
			if (!C || !C->IsVisible()) continue;
			for (int32 I = 0; I < C->GetNumMaterials(); ++I)
			{
				UMaterialInterface* M = C->GetMaterial(I);
				if (!M) continue;
				float B = 0.f;
				if (!M->GetScalarParameterValue(FHashedMaterialParameterInfo(TEXT("Brightness")), B)) continue;
				FGlowSlot G;
				G.Comp = C; G.Slot = I; G.Original = M; G.BaseBrightness = B;
				G.MID = UMaterialInstanceDynamic::Create(M, this);
				C->SetMaterial(I, G.MID);
				GlowMIDs.Add(G.MID);
				GlowSlots.Add(G);
			}
		}
	}
}

void ADoborokuBuiltSwitch::EndGlow()
{
	for (const FGlowSlot& G : GlowSlots)
		if (UMeshComponent* C = G.Comp.Get()) C->SetMaterial(G.Slot, G.Original);
	GlowSlots.Reset();
	GlowMIDs.Reset();
}

void ADoborokuBuiltSwitch::SetGlow(float Alpha)
{
	// the model itself brightens (works on Nanite meshes too) ...
	for (const FGlowSlot& G : GlowSlots)
		if (G.MID) G.MID->SetScalarParameterValue(TEXT("Brightness"), G.BaseBrightness * (1.f + 3.5f * Alpha));
	// ... and non-Nanite meshes also get the yellow-white rim overlay
	if (!UpgradeGlowMaterial) return;
	if (!GlowMID) GlowMID = UMaterialInstanceDynamic::Create(UpgradeGlowMaterial, this);
	GlowMID->SetScalarParameterValue(TEXT("Alpha"), Alpha);
	for (AActor* A : GetUpgradeTargets())
	{
		TArray<UStaticMeshComponent*> Comps;
		A->GetComponents<UStaticMeshComponent>(Comps);
		for (UStaticMeshComponent* C : Comps) if (C && C->IsVisible()) C->SetOverlayMaterial(Alpha > 0.f ? GlowMID.Get() : nullptr);
	}
}

void ADoborokuBuiltSwitch::StartUpgrade()
{
	DoborokuShows::Acquire(this);
	bUpgradeQueued = false;
	UpgradeRollerSE = 0;
	bUpgradeRunning = true;
	Phase = 0;
	PhaseTime = 0.f;
	bJustEntered = true;
	ShakeRest.Reset();
	for (AActor* A : GetUpgradeTargets()) ShakeRest.Add(A, A->GetActorLocation());
	BeginGlow();
	FVector CamLoc = GetActorLocation() + CameraOffset;
	FRotator CamRot = CameraRotation;
	if (bUpgradeRoller && RollerMesh && RollerPathCount > 0)
	{
		BuildRollerPath();
		FActorSpawnParameters SP;
		SP.ObjectFlags |= RF_Transient;
		SP.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
		FVector Dir;
		const FVector P0 = RollerPoint(0.f, Dir);
		Roller = GetWorld()->SpawnActor<AStaticMeshActor>(AStaticMeshActor::StaticClass(), P0 + FVector(0.f, 0.f, RollerZOffset), FRotator(0.f, Dir.Rotation().Yaw + RollerYawOffset, 0.f), SP);
		if (Roller)
		{
			Roller->SetMobility(EComponentMobility::Movable);
			Roller->GetStaticMeshComponent()->SetStaticMesh(RollerMesh);
			Roller->GetStaticMeshComponent()->SetCollisionEnabled(ECollisionEnabled::NoCollision);
			CalmRollerPaint(Roller->GetStaticMeshComponent());
			Roller->SetActorScale3D(RollerScale);
			SpawnRollerDust();
		}
		CamLoc = P0 + RollerCameraOffset;
		CamRot = RollerCameraRotation;
	}
	APlayerController* PC = UGameplayStatics::GetPlayerController(this, 0);
	if (PC && ViewCamera)
	{
		ViewCamera->SetActorLocationAndRotation(CamLoc, CamRot);
		PreviousViewTarget = PC->GetViewTarget();
		PC->SetViewTargetWithBlend(ViewCamera, CameraBlendTime, VTBlend_Cubic);
	}
}

void ADoborokuBuiltSwitch::TickUpgrade(float Dt)
{
	PhaseTime += Dt;
	const bool bEnter = bJustEntered;
	bJustEntered = false;
	auto Next = [this]() { ++Phase; PhaseTime = 0.f; bJustEntered = true; };

	switch (Phase)
	{
	case 0:   // camera blends over to the facility
		if (PhaseTime >= CameraBlendTime) Next();
		break;

	case 1:   // the facility's own short move, while a yellow glow builds up
	{
		if (bEnter)
		{
			ShowMessage(UpgradeStartMessage, TEXT(""));
			if (bUpgradeRegrowAfter) for (int32 i = 0; i < ShowAfterBuilt.Num(); ++i) GrowAfter(i, 0.f);
		}
		float Len = 2.4f;
		if (Roller)
		{
			// the roller drives the finished road once more; its sound runs while it drives (same as the build show, user 2026-09-29)
			if (UpgradeRollerSE == 0 && PhaseTime >= 0.3f) { UpgradeRollerSE = 1; UDoborokuAudioDirector::PlaySE(this, EDoborokuSE::RoadPaving); }
			if (UpgradeRollerSE == 1 && PhaseTime >= 0.3f + RollerTotal / FMath::Max(RollerSpeed * 1.4f, 1.f)) { UpgradeRollerSE = 2; UDoborokuAudioDirector::StopPavingSE(this, 0.5f); }
			const float D = FMath::Max(0.f, PhaseTime - 0.3f) * RollerSpeed * 1.4f;
			FVector Dir;
			const FVector P = RollerPoint(FMath::Min(D, RollerTotal), Dir);
			Roller->SetActorLocationAndRotation(P + FVector(0.f, 0.f, RollerZOffset + FMath::Sin(PhaseTime * 45.f) * 5.f), FRotator(0.f, Dir.Rotation().Yaw + RollerYawOffset, 0.f));
			if (ViewCamera) ViewCamera->SetActorLocation(FMath::VInterpTo(ViewCamera->GetActorLocation(), P + RollerCameraOffset, Dt, 2.5f));
			Len = 0.3f + RollerTotal / FMath::Max(RollerSpeed * 1.4f, 1.f) + 0.5f;
		}
		if (bUpgradeShake)
		{
			// shakes, then holds still — the "it stands firm now" beat
			const float Fade = 1.f - FMath::Clamp(PhaseTime / 1.8f, 0.f, 1.f);
			for (auto& KV : ShakeRest)
				if (KV.Key) KV.Key->SetActorLocation(KV.Value + FVector(FMath::Sin(PhaseTime * 38.f) * 80.f, FMath::Cos(PhaseTime * 31.f) * 50.f, 0.f) * Fade);
		}
		if (bUpgradeRegrowAfter)
			for (int32 i = 0; i < ShowAfterBuilt.Num(); ++i)
			{
				const float T = (PhaseTime - 0.2f - 0.18f * i) / 0.9f;
				if (T > 0.f) GrowAfter(i, FMath::Clamp(T, 0.f, 1.f));
			}
		SetGlow(FMath::Clamp(PhaseTime / Len, 0.f, 1.f) * 0.6f);
		if (!Roller) HammerWhile(Dt, Len - 0.4f);
		// the fanfare swells for 0.3 s: start it that much earlier, so its first note falls on the flash
		if (PhaseTime >= Len - 0.3f && PhaseTime - Dt < Len - 0.3f) UDoborokuAudioDirector::PlaySE(this, EDoborokuSE::BoardUpgrade);
		if (PhaseTime >= 2.0f) HideMessage();
		if (PhaseTime >= Len)
		{
			for (auto& KV : ShakeRest) if (KV.Key) KV.Key->SetActorLocation(KV.Value);
			Next();
		}
		break;
	}

	case 2:   // flash + up arrow + 「グレードアップ完了！」 + points; the glow pulses
		if (bEnter)
		{
			HideMessage();
			ShowMessage(UpgradeDoneMessage.Replace(TEXT("\\n"), TEXT("\n")), UpgradePointsMessage);
			if (APlayerController* PC = UGameplayStatics::GetPlayerController(this, 0))
				if (UDoborokuUpgradeFxWidget* Fx = CreateWidget<UDoborokuUpgradeFxWidget>(PC, UDoborokuUpgradeFxWidget::StaticClass())) Fx->AddToViewport(41);
			bShownUpgraded = true;
			if (UpgradeIcon) UpgradeIcon->SetVisibility(true);
		}
		SetGlow(0.6f + 0.4f * FMath::Abs(FMath::Sin(PhaseTime * 5.f)) * FMath::Clamp(1.f - PhaseTime / MessageTime, 0.f, 1.f));
		if (PhaseTime >= MessageTime)
		{
			HideMessage();
			SetGlow(0.f);
			APlayerController* PC = UGameplayStatics::GetPlayerController(this, 0);
			AActor* Back = PreviousViewTarget ? PreviousViewTarget.Get() : (PC ? PC->GetPawn() : nullptr);
			if (PC && Back) PC->SetViewTargetWithBlend(Back, CameraBlendTime, VTBlend_Cubic);
			Next();
		}
		break;

	default:
		if (PhaseTime >= CameraBlendTime) EndUpgrade();
		break;
	}
}

void ADoborokuBuiltSwitch::EndUpgrade()
{
	bUpgradeRunning = false;
	HideMessage();
	SetGlow(0.f);
	EndGlow();
	for (auto& KV : ShakeRest) if (KV.Key) KV.Key->SetActorLocation(KV.Value);
	DestroyRoller(); UDoborokuAudioDirector::StopPavingSE(this, 0.3f);
	RollerTiles.Reset();
	if (bShownBuilt) for (int32 i = 0; i < ShowAfterBuilt.Num(); ++i) GrowAfter(i, 1.f);
	bShownUpgraded = true;
	if (UpgradeIcon) UpgradeIcon->SetVisibility(true);
	SetBlocking(false);
	DoborokuShows::Release(this);
}

void ADoborokuBuiltSwitch::SpawnRollerDust()
{
	if (!RollerDust || !Roller) return;
	// The roller is scaled up a lot, and an attached component inherits that scale - so both the offset and the
	// effect's own size are divided by it here, and RollerDustOffset / RollerDustScale stay in plain world units.
	// The offset is in the ROLLER's frame (local +X is behind it, since RollerYawOffset turns it around), so the
	// dust keeps sitting at the same spot on the machine as it follows the path round its corners.
	const FVector S = Roller->GetActorScale3D();
	const FVector Safe(FMath::Max(FMath::Abs(S.X), KINDA_SMALL_NUMBER),
	                   FMath::Max(FMath::Abs(S.Y), KINDA_SMALL_NUMBER),
	                   FMath::Max(FMath::Abs(S.Z), KINDA_SMALL_NUMBER));
	const FVector Rel(RollerDustOffset.X / Safe.X, RollerDustOffset.Y / Safe.Y, RollerDustOffset.Z / Safe.Z);
	RollerDustComp = UNiagaraFunctionLibrary::SpawnSystemAttached(
		RollerDust, Roller->GetRootComponent(), NAME_None, Rel, FRotator::ZeroRotator,
		EAttachLocation::KeepRelativeOffset, /*bAutoDestroy=*/false, /*bAutoActivate=*/true);
	if (RollerDustComp)
	{
		const float Inv = RollerDustScale / FMath::Max3(Safe.X, Safe.Y, Safe.Z);
		RollerDustComp->SetRelativeScale3D(FVector(Inv));
	}
}

void ADoborokuBuiltSwitch::DestroyRoller()
{
	if (RollerDustComp)
	{
		RollerDustComp->Deactivate();
		RollerDustComp->DestroyComponent();
		RollerDustComp = nullptr;
	}
	if (Roller) { Roller->Destroy(); Roller = nullptr; }
}

void ADoborokuBuiltSwitch::HideForShow()
{
	RestoreAfterShow();
	for (AActor* A : HideDuringShow)
	{
		if (!A || A->IsHidden()) continue;
		DoborokuShows::SetHidden(A, true);
		HiddenForShow.Add(A);
	}
	if (!bHidePiecesDuringShow) return;
	TArray<AActor*> All;
	UGameplayStatics::GetAllActorsOfClass(this, AActor::StaticClass(), All);
	for (AActor* A : All)
	{
		if (!A || A->IsHidden()) continue;
		if (!A->GetClass()->GetName().StartsWith(TEXT("BP_PlayerPiece"))) continue;
		DoborokuShows::SetHidden(A, true);
		HiddenForShow.Add(A);
	}
}

void ADoborokuBuiltSwitch::RestoreAfterShow()
{
	for (AActor* A : HiddenForShow)
		if (A) DoborokuShows::SetHidden(A, false);
	HiddenForShow.Reset();
}

void ADoborokuBuiltSwitch::EndShow()
{
	bRunning = false;
	RestoreAfterShow();
	DestroyRoller(); UDoborokuAudioDirector::StopPavingSE(this, 0.3f);
	RollerTiles.Reset();
	HideMessage();
	Apply(true);
	SetBlocking(false);
	DoborokuShows::Release(this);
}

void ADoborokuBuiltSwitch::ShowMessage(const FString& Main, const FString& Sub)
{
	HideMessage();
	APlayerController* PC = UGameplayStatics::GetPlayerController(this, 0);
	if (!PC || !MessageWidgetClass || Main.IsEmpty()) return;
	MessageWidget = CreateWidget<UUserWidget>(PC, MessageWidgetClass);
	if (!MessageWidget) return;
	UDoborokuGameLibrary::SetWidgetText(MessageWidget->GetWidgetFromName(TEXT("Txt_Main")), FText::FromString(Main.Replace(TEXT("\\n"), TEXT("\n"))));
	if (UWidget* T = MessageWidget->GetWidgetFromName(TEXT("Txt_Sub")))
	{
		UDoborokuGameLibrary::SetWidgetText(T, FText::FromString(Sub));
		T->SetVisibility(Sub.IsEmpty() ? ESlateVisibility::Collapsed : ESlateVisibility::HitTestInvisible);
	}
	MessageWidget->AddToViewport(40);
}

void ADoborokuBuiltSwitch::HideMessage()
{
	if (MessageWidget)
	{
		MessageWidget->RemoveFromParent();
		MessageWidget = nullptr;
	}
}
