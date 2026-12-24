#include "DoborokuPopText.h"

#include "Engine/Texture2D.h"
#include "Widgets/Images/SImage.h"
#include "Widgets/SOverlay.h"
#include "Widgets/Text/STextBlock.h"

static const TCHAR* PopArtName(const FString& Words)
{
	static const TPair<const TCHAR*, const TCHAR*> Signs[] = {
		{ TEXT("3"), TEXT("T_Pop_Count3") }, { TEXT("2"), TEXT("T_Pop_Count2") }, { TEXT("1"), TEXT("T_Pop_Count1") },
		{ TEXT("おわり！"), TEXT("T_Pop_Finish") }, { TEXT("ピカピカ！"), TEXT("T_Pop_Clean") }, { TEXT("みんなに +5てん"), TEXT("T_Pop_Plus5") },
		{ TEXT("てんけん かんりょう！"), TEXT("T_Pop_BridgeDone") }, { TEXT("つぎの はしへ"), TEXT("T_Pop_NextBridge") } };
	for (const auto& P : Signs) if (Words.Equals(P.Key)) return P.Value;
	return nullptr;
}

TSharedRef<SWidget> UDoborokuPopText::RebuildWidget()
{
	TSharedRef<SWidget> Words = Super::RebuildWidget();
	ArtBrush.DrawAs = ESlateBrushDrawType::Image;
	return SNew(SOverlay)
		+ SOverlay::Slot() [ Words ]
		+ SOverlay::Slot().HAlign(HAlign_Center).VAlign(VAlign_Center) [ SAssignNew(ArtImage, SImage).Image(&ArtBrush).Visibility(EVisibility::Collapsed) ];
}

void UDoborokuPopText::SynchronizeProperties()
{
	Super::SynchronizeProperties();
	ApplyArt(GetText().ToString());
}

void UDoborokuPopText::SetText(FText InText)
{
	const FString Words = InText.ToString();
	Super::SetText(InText);
	ApplyArt(Words);
}

void UDoborokuPopText::ReleaseSlateResources(bool bReleaseChildren)
{
	Super::ReleaseSlateResources(bReleaseChildren);
	ArtImage.Reset();
}

void UDoborokuPopText::ApplyArt(const FString& Words)
{
	if (!ArtImage.IsValid()) return;
	const TCHAR* Name = PopArtName(Words);
	Art = Name ? LoadObject<UTexture2D>(nullptr, *FString::Printf(TEXT("/Game/UI/Minigame/%s.%s"), Name, Name)) : nullptr;
	ArtBrush.SetResourceObject(Art);
	if (Art)
	{
		// GetSizeX is the small stand-in while the editor still builds the texture: the sign was a dot
		FIntPoint Size = Art->GetImportedSize();
		if (Size.X < 64) Size = FIntPoint(Art->GetSizeX(), Art->GetSizeY());
		ArtBrush.ImageSize = FVector2D(Size) * ArtScale;
	}
	ArtImage->SetVisibility(Art ? EVisibility::HitTestInvisible : EVisibility::Collapsed);
	ArtImage->Invalidate(EInvalidateWidgetReason::LayoutAndVolatility);
	if (MyTextBlock.IsValid()) MyTextBlock->SetVisibility(Art ? EVisibility::Collapsed : EVisibility::SelfHitTestInvisible);
}
