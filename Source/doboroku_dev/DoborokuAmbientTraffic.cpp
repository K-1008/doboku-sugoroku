#include "DoborokuAmbientTraffic.h"

#include "Components/PrimitiveComponent.h"
#include "Engine/World.h"

DEFINE_LOG_CATEGORY_STATIC(LogDoborokuTraffic, Log, All);

namespace
{
	constexpr float TrafficFar = 1.0e8f;
}

ADoborokuAmbientTraffic::ADoborokuAmbientTraffic()
{
	PrimaryActorTick.bCanEverTick = true;
	RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
}

bool ADoborokuAmbientTraffic::IsOnScreen(const AActor* A, float Tolerance) const
{
	// AActor::WasRecentlyRendered counts shadow-map renders too, and the sun's virtual shadow map covers the whole
	// town, so every car always looked "rendered". Only a draw in the main view counts here.
	const float Since = GetWorld()->GetTimeSeconds() - Tolerance;
	TInlineComponentArray<UPrimitiveComponent*> Prims(A);
	for (const UPrimitiveComponent* P : Prims)
		if (P && P->IsRegistered() && P->GetLastRenderTimeOnScreen() > Since) return true;
	return false;
}

FVector ADoborokuAmbientTraffic::Side(const FVector& D) const
{
	// UE: X forward, Y right. Left of D is (D.Y, -D.X).
	return bKeepLeft ? FVector(D.Y, -D.X, 0.f) : FVector(-D.Y, D.X, 0.f);
}

void ADoborokuAmbientTraffic::BuildGraph()
{
	Nodes.Reset();
	TArray<FVector> Raw;
	for (AActor* T : StreetTiles)
		if (T) Raw.Add(T->GetActorLocation() + FVector(0.f, 0.f, ZOffset));
	const int32 N = Raw.Num();

	// merge tiles that sit close together (corner fans, gap fillers, duplicated tiles) into one junction node
	TArray<int32> Parent;
	Parent.SetNum(N);
	for (int32 I = 0; I < N; ++I) Parent[I] = I;
	auto FindRoot = [&Parent](int32 X)
	{
		while (Parent[X] != X) { Parent[X] = Parent[Parent[X]]; X = Parent[X]; }
		return X;
	};
	const float M2 = MergeDistance * MergeDistance;
	for (int32 I = 0; I < N; ++I)
		for (int32 J = I + 1; J < N; ++J)
			if (FVector::DistSquared2D(Raw[I], Raw[J]) < M2) Parent[FindRoot(I)] = FindRoot(J);

	TMap<int32, int32> RootToNode;
	TArray<int32> NodeOf;
	NodeOf.SetNum(N);
	TArray<int32> Count;
	for (int32 I = 0; I < N; ++I)
	{
		const int32 R = FindRoot(I);
		int32* K = RootToNode.Find(R);
		if (!K)
		{
			K = &RootToNode.Add(R, Nodes.Num());
			Nodes.AddDefaulted();
			Nodes.Last().P = FVector::ZeroVector;
			Count.Add(0);
		}
		NodeOf[I] = *K;
		Nodes[*K].P += Raw[I];
		++Count[*K];
	}
	for (int32 K = 0; K < Nodes.Num(); ++K) Nodes[K].P /= float(Count[K]);

	const float L2 = LinkDistance * LinkDistance;
	for (int32 I = 0; I < N; ++I)
		for (int32 J = I + 1; J < N; ++J)
		{
			const int32 A = NodeOf[I], B = NodeOf[J];
			if (A == B || FVector::DistSquared2D(Raw[I], Raw[J]) >= L2) continue;
			Nodes[A].Links.AddUnique(B);
			Nodes[B].Links.AddUnique(A);
		}
	UE_LOG(LogDoborokuTraffic, Log, TEXT("Traffic graph: %d tiles -> %d nodes"), N, Nodes.Num());
}

