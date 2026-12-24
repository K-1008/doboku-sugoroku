#include "DoborokuBridge.h"
#include "DoborokuGameLibrary.h"
#include "DoborokuShowArbiter.h"
#include "DoborokuAudioDirector.h"
#include "DoborokuPuff.h"

#include "Components/StaticMeshComponent.h"
#include "Components/BoxComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Animation/AnimSequence.h"
#include "Engine/SkeletalMesh.h"
#include "Components/TextBlock.h"
#include "Blueprint/UserWidget.h"
#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "Engine/GameInstance.h"
#include "GameFramework/GameStateBase.h"
#include "GameFramework/PlayerController.h"
#include "GameFramework/Pawn.h"
#include "Kismet/GameplayStatics.h"
#include "LandscapeProxy.h"

namespace
{
	/** 0..1..0 with a quick attack, for the earthquake shaking. */
	float QuakeEnvelope(float T, float Len) { if (Len <= 0.f) return 0.f; const float A = FMath::Clamp(T / Len, 0.f, 1.f); return FMath::Min(1.f, A * 6.f) * (1.f - A); }
	// ---- reflection helpers: the rule data lives in Blueprint classes and user-defined structs ----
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
	// Blueprint "float" variables are doubles in UE5; accept either
	bool GetFloatProp(const UObject* Obj, FName Name, float& Out)
	{
		if (!Obj) return false;
		if (const FDoubleProperty* D = FindFProperty<FDoubleProperty>(Obj->GetClass(), Name)) { Out = (float)D->GetPropertyValue_InContainer(Obj); return true; }
		if (const FFloatProperty* F = FindFProperty<FFloatProperty>(Obj->GetClass(), Name)) { Out = F->GetPropertyValue_InContainer(Obj); return true; }
		return false;
	}
	// Array<UserDefinedStruct>[Index].Field — user-defined struct fields are named "Field_<n>_<GUID>".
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
	bool GetVectorProp(const UObject* Obj, FName Name, FVector& Out)
	{
		if (!Obj) return false;
		const FStructProperty* P = FindFProperty<FStructProperty>(Obj->GetClass(), Name);
		if (!P || P->Struct != TBaseStructure<FVector>::Get()) return false;
		Out = *P->ContainerPtrToValuePtr<FVector>(Obj);
		return true;
	}
	UObject* GetObjectProp(const UObject* Obj, FName Name)
	{
		if (!Obj) return nullptr;
		if (const FObjectProperty* P = FindFProperty<FObjectProperty>(Obj->GetClass(), Name)) return P->GetObjectPropertyValue_InContainer(Obj);
		return nullptr;
	}
	USkeletalMeshComponent* FindSkelComp(AActor* A, const TCHAR* Name)
	{
		TArray<USkeletalMeshComponent*> Comps;
		A->GetComponents(Comps);
		for (USkeletalMeshComponent* C : Comps) if (C && C->GetName() == Name) return C;
		return nullptr;
	}
	float Smooth(float A) { A = FMath::Clamp(A, 0.f, 1.f); return A * A * (3.f - 2.f * A); }
}

ADoborokuBridge::ADoborokuBridge()
{
	PrimaryActorTick.bCanEverTick = true;
	Root = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
	RootComponent = Root;
	MeshPivot = CreateDefaultSubobject<USceneComponent>(TEXT("MeshPivot"));
	MeshPivot->SetupAttachment(Root);
	NormalMesh = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("NormalMesh"));
	NormalMesh->SetupAttachment(MeshPivot);
	ReinforcedMesh = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("ReinforcedMesh"));
	ReinforcedMesh->SetupAttachment(MeshPivot);
	DamagedMesh = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("DamagedMesh"));
	DamagedMesh->SetupAttachment(MeshPivot);
	for (UStaticMeshComponent* M : { NormalMesh.Get(), ReinforcedMesh.Get(), DamagedMesh.Get() })
	{
		M->SetMobility(EComponentMobility::Movable);
	}
	ProblemTrigger = CreateDefaultSubobject<UBoxComponent>(TEXT("BridgeProblemTrigger"));
	ProblemTrigger->SetupAttachment(Root);
	ProblemTrigger->SetBoxExtent(FVector(14000.f, 9000.f, 3000.f));
	ProblemTrigger->SetCollisionEnabled(ECollisionEnabled::NoCollision);   // polled, not overlap-driven
	SwimZone = CreateDefaultSubobject<UBoxComponent>(TEXT("SwimZone"));
	SwimZone->SetupAttachment(Root);
	SwimZone->SetBoxExtent(FVector(5300.f, 3600.f, 3000.f));
	SwimZone->SetCollisionEnabled(ECollisionEnabled::NoCollision);
}

void ADoborokuBridge::BeginPlay()
{
	Super::BeginPlay();
	PivotRest = MeshPivot->GetRelativeLocation();
	ApplyVisual(EDoborokuBridgeState::None);

	// A new board (not a return from a minigame level) starts with the explanation not yet given.
	bool bRestoring = false;
	GetBoolProp(UGameplayStatics::GetGameInstance(this), TEXT("bHasSavedGame"), bRestoring);
	if (!bRestoring) SetExplained(false);

	FActorSpawnParameters P;
	P.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
	ViewCamera = GetWorld()->SpawnActor<ACameraActor>(GetActorLocation() + CameraOffset, CameraRotation, P);
	if (ViewCamera && ViewCamera->GetCameraComponent())
	{
		ViewCamera->GetCameraComponent()->bConstrainAspectRatio = false;
	}
}

