#include "DoborokuResidentNPC.h"
#include "Animation/AnimInstance.h"
#include "Animation/AnimMontage.h"
#include "Animation/AnimSequenceBase.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/SkeletalMeshComponent.h"
#include "EngineUtils.h"
#include "Kismet/GameplayStatics.h"

ADoborokuResidentNPC::ADoborokuResidentNPC()
{
	PrimaryActorTick.bCanEverTick = true;
	Root = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
	RootComponent = Root;
	Root->SetMobility(EComponentMobility::Movable);
	Body = CreateDefaultSubobject<USkeletalMeshComponent>(TEXT("Body"));
	Body->SetupAttachment(Root);
	Body->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Body->SetGenerateOverlapEvents(false);
	Body->SetCanEverAffectNavigation(false);
	// off screen the pose is not evaluated at all (2026-09-29 load reduction: 17 residents cost ~1.2 ms of game thread
	// with AlwaysTickPose). The reference T-pose a camera cut used to reveal came from a resident that had NEVER been
	// evaluated; BeginPlay now evaluates one pose up front (EvaluatePoseOnce), so a cut shows the last pose instead.
	Body->VisibilityBasedAnimTickOption = EVisibilityBasedAnimTickOption::OnlyTickPoseWhenRendered;
	// "rendered" must mean ON SCREEN: the directional light's virtual shadow map covers the whole town, so with the
	// default (any render, shadows included) every resident counted as rendered and nothing was saved. An off-screen
	// resident's shadow falling into view then keeps its last pose, which is not noticeable at this scale.
	Body->bUseScreenRenderStateForUpdate = true;
}

void ADoborokuResidentNPC::ApplyBody()
{
	if (!Body) return;
	const float S = Height / FMath::Max(MeshHeight, 0.01f);
	Body->SetRelativeScale3D(FVector(S));
	Body->SetRelativeRotation(FRotator(0.f, BodyYaw, 0.f));
	Body->SetRelativeLocation(BodyOffset);
}

void ADoborokuResidentNPC::OnConstruction(const FTransform& Transform)
{
	Super::OnConstruction(Transform);
	RefreshPose();
}

void ADoborokuResidentNPC::RefreshPose()
{
	ApplyBody();
	// show the resident's pose in the editor too, so placing them is WYSIWYG
	UAnimSequenceBase* Pose = Mode == EDoborokuResidentMode::Sit && SitAnim ? SitAnim.Get() : IdleAnim.Get();
	if (Body && Pose && Body->GetSkeletalMeshAsset())
	{
		Body->SetAnimationMode(EAnimationMode::AnimationSingleNode);
		Body->OverrideAnimationData(Pose, true, true, 0.f, 1.f);
	}
}

void ADoborokuResidentNPC::BeginPlay()
{
	Super::BeginPlay();
	ApplyBody();
	Rng.Initialize(GetTypeHash(GetName()) ^ (uint32)FDateTime::Now().GetTicks());
	Playing = EPlay::None;
	if (Mode == EDoborokuResidentMode::Walk && Waypoints.Num() >= 2)
	{
		SetActorLocation(Waypoints[0]);
		GroundZ = Waypoints[0].Z;
		NextPoint = 1;
		Step = 1;
		PauseLeft = Rng.FRandRange(0.f, PauseTime.Y);   // don't all set off on the same frame
	}
	PhaseLeft = Rng.FRandRange(0.f, ChatListenTime.Y);
	bChatTalking = Rng.FRand() < 0.5f;
	ExtraLeft = Rng.FRandRange(8.f, 20.f);
	Play(Mode == EDoborokuResidentMode::Sit ? EPlay::Sit : EPlay::Idle);
	EvaluatePoseOnce();
}

void ADoborokuResidentNPC::EvaluatePoseOnce()
{
	// a valid pose for the resident's first rendered frame, whatever the camera cuts to
	if (!Body || !Body->GetSkeletalMeshAsset()) return;
	Body->TickAnimation(0.f, false);
	Body->RefreshBoneTransforms();
}

