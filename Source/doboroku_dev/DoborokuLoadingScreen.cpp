#include "DoborokuLoadingScreen.h"

#include "Components/AudioComponent.h"
#include "ContentStreaming.h"
#include "Engine/Engine.h"
#include "Engine/Font.h"
#include "Engine/GameInstance.h"
#include "Engine/GameViewportClient.h"
#include "Engine/Texture2D.h"
#include "Engine/World.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/App.h"
#include "Misc/CommandLine.h"
#include "Misc/PackageName.h"
#include "Misc/App.h"
#include "MoviePlayer.h"
#include "PipelineStateCache.h"
#include "RenderingThread.h"
#include "UObject/UObjectIterator.h"
#include "Styling/CoreStyle.h"
#include "Widgets/Images/SImage.h"
#include "Widgets/Images/SThrobber.h"
#include "Widgets/Layout/SBorder.h"
#include "Widgets/Layout/SBox.h"
#include "Widgets/Layout/SScaleBox.h"
#include "Widgets/SOverlay.h"
#include "Widgets/SBoxPanel.h"
#include "Widgets/Text/STextBlock.h"
#if WITH_EDITOR
#include "TextureCompiler.h"
#endif

void UDoborokuLoadingScreen::Initialize(FSubsystemCollectionBase& Collection)
{
	Super::Initialize(Collection);
	if (GIsEditor || !FApp::CanEverRender() || FParse::Param(FCommandLine::Get(), TEXT("DoborokuNoLoadingScreen"))) return;
	Font = LoadObject<UFont>(nullptr, TEXT("/Game/Doboroku/UI/Fonts/F_BIZUDGothicB.F_BIZUDGothicB"));
	NextCard();
	ResultCard = LoadObject<UTexture2D>(nullptr, TEXT("/Game/Doboroku/UI/LoadingTips/T_Loading_Result.T_Loading_Result"));
	ResultBrush.SetResourceObject(ResultCard);
	ResultBrush.ImageSize = FVector2D(1920.f, 1080.f);
	ResultBrush.DrawAs = ESlateBrushDrawType::Image;
	PreLoadHandle = FCoreUObjectDelegates::PreLoadMapWithContext.AddUObject(this, &UDoborokuLoadingScreen::OnPreLoad);   // comes before OnPrepare
	if (IsMoviePlayerEnabled()) PrepareHandle = GetMoviePlayer()->OnPrepareLoadingScreen().AddUObject(this, &UDoborokuLoadingScreen::OnPrepare);
	LoadedHandle = FCoreUObjectDelegates::PostLoadMapWithWorld.AddUObject(this, &UDoborokuLoadingScreen::OnMapLoaded);
}

void UDoborokuLoadingScreen::Deinitialize()
{
	RemoveCover();
	if (PrepareHandle.IsValid() && IsMoviePlayerEnabled()) GetMoviePlayer()->OnPrepareLoadingScreen().Remove(PrepareHandle);
	FCoreUObjectDelegates::PreLoadMapWithContext.Remove(PreLoadHandle);
	FCoreUObjectDelegates::PostLoadMapWithWorld.Remove(LoadedHandle);
	Super::Deinitialize();
}

void UDoborokuLoadingScreen::OnPreLoad(const FWorldContext& Context, const FString& MapName)
{
	if (Context.OwningGameInstance == GetGameInstance()) bToResult = MapName.EndsWith(TEXT("/L_Result")) || MapName == TEXT("L_Result");
}

void UDoborokuLoadingScreen::NextCard()
{
	auto Path = [](int32 I) { return FString::Printf(TEXT("/Game/Doboroku/UI/LoadingTips/T_Tip_%02d"), I); };
	if (Deck.Num() == 0)
	{
		for (int32 I = 1; I <= MaxCards; ++I) if (FPackageName::DoesPackageExist(Path(I))) Deck.Add(I);
		for (int32 I = Deck.Num() - 1; I > 0; --I) Deck.Swap(I, FMath::RandRange(0, I));
		if (Deck.Num() > 1 && Deck.Last() == LastCard) Deck.Swap(0, Deck.Num() - 1);
	}
	Card = nullptr;
	if (Deck.Num() == 0) return;
	LastCard = Deck.Pop();
	Card = LoadObject<UTexture2D>(nullptr, *FString::Printf(TEXT("%s.T_Tip_%02d"), *Path(LastCard), LastCard));
	if (!Card) return;
	CardBrush = FSlateBrush();
	CardBrush.SetResourceObject(Card);
	CardBrush.ImageSize = FVector2D(1920.f, 1080.f);
	CardBrush.DrawAs = ESlateBrushDrawType::Image;
}