void ADoborokuBridge::EndPlay(const EEndPlayReason::Type Reason)
{
	HideMessage();
	ReinforceGlow.End();
	if (Running != EBridgeSequence::Idle || Queued != EBridgeSequence::Idle) SetBlocking(false);
	DoborokuShows::Release(this);
	Super::EndPlay(Reason);
}

bool ADoborokuBridge::ReadRuleState(EDoborokuBridgeState& Out) const
{
	const AGameStateBase* GS = GetWorld() ? GetWorld()->GetGameState() : nullptr;
	bool bBuilt = false, bReinforced = false, bDamaged = false;
	if (!GetStructArrayBool(GS, TEXT("MajorConstructionStates"), MajorIndex, TEXT("IsBuilt"), bBuilt)) return false;
	if (!GetStructArrayBool(GS, TEXT("DisasterPreventionStates"), PreventionIndex, TEXT("IsBuilt"), bReinforced)) return false;
	if (!GetStructArrayBool(GS, TEXT("DamageStates"), DamageIndex, TEXT("IsActive"), bDamaged)) return false;
	Out = !bBuilt ? EDoborokuBridgeState::None
		: bDamaged ? EDoborokuBridgeState::Damaged
		: bReinforced ? EDoborokuBridgeState::Reinforced
		: EDoborokuBridgeState::Normal;
	return true;
}

void ADoborokuBridge::ApplyVisual(EDoborokuBridgeState S)
{
	NormalMesh->SetVisibility(S == EDoborokuBridgeState::Normal);
	ReinforcedMesh->SetVisibility(S == EDoborokuBridgeState::Reinforced);
	DamagedMesh->SetVisibility(S == EDoborokuBridgeState::Damaged);
	NormalMesh->SetCollisionEnabled(S == EDoborokuBridgeState::Normal ? ECollisionEnabled::QueryOnly : ECollisionEnabled::NoCollision);
	ReinforcedMesh->SetCollisionEnabled(S == EDoborokuBridgeState::Reinforced ? ECollisionEnabled::QueryOnly : ECollisionEnabled::NoCollision);
	DamagedMesh->SetCollisionEnabled(S == EDoborokuBridgeState::Damaged ? ECollisionEnabled::QueryOnly : ECollisionEnabled::NoCollision);
	for (AActor* A : ReinforceExtras) if (A) DoborokuShows::SetHidden(A, S != EDoborokuBridgeState::Reinforced);
}

void ADoborokuBridge::OnConstruction(const FTransform& Transform)
{
	Super::OnConstruction(Transform);
#if WITH_EDITOR
	for (AActor* A : ReinforceExtras) if (A) A->SetIsTemporarilyHiddenInEditor(true);
#endif
}

bool ADoborokuBridge::AnyPieceInTrigger() const
{
	if (!PieceClass) return false;
	TArray<AActor*> Pieces;
	UGameplayStatics::GetAllActorsOfClass(this, PieceClass, Pieces);
	const FTransform T = ProblemTrigger->GetComponentTransform();
	const FVector E = ProblemTrigger->GetUnscaledBoxExtent();
	for (const AActor* A : Pieces)
	{
		const FVector L = T.InverseTransformPositionNoScale(A->GetActorLocation());
		if (FMath::Abs(L.X) <= E.X && FMath::Abs(L.Y) <= E.Y && FMath::Abs(L.Z) <= E.Z) return true;
	}
	return false;
}

bool ADoborokuBridge::IsOtherwiseBlocked() const
{
	// ignores every queued map show (not just this one) and waits for the shared show slot — see DoborokuShowArbiter.h
	return !DoborokuShows::IsSlotFree(this) || DoborokuShows::IsTurnBlockedIgnoringShows(GetWorld());
}

void ADoborokuBridge::SetBlocking(bool bOn) const
{
	SetBoolProp(GetWorld() ? GetWorld()->GetGameState() : nullptr, TEXT("bBridgeEventBlocking"), bOn);
}

bool ADoborokuBridge::GetExplained() const
{
	bool b = false;
	GetBoolProp(UGameplayStatics::GetGameInstance(this), TEXT("bBridgeProblemExplained"), b);
	return b;
}

void ADoborokuBridge::SetExplained(bool bOn) const
{
	SetBoolProp(UGameplayStatics::GetGameInstance(this), TEXT("bBridgeProblemExplained"), bOn);
}

void ADoborokuBridge::QueueSequence(EBridgeSequence Seq, EDoborokuBridgeState To)
{
	Queued = Seq;
	QueuedTo = To;
	if (Seq == EBridgeSequence::Damage) bPassable = false;   // cars must not drive onto a breaking bridge
	SetBlocking(true);
}

bool ADoborokuBridge::GetGroundZ(const FVector& At, float& OutZ) const
{
	UWorld* W = GetWorld();
	if (!W) return false;
	// object query returns every hit along the ray, so water bodies / pieces / props above the ground don't hide it
	TArray<FHitResult> Hits;
	FCollisionObjectQueryParams Obj;
	Obj.AddObjectTypesToQuery(ECC_WorldStatic);
	W->LineTraceMultiByObjectType(Hits, FVector(At.X, At.Y, 50000.f), FVector(At.X, At.Y, -50000.f), Obj);
	for (const FHitResult& H : Hits)
	{
		if (Cast<ALandscapeProxy>(H.GetActor())) { OutZ = H.ImpactPoint.Z; return true; }
	}
	return false;
}

