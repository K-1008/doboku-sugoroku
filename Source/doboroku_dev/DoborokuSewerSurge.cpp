#include "DoborokuSewerSurge.h"

#include "DoborokuPuff.h"
#include "Components/AudioComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/GameStateBase.h"
#include "Kismet/GameplayStatics.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Materials/MaterialInterface.h"
#include "NiagaraComponent.h"
#include "Components/SplineComponent.h"
#include "Sound/SoundBase.h"
#include "Sound/SoundClass.h"

namespace
{
	int32 SurgeGetInt(const UObject* O, FName N, int32 Def)
	{
		if (O) if (const FIntProperty* P = FindFProperty<FIntProperty>(O->GetClass(), N)) return P->GetPropertyValue_InContainer(O);
		return Def;
	}
	float SurgeGetReal(const UObject* O, FName N, float Def)
	{
		if (!O) return Def;
		if (const FDoubleProperty* D = FindFProperty<FDoubleProperty>(O->GetClass(), N)) return (float)D->GetPropertyValue_InContainer(O);
		if (const FFloatProperty* F = FindFProperty<FFloatProperty>(O->GetClass(), N)) return F->GetPropertyValue_InContainer(O);
		return Def;
	}
	FLinearColor SurgeVec(const FVector& V) { return FLinearColor((float)V.X, (float)V.Y, (float)V.Z, 1.f); }
	float SurgeSmooth(float X) { X = FMath::Clamp(X, 0.f, 1.f); return X * X * (3.f - 2.f * X); }
}

ADoborokuSewerSurge::ADoborokuSewerSurge()
{
	PrimaryActorTick.bCanEverTick = true;
	RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));

	static ConstructorHelpers::FObjectFinder<UStaticMesh> SheetF(TEXT("/Game/MiniGames/PipeCleaner/Wave/SM_SewerSurgeSheet.SM_SewerSurgeSheet"));
	static ConstructorHelpers::FObjectFinder<UMaterialInterface> WaterF(TEXT("/Game/MiniGames/PipeCleaner/Wave/M_SewerSurge.M_SewerSurge"));
	static ConstructorHelpers::FObjectFinder<UStaticMesh> DropF(TEXT("/Engine/BasicShapes/Sphere.Sphere"));
	static ConstructorHelpers::FObjectFinder<UMaterialInterface> DropMatF(TEXT("/Game/MiniGames/PipeCleaner/Wave/M_SewerDrop.M_SewerDrop"));
	static ConstructorHelpers::FObjectFinder<USoundBase> RushF(TEXT("/Game/ProceduralBuildingGenerator/Sound/Wav/AmbientLooping/River02.River02"));
	SheetMesh = SheetF.Object;
	WaterMaterial = WaterF.Object;
	DropMesh = DropF.Object;
	DropMaterial = DropMatF.Object;
	RushSound = RushF.Object;
	static ConstructorHelpers::FClassFinder<AActor> SplashF(TEXT("/Game/_SplineVFX/_GenericSource/BP/BP_SplineVFX_WaterSplash"));
	SplashClass = SplashF.Class;

	// Lvl_PipeCleaner: main pipe along X (0..12600, floor half-width 1200), branches at X 3150 (+Y), 6300 (-Y),
	// 9450 (+Y) out to |Y| 4650 (floor half-width 800), manhole chambers at the three junctions.
	auto S = [this](FVector A, FVector B, float W, float H, float C, float D)
	{
		FDoborokuSurgeStream X; X.Start = A; X.End = B; X.Width = W; X.SprayHalfWidth = H; X.CrestHeight = C; X.StartDelay = D;
		X.SplashLanes = H > 900.f ? TArray<float>{ -700.f, 0.f, 700.f } : TArray<float>{ -320.f, 320.f };
		Streams.Add(X);
	};
	S(FVector(14600.f, 0.f, 0.f), FVector(6350.f, 0.f, 0.f), 3400.f, 1100.f, 300.f, 0.f);
	S(FVector(-2000.f, 0.f, 0.f), FVector(6250.f, 0.f, 0.f), 3400.f, 1100.f, 300.f, 0.f);
	S(FVector(3150.f, 6400.f, 0.f), FVector(3150.f, -1150.f, 0.f), 2300.f, 720.f, 250.f, 0.25f);
	S(FVector(6300.f, -6400.f, 0.f), FVector(6300.f, 1150.f, 0.f), 2300.f, 720.f, 250.f, 0.25f);
	S(FVector(9450.f, 6400.f, 0.f), FVector(9450.f, -1150.f, 0.f), 2300.f, 720.f, 250.f, 0.25f);

	auto F = [this](FVector Top, FVector Bot, FVector Across, float W, float D, bool bCross, bool bTrickle)
	{
		FDoborokuSurgeFall X; X.Top = Top; X.Bottom = Bot; X.Across = Across; X.Width = W; X.StartDelay = D; X.bCross = bCross;
		X.bTrickleDuringWarning = bTrickle;
		Falls.Add(X);
	};
	// the pipe ends are open tunnels now (water comes out of the dark along the floor): only the manholes pour
	for (float X : {3150.f, 6300.f, 9450.f})
		F(FVector(X, 0.f, 3300.f), FVector(X, 0.f, 30.f), FVector(1, 0, 0), 650.f, 0.45f, true, false);
}