void ADoborokuAmbientTraffic::Extend(FCar& C)
{
	const FNode& NC = Nodes[C.Cur];
	const FVector In = (NC.P - Nodes[C.Prev].P).GetSafeNormal2D();
	// choose the next node: any link but the one we came from and none that turns sharply back
	// (a U-turn only at a dead end); prefer going on
	const float MinDot = FMath::Cos(FMath::DegreesToRadians(MaxTurnAngle));
	TArray<int32> Opts;
	TArray<float> W;
	float Sum = 0.f;
	for (int32 L : NC.Links)
	{
		if (L == C.Prev) continue;
		const float Dot = FVector::DotProduct(In, (Nodes[L].P - NC.P).GetSafeNormal2D());
		if (Dot < MinDot) continue;
		Opts.Add(L);
		const float Wi = Dot > 0.7f ? 2.2f : 1.f;
		W.Add(Wi);
		Sum += Wi;
	}
	int32 Next = C.Prev;
	if (Opts.Num() > 0)
	{
		float R = Rng.FRandRange(0.f, Sum);
		Next = Opts.Last();
		for (int32 K = 0; K < Opts.Num(); ++K) { R -= W[K]; if (R <= 0.f) { Next = Opts[K]; break; } }
	}
	const FVector DirIn = In;
	const FVector DirOut = (Nodes[Next].P - NC.P).GetSafeNormal2D();
	const bool bUTurn = FVector::DotProduct(DirIn, DirOut) < -0.8f;
	const float Rt = FMath::Min(TurnRadius, 0.45f * FMath::Min(FVector::Dist2D(NC.P, Nodes[C.Prev].P), FVector::Dist2D(NC.P, Nodes[Next].P)));
	const FVector PIn = NC.P - DirIn * Rt + Side(DirIn) * LaneOffset;
	const FVector POut = NC.P + DirOut * Rt + Side(DirOut) * LaneOffset;
	const float K = bUTurn ? Rt * 1.6f : Rt * 0.55f;
	const FVector P1 = PIn + DirIn * K, P2 = POut - DirOut * K;
	C.Pts.Add(PIn);
	for (int32 S = 1; S <= 8; ++S)
	{
		const float U = S / 8.f, V = 1.f - U;
		C.Pts.Add(V * V * V * PIn + 3.f * V * V * U * P1 + 3.f * V * U * U * P2 + U * U * U * POut);
	}
	C.Prev = C.Cur;
	C.Cur = Next;
}

float ADoborokuAmbientTraffic::PathLength(const FCar& C) const
{
	float Len = 0.f;
	FVector Q = C.Pos;
	for (const FVector& P : C.Pts) { Len += FVector::Dist(Q, P); Q = P; }
	return Len;
}

void ADoborokuAmbientTraffic::Sample(const FCar& C, TArray<FSample>& Out) const
{
	constexpr float Step = 100.f;
	Out.Reset();
	Out.Add({ C.Pos, C.Dir, 0.f });
	float S = 0.f, Next = Step;
	FVector Q = C.Pos;
	for (const FVector& P : C.Pts)
	{
		if (Next > LookAhead) break;
		const FVector Seg = P - Q;
		const float Len = Seg.Size();
		if (Len < 1.f) { Q = P; continue; }
		const FVector Dn = Seg / Len;
		FVector D2 = Dn.GetSafeNormal2D();
		if (D2.IsNearlyZero()) D2 = C.Dir;
		while (Next <= S + Len && Next <= LookAhead)
		{
			Out.Add({ Q + Dn * (Next - S), D2, Next });
			Next += Step;
		}
		S += Len;
		Q = P;
	}
}

bool ADoborokuAmbientTraffic::BodiesOverlap(const FVector& PA, const FVector& DA, const FCar& A,
	const FVector& PB, const FVector& DB, const FCar& B) const
{
	// 2D oriented boxes (separating axis test); each box carries half of the margins
	const FVector2D Fa(DA.X, DA.Y), Ra(-DA.Y, DA.X), Fb(DB.X, DB.Y), Rb(-DB.Y, DB.X);
	const float LA = A.HalfL + 0.5f * MarginLong, WA = A.HalfW + 0.5f * MarginSide;
	const float LB = B.HalfL + 0.5f * MarginLong, WB = B.HalfW + 0.5f * MarginSide;
	const FVector2D T(PB.X - PA.X, PB.Y - PA.Y);
	const FVector2D Axes[4] = { Fa, Ra, Fb, Rb };
	for (const FVector2D& Ax : Axes)
	{
		const float RA = LA * FMath::Abs(FVector2D::DotProduct(Fa, Ax)) + WA * FMath::Abs(FVector2D::DotProduct(Ra, Ax));
		const float RB = LB * FMath::Abs(FVector2D::DotProduct(Fb, Ax)) + WB * FMath::Abs(FVector2D::DotProduct(Rb, Ax));
		if (FMath::Abs(FVector2D::DotProduct(T, Ax)) > RA + RB) return false;
	}
	return true;
}

