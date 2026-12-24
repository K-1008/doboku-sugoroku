#include "DoborokuSewerSlime.h"

#include "DoborokuReflection.h"
#include "DoborokuMinigameSettings.h"
#include "DoborokuKeyGuide.h"
#include "Camera/CameraComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Components/TextRenderComponent.h"
#include "Engine/GameInstance.h"
#include "Engine/GameViewportClient.h"
#include "Engine/LocalPlayer.h"
#include "Engine/StaticMesh.h"
#include "Engine/StaticMeshActor.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/GameStateBase.h"
#include "GameFramework/PlayerController.h"
#include "Kismet/GameplayStatics.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "SceneView.h"
#include "DoborokuAudioDirector.h"
#include "UObject/ConstructorHelpers.h"

namespace
{
	// cooked by Config/DefaultGame.ini (DirectoriesToAlwaysCook .../PipeCleaner/Wave)
	const TCHAR* const SlimeMat = TEXT("/Game/MiniGames/PipeCleaner/Wave/M_SludgeMonster.M_SludgeMonster");
	const FLinearColor SludgeCol(0.030f, 0.012f, 0.050f);

	int32 IntAt(const UObject* O, FName N, int32 I)
	{
		const FArrayProperty* AP = O ? FindFProperty<FArrayProperty>(O->GetClass(), N) : nullptr;
		const FIntProperty* IP = AP ? CastField<FIntProperty>(AP->Inner) : nullptr;
		if (!IP) return 0;
		FScriptArrayHelper H(AP, AP->ContainerPtrToValuePtr<void>(O));
		return H.IsValidIndex(I) ? IP->GetPropertyValue(H.GetRawPtr(I)) : 0;
	}
	void SetNumber(UObject* O, FName N, double V)
	{
		if (const FNumericProperty* P = FindFProperty<FNumericProperty>(O->GetClass(), N)) if (P->IsFloatingPoint()) P->SetFloatingPointPropertyValue(P->ContainerPtrToValuePtr<void>(O), V);
	}
}

// ------------------------------------------------------------------------------------------------------------ monster

ADoborokuSewerSlime::ADoborokuSewerSlime()
{
	PrimaryActorTick.bCanEverTick = false;   // stepped by the subsystem
	Root = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
	SetRootComponent(Root);
	Pivot = CreateDefaultSubobject<USceneComponent>(TEXT("Pivot"));
	Pivot->SetupAttachment(Root);
	// one round blob of slime with drips round the foot, big eyes and a mouth
	Sludge.Add(Part(TEXT("Foot"), FVector(0, 0, 30), FVector(2.75f, 2.65f, 0.85f)));
	Sludge.Add(Part(TEXT("Body"), FVector(0, 0, 92), FVector(2.15f, 2.2f, 2.1f)));
	Sludge.Add(Part(TEXT("Drip0"), FVector(70, 105, 18), FVector(0.95f, 0.8f, 0.42f)));
	Sludge.Add(Part(TEXT("Drip1"), FVector(-60, -115, 16), FVector(1.0f, 0.85f, 0.38f)));
	Sludge.Add(Part(TEXT("Drip2"), FVector(-110, 60, 14), FVector(0.8f, 0.9f, 0.34f)));
	Sludge.Add(Part(TEXT("Drip3"), FVector(30, -120, 26), FVector(0.55f, 0.5f, 0.55f)));
	Sludge.Add(Part(TEXT("Hump"), FVector(-52, 10, 96), FVector(1.7f, 1.75f, 1.55f)));
	Whites.Add(Part(TEXT("EyeL"), FVector(84, -40, 128), FVector(0.42f, 0.56f, 0.62f)));
	Whites.Add(Part(TEXT("EyeR"), FVector(84, 40, 128), FVector(0.42f, 0.56f, 0.62f)));
	Darks.Add(Part(TEXT("PupilL"), FVector(104, -34, 127), FVector(0.14f, 0.22f, 0.26f)));
	Darks.Add(Part(TEXT("PupilR"), FVector(104, 34, 127), FVector(0.14f, 0.22f, 0.26f)));
	Darks.Add(Part(TEXT("Mouth"), FVector(106, 0, 74), FVector(0.16f, 0.72f, 0.24f)));
	static const TCHAR* const DropNames[] = { TEXT("Drop0"), TEXT("Drop1"), TEXT("Drop2"), TEXT("Drop3"), TEXT("Drop4"), TEXT("Drop5"), TEXT("Drop6"), TEXT("Drop7"), TEXT("Drop8"), TEXT("Drop9") };
	for (const TCHAR* N : DropNames)
	{
		UStaticMeshComponent* D = Part(N, FVector::ZeroVector, FVector(0.3f));
		D->SetUsingAbsoluteLocation(true); D->SetUsingAbsoluteScale(true);
		D->SetVisibility(false);
		Drops.Add(D);
	}
}