void ADoborokuBridge::UpdateDetour()
{
	NumDetouring = 0;
	if (!PieceClass) return;
	// the camera pawn reads the focused piece's location, so it must tick after the offset below is applied
	if (!bCameraOrdered)
	{
		if (APawn* Cam = UGameplayStatics::GetPlayerPawn(this, 0)) { Cam->AddTickPrerequisiteActor(this); bCameraOrdered = true; }
	}
	const FTransform BT = GetActorTransform();
	const FVector AX = BT.GetUnitAxis(EAxis::X), AY = BT.GetUnitAxis(EAxis::Y);
	TArray<AActor*> Pieces;
	UGameplayStatics::GetAllActorsOfClass(this, PieceClass, Pieces);
	for (AActor* P : Pieces)
	{
		if (!P) continue;
		AddTickPrerequisiteActor(P);   // run after the piece has placed itself on its leg this frame
		FDetourState& D = Detours.FindOrAdd(P);
		bool bMoving = false;
		GetBoolProp(P, TEXT("bIsMoving"), bMoving);
		FVector Start, Target;
		if (!bMoving || !GetVectorProp(P, TEXT("MoveStartLocation"), Start) || !GetVectorProp(P, TEXT("MoveTargetLocation"), Target))
		{
			// forget the leg, so the next move is judged afresh even if it is the same cell-to-cell leg again
			D.bActive = false; D.bHaveSet = false; D.LegStart = D.LegTarget = FVector::ZeroVector;
			continue;
		}
		if (!Start.Equals(D.LegStart, 1.f) || !Target.Equals(D.LegTarget, 1.f))
		{
			// a new leg: only one that crosses the river along the bridge is moved - beside the broken bridge, or off the kerb of a standing one
			D.LegStart = Start; D.LegTarget = Target; D.bHaveSet = false;
			const FVector LS = BT.InverseTransformPositionNoScale(Start), LT = BT.InverseTransformPositionNoScale(Target);
			const bool bCrossing = FMath::Abs(LS.Y) < 1500.f && FMath::Abs(LT.Y) < 1500.f && LS.X * LT.X < 0.f && FMath::Abs(LT.X - LS.X) > 6000.f;
			D.bOnDeck = ShownState == EDoborokuBridgeState::Normal || ShownState == EDoborokuBridgeState::Reinforced;
			D.bActive = bCrossing && (D.bOnDeck || ShownState == EDoborokuBridgeState::Damaged);
		}
		if (!D.bActive) continue;

		// where the piece's own movement put it (if nothing moved it since our last write, undo our offset)
		const FVector Now = P->GetActorLocation();
		const FVector Base = (D.bHaveSet && Now.Equals(D.LastSet, 0.01f)) ? D.LastBase : Now;
		const float Sgn = FVector::DotProduct(Target - Start, AX) >= 0.f ? 1.f : -1.f;
		const float U = Sgn * BT.InverseTransformPositionNoScale(Base).X;
		const float U0 = Sgn * BT.InverseTransformPositionNoScale(Start).X, U1 = Sgn * BT.InverseTransformPositionNoScale(Target).X;
		// 0 -> 1 (step aside) -> 1 -> 0 (step back); dW = dW/dU for the heading
		float W = 1.f, dW = 0.f;
		const float Aside = D.bOnDeck ? DeckWalkOffset : DetourOffset;
		const float OA = U0 + DetourOutStart, OB = D.bOnDeck ? -DeckWalkHalf : DetourOutEnd;
		const float IA = D.bOnDeck ? DeckWalkHalf : DetourInStart, IB = U1 - (D.bOnDeck ? DetourOutStart : DetourInEnd);
		if (U < OB)
		{
			const float L = FMath::Max(OB - OA, 1.f), A = FMath::Clamp((U - OA) / L, 0.f, 1.f);
			W = Smooth(A); dW = (A > 0.f && A < 1.f) ? 6.f * A * (1.f - A) / L : 0.f;
		}
		else if (U > IA)
		{
			const float L = FMath::Max(IB - IA, 1.f), A = FMath::Clamp((U - IA) / L, 0.f, 1.f);
			W = 1.f - Smooth(A); dW = (A > 0.f && A < 1.f) ? -6.f * A * (1.f - A) / L : 0.f;
		}
		FVector Loc = Base + AY * (Aside * W);
		// beside the route, stand on the ground there (also wading down the bank until the water is deep enough to swim)
		float G = 0.f;
		if (D.bOnDeck) Loc.Z = FMath::Max(Base.Z, FMath::Lerp(Base.Z, GetActorLocation().Z + DeckWalkZ, W));
		else if (W > 0.f && GetGroundZ(Loc, G) && G > SwimWaterZ - SwimMinDepth) Loc.Z = FMath::Lerp(Base.Z, G + 15.f, W);
		P->SetActorLocation(Loc);
		const FVector Heading = AX * Sgn + AY * (Aside * dW);
		P->SetActorRotation(FRotator(0.f, Heading.Rotation().Yaw, 0.f));
		D.LastBase = Base; D.LastSet = P->GetActorLocation(); D.bHaveSet = true;
		if (W > 0.f && !D.bOnDeck) ++NumDetouring;
	}
}