void ADoborokuAmbientTraffic::BeginPlay()
{
	Super::BeginPlay();
	Rng.Initialize(20260924);
	BuildGraph();
	if (Nodes.Num() < 2 || CarClasses.Num() == 0) return;

	// start positions: nodes with links, spread out
	TArray<int32> Starts;
	for (int32 I = 0; I < Nodes.Num(); ++I) if (Nodes[I].Links.Num() > 0) Starts.Add(I);
	for (int32 I = Starts.Num() - 1; I > 0; --I) Starts.Swap(I, Rng.RandRange(0, I));
	TArray<int32> Chosen;
	for (int32 S : Starts)
	{
		if (Chosen.Num() >= NumCars) break;
		bool bFar = true;
		for (int32 C : Chosen) if (FVector::Dist2D(Nodes[C].P, Nodes[S].P) < 4000.f) { bFar = false; break; }
		if (bFar) Chosen.Add(S);
	}
	for (int32 K = 0; K < Chosen.Num(); ++K)
	{
		TSubclassOf<AActor> Cls = CarClasses[K % CarClasses.Num()];
		if (!Cls) continue;
		FActorSpawnParameters P;
		P.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
		P.ObjectFlags |= RF_Transient;
		const int32 S = Chosen[K];
		AActor* A = GetWorld()->SpawnActor<AActor>(Cls, Nodes[S].P, FRotator::ZeroRotator, P);
		if (!A) continue;
		A->SetActorScale3D(FVector(CarScale));
		A->SetActorEnableCollision(false);
		FCar C;
		C.Actor = A;
		{
			// the nose is local +Y, so at zero rotation the length is the Y extent
			FVector Origin, Extent;
			A->GetActorBounds(false, Origin, Extent);
			C.HalfL = FMath::Max(Extent.Y, 200.f);
			C.HalfW = FMath::Max(Extent.X, 150.f);
		}
		C.Prev = S;
		C.Cur = Nodes[S].Links[Rng.RandRange(0, Nodes[S].Links.Num() - 1)];
		const FVector D = (Nodes[C.Cur].P - Nodes[S].P).GetSafeNormal2D();
		C.Pos = Nodes[S].P + Side(D) * LaneOffset;
		C.Dir = D;
		C.SpeedNow = 0.f;
		Extend(C);
		Cars.Add(C);
	}
}

void ADoborokuAmbientTraffic::EndPlay(const EEndPlayReason::Type Reason)
{
	for (FCar& C : Cars) if (AActor* A = C.Actor.Get()) A->Destroy();
	Cars.Reset();
	PairWinner.Reset();
	Super::EndPlay(Reason);
}