void ADoborokuSewerSurge::BeginPlay()
{
	Super::BeginPlay();
	BuildComponents();
	// the old wave (BP_PipeWave: one hump from the east end only) is replaced by this show
	for (TActorIterator<AActor> It(GetWorld()); It; ++It)
		if (It->GetClass()->GetName().StartsWith(TEXT("BP_PipeWave")))
		{
			It->SetActorTickEnabled(false);
			It->SetActorHiddenInGame(true);
		}
}

ADoborokuSewerSurge::FSheet ADoborokuSewerSurge::MakeSheet(bool bVertical)
{
	FSheet Out;
	UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(this);
	C->SetupAttachment(RootComponent);
	C->SetMobility(EComponentMobility::Movable);
	C->SetUsingAbsoluteLocation(true);
	C->SetUsingAbsoluteRotation(true);
	C->SetUsingAbsoluteScale(true);
	C->SetStaticMesh(SheetMesh);
	C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	C->SetCastShadow(false);
	C->SetCanEverAffectNavigation(false);
	C->SetHiddenInGame(true);
	C->SetTranslucentSortPriority(bVertical ? 3 : 2);
	C->RegisterComponent();
	Out.C = C;
	Out.M = C->CreateDynamicMaterialInstance(0, WaterMaterial);
	if (Out.M)
	{
		Out.M->SetVectorParameterValue(TEXT("WaterColor"), WaterColor);
		Out.M->SetVectorParameterValue(TEXT("FoamColor"), FoamColor);
		Out.M->SetScalarParameterValue(TEXT("Brightness"), Brightness);
		Out.M->SetScalarParameterValue(TEXT("Vertical"), bVertical ? 1.f : 0.f);
		if (bVertical)
		{
			Out.M->SetScalarParameterValue(TEXT("Speed"), 1900.f);
			Out.M->SetScalarParameterValue(TEXT("RippleH"), 12.f);
			Out.M->SetScalarParameterValue(TEXT("FrontFadeLen"), 60.f);
			Out.M->SetScalarParameterValue(TEXT("CrestH"), 0.f);
			Out.M->SetScalarParameterValue(TEXT("Churn"), 0.9f);
		}
	}
	return Out;
}

void ADoborokuSewerSurge::BuildComponents()
{
	if (!SheetMesh || !WaterMaterial) return;
	for (int32 I = 0; I < Streams.Num(); ++I)
	{
		FSheet S = MakeSheet(false);
		StreamComps.Add(S.C);
		StreamMIDs.Add(S.M);
	}
	for (int32 I = 0; I < Falls.Num(); ++I)
		for (int32 K = 0; K < (Falls[I].bCross ? 2 : 1); ++K)
		{
			FSheet S = MakeSheet(true);
			FallComps.Add(S.C);
			FallMIDs.Add(S.M);
			FallOwner.Add(I * 2 + K);
		}
	if (DropMesh)
	{
		Drops = NewObject<UInstancedStaticMeshComponent>(this);
		Drops->SetupAttachment(RootComponent);
		Drops->SetMobility(EComponentMobility::Movable);
		Drops->SetUsingAbsoluteLocation(true);
		Drops->SetUsingAbsoluteRotation(true);
		Drops->SetUsingAbsoluteScale(true);
		Drops->SetStaticMesh(DropMesh);
		if (DropMaterial) Drops->SetMaterial(0, DropMaterial);
		Drops->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		Drops->SetCastShadow(false);
		Drops->SetCanEverAffectNavigation(false);
		Drops->RegisterComponent();
		Drops->SetWorldTransform(FTransform::Identity);
		TArray<FTransform> Init;
		Init.Init(FTransform(FQuat::Identity, FVector(6300.f, 0.f, -5000.f), FVector::ZeroVector), MaxDrops);
		Drops->AddInstances(Init, false, true);
	}
	SprayAcc.Init(0.f, Streams.Num());
	MistAcc.Init(0.f, Streams.Num());
	FallAcc.Init(0.f, Falls.Num());
	StreamArrived.Init(false, Streams.Num());
	StreamSplashed.Init(false, Streams.Num());
	FallSplashed.Init(false, Falls.Num());
}