void ADoborokuBridge::UpdateSwimming(float Dt)
{
	if (!PieceClass) return;
	// a piece can only walk the crossing while a bridge is standing; otherwise it swims through the river
	const bool bBridgeStanding = ShownState == EDoborokuBridgeState::Normal || ShownState == EDoborokuBridgeState::Reinforced;
	TArray<AActor*> Pieces;
	UGameplayStatics::GetAllActorsOfClass(this, PieceClass, Pieces);
	const FTransform T = SwimZone->GetComponentTransform();
	const FVector E = SwimZone->GetUnscaledBoxExtent();
	const float ExitLen = FMath::Max(SwimExitEnd - SwimExitStart, 0.f);
	NumSwimming = 0;
	for (AActor* P : Pieces)
	{
		if (!P) continue;
		FSwimState& S = Swimming.FindOrAdd(P);
		bool bMoving = false;
		GetBoolProp(P, TEXT("bIsMoving"), bMoving);
		const FVector L = T.InverseTransformPositionNoScale(P->GetActorLocation());
		// a piece on the detour swims beside the bridge, partly outside the box: the depth test alone decides there
		const FDetourState* Det = Detours.Find(P);
		const bool bInZone = (FMath::Abs(L.X) <= E.X && FMath::Abs(L.Y) <= E.Y) || (Det && Det->bActive);
		// swim only over real water: the box reaches onto both banks, so also require enough depth under the piece
		float GroundZ = 0.f;
		const bool bDeepWater = bInZone && GetGroundZ(P->GetActorLocation(), GroundZ) && GroundZ <= SwimWaterZ - SwimMinDepth;
		const bool bWantSwim = bMoving && bDeepWater && !bBridgeStanding;
		USkeletalMeshComponent* Mesh = FindSkelComp(P, TEXT("PieceSkeletalMesh"));
		if (!S.bSwimming)
		{
			int32 PlayerNum = 1;
			if (const UObject* PS = GetObjectProp(P, TEXT("OwningPlayer"))) GetIntProp(PS, TEXT("PlayerNumber"), PlayerNum);
			S.SetIndex = SwimSets.Num() > 0 ? FMath::Clamp(PlayerNum - 1, 0, SwimSets.Num() - 1) : -1;
		}
		const FDoborokuSwimSet* Set = SwimSets.IsValidIndex(S.SetIndex) ? &SwimSets[S.SetIndex] : nullptr;
		const bool bHaveSet = Set && Set->Mesh && Set->Anim && Mesh;

		if (bWantSwim && !S.bSwimming)
		{
			S.bSwimming = true; S.bExiting = false; S.bHavePrev = false; S.Pos = SwimLoopStart; S.SwimTime = 0.f; S.EntryPush = 0.f; S.bEntryMeasured = false;
			// heading = the piece's movement over the last frame (the crossing is one straight cell-to-cell leg)
			{
				const FVector Now = P->GetActorLocation();
				FVector D = S.bHaveLast ? (Now - S.LastLoc) : FVector::ZeroVector; D.Z = 0.f;
				if (D.SizeSquared() < 1.f) { D = P->GetActorForwardVector(); D.Z = 0.f; }
				S.EntryDir = D.GetSafeNormal(SMALL_NUMBER, FVector::ForwardVector);
			}
			if (bHaveSet)
			{
				S.OrigMesh = Mesh->GetSkeletalMeshAsset();
				S.OrigMat = Mesh->GetMaterial(0);
				Mesh->SetSkeletalMeshAsset(Set->Mesh);
				if (Set->Material) Mesh->SetMaterial(0, Set->Material);
				Mesh->PlayAnimation(Set->Anim, false);
				Mesh->SetPlayRate(0.f);
				Mesh->SetPosition(S.Pos, false);
			}
			if (Mesh) { S.OrigRel = Mesh->GetRelativeLocation(); S.OrigRelZ = S.OrigRel.Z; S.AppliedPull = FVector::ZeroVector; S.bSnapHeight = true; }
		}
		else if (!bWantSwim && S.bSwimming)
		{
			S.bSwimming = false;
			if (bHaveSet && S.OrigMesh)
			{
				Mesh->SetSkeletalMeshAsset(S.OrigMesh);
				if (S.OrigMat) Mesh->SetMaterial(0, S.OrigMat);
				Mesh->SetPlayRate(1.f);
				if (bMoving) if (UAnimSequence* Walk = Cast<UAnimSequence>(GetObjectProp(P, TEXT("CurrentWalkAnim")))) Mesh->PlayAnimation(Walk, true);
			}
			if (Mesh) { Mesh->SetRelativeLocation(S.OrigRel); S.AppliedPull = FVector::ZeroVector; }
		}

		if (S.bSwimming)
		{
			++NumSwimming;
			if (bHaveSet)
			{
				// start the climb-out when the ground ExitLen seconds ahead is too shallow to swim in, so it ends right at the
				// water's edge. Heading = from where the swim began (a straight cell-to-cell leg), distance = the piece's own
				// constant MoveSpeed x ExitLen: a per-frame velocity estimate spikes on uneven frames and fired it mid-river.
				const FVector Loc = P->GetActorLocation();
				const FVector Dir = S.EntryDir;
				S.SwimTime += Dt;
				if (!S.bExiting && ExitLen > 0.f)
				{
					float Speed = 3300.f;
					GetFloatProp(P, TEXT("MoveSpeed"), Speed);
					float AheadZ = 0.f;
					if (GetGroundZ(Loc + Dir * Speed * ExitLen, AheadZ) && AheadZ > SwimWaterZ - SwimMinDepth) { S.bExiting = true; S.Pos = SwimExitStart; }
				}
				S.Pos += Dt;
				if (S.bExiting) S.Pos = FMath::Min(S.Pos, SwimExitEnd);
				else if (S.Pos > SwimLoopEnd) S.Pos = SwimLoopStart + FMath::Fmod(S.Pos - SwimLoopStart, FMath::Max(SwimLoopEnd - SwimLoopStart, 0.1f));
				Mesh->SetPosition(S.Pos, false);
				// evaluate the new pose now: otherwise the first swim frame shows the reference pose and the hips read below is a frame old
				Mesh->TickAnimation(0.f, false);
				Mesh->RefreshBoneTransforms();
				// horizontal easing: dive in ahead of the piece (so the trailing legs are not over the bank) and ease back
				// during the climb-out (so the reaching hands/head meet the bank instead of pushing into it)
				if (!S.bEntryMeasured)
				{
					// how far behind the piece does this model's pose reach? (measured before any offset is applied)
					float Rear = 0.f;
					for (int32 BI = 0; BI < Mesh->GetNumBones(); ++BI)
					{
						const FVector B = Mesh->GetBoneLocation(Mesh->GetBoneName(BI), EBoneSpaces::WorldSpace);
						Rear = FMath::Max(Rear, FVector::DotProduct(Loc - B, Dir));
					}
					S.EntryPush = Rear + SwimEntryMargin;
					S.bEntryMeasured = true;
				}
				{
					const float In = SwimEntryTime > 0.f ? 1.f - FMath::SmoothStep(0.f, 1.f, S.SwimTime / SwimEntryTime) : 0.f;
					const float Out = (S.bExiting && ExitLen > 0.f) ? FMath::SmoothStep(0.f, 1.f, (S.Pos - SwimExitStart) / ExitLen) : 0.f;
					const FVector Pull = Dir * (S.EntryPush * In - SwimExitPullback * Out);
					Mesh->AddWorldOffset(Pull - S.AppliedPull);
					S.AppliedPull = Pull;
				}
				// keep the hips at the water surface whatever the pose is (a fixed sink depth floats in some poses)
				const float TargetZ = SwimWaterZ + SwimHipsOffset;
				const float HipsZ = Mesh->GetBoneLocation(TEXT("hips"), EBoneSpaces::WorldSpace).Z;
				const float Alpha = S.bSnapHeight ? 1.f : FMath::Clamp(Dt * 12.f, 0.f, 1.f);
				S.bSnapHeight = false;
				Mesh->AddWorldOffset(FVector(0.f, 0.f, (TargetZ - HipsZ) * Alpha));
			}
		}
		S.LastLoc = P->GetActorLocation(); S.bHaveLast = true;
	}
}