void ADoborokuResidentNPC::UpdateTickRate()
{
	// off screen a standing / chatting / sitting resident only switches animations, so a few updates a second are
	// plenty. Walkers stay per-frame: a coarse step would show as a jerk for the moment it takes them to walk into view.
	const bool bSeen = bSpeakingNow || Mode == EDoborokuResidentMode::Walk
		|| (Body && Body->GetLastRenderTimeOnScreen() > GetWorld()->GetTimeSeconds() - 0.25f);
	const float Want = bSeen ? 0.f : OffscreenTickInterval;
	if (!FMath::IsNearlyEqual(GetActorTickInterval(), Want)) SetActorTickInterval(Want);
}

void ADoborokuResidentNPC::Play(EPlay What)
{
	if (What == Playing || !Body) return;
	UAnimSequenceBase* Anim = nullptr;
	switch (What)
	{
	case EPlay::Idle:  Anim = IdleAnim; break;
	case EPlay::Talk:  Anim = TalkAnim ? TalkAnim.Get() : IdleAnim.Get(); break;
	case EPlay::Walk:  Anim = WalkAnim ? WalkAnim.Get() : IdleAnim.Get(); break;
	case EPlay::Sit:   Anim = SitAnim ? SitAnim.Get() : IdleAnim.Get(); break;
	case EPlay::Extra: Anim = ExtraAnim ? ExtraAnim.Get() : IdleAnim.Get(); break;
	default: break;
	}
	if (!Anim) return;
	const bool bFirst = Playing == EPlay::None;
	Playing = What;
	const bool bLoop = What != EPlay::Extra;

	if (AnimClass && (Body->GetAnimationMode() != EAnimationMode::AnimationBlueprint || Body->GetAnimClass() != AnimClass))
	{
		Body->SetAnimationMode(EAnimationMode::AnimationBlueprint);
		Body->SetAnimInstanceClass(AnimClass);
	}
	UAnimInstance* AI = AnimClass ? Body->GetAnimInstance() : nullptr;
	if (!AI)
	{
		Body->PlayAnimation(Anim, bLoop);
		return;
	}
	UAnimMontage* M = UAnimMontage::CreateSlotAnimationAsDynamicMontage(Anim, TEXT("DefaultSlot"), bFirst ? 0.f : BlendTime, BlendTime, 1.f, bLoop ? 100000 : 1);
	if (!M) return;
	M->bEnableAutoBlendOut = !bLoop;
	AI->Montage_Play(M, 1.f);
	// residents placed side by side must not breathe / gesture in sync
	if (bFirst || What == EPlay::Talk) AI->Montage_SetPosition(M, Rng.FRandRange(0.f, Anim->GetPlayLength()));
}

bool ADoborokuResidentNPC::TraceGround(const FVector& At, float RefZ, float& OutZ) const
{
	UWorld* W = GetWorld();
	if (!W) return false;
	// every static surface under the feet; keep the highest one near the planned pavement height (RefZ, from the
	// sidewalk tiles' tops). Benches, planters, mailboxes and bus-shelter roofs are well above that window, so a walker
	// never steps up onto them.
	TArray<FHitResult> Hits;
	FCollisionObjectQueryParams Obj;
	Obj.AddObjectTypesToQuery(ECC_WorldStatic);
	FCollisionQueryParams Q(SCENE_QUERY_STAT(ResidentGround), false, this);
	W->LineTraceMultiByObjectType(Hits, FVector(At.X, At.Y, RefZ + 400.f), FVector(At.X, At.Y, RefZ - 800.f), Obj, Q);
	bool bFound = false;
	for (const FHitResult& H : Hits)
	{
		const float Z = H.ImpactPoint.Z;
		if (Z > RefZ + GroundWindowUp || Z < RefZ - GroundWindowDown) continue;
		if (!bFound || Z > OutZ) { OutZ = Z; bFound = true; }
	}
	return bFound;
}