// the lit play area (Lvl_PipeCleaner): main pipe X 0..12614, branch ends at |Y| 4600; beyond it the tunnels fade to black
static bool SurgeInside(const FVector& P) { return P.X >= 0.f && P.X <= 12614.f && FMath::Abs(P.Y) <= 4600.f; }
static float SurgeEntryDist(const FVector& Start, const FVector& Dir, float Len)
{
	for (float D = 0.f; D < Len; D += 50.f)
		if (SurgeInside(Start + Dir * D)) return D;
	return 0.f;
}

AActor* ADoborokuSewerSurge::SpawnSplash(const TArray<FVector>& Points, float GrowSpeed, float Scale)
{
	if (!SplashClass || Points.Num() < 2 || !GetWorld()) return nullptr;
	const FTransform Xf(FQuat::Identity, Points[0], FVector(Scale));
	AActor* A = GetWorld()->SpawnActorDeferred<AActor>(SplashClass, Xf, this, nullptr, ESpawnActorCollisionHandlingMethod::AlwaysSpawn);
	if (!A) return nullptr;
	// GrowSpeed is the play rate of the actor's Progress timeline (set in its construction script)
	if (FDoubleProperty* P = FindFProperty<FDoubleProperty>(A->GetClass(), TEXT("GrowSpeed"))) P->SetPropertyValue_InContainer(A, GrowSpeed);
	else if (FFloatProperty* F = FindFProperty<FFloatProperty>(A->GetClass(), TEXT("GrowSpeed"))) F->SetPropertyValue_InContainer(A, GrowSpeed);
	A->FinishSpawning(Xf);
	if (USplineComponent* Sp = A->FindComponentByClass<USplineComponent>())
	{
		Sp->ClearSplinePoints(false);
		for (const FVector& V : Points) Sp->AddSplinePoint(V, ESplineCoordinateSpace::World, false);
		for (int32 I = 0; I < Points.Num(); ++I) Sp->SetSplinePointType(I, ESplinePointType::Linear, false);
		Sp->UpdateSpline();
	}
	Splashes.Add(A);
	return A;
}

void ADoborokuSewerSurge::StopSplashes()
{
	for (AActor* A : Splashes)
	{
		if (!A) continue;
		TArray<UNiagaraComponent*> NCs;
		A->GetComponents(NCs);
		for (UNiagaraComponent* N : NCs) N->Deactivate();
		A->SetLifeSpan(FMath::Max(SplashLinger, 0.1f));
	}
	Splashes.Reset();
}

float ADoborokuSewerSurge::FlowTime() const
{
	return FMath::Max(0.5f, SurgeGetReal(GS.Get(), TEXT("WaveDuration"), DefaultFlowTime));
}

void ADoborokuSewerSurge::DebugStart()
{
	if (!StreamComps.Num()) BuildComponents();
	StartShow();
}

void ADoborokuSewerSurge::Tick(float Dt)
{
	Super::Tick(Dt);
	if (!GS.IsValid()) GS = GetWorld() ? GetWorld()->GetGameState() : nullptr;
	const int32 Phase = SurgeGetInt(GS.Get(), TEXT("WavePhase"), 0);
	if (Phase == 2 && LastPhase != 2 && !bActive) StartShow();
	LastPhase = Phase;

	if (bActive) UpdateShow(Dt);
	else if (Phase == 1) UpdateWarning(Dt);
	else if (WarnT > 0.f)
	{
		WarnT = 0.f;
		for (UStaticMeshComponent* C : FallComps) if (C) C->SetHiddenInGame(true);
	}
	UpdateDrops(Dt);
}