void ADoborokuBridge::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	DoborokuShows::TickBeforeGameState(this);
	UpdateDetour();
	UpdateSwimming(DeltaSeconds);

	if (Running != EBridgeSequence::Idle)
	{
		TickSequence(DeltaSeconds);
		return;
	}

	EDoborokuBridgeState Rule;
	if (!ReadRuleState(Rule)) return;   // title screen / rules not initialised yet
	const UObject* GS = GetWorld()->GetGameState();

	if (!bInitialized)
	{
		// first valid read (new game or a return from a minigame level): show the state as it is, no show
		bInitialized = true;
		ShownState = Rule;
		ApplyVisual(Rule);
		bPassable = (Rule == EDoborokuBridgeState::Normal || Rule == EDoborokuBridgeState::Reinforced);
		GetIntProp(GS, TEXT("DisasterEventCount"), LastDisasterCount);
		return;
	}

	if (Queued == EBridgeSequence::Idle)
	{
		// an earthquake the reinforced bridge withstood (rules report it through the last disaster processed)
		int32 Count = 0;
		if (GetIntProp(GS, TEXT("DisasterEventCount"), Count) && Count != LastDisasterCount)
		{
			LastDisasterCount = Count;
			int32 DamageType = -1;
			bool bDefended = false;
			GetIntProp(GS, TEXT("LastDisasterDamageType"), DamageType);
			GetBoolProp(GS, TEXT("DisasterDefendedScratch"), bDefended);
			// by the seismic reinforcement or by the bridge's grade-up (game spec 9.3): both are shown
			if (DamageType == DamageIndex && bDefended && ShownState != EDoborokuBridgeState::None)
			{
				QueueSequence(EBridgeSequence::QuakeDefended, Rule);
			}
		}
	}

	if (Queued == EBridgeSequence::Idle && Rule != ShownState)
	{
		EBridgeSequence Seq = EBridgeSequence::Silent;
		EDoborokuBridgeState To = Rule;
		switch (ShownState)
		{
		case EDoborokuBridgeState::None:
			Seq = EBridgeSequence::Build; To = EDoborokuBridgeState::Normal; break;   // a reinforcement follows as its own show
		case EDoborokuBridgeState::Normal:
			Seq = Rule == EDoborokuBridgeState::Reinforced ? EBridgeSequence::Reinforce
				: Rule == EDoborokuBridgeState::Damaged ? EBridgeSequence::Damage : EBridgeSequence::Silent; break;
		case EDoborokuBridgeState::Reinforced:
			Seq = Rule == EDoborokuBridgeState::Damaged ? EBridgeSequence::Damage : EBridgeSequence::Silent; break;
		case EDoborokuBridgeState::Damaged:
			Seq = Rule == EDoborokuBridgeState::None ? EBridgeSequence::Silent : EBridgeSequence::Repair; break;
		}
		if (Seq == EBridgeSequence::Silent)
		{
			ShownState = Rule;
			ApplyVisual(Rule);
			bPassable = (Rule == EDoborokuBridgeState::Normal || Rule == EDoborokuBridgeState::Reinforced);
		}
		else
		{
			QueueSequence(Seq, To);
		}
	}

	// The missing-bridge problem is explained by the cars' speech bubbles only (no camera show).

	// play the queued show once nothing else (piece walking, dice, cell screens, ...) holds the turn
	if (Queued != EBridgeSequence::Idle && !IsOtherwiseBlocked())
	{
		StartSequence();
	}
}