void ADoborokuResidentNPC::TurnToward(const FVector& Target, float Dt)
{
	const FVector D = (Target - GetActorLocation()).GetSafeNormal2D();
	if (D.IsNearlyZero()) return;
	const float Want = D.Rotation().Yaw;
	const FRotator Cur = GetActorRotation();
	const float Err = FMath::Abs(FRotator::NormalizeAxis(Want - Cur.Yaw));
	// ease in (reach the full turn rate in ~0.3 s) and out (slow down over the last ~40 degrees)
	CurTurn = Err < 0.5f ? 0.f : FMath::Min3(CurTurn + TurnRate * 3.f * Dt, TurnRate, 15.f + Err * 5.f);
	const float Yaw = FMath::FixedTurn(Cur.Yaw, Want, CurTurn * Dt);
	SetActorRotation(FRotator(0.f, Yaw, 0.f));
}

void ADoborokuResidentNPC::Advance(float WantSpeed, float Dt, float MaxStep)
{
	const float Full = FMath::Max(FullSpeed(), 1.f);
	CurSpeed = FMath::FInterpConstantTo(CurSpeed, WantSpeed, Dt, Full / FMath::Max(BlendTime, 0.05f));
	const bool bMoving = CurSpeed > Full * 0.05f;
	Play(bMoving || WantSpeed > 0.f ? EPlay::Walk : EPlay::Idle);
	if (Body) Body->GlobalAnimRateScale = Playing == EPlay::Walk ? FMath::Clamp(CurSpeed / Full, 0.3f, 1.f) : 1.f;
	if (!bMoving) { if (WantSpeed <= 0.f) CurSpeed = 0.f; return; }
	const FVector Pos = GetActorLocation();
	FVector NewPos = Pos + GetActorForwardVector() * FMath::Min(CurSpeed * Dt, MaxStep);
	NewPos.Z = FMath::FInterpTo(Pos.Z, GroundZ, Dt, 12.f);
	SetActorLocation(NewPos);
}

bool ADoborokuResidentNPC::IsBlocked(const FVector& Dir) const
{
	const FVector Me = GetActorLocation();
	auto InFront = [&](const FVector& P)
	{
		const FVector To = P - Me;
		const float D = To.Size2D();
		return D < PersonalSpace && D > 1.f && FVector::DotProduct(To.GetSafeNormal2D(), Dir) > 0.4f;
	};
	for (TActorIterator<ADoborokuResidentNPC> It(GetWorld()); It; ++It)
		if (*It != this && InFront(It->GetActorLocation())) return true;
	if (PieceClass)
	{
		TArray<AActor*> Pieces;
		UGameplayStatics::GetAllActorsOfClass(this, PieceClass, Pieces);
		for (AActor* P : Pieces)
			if (P && InFront(P->GetActorLocation())) return true;
	}
	return false;
}

void ADoborokuResidentNPC::SetSpeaking(bool bSpeaking)
{
	bSpeakingNow = bSpeaking;
}

