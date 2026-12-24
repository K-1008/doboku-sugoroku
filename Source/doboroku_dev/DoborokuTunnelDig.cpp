#include "DoborokuTunnelDig.h"

#include "Brushes/SlateRoundedBoxBrush.h"
#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "Animation/AnimSequence.h"
#include "Blueprint/WidgetTree.h"
#include "Components/DirectionalLightComponent.h"
#include "Components/Image.h"
#include "Components/PoseableMeshComponent.h"
#include "Components/RichTextBlock.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Components/TextBlock.h"
#include "DoborokuAutoPlay.h"
#include "DoborokuGameLibrary.h"
#include "DoborokuKeyGuide.h"
#include "DoborokuMinigameResultShow.h"
#include "DoborokuPauseMenu.h"
#include "DoborokuReflection.h"
#include "DoborokuTunnelSettings.h"
#include "DoborokuMinigameSettings.h"
#include "Engine/DirectionalLight.h"
#include "Engine/Font.h"
#include "Engine/GameInstance.h"
#include "Engine/GameViewportClient.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/StaticMesh.h"
#include "Engine/Texture2D.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Fonts/FontMeasure.h"
#include "Framework/Application/IInputProcessor.h"
#include "Framework/Application/SlateApplication.h"
#include "GameFramework/PlayerController.h"
#include "GameFramework/SpectatorPawn.h"
#include "Kismet/GameplayStatics.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Rendering/DrawElements.h"
#include "Sound/SoundBase.h"

namespace
{
	const FString TDDir = TEXT("/Game/Prototype/TunnelDig/");
	// as in the board game: 1P red, 2P blue, 3P yellow, 4P green (linear)
	const FLinearColor TDPaint[4] = { FLinearColor(0.70f, 0.035f, 0.03f), FLinearColor(0.03f, 0.17f, 0.72f), FLinearColor(0.85f, 0.46f, 0.02f), FLinearColor(0.04f, 0.42f, 0.07f) };
	const FLinearColor TDDust(0.42f, 0.27f, 0.15f);
	const FLinearColor TDNavy(0.012f, 0.035f, 0.13f);
	const UDoborokuTunnelSettings& Set() { return UDoborokuTunnelSettings::Get(); }      // everything that makes it easy or hard
	constexpr float PressWorth = 0.2f, BudgetMax = 0.4f, PlaceTime = 0.5f, ReturnDelay = 8.f;
	constexpr float BangAt = 0.45f;          // part of PlaceTime after which the arch hits the roof
	constexpr float MachineY = -92.f;
	constexpr float Tile = 1200.f, ArchGap = 330.f, FossilGap = 950.f;
	constexpr float ViewL0 = -75.f, StandX = 860.f, Beyond = 1065.f;      // left edge of the picture, where the machine stays, how much of the valley is seen
	const FLinearColor SteelCol(0.33f, 0.36f, 0.42f);
	float MachineX(const FTunnelLane& L) { return ADoborokuTunnelDig::FaceX(L.Metres) - ADoborokuTunnelDig::Reach; }
	enum { B_Hips, B_Head, B_LArm, B_LFore, B_LHand, B_RArm, B_RFore, B_RHand, B_LThigh, B_LShin, B_RThigh, B_RShin };
	const TCHAR* const BoneNames[12] = { TEXT("Hips"), TEXT("Head"), TEXT("LeftArm"), TEXT("LeftForeArm"), TEXT("LeftHand"), TEXT("RightArm"), TEXT("RightForeArm"), TEXT("RightHand"), TEXT("LeftUpLeg"), TEXT("LeftLeg"), TEXT("RightUpLeg"), TEXT("RightLeg") };
	const int32 BoneTo[12] = { -1, -1, B_LFore, B_LHand, -1, B_RFore, B_RHand, -1, B_LShin, -2, B_RShin, -2 };     // -2 = the foot, its first child
}

/** Every key press goes to the game first, with the controller it came from. */
class FTunnelKeys : public IInputProcessor
{
public:
	explicit FTunnelKeys(ADoborokuTunnelDig* G) : Game(G) {}
	virtual void Tick(const float, FSlateApplication&, TSharedRef<ICursor>) override {}
	virtual bool HandleKeyDownEvent(FSlateApplication&, const FKeyEvent& E) override
	{
		ADoborokuTunnelDig* G = Game.Get();
		if (!G || E.IsRepeat()) return false;
		return G->OnKey(E.GetKey().IsGamepadKey() ? FMath::Max(0, E.GetInputDeviceId().GetId()) : -1, E.GetUserIndex(), E.GetKey());
	}
	virtual const TCHAR* GetDebugName() const override { return TEXT("DoborokuTunnelKeys"); }
	TWeakObjectPtr<ADoborokuTunnelDig> Game;
};

ADoborokuTunnelGameMode::ADoborokuTunnelGameMode() { DefaultPawnClass = ASpectatorPawn::StaticClass(); GameStateClass = ADoborokuTunnelGameState::StaticClass(); }

void ADoborokuTunnelGameMode::BeginPlay()
{
	Super::BeginPlay();
	GetWorld()->SpawnActor<ADoborokuTunnelDig>();
}

void ADoborokuTunnelGameState::CloseIntro()
{
	for (TActorIterator<ADoborokuTunnelDig> It(GetWorld()); It; ++It) It->CloseIntro();
}

// --------------------------------------------------------------------------------------------------------------- scene

ADoborokuTunnelDig::ADoborokuTunnelDig()
{
	PrimaryActorTick.bCanEverTick = true;
	SetRootComponent(CreateDefaultSubobject<USceneComponent>(TEXT("Root")));
}

UStaticMeshComponent* ADoborokuTunnelDig::Mesh(const TCHAR* Name, const FVector& At, int32 Lane, USceneComponent* Parent)
{
	UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(this);
	C->SetupAttachment(Parent ? Parent : GetRootComponent());
	const FString N(Name);       // a name of the prototype, or the whole path of a mesh of the board map
	C->SetStaticMesh(LoadObject<UStaticMesh>(nullptr, N.StartsWith(TEXT("/")) ? *N : *(TDDir + TEXT("SM_TD_") + N + TEXT(".SM_TD_") + N)));
	C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	C->SetCanEverAffectNavigation(false);
	C->SetRelativeLocation(At);
	C->RegisterComponent();
	if (Lane >= 0)
		for (int32 S = 0; S < C->GetNumMaterials(); ++S)
			if (UMaterialInstanceDynamic* M = C->CreateDynamicMaterialInstance(S))
			{
				M->SetVectorParameterValue(TEXT("Tint"), TDPaint[Lane]);
				M->SetScalarParameterValue(TEXT("LaneZ"), LaneZ(Lane));
			}
	return C;
}