UStaticMeshComponent* ADoborokuSewerSlime::Part(const TCHAR* Name, const FVector& At, const FVector& Scale)
{
	static ConstructorHelpers::FObjectFinder<UStaticMesh> Sphere(TEXT("/Engine/BasicShapes/Sphere.Sphere"));
	UStaticMeshComponent* C = CreateDefaultSubobject<UStaticMeshComponent>(Name);
	C->SetupAttachment(Pivot);
	C->SetStaticMesh(Sphere.Object);
	C->SetRelativeLocation(At);
	C->SetRelativeScale3D(Scale);
	C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	C->SetCanEverAffectNavigation(false);
	C->SetCastShadow(false);
	return C;
}

void ADoborokuSewerSlime::BeginPlay()
{
	Super::BeginPlay();
	UMaterialInterface* M = LoadObject<UMaterialInterface>(nullptr, SlimeMat);
	auto Paint = [this, M](const TArray<TObjectPtr<UStaticMeshComponent>>& Parts, const FLinearColor& C, float Rough, float Wobble)
	{
		for (UStaticMeshComponent* P : Parts)
			if (UMaterialInstanceDynamic* D = M && P ? P->CreateDynamicMaterialInstance(0, M) : nullptr)
			{
				D->SetVectorParameterValue(TEXT("Color"), C);
				D->SetScalarParameterValue(TEXT("Roughness"), Rough);
				D->SetScalarParameterValue(TEXT("Wobble"), Wobble);
			}
	};
	Paint(Sludge, SludgeCol, 0.10f, 11.f);
	Paint(Drops, SludgeCol, 0.10f, 0.f);
	Paint(Whites, FLinearColor(0.92f, 0.94f, 0.88f), 0.25f, 0.f);
	Paint(Darks, FLinearColor(0.012f, 0.01f, 0.015f), 0.3f, 0.f);
	SetActorHiddenInGame(true);
}

FVector ADoborokuSewerSlime::SpotAt(float T) const
{
	// a slow figure of eight, about 330 cm/s: a robot (600) can always get away, one that is cleaning has to watch out
	return Centre + FVector(Half.X * FMath::Sin(T * 0.19f + Seed), Half.Y * FMath::Sin(T * 0.43f + Seed * 2.3f), 0.f);
}

void ADoborokuSewerSlime::Rise()
{
	if (bWantUp) return;
	bWantUp = true;
	SetActorHiddenInGame(false);
	SetActorLocation(SpotAt(Clock));
	Splash(GetActorLocation() + FVector(0, 0, 30), 0.8f);
}

void ADoborokuSewerSlime::Sink() { bWantUp = false; }

void ADoborokuSewerSlime::Splash(const FVector& At, float Power)
{
	DropAge = 0.f;
	DropVel.SetNum(Drops.Num());
	for (int32 I = 0; I < Drops.Num(); ++I)
	{
		const float A = (I + FMath::FRandRange(-0.3f, 0.3f)) * 2.f * PI / Drops.Num(), V = FMath::FRandRange(220.f, 420.f) * Power;
		DropVel[I] = FVector(FMath::Cos(A) * V, FMath::Sin(A) * V, FMath::FRandRange(420.f, 720.f) * Power);
		Drops[I]->SetWorldLocation(At);
		Drops[I]->SetWorldScale3D(FVector(FMath::FRandRange(0.2f, 0.42f)));
		Drops[I]->SetVisibility(true);
	}
}

