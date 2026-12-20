#include "DoborokuTrafficCar.h"
#include "DoborokuReflection.h"
#include "DoborokuBridge.h"
#include "DoborokuSpeechBubble.h"
#include "GameFramework/PlayerController.h"
#include "Engine/Texture2D.h"
#include "Kismet/GameplayStatics.h"

ADoborokuTrafficCar::ADoborokuTrafficCar()
{
	PrimaryActorTick.bCanEverTick = true;
	// project the bubble after the camera has moved this frame, or it trails the speaker while the camera pans
	PrimaryActorTick.TickGroup = TG_PostUpdateWork;
	RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
}

void ADoborokuTrafficCar::BeginPlay()
{
	Super::BeginPlay();
	Cum.Reset();
	float L = 0.f;
	for (int32 i = 0; i < Path.Num(); ++i)
	{
		if (i > 0) L += FVector::Dist2D(Path[i - 1], Path[i]);
		Cum.Add(L);
	}
	S = FMath::Clamp(StartFraction, 0.f, 1.f) * L;
	Dir = bStartForward ? 1.f : -1.f;
	SpeedNow = Speed;
	if (CarActor && Path.Num() >= 2)
	{
		CarActor->SetActorEnableCollision(false);
		Place(true);
	}
}

bool ADoborokuTrafficCar::CanCross() const
{
	return GapIndex < 0 || (Bridge && Bridge->IsPassable());
}

void ADoborokuTrafficCar::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	if (!CarActor || Path.Num() < 2) return;
	const float L = Cum.Last();
	UpdateBubble(DeltaSeconds);

	if (Pause > 0.f)
	{
		Pause -= DeltaSeconds;
		Place(false);
		UpdateDeckHiding();
		return;
	}

	// the stop line in front of the missing bridge, for the current direction
	float StopS = -1.f;
	if (GapIndex >= 0 && GapIndex + 1 < Cum.Num() && !CanCross())
	{
		const float A = Cum[GapIndex] - StopMargin, B = Cum[GapIndex + 1] + StopMargin;
		if (Dir > 0.f && S <= A + 1.f) StopS = A;
		if (Dir < 0.f && S >= B - 1.f) StopS = B;
	}

	// ease into the stop line / the path end, pull away gently
	float Target = Speed;
	const float Brake = 1500.f;
	if (StopS >= 0.f) Target = FMath::Min(Target, FMath::Sqrt(2.f * 900.f * FMath::Max(0.f, FMath::Abs(StopS - S))) + 30.f);
	const float EndS = Dir > 0.f ? L : 0.f;
	Target = FMath::Min(Target, FMath::Sqrt(2.f * 900.f * FMath::Abs(EndS - S)) + 60.f);
	SpeedNow = FMath::FInterpConstantTo(SpeedNow, Target, DeltaSeconds, Brake);

	float NewS = S + Dir * SpeedNow * DeltaSeconds;
	bWaitingAtBridge = false;
	if (StopS >= 0.f && ((Dir > 0.f && NewS >= StopS) || (Dir < 0.f && NewS <= StopS)))
	{
		NewS = StopS;
		SpeedNow = 0.f;
		bWaitingAtBridge = true;
	}
	if (NewS >= L) { NewS = L; Dir = -1.f; Pause = EndPause; SpeedNow = 0.f; }
	else if (NewS <= 0.f) { NewS = 0.f; Dir = 1.f; Pause = EndPause; SpeedNow = 0.f; }
	S = NewS;
	Place(false);
	UpdateDeckHiding();
}

void ADoborokuTrafficCar::UpdateDeckHiding()
{
	// a car on the deck when the bridge breaks / gets its reinforcement would float over the broken deck or drive
	// through the swap, so it disappears while on the deck and comes back once it has left it
	bool bHide = false;
	if (Bridge && GapIndex >= 0 && GapIndex + 1 < Cum.Num() && Bridge->HidesTrafficOnDeck())
		bHide = S > Cum[GapIndex] - DeckHideMargin && S < Cum[GapIndex + 1] + DeckHideMargin;
	if (bHide != bDeckHidden)
	{
		bDeckHidden = bHide;
		CarActor->SetActorHiddenInGame(bHide);
	}
}