void ADoborokuSewerSurge::UpdateWarning(float Dt)
{
	// "下水がくるぞ!": thin trickles start at the outlets
	WarnT += Dt;
	const float A = SurgeSmooth(WarnT / 1.2f);
	for (int32 K = 0; K < FallComps.Num(); ++K)
	{
		const FDoborokuSurgeFall& F = Falls[FallOwner[K] / 2];
		UStaticMeshComponent* C = FallComps[K];
		UMaterialInstanceDynamic* M = FallMIDs[K];
		if (!C || !M) continue;
		if (!F.bTrickleDuringWarning) { C->SetHiddenInGame(true); continue; }
		const FVector Across = (FallOwner[K] % 2) ? FVector::CrossProduct(FVector::UpVector, F.Across).GetSafeNormal() : F.Across.GetSafeNormal();
		const float W = F.Width * 0.22f * (0.9f + 0.1f * FMath::Sin(WarnT * 7.f));
		const float H = (F.Top - F.Bottom).Size();
		C->SetWorldTransform(FTransform(FRotationMatrix::MakeFromXY(-FVector::UpVector, Across).ToQuat(), F.Top, FVector(H / 100.f, W / 100.f, 1.f)));
		C->SetHiddenInGame(false);
		M->SetVectorParameterValue(TEXT("FlowDir"), FLinearColor(0, 0, -1, 1));
		M->SetVectorParameterValue(TEXT("PerpDir"), SurgeVec(Across));
		M->SetVectorParameterValue(TEXT("StartPos"), SurgeVec(F.Top - FVector(0, 0, 50)));
		M->SetVectorParameterValue(TEXT("FrontPos"), SurgeVec(F.Bottom));
		M->SetScalarParameterValue(TEXT("Opacity"), 0.5f * A);
		M->SetScalarParameterValue(TEXT("Churn"), 0.5f);
		FallAcc[FallOwner[K] / 2] += Dt * 10.f * A;
		while (FallAcc[FallOwner[K] / 2] >= 1.f)
		{
			FallAcc[FallOwner[K] / 2] -= 1.f;
			const FVector P = F.Bottom + Across * FMath::FRandRange(-W * 0.5f, W * 0.5f) + FVector(0, 0, 20);
			AddDrop(P, FVector(FMath::FRandRange(-150.f, 150.f), FMath::FRandRange(-150.f, 150.f), FMath::FRandRange(200.f, 420.f)), F.Bottom.Z);
		}
	}
}

void ADoborokuSewerSurge::StartShow()
{
	bActive = true;
	T = 0.f;
	WarnT = 0.f;
	for (int32 I = 0; I < StreamArrived.Num(); ++I) StreamArrived[I] = StreamSplashed[I] = false;
	for (int32 I = 0; I < FallSplashed.Num(); ++I) FallSplashed[I] = false;
	bSplashStopped = false;
	StopSplashes();
	if (RushSound)
	{
		if (Rush) Rush->Stop();
		Rush = UGameplayStatics::SpawnSound2D(this, RushSound, 1.f, 1.f, 0.f, nullptr, false, false);
		if (Rush)
		{
			Rush->SoundClassOverride = LoadObject<USoundClass>(nullptr, TEXT("/Game/Audio/SC_SE.SC_SE"));
			Rush->FadeIn(0.35f, RushVolume);
		}
	}
	// the outlets burst open
	for (const FDoborokuSurgeFall& F : Falls)
		if (F.bTrickleDuringWarning) Burst(F.Bottom, FVector::ZeroVector, F.Width * 0.3f, 30, F.Bottom.Z);
}

void ADoborokuSewerSurge::EndShow()
{
	bActive = false;
	StopSplashes();
	for (UStaticMeshComponent* C : StreamComps) if (C) C->SetHiddenInGame(true);
	for (UStaticMeshComponent* C : FallComps) if (C) C->SetHiddenInGame(true);
	if (Rush) { Rush->FadeOut(0.6f, 0.f); Rush = nullptr; }
}

