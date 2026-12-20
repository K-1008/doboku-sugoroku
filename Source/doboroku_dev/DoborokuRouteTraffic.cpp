#include "DoborokuRouteTraffic.h"

#include "Components/SceneComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/World.h"
#include "EngineUtils.h"

namespace
{
	FVector2D Left2D(const FVector& T) { return FVector2D(T.Y, -T.X); }   // left of a travel direction (Z up, Y right)

	bool IsCarActor(const AActor* A)
	{
		if (!A) return false;
		const FString N = A->GetClass()->GetName();
		return N.StartsWith(TEXT("SM_Car")) || N.StartsWith(TEXT("SM_Van")) || N.StartsWith(TEXT("SM_Futuristic"));
	}
}

ADoborokuRouteTraffic::ADoborokuRouteTraffic()
{
	PrimaryActorTick.bCanEverTick = true;
	RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
}

void ADoborokuRouteTraffic::BeginPlay()
{
	Super::BeginPlay();
	Cum.Reset();
	float Acc = 0.f;
	for (int32 I = 0; I < Path.Num(); ++I)
	{
		if (I > 0) Acc += FVector::Dist2D(Path[I - 1], Path[I]);
		Cum.Add(Acc);
	}
	State.SetNum(Cars.Num());
	if (Path.Num() < 2) return;
	for (int32 I = 0; I < Cars.Num(); ++I)
	{
		AActor* C = Cars[I];
		if (!C) continue;
		if (USceneComponent* R = C->GetRootComponent()) R->SetMobility(EComponentMobility::Movable);
		FCarState& St = State[I];
		St.S = Project(C->GetActorLocation());
		FVector P, T;
		PathAt(St.S, P, T);
		const float Heading = C->GetActorRotation().Yaw - YawOffset;
		const FVector HeadingDir = FRotator(0.f, Heading, 0.f).Vector();
		St.Dir = FVector::DotProduct(HeadingDir, T) >= 0.f ? 1.f : -1.f;
		St.Lateral = St.Dir * LaneOffset;
		St.Yaw = (T * St.Dir).Rotation().Yaw;
		Place(I);
	}
	GatherObstacles();
}

void ADoborokuRouteTraffic::PathAt(float S, FVector& OutPos, FVector& OutTangent) const
{
	const int32 N = Path.Num();
	S = FMath::Clamp(S, 0.f, Cum.Last());
	int32 I = 1;
	while (I < N - 1 && Cum[I] < S) ++I;
	const float Len = FMath::Max(1.f, Cum[I] - Cum[I - 1]);
	const float A = FMath::Clamp((S - Cum[I - 1]) / Len, 0.f, 1.f);
	OutPos = FMath::Lerp(Path[I - 1], Path[I], A);
	FVector T = Path[I] - Path[I - 1];
	T.Z = 0.f;
	OutTangent = T.GetSafeNormal();
}

float ADoborokuRouteTraffic::Project(const FVector& P) const
{
	float Best = 1e20f, BestS = 0.f;
	for (int32 I = 1; I < Path.Num(); ++I)
	{
		const FVector2D A(Path[I - 1]), B(Path[I]), Q(P);
		const FVector2D E = B - A;
		const float L2 = FMath::Max(1.f, E.SizeSquared());
		const float T = FMath::Clamp(FVector2D::DotProduct(Q - A, E) / L2, 0.f, 1.f);
		const float D = FVector2D::DistSquared(Q, A + E * T);
		if (D < Best) { Best = D; BestS = Cum[I - 1] + T * FMath::Sqrt(L2); }
	}
	return BestS;
}

void ADoborokuRouteTraffic::Place(int32 I) const
{
	AActor* C = Cars.IsValidIndex(I) ? Cars[I].Get() : nullptr;
	if (!C) return;
	const FCarState& St = State[I];
	FVector P, T;
	PathAt(St.S, P, T);
	const FVector2D L = Left2D(T);
	const FVector Pos(P.X + L.X * St.Lateral, P.Y + L.Y * St.Lateral, P.Z + ZOffset);
	C->SetActorLocationAndRotation(Pos, FRotator(0.f, St.Yaw + YawOffset, 0.f));
}