void ADoborokuResidentNPC::TickWalk(float Dt)
{
	if (Waypoints.Num() < 2) { Play(EPlay::Idle); return; }
	if (PauseLeft > 0.f)
	{
		PauseLeft -= Dt;
		Advance(0.f, Dt);
		return;
	}
	const FVector Pos = GetActorLocation();
	const FVector Target = Waypoints[NextPoint];
	FVector To = Target - Pos;
	To.Z = 0.f;
	const float Dist = To.Size();
	if (Dist < 60.f)
	{
		// reached a point: pick the next (ping-pong at the ends, or wrap round a loop)
		const bool bEnd = bLoopPath ? false : (NextPoint + Step < 0 || NextPoint + Step >= Waypoints.Num());
		if (bLoopPath) NextPoint = (NextPoint + 1) % Waypoints.Num();
		else
		{
			if (bEnd) Step = -Step;
			NextPoint += Step;
		}
		if (bEnd || Rng.FRand() < 0.15f) PauseLeft = Rng.FRandRange(PauseTime.X, PauseTime.Y);
		return;
	}
	const FVector Dir = To / Dist;
	TurnToward(Target, Dt);
	const float Err = FMath::Abs(FRotator::NormalizeAxis(Dir.Rotation().Yaw - GetActorRotation().Yaw));
	if (Err <= 50.f && IsBlocked(Dir))
	{
		// wait for whoever is in the way; two walkers meeting head-on would wait forever, so give up and turn back
		Advance(0.f, Dt);
		BlockedTime += Dt;
		if (BlockedTime > GiveWayTime)
		{
			BlockedTime = 0.f;
			if (bLoopPath) NextPoint = (NextPoint - 1 + Waypoints.Num()) % Waypoints.Num();
			else
			{
				NextPoint = FMath::Clamp(NextPoint - Step, 0, Waypoints.Num() - 1);
				Step = -Step;
			}
		}
		return;
	}
	BlockedTime = 0.f;
	// turning back is a small walked arc (about 1 m at this scale), not a statue spinning on the spot
	const float Speed = FullSpeed() * FMath::GetMappedRangeValueClamped(FVector2f(30.f, 120.f), FVector2f(1.f, 0.35f), Err);

	// follow the pavement height; a cheap trace a few times a second is plenty at walking speed
	TraceClock -= Dt;
	if (TraceClock <= 0.f)
	{
		TraceClock = 0.1f;
		// planned height: the waypoints carry the pavement top, interpolate between the previous and next one
		const int32 PrevIdx = bLoopPath ? (NextPoint - 1 + Waypoints.Num()) % Waypoints.Num() : FMath::Clamp(NextPoint - Step, 0, Waypoints.Num() - 1);
		const FVector Prev = Waypoints[PrevIdx];
		const float SegLen = FVector::Dist2D(Prev, Target);
		const float Alpha = SegLen > 1.f ? FMath::Clamp(1.f - Dist / SegLen, 0.f, 1.f) : 1.f;
		const float RefZ = FMath::Lerp(Prev.Z, Target.Z, Alpha);
		float Z;
		GroundZ = TraceGround(Pos, RefZ, Z) ? Z : RefZ;
	}
	Advance(Speed, Dt, Dist + 10.f);
}

void ADoborokuResidentNPC::TickChat(float Dt)
{
	if (FaceTarget) TurnToward(FaceTarget->GetActorLocation(), Dt);
	PhaseLeft -= Dt;
	if (PhaseLeft <= 0.f)
	{
		bChatTalking = !bChatTalking;
		const FVector2D R = bChatTalking ? ChatTalkTime : ChatListenTime;
		PhaseLeft = Rng.FRandRange(R.X, R.Y);
	}
	Play(bChatTalking ? EPlay::Talk : EPlay::Idle);
}

void ADoborokuResidentNPC::TickStand(float Dt)
{
	if (!ExtraAnim) { Play(EPlay::Idle); return; }
	ExtraLeft -= Dt;
	if (Playing == EPlay::Extra)
	{
		if (ExtraLeft <= 0.f) { Play(EPlay::Idle); ExtraLeft = Rng.FRandRange(10.f, 25.f); }
	}
	else if (ExtraLeft <= 0.f)
	{
		Play(EPlay::Extra);
		ExtraLeft = FMath::Max(ExtraAnim->GetPlayLength() - BlendTime, 0.5f);
	}
	else Play(EPlay::Idle);
}

void ADoborokuResidentNPC::Tick(float Dt)
{
	Super::Tick(Dt);
	UpdateTickRate();
	if (Mode != EDoborokuResidentMode::Walk || bSpeakingNow)
	{
		CurSpeed = 0.f;
		if (Body) Body->GlobalAnimRateScale = 1.f;
	}
	if (bSpeakingNow)
	{
		// the construction's speaker: face the board camera and talk while its bubble is up
		if (APlayerCameraManager* Cam = UGameplayStatics::GetPlayerCameraManager(this, 0))
			TurnToward(Cam->GetCameraLocation(), Dt);
		Play(Mode == EDoborokuResidentMode::Sit ? EPlay::Sit : EPlay::Talk);
		return;
	}
	switch (Mode)
	{
	case EDoborokuResidentMode::Walk: TickWalk(Dt); break;
	case EDoborokuResidentMode::Chat: TickChat(Dt); break;
	case EDoborokuResidentMode::Sit:  Play(EPlay::Sit); break;
	default:                          TickStand(Dt); break;
	}
}