void ADoborokuSewerSlime::Step(float Dt)
{
	if (DropAge < 1.2f)
	{
		DropAge += Dt;
		for (int32 I = 0; I < DropVel.Num(); ++I)
		{
			DropVel[I].Z -= 1500.f * Dt;
			const FVector P = Drops[I]->GetComponentLocation() + DropVel[I] * Dt;
			if (P.Z < Centre.Z || DropAge >= 1.2f) Drops[I]->SetVisibility(false);
			else Drops[I]->SetWorldLocation(P);
		}
	}
	Flat = FMath::FInterpTo(Flat, bWashed ? 1.f : 0.f, Dt, bWashed ? 7.f : 3.f);
	const float Old = Level;
	Level = FMath::Clamp(Level + (bWantUp ? Dt / 0.9f : -Dt / 0.45f), 0.f, 1.f);
	if (Level <= 0.f) { if (Old > 0.f) SetActorHiddenInGame(true); if (!bWantUp) return; }
	Laugh = FMath::Max(0.f, Laugh - Dt);
	// it stands still while it comes up and while it laughs
	if (Level >= 1.f && Laugh <= 0.f && Flat < 0.15f) Clock += Dt;
	const FVector P = SpotAt(Clock), Ahead = SpotAt(Clock + 0.15f);
	SetActorLocation(P);
	const float Yaw = FMath::FixedTurn(GetActorRotation().Yaw, (Ahead - P).Rotation().Yaw, 220.f * Dt);
	SetActorRotation(FRotator(0.f, Yaw, 0.f));
	const float T = GetWorld()->GetTimeSeconds() + Seed;
	const float Hop = FMath::Sin(T * (Laugh > 0.f ? 22.f : 6.5f)) * (Laugh > 0.f ? 0.10f : 0.07f);
	const float Up = FMath::InterpEaseOut(0.02f, 1.f, Level, 2.5f);
	const float Wide = (1.f - Hop * 0.6f) * (1.f + 0.32f * Flat);
	Pivot->SetRelativeScale3D(FVector(Wide, Wide, (1.f + Hop) * Up * (1.f - 0.62f * Flat)));
	Pivot->SetRelativeRotation(FRotator(0.f, Flat * 14.f * FMath::Sin(T * 5.f), 0.f));   // dizzy in the water
}

// ---------------------------------------------------------------------------------------------------------- subsystem

bool UDoborokuMinigameExtras::ShouldCreateSubsystem(UObject* Outer) const
{
	const UWorld* W = Cast<UWorld>(Outer);
	return Super::ShouldCreateSubsystem(Outer) && W && W->IsGameWorld();
}

void UDoborokuMinigameExtras::OnWorldBeginPlay(UWorld& InWorld)
{
	Super::OnWorldBeginPlay(InWorld);
	const FString Map = UGameplayStatics::GetCurrentLevelName(&InWorld, true);
	bSewer = Map == TEXT("Lvl_PipeCleaner_Next");
	bRace = Map == TEXT("Lvl_RaceSwap");
	// before the first BeginPlay: the Blueprints then start with the values of the project settings
	if (bSewer) DoborokuMinigameSetup::Sewer(InWorld);
	if (bRace) DoborokuMinigameSetup::Race(InWorld);
	if (Map == TEXT("Lvl_BridgeInspection_Next")) DoborokuMinigameSetup::Bridge(InWorld);
}

void UDoborokuMinigameExtras::Tick(float Dt)
{
	Super::Tick(Dt);
	if (bSewer) TickSewer(Dt);
	else if (bRace)
	{
		if (!bRaceDone) TickRace();
		TickWrongWay(Dt);
	}
}