void ADoborokuRouteTraffic::GatherObstacles()
{
	OtherCars.Reset();
	TMap<const UClass*, bool> IsCarClass;   // one name check per class instead of per actor
	for (TActorIterator<AActor> It(GetWorld()); It; ++It)
	{
		const UClass* C = It->GetClass();
		const bool* Known = IsCarClass.Find(C);
		const bool bCar = Known ? *Known : IsCarClass.Add(C, IsCarActor(*It));
		if (bCar && !Cars.Contains(*It)) OtherCars.Add(*It);
	}
}

float ADoborokuRouteTraffic::Clearance(int32 I, const FVector& Pos, const FVector& Fwd, bool& bOutPiece, int32& OutCarIndex) const
{
	float Best = 1e9f;
	bOutPiece = false;
	OutCarIndex = INDEX_NONE;
	const FCarState& Me = State[I];
	// our own cars: compare along the road (a car in the other lane round a bend is not "ahead")
	for (int32 J = 0; J < State.Num(); ++J)
	{
		if (J == I || !Cars[J]) continue;
		const FCarState& O = State[J];
		const bool bSameLane = O.TurnT >= 0.f || O.Dir == Me.Dir;   // a turning car blocks both lanes
		if (!bSameLane) continue;
		const float Ahead = (O.S - Me.S) * Me.Dir;
		if (Ahead <= 0.f || Ahead > LookAhead) continue;
		const float Gap = Ahead - CarStopDistance;
		if (Gap < Best) { Best = Gap; OutCarIndex = J; }
	}
	auto Test = [&](const FVector& Q, float HalfWidth, float Stop, bool bPiece)
	{
		const FVector2D D(Q - Pos);
		const FVector2D F(Fwd);
		const float Ahead = FVector2D::DotProduct(D, F);
		if (Ahead <= 0.f || Ahead > LookAhead) return;
		const float Lat = FMath::Abs(FVector2D::CrossProduct(F, D));
		if (Lat > HalfWidth) return;
		const float Gap = Ahead - Stop;
		if (Gap < Best) { Best = Gap; bOutPiece = bPiece; OutCarIndex = bPiece ? INDEX_NONE : -2; }
	};
	for (const FVector& Q : PiecePoints) Test(Q, PieceHalfWidth, PieceStopDistance, true);
	for (const TWeakObjectPtr<AActor>& A : OtherCars)
		if (const AActor* C = A.Get())
			if (!C->IsHidden()) Test(C->GetActorLocation(), LaneHalfWidth, CarStopDistance, false);
	return Best;
}

bool ADoborokuRouteTraffic::TargetLaneClear(int32 I) const
{
	const FCarState& Me = State[I];
	const float NewDir = -Me.Dir;
	for (int32 J = 0; J < State.Num(); ++J)
	{
		if (J == I || !Cars[J]) continue;
		const FCarState& O = State[J];
		if ((O.Dir == NewDir || O.TurnT >= 0.f) && FMath::Abs(O.S - Me.S) < CarStopDistance * 1.6f) return false;
	}
	FVector P, T;
	PathAt(Me.S, P, T);
	const FVector2D L = Left2D(T);
	const FVector Target(P.X + L.X * NewDir * LaneOffset, P.Y + L.Y * NewDir * LaneOffset, P.Z);
	for (const FVector& Q : PiecePoints) if (FVector::Dist2D(Q, Target) < PieceStopDistance) return false;
	for (const TWeakObjectPtr<AActor>& A : OtherCars)
		if (const AActor* C = A.Get()) if (!C->IsHidden() && FVector::Dist2D(C->GetActorLocation(), Target) < CarStopDistance) return false;
	return true;
}