TSharedRef<SWidget> UDoborokuLoadingScreen::MakeScreen() const
{
	if (Picture())
	{
		FSlateFontInfo CF = FCoreStyle::GetDefaultFontStyle("Bold", 28);
		if (Font) CF = FSlateFontInfo(Font, 28, TEXT("Bold"));
		return SNew(SBorder)
			.BorderImage(FCoreStyle::Get().GetBrush("GenericWhiteBox"))
			.BorderBackgroundColor(FLinearColor(bToResult && ResultCard ? FColor(0x0E, 0x14, 0x34) : FColor(0x14, 0x35, 0x6B)))   // 16:10 and ultrawide: go on with the colour of the card
			.Padding(0.f)
			[
				// all of it on one 1920x1080 sheet: the movie player ignores the DPI scale the cover after it gets, so
				// a line outside of the scale box jumped to another size in the middle of the loading (2026-12-23)
				SNew(SScaleBox).Stretch(EStretch::ScaleToFit)
				[
					SNew(SBox).WidthOverride(1920.f).HeightOverride(1080.f)
					[
						SNew(SOverlay)
						+ SOverlay::Slot().HAlign(HAlign_Fill).VAlign(VAlign_Fill)[SNew(SImage).Image(bToResult && ResultCard ? &ResultBrush : &CardBrush)]
						+ SOverlay::Slot().HAlign(HAlign_Right).VAlign(VAlign_Bottom).Padding(0.f, 0.f, 70.f, 34.f)
						[
							SNew(SHorizontalBox)
							+ SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center).Padding(0.f, 0.f, 20.f, 0.f)
							[
								// a fixed slot: the size a text asks for is stale for a moment when the DPI scale changes under
								// it, which pushed the line onto the card at the end of the first load (2026-12-23)
								SNew(SBox).WidthOverride(620.f).HeightOverride(44.f)
								[
									SNew(STextBlock).Text(FText::FromString(bToResult ? TEXT("てんすうを かぞえています") : TEXT("じゅんびちゅう"))).Font(CF).ColorAndOpacity(FLinearColor::White)
										.Justification(ETextJustify::Right)
								]
							]
							+ SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center)[SNew(SThrobber).NumPieces(4)]
						]
					]
				]
			];
	}
	FSlateFontInfo F = FCoreStyle::GetDefaultFontStyle("Bold", 34);
	if (Font) F = FSlateFontInfo(Font, 34, TEXT("Bold"));
	return SNew(SBorder)
		.BorderImage(FCoreStyle::Get().GetBrush("GenericWhiteBox"))
		.BorderBackgroundColor(FLinearColor(0.035f, 0.10f, 0.16f))
		.HAlign(HAlign_Center)
		.VAlign(VAlign_Center)
		[
			SNew(SVerticalBox)
			+ SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Center).Padding(0.f, 0.f, 0.f, 26.f)
			[
				SNew(STextBlock).Text(FText::FromString(TEXT("じゅんびちゅう"))).Font(F).ColorAndOpacity(FLinearColor::White)
			]
			+ SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Center)
			[
				SNew(SThrobber).NumPieces(5)
			]
		];
}

void UDoborokuLoadingScreen::EnsureCardReady()
{
	UTexture2D* Now = Picture();
	if (!Now) return;
	// The map load blocks the game thread, so a picture that is not on the GPU by now stays away until the load is over: the
	// first load of a run showed "じゅんびちゅう" on a plain screen for 3 s, then the card (2026-12-23).
#if WITH_EDITOR
	FTextureCompilingManager::Get().FinishCompilation({ Now });
#endif
	Now->SetForceMipLevelsToBeResident(60.f);
	Now->WaitForStreaming();
	if (!Now->GetResource()) Now->UpdateResource();
	FlushRenderingCommands();
}