void UDoborokuMinigameExtras::TickRace()
{
	// CPU strength of the board game (0 やさしい / 1 ふつう / 2 つよい): how fast it changes to the right machine and how
	// often it runs into an obstacle on purpose. やさしい keeps the values every CPU had until now.
	const AGameStateBase* GS = GetWorld()->GetGameState();
	if (!GS || DoborokuRefl::GetBool(GS, TEXT("IntroActive"), true)) return;
	const UGameInstance* GI = GetWorld()->GetGameInstance();
	const int32 L = DoborokuRefl::GetBool(GI, TEXT("bHasSavedGame")) ? FMath::Clamp(DoborokuRefl::GetInt(GI, TEXT("SavedCPUStrengthLevel"), 1), 0, 2) : 1;
	static const double Min[3] = { 0.6, 0.4, 0.2 }, Max[3] = { 1.2, 0.85, 0.45 }, Miss[3] = { 0.12, 0.07, 0.02 };
	int32 N = 0;
	for (TActorIterator<APawn> It(GetWorld()); It; ++It)
	{
		if (!It->GetClass()->GetName().StartsWith(TEXT("BP_RaceMachine"))) continue;
		SetNumber(*It, TEXT("CpuDelayMin"), Min[L]);
		SetNumber(*It, TEXT("CpuDelayMax"), Max[L]);
		SetNumber(*It, TEXT("CpuMiss"), Miss[L]);
		SetNumber(*It, TEXT("MismatchMul"), GetDefault<UDoborokuRaceSettings>()->WrongMachineSpeed);
		for (const TCHAR* Road : { TEXT("SpeedMul_Asphalt"), TEXT("SpeedMul_Mud"), TEXT("SpeedMul_Snow"), TEXT("SpeedMul_Gravel") })   // of the machine it starts with
			if (DoborokuRefl::GetNumber(*It, Road, 1.0) < 0.99) SetNumber(*It, Road, GetDefault<UDoborokuRaceSettings>()->WrongMachineSpeed);
		++N;
	}
	if (N == 0) return;
	bRaceDone = true;
	UE_LOG(LogTemp, Log, TEXT("Race: CPU strength %d for %d machines"), L, N);
}

void UDoborokuMinigameExtras::TickWrongWay(float Dt)
{
	const AGameStateBase* GS = GetWorld()->GetGameState();
	const bool bPlay = GS && !DoborokuRefl::GetBool(GS, TEXT("IntroActive"), true) && !DoborokuRefl::GetBool(GS, TEXT("ResultActive"));
	const double Clock = GS ? DoborokuRefl::GetNumber(GS, TEXT("RaceTimeRemaining")) : 0.0;
	HurryTime = bPlay && LastClock - Clock > 3.0 + Dt && Clock > 1.0 ? 4.f : FMath::Max(0.f, HurryTime - Dt);
	LastClock = bPlay ? Clock : -1.0;
	const AActor* Goal = nullptr;
	if (HurryTime > 0.f)
		for (TActorIterator<AActor> A(GetWorld()); A && !Goal; ++A) if (A->GetClass()->GetName().StartsWith(TEXT("BP_GoalTrigger"))) Goal = *A;
	for (FConstPlayerControllerIterator It = GetWorld()->GetPlayerControllerIterator(); It; ++It)
	{
		APlayerController* PC = It->Get();
		const ULocalPlayer* LP = PC ? PC->GetLocalPlayer() : nullptr;
		const APawn* Car = PC ? PC->GetPawn() : nullptr;
		if (!LP || !Car) continue;
		FWrongWay& W = WrongWay.FindOrAdd(PC);
		// the course runs along +X; the sign comes after 1 s beyond 110 degrees and goes when the car looks forward again
		const float Yaw = FRotator::NormalizeAxis(Car->GetActorRotation().Yaw);
		const bool bBack = bPlay && FMath::Abs(Yaw) > (FMath::Abs(W.Shown) == 1 ? 75.f : 110.f);
		W.Time = bBack ? W.Time + Dt : 0.f;
		const bool bHurry = Goal && Car->GetActorLocation().X < Goal->GetActorLocation().X;
		const int32 Want = W.Time < 1.f ? (bHurry ? 2 : 0) : FMath::Abs(W.Shown) == 1 ? W.Shown : Yaw > 0.f ? -1 : 1;   // the shorter way round, kept until it is done
		if (Want == W.Shown) continue;
		W.Shown = Want;
		if (W.Sign.IsValid()) W.Sign->RemoveFromParent();
		W.Sign = nullptr;
		if (Want == 0) continue;
		UDoborokuKeyGuideWidget* Sign = CreateWidget<UDoborokuKeyGuideWidget>(PC, UDoborokuKeyGuideWidget::StaticClass());
		if (!Sign) continue;
		Sign->AddToPlayerScreen(790);
		Sign->SetVisibility(ESlateVisibility::HitTestInvisible);
		Sign->ShowNotice(Want == 2 ? TEXT("もうすぐ おわり！　いそいで！") : Want < 0 ? TEXT("←　ぎゃくむきだよ！　もどろう") : TEXT("ぎゃくむきだよ！　もどろう　→"), LP->Size.Y < 0.75 || LP->Size.X < 0.75);
		W.Sign = Sign;
		UE_LOG(LogTemp, Log, TEXT("Race: %s %s (yaw %.0f)"), *Car->GetName(), Want == 2 ? TEXT("is told to hurry") : TEXT("drives the wrong way"), Yaw);
	}
}