UStaticMeshComponent* ADoborokuTunnelDig::Card(const TCHAR* Material, const FVector& At, float W, float H, const FLinearColor& Color, USceneComponent* Parent)
{
	UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(this);
	C->SetupAttachment(Parent ? Parent : GetRootComponent());
	C->SetStaticMesh(LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Plane.Plane")));
	C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	C->SetCastShadow(false);
	C->SetRelativeLocationAndRotation(At, FRotator(0.f, 0.f, 90.f));
	C->SetRelativeScale3D(FVector(W / 100.f, H / 100.f, 1.f));
	C->RegisterComponent();
	if (UMaterialInstanceDynamic* M = C->CreateDynamicMaterialInstance(0, LoadObject<UMaterialInterface>(nullptr, *(TDDir + Material + TEXT(".") + Material)))) M->SetVectorParameterValue(TEXT("Color"), Color);
	return C;
}

void ADoborokuTunnelDig::BuildScene()
{
	UWorld* W = GetWorld();
	// two suns from the camera side: one with shadows, one that only fills
	// and one for the valley behind the mountain (lighting channel 1), where the lane above must not throw its shadow
	for (int32 K = 0; K < 3; ++K)
		if (ADirectionalLight* L = W->SpawnActor<ADirectionalLight>())
		{
			UDirectionalLightComponent* C = Cast<UDirectionalLightComponent>(L->GetLightComponent());
			C->SetMobility(EComponentMobility::Movable);
			L->SetActorRotation((K == 0 ? FVector(0.45f, -0.75f, -0.62f) : K == 1 ? FVector(-0.55f, -0.8f, 0.1f) : FVector(0.35f, -0.70f, -0.62f)).Rotation());
			C->SetIntensity(K == 0 ? 3.0f : K == 1 ? 1.35f : 4.2f);
			C->SetLightingChannels(K != 2, K != 0, false);
			C->SetLightColor(K != 1 ? FLinearColor(1.f, 0.95f, 0.86f) : FLinearColor(0.80f, 0.88f, 1.f));
			C->SetCastShadows(K == 0);
			C->SetForwardShadingPriority(2 - K);
		}
	for (int32 I = 0; I < 4; ++I)
	{
		FTunnelLane& L = Lanes[I];
		L.Root = NewObject<USceneComponent>(this);
		L.Root->SetupAttachment(GetRootComponent());
		L.Root->SetRelativeLocation(FVector(0.f, 0.f, LaneZ(I)));
		L.Root->RegisterComponent();
		for (UStaticMeshComponent*& T : L.Tiles) T = Mesh(TEXT("Section"), FVector::ZeroVector, I, L.Root);
		L.Fill = Mesh(TEXT("Unit"), FVector(0, -0.6f, FloorZ - 22.f), I, L.Root);
		L.Fill->SetRelativeScale3D(FVector(ExitX, 1.f, 262.f));
		L.Wall = Mesh(TEXT("Wall"), FVector::ZeroVector, I, L.Root);
		for (UStaticMeshComponent* C : { L.Tiles[0], L.Tiles[1], L.Tiles[2], L.Tiles[3], L.Fill, L.Wall })
			for (int32 S = 0; S < C->GetNumMaterials(); ++S)
				if (UMaterialInstanceDynamic* M = Cast<UMaterialInstanceDynamic>(C->GetMaterial(S)))
				{
					L.Soil.Add(M);
					if (S == 1) M->SetScalarParameterValue(TEXT("Dark"), 0.62f);
					if (C == L.Fill || C == L.Wall) M->SetScalarParameterValue(TEXT("TintAmt"), 1.f);
				}
		for (int32 K = 0; K < 12; ++K)
		{
			L.Arches[K] = Mesh(TEXT("Arch"), FVector::ZeroVector, I, L.Root);
			L.Arches[K]->SetVectorParameterValueOnMaterials(TEXT("Tint"), FVector(SteelCol));
			if (K % 2 == 0) Mesh(TEXT("Lamp"), FVector(58, -188, 120), -1, L.Arches[K]);
		}
		for (UStaticMeshComponent*& S : L.Steel) S = Mesh(TEXT("Arch"), FVector::ZeroVector, I, L.Root);
		for (int32 K = 0; K < 4; ++K) { L.Fossils[K] = Mesh(*FString::Printf(TEXT("Fossil%d"), (K + I) % 3), FVector::ZeroVector, -1, L.Root); L.Fossils[K]->SetCastShadow(false); }
		L.Body = Mesh(TEXT("Body"), FVector::ZeroVector, I, L.Root);
		L.Body->SetRelativeRotation(FRotator(0.f, 7.f, 0.f));
		L.Arm = Mesh(TEXT("Arm"), FVector(62, 0, 70), I, L.Body);
		L.Drum = Mesh(TEXT("Drum"), FVector(100, 0, -8), I, L.Arm);
		L.Light = Card(TEXT("M_TD_Glow"), FVector(150, 30, 74), 330.f, 190.f, FLinearColor(1.f, 0.74f, 0.36f, 0.34f), L.Body);
		BuildDriver(I);
		L.Ghost = Mesh(TEXT("Arch"), FVector::ZeroVector, -1, L.Root);
		L.Ghost->SetMaterial(0, LoadObject<UMaterialInterface>(nullptr, *(TDDir + TEXT("M_TD_Ghost.M_TD_Ghost"))));
		L.Ghost->SetCastShadow(false);
		L.Zone = Card(TEXT("M_TD_Zone"), FVector::ZeroVector, 330.f, 216.f, FLinearColor(1.f, 0.05f, 0.02f, 0.42f), L.Root);
		L.Crack = Mesh(TEXT("Crack"), FVector::ZeroVector, -1, L.Root);
		L.Pile = Mesh(TEXT("Pile"), FVector::ZeroVector, -1, L.Root);
		L.Jack = Mesh(TEXT("Jack"), FVector::ZeroVector, I, L.Root);
		for (int32 K = 0; K < 3; ++K) L.Loose[K] = Mesh(K == 1 ? TEXT("Rock1") : TEXT("Rock0"), FVector::ZeroVector, -1, L.Root);
		BuildTown(I);
	}
	static const TCHAR* const Rocks[] = { TEXT("Rock0"), TEXT("Rock1"), TEXT("Rock2") };
	for (int32 K = 0; K < 170; ++K) { FChunk C; C.C = Mesh(Rocks[K % 3], FVector::ZeroVector); C.C->SetVisibility(false); C.C->SetCastShadow(false); ChunkPool.Add(C); }
	for (int32 K = 0; K < 56; ++K)
	{
		FPuff P; P.C = Card(TEXT("M_TD_Puff"), FVector::ZeroVector, 10.f, 10.f, TDDust); P.M = Cast<UMaterialInstanceDynamic>(P.C->GetMaterial(0)); P.C->SetVisibility(false); PuffPool.Add(P);
	}

	ACameraActor* Cam = W->SpawnActor<ACameraActor>(FVector(ViewL0 + ViewHalf, 5520.f, 686.f), FRotator(0.f, -90.f, 0.f));
	UCameraComponent* CC = Cam->GetCameraComponent();
	Camera = CC;
	CC->bConstrainAspectRatio = false;
	CC->bOverrideAspectRatioAxisConstraint = true;
	CC->SetAspectRatioAxisConstraint(AspectRatio_MaintainXFOV);
	FPostProcessSettings& PP = CC->PostProcessSettings;
	PP.bOverride_AutoExposureMethod = true; PP.AutoExposureMethod = AEM_Manual;
	PP.bOverride_AutoExposureApplyPhysicalCameraExposure = true; PP.AutoExposureApplyPhysicalCameraExposure = false;
	PP.bOverride_AutoExposureBias = true; PP.AutoExposureBias = 0.3f;
	PP.bOverride_MotionBlurAmount = true; PP.MotionBlurAmount = 0.f;
	PP.bOverride_VignetteIntensity = true; PP.VignetteIntensity = 0.f;
	PP.bOverride_BloomIntensity = true; PP.BloomIntensity = 0.35f;
	if (APlayerController* PC = W->GetFirstPlayerController()) { PC->bAutoManageActiveCameraTarget = false; PC->SetViewTarget(Cam); PC->bShowMouseCursor = false; }
}

/** All four lanes are always seen whole: up to 16:9 the width counts, on wider windows more of the course is seen. */
void ADoborokuTunnelDig::FitCamera()
{
	int32 X = 0, Y = 0;
	if (APlayerController* PC = GetWorld()->GetFirstPlayerController()) PC->GetViewportSize(X, Y);
	if (X <= 0 || Y <= 0 || !Camera) return;
	ViewHalf = 1220.f * FMath::Clamp(float(X) / Y / (16.f / 9.f), 1.f, 1.5f);
	Camera->SetFieldOfView(FMath::RadiansToDegrees(2.f * FMath::Atan(ViewHalf / 5520.f)));
	Camera->SetWorldLocation(FVector(ViewL0 + ViewHalf, 5520.f, 686.f));
}

void ADoborokuTunnelDig::BuildTown(int32 I)
{
	// the valley behind the mountain: trees, houses and people of the board map
	FTunnelLane& L = Lanes[I];
	auto Add = [&](USceneComponent* C) { L.Town.Add(C); return C; };
	const FVector At(ExitX - 1800.f, 0.f, 0.f);              // the exit meshes have the end of the mountain at 1800
	Add(Mesh(TEXT("Outside"), At, -1, L.Root)); Add(Mesh(TEXT("Rim"), At, -1, L.Root));
	L.Plug = Mesh(TEXT("Plug"), At, -1, L.Root); Add(L.Plug);
	Add(Card(TEXT("M_TD_View"), FVector(ExitX + 800.f, -640.f, 200.f + FMath::Min(12.f, (LaneZ(I) + 150.f - 686.f) * 0.116f)), 1700.f, 300.f, FLinearColor::White, L.Root));
	auto Ground = [](float Y) { return FloorZ + 2.f + 40.f * (30.f - Y) / 650.f; };
	auto Prop = [&](const TCHAR* Path, float X, float Y, float Size, float Yaw)
	{
		UStaticMeshComponent* C = Mesh(Path, FVector(ExitX + X, Y, Ground(Y) - 1.f), -1, L.Root);
		C->SetRelativeScale3D(FVector(Size)); C->SetRelativeRotation(FRotator(0.f, Yaw, 0.f)); Add(C);
	};
	static const TCHAR* const Tree[] = { TEXT("/Game/BluBlu/FreeLowpolyPack/Models/SM_Tree_01.SM_Tree_01"), TEXT("/Game/BluBlu/FreeLowpolyPack/Models/SM_Tree_02.SM_Tree_02") };
	const TCHAR* Bush = TEXT("/Game/Cartoon_City_Free/Meshes/Vegetation/SM_Bush_07.SM_Bush_07");
	const float TX[] = { 110.f, 600.f, 1000.f, 1340.f };            // the village itself is on the picture behind
	for (int32 K = 0; K < 4; ++K) Prop(Tree[(I + K) % 2], TX[K] + 14.f * ((I * 3 + K) % 4), -330.f - 60.f * ((I + K) % 2), 0.21f + 0.02f * ((I + K * 2) % 3), 70.f * (I + K * 3));
	const float BX[] = { 90.f, 265.f, 415.f, 700.f, 880.f, 1090.f };
	for (int32 K = 0; K < 6; ++K) Prop(Bush, BX[K] + 14.f * ((I + K) % 3), -262.f, 0.22f + 0.05f * ((I + K) % 2), 50.f * K);
	// two people of the town wait for the tunnel
	static const TCHAR* const Who[] = { TEXT("Girl"), TEXT("Man"), TEXT("Boy"), TEXT("OldWoman"), TEXT("Girl"), TEXT("OldMan"), TEXT("Boy"), TEXT("Woman") };
	for (int32 K = 0; K < (FParse::Param(FCommandLine::Get(), TEXT("TunnelNoFolk")) ? 0 : 2); ++K)
	{
		const FString N = Who[I * 2 + K], Dir = TEXT("/Game/Doboroku/NPC/") + N + TEXT("/");
		USkeletalMesh* M = LoadObject<USkeletalMesh>(nullptr, *(Dir + TEXT("SK_") + N + TEXT(".SK_") + N));
		if (!M) continue;
		USkeletalMeshComponent* C = NewObject<USkeletalMeshComponent>(this);
		C->SetupAttachment(L.Root); C->SetSkeletalMesh(M); C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		C->VisibilityBasedAnimTickOption = EVisibilityBasedAnimTickOption::OnlyTickPoseWhenRendered;
		const FBoxSphereBounds B = M->GetImportedBounds();
		const float S = (K == 0 ? 96.f : 118.f) / FMath::Max(0.001f, B.BoxExtent.Z * 2.f);
		C->SetRelativeScale3D(FVector(S)); C->SetRelativeRotation(FRotator(0.f, 40.f, 0.f));
		C->SetRelativeLocation(FVector(ExitX + 455.f + 72.f * K, -225.f, Ground(-225.f)));
		C->RegisterComponent();
		if (UAnimSequence* A = LoadObject<UAnimSequence>(nullptr, *(Dir + TEXT("A_") + N + TEXT("_Talk.A_") + N + TEXT("_Talk")))) C->PlayAnimation(A, true);
		L.Folk.Add(C); Add(C);
	}
	for (USceneComponent* C : L.Town) if (UPrimitiveComponent* P = Cast<UPrimitiveComponent>(C)) { P->SetLightingChannels(false, true, false); P->SetCastShadow(false); }
}

void ADoborokuTunnelDig::BuildDriver(int32 I)
{
	FTunnelLane& L = Lanes[I];
	const FString N = FString::Printf(TEXT("SK_Result_P%d"), I + 1);
	USkeletalMesh* M = LoadObject<USkeletalMesh>(nullptr, *FString::Printf(TEXT("/Game/Doboroku/Characters/Result/P%d/%s.%s"), I + 1, *N, *N));
	if (!M) return;
	const FReferenceSkeleton& RS = M->GetRefSkeleton();
	L.RefLocal = RS.GetRefBonePose(); L.RefWhole = L.RefLocal; L.Parent.SetNum(L.RefLocal.Num());
	for (int32& B : L.Bones) B = INDEX_NONE;
	for (int32 B = 0; B < L.RefLocal.Num(); ++B)
	{
		L.Parent[B] = RS.GetParentIndex(B);
		if (L.Parent[B] >= 0) L.RefWhole[B] = L.RefLocal[B] * L.RefWhole[L.Parent[B]];
		FString Name = RS.GetBoneName(B).ToString();
		int32 Cut; if (Name.FindLastChar(TEXT(':'), Cut) || Name.FindLastChar(TEXT('_'), Cut)) Name.RightChopInline(Cut + 1);
		for (int32 K = 0; K < 12; ++K) if (Name == BoneNames[K]) L.Bones[K] = B;
	}
	for (int32 B : L.Bones) if (B == INDEX_NONE) { UE_LOG(LogTemp, Error, TEXT("TunnelDig: a bone of %s is missing"), *N); return; }
	auto Loc = [&](int32 K) { return L.RefWhole[L.Bones[K]].GetLocation(); };
	L.Up = (Loc(B_Head) - Loc(B_Hips)).GetSafeNormal();
	L.Right = (Loc(B_RThigh) - Loc(B_LThigh)); L.Right = (L.Right - L.Up * (L.Right | L.Up)).GetSafeNormal();
	L.Fwd = L.Right ^ L.Up;
	UPoseableMeshComponent* C = NewObject<UPoseableMeshComponent>(this);
	C->SetupAttachment(L.Body); C->SetSkinnedAssetAndUpdate(M); C->SetCollisionEnabled(ECollisionEnabled::NoCollision); C->SetBoundsScale(3.f);
	const float S = 178.f; const FRotator Turn(0.f, -FMath::RadiansToDegrees(FMath::Atan2(L.Fwd.Y, L.Fwd.X)), 0.f);
	C->SetRelativeScale3D(FVector(S)); C->SetRelativeRotation(Turn);
	L.SeatAt = FVector(-14.f, 0.f, 88.f) - Turn.RotateVector(Loc(B_Hips) * S);
	C->SetRelativeLocation(L.SeatAt);
	C->RegisterComponent();
	L.Driver = C;
	for (FVector& P : L.Pose) P = FVector::ZeroVector;
	PoseDriver(I, 0.f, 0);
}

void ADoborokuTunnelDig::PoseDriver(int32 I, float Dt, int32 Mood)
{
	FTunnelLane& L = Lanes[I];
	if (!L.Driver) return;
	const float T = GetWorld()->GetTimeSeconds() + I * 0.7f, Work = L.Speed, Wave = FMath::Sin(T * 9.f), Nod = FMath::Sin(T * 22.f) * Work;
	// where the arms and legs point: forward, right, up
	FVector W[12];
	const float Lean = Mood == 1 ? -0.05f : 0.06f + 0.10f * Work;
	W[B_Hips] = FVector(Lean, 0.10f, 0.f);                                          // lean, turn towards the camera
	W[B_Head] = Mood == 1 ? FVector(0.12f + 0.05f * FMath::Sin(T * 13.f), 0.75f, 0.f) : Mood == 2 ? FVector(-0.18f, 0.95f, 0.f) : Mood >= 3 ? FVector(-0.34f, 0.50f, 0.f) : FVector(0.03f + 0.03f * Nod, 0.42f, 0.f);
	W[B_LThigh] = FVector(1.f, -0.18f, -0.10f); W[B_RThigh] = FVector(1.f, 0.18f, -0.10f); W[B_LShin] = FVector(0.30f, 0.f, -1.f); W[B_RShin] = W[B_LShin];
	for (int32 S = -1; S <= 1; S += 2)
	{
		FVector U, F;
		if (Mood == 3) { U = FVector(0.30f, 0.30f * S, 0.95f); F = FVector(0.12f, 0.05f * S, 1.f); }                                       // pushes the arch up
		else if (Mood == 1) { U = FVector(0.35f, 0.75f * S, 0.55f); F = FVector(-0.10f, -0.75f * S, 0.72f); }                              // hands on the helmet
		else if (Mood == 2) { U = FVector(0.15f, 0.55f * S, 0.85f); F = FVector(0.05f + 0.1f * Wave, (0.20f + 0.25f * Wave) * S, 1.f); }   // hurrah
		else { U = FVector(0.72f, 0.16f * S, -0.66f + 0.05f * Nod * S); F = FVector(0.95f, -0.22f * S, 0.16f + 0.10f * Nod * S); }          // on the wheel
		W[S < 0 ? B_LArm : B_RArm] = U; W[S < 0 ? B_LFore : B_RFore] = F;
	}
	W[B_LHand] = W[B_LFore]; W[B_RHand] = W[B_RFore];
	for (int32 K = 0; K < 12; ++K) L.Pose[K] = Dt > 0.f ? FMath::VInterpTo(L.Pose[K], W[K], Dt, Mood == 3 ? 24.f : 13.f) : W[K];

	TArray<FQuat> Whole; Whole.SetNum(L.RefLocal.Num());
	TArray<FQuat> Turn; Turn.SetNum(L.RefLocal.Num());
	for (int32 B = 0; B < L.RefLocal.Num(); ++B)
	{
		const int32 Pa = L.Parent[B];
		Turn[B] = Pa >= 0 ? Turn[Pa] : FQuat::Identity;
		for (int32 K = 0; K < 12; ++K)
		{
			if (L.Bones[K] != B || K == B_LHand || K == B_RHand) continue;
			const FVector& P = L.Pose[K];
			if (K == B_Hips || K == B_Head) { Turn[B] = FQuat(L.Up, P.Y) * FQuat(L.Right, P.X); break; }
			FVector To;
			if (BoneTo[K] >= 0) To = L.RefWhole[L.Bones[BoneTo[K]]].GetLocation();
			else { const int32 Foot = L.Parent.Find(B); To = Foot != INDEX_NONE ? L.RefWhole[Foot].GetLocation() : L.RefWhole[B].GetLocation() - L.Up; }
			const FVector Dir = L.Fwd * P.X + L.Right * P.Y + L.Up * P.Z;
			Turn[B] = FQuat::FindBetweenVectors(To - L.RefWhole[B].GetLocation(), Dir);
			break;
		}
		Whole[B] = Turn[B] * L.RefWhole[B].GetRotation();
		if (L.Driver->BoneSpaceTransforms.IsValidIndex(B)) L.Driver->BoneSpaceTransforms[B].SetRotation((Pa >= 0 ? Whole[Pa].Inverse() * Whole[B] : Whole[B]).GetNormalized());
	}
	L.Driver->SetRelativeLocation(L.SeatAt + FVector(0.f, 0.f, Mood == 2 ? 6.f * FMath::Abs(FMath::Sin(T * 7.f)) : Mood == 3 ? 7.f : 1.2f * Nod));
	L.Driver->MarkRefreshTransformDirty();
}

void ADoborokuTunnelDig::BeginPlay()
{
	Super::BeginPlay();
	Rnd.Initialize(FPlatformTime::Cycles());
	int32 Seed = 0;
	if (FParse::Value(FCommandLine::Get(), TEXT("TunnelSeed="), Seed)) Rnd.Initialize(Seed);
	bAuto = FParse::Param(FCommandLine::Get(), TEXT("TunnelAuto"));     // test: plays by itself, round after round
	FParse::Value(FCommandLine::Get(), TEXT("TunnelCPU="), CpuLevel);
	if (FParse::Value(FCommandLine::Get(), TEXT("TunnelKeys="), KeyTest)) { bAuto = true; KeyTest = FMath::Clamp(KeyTest, 1, 4); }
	CpuLevel = FMath::Clamp(CpuLevel, 0, 2);
	BuildScene();
	int32 Rounds = 0;
	if (FParse::Value(FCommandLine::Get(), TEXT("TunnelSim="), Rounds)) Simulate(Rounds);
	for (FTunnelLane& L : Lanes) { L.Device = -2; L.bHuman = false; }
	// from the board: who plays, on which device, and how strong the CPU is
	Humans = UDoborokuGameLibrary::GetBoardHumanPlayerCount(this, 0);
	bBoard = Humans > 0;
	if (bBoard)
	{
		const UGameInstance* GI = GetGameInstance();
		if (DoborokuRefl::GetBool(GI, TEXT("bHasSavedGame"))) CpuLevel = FMath::Clamp(DoborokuRefl::GetInt(GI, TEXT("SavedCPUStrengthLevel"), 1), 0, 2);
		const UDoborokuPauseMenu* Menu = UDoborokuPauseMenu::Get(this);
		const UDoborokuKeyGuide* Guide = GI ? GI->GetSubsystem<UDoborokuKeyGuide>() : nullptr;
		for (int32 I = 0; I < Humans; ++I) { Lanes[I].bHuman = true; Lanes[I].Device = I; }
		if (Humans > 1 ? Menu && Menu->IsP1OnKeyboard() : Guide && !Guide->LastWasPad()) Lanes[0].Device = -1;     // only the name on the button: both work
		if (UDoborokuAutoPlay::IsPlaying()) { bAuto = true; KeyTest = Humans; }
		if (UGameViewportClient* V = GetWorld()->GetGameViewport()) V->SetForceDisableSplitscreen(true);
		UE_LOG(LogTemp, Display, TEXT("TunnelDig: from the board, %d humans, CPU level %d"), Humans, CpuLevel);
	}
	ResetRound();
	SetPhase(bBoard ? ETunnelPhase::HowTo : ETunnelPhase::Join);
	Keys = MakeShared<FTunnelKeys>(this);
	if (FSlateApplication::IsInitialized()) FSlateApplication::Get().RegisterInputPreProcessor(Keys);
	if (APlayerController* PC = GetWorld()->GetFirstPlayerController())
	{
		Hud = CreateWidget<UDoborokuTunnelHud>(PC, UDoborokuTunnelHud::StaticClass());
		Hud->Game = this;
		Hud->AddToViewport(500);
		PC->SetInputMode(FInputModeGameOnly());
	}
}

void ADoborokuTunnelDig::EndPlay(const EEndPlayReason::Type Reason)
{
	if (Keys.IsValid() && FSlateApplication::IsInitialized()) FSlateApplication::Get().UnregisterInputPreProcessor(Keys);
	Keys.Reset();
	if (Hud) Hud->RemoveFromParent();
	if (bBoard) if (UGameViewportClient* V = GetWorld()->GetGameViewport()) V->SetForceDisableSplitscreen(false);
	Super::EndPlay(Reason);
}

void ADoborokuTunnelDig::Sound(const TCHAR* Path, float Volume, float Pitch)
{
	if (bQuiet) return;
	if (USoundBase* S = LoadObject<USoundBase>(nullptr, Path)) { Keep.AddUnique(S); UGameplayStatics::PlaySound2D(this, S, Volume, Pitch); }
}

void ADoborokuTunnelDig::Variant(const TCHAR* Name, int32 N, float Volume, float Pitch)
{
	Sound(*FString::Printf(TEXT("/Game/Audio/SE/Minigame/%s_%02d.%s_%02d"), Name, N, Name, N), Volume, Pitch);
}

// --------------------------------------------------------------------------------------------------------------- rules

void ADoborokuTunnelDig::ResetRound()
{
	PlayTime = 0.f;
	for (int32 I = 0; I < 4; ++I)
	{
		FTunnelLane& L = Lanes[I];
		// the same number of crumbling places for everybody, but nobody has them where the others have them
		L.Spots.Reset();
		for (int32 K = 0; K < Set().Dangers; ++K)
		{
			// a little closer together towards the exit
			auto Place = [](float T) { return 10.f + (Length - 32.f) * (T + Set().Crowd * T * (1.f - T)); };
			const float A = Place(float(K) / Set().Dangers), B = Place(float(K + 1) / Set().Dangers);
			L.Spots.Add(A + Rnd.FRandRange(0.f, 0.6f) * (B - A));
		}
		L.FossilAt.Reset(); L.NextFossil = 0;
		for (float X = 1050.f; X < ExitX - 700.f; X += FossilGap) L.FossilAt.Add(X + Rnd.FRandRange(0.f, 500.f));
		L.Metres = L.Budget = L.Speed = L.BoostNow = L.BoostShow = L.Scroll = 0.f; L.NextSpot = L.Boost = L.SteelNum = 0; L.Taught = 0; L.bDanger = L.bByLot = false;
		L.Placing = L.Stuck = L.Early = L.Shake = L.Flash = L.Praise = L.PileOut = 0.f;
		L.DoneAt = -1.f; L.Rank = 0; L.Falls = 0;
		L.CpuRate = Set().CpuPresses[CpuLevel] + Rnd.FRandRange(-0.4f, 0.4f);
		L.CpuPressIn = Rnd.FRandRange(0.1f, 0.4f);
		float From = 0.f;          // test: starts near the exit
		if (FParse::Value(FCommandLine::Get(), TEXT("TunnelFrom="), From)) { L.Metres = From - 6.f * I; while (L.Spots.IsValidIndex(L.NextSpot) && L.Spots[L.NextSpot] < L.Metres) ++L.NextSpot; }
		L.Plug->SetVisibility(true);
		Dress(I, 0.f);
	}
}

void ADoborokuTunnelDig::SetPhase(ETunnelPhase P)
{
	Phase = P; PhaseTime = 0.f;
	if (ADoborokuTunnelGameState* GS = GetWorld()->GetGameState<ADoborokuTunnelGameState>())
	{
		GS->bIntroActive = P == ETunnelPhase::HowTo; GS->bCountdownActive = P == ETunnelPhase::Count;
		GS->bGameActive = P == ETunnelPhase::Play; GS->bResultsFinalized = P == ETunnelPhase::Result;
	}
	if (P != ETunnelPhase::Result && ResultScreen) { ResultScreen->RemoveFromParent(); ResultScreen = nullptr; }
	if (P == ETunnelPhase::Join) ResetRound();
	KeysSent = 0; Frames = P == ETunnelPhase::Play ? 0 : Frames; if (P == ETunnelPhase::Play) SlowFrame = 0.f;
	if (P == ETunnelPhase::Count) { ResetRound(); LastCount = 0; Sound(TEXT("/Game/Audio/SE/Minigame/SE_Race_Start.SE_Race_Start"), 0.9f); }
	if (P == ETunnelPhase::Over) { for (FTunnelLane& L : Lanes) L.bDanger = false; FinishRanks(); Sound(TEXT("/Game/Audio/SE/Minigame/SE_Minigame_Start.SE_Minigame_Start"), 0.9f); }
	if (P == ETunnelPhase::Result)
	{
		ShowResult();
		if (bBoard) SendRanksToBoard();
		UE_LOG(LogTemp, Display, TEXT("TunnelDig speed: %.1f fps, slowest frame %.0f ms, %d humans, CPU level %d"), Frames / FMath::Max(PlayTime, 0.1f), SlowFrame * 1000.0, Humans, CpuLevel);
		for (int32 I = 0; I < 4; ++I) UE_LOG(LogTemp, Display, TEXT("TunnelDig result: %dP %s rank %d, %.1f m, through at %.1f s, %d falls"), I + 1, Lanes[I].bHuman ? TEXT("human") : TEXT("CPU"), Lanes[I].Rank, Lanes[I].Metres, Lanes[I].DoneAt, Lanes[I].Falls);
	}
}

bool ADoborokuTunnelDig::OnKey(int32 Device, int32 User, const FKey& K)
{
	if (GetWorld()->IsPaused()) return false;      // the loading picture is still up
	const bool bDig = K == EKeys::SpaceBar || K == EKeys::Gamepad_FaceButton_Bottom;
	const bool bSup = K == EKeys::Enter || K == EKeys::B || K == EKeys::Gamepad_FaceButton_Right;
	if (K == EKeys::Escape && !GIsEditor && !bBoard) { FPlatformMisc::RequestExit(false); return true; }
	int32 Seat = INDEX_NONE;
	if (bBoard)
	{
		// the seat table of the whole game (DoborokuPadSeat) has already made the controller into a player
		Seat = Humans == 1 ? 0 : User >= 0 && User < Humans ? User : INDEX_NONE;
		if (Seat != INDEX_NONE && (bDig || bSup)) Lanes[Seat].Device = Device;      // the button on the screen is the one in the hand
	}
	else for (int32 I = 0; I < 4; ++I) if (Lanes[I].bHuman && Lanes[I].Device == Device) Seat = I;
	if (Phase == ETunnelPhase::Join)
	{
		if (bDig && Seat == INDEX_NONE && Humans < 4)
		{
			Lanes[Humans].bHuman = true; Lanes[Humans].Device = Device; Lanes[Humans].Praise = 1.f; ++Humans;
			Sound(TEXT("/Game/Audio/SE/Board/SE_UI_Button.SE_UI_Button"));
		}
		else if (Seat == 0 && bDig && PhaseTime > 0.5f) SetPhase(ETunnelPhase::HowTo);
		else if (Humans > 0 && bSup && Seat >= 0) { Humans = 0; for (FTunnelLane& L : Lanes) { L.bHuman = false; L.Device = -2; } }
		else if (K == EKeys::Left || K == EKeys::Gamepad_DPad_Left) CpuLevel = FMath::Max(0, CpuLevel - 1);
		else if (K == EKeys::Right || K == EKeys::Gamepad_DPad_Right) CpuLevel = FMath::Min(2, CpuLevel + 1);
		else return bDig || bSup;
		return true;
	}
	if (Phase == ETunnelPhase::HowTo && (bDig || bSup) && Seat >= 0 && PhaseTime > 1.f) { SetPhase(ETunnelPhase::Count); return true; }
	if (Phase == ETunnelPhase::Result && !bBoard && bDig && Seat >= 0 && PhaseTime > 5.f) { SetPhase(ETunnelPhase::Join); return true; }
	if (Phase == ETunnelPhase::Play && Seat >= 0) { if (bDig) PressDig(Seat); if (bSup) PressSupport(Seat); }
	return bDig || bSup;
}

void ADoborokuTunnelDig::PressDig(int32 I)
{
	FTunnelLane& L = Lanes[I];
	if (L.Placing > 0.f || L.Stuck > 0.f || L.Early > 0.f || L.DoneAt >= 0.f) return;
	L.Budget = FMath::Min(L.Budget + PressWorth, BudgetMax);
}

void ADoborokuTunnelDig::PressSupport(int32 I)
{
	FTunnelLane& L = Lanes[I];
	if (L.Placing > 0.f || L.Stuck > 0.f || L.Early > 0.f || L.DoneAt >= 0.f) return;
	if (L.bDanger) Support(I);
	else { L.Early = Set().EarlyTime; L.Budget = 0.f; L.Boost = FMath::Max(0, L.Boost - 1); }      // guessing does not pay: it stops and gets slower
}

void ADoborokuTunnelDig::Support(int32 I)
{
	FTunnelLane& L = Lanes[I];
	if (L.DangerTime < Set().QuickTime && L.bDanger)
	{
		L.Boost = FMath::Min(L.Boost + 1, Set().BoostMax); L.BoostShow = 1.3f; L.Praise = 1.1f;
		if (L.bHuman) Variant(TEXT("SE_Tunnel_Boost"), Rnd.RandRange(1, 2), 0.28f, 0.95f + 0.08f * L.Boost);
	}
	L.bDanger = false; ++L.Taught; L.Placing = PlaceTime; L.Budget = 0.f; L.Flash = 0.f; L.bBang = false;
	L.SteelAt[L.SteelNum % 8] = L.SpotMachineX; ++L.SteelNum;
}

void ADoborokuTunnelDig::Collapse(int32 I)
{
	FTunnelLane& L = Lanes[I];
	L.bDanger = false; L.Budget = 0.f; L.Stuck = Set().StuckTime; L.Shake = 0.9f; L.Boost = 0; L.BoostShow = 0.f; ++L.Falls;
	const float X = FaceX(L.Metres), Z = FloorZ;
	// big rocks in front of the machine that stay until it is dug out, small ones everywhere, and a cloud
	Chunks(I, FVector(X - 70.f, -20.f, Z + 190.f), FVector(95.f, 25.f, 20.f), 9, -160.f, 30.f, 0.66f, Set().StuckTime);
	Chunks(I, FVector(X - 110.f, -40.f, Z + 185.f), FVector(140.f, 60.f, 20.f), 24, -90.f, 70.f, 0.30f, Set().StuckTime * 0.8f);
	Dust(I, FVector(X - 80.f, 30.f, Z + 60.f), 150.f, 18, 175.f, 1.5f, 0.85f, TDDust);
	Variant(TEXT("SE_Tunnel_Collapse"), Rnd.RandRange(1, 2), L.bHuman ? 0.4f : 0.09f, 1.f);
}

void ADoborokuTunnelDig::Through(int32 I)
{
	FTunnelLane& L = Lanes[I];
	L.Metres = Length; L.DoneAt = PlayTime; L.Budget = 0.f; L.Shake = 0.35f;
	L.Plug->SetVisibility(false);
	Chunks(I, FVector(ExitX + 10.f, -20.f, FloorZ + 100.f), FVector(30.f, 70.f, 80.f), 18, 300.f, 760.f, 0.36f, 1.0f);
	Dust(I, FVector(ExitX + 20.f, 30.f, FloorZ + 80.f), 110.f, 10, 150.f, 1.1f, 0.7f, TDDust);
	Sound(TEXT("/Game/Audio/SE/Quiz/SE_Quiz_Correct.SE_Quiz_Correct"), 0.9f);
}

void ADoborokuTunnelDig::RankAll()
{
	auto Ahead = [](const FTunnelLane& A, const FTunnelLane& B)
	{
		if ((A.DoneAt >= 0.f) != (B.DoneAt >= 0.f)) return A.DoneAt >= 0.f;
		if (A.DoneAt >= 0.f) return FMath::FloorToInt(A.DoneAt * 10.f) < FMath::FloorToInt(B.DoneAt * 10.f);      // as shown: tenths
		return FMath::RoundToInt(A.Metres * 10.f) > FMath::RoundToInt(B.Metres * 10.f);
	};
	for (FTunnelLane& L : Lanes) { L.Rank = 1; for (const FTunnelLane& O : Lanes) if (&O != &L && Ahead(O, L)) ++L.Rank; }
}

/** One place for everybody: equal results are decided by lot, as in the other games. */
void ADoborokuTunnelDig::FinishRanks()
{
	if (FParse::Param(FCommandLine::Get(), TEXT("TunnelTie"))) for (int32 I = 1; I < 4; ++I) { Lanes[I].Metres = Lanes[I / 3 * 2].Metres; Lanes[I].DoneAt = -1.f; }      // test: 1P = 2P = 3P
	RankAll();
	TArray<int32> Lots = { 0, 1, 2, 3 };
	for (int32 I = 3; I > 0; --I) Lots.Swap(I, Rnd.RandRange(0, I));
	int32 Shown[4];
	for (int32 I = 0; I < 4; ++I) { Shown[I] = Lanes[I].Rank; Lanes[I].Lot = Lots[I]; Lanes[I].bByLot = false; }
	for (int32 I = 0; I < 4; ++I)
		for (int32 K = 0; K < 4; ++K)
			if (K != I && Shown[K] == Shown[I]) { Lanes[I].bByLot = true; if (Lots[K] < Lots[I]) ++Lanes[I].Rank; }
}

/** As the pipe game does it: the numbers of the players (1..4) from the first to the last place. */
void ADoborokuTunnelDig::SendRanksToBoard()
{
	UGameInstance* GI = GetGameInstance();
	const FArrayProperty* AP = GI ? FindFProperty<FArrayProperty>(GI->GetClass(), TEXT("MinigameFinalOrder")) : nullptr;
	const FIntProperty* IP = AP ? CastField<FIntProperty>(AP->Inner) : nullptr;
	const FBoolProperty* BP = GI ? FindFProperty<FBoolProperty>(GI->GetClass(), TEXT("bMinigameResultPending")) : nullptr;
	if (!IP || !BP) { UE_LOG(LogTemp, Error, TEXT("TunnelDig: the GameInstance has no place for the ranking")); return; }
	FScriptArrayHelper H(AP, AP->ContainerPtrToValuePtr<void>(GI));
	H.Resize(4);
	for (int32 I = 0; I < 4; ++I) IP->SetPropertyValue(H.GetRawPtr(Lanes[I].Rank - 1), I + 1);
	BP->SetPropertyValue_InContainer(GI, true);
	UE_LOG(LogTemp, Display, TEXT("TunnelDig: ranking for the board %dP %dP %dP %dP"), IP->GetPropertyValue(H.GetRawPtr(0)), IP->GetPropertyValue(H.GetRawPtr(1)), IP->GetPropertyValue(H.GetRawPtr(2)), IP->GetPropertyValue(H.GetRawPtr(3)));
}

void ADoborokuTunnelDig::StepCpu(int32 I, float Dt)
{
	FTunnelLane& L = Lanes[I];
	if (L.bDanger)
	{
		L.CpuReactIn -= Dt;
		if (L.CpuReactIn <= 0.f) { if (KeyTest && L.bHuman) TestKey(I, false); else PressSupport(I); return; }
	}
	static const bool bMash = FParse::Param(FCommandLine::Get(), TEXT("TunnelMash"));      // test: hammer both buttons all the time
	if (bMash && L.CpuPressIn <= Dt && Rnd.FRand() < 0.5f) PressSupport(I);
	L.CpuPressIn -= Dt;
	if (L.CpuPressIn <= 0.f) { if (KeyTest && L.bHuman) TestKey(I, true); else PressDig(I); L.CpuPressIn += Rnd.FRandRange(0.75f, 1.25f) / L.CpuRate; }
}

void ADoborokuTunnelDig::TestKey(int32 Seat, bool bDig)
{
	// seat 0 = keyboard, the others = controllers 1, 2, 3
	const FKey K = Seat == 0 ? (bDig ? EKeys::SpaceBar : EKeys::Enter) : (bDig ? EKeys::Gamepad_FaceButton_Bottom : EKeys::Gamepad_FaceButton_Right);
	const FInputDeviceId D = FInputDeviceId::CreateFromInternalId(Seat);
	const int32 User = bBoard ? Seat : 0;
	FKeyEvent Down(K, FModifierKeysState(), D, false, 0, 0, User), Up(K, FModifierKeysState(), D, false, 0, 0, User);
	FSlateApplication::Get().ProcessKeyDownEvent(Down);
	FSlateApplication::Get().ProcessKeyUpEvent(Up);
}

void ADoborokuTunnelDig::StepLane(int32 I, float Dt)
{
	FTunnelLane& L = Lanes[I];
	if (!L.bHuman || bAuto) StepCpu(I, Dt);
	const bool bBusy = L.Placing > 0.f || L.Stuck > 0.f || L.Early > 0.f || L.DoneAt >= 0.f;
	const float Was = L.Stuck;
	L.Placing = FMath::Max(0.f, L.Placing - Dt);
	L.Stuck = FMath::Max(0.f, L.Stuck - Dt);
	L.Early = FMath::Max(0.f, L.Early - Dt);
	if (Was > 0.f && L.Stuck <= 0.f) { L.PileOut = 0.35f; Support(I); L.Praise = 0.f; L.Placing = PlaceTime * 0.6f; }     // the crew puts the arch up after a fall
	const float Dig = bBusy ? 0.f : FMath::Min(L.Budget, Dt);
	L.Budget = FMath::Max(0.f, L.Budget - Dt);
	L.Speed = FMath::FInterpTo(L.Speed, Dig > 0.f ? 1.f : 0.f, Dt, bBusy ? 16.f : 8.f);
	L.BoostNow = FMath::FInterpTo(L.BoostNow, L.Boost, Dt, 4.f);
	if (L.DoneAt < 0.f) L.Metres = FMath::Min(L.Metres + L.Speed * Set().DigSpeed * (1.f + Set().BoostStep * L.BoostNow) * Dt, Length);
	if (L.bDanger)
	{
		L.DangerTime += Dt; L.DugInDanger += Dig;
		if (L.DugInDanger > L.DangerLimit || L.DangerTime > L.WaitLimit) Collapse(I);
	}
	else if (!bBusy && L.Spots.IsValidIndex(L.NextSpot) && L.Metres >= L.Spots[L.NextSpot])
	{
		++L.NextSpot;
		L.bDanger = true; L.DangerTime = L.DugInDanger = L.PebbleIn = 0.f;
		L.SpotMachineX = MachineX(L) - 6.f;
		const float Way = float(L.NextSpot - 1) / FMath::Max(1, Set().Dangers - 1);
		// Never the same twice, so nobody can count: the rocks and the red light come down faster or slower with it. But it is
		// never luck either: who presses as soon as it is red is always in time (SafeFirst .. SafeLast) (user 2026-12-24).
		const float Safe = FMath::Lerp(Set().SafeFirst, Set().SafeLast, Way);
		const float Luck = 1.f + Set().GraceSpread * (L.Taught < Set().TeachTimes ? Rnd.FRandRange(0.f, 1.f) : Rnd.FRandRange(-1.f, 1.f));
		L.DangerLimit = FMath::Max(Safe, (FMath::Lerp(Set().GraceFirst, Set().GraceLast, Way) - Set().GraceStep * L.Boost) * Luck);
		L.WaitLimit = FMath::Max(FMath::Lerp(Set().WaitFirst, Set().WaitLast, Way) * Luck, L.DangerLimit + 0.5f);
		// like people: it digs on until it has seen the danger; now and then it sees it late
		const float Mean = Set().CpuReact[CpuLevel];
		L.CpuReactIn = Mean * Rnd.FRandRange(0.72f, 1.32f);
		if (Rnd.FRand() < Set().CpuLate[CpuLevel]) L.CpuReactIn += Rnd.FRandRange(0.4f, 1.1f);
		if (L.bHuman) Sound(TEXT("/Game/Audio/SE/Quiz/SE_Quiz_Wrong.SE_Quiz_Wrong"), 0.5f, 1.3f);
	}
	if (L.Metres >= Length && L.DoneAt < 0.f) Through(I);
}

float ADoborokuTunnelDig::GameSeconds() { return Set().PlaySeconds; }

void ADoborokuTunnelDig::Simulate(int32 Rounds)
{
	bQuiet = true;
	const int32 Keep0 = CpuLevel;
	for (CpuLevel = 0; CpuLevel < 3; ++CpuLevel)
	{
		int32 Falls = 0, Clean = 0, Out = 0, First = 0; float Metres = 0.f, Best = 99.f; TArray<int32> Many; Many.Init(0, 12);
		for (int32 R = 0; R < Rounds; ++R)
		{
			ResetRound(); Phase = ETunnelPhase::Play;
			for (FTunnelLane& L : Lanes) { L.Device = -2; L.bHuman = false; }
			while (PlayTime < GameSeconds()) { PlayTime += 1.f / 60.f; for (int32 I = 0; I < 4; ++I) StepLane(I, 1.f / 60.f); }
			RankAll();
			for (const FTunnelLane& L : Lanes) { Falls += L.Falls; ++Many[FMath::Min(L.Falls, 11)]; Clean += L.Falls == 0; Out += L.DoneAt >= 0.f; Metres += L.Metres; if (L.DoneAt >= 0.f) Best = FMath::Min(Best, L.DoneAt); First += L.Rank == 1; }
		}
		const float N = Rounds * 4.f;
		UE_LOG(LogTemp, Display, TEXT("TunnelDig sim: CPU level %d, %d runs: falls %.2f, without a fall %.0f%%, through %.0f%%, %.0f m, best %.1f s, winners a round %.2f"), CpuLevel, int32(N), Falls / N, 100.f * Clean / N, 100.f * Out / N, Metres / N, Best, First / float(Rounds));
	}
	CpuLevel = Keep0; bQuiet = false; Phase = ETunnelPhase::Join;
}

void ADoborokuTunnelDig::Tick(float Dt)
{
	Super::Tick(Dt);
	Dt = FMath::Min(Dt, 0.1f);
	PhaseTime += Dt;
	FitCamera();
	switch (Phase)
	{
	case ETunnelPhase::Join:
		if (KeyTest) { if (PhaseTime > 1.f + 0.6f * KeysSent) { TestKey(KeysSent < KeyTest ? KeysSent : 0, true); ++KeysSent; } }
		else if (bAuto && PhaseTime > 2.f) { Humans = 1; Lanes[0].bHuman = true; Lanes[0].Device = -1; SetPhase(ETunnelPhase::HowTo); }
		break;
	case ETunnelPhase::HowTo:
		if (bAuto && PhaseTime > 3.f) { if (KeyTest) TestKey(0, true); else SetPhase(ETunnelPhase::Count); }
		break;
	case ETunnelPhase::Count:
		if (PhaseTime >= 3.f) SetPhase(ETunnelPhase::Play);
		break;
	case ETunnelPhase::Play:
	{
		PlayTime += Dt; ++Frames;
		if (ADoborokuTunnelGameState* GS = GetWorld()->GetGameState<ADoborokuTunnelGameState>()) GS->RemainingTime = FMath::Max(0.f, GameSeconds() - PlayTime);
		SlowFrame = FMath::Max(SlowFrame, FApp::GetDeltaTime());
		bool bAll = true, bDigging = false; float Last = 0.f;
		for (int32 I = 0; I < 4; ++I) { StepLane(I, Dt); bAll &= Lanes[I].DoneAt >= 0.f; Last = FMath::Max(Last, Lanes[I].DoneAt); bDigging |= Lanes[I].bHuman && Lanes[I].Speed > 0.4f; }
		RankAll();
		DigSoundIn -= Dt;
		if (bDigging && DigSoundIn <= 0.f)
		{
			DigSoundIn = 0.36f;
			Variant(TEXT("SE_Tunnel_Dig"), Rnd.RandRange(2, 3), 0.21f, Rnd.FRandRange(0.94f, 1.08f));
		}
		if (PlayTime >= GameSeconds() || (bAll && PlayTime > Last + 2.f)) SetPhase(ETunnelPhase::Over);
		break;
	}
	case ETunnelPhase::Over:
		if (PhaseTime >= 2.4f) SetPhase(ETunnelPhase::Result);
		break;
	case ETunnelPhase::Result:
		if (bBoard) { if (PhaseTime >= ReturnDelay && !bLeft) { bLeft = true; UGameplayStatics::OpenLevel(this, FName(TEXT("/Game/Maps/Doboroku_Main"))); } }
		else if (bAuto && PhaseTime > 9.f) SetPhase(ETunnelPhase::Join);
		break;
	}
	for (int32 I = 0; I < 4; ++I) Dress(I, Dt);
	StepBits(Dt);
}

// ------------------------------------------------------------------------------------------------------------- picture

void ADoborokuTunnelDig::Dress(int32 I, float Dt)
{
	FTunnelLane& L = Lanes[I];
	const float T = GetWorld()->GetTimeSeconds() + I * 0.7f, Face = FaceX(L.Metres);
	const bool bThrough = L.DoneAt >= 0.f;
	L.Shake = FMath::Max(0.f, L.Shake - Dt); L.Flash = FMath::Max(0.f, L.Flash - Dt * 2.2f); L.Praise = FMath::Max(0.f, L.Praise - Dt); L.BoostShow = FMath::Max(0.f, L.BoostShow - Dt);
	const float Jolt = L.Shake * 9.f * FMath::Sin(T * 71.f), Dig = bThrough ? 0.f : L.Speed;

	// the picture runs after the machine; with more speed the machine gets further ahead
	const float Want = FMath::Clamp(Face - StandX - 45.f * L.BoostNow * Dig, 0.f, ExitX - (ViewL0 + 2.f * ViewHalf - Beyond));
	L.Scroll = Dt > 0.f ? FMath::FInterpTo(L.Scroll, Want, Dt, 7.f) : Want;
	L.Root->SetRelativeLocation(FVector(-L.Scroll, 0.f, LaneZ(I) + 0.35f * Jolt));
	for (UMaterialInstanceDynamic* M : L.Soil) M->SetScalarParameterValue(TEXT("Scroll"), L.Scroll);
	const float ViewL = L.Scroll + ViewL0 - 60.f, ViewR = L.Scroll + ViewL0 + 2.f * ViewHalf + 60.f;
	const int32 First = FMath::FloorToInt(ViewL / Tile);
	for (int32 K = First; K < First + 4; ++K)
	{
		UStaticMeshComponent* C = L.Tiles[((K % 4) + 4) % 4];
		C->SetRelativeLocation(FVector(K * Tile, 0.f, 0.f));
		C->SetVisibility(K * Tile < FMath::Min(ExitX - 1.f, ViewR));
	}
	// the arches of the finished tunnel stand at even distances, the ones put up by the player where the roof was bad
	const int32 A0 = FMath::FloorToInt(ViewL / ArchGap);
	for (int32 K = A0; K < A0 + 12; ++K)
	{
		UStaticMeshComponent* C = L.Arches[((K % 12) + 12) % 12];
		const float X = K * ArchGap;
		bool bShow = X < Face - Reach - 110.f && X < ExitX - 60.f;
		for (int32 S = FMath::Max(0, L.SteelNum - 8); S < L.SteelNum; ++S) bShow &= FMath::Abs(L.SteelAt[S % 8] - X) > 90.f;
		C->SetRelativeLocation(FVector(X, 0.f, FloorZ));
		C->SetVisibility(bShow, true);
	}
	const float Done = 1.f - L.Placing / PlaceTime, Lift = L.Placing > 0.f ? FMath::InterpEaseIn(0.f, 1.f, FMath::Clamp(Done / BangAt, 0.f, 1.f), 1.7f) : 1.f;
	if (L.SteelNum > 0 && !L.bBang && Done >= BangAt && L.Stuck <= 0.f)
	{
		// steel against rock: sparks, dust from the roof, a jolt
		L.bBang = true; L.Shake = FMath::Max(L.Shake, 0.22f); L.Flash = 1.f;
		const FVector Roof(L.SpotMachineX + 14.f, 10.f, FloorZ + 192.f);
		Dust(I, Roof, 75.f, 6, 74.f, 0.55f, 0.5f, TDDust);
		for (int32 K = 0; K < 7; ++K) Dust(I, Roof + FVector(0.f, 40.f, 0.f), 58.f, 1, 17.f, 0.32f, 1.f, FLinearColor(1.f, 0.78f, 0.22f));
		Variant(TEXT("SE_Tunnel_Frame"), Rnd.RandRange(1, 3), L.bHuman ? 0.6f : 0.13f, 1.f);
	}
	L.Jack->SetVisibility(L.Placing > 0.f);
	L.Jack->SetRelativeLocation(FVector(L.SpotMachineX - 52.f, -18.f, FloorZ)); L.Jack->SetRelativeScale3D(FVector(1.f, 1.f, 0.5f + 0.5f * Lift));
	for (int32 S = 0; S < 8; ++S)
	{
		const bool bLast = L.SteelNum > 0 && S == (L.SteelNum - 1) % 8;
		const float P = bLast ? Lift : 1.f;                                         // it is pushed up from the machine to the roof
		L.Steel[S]->SetVisibility(S < L.SteelNum && L.SteelAt[S] > ViewL && L.SteelAt[S] < ViewR);
		L.Steel[S]->SetRelativeLocation(FVector(L.SteelAt[S], 0.f, FloorZ));
		L.Steel[S]->SetRelativeScale3D(FVector(1.f, 1.f, 0.5f + 0.5f * P));
		if (UMaterialInstanceDynamic* M = Cast<UMaterialInstanceDynamic>(L.Steel[S]->GetMaterial(0))) M->SetVectorParameterValue(TEXT("Flash"), FLinearColor(1.f, 0.72f, 0.12f, bLast ? L.Flash : 0.f));
	}
	// things in the ground
	while (L.FossilAt.IsValidIndex(L.NextFossil) && Face > L.FossilAt[L.NextFossil] - 20.f)
	{
		Chunks(I, FVector(L.FossilAt[L.NextFossil], 10.f, 150.f), FVector(25.f, 5.f, 35.f), 7, 150.f, -260.f, 0.24f, 0.9f);
		++L.NextFossil;
	}
	for (int32 K = 0; K < 4; ++K)
	{
		int32 F = L.NextFossil + ((K - L.NextFossil) % 4 + 4) % 4;
		const bool bHere = L.FossilAt.IsValidIndex(F) && L.FossilAt[F] < ViewR;
		L.Fossils[K]->SetVisibility(bHere);
		if (bHere) { L.Fossils[K]->SetRelativeLocation(FVector(L.FossilAt[F], 0.f, 98.f + 34.f * ((F * 7 + I * 3) % 4))); L.Fossils[K]->SetRelativeRotation(FRotator(((F * 37 + I * 11) % 60) - 30.f, 0.f, 0.f)); }
	}
	const bool bTown = ViewR > ExitX - 120.f;
	for (USceneComponent* C : L.Town) if (C != L.Plug) C->SetVisibility(bTown);
	if (bTown) for (int32 K = 0; K < L.Folk.Num(); ++K) { FVector P = L.Folk[K]->GetRelativeLocation(); P.Z = FloorZ + 17.7f + (bThrough ? 13.f * FMath::Abs(FMath::Sin(T * 6.f + K * 1.3f)) : 0.f); L.Folk[K]->SetRelativeLocation(P); }

	L.Fill->SetVisibility(!bThrough); L.Wall->SetVisibility(!bThrough);
	for (int32 S = 0; S < L.Fill->GetNumMaterials(); ++S) if (UMaterialInstanceDynamic* M = Cast<UMaterialInstanceDynamic>(L.Fill->GetMaterial(S))) M->SetScalarParameterValue(TEXT("Cut"), Face - L.Scroll);
	L.Wall->SetRelativeLocation(FVector(Face, 0.f, 0.f));

	// through the mountain it drives out into the sun and through the gate
	const float Out = bThrough ? FMath::InterpEaseOut(0.f, 1035.f, FMath::Clamp((PlayTime - L.DoneAt + (Phase > ETunnelPhase::Play ? PhaseTime : 0.f)) / 2.1f, 0.f, 1.f), 2.f) : 0.f;
	const float BodyX = Face - Reach + Out;
	L.Body->SetRelativeLocation(FVector(BodyX, MachineY, FloorZ + 5.f + Jolt + Dig * 2.2f * FMath::Sin(T * 47.f)));
	const bool bSun = Out > 250.f;                                              // out of the mountain the light of the valley shines on it
	if (L.Body->LightingChannels.bChannel1 != bSun)
	{
		TArray<USceneComponent*> All; L.Body->GetChildrenComponents(true, All); All.Add(L.Body);
		for (USceneComponent* C : All) if (UPrimitiveComponent* P = Cast<UPrimitiveComponent>(C)) P->SetLightingChannels(!bSun, bSun, false);
	}
	L.ArmPhase += Dt * Dig * (7.f + 1.5f * L.BoostNow);
	const float ArmWant = L.Placing > 0.f || L.Stuck > 0.f ? 16.f : bThrough ? 20.f : 4.f + 13.f * FMath::Sin(L.ArmPhase);
	L.Arm->SetRelativeRotation(FRotator(Dt > 0.f ? FMath::FInterpTo(L.Arm->GetRelativeRotation().Pitch, ArmWant, Dt, 11.f) : ArmWant, 0.f, 0.f));
	L.DrumTurn = FMath::Fmod(L.DrumTurn - Dt * (Dig * (900.f + 200.f * L.BoostNow) + (Phase == ETunnelPhase::Play && !bThrough ? 60.f : 0.f)), 360.f);
	L.Drum->SetRelativeRotation(FRotator(L.DrumTurn, 0.f, 0.f));
	L.Light->SetVisibility(!bThrough);
	PoseDriver(I, Dt, bThrough || (Phase == ETunnelPhase::Over && L.Rank == 1) ? 2 : L.Stuck > 0.f ? 1 : L.Placing > 0.f ? 3 : L.bDanger ? 4 : 0);

	const bool bWarn = L.bDanger;
	L.Ghost->SetVisibility(bWarn); L.Zone->SetVisibility(bWarn || L.Placing > 0.f); L.Crack->SetVisibility(bWarn || L.Stuck > 0.f);
	const float WarnX = BodyX - 6.f;
	if (bWarn) L.SpotMachineX = WarnX;                                          // the arch goes where the machine stands
	L.Ghost->SetRelativeLocation(FVector(WarnX, 0.f, FloorZ));
	L.Zone->SetRelativeLocation(FVector(WarnX + 60.f, -235.f, FloorZ + 104.f));
	L.Crack->SetRelativeLocation(FVector(L.SpotMachineX + 60.f + (bWarn ? FMath::Sin(T * 60.f) * 1.5f : 0.f), 0.f, 4.f));
	// red = the roof comes down, green = held
	if (L.Placing > 0.f) L.Zone->SetRelativeLocation(FVector(L.SpotMachineX + 60.f, -235.f, FloorZ + 104.f));
	if (UMaterialInstanceDynamic* M = Cast<UMaterialInstanceDynamic>(L.Zone->GetMaterial(0))) M->SetVectorParameterValue(TEXT("Color"), bWarn ? FLinearColor(1.f, 0.05f, 0.02f, 0.34f + 0.24f * L.Peril()) : FLinearColor(0.10f, 1.f, 0.22f, 0.40f * FMath::Min(1.f, L.Placing / PlaceTime * 1.6f)));
	// loose rocks sink out of the roof until the arch pushes them back
	for (int32 K = 0; K < 3; ++K)
	{
		static const float RX[] = { 18.f, 66.f, 116.f }, RS[] = { 0.52f, 0.66f, 0.50f };
		const bool bBack = L.Placing > 0.f && L.Stuck <= 0.f && L.SteelNum > 0;
		L.Loose[K]->SetVisibility(bWarn || (bBack && Lift < 0.98f));
		if (bWarn) L.PileOut = 0.f;
		const float Sink = bWarn ? 10.f + 40.f * L.Peril() * (K == 1 ? 1.f : 0.8f) : 34.f * (1.f - Lift) - 18.f;
		L.Loose[K]->SetRelativeLocation(FVector(L.SpotMachineX + RX[K] + (bWarn ? 2.2f * FMath::Sin(T * 55.f + K * 2.f) : 0.f), 6.f, FloorZ + 208.f - Sink));
		L.Loose[K]->SetRelativeRotation(FRotator(40.f * K + (bWarn ? 6.f * FMath::Sin(T * 31.f + K) : 0.f), 70.f * K, 0.f)); L.Loose[K]->SetRelativeScale3D(FVector(RS[K]));
	}
	const float Open = FMath::Clamp(L.DangerTime / 0.2f, 0.f, 1.f);
	L.Crack->SetRelativeScale3D(FVector(0.6f + 0.6f * Open, 1.f, 1.f));

	L.PileOut = FMath::Max(0.f, L.PileOut - Dt);
	const float PileUp = L.Stuck > 0.f ? FMath::Clamp((Set().StuckTime - L.Stuck - 0.18f) / 0.18f, 0.f, 1.f) * 1.35f * (1.f - 0.5f * FMath::Clamp((Set().StuckTime - L.Stuck - 1.2f) / 1.f, 0.f, 1.f)) : L.PileOut / 0.35f * 0.65f;
	L.Pile->SetVisibility(PileUp > 0.02f);
	L.Pile->SetRelativeLocation(FVector(Face - 62.f, MachineY + 62.f, FloorZ - 4.f));
	L.Pile->SetRelativeScale3D(FVector(1.05f, 0.9f, FMath::Max(PileUp, 0.02f)));

	if (Phase != ETunnelPhase::Play) return;
	L.DustIn -= Dt; L.PebbleIn -= Dt;
	if (Dig > 0.4f && L.DustIn <= 0.f)
	{
		L.DustIn = 0.05f;
		const FVector At(Face - 8.f, MachineY + 50.f, FloorZ + 70.f + 40.f * FMath::Sin(L.ArmPhase));
		Chunks(I, At, FVector(8.f, 25.f, 24.f), 1, 95.f, -210.f, 0.16f, 0.6f);
		Dust(I, At + FVector(-10.f, 60.f, -30.f), 24.f, 1, 62.f, 0.6f, 0.36f, TDDust);
		Dust(I, FVector(BodyX - 95.f, MachineY + 60.f, FloorZ + 14.f), 10.f, 1, 46.f, 0.5f, 0.34f, TDDust);
		if (L.BoostNow > 0.4f) Dust(I, FVector(BodyX - 92.f, MachineY + 30.f, FloorZ + 138.f), 5.f, 2, 20.f + 13.f * L.BoostNow, 0.26f, 0.95f, Rnd.FRand() < 0.5f ? FLinearColor(1.f, 0.55f, 0.05f) : FLinearColor(1.f, 0.16f, 0.02f));
	}
	if (bWarn && L.PebbleIn <= 0.f)
	{
		L.PebbleIn = FMath::Lerp(0.09f, 0.04f, FMath::Clamp(L.Peril(), 0.f, 1.f));
		Chunks(I, FVector(L.SpotMachineX + 60.f, -30.f, FloorZ + 196.f), FVector(100.f, 50.f, 4.f), 1, 0.f, 15.f, Rnd.FRandRange(0.10f, 0.2f), 0.9f);
	}
}

void ADoborokuTunnelDig::Chunks(int32 Lane, const FVector& At, const FVector& Spread, int32 N, float Up, float Side, float Size, float Life)
{
	if (bQuiet) return;
	for (int32 K = 0; K < N; ++K)
	{
		FChunk& C = ChunkPool[NextChunk++ % ChunkPool.Num()];
		C.Lane = Lane;
		C.C->SetRelativeLocation(FVector(-Lanes[Lane].Scroll, 0.f, LaneZ(Lane)) + At + FVector(Rnd.FRandRange(-1.f, 1.f) * Spread.X, Rnd.FRandRange(-1.f, 1.f) * Spread.Y, Rnd.FRandRange(-1.f, 1.f) * Spread.Z));
		C.C->SetRelativeScale3D(FVector(Size * Rnd.FRandRange(0.6f, 1.3f)));
		C.V = FVector(Side * Rnd.FRandRange(0.3f, 1.2f) * (Side > 0.f && Side < 100.f && Rnd.FRand() < 0.5f ? -1.f : 1.f), Rnd.FRandRange(-40.f, 60.f), Up * Rnd.FRandRange(0.4f, 1.3f));
		C.Spin = FRotator(Rnd.FRandRange(-400.f, 400.f), Rnd.FRandRange(-400.f, 400.f), 0.f);
		C.Life = Life * Rnd.FRandRange(0.8f, 1.2f);
		C.Floor = LaneZ(Lane) + FloorZ + 8.f;
		C.C->SetVisibility(true);
	}
}

void ADoborokuTunnelDig::Dust(int32 Lane, const FVector& At, float Spread, int32 N, float Size, float Life, float Alpha, const FLinearColor& Col)
{
	if (bQuiet) return;
	for (int32 K = 0; K < N; ++K)
	{
		FPuff& P = PuffPool[NextPuff++ % PuffPool.Num()];
		P.Lane = Lane;
		P.C->SetRelativeLocation(FVector(-Lanes[Lane].Scroll, 0.f, LaneZ(Lane)) + At + FVector(Rnd.FRandRange(-Spread, Spread), Rnd.FRandRange(0.f, 20.f), Rnd.FRandRange(-0.45f, 0.45f) * Spread));
		P.V = FVector(Rnd.FRandRange(-40.f, 25.f), 0.f, Rnd.FRandRange(8.f, 40.f));
		P.Age = 0.f; P.Life = Life * Rnd.FRandRange(0.8f, 1.2f); P.Size = Size * Rnd.FRandRange(0.75f, 1.25f); P.Alpha = Alpha; P.Col = Col * Rnd.FRandRange(0.8f, 1.15f);
		P.C->SetVisibility(true);
	}
}

void ADoborokuTunnelDig::StepBits(float Dt)
{
	// stones and dust stay where they are in the tunnel while its picture moves on
	static float Was[4] = {};
	float Run[4];
	for (int32 I = 0; I < 4; ++I) { Run[I] = Lanes[I].Scroll - Was[I]; Was[I] = Lanes[I].Scroll; if (FMath::Abs(Run[I]) > 300.f) Run[I] = 0.f; }
	for (FChunk& C : ChunkPool)
	{
		if (C.Life <= 0.f) continue;
		C.Life -= Dt;
		if (C.Life <= 0.f) { C.C->SetVisibility(false); continue; }
		C.V.Z -= 980.f * Dt;
		FVector P = C.C->GetRelativeLocation() + C.V * Dt - FVector(Run[C.Lane], 0.f, 0.f);
		if (P.Z < C.Floor) { P.Z = C.Floor; C.V = FVector(C.V.X * 0.5f, C.V.Y * 0.5f, -C.V.Z * 0.3f); C.Spin = C.Spin * 0.5f; }
		C.C->SetRelativeLocation(P);
		C.C->AddRelativeRotation(C.Spin * Dt);
		if (C.Life < 0.2f) C.C->SetRelativeScale3D(C.C->GetRelativeScale3D() * FMath::Max(0.f, 1.f - Dt * 9.f));
	}
	for (FPuff& P : PuffPool)
	{
		if (P.Age >= P.Life) continue;
		P.Age += Dt;
		if (P.Age >= P.Life) { P.C->SetVisibility(false); continue; }
		const float A = P.Age / P.Life, S = P.Size * (0.6f + 1.1f * FMath::Sqrt(A)) / 100.f;
		P.C->AddRelativeLocation(P.V * Dt - FVector(Run[P.Lane], 0.f, 0.f));
		P.C->SetRelativeScale3D(FVector(S, S, 1.f));
		if (P.M) P.M->SetVectorParameterValue(TEXT("Color"), FLinearColor(P.Col.R, P.Col.G, P.Col.B, P.Alpha * FMath::Min(1.f, A * 9.f) * FMath::Square(1.f - A)));
	}
}

/** The result screen of the pipe game, filled in here: the fourth game ends like the other three. */
void ADoborokuTunnelDig::ShowResult()
{
	APlayerController* PC = GetWorld()->GetFirstPlayerController();
	UClass* Cl = LoadClass<UUserWidget>(nullptr, TEXT("/Game/MiniGames/PipeCleaner/UI/WBP_PipeCleanerResult.WBP_PipeCleanerResult_C"));
	if (!PC || !Cl) return;
	ResultScreen = CreateWidget<UUserWidget>(PC, Cl);
	ResultScreen->AddToViewport(600);
	TArray<int32> Order = { 0, 1, 2, 3 };
	Order.StableSort([this](int32 A, int32 B) { return Lanes[A].Rank < Lanes[B].Rank; });
	auto Find = [this](const TCHAR* F, int32 R) { return ResultScreen->GetWidgetFromName(*FString(F).Replace(TEXT("#"), *FString::FromInt(R))); };
	auto Say = [](UWidget* W, const FString& S)
	{
		if (UTextBlock* A = Cast<UTextBlock>(W)) A->SetText(FText::FromString(S));
		if (URichTextBlock* B = Cast<URichTextBlock>(W)) B->SetText(FText::FromString(S));
	};
	for (int32 R = 0; R < 4; ++R)
	{
		const FTunnelLane& L = Lanes[Order[R]];
		const FString N = FString::Printf(TEXT("T_Result_Name_%dP"), Order[R] + 1);
		if (UImage* Im = Cast<UImage>(Find(TEXT("Img_Name#"), R))) if (UTexture2D* T = LoadObject<UTexture2D>(nullptr, *FString::Printf(TEXT("/Game/UI/Minigame/%s.%s"), *N, *N))) Im->SetBrushFromTexture(T);
		if (UWidget* W = Find(TEXT("Img_CPU#"), R)) { W->SetRenderOpacity(1.f); W->SetVisibility(L.bHuman ? ESlateVisibility::Collapsed : ESlateVisibility::HitTestInvisible); }
		if (UWidget* W = Find(TEXT("Img_Lot#"), R)) W->SetVisibility(L.bByLot ? ESlateVisibility::HitTestInvisible : ESlateVisibility::Collapsed);
		Say(Find(TEXT("Txt_Rank#"), R), FString::FromInt(L.Rank));
		Say(Find(TEXT("Txt_Score#"), R), L.DoneAt >= 0.f ? FString::Printf(TEXT("%d.%d秒"), FMath::FloorToInt(L.DoneAt), FMath::FloorToInt(L.DoneAt * 10.f) % 10) : FString::Printf(TEXT("%d.%dm"), FMath::RoundToInt(L.Metres * 10.f) / 10, FMath::RoundToInt(L.Metres * 10.f) % 10));
	}
	Say(ResultScreen->GetWidgetFromName(TEXT("Txt_Trivia")), TEXT("本物の トンネルも、ほったら すぐに コンクリートや 鉄の わくで ささえながら すすむよ。"));
	UDoborokuMinigameResultShow::Attach(ResultScreen, false);
	if (KeyTest || bAuto) ResultScreen->WidgetTree->ForEachWidget([](UWidget* W) { UE_LOG(LogTemp, Display, TEXT("TunnelDig result widget %s %s"), *W->GetName(), *W->GetClass()->GetName()); });
}

// ----------------------------------------------------------------------------------------------------------------- HUD

void UDoborokuTunnelHud::NativeConstruct()
{
	Super::NativeConstruct();
	Font = LoadObject<UFont>(nullptr, TEXT("/Game/Doboroku/UI/Fonts/F_BIZUDGothicB.F_BIZUDGothicB"));
	HowTo = LoadObject<UTexture2D>(nullptr, *(TDDir + TEXT("T_TunnelDigIntro.T_TunnelDigIntro")));
	Art.Reset();
	for (const TCHAR* N : { TEXT("T_HUD_TimeRemain"), TEXT("T_Pop_Face1P"), TEXT("T_Pop_Face2P"), TEXT("T_Pop_Face3P"), TEXT("T_Pop_Face4P"), TEXT("T_Race_Start"), TEXT("T_Pop_Finish"), TEXT("T_Pop_Count1"), TEXT("T_Pop_Count2"), TEXT("T_Pop_Count3"), TEXT("T_Pop_Tape") })
		Art.Add(LoadObject<UTexture2D>(nullptr, *FString::Printf(TEXT("/Game/UI/Minigame/%s.%s"), N, N)));
	SetVisibility(ESlateVisibility::HitTestInvisible);
}

int32 UDoborokuTunnelHud::NativePaint(const FPaintArgs& Args, const FGeometry& Geo, const FSlateRect& Cull, FSlateWindowElementList& Out, int32 Layer, const FWidgetStyle& Style, bool bEnabled) const
{
	Layer = Super::NativePaint(Args, Geo, Cull, Out, Layer, Style, bEnabled);
	const ADoborokuTunnelDig* G = Game.Get();
	APlayerController* PC = GetOwningPlayer();
	int32 VX = 0, VY = 0;
	if (PC) PC->GetViewportSize(VX, VY);
	if (!G || VX <= 0 || VY <= 0) return Layer;
	const FVector2D Size = Geo.GetLocalSize();
	const float U = FMath::Min(Size.X / 1920.f, Size.Y / 1080.f);      // everything is measured on a 1920 x 1080 picture
	const float Now = G->GetWorld()->GetTimeSeconds();
	int32 L = Layer + 1;

	auto At = [&](float X, float Z) { FVector2D S(0, 0); PC->ProjectWorldLocationToScreen(FVector(X, 0, Z), S, false); return FVector2D(S.X / VX * Size.X, S.Y / VY * Size.Y); };
	auto Box = [&](const FVector2D& C, float W, float H, const FLinearColor& Fill, const FLinearColor& Line, float LineW, float Round)
	{
		// brushes must outlive the frame
		static TMap<uint32, TUniquePtr<FSlateRoundedBoxBrush>> Brushes;
		const uint32 Key = HashCombine(HashCombine(GetTypeHash(Fill), GetTypeHash(Line)), HashCombine(GetTypeHash(FMath::RoundToInt(LineW * 8)), GetTypeHash(FMath::RoundToInt(Round * 8))));
		TUniquePtr<FSlateRoundedBoxBrush>& B = Brushes.FindOrAdd(Key);
		if (!B.IsValid()) B = MakeUnique<FSlateRoundedBoxBrush>(Fill, Round, Line, LineW);
		FSlateDrawElement::MakeBox(Out, L++, Geo.ToPaintGeometry(FVector2f(W, H), FSlateLayoutTransform(FVector2f(C.X - W / 2, C.Y - H / 2))), B.Get(), ESlateDrawEffect::None, B->GetTint(Style));
	};
	const TSharedRef<FSlateFontMeasure> Measure = FSlateApplication::Get().GetRenderer()->GetFontMeasureService();
	auto Text = [&](const FVector2D& C, const FString& S, float Px, const FLinearColor& Col, float Edge = 0.f, const FLinearColor& EdgeCol = TDNavy, float Align = 0.5f)
	{
		FSlateFontInfo F = Font ? FSlateFontInfo(Font, Px * 0.75f, TEXT("Bold")) : FCoreStyle::GetDefaultFontStyle("Bold", Px * 0.75f);
		const FVector2D M = Measure->Measure(S, F);
		auto Pass = [&](float Width, const FLinearColor& Rim, const FLinearColor& Fill)
		{
			F.OutlineSettings = FFontOutlineSettings(FMath::Max(1, FMath::RoundToInt(Width)), Rim);
			FSlateDrawElement::MakeText(Out, L++, Geo.ToPaintGeometry(FVector2f(M), FSlateLayoutTransform(FVector2f(C.X - M.X * Align, C.Y - M.Y / 2))), S, F, ESlateDrawEffect::None, Fill);
		};
		if (Edge > 3.5f * U)      // the calls ("held it!", "speed up!"): white rim, coloured rim, fat face, like the painted signs
		{
			Pass(Edge + 4.5f * U, FLinearColor::White, FLinearColor::White);
			Pass(Edge + 1.5f * U, EdgeCol, EdgeCol);
			Pass(1.5f * U, Col, Col);
		}
		else Pass(Edge, Edge > 0.f ? EdgeCol : Col, Col);
		return M.X;
	};
	enum { ArtClock, ArtFace, ArtStart = 5, ArtFinish, ArtCount, ArtTape = 10 };
	auto Pic = [&](int32 Index, const FVector2D& C, float W, float H)
	{
		if (!Art.IsValidIndex(Index) || !Art[Index]) return;
		static TMap<int32, FSlateBrush> Brushes;   // brushes must outlive the frame
		if (Brushes.Num() == 0) Brushes.Reserve(32);
		FSlateBrush& B = Brushes.FindOrAdd(Index);
		if (B.GetResourceObject() != Art[Index]) { B.SetResourceObject(Art[Index]); B.DrawAs = ESlateBrushDrawType::Image; }
		FSlateDrawElement::MakeBox(Out, L++, Geo.ToPaintGeometry(FVector2f(W, H), FSlateLayoutTransform(FVector2f(C.X - W / 2, C.Y - H / 2))), &B);
	};
	const FLinearColor White(1, 1, 1), Cream(1.f, 0.93f, 0.76f), Orange(0.90f, 0.36f, 0.02f), Red(0.75f, 0.02f, 0.02f), Green(0.02f, 0.36f, 0.08f), Gold(1.f, 0.72f, 0.05f);
	auto Cap = [&](const FVector2D& C, bool bDig, bool bKeys, float R)
	{
		const FLinearColor Col = bDig ? Green : Red;
		if (bKeys) { const float W = R * (bDig ? 4.3f : 3.5f); Box(C, W, R * 1.7f, Col, White, 5.f * U, 14.f * U); Text(C, bDig ? TEXT("スペース") : TEXT("Enter"), R * (bDig ? 0.86f : 1.0f), White); return W; }
		Box(C, R * 2, R * 2, Col, White, 6.f * U, R); Text(C, bDig ? TEXT("Ａ") : TEXT("Ｂ"), R * 1.35f, White); return R * 2;
	};

	// the bars above and below the four tunnels
	const float Top = At(0, 1200.f).Y, Bottom = At(0, 0.f).Y;
	Box(FVector2D(Size.X / 2, Top / 2 - 10 * U), Size.X + 40 * U, Top + 20 * U, TDNavy, TDNavy, 0.f, 0.f);
	if (Bottom < Size.Y) Box(FVector2D(Size.X / 2, (Bottom + Size.Y) / 2 + 10 * U), Size.X + 40 * U, Size.Y - Bottom + 20 * U, TDNavy, TDNavy, 0.f, 0.f);
	const float LanePx = (Bottom - Top) / 4;
	const bool bPlay = G->Phase == ETunnelPhase::Play;
	for (int32 I = 0; I < 4; ++I)
	{
		const FTunnelLane& P = G->Lanes[I];
		const float CY = Top + LanePx * (I + 0.5f);
		if (I) Box(FVector2D(Size.X / 2, Top + LanePx * I), Size.X + 20 * U, 7 * U, White, White, 0.f, 0.f);
		// lines of wind when it is fast
		const float ZL = ADoborokuTunnelDig::LaneZ(I);
		if (bPlay && P.DoneAt < 0.f)
			for (int32 K = 0; K < 4 + 3 * P.Boost; ++K)
			{
				const float A = P.Speed * (0.05f + 0.06f * P.BoostNow); if (A < 0.02f) break;
				FRandomStream R(K * 131 + I * 17);
				const float Len = (120.f + 200.f * R.FRand()) * (1.f + 0.3f * P.BoostNow), Run = Now * (1500.f + 700.f * R.FRand());
				const FVector2D S = At(2500.f - FMath::Fmod(Run + 3000.f * R.FRand(), 2900.f), ZL + 60.f + 176.f * R.FRand());
				Box(S, Len * U, 4 * U, FLinearColor(1.f, 1.f, 1.f, FMath::RoundToFloat(A * 20.f) / 20.f), FLinearColor(1, 1, 1, 0), 0.f, 2 * U);
			}
		// name, metres
		const FVector2D C(100 * U, CY);
		const FLinearColor Rim(0.035f, 0.005f, 0.002f);
		Box(C + FVector2D(0, 3 * U), 180 * U, LanePx - 24 * U, Rim, Rim, 0.f, 26 * U);
		Box(C, 168 * U, LanePx - 36 * U, TDPaint[I], White, 4 * U, 21 * U);
		Box(C + FVector2D(0, -LanePx * 0.5f + 29 * U), 128 * U, 7 * U, FLinearColor(1.f, 1.f, 1.f, 0.45f), White, 0.f, 3.5f * U);   // gloss, like the plates of the other minigames
		Pic(ArtFace + I, C + FVector2D(-41 * U, -LanePx * 0.235f), 74 * U, 74 * U);
		Text(C + FVector2D(37 * U, -LanePx * 0.235f), FString::Printf(TEXT("%dP"), I + 1), 48 * U, White, 3 * U);
		// no place here (user 2026-12-24): the bar at the top shows where everybody is, the places are for the result
		Text(C + FVector2D(0, 6 * U), P.bHuman ? (G->Humans > 1 ? TEXT("プレイヤー") : TEXT("あなた")) : TEXT("CPU"), 28 * U, White, 2 * U);
		Text(C + FVector2D(0, LanePx * 0.28f), FString::Printf(TEXT("%dm"), FMath::FloorToInt(P.Metres)), 40 * U, White, 3 * U);

		const float Z = ZL + 144.f, Face = ADoborokuTunnelDig::FaceX(P.Metres) - P.Scroll;
		const FVector2D Side = At(Face + 130.f, Z);
		const bool bKeys = P.Device == -1;
		if (bPlay && P.bDanger && P.Taught >= Set().TeachTimes) {}                                   // from the second time on: only the red light and the rocks
		else if (bPlay && P.bDanger)
		{
			const float Beat = 1.f + 0.13f * FMath::Abs(FMath::Sin(Now * 9.f));
			if (P.bHuman)
			{
				const float W = Cap(Side, false, bKeys, 58 * U * Beat);
				Text(Side + FVector2D(W / 2 + 26 * U, 0), TEXT("ささえて！"), 50 * U, White, 6 * U, FLinearColor(0.35f, 0.f, 0.f), 0.f);
				// the time that is left before the rocks fall
				const float BW = 330 * U, LeftPart = 1.f - P.Peril(); const FVector2D B0(Side.X - W / 2, Side.Y + 78 * U);
				Box(B0 + FVector2D(BW / 2, 0), BW, 20 * U, FLinearColor(0.05f, 0.02f, 0.01f), White, 3 * U, 10 * U);
				if (LeftPart > 0.05f) Box(B0 + FVector2D(BW * LeftPart / 2, 0), BW * LeftPart - 6 * U, 13 * U, LeftPart > 0.45f ? Gold : FLinearColor(1.f, 0.10f, 0.04f), White, 0.f, 6 * U);
			}
			else Text(Side, TEXT("！"), 84 * U * Beat, Gold, 6 * U, Red);
		}
		else if (bPlay && P.Stuck > 0.f) Text(Side + FVector2D(20 * U, 0), TEXT("くずれた！"), 50 * U, White, 5 * U, Red);
		else if (bPlay && P.Early > 0.f && P.bHuman) Text(Side + FVector2D(60 * U, 0), TEXT("まだ だいじょうぶ"), 38 * U, White, 4 * U);
		else if (bPlay && P.bHuman && P.DoneAt < 0.f && P.Placing <= 0.f && P.BoostShow <= 0.f && (G->PlayTime < 4.f || P.Speed < 0.1f))
		{
			const float W = Cap(Side, true, bKeys, (44 + 5 * FMath::Abs(FMath::Sin(Now * 14.f))) * U);
			Text(Side + FVector2D(W / 2 + 22 * U, 0), TEXT("れんだ！"), 42 * U, White, 4 * U, TDNavy, 0.f);
		}
		if (bPlay && P.Placing > 0.f) Text(Side + FVector2D(60 * U, 0), P.Stuck > 0.f ? TEXT("") : TEXT("ささえた！"), 54 * U, FLinearColor(0.35f, 0.95f, 0.10f), 5 * U, FLinearColor(0.035f, 0.005f, 0.002f));
		else if (bPlay && P.BoostShow > 0.f && P.DoneAt < 0.f) { const float In = FMath::Min(1.f, (1.3f - P.BoostShow) * 7.f); Text(Side + FVector2D(20 * U, 0), P.Boost >= Set().BoostMax ? FString(TEXT("さいこう スピード！")) : TEXT("スピード アップ") + FString::ChrN(FMath::Clamp(P.Boost, 1, 3), TEXT('！')), (30 + 22 * In) * U, Gold, 6 * U, FLinearColor(0.035f, 0.005f, 0.002f), 0.f); }
		// the goal: a sign on the gate, and what the people of the town say
		const float Gate = ADoborokuTunnelDig::ExitX + 300.f - P.Scroll;
		if (G->Phase >= ETunnelPhase::Play && G->Phase != ETunnelPhase::Result && Gate < 2.f * G->ViewHalf + 100.f)
		{
			if (!P.Folk.IsEmpty() && P.DoneAt >= 0.f && G->PlayTime - P.DoneAt + (bPlay ? 0.f : G->PhaseTime) > 0.9f)
			{
				const FVector2D T = At(Gate + 196.f, ZL + 236.f);
				Box(T + FVector2D(-6 * U, 28 * U), 20 * U, 20 * U, White, White, 0.f, 10 * U); Box(T, 244 * U, 50 * U, White, TDNavy, 3 * U, 26 * U); Text(T, TEXT("つながった！"), 34 * U, TDNavy);
			}
		}
		if (P.DoneAt >= 0.f && bPlay) { Text(At(980.f, Z + 30.f), TEXT("かいつう！"), 76 * U, Gold, 7 * U, Red); Text(At(980.f, Z - 48.f), FString::Printf(TEXT("%.1f びょう"), FMath::FloorToInt(P.DoneAt * 10.f) / 10.f), 38 * U, White, 4 * U); }
	}

	// the bar on top: the time and the way of all four to the exit
	{
		const float BY = FMath::Max(Top - 70 * U, Top * 0.5f);       // the middle of the bar on a 16:9 picture
		const float Left = FMath::Max(0.f, ADoborokuTunnelDig::GameSeconds() - G->PlayTime);
		const bool bHurry = bPlay && Left < 10.f;
		for (float X = 0.f; X < Size.X; X += 960 * U) Pic(ArtTape, FVector2D(X + 480 * U, Top - 7 * U), 960 * U, 14 * U);
		const float CW = 339 * U, CH = 120 * U; const FVector2D Clock(24 * U + CW / 2, BY - 4 * U);
		Pic(ArtClock, Clock, CW, CH);
		Text(Clock + FVector2D(31.5f * U, -2 * U), FString::FromInt(FMath::CeilToInt(Left)), (bHurry ? 50 + 8 * FMath::Abs(FMath::Sin(Now * 6.f)) : 48) * U, bHurry ? FLinearColor(0.80f, 0.02f, 0.02f) : FLinearColor(0.023f, 0.014f, 0.008f));
		const float X0 = 540 * U, X1 = 1700 * U;
		for (int32 I = 0; I < 4; ++I)
		{
			const FTunnelLane& P = G->Lanes[I];
			const float Y = BY + (I - 1.5f) * 30 * U, X = FMath::Lerp(X0, X1, P.Metres / ADoborokuTunnelDig::Length);
			Box(FVector2D((X0 + X1) / 2, Y), X1 - X0, 16 * U, FLinearColor(0.10f, 0.055f, 0.03f), White, 1.5f * U, 8 * U);
			if (X > X0 + 10 * U) Box(FVector2D((X0 + X) / 2, Y), X - X0, 13 * U, TDPaint[I], TDPaint[I], 0.f, 6 * U);
		}
		for (int32 I = 0; I < 4; ++I)      // the faces last: they are a little higher than their line
		{
			const FTunnelLane& P = G->Lanes[I];
			const FVector2D C(FMath::Lerp(X0, X1, P.Metres / ADoborokuTunnelDig::Length), BY + (I - 1.5f) * 30 * U);
			const float R = 38 * U;
			if (P.bDanger && FMath::Frac(Now * 5.f) < 0.5f) Box(C, R + 8 * U, R + 8 * U, Red, Red, 0.f, R / 2 + 4 * U);
			Pic(ArtFace + I, C, R, R);
		}
		for (int32 R = 0; R < 8; ++R) for (int32 K = 0; K < 2; ++K) Box(FVector2D(X1 + (20 + K * 14) * U, BY + (R - 3.5f) * 14 * U), 14 * U, 14 * U, (R + K) % 2 ? White : FLinearColor(0, 0, 0), White, 0.f, 0.f);
		Text(FVector2D(X1 + 58 * U, BY), TEXT("出口"), 42 * U, White, 0, TDNavy, 0.f);
	}

	const FVector2D Mid(Size.X / 2, (Top + Bottom) / 2);
	if (G->Phase == ETunnelPhase::Count || (bPlay && G->PlayTime < 0.8f))
	{
		const int32 N = 3 - FMath::FloorToInt(G->PhaseTime);
		if (bPlay) Pic(ArtStart, Mid, 960 * U, 254 * U);
		else { const float S = (430 - 110 * FMath::Frac(G->PhaseTime)) * U; Pic(ArtCount + FMath::Clamp(N, 1, 3) - 1, Mid, S, S); }
	}
	if (G->Phase == ETunnelPhase::Over) Pic(ArtFinish, Mid, 1150 * U, 360 * U);
	if (G->Phase == ETunnelPhase::Join)
	{
		Box(Mid, 1240 * U, 720 * U, Cream, Orange, 8 * U, 36 * U);
		auto Y = [&](float V) { return Mid.Y + V * U; };
		Text(FVector2D(Mid.X, Y(-305)), TEXT("トンネルほり しょうぶ！"), 78 * U, Orange);
		Text(FVector2D(Mid.X, Y(-205)), TEXT("あそぶ人は 自分の ボタンを おしてね"), 42 * U, TDNavy);
		Text(FVector2D(Mid.X, Y(-125)), TEXT("キーボード： スペース　　　コントローラー： Ａ"), 40 * U, Green);
		for (int32 I = 0; I < 4; ++I)
		{
			const FTunnelLane& P = G->Lanes[I];
			const FVector2D C(Mid.X + (-435 + 290 * I) * U, Y(35));
			Box(C, 262 * U, 112 * U, P.bHuman ? TDPaint[I] : FLinearColor(0.45f, 0.42f, 0.38f), White, 5 * U, 20 * U);
			Text(C + FVector2D(0, -22 * U), FString::Printf(TEXT("%dP"), I + 1), 42 * U, White, 3 * U);
			Text(C + FVector2D(0, 26 * U), !P.bHuman ? TEXT("CPU") : P.Device == -1 ? TEXT("キーボード") : TEXT("コントローラー"), 28 * U, White, 2 * U);
		}
		static const TCHAR* const Lv[] = { TEXT("やさしい"), TEXT("ふつう"), TEXT("つよい") };
		Text(FVector2D(Mid.X, Y(170)), FString::Printf(TEXT("CPUの つよさ　←　%s　→"), Lv[G->CpuLevel]), 38 * U, TDNavy);
		const bool bBlink = FMath::Frac(Now * 0.9f) < 0.72f;
		if (bBlink) Text(FVector2D(Mid.X, Y(280)), G->Humans == 0 ? TEXT("あそぶ人は スペース か Ａ を おしてね") : TEXT("1P が もういちど おすと つぎへ"), 48 * U, Orange);
	}
	if (G->Phase == ETunnelPhase::HowTo && HowTo)
	{
		// the picture keeps its shape; the rest of the window is filled with a soft colour
		const float W = FMath::Min(Size.X, Size.Y * 16.f / 9.f), H = W * 9.f / 16.f;
		Box(Size / 2, Size.X + 40, Size.Y + 40, FLinearColor(0.42f, 0.24f, 0.11f), Orange, 0.f, 0.f);
		static FSlateBrush B; B.SetResourceObject(HowTo); B.DrawAs = ESlateBrushDrawType::Image;
		FSlateDrawElement::MakeBox(Out, L++, Geo.ToPaintGeometry(FVector2f(W, H), FSlateLayoutTransform(FVector2f((Size.X - W) / 2, (Size.Y - H) / 2))), &B);
		if (const int32 Secs = FMath::RoundToInt(ADoborokuTunnelDig::GameSeconds()); Secs != 45)   // the picture says 45
			L = DoborokuMinigameSetup::PaintNumber(Out, L, Geo.MakeChild(FVector2f(W, H), FSlateLayoutTransform(FVector2f((Size.X - W) / 2, (Size.Y - H) / 2))), FBox2f(FVector2f(0.8435f, 0.7375f), FVector2f(0.8690f, 0.7680f)),
				FLinearColor::White, FLinearColor::FromSRGBColor(FColor(230, 90, 0)), Secs) + 1;
	}
	return L;
}