void ADoborokuRouteTraffic::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	if (Path.Num() < 2 || Cum.Num() != Path.Num()) return;
	const float Len = Cum.Last();

	GatherLeft -= DeltaSeconds;
	if (GatherLeft <= 0.f) { GatherLeft = 1.f; GatherObstacles(); }
	PiecePoints.Reset();
	static TWeakObjectPtr<UClass> PieceClass;
	if (!PieceClass.IsValid()) PieceClass = LoadObject<UClass>(nullptr, TEXT("/Game/Doboroku/Blueprints/Board/BP_PlayerPiece.BP_PlayerPiece_C"));
	if (PieceClass.IsValid())
		for (TActorIterator<AActor> It(GetWorld(), PieceClass.Get()); It; ++It)
		{
			PiecePoints.Add(It->GetActorLocation());
			TArray<USkeletalMeshComponent*> Meshes;
			It->GetComponents(Meshes);
			for (const USkeletalMeshComponent* M : Meshes) if (M && M->IsVisible()) PiecePoints.Add(M->GetComponentLocation());
		}

	// pass 1: what is ahead of every car
	TArray<float> Gap;
	TArray<int32> Blocker;
	Gap.SetNum(State.Num());
	Blocker.SetNum(State.Num());
	for (int32 I = 0; I < State.Num(); ++I)
	{
		Gap[I] = 1e9f;
		Blocker[I] = INDEX_NONE;
		if (!Cars[I] || State[I].TurnT >= 0.f || State[I].Pause > 0.f) continue;
		FVector P, T;
		PathAt(State[I].S, P, T);
		bool bPiece = false;
		Gap[I] = Clearance(I, P, T * State[I].Dir, bPiece, Blocker[I]);
	}

	for (int32 I = 0; I < State.Num(); ++I)
	{
		if (!Cars[I]) continue;
		FCarState& St = State[I];

		if (St.TurnT >= 0.f)   // turning round at a path end: swing across into the other lane, nose round to the right
		{
			const float From = St.Dir * LaneOffset;
			St.TurnT = FMath::Min(1.f, St.TurnT + DeltaSeconds / FMath::Max(0.1f, TurnTime));
			const float A = 0.5f - 0.5f * FMath::Cos(PI * St.TurnT);
			FVector P, T;
			PathAt(St.S, P, T);
			const float StartYaw = (T * St.Dir).Rotation().Yaw;
			St.Lateral = FMath::Lerp(From, -From, A);
			St.Yaw = StartYaw + 180.f * A;
			if (St.TurnT >= 1.f)
			{
				St.TurnT = -1.f;
				St.Dir = -St.Dir;
				St.Lateral = St.Dir * LaneOffset;
				St.Yaw = (T * St.Dir).Rotation().Yaw;
				St.SpeedNow = 0.f;
			}
			Place(I);
			continue;
		}
		if (St.Pause > 0.f)
		{
			St.Pause -= DeltaSeconds;
			if (St.Pause <= 0.f)
			{
				if (TargetLaneClear(I)) St.TurnT = 0.f;
				else St.Pause = 0.25f;   // try again shortly
			}
			Place(I);
			continue;
		}

		// two of our cars that stop each other (only possible around a turning car): the lower index goes first
		float MyGap = Gap[I];
		const int32 J = Blocker[I];
		if (J >= 0 && J < I && Blocker[J] == I) MyGap = 1e9f;

		const float ToEnd = St.Dir > 0.f ? Len - St.S : St.S;
		float Target = Speed;
		Target = FMath::Min(Target, FMath::Sqrt(2.f * 900.f * FMath::Max(0.f, ToEnd)) + 40.f);
		if (MyGap < 1e8f) Target = MyGap <= 0.f ? 0.f : FMath::Min(Target, FMath::Sqrt(2.f * Decel * MyGap));
		St.SpeedNow = FMath::FInterpConstantTo(St.SpeedNow, Target, DeltaSeconds, Target < St.SpeedNow ? Decel : Accel);
		St.S = FMath::Clamp(St.S + St.Dir * St.SpeedNow * DeltaSeconds, 0.f, Len);

		FVector P, T;
		PathAt(St.S, P, T);
		St.Lateral = FMath::FInterpConstantTo(St.Lateral, St.Dir * LaneOffset, DeltaSeconds, 400.f);
		St.Yaw = FMath::FixedTurn(St.Yaw, (T * St.Dir).Rotation().Yaw, 120.f * DeltaSeconds);
		if ((St.Dir > 0.f && St.S >= Len - 1.f) || (St.Dir < 0.f && St.S <= 1.f))
		{
			St.SpeedNow = 0.f;
			St.Pause = EndPause;
		}
		Place(I);
	}
}