void UDoborokuLoadingScreen::OnPrepare()
{
	EnsureCardReady();
	ShownSince = FPlatformTime::Seconds();
	FLoadingScreenAttributes A;
	A.WidgetLoadingScreen = MakeScreen();
	A.bAutoCompleteWhenLoadingCompletes = true;
	A.bMoviesAreSkippable = false;
	A.MinimumLoadingScreenDisplayTime = -1.f;
	GetMoviePlayer()->SetupLoadingScreen(A);
}

void UDoborokuLoadingScreen::OnMapLoaded(UWorld* World)
{
	if (!World || World->GetGameInstance() != GetGameInstance() || !World->GetGameViewport()) return;
	RemoveCover();
	Cover = MakeScreen();
	CoverViewport = World->GetGameViewport();
	CoverViewport->AddViewportWidgetContent(Cover.ToSharedRef(), 10000);
	CoverWorld = World;
	CoverStart = FPlatformTime::Seconds();
	if (CoverStart - ShownSince > 60.0) ShownSince = CoverStart;   // no movie player this time
	QuietTicks = 0;
	// the level's intro / next turn must not play behind the cover
	bPausedByUs = !World->IsPaused() && UGameplayStatics::SetGamePaused(World, true);
	// a 2D sound goes on while the game is paused (the result screen starts its own music in BeginPlay)
	Waiting.Reset();
	for (TObjectIterator<UAudioComponent> It; It; ++It)
		if (It->GetWorld() == World && It->IsPlaying() && !It->bIsPaused) { It->SetPaused(true); Waiting.Add(*It); }
	TickHandle = FTSTicker::GetCoreTicker().AddTicker(FTickerDelegate::CreateUObject(this, &UDoborokuLoadingScreen::Tick), 0.05f);
}

bool UDoborokuLoadingScreen::Tick(float)
{
	const double Waited = FPlatformTime::Seconds() - CoverStart;
	const int32 Shaders = static_cast<int32>(PipelineStateCache::NumActivePrecacheRequests());
	const int32 Textures = IStreamingManager::Get().IsTextureStreamingEnabled() ? IStreamingManager::Get().GetNumWantingResources() : 0;
	// a slow frame here is mostly a shader made on first use (the first launch on a PC): let those happen behind the cover
	const bool bSmooth = FApp::GetDeltaTime() < 0.1;
	QuietTicks = Shaders == 0 && Textures == 0 && bSmooth ? QuietTicks + 1 : 0;
	const bool bRead = !Picture() || FPlatformTime::Seconds() - ShownSince >= (bToResult ? ResultTime : ReadTime);
	if (!CoverWorld.IsValid() || Waited > MaxWait || (Waited > MinWait && QuietTicks >= 6 && bRead))
	{
		UE_LOG(LogTemp, Log, TEXT("Loading cover: removed after %.2f s (shaders %d, textures %d still pending)"), Waited, Shaders, Textures);
		TickHandle.Reset();   // returning false removes this ticker
		RemoveCover();
		if (!bToResult) NextCard();   // the card was not shown before the result
		return false;
	}
	return true;
}

void UDoborokuLoadingScreen::RemoveCover()
{
	if (TickHandle.IsValid()) { FTSTicker::GetCoreTicker().RemoveTicker(TickHandle); TickHandle.Reset(); }
	UWorld* W = CoverWorld.Get();
	// not through the world: when a second map is opened while the first is still covered, that world is gone already
	if (Cover.IsValid() && CoverViewport.IsValid()) CoverViewport->RemoveViewportWidgetContent(Cover.ToSharedRef());
	Cover.Reset();
	if (bPausedByUs && W) UGameplayStatics::SetGamePaused(W, false);
	bPausedByUs = false;
	for (const TWeakObjectPtr<UAudioComponent>& A : Waiting) if (A.IsValid()) A->SetPaused(false);
	Waiting.Reset();
	CoverWorld.Reset();
}