void UDoborokuMinigameExtras::ClearView()
{
	if (!bFittingsFound)
	{
		bFittingsFound = true;
		static const TCHAR* Names[] = { TEXT("SM_SewerLamp"), TEXT("SM_SewerPipes"), TEXT("SM_SewerValve"), TEXT("SM_SewerCabinet"), TEXT("SM_SewerSteps"), TEXT("SM_SewerRail") };
		for (TActorIterator<AStaticMeshActor> It(GetWorld()); It; ++It)
		{
			UStaticMeshComponent* C = It->GetStaticMeshComponent();
			const UStaticMesh* M = C ? C->GetStaticMesh() : nullptr;
			if (!M) continue;
			const FString N = M->GetName();
			for (const TCHAR* K : Names) if (N.StartsWith(K)) { Fittings.Add(C); break; }
		}
		UE_LOG(LogTemp, Log, TEXT("Sewer: %d wall fittings give way to the cameras"), Fittings.Num());
	}
	for (FConstPlayerControllerIterator It = GetWorld()->GetPlayerControllerIterator(); It; ++It)
	{
		APlayerController* PC = It->Get();
		if (!PC || !PC->IsLocalController()) continue;
		FVector At; FRotator Rot;
		PC->GetPlayerViewPoint(At, Rot);
		for (const TWeakObjectPtr<UStaticMeshComponent>& W : Fittings)
		{
			UStaticMeshComponent* C = W.Get();
			if (!C || !C->GetStaticMesh()) continue;
			const bool bHidden = PC->HiddenPrimitiveComponents.Contains(C);
			bool bNear = false;
			if (C->Bounds.ComputeSquaredDistanceFromBoxToPoint(At) < FMath::Square(ShowDistance))
			{
				// from the camera to the fitting's own (turned and scaled) box, in world units
				const FTransform& T = C->GetComponentTransform();
				const FVector Inside = C->GetStaticMesh()->GetBoundingBox().GetClosestPointTo(T.InverseTransformPosition(At));
				bNear = FVector::Dist(T.TransformPosition(Inside), At) < (bHidden ? ShowDistance : HideDistance);
			}
			if (bNear && !bHidden) PC->HiddenPrimitiveComponents.Add(C);
			else if (!bNear && bHidden) PC->HiddenPrimitiveComponents.Remove(C);
		}
	}
}

void UDoborokuMinigameExtras::KeepRobotInPicture(float Dt)
{
	for (FConstPlayerControllerIterator It = GetWorld()->GetPlayerControllerIterator(); It; ++It)
	{
		const APlayerController* PC = It->Get();
		ULocalPlayer* LP = PC ? PC->GetLocalPlayer() : nullptr;
		const APawn* Robot = PC ? PC->GetPawn() : nullptr;
		UCameraComponent* Cam = Robot ? Robot->FindComponentByClass<UCameraComponent>() : nullptr;
		FSceneViewProjectionData View;
		if (!Cam || PC->GetViewTarget() != Robot || !LP || !LP->ViewportClient || !LP->GetProjectionData(LP->ViewportClient->Viewport, View)) continue;
		FTilt* T = Tilts.Find(Cam);
		if (!T) { T = &Tilts.Add(Cam); T->Rest = Cam->GetRelativeRotation(); }
		// how far below the middle of the picture the robot is, and how far it may be (its usual place is about 0.70)
		const FVector L = Cam->GetComponentTransform().InverseTransformPositionNoScale(Robot->GetActorLocation());
		const float Below = FMath::RadiansToDegrees(FMath::Atan2(-L.Z, FMath::Max(L.X, 1.0)));
		const float Allowed = FMath::RadiansToDegrees(FMath::Atan(0.76 / FMath::Max(View.ProjectionMatrix.M[1][1], 0.01)));
		const float Want = FMath::Clamp(T->Extra + Below - Allowed, 0.f, 45.f);
		T->Extra = FMath::FInterpTo(T->Extra, Want, Dt, 6.f);
		Cam->SetRelativeRotation(T->Rest + FRotator(-T->Extra, 0.f, 0.f));
	}
}

