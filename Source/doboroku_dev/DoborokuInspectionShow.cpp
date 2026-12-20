#include "DoborokuInspectionShow.h"
#include "DoborokuGameLibrary.h"
#include "DoborokuReflection.h"
#include "DoborokuShowArbiter.h"
#include "Blueprint/UserWidget.h"
#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "Blueprint/WidgetTree.h"
#include "Components/CanvasPanel.h"
#include "Components/CanvasPanelSlot.h"
#include "Components/Image.h"
#include "Engine/Texture2D.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/World.h"
#include "GameFramework/GameStateBase.h"
#include "GameFramework/PlayerController.h"
#include "Kismet/GameplayStatics.h"
#include "Materials/MaterialInstanceDynamic.h"

namespace
{
	float InspEase(float T) { T = FMath::Clamp(T, 0.f, 1.f); return T * T * (3.f - 2.f * T); }
}

TSharedRef<SWidget> UDoborokuInspectorPortrait::RebuildWidget()
{
	if (WidgetTree && !WidgetTree->RootWidget)
	{
		UCanvasPanel* Canvas = WidgetTree->ConstructWidget<UCanvasPanel>(UCanvasPanel::StaticClass(), TEXT("Canvas"));
		Img = WidgetTree->ConstructWidget<UImage>(UImage::StaticClass(), TEXT("Inspector"));
		if (Texture) Img->SetBrushFromTexture(Texture, false);
		Img->SetVisibility(ESlateVisibility::HitTestInvisible);
		Img->SetRenderTransformPivot(FVector2D(0.5f, 1.f));
		Img->SetRenderOpacity(0.f);
		if (UCanvasPanelSlot* CS = Canvas->AddChildToCanvas(Img))
		{
			CS->SetAnchors(FAnchors(0.f, 1.f));
			CS->SetAlignment(FVector2D(0.f, 1.f));
			CS->SetPosition(FVector2D(28.f, 0.f));
			CS->SetSize(FVector2D(Height * 0.75f, Height));
		}
		Canvas->SetVisibility(ESlateVisibility::HitTestInvisible);
		WidgetTree->RootWidget = Canvas;
	}
	return Super::RebuildWidget();
}

void UDoborokuInspectorPortrait::NativeTick(const FGeometry& MyGeometry, float InDeltaTime)
{
	Super::NativeTick(MyGeometry, InDeltaTime);
	if (!Img) return;
	Age += InDeltaTime;
	PopAge += InDeltaTime;
	// slide in from the left with a small overshoot
	const float T = FMath::Clamp(Age / 0.45f, 0.f, 1.f);
	const float C = 1.70158f;
	const float Back = 1.f + (C + 1.f) * FMath::Pow(T - 1.f, 3) + C * FMath::Pow(T - 1.f, 2);
	const float Hop = PopAge < 0.35f ? FMath::Sin(PI * PopAge / 0.35f) : 0.f;
	Img->SetRenderTranslation(FVector2D(-(1.f - Back) * Height * 0.9f, -Hop * 18.f));
	Img->SetRenderScale(FVector2D(1.f + Hop * 0.04f, 1.f + Hop * 0.04f));
	Img->SetRenderOpacity(FMath::Clamp(Age / 0.2f, 0.f, 1.f));
}

ADoborokuInspectionShow::ADoborokuInspectionShow()
{
	PrimaryActorTick.bCanEverTick = true;
	RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
}

void ADoborokuInspectionShow::BeginPlay()
{
	Super::BeginPlay();
	FActorSpawnParameters P;
	P.ObjectFlags |= RF_Transient;
	ViewCamera = GetWorld()->SpawnActor<ACameraActor>(ACameraActor::StaticClass(), GetActorLocation(), FRotator::ZeroRotator, P);
	if (ViewCamera) ViewCamera->GetCameraComponent()->bConstrainAspectRatio = false;
	SetBlocking(false);
}

void ADoborokuInspectionShow::EndPlay(const EEndPlayReason::Type Reason)
{
	HideMessage();
	HidePortrait();
	EndGlow();
	if (bQueued || bRunning) SetBlocking(false);
	DoborokuShows::Release(this);
	Super::EndPlay(Reason);
}

void ADoborokuInspectionShow::SetBlocking(bool bOn) const
{
	UObject* GS = GetWorld() ? GetWorld()->GetGameState() : nullptr;
	if (!GS) return;
	if (FBoolProperty* B = FindFProperty<FBoolProperty>(GS->GetClass(), TEXT("bInspectionEventBlocking")))
		B->SetPropertyValue_InContainer(GS, bOn);
}

void ADoborokuInspectionShow::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	DoborokuShows::TickBeforeGameState(this);
	const UObject* GS = GetWorld() ? GetWorld()->GetGameState() : nullptr;
	if (!GS) return;
	const int32 Count = DoborokuRefl::GetInt(GS, TEXT("InspectionCount"));
	if (!bHaveCount || Count < LastCount) { bHaveCount = true; LastCount = Count; }   // adopt (new game / level load)
	else if (Count > LastCount) { LastCount = Count; bQueued = true; }

	if (bRunning) { SetBlocking(true); TickShow(DeltaSeconds); return; }
	if (bQueued)
	{
		SetBlocking(true);   // another show ending may not clear it, but keep asserting while queued
		if (DoborokuShows::CanStart(this, GetWorld())) StartShow();
	}
}