void ADoborokuBridge::StartSequence()
{
	DoborokuShows::Acquire(this);
	Running = Queued;
	RunningTo = QueuedTo;
	Queued = EBridgeSequence::Idle;
	Phase = 0;
	PhaseTime = 0.f;
	bJustEntered = true;
	CameraIn();
	if ((Running == EBridgeSequence::Damage || Running == EBridgeSequence::QuakeDefended) && ViewCamera)
	{
		// an earthquake starts on the whole town, then the camera flies to the bridge
		FVector L; FRotator R;
		DoborokuShows::QuakeOverview(L, R);
		ViewCamera->SetActorLocationAndRotation(L, R);
	}
}

bool ADoborokuBridge::TickQuakeIntro(float T, bool bEnter)
{
	const float Fly = 1.8f, Local = 1.2f;
	FVector OL; FRotator OR;
	DoborokuShows::QuakeOverview(OL, OR);
	const FVector SL = GetActorLocation() + CameraOffset;
	const float Time = GetWorld()->GetTimeSeconds();
	auto Jitter = [Time](float A) { return FVector(FMath::Sin(Time * 41.f), FMath::Sin(Time * 53.f + 1.3f), FMath::Sin(Time * 47.f + 2.1f) * 0.5f) * A; };
	auto Tilt = [Time](float A) { return FRotator(FMath::Sin(Time * 37.f) * 0.8f * A, 0.f, FMath::Sin(Time * 43.f + 0.7f) * 1.2f * A); };
	if (bEnter)
	{
		ShowMessage(TEXT("{地震|じしん}が来た！"), TEXT("町中が大きくゆれている"));
		UDoborokuAudioDirector::PlaySE(this, EDoborokuSE::BoardQuake);
	}
	if (!ViewCamera) return T >= ShakeTime;
	if (T < ShakeTime)
	{
		const float E = QuakeEnvelope(T, ShakeTime);
		ViewCamera->SetActorLocationAndRotation(OL + Jitter(450.f * E), OR + Tilt(E));
		return false;
	}
	if (T < ShakeTime + Fly)
	{
		HideMessage();
		const float A = FMath::SmoothStep(0.f, 1.f, (T - ShakeTime) / Fly);
		ViewCamera->SetActorLocationAndRotation(FMath::Lerp(OL, SL, A), FMath::Lerp(OR, CameraRotation, A));
		return false;
	}
	const float LT = T - ShakeTime - Fly;
	const float E = QuakeEnvelope(LT, Local);
	ViewCamera->SetActorLocationAndRotation(SL + Jitter(160.f * E), CameraRotation + Tilt(E));
	const float Fade = 1.f - FMath::Clamp(LT / Local, 0.f, 1.f);
	MeshPivot->SetRelativeLocation(PivotRest + FVector(FMath::Sin(LT * 38.f) * 90.f, FMath::Cos(LT * 31.f) * 60.f, FMath::Sin(LT * 45.f) * 25.f) * Fade);
	if (LT >= Local)
	{
		UDoborokuAudioDirector::StopQuakeSE(this, 1.0f);   // the shaking is over
		ViewCamera->SetActorLocationAndRotation(SL, CameraRotation);
		MeshPivot->SetRelativeLocation(PivotRest);
		return true;
	}
	return false;
}