void UDoborokuMinigameExtras::TickSewer(float Dt)
{
	ClearView();
	KeepRobotInPicture(Dt);
	if (!bPictureDone) bPictureDone = DoborokuMinigameSetup::FixSewerPicture(*GetWorld());
	UObject* GS = GetWorld()->GetGameState();
	if (!GS) return;
	const UDoborokuSewerSettings& Set = *GetDefault<UDoborokuSewerSettings>();
	const float ComeAfter = Set.SlimesAfter;
	const bool bPlay = DoborokuRefl::GetBool(GS, TEXT("bGameActive"));
	const bool bFlow = DoborokuRefl::GetBool(GS, TEXT("bFlowing"));
	bPictureDone |= bPlay;
	if (Victims.Num() == 0)
	{
		if (!bPlay) return;
		for (UObject* O : DoborokuRefl::GetObjArray(GS, TEXT("RobotPawns")))
			if (AActor* A = Cast<AActor>(O))
			{
				FVictim V;
				V.Robot = A;
				for (UActorComponent* C : A->GetComponents()) if (C && C->GetName() == TEXT("RobotMesh")) V.Mesh = Cast<USceneComponent>(C);
				if (V.Mesh.IsValid()) V.MeshRest = V.Mesh->GetRelativeRotation();
				FloorZ = A->GetActorLocation().Z - 70.f;   // half height of the robot's box
				Victims.Add(V);
			}
		if (Victims.Num() == 0) return;
	}
	if (Slimes.Num() == 0)
	{
		// main pipe X 700..12500, Y +-950: one monster per part of it (three: 2700, 6600, 10500, each 1650 to both sides)
		const float Way = 11700.f / FMath::Max(Set.Slimes, 1);
		FActorSpawnParameters SP;
		SP.ObjectFlags |= RF_Transient;
		SP.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
		for (int32 I = 0; I < Set.Slimes; ++I)
		{
			const FVector C(750.f + Way * (I + 0.5f), 0.f, FloorZ);
			ADoborokuSewerSlime* S = GetWorld()->SpawnActor<ADoborokuSewerSlime>(ADoborokuSewerSlime::StaticClass(), C, FRotator::ZeroRotator, SP);
			if (!S) return;
			S->Setup(C, FVector2D(FMath::Clamp(Way * 0.5f - 300.f, 600.f, 1650.f), 640.f), FMath::FRandRange(0.f, 6.28f));
			Slimes.Add(S);
		}
	}
	if (bPlay) PlayTime += Dt;
	const bool bWant = bPlay && PlayTime >= ComeAfter;
	WashLeft = bFlow ? WashedAfter : FMath::Max(0.f, WashLeft - Dt);
	for (ADoborokuSewerSlime* S : Slimes)
	{
		if (!S) continue;
		S->SetWashed(WashLeft > 0.f);
		if (!bWant) S->Sink();
		else if (S->IsDown() && !bFlow)
		{
			bool bNear = false;   // never under somebody
			for (const FVictim& V : Victims) if (V.Robot.IsValid() && FVector::Dist2D(V.Robot->GetActorLocation(), S->SpotAt(0.f)) < 700.f && S->GetActorLocation().Equals(S->SpotAt(0.f), 1.f)) bNear = true;
			for (const FVictim& V : Victims) if (V.Robot.IsValid() && FVector::Dist2D(V.Robot->GetActorLocation(), S->GetActorLocation()) < 600.f && PlayTime > ComeAfter + 0.2f) bNear = true;
			if (!bNear || PlayTime > ComeAfter + 4.f) S->Rise();
		}
		S->Step(Dt);
	}
	for (FVictim& V : Victims)
	{
		AActor* R = V.Robot.Get();
		if (!R) continue;
		V.Safe = FMath::Max(0.f, V.Safe - Dt);
		if (V.Stun > 0.f)
		{
			V.Stun -= Dt;
			if (V.Mesh.IsValid()) V.Mesh->SetRelativeRotation(V.MeshRest + FRotator(FMath::Sin(V.Stun * 31.f) * 5.f, FMath::Sin(V.Stun * 24.f) * 16.f, FMath::Cos(V.Stun * 27.f) * 6.f));
			if (V.Stun <= 0.f || !bPlay) Free(V);
		}
		else if (V.Safe <= 0.f && bWant)
			for (ADoborokuSewerSlime* S : Slimes)
			{
				if (!S || !S->IsUp()) continue;
				// the robot is a box 300 x 180: distance from the monster's centre to it
				const FVector L = R->GetActorTransform().InverseTransformPositionNoScale(S->GetActorLocation());
				const FVector2D Gap(FMath::Max(0.0, FMath::Abs(L.X) - 135.0), FMath::Max(0.0, FMath::Abs(L.Y) - 80.0));
				if (Gap.SizeSquared() < FMath::Square(ADoborokuSewerSlime::Radius * 0.85f)) { Hit(V, *S, GS); break; }
			}
		if (UTextRenderComponent* T = V.Text.Get(); T && V.TextAge < 1.6f)
		{
			V.TextAge += Dt;
			T->SetWorldLocation(R->GetActorLocation() + FVector(0.f, 0.f, 210.f + 90.f * FMath::Min(V.TextAge, 1.f)));
			// towards the camera of this robot's own player (CPU robots: player 1)
			const APawn* Pawn = Cast<APawn>(R);
			const APlayerController* PC = Pawn ? Cast<APlayerController>(Pawn->GetController()) : nullptr;
			if (!PC) PC = GetWorld()->GetFirstPlayerController();
			FVector CL; FRotator CR;
			if (PC) { PC->GetPlayerViewPoint(CL, CR); T->SetWorldRotation((CL - T->GetComponentLocation()).Rotation()); }
			if (V.TextAge >= 1.6f) T->SetVisibility(false);
		}
	}
	if (!bPlay && PlayTime > 0.f && !bLogged && DoborokuRefl::GetBool(GS, TEXT("bResultsFinalized")))
	{
		bLogged = true;
		FString Line;
		for (const FVictim& V : Victims) Line += FString::Printf(TEXT(" %d"), V.Hits);
		UE_LOG(LogTemp, Log, TEXT("Sewer: sludge hits per robot:%s"), *Line);
	}
}