void ADoborokuTrafficCar::Place(bool bSnapRotation)
{
	// locate S on the polyline
	int32 i = 0;
	while (i + 2 < Cum.Num() && S > Cum[i + 1]) ++i;
	const float SegLen = FMath::Max(Cum[i + 1] - Cum[i], 1.f);
	const float T = FMath::Clamp((S - Cum[i]) / SegLen, 0.f, 1.f);
	const FVector P = FMath::Lerp(Path[i], Path[i + 1], T);
	FVector Fwd = (Path[i + 1] - Path[i]).GetSafeNormal2D() * Dir;
	// left-hand traffic: keep to the left of the direction of travel
	const FVector Left(-Fwd.Y, Fwd.X, 0.f);
	const FVector Loc = P + Left * LaneOffset + FVector(0.f, 0.f, ZOffset);
	const FRotator Want(0.f, Fwd.Rotation().Yaw + YawOffset, 0.f);
	FRotator Rot = CarActor->GetActorRotation();
	Rot = bSnapRotation ? Want : FMath::RInterpTo(Rot, Want, GetWorld()->GetDeltaSeconds(), 4.f);
	CarActor->SetActorLocationAndRotation(FMath::VInterpTo(CarActor->GetActorLocation(), Loc, GetWorld()->GetDeltaSeconds(), bSnapRotation ? 0.f : 12.f), Rot);
	if (bSnapRotation) CarActor->SetActorLocation(Loc);
}

void ADoborokuTrafficCar::UpdateBubble(float Dt)
{
	if (!bShowBubble || !CarActor || GapIndex < 0 || !Bridge || !BeforeTexture) return;

	// the car just got the go-ahead after standing at the bridge
	if (bWasWaiting && !bWaitingAtBridge && CanCross()) CelebrateLeft = CelebrateTime;
	bWasWaiting = bWaitingAtBridge;
	if (CelebrateLeft > 0.f) CelebrateLeft -= Dt;

	// checked every frame: the bubble must vanish the moment the piece stops
	bool bWalkerNear = false;
	{
		// speak only while a piece near the car is actually walking (user request 2026-09-25)
		if (Bridge->PieceClass)
		{
			TArray<AActor*> Pieces;
			UGameplayStatics::GetAllActorsOfClass(this, Bridge->PieceClass, Pieces);
			const FVector CarLoc = CarActor->GetActorLocation();
			for (AActor* P : Pieces)
				if (P && DoborokuRefl::GetBool(P, TEXT("bIsMoving")) && FVector::Dist2D(P->GetActorLocation(), CarLoc) <= PieceRange)
				{
					bWalkerNear = true;
					break;
				}
		}
	}
	if (bWalkerNear) ShowLeft = MovingHoldTime;
	else if (ShowLeft > 0.f) ShowLeft -= Dt;

	// what would the car say right now?
	const bool bBroken = Bridge->ShownState == EDoborokuBridgeState::Damaged;
	const bool bHasLine = bWaitingAtBridge || (CelebrateLeft > 0.f && CanCross());
	const bool bShow = bHasLine && (bWalkerNear || ShowLeft > 0.f);
	APlayerController* PC = UGameplayStatics::GetPlayerController(this, 0);

	if (!bShow || !PC)
	{
		if (Bubble && Bubble->IsInViewport()) Bubble->RemoveFromParent();
		return;
	}

	if (!Bubble)
	{
		Bubble = CreateWidget<UDoborokuSpeechBubble>(PC);
		if (!Bubble) return;
		Bubble->Setup(BeforeTexture, CompletedTexture, DamagedTexture, BubbleWidth);
		Bubble->SetAlignmentInViewport(Bubble->TailAlignment());
	}
	Bubble->SetKind(bWaitingAtBridge ? (bBroken ? EBubbleKind::Damaged : EBubbleKind::Before) : EBubbleKind::Completed);

	FVector2D Screen;
	const FVector Anchor = CarActor->GetActorLocation() + FVector(0.f, 0.f, BubbleHeight);
	if (PC->ProjectWorldLocationToScreen(Anchor, Screen, true))
	{
		// the viewport slot (and its alignment) is dropped on RemoveFromParent, so set it again on every re-add
		if (!Bubble->IsInViewport()) { Bubble->AddToViewport(-10); Bubble->SetAlignmentInViewport(Bubble->TailAlignment()); }
		Bubble->SetPositionInViewport(Screen, true);
	}
	else if (Bubble->IsInViewport())
	{
		Bubble->RemoveFromParent();
	}
}