void ADoborokuBridge::TickSequence(float Dt)
{
	PhaseTime += Dt;
	auto Next = [this]() { ++Phase; PhaseTime = 0.f; bJustEntered = true; };
	auto Shake = [this](float T, float Len)
	{
		const float Fade = 1.f - FMath::Clamp(T / Len, 0.f, 1.f);
		MeshPivot->SetRelativeLocation(PivotRest + FVector(FMath::Sin(T * 38.f) * 90.f, FMath::Cos(T * 31.f) * 60.f, FMath::Sin(T * 45.f) * 25.f) * Fade);
	};
	// phase 0 of every show: the camera blends over to the bridge
	if (Phase == 0)
	{
		if (PhaseTime < CameraBlendTime) return;
		Next();
	}
	const bool bEnter = bJustEntered;   // first frame of the current phase
	bJustEntered = false;

	switch (Running)
	{
	case EBridgeSequence::Explain:
		if (Phase == 1)
		{
			// no message: the cars' speech bubbles explain the problem (the camera just shows the bridge site)
			if (PhaseTime >= MessageTime + 0.5f) { HideMessage(); CameraOut(); Next(); }
		}
		else if (PhaseTime >= CameraBlendTime) EndSequence();
		break;

	case EBridgeSequence::Build:
		if (Phase == 1)
		{
			if (bEnter)
			{
				ApplyVisual(EDoborokuBridgeState::Normal);
				MeshPivot->SetRelativeLocation(PivotRest - FVector(0.f, 0.f, BuildRiseDepth));
				ShowMessage(TEXT("橋を作るよ！"), TEXT(""));
			}
			if (PhaseTime >= 1.5f) { HideMessage(); Next(); }
		}
		else if (Phase == 2)
		{
			// the bridge rises out of the river, with a light shake as it settles
			// hammering from the start of the rise until the bridge stands (it used to come only at the end, user 2026-12-23)
			for (float T = 0.f; T == 0.f || T <= BuildRiseTime - 0.9f; T += 1.3f)
				if (PhaseTime >= T && (PhaseTime - Dt < T || (T == 0.f && PhaseTime - Dt <= 0.f))) UDoborokuAudioDirector::WorkSite(this, 2, FMath::RoundToInt(T / 1.3f));
			const float A = Smooth(PhaseTime / BuildRiseTime);
			MeshPivot->SetRelativeLocation(PivotRest - FVector(0.f, 0.f, BuildRiseDepth * (1.f - A))
				+ FVector(FMath::Sin(PhaseTime * 30.f) * 30.f * (1.f - A), 0.f, 0.f));
			if (PhaseTime >= BuildRiseTime) { MeshPivot->SetRelativeLocation(PivotRest); ShownState = EDoborokuBridgeState::Normal; Next(); }
		}
		else if (Phase == 3)
		{
			if (bEnter)
			{
				ShowMessage(TEXT("橋が{完成|かんせい}した！\nこれで車も通れるよ！"), FString::Printf(TEXT("{便利|べんり}ポイント +%d"), BuildPoints));
			}
			if (PhaseTime >= MessageTime) { HideMessage(); bPassable = true; Next(); }   // cars start right after the message
		}
		else if (Phase == 4)
		{
			if (PhaseTime >= 3.0f) { CameraOut(); Next(); }   // watch the waiting cars cross
		}
		else if (PhaseTime >= CameraBlendTime) EndSequence();
		break;

	case EBridgeSequence::Reinforce:
		if (Phase == 1)
		{
			// 0.5-2.3 s: work dust marches from one end of the deck to the other while the bridge shudders,
			// 1.5 s: the braced bridge appears under the dust, then it shines and sparkles, then the result message
			const float DustStart = 0.4f, DustStep = 0.13f, SwapAt = 1.5f, GlowLen = 2.6f, DoneAt = 3.0f;
			const int32 DustCount = 10;
			if (bEnter)
			{
				ShowMessage(TEXT("橋を{耐震補強|たいしんほきょう}するよ！"), TEXT(""));
				const FBox B = NormalMesh->Bounds.GetBox();
				const FVector C = B.GetCenter(), E = B.GetExtent();
				const bool bAlongX = E.X >= E.Y;
				const FVector Axis = bAlongX ? FVector(E.X * 0.85f, 0.f, 0.f) : FVector(0.f, E.Y * 0.85f, 0.f);
				const float DeckZ = B.Max.Z - FMath::Min(E.Z * 0.35f, 400.f);
				ReinforceA = FVector(C.X, C.Y, DeckZ) - Axis;
				ReinforceB = FVector(C.X, C.Y, DeckZ) + Axis;
				ReinforceRadius = FMath::Max(bAlongX ? E.Y : E.X, 300.f) * 0.7f;
				ReinforceDust = 0;
				bReinforceSwapped = false;
				bReinforceDoneMsg = false;
			}
			while (ReinforceDust < DustCount && PhaseTime >= DustStart + ReinforceDust * DustStep)
			{
				const FVector P = FMath::Lerp(ReinforceA, ReinforceB, ReinforceDust / float(DustCount - 1));
				ADoborokuPuff::Burst(GetWorld(), P, ReinforceRadius, 6, 2300.f, FLinearColor(0.72f, 0.70f, 0.66f), 1.1f, 240.f);
				++ReinforceDust;
			}
			const float DustEnd = DustStart + DustCount * DustStep;
			if (PhaseTime >= DustStart && PhaseTime < DustEnd)
			{
				const float W = FMath::Sin(PI * (PhaseTime - DustStart) / (DustEnd - DustStart));
				MeshPivot->SetRelativeLocation(PivotRest + FVector(FMath::Sin(PhaseTime * 41.f) * 28.f, FMath::Cos(PhaseTime * 33.f) * 18.f, FMath::Sin(PhaseTime * 47.f) * 10.f) * W);
			}
			else MeshPivot->SetRelativeLocation(PivotRest);
			if (!bReinforceSwapped && PhaseTime >= SwapAt)
			{
				bReinforceSwapped = true;
				ApplyVisual(EDoborokuBridgeState::Reinforced);
				ShownState = EDoborokuBridgeState::Reinforced;
				ReinforceGlow.BeginComponents({ ReinforcedMesh.Get() }, FLinearColor(1.f, 0.62f, 0.12f));
				ADoborokuSparkle::Burst(GetWorld(), ReinforcedMesh->Bounds.GetBox(), 60, 850.f, FLinearColor(1.f, 0.6f, 0.08f), 1.5f, 2.0f);
			}
			if (ReinforceGlow.IsActive())
			{
				const float U = (PhaseTime - SwapAt) / GlowLen;
				if (U >= 1.f) ReinforceGlow.End();
				else ReinforceGlow.Set(FMath::Min(1.f, U * 5.f) * FMath::Pow(1.f - U, 0.8f) * (0.85f + 0.15f * FMath::Sin(PhaseTime * 14.f)), 3.5f);
			}
			for (float T = DustStart; T <= FMath::Max(DustStart, DoneAt - 0.9f); T += 1.3f)
				if (PhaseTime >= T && PhaseTime - Dt < T) UDoborokuAudioDirector::WorkSite(this, 8, FMath::RoundToInt((T - DustStart) / 1.3f));
			if (!bReinforceDoneMsg && PhaseTime >= DoneAt)
			{
				bReinforceDoneMsg = true;
				ShowMessage(TEXT("橋を{耐震補強|たいしんほきょう}したよ！\n{地震|じしん}に強くなったよ！"), FString::Printf(TEXT("安全ポイント +%d"), ReinforcePoints));
			}
			if (PhaseTime >= DoneAt + MessageTime) { HideMessage(); ReinforceGlow.End(); CameraOut(); Next(); }
		}
		else if (PhaseTime >= CameraBlendTime) EndSequence();
		break;

	case EBridgeSequence::Damage:
		if (Phase == 1)
		{
			// the whole town shakes first so it is clear an EARTHQUAKE broke the bridge, then the camera goes to it
			if (TickQuakeIntro(PhaseTime, bEnter))
			{
				HideMessage();
				ApplyVisual(EDoborokuBridgeState::Damaged);
				ShownState = EDoborokuBridgeState::Damaged;
				bPassable = false;
				Next();
			}
		}
		else if (Phase == 2)
		{
			if (bEnter) ShowMessage(TEXT("{地震|じしん}で橋がこわれてしまった！"), TEXT("橋の{耐震補強|たいしんほきょう}をしていなかったから。{防災|ぼうさい}マスで直せるよ"));
			if (PhaseTime >= MessageTime) { HideMessage(); CameraOut(); Next(); }
		}
		else if (PhaseTime >= CameraBlendTime) EndSequence();
		break;

	case EBridgeSequence::Repair:
		if (Phase == 1)
		{
			if (bEnter)
			{
				ApplyVisual(RunningTo);
				ShownState = RunningTo;
				ShowMessage(TEXT("橋が直った！\n車がまた通れるよ！"), TEXT(""));
			}
			if (PhaseTime >= MessageTime) { HideMessage(); bPassable = true; CameraOut(); Next(); }
		}
		else if (PhaseTime >= CameraBlendTime) EndSequence();
		break;

	case EBridgeSequence::QuakeDefended:
		if (Phase == 1)
		{
			if (TickQuakeIntro(PhaseTime, bEnter)) { HideMessage(); Next(); }
		}
		else if (Phase == 2)
		{
			if (bEnter) UDoborokuAudioDirector::PlaySE(this, EDoborokuSE::BoardDefend);
			if (bEnter) ShowMessage(ShownState == EDoborokuBridgeState::Reinforced ? TEXT("橋は{大丈夫|だいじょうぶ}！\n{耐震補強|たいしんほきょう}のおかげだよ！")
				: TEXT("橋は{大丈夫|だいじょうぶ}！\nグレードアップのおかげだよ！"), TEXT("安全ポイント +2"));
			if (PhaseTime >= MessageTime) { HideMessage(); CameraOut(); Next(); }
		}
		else if (PhaseTime >= CameraBlendTime) EndSequence();
		break;

	default:
		EndSequence();
		break;
	}
}