void ADoborokuSewerSurge::UpdateShow(float Dt)
{
	T += Dt;
	const float D = FlowTime();
	const float DrainStart = D + HoldTime;
	const float Drain = FMath::Clamp((T - DrainStart) / FMath::Max(DrainTime, 0.1f), 0.f, 1.f);
	if (Drain >= 1.f) { EndShow(); return; }
	const float Fade = 1.f - SurgeSmooth(Drain);
	const float Level = WaterLevel - 70.f * SurgeSmooth(Drain);
	if (Rush && Drain > 0.f && Rush->IsPlaying() && T - Dt <= DrainStart) Rush->FadeOut(DrainTime, 0.f);
	if (!bSplashStopped && T >= D + HoldTime * 0.5f) { bSplashStopped = true; StopSplashes(); }

	for (int32 I = 0; I < Streams.Num(); ++I)
	{
		const FDoborokuSurgeStream& S = Streams[I];
		UStaticMeshComponent* C = StreamComps.IsValidIndex(I) ? StreamComps[I] : nullptr;
		UMaterialInstanceDynamic* M = StreamMIDs.IsValidIndex(I) ? StreamMIDs[I] : nullptr;
		if (!C || !M) continue;
		const FVector Delta = S.End - S.Start;
		const float Len = Delta.Size2D();
		const FVector Dir = FVector(Delta.X, Delta.Y, 0.f).GetSafeNormal();
		const FVector Perp(-Dir.Y, Dir.X, 0.f);
		const float Dur = FMath::Max(0.3f, D - S.StartDelay);
		const float U = FMath::Clamp((T - S.StartDelay) / Dur, 0.f, 1.f);
		if (T < S.StartDelay) { C->SetHiddenInGame(true); continue; }
		const float Ease = 1.f - FMath::Pow(1.f - U, FrontEase);
		const float Dist = Len * Ease;
		const float SinceEnd = FMath::Max(0.f, T - (S.StartDelay + Dur));
		const float Crest = S.CrestHeight * (U < 1.f ? SurgeSmooth(U * 8.f) : FMath::Max(0.f, 1.f - SinceEnd / 0.8f));
		const FVector Base = S.Start + FVector(0, 0, Level);
		const FVector Front = Base + Dir * Dist;
		const float Entry = SurgeEntryDist(S.Start, Dir, Len);
		if (!StreamSplashed[I] && Dist >= Entry)
		{
			StreamSplashed[I] = true;
			const float Rest = FMath::Max(0.1f, Dur * (1.f - U));
			for (float Off : S.SplashLanes)
			{
				const FVector A = S.Start + Dir * Entry + Perp * Off + FVector(0, 0, WaterLevel + 20.f);
				const FVector B = S.End + Perp * Off + FVector(0, 0, WaterLevel + 20.f);
				SpawnSplash({ A, (A + B) * 0.5f, B }, 1.f / Rest, SplashScale);
			}
		}

		C->SetWorldTransform(FTransform(Dir.Rotation().Quaternion(), Base, FVector((Dist + 260.f) / 100.f, S.Width / 100.f, 1.f)));
		C->SetHiddenInGame(false);
		M->SetVectorParameterValue(TEXT("FlowDir"), SurgeVec(Dir));
		M->SetVectorParameterValue(TEXT("PerpDir"), SurgeVec(Perp));
		M->SetVectorParameterValue(TEXT("StartPos"), SurgeVec(Base));
		M->SetVectorParameterValue(TEXT("FrontPos"), SurgeVec(Front));
		M->SetScalarParameterValue(TEXT("CrestH"), Crest);
		M->SetScalarParameterValue(TEXT("Opacity"), Fade);
		M->SetScalarParameterValue(TEXT("Churn"), U < 1.f ? 1.f : FMath::Lerp(1.f, 0.35f, FMath::Clamp(SinceEnd / 1.2f, 0.f, 1.f)));
		M->SetScalarParameterValue(TEXT("Speed"), U < 1.f ? 1700.f : 1100.f);

		if (U < 1.f && Dist >= Entry)
		{
			SprayAcc[I] += Dt * SprayRate;
			const float N = FMath::FloorToFloat(SprayAcc[I]);
			SprayAcc[I] -= N;
			EmitSpray(Front, Dir, Perp, S.SprayHalfWidth, Crest, N, S.Start.Z);
			MistAcc[I] += Dt * 9.f;
			while (MistAcc[I] >= 1.f)
			{
				MistAcc[I] -= 1.f;
				const FVector P = Front + Perp * FMath::FRandRange(-S.SprayHalfWidth, S.SprayHalfWidth) + FVector(0, 0, Crest * 0.8f);
				ADoborokuPuff::Spawn(GetWorld(), P, FMath::FRandRange(500.f, 900.f) * MistSizeScale, MistColor, 1.1f, 160.f, MistPeak);
			}
		}
		else if (!StreamArrived[I])
		{
			StreamArrived[I] = true;
			Burst(S.End + FVector(0, 0, Level), Dir, S.SprayHalfWidth * 0.8f, 70, S.End.Z);
		}
	}

	for (int32 K = 0; K < FallComps.Num(); ++K)
	{
		const int32 FI = FallOwner[K] / 2;
		const FDoborokuSurgeFall& F = Falls[FI];
		UStaticMeshComponent* C = FallComps[K];
		UMaterialInstanceDynamic* M = FallMIDs[K];
		if (!C || !M) continue;
		if (T < F.StartDelay) { C->SetHiddenInGame(true); continue; }
		const float Open = SurgeSmooth((T - F.StartDelay) / 0.35f);
		// the falls stop a little before the floor drains
		const float Stop = SurgeSmooth((T - (D + HoldTime * 0.5f)) / 1.2f);
		const float A = Open * (1.f - Stop);
		const FVector Across = (FallOwner[K] % 2) ? FVector::CrossProduct(FVector::UpVector, F.Across).GetSafeNormal() : F.Across.GetSafeNormal();
		const float W = F.Width * FMath::Lerp(0.3f, 1.f, A) * (0.95f + 0.05f * FMath::Sin(T * 11.f + K));
		const FVector Top = F.Top;
		const FVector Bot = F.Bottom + FVector(0, 0, Level - 40.f);
		const float H = FMath::Max(10.f, Top.Z - Bot.Z);
		C->SetWorldTransform(FTransform(FRotationMatrix::MakeFromXY(-FVector::UpVector, Across).ToQuat(), Top, FVector(H / 100.f, W / 100.f, 1.f)));
		C->SetHiddenInGame(A <= 0.01f);
		M->SetVectorParameterValue(TEXT("FlowDir"), FLinearColor(0, 0, -1, 1));
		M->SetVectorParameterValue(TEXT("PerpDir"), SurgeVec(Across));
		M->SetVectorParameterValue(TEXT("StartPos"), SurgeVec(Top - FVector(0, 0, 60)));
		M->SetVectorParameterValue(TEXT("FrontPos"), SurgeVec(Bot));
		M->SetScalarParameterValue(TEXT("Opacity"), 0.9f * A);
		M->SetScalarParameterValue(TEXT("Churn"), 0.9f);
		if (FallOwner[K] % 2 == 0 && A > 0.05f && !FallSplashed[FI] && !bSplashStopped)
		{
			// the same splash as the dam waterfalls: a line across the foot of the fall (a cross for a manhole column)
			FallSplashed[FI] = true;
			const FVector Foot = F.Bottom + FVector(0, 0, WaterLevel + 20.f);
			const FVector Ax = F.Across.GetSafeNormal() * F.Width * 0.5f;
			SpawnSplash({ Foot - Ax, Foot, Foot + Ax }, 4.f, FallSplashScale);
			if (F.bCross)
			{
				const FVector Ay = FVector::CrossProduct(FVector::UpVector, F.Across).GetSafeNormal() * F.Width * 0.5f;
				SpawnSplash({ Foot - Ay, Foot, Foot + Ay }, 4.f, FallSplashScale);
			}
		}
		if (FallOwner[K] % 2 == 0 && A > 0.05f)
		{
			FallAcc[FI] += Dt * 45.f * A * (F.Width / 1000.f);
			while (FallAcc[FI] >= 1.f)
			{
				FallAcc[FI] -= 1.f;
				const FVector P = Bot + Across * FMath::FRandRange(-W * 0.5f, W * 0.5f);
				const FVector Out = FVector(FMath::FRandRange(-1.f, 1.f), FMath::FRandRange(-1.f, 1.f), 0.f).GetSafeNormal();
				AddDrop(P, Out * FMath::FRandRange(250.f, 650.f) + FVector(0, 0, FMath::FRandRange(350.f, 850.f)), F.Bottom.Z);
			}
			if (FMath::FRand() < Dt * 5.f * A)
				ADoborokuPuff::Spawn(GetWorld(), Bot + Across * FMath::FRandRange(-W * 0.4f, W * 0.4f) + FVector(0, 0, 80),
					FMath::FRandRange(450.f, 800.f) * MistSizeScale, MistColor, 1.0f, 200.f, MistPeak);
		}
	}
}