void ADoborokuInspectionShow::StartShow()
{
	Order.Reset();
	for (int32 i = 0; i < Stops.Num(); ++i)
		if (Stops[i].Target && !Stops[i].Target->IsHidden()) Order.Add(i);
	APlayerController* PC = UGameplayStatics::GetPlayerController(this, 0);
	bQueued = false;
	if (!PC || !ViewCamera || Order.Num() == 0) { SetBlocking(false); return; }
	DoborokuShows::Acquire(this);
	bRunning = true;
	PreviousViewTarget = PC->GetViewTarget();
	const FDoborokuInspectionStop& S0 = Stops[Order[0]];
	ViewCamera->SetActorLocationAndRotation(S0.CameraLocation, S0.CameraRotation);
	PC->SetViewTargetWithBlend(ViewCamera, MoveTime, VTBlend_Cubic);
	ShowMessage(StartMessage, TEXT(""));
	ShowPortrait();
	StopIndex = 0;
	Phase = 0;
	PhaseTime = 0.f;
	FromLoc = S0.CameraLocation;   // the first move is the view-target blend itself
	FromRot = S0.CameraRotation;
}

void ADoborokuInspectionShow::BeginStop(int32 I)
{
	StopIndex = I;
	Phase = 0;
	PhaseTime = 0.f;
	if (ViewCamera) { FromLoc = ViewCamera->GetActorLocation(); FromRot = ViewCamera->GetActorRotation(); }
}

void ADoborokuInspectionShow::TickShow(float Dt)
{
	PhaseTime += Dt;
	const FDoborokuInspectionStop& S = Stops[Order[FMath::Clamp(StopIndex, 0, Order.Num() - 1)]];
	switch (Phase)
	{
	case 0:   // fly to the facility
	{
		const float A = InspEase(PhaseTime / FMath::Max(MoveTime, 0.01f));
		if (ViewCamera) ViewCamera->SetActorLocationAndRotation(FMath::Lerp(FromLoc, S.CameraLocation, A), FMath::Lerp(FromRot, S.CameraRotation, A));
		if (PhaseTime >= MoveTime)
		{
			Phase = 1; PhaseTime = 0.f;
			StartGlow(S);
			ShowMessage(S.Name, OkMessage);
			if (Portrait) Portrait->Pop();
		}
		break;
	}
	case 1:   // glow and "異常なし"
	{
		// quick flash up, hold, soft fade, with a light shimmer on top
		const float U = FMath::Clamp(PhaseTime / FMath::Max(HoldTime, 0.01f), 0.f, 1.f);
		const float Env = FMath::Min(1.f, U * 6.f) * (U > 0.7f ? 1.f - (U - 0.7f) / 0.3f : 1.f);
		Glow.Set(Env * (0.85f + 0.15f * FMath::Sin(PhaseTime * 14.f)), GlowStrength);
		if (PhaseTime >= HoldTime)
		{
			EndGlow();
			if (StopIndex + 1 < Order.Num()) BeginStop(StopIndex + 1);
			else { Phase = 2; PhaseTime = 0.f; ShowMessage(DoneMessage, PointsMessage); if (Portrait) Portrait->Pop(); }
		}
		break;
	}
	case 2:   // result
		if (PhaseTime >= DoneTime)
		{
			HideMessage();
			HidePortrait();
			APlayerController* PC = UGameplayStatics::GetPlayerController(this, 0);
			AActor* Back = PreviousViewTarget ? PreviousViewTarget.Get() : (PC ? PC->GetPawn() : nullptr);
			if (PC && Back) PC->SetViewTargetWithBlend(Back, BlendBackTime, VTBlend_Cubic);
			Phase = 3; PhaseTime = 0.f;
		}
		break;
	default:  // blend back
		if (PhaseTime >= BlendBackTime) EndShow();
		break;
	}
}

void ADoborokuInspectionShow::EndShow()
{
	HideMessage();
	HidePortrait();
	EndGlow();
	bRunning = false;
	SetBlocking(false);
	DoborokuShows::Release(this);
}

void ADoborokuInspectionShow::StartGlow(const FDoborokuInspectionStop& S)
{
	TArray<AActor*> Actors;
	if (S.Target) Actors.Add(S.Target);
	for (AActor* A : S.GlowActors) if (A) Actors.AddUnique(A);
	Glow.Begin(Actors, FLinearColor(0.1f, 0.65f, 1.f));
	ADoborokuSparkle::Burst(GetWorld(), Glow.Bounds(), 40, 750.f, FLinearColor(1.f, 0.6f, 0.08f), 1.5f, 1.0f);
}

void ADoborokuInspectionShow::EndGlow()
{
	Glow.End();
}

void ADoborokuInspectionShow::ShowMessage(const FString& Main, const FString& Sub)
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

void ADoborokuInspectionShow::HideMessage()
{
	if (MessageWidget) { MessageWidget->RemoveFromParent(); MessageWidget = nullptr; }
}

void ADoborokuInspectionShow::ShowPortrait()
{
	HidePortrait();
	APlayerController* PC = UGameplayStatics::GetPlayerController(this, 0);
	if (!PC || !InspectorTexture) return;
	Portrait = CreateWidget<UDoborokuInspectorPortrait>(PC, UDoborokuInspectorPortrait::StaticClass());
	if (!Portrait) return;
	Portrait->Texture = InspectorTexture;
	Portrait->Height = InspectorHeight;
	Portrait->AddToViewport(39);
}

void ADoborokuInspectionShow::HidePortrait()
{
	if (Portrait) { Portrait->RemoveFromParent(); Portrait = nullptr; }
}