void ADoborokuBridge::EndSequence()
{
	Running = EBridgeSequence::Idle;
	MeshPivot->SetRelativeLocation(PivotRest);
	ReinforceGlow.End();
	HideMessage();
	UDoborokuAudioDirector::StopQuakeSE(this, 0.5f);
	SetBlocking(false);
	DoborokuShows::Release(this);
}

void ADoborokuBridge::ShowMessage(const FString& Main, const FString& Sub)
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

void ADoborokuBridge::HideMessage()
{
	if (MessageWidget)
	{
		MessageWidget->RemoveFromParent();
		MessageWidget = nullptr;
	}
}

void ADoborokuBridge::CameraIn()
{
	APlayerController* PC = UGameplayStatics::GetPlayerController(this, 0);
	if (!PC || !ViewCamera) return;
	ViewCamera->SetActorLocationAndRotation(GetActorLocation() + CameraOffset, CameraRotation);
	PreviousViewTarget = PC->GetViewTarget();
	PC->SetViewTargetWithBlend(ViewCamera, CameraBlendTime, VTBlend_Cubic);
}

void ADoborokuBridge::ShakeView(float Alpha)
{
	if (!ViewCamera) return;
	const float T = GetWorld()->GetTimeSeconds();
	const FVector Off = FVector(FMath::Sin(T * 41.f), FMath::Sin(T * 53.f + 1.3f), FMath::Sin(T * 47.f + 2.1f) * 0.5f) * 160.f * Alpha;
	const FRotator Tilt(FMath::Sin(T * 37.f) * 0.8f * Alpha, 0.f, FMath::Sin(T * 43.f + 0.7f) * 1.2f * Alpha);
	ViewCamera->SetActorLocationAndRotation(GetActorLocation() + CameraOffset + Off, CameraRotation + Tilt);
}

void ADoborokuBridge::CameraOut()
{
	APlayerController* PC = UGameplayStatics::GetPlayerController(this, 0);
	if (!PC) return;
	AActor* Back = PreviousViewTarget ? PreviousViewTarget.Get() : PC->GetPawn();
	if (Back) PC->SetViewTargetWithBlend(Back, CameraBlendTime, VTBlend_Cubic);
}