void ADoborokuSewerSurge::EmitSpray(const FVector& At, const FVector& Dir, const FVector& Perp, float HalfWidth, float Crest, float Count, float FloorZ)
{
	for (int32 I = 0; I < (int32)Count; ++I)
	{
		const float Side = FMath::FRandRange(-1.f, 1.f);
		const FVector P = At - Dir * FMath::FRandRange(0.f, 250.f) + Perp * Side * HalfWidth + FVector(0, 0, FMath::FRandRange(0.4f, 0.95f) * Crest);
		// near the walls the water climbs and throws spray inward
		const float Wall = FMath::Pow(FMath::Abs(Side), 3.f);
		const FVector V = Dir * FMath::FRandRange(250.f, 900.f) + Perp * (FMath::FRandRange(-250.f, 250.f) - Side * Wall * 500.f)
			+ FVector(0, 0, FMath::FRandRange(300.f, 850.f) + Wall * 500.f);
		AddDrop(P, V, FloorZ);
	}
}

void ADoborokuSewerSurge::Burst(const FVector& At, const FVector& Dir, float Radius, int32 Count, float FloorZ)
{
	for (int32 I = 0; I < Count; ++I)
	{
		const FVector Out = FVector(FMath::FRandRange(-1.f, 1.f), FMath::FRandRange(-1.f, 1.f), 0.f).GetSafeNormal();
		const FVector P = At + Out * FMath::FRandRange(0.f, Radius) + FVector(0, 0, FMath::FRandRange(20.f, 150.f));
		AddDrop(P, Out * FMath::FRandRange(200.f, 700.f) - Dir * FMath::FRandRange(0.f, 350.f) + FVector(0, 0, FMath::FRandRange(600.f, 1300.f)), FloorZ);
	}
	for (int32 I = 0; I < 5; ++I)
	{
		const FVector Off = FVector(FMath::FRandRange(-1.f, 1.f), FMath::FRandRange(-1.f, 1.f), 0.f) * Radius * 0.7f;
		ADoborokuPuff::Spawn(GetWorld(), At + Off, 1000.f * MistSizeScale * FMath::FRandRange(0.75f, 1.25f), MistColor, 1.4f, 220.f, MistPeak);
	}
}