void UDoborokuMinigameExtras::Hit(FVictim& V, ADoborokuSewerSlime& S, UObject* GS)
{
	AActor* R = V.Robot.Get();
	++V.Hits;
	V.Stun = StunTime;
	V.Safe = StunTime + SafeTime;
	S.Gloat();
	// practically stops the robot's own time: driving, cleaning and the CPU's thinking all wait
	R->CustomTimeDilation = 0.001f;
	const int32 Seat = DoborokuRefl::GetInt(R, TEXT("PlayerIndex"));
	const int32 Lost = FMath::Clamp(IntAt(GS, TEXT("PlayerScores"), Seat), 0, LostPoints);   // never below zero
	if (Lost > 0)
	{
		const int32 Ints[] = { Seat, -Lost };
		DoborokuRefl::Call(GS, TEXT("AddScore"), Ints);
	}
	S.Splash((R->GetActorLocation() + S.GetActorLocation()) * 0.5f + FVector(0.f, 0.f, 90.f), 1.f);
	UDoborokuAudioDirector::PlayVariant(this, TEXT("Minigame/SE_Sludge_Hit"), 3, 0.43f);
	if (Lost > 0)
	{
		UTextRenderComponent* T = V.Text.Get();
		if (!T)
		{
			T = NewObject<UTextRenderComponent>(R);
			T->SetUsingAbsoluteRotation(true);
			T->SetUsingAbsoluteLocation(true);
			T->SetHorizontalAlignment(EHTA_Center);
			T->SetVerticalAlignment(EVRTA_TextCenter);
			T->SetWorldSize(170.f);
			T->SetTextRenderColor(FColor(255, 70, 50));
			T->SetCastShadow(false);
			T->SetupAttachment(R->GetRootComponent());
			T->RegisterComponent();
			V.Text = T;
		}
		T->SetText(FText::FromString(FString::Printf(TEXT("-%d"), Lost)));
		T->SetVisibility(true);
		V.TextAge = 0.f;
	}
	UE_LOG(LogTemp, Log, TEXT("Sewer: sludge hit robot %d (-%d)"), Seat, Lost);
}

void UDoborokuMinigameExtras::Free(FVictim& V)
{
	V.Stun = 0.f;
	if (AActor* R = V.Robot.Get()) R->CustomTimeDilation = 1.f;
	if (V.Mesh.IsValid()) V.Mesh->SetRelativeRotation(V.MeshRest);
}