void ADoborokuAmbientTraffic::Tick(float Dt)
{
	Super::Tick(Dt);
	const int32 N = Cars.Num();
	if (N == 0 || Dt <= 0.f) return;

	// 1) each car's route ahead
	TArray<TArray<FSample>> Fut;
	Fut.SetNum(N);
	TArray<bool> Valid;
	Valid.SetNum(N);
	for (int32 I = 0; I < N; ++I)
	{
		FCar& C = Cars[I];
		Valid[I] = C.Actor.IsValid();
		if (!Valid[I]) continue;
		int32 Guard = 0;
		while (PathLength(C) < LookAhead + 400.f && Guard++ < 16) Extend(C);
		Sample(C, Fut[I]);
	}

	// 2) where two routes meet, the car that gets there first goes, the other stops short of it
	TArray<float> StopDist;
	StopDist.Init(TrafficFar, N);
	TArray<TArray<int32>> YieldTo;
	YieldTo.SetNum(N);
	for (int32 I = 0; I < N; ++I)
	{
		for (int32 J = I + 1; J < N; ++J)
		{
			const int32 Key = I * 1024 + J;
			if (!Valid[I] || !Valid[J]
				|| FVector::Dist2D(Cars[I].Pos, Cars[J].Pos) > 2.f * LookAhead + 3000.f)
			{
				PairWinner.Remove(Key);
				continue;
			}
			const FCar& CI = Cars[I];
			const FCar& CJ = Cars[J];
			const float Reach = FMath::Square(CI.HalfL + CJ.HalfL + MarginLong + 50.f);
			float FirstI = TrafficFar, FirstJ = TrafficFar;
			for (const FSample& A : Fut[I])
			{
				for (const FSample& B : Fut[J])
				{
					if (A.S >= FirstI && B.S >= FirstJ) break;
					if (FVector::DistSquared2D(A.P, B.P) > Reach) continue;
					if (!BodiesOverlap(A.P, A.D, CI, B.P, B.D, CJ)) continue;
					FirstI = FMath::Min(FirstI, A.S);
					FirstJ = FMath::Min(FirstJ, B.S);
				}
			}
			if (FirstI >= TrafficFar)
			{
				PairWinner.Remove(Key);
				continue;
			}
			int32 Win;
			if (int32* W = PairWinner.Find(Key))
			{
				Win = *W;
				// the loser's body is already in the winner's way: it has to clear out first
				const bool bLoserIsI = Win == J;
				if ((bLoserIsI ? FirstI : FirstJ) <= 0.f && (bLoserIsI ? FirstJ : FirstI) > 0.f)
				{
					Win = bLoserIsI ? I : J;
					*W = Win;
				}
			}
			else
			{
				auto CanStop = [this](const FCar& C, float First)
				{
					return C.SpeedNow * C.SpeedNow / (2.f * Decel) + 0.5f * StopGap <= First;
				};
				const bool bStopI = CanStop(CI, FirstI), bStopJ = CanStop(CJ, FirstJ);
				if (FirstI <= 0.f && FirstJ > 0.f) Win = I;
				else if (FirstJ <= 0.f && FirstI > 0.f) Win = J;
				else if (!bStopI && bStopJ) Win = I;
				else if (!bStopJ && bStopI) Win = J;
				else Win = (FirstJ < FirstI - 1.f) ? J : I;
				PairWinner.Add(Key, Win);
			}
			const int32 Lo = (Win == I) ? J : I;
			StopDist[Lo] = FMath::Min(StopDist[Lo], (Lo == I ? FirstI : FirstJ) - StopGap);
			YieldTo[Lo].Add(Win);
		}
	}

	// a ring of cars all waiting for each other: the lowest-numbered one may go (it still never touches anyone)
	for (int32 I = 0; I < N; ++I)
	{
		if (YieldTo[I].Num() == 0 || Cars[I].Waited < 6.f) continue;
		bool bRing = true;
		for (int32 W : YieldTo[I]) if (Cars[W].Waited < 6.f || W < I) { bRing = false; break; }
		if (bRing) StopDist[I] = TrafficFar;
	}

	// 3) move
	for (int32 I = 0; I < N; ++I)
	{
		if (!Valid[I]) continue;
		FCar& C = Cars[I];
		AActor* A = C.Actor.Get();

		const bool bFlooded = FloodRadius > 0.f && FVector::Dist2D(C.Pos, FloodCenter) < FloodRadius;
		float V = bFlooded ? FMath::FInterpTo(C.SpeedNow, 0.f, Dt, 2.5f) : FMath::Min(Speed, C.SpeedNow + Accel * Dt);
		float Move;
		if (StopDist[I] < TrafficFar)
		{
			const float Room = FMath::Max(0.f, StopDist[I]);
			V = FMath::Min(V, FMath::Sqrt(2.f * Decel * Room));
			Move = FMath::Min(V * Dt, Room);
		}
		else Move = V * Dt;

		// never drive into another car's body
		if (Move > 0.f)
		{
			FVector Q = C.Pos, D = C.Dir;
			float M = Move;
			for (const FVector& P : C.Pts)
			{
				const float Seg = FVector::Dist(Q, P);
				if (Seg >= M) { const FVector Dn = (P - Q) / FMath::Max(Seg, 1.f); Q += Dn * M; if (!Dn.GetSafeNormal2D().IsNearlyZero()) D = Dn.GetSafeNormal2D(); M = 0.f; break; }
				M -= Seg;
				Q = P;
			}
			for (int32 J = 0; J < N && Move > 0.f; ++J)
			{
				if (J == I || !Valid[J]) continue;
				const FCar& O = Cars[J];
				if (!BodiesOverlap(Q, D, C, O.Pos, O.Dir, O)) continue;
				const bool bWasTouching = BodiesOverlap(C.Pos, C.Dir, C, O.Pos, O.Dir, O);
				if (!bWasTouching || FVector::Dist2D(Q, O.Pos) <= FVector::Dist2D(C.Pos, O.Pos)) Move = 0.f;
			}
		}
		C.SpeedNow = Move > 0.f ? V : 0.f;
		C.Waited = Move < 1.f ? C.Waited + Dt : 0.f;

		while (Move > 0.f && C.Pts.Num() > 0)
		{
			const FVector To = C.Pts[0] - C.Pos;
			const float D = To.Size();
			if (D <= Move) { C.Pos = C.Pts[0]; C.Pts.RemoveAt(0); Move -= D; }
			else { C.Pos += To / D * Move; Move = 0.f; }
		}
		// trail of where the car has been (the rear follows it)
		if (C.Trail.Num() == 0 || FVector::Dist2D(C.Trail.Last(), C.Pos) > 25.f)
		{
			C.Trail.Add(C.Pos);
			float Len = 0.f;
			for (int32 T = C.Trail.Num() - 1; T > 0; --T)
			{
				Len += FVector::Dist2D(C.Trail[T], C.Trail[T - 1]);
				if (Len > 2.f * C.HalfL) { C.Trail.RemoveAt(0, T - 1); break; }
			}
		}
		// heading: from the rear (behind on the trail) to the front (ahead on the route), like a car body on a curve
		{
			const float Half = 0.6f * C.HalfL;
			FVector Front = C.Pos;
			{
				float Look = Half;
				FVector Q = C.Pos;
				for (const FVector& P : C.Pts)
				{
					const float Seg = FVector::Dist2D(Q, P);
					if (Seg >= Look) { Front = Q + (P - Q) * (Look / Seg); Look = 0.f; break; }
					Look -= Seg;
					Q = P;
					Front = P;
				}
			}
			FVector Rear = C.Pos;
			{
				float Look = Half;
				FVector Q = C.Pos;
				for (int32 T = C.Trail.Num() - 1; T >= 0 && Look > 0.f; --T)
				{
					const float Seg = FVector::Dist2D(Q, C.Trail[T]);
					if (Seg >= Look) { Q = Q + (C.Trail[T] - Q) * (Look / Seg); Look = 0.f; break; }
					Look -= Seg;
					Q = C.Trail[T];
				}
				Rear = Q - C.Dir * Look;   // trail too short (just spawned): extend straight back
			}
			const FVector H = (Front - Rear).GetSafeNormal2D();
			if (!H.IsNearlyZero())
			{
				const float Cur = C.Dir.Rotation().Yaw;
				const float Want = H.Rotation().Yaw;
				const float Step = MaxYawRate * Dt;
				const float Delta = FMath::Clamp(FMath::FindDeltaAngleDegrees(Cur, Want), -Step, Step);
				C.Dir = FRotator(0.f, Cur + Delta, 0.f).Vector().GetSafeNormal2D();
			}
		}
		FRotator Rot(0.f, C.Dir.Rotation().Yaw + YawOffset, 0.f);
		if (bFlooded)
		{
			// rocking a little in the current
			const float T = GetWorld()->GetTimeSeconds() + I * 1.7f;
			Rot.Pitch = FMath::Sin(T * 1.3f) * 1.6f;
			Rot.Roll = FMath::Sin(T * 0.9f + 0.6f) * 2.2f;
		}
		// moving a car blueprint updates every component and invalidates its cached shadow pages, so a car nobody sees
		// is only moved a few times a second (2026-09-29 load reduction). The simulation above still runs every frame,
		// and a car coming into view is at most OffscreenMoveInterval behind.
		C.MoveClock -= Dt;
		if (C.MoveClock <= 0.f || IsOnScreen(A, 0.2f))
		{
			A->SetActorLocationAndRotation(C.Pos, Rot);
			C.MoveClock = OffscreenMoveInterval;
		}
	}
}