void ADoborokuSewerSurge::AddDrop(const FVector& P, const FVector& V, float FloorZ)
{
	if (MaxDrops <= 0) return;
	FDrop D;
	D.P = P; D.V = V; D.FloorZ = FloorZ;
	D.Size = FMath::FRandRange(0.5f, 1.3f);
	if (DropList.Num() >= MaxDrops) DropList.RemoveAt(0, 1, EAllowShrinking::No);
	DropList.Add(D);
}

void ADoborokuSewerSurge::UpdateDrops(float Dt)
{
	if (!Drops) return;
	for (int32 I = DropList.Num() - 1; I >= 0; --I)
	{
		FDrop& D = DropList[I];
		D.Age += Dt;
		D.V.Z -= 1800.f * Dt;
		D.V *= FMath::Max(0.f, 1.f - 0.4f * Dt);
		D.P += D.V * Dt;
		if (D.Age > 1.8f || (D.V.Z < 0.f && D.P.Z < D.FloorZ + 30.f)) DropList.RemoveAtSwap(I, 1, EAllowShrinking::No);
	}
	if (!DropList.Num() && !bDropsDirty) return;
	bDropsDirty = DropList.Num() > 0;
	TArray<FTransform> X;
	X.Reserve(MaxDrops);
	const float Base = DropSize / 100.f;
	for (const FDrop& D : DropList)
	{
		const float Sp = D.V.Size();
		const float Stretch = FMath::Clamp(Sp / 500.f, 1.f, 3.2f);
		const float Grow = FMath::Min(1.f, D.Age * 10.f);
		const FQuat Q = FRotationMatrix::MakeFromZ(Sp > 1.f ? D.V / Sp : FVector::UpVector).ToQuat();
		const float Sz = Base * D.Size * Grow;
		X.Add(FTransform(Q, D.P, FVector(Sz, Sz, Sz * Stretch)));
	}
	while (X.Num() < MaxDrops) X.Add(FTransform(FQuat::Identity, FVector(6300.f, 0.f, -5000.f), FVector::ZeroVector));
	Drops->BatchUpdateInstancesTransforms(0, X, true, true);
}
