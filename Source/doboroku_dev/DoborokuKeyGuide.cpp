#include "DoborokuKeyGuide.h"

#include "DoborokuConstructionMenuWidget.h"
#include "DoborokuGameLibrary.h"
#include "DoborokuHidGamepad.h"
#include "DoborokuTownFinale.h"
#include "DoborokuMasuMenu.h"
#include "DoborokuPadMenuWidget.h"
#include "DoborokuPauseMenu.h"
#include "DoborokuPadSeat.h"
#include "DoborokuReflection.h"
#include "Blueprint/WidgetLayoutLibrary.h"
#include "Blueprint/WidgetTree.h"
#include "Brushes/SlateRoundedBoxBrush.h"
#include "Components/TextBlock.h"
#include "Engine/Font.h"
#include "Engine/GameInstance.h"
#include "Engine/LocalPlayer.h"
#include "Engine/Texture2D.h"
#include "Engine/World.h"
#include "Framework/Application/IInputProcessor.h"
#include "Framework/Application/SlateApplication.h"
#include "GameFramework/GameStateBase.h"
#include "GameFramework/PlayerController.h"
#include "Kismet/GameplayStatics.h"
#include "UObject/UObjectIterator.h"
#include "Widgets/Images/SImage.h"
#include "Widgets/Layout/SBorder.h"
#include "Widgets/Layout/SBox.h"
#include "Widgets/Layout/SDPIScaler.h"
#include "Widgets/Layout/SGridPanel.h"
#include "Widgets/SBoxPanel.h"
#include "Widgets/Text/STextBlock.h"

/** Only watches which device player 1 uses; nothing is ever consumed. */
class FDoborokuDeviceWatch : public IInputProcessor
{
public:
	explicit FDoborokuDeviceWatch(UDoborokuKeyGuide* G) : Guide(G) {}
	virtual void Tick(const float, FSlateApplication&, TSharedRef<ICursor>) override {}
	virtual bool HandleKeyDownEvent(FSlateApplication&, const FKeyEvent& E) override
	{
		UDoborokuKeyGuide* G = Guide.Get();
		if (G && E.GetUserIndex() == 0 && !E.IsRepeat()) G->NoteDevice(E.GetKey().IsGamepadKey());
		if (G) G->NoteInput(E.GetUserIndex(), E.GetKey(), true);
		return false;
	}
	virtual bool HandleKeyUpEvent(FSlateApplication&, const FKeyEvent& E) override
	{
		if (UDoborokuKeyGuide* G = Guide.Get()) G->NoteInput(E.GetUserIndex(), E.GetKey(), false);
		return false;
	}
	virtual bool HandleAnalogInputEvent(FSlateApplication&, const FAnalogInputEvent& E) override
	{
		UDoborokuKeyGuide* G = Guide.Get();
		if (G && E.GetUserIndex() == 0 && E.GetKey().IsGamepadKey() && FMath::Abs(E.GetAnalogValue()) > 0.5f) G->NoteDevice(true);
		if (G) G->NoteInput(E.GetUserIndex(), E.GetKey(), FMath::Abs(E.GetAnalogValue()) > 0.4f);
		return false;
	}
	virtual const TCHAR* GetDebugName() const override { return TEXT("DoborokuDeviceWatch"); }
	TWeakObjectPtr<UDoborokuKeyGuide> Guide;
};

namespace
{
	// The same plate as the other signs of the minigames (name of the machine, "clean" bar): dark blue glass, thin white edge.
	const FSlateBrush* KGPanel()
	{
		static const FSlateRoundedBoxBrush B(FLinearColor(0.010f, 0.020f, 0.055f, 0.82f), 16.f, FLinearColor(1.f, 1.f, 1.f, 0.92f), 2.5f);
		return &B;
	}
	// A button is two boxes: the darker one shows below the face, like a real key.
	struct FKGCap { FSlateRoundedBoxBrush Side, Face; FLinearColor Text; };
	const FKGCap& KGCap(const FString& Cap)
	{
		static const FKGCap Key{ FSlateRoundedBoxBrush(FLinearColor(0.20f, 0.24f, 0.33f), 8.f), FSlateRoundedBoxBrush(FLinearColor(0.93f, 0.95f, 0.98f), 7.f), FLinearColor(0.015f, 0.03f, 0.10f) };
		static const FKGCap A{ FSlateRoundedBoxBrush(FLinearColor(0.f, 0.11f, 0.03f)), FSlateRoundedBoxBrush(FLinearColor(0.02f, 0.42f, 0.10f)), FLinearColor::White };
		static const FKGCap Shoulder{ FSlateRoundedBoxBrush(FLinearColor(0.10f, 0.12f, 0.17f), 14.f), FSlateRoundedBoxBrush(FLinearColor(0.58f, 0.63f, 0.71f), 13.f), FLinearColor(0.015f, 0.03f, 0.10f) };
		return Cap == TEXT("Ａ") ? A : Cap == TEXT("Ｌ") || Cap == TEXT("Ｒ") || Cap == TEXT("ＺＲ") ? Shoulder : Key;
	}
	const FLinearColor KGInk(0.005f, 0.012f, 0.04f);
	const FLinearColor KGGold(1.f, 0.66f, 0.05f);
	bool KGOpenMenu(const UWorld* W)
	{
		for (TObjectIterator<UUserWidget> It; It; ++It)
		{
			const UUserWidget* U = *It;
			if (U->GetWorld() != W || !U->GetCachedWidget().IsValid()) continue;
			if (U->IsA<UDoborokuMasuMenu>() || U->IsA<UDoborokuConstructionMenuWidget>() || U->IsA<UDoborokuPadMenuWidget>()) return true;
		}
		return false;
	}
}

// ---------------------------------------------------------------------------------------------------------- the strip

TSharedRef<SWidget> UDoborokuKeyGuideWidget::RebuildWidget()
{
	if (!Font) Font = LoadObject<UFont>(nullptr, TEXT("/Game/Doboroku/UI/Fonts/F_BIZUDGothicB.F_BIZUDGothicB"));
	return SAssignNew(Outer, SBox).HAlign(HAlign_Center).VAlign(VAlign_Bottom).Padding(FMargin(14.f, 0.f, 14.f, 10.f))
		[
			SAssignNew(Box, SBox)
		];
}

void UDoborokuKeyGuideWidget::ReleaseSlateResources(bool bReleaseChildren)
{
	Super::ReleaseSlateResources(bReleaseChildren);
	Box.Reset();
	Outer.Reset();
}

FSlateFontInfo UDoborokuKeyGuideWidget::GuideFont(int32 Size, const FLinearColor& Ink) const
{
	FSlateFontInfo F = Font ? FSlateFontInfo(Font, Size, TEXT("Bold")) : FCoreStyle::GetDefaultFontStyle("Bold", Size);
	if (Ink != FLinearColor::White) F.OutlineSettings = FFontOutlineSettings(1, Ink);   // dark on light is still thin in the bold face; white on dark closes up
	return F;
}

const FSlateBrush* UDoborokuKeyGuideWidget::Icon(const FString& Name) const
{
	const TCHAR* File = Name == TEXT("十字ボタン") ? TEXT("T_Key_DPad") : Name == TEXT("スティック") ? TEXT("T_Key_Stick") : Name == TEXT("やじるし") ? TEXT("T_Key_Arrows") : nullptr;
	if (!File) return nullptr;
	if (const FSlateBrush* B = Icons.Find(Name)) return B;
	UTexture2D* T = LoadObject<UTexture2D>(nullptr, *FString::Printf(TEXT("/Game/Doboroku/UI/KeyIcons/%s.%s"), File, File));
	if (!T) return nullptr;
	IconTextures.Add(T);
	FSlateBrush& B = Icons.Add(Name);
	B.SetResourceObject(T);
	B.DrawAs = ESlateBrushDrawType::Image;
	B.ImageSize = FVector2D(T->GetSizeX(), T->GetSizeY());
	return &B;
}

void UDoborokuKeyGuideWidget::AddCaps(TSharedRef<SHorizontalBox> Row, const TArray<FString>& Caps, int32 Size) const
{
	const bool bXbox = DoborokuHidGamepad::IsXboxStyle();
	const float H = Size * 1.9f + 2.f, Gap = Size * 0.14f, Depth = FMath::Max(2.f, Size * 0.17f);
	for (const FString& Cap : Caps)
	{
		if (const FSlateBrush* B = Icon(Cap))
		{
			const float I = H * 1.22f;
			Row->AddSlot().AutoWidth().VAlign(VAlign_Center).Padding(Gap, 0.f)
			[
				SNew(SBox).HeightOverride(I).WidthOverride(I * B->ImageSize.X / B->ImageSize.Y)[SNew(SImage).Image(B).ColorAndOpacity(FLinearColor(0.93f, 0.95f, 0.98f))]
			];
			continue;
		}
		const FString C = !bXbox ? Cap : Cap == TEXT("Ｌ") ? TEXT("ＬＢ") : Cap == TEXT("Ｒ") ? TEXT("ＲＢ") : Cap == TEXT("ＺＲ") ? TEXT("ＲＴ") : *Cap;
		const FKGCap& Look = KGCap(Cap);
		const bool bWord = C.Len() > 1;
		Row->AddSlot().AutoWidth().VAlign(VAlign_Center).Padding(Gap, 0.f)
		[
			SNew(SBox).HeightOverride(H + Depth).MinDesiredWidth(H)
			[
				SNew(SBorder).BorderImage(&Look.Side).Padding(FMargin(0.f, 0.f, 0.f, Depth))
				[
					SNew(SBorder).BorderImage(&Look.Face).HAlign(HAlign_Center).VAlign(VAlign_Center).Padding(bWord ? FMargin(Size * 0.55f, 0.f) : FMargin(0.f))
					[
						SNew(STextBlock).Font(GuideFont(bWord ? FMath::RoundToInt(Size * 0.86f) : Size, Look.Text)).ColorAndOpacity(Look.Text).Text(FText::FromString(C))
					]
				]
			]
		];
	}
}

TSharedRef<SWidget> UDoborokuKeyGuideWidget::MakeLabel(const FString& Text, int32 Size, const FLinearColor& Color) const
{
	return SNew(STextBlock).Font(GuideFont(Size, Color)).ColorAndOpacity(Color).Text(FText::FromString(Text));
}

/** Button first, then what it does - the order children know from other games. */
TSharedRef<SWidget> UDoborokuKeyGuideWidget::MakeRow(const TArray<FDoborokuKeyHint>& Hints, bool bPad, bool bNameDevice) const
{
	TSharedRef<SHorizontalBox> Row = SNew(SHorizontalBox);
	if (bNameDevice)
		Row->AddSlot().AutoWidth().VAlign(VAlign_Center).Padding(0.f, 0.f, 12.f, 0.f)
		[
			SNew(SBox).MinDesiredWidth(Hints.Num() == 2 ? 0.f : 136.f)[MakeLabel(bPad ? TEXT("コントローラー") : TEXT("キーボード"), 14, KGGold)]
		];
	bool bFirst = true;
	for (const FDoborokuKeyHint& H : Hints)
	{
		const TArray<FString>& Caps = bPad ? H.Pad : H.Keys;
		if (Caps.Num() == 0) continue;
		TSharedRef<SHorizontalBox> One = SNew(SHorizontalBox);
		AddCaps(One, Caps);
		One->AddSlot().AutoWidth().VAlign(VAlign_Center).Padding(7.f, 0.f, 0.f, 0.f)[MakeLabel(H.Label, 17, FLinearColor::White)];
		Row->AddSlot().AutoWidth().VAlign(VAlign_Center).Padding(bFirst ? 0.f : 22.f, 0.f, 0.f, 0.f)[One];
		bFirst = false;
	}
	return Row;
}

void UDoborokuKeyGuideWidget::Show(const TArray<FDoborokuKeyHint>& Hints, bool bPad, bool bKeys, EPlace Place, int32 TextSize)
{
	if (!Box.IsValid()) return;
	TSharedRef<SVerticalBox> Rows = SNew(SVerticalBox);
	if (Outer.IsValid())
	{
		Outer->SetHAlign(Place == EPlace::Corner || Place == EPlace::Pane ? HAlign_Left : Place == EPlace::BesideNext ? HAlign_Right : HAlign_Center);
		Outer->SetVAlign(Place == EPlace::UnderClock ? VAlign_Top : VAlign_Bottom);
		if (Place == EPlace::UnderClock)
		{
			// the picture keeps 16:9: on a 16:10 screen it starts lower
			const FVector2D View = UWidgetLayoutLibrary::GetViewportSize(this) / FMath::Max(UWidgetLayoutLibrary::GetViewportScale(this), 0.01f);
			Outer->SetPadding(FMargin(0.f, 132.f + FMath::Max(0.0, (View.Y - View.X * 9.0 / 16.0) * 0.5), 0.f, 0.f));
		}
		else if (Place != EPlace::BesideNext) Outer->SetPadding(Place == EPlace::Middle || Place == EPlace::BetweenButtons ? FMargin(14.f, 0.f, 14.f, 10.f) : FMargin(18.f, 0.f, 18.f, 18.f));   // else PlaceBesideNext
	}
	if (Place == EPlace::BesideNext)
	{
		TSharedRef<SHorizontalBox> Row = SNew(SHorizontalBox);
		if (Hints.Num()) AddCaps(Row, Hints[0].Keys);
		Box->SetContent(bKeys ? SNew(SBorder).BorderImage(KGPanel()).Padding(FMargin(8.f, 4.f))[Row] : SNullWidget::NullWidget);
		return;
	}
	if (Place == EPlace::Pane || Place == EPlace::Corner)   // one line per action: the button, then what it does
	{
		TSharedRef<SGridPanel> Grid = SNew(SGridPanel);
		for (int32 I = 0; I < Hints.Num(); ++I)
		{
			TSharedRef<SHorizontalBox> Caps = SNew(SHorizontalBox);
			if (bPad) AddCaps(Caps, Hints[I].Pad, TextSize);
			if (bPad && bKeys) Caps->AddSlot().AutoWidth().VAlign(VAlign_Center).Padding(4.f, 0.f)[MakeLabel(TEXT("／"), TextSize, FLinearColor::White)];
			if (bKeys) AddCaps(Caps, Hints[I].Keys, TextSize);
			const float Top = I ? TextSize * 0.3f : 0.f;
			Grid->AddSlot(0, I).HAlign(HAlign_Center).VAlign(VAlign_Center).Padding(0.f, Top, TextSize * 0.6f, 0.f)[Caps];
			Grid->AddSlot(1, I).HAlign(HAlign_Left).VAlign(VAlign_Center).Padding(0.f, Top, 0.f, 0.f)[MakeLabel(Hints[I].Label, TextSize, FLinearColor::White)];
		}
		Box->SetContent(SNew(SBorder).BorderImage(KGPanel()).Padding(FMargin(TextSize * 0.75f, TextSize * 0.55f, TextSize * 0.95f, TextSize * 0.55f))[Grid]);
		return;
	}
	if (bPad && bKeys && Hints.Num() == 1)   // short enough for one line
	{
		TSharedRef<SHorizontalBox> One = SNew(SHorizontalBox);
		AddCaps(One, Hints[0].Pad);
		One->AddSlot().AutoWidth().VAlign(VAlign_Center).Padding(8.f, 0.f)[MakeLabel(TEXT("または"), 14, FLinearColor::White)];
		AddCaps(One, Hints[0].Keys);
		One->AddSlot().AutoWidth().VAlign(VAlign_Center).Padding(12.f, 0.f, 0.f, 0.f)[MakeLabel(Hints[0].Label, 17, FLinearColor::White)];
		Rows->AddSlot().AutoHeight()[One];
		Box->SetContent(SNew(SBorder).BorderImage(KGPanel()).Padding(FMargin(20.f, 6.f))[Rows]);
		return;
	}
	if (bPad && bKeys && Hints.Num() == 2)   // one line as well: two lines lay on the lower edge of the quiz panel
	{
		// the setup screen has a button on each side: the line has to fit between them
		Box->SetContent(SNew(SDPIScaler).DPIScale(Place == EPlace::BetweenButtons ? 0.88f : 1.f)
		[
			SNew(SBorder).BorderImage(KGPanel()).Padding(FMargin(16.f, 6.f))
			[
				SNew(SHorizontalBox)
				+ SHorizontalBox::Slot().AutoWidth()[MakeRow(Hints, true, true)]
				+ SHorizontalBox::Slot().AutoWidth().Padding(Place == EPlace::BetweenButtons ? 20.f : 30.f, 0.f, 0.f, 0.f)[MakeRow(Hints, false, true)]
			]
		]);
		return;
	}
	if (bPad) Rows->AddSlot().AutoHeight()[MakeRow(Hints, true, bKeys)];
	if (bKeys) Rows->AddSlot().AutoHeight().Padding(0.f, bPad ? 6.f : 0.f, 0.f, 0.f)[MakeRow(Hints, false, bPad)];
	Box->SetContent(SNew(SBorder).BorderImage(KGPanel()).Padding(FMargin(20.f, 8.f))[Rows]);
}

void UDoborokuKeyGuideWidget::ShowNotice(const FString& Text, bool bSmallPane)
{
	if (!Box.IsValid() || !Outer.IsValid()) return;
	static const FSlateRoundedBoxBrush Sign(FLinearColor(0.93f, 0.33f, 0.02f, 0.95f), 18.f, FLinearColor::White, 4.f);
	Outer->SetHAlign(HAlign_Center);
	Outer->SetVAlign(VAlign_Center);
	Outer->SetPadding(FMargin(0.f, 0.f, 0.f, bSmallPane ? 130.f : 320.f));
	const FSlateFontInfo NoticeFont = GuideFont(bSmallPane ? 24 : 38, FLinearColor::White);
	Box->SetContent(SNew(SBorder).BorderImage(&Sign).Padding(bSmallPane ? FMargin(22.f, 8.f) : FMargin(36.f, 14.f))
	[
		SNew(STextBlock).Font(NoticeFont).ColorAndOpacity(FLinearColor::White).Text(FText::FromString(Text))
	]);
}

// ------------------------------------------------------------------------------------------------------- the subsystem

void UDoborokuKeyGuide::Initialize(FSubsystemCollectionBase& Collection)
{
	Super::Initialize(Collection);
	if (!FApp::CanEverRender()) return;
	TickHandle = FTSTicker::GetCoreTicker().AddTicker(FTickerDelegate::CreateUObject(this, &UDoborokuKeyGuide::Tick), 0.15f);
}

void UDoborokuKeyGuide::Deinitialize()
{
	FTSTicker::GetCoreTicker().RemoveTicker(TickHandle);
	if (Watch.IsValid() && FSlateApplication::IsInitialized()) FSlateApplication::Get().UnregisterInputPreProcessor(Watch);
	Watch.Reset();
	Widget = nullptr;
	Super::Deinitialize();
}

bool UDoborokuKeyGuide::Situation(UWorld* W, FString& OutKey, TArray<FDoborokuKeyHint>& Out, bool& bBoth)
{
	const FString Map = UGameplayStatics::GetCurrentLevelName(W, true);
	const UObject* GS = W->GetGameState();
	const FDoborokuKeyHint Choose{ TEXT("えらぶ"), { TEXT("スティック"), TEXT("十字ボタン") }, { TEXT("やじるし") } };
	const FDoborokuKeyHint Decide{ TEXT("決める"), { TEXT("Ａ") }, { TEXT("スペース"), TEXT("エンター") } };
	const FDoborokuKeyHint Next{ TEXT("つぎへ"), Decide.Pad, Decide.Keys };
	const FDoborokuKeyHint MoveHint{ TEXT("うごく"), { TEXT("スティック"), TEXT("十字ボタン") }, { TEXT("やじるし") } };
	if (!GS || UDoborokuPauseMenu::IsMenuOpen(W)) return false;   // the pause menu has its own line

	const bool bRace = Map == TEXT("Lvl_RaceSwap") || Map == TEXT("Lvl_RaceTest");
	const bool bPipe = Map.StartsWith(TEXT("Lvl_PipeCleaner"));
	const bool bBridge = Map.StartsWith(TEXT("Lvl_BridgeInspection"));
	if (bRace || bPipe || bBridge)
	{
		const bool bIntro = DoborokuRefl::GetBool(GS, bRace ? TEXT("IntroActive") : TEXT("bIntroActive"));
		if (DoborokuRefl::GetBool(GS, bRace ? TEXT("ResultActive") : TEXT("bResultsFinalized"))) return false;
		if (bRace)
		{
			if (DoborokuRefl::GetBool(GS, TEXT("DraftActive"))) { OutKey = TEXT("draft"); Out = { Choose, Decide }; return true; }
			Out = { { TEXT("すすむ"), { TEXT("Ａ") }, { TEXT("↑") } },
				{ TEXT("まがる"), { TEXT("スティック") }, { TEXT("←"), TEXT("→") } } };
			if (Map == TEXT("Lvl_RaceSwap")) Out.Add({ TEXT("のりかえ"), { TEXT("Ｌ"), TEXT("Ｒ") }, { TEXT("Ｑ"), TEXT("Ｅ") } });
		}
		else if (bPipe) Out = { MoveHint, { TEXT("そうじ（長おし）"), Decide.Pad, Decide.Keys } };
		else Out = { MoveHint, { TEXT("しらべる"), Decide.Pad, Decide.Keys } };
		OutKey = Map + (bIntro ? TEXT("_intro") : TEXT("_play"));
		const double Now = FPlatformTime::Seconds();
		// the picture of the rules fills the screen: one line under its start bar
		if (bIntro) { Out = { { TEXT("スタート"), Decide.Pad, Decide.Keys } }; bBoth = true; PlaySince = 0.0; bSawIntro = true; return true; }
		if (!bSawIntro && W->GetTimeSeconds() < 3.f) return false;   // the picture is up a moment before its flag
		// the sewer opens with its camera going down the manhole and a caption along the bottom: nobody can move yet
		if (bPipe && DoborokuRefl::GetBool(GS, TEXT("bCountdownActive"))) return false;
		if (bBridge && DoborokuRefl::GetBool(GS, TEXT("bCurtain"))) return false;   // the striped curtain between two bridges
		if (PlaySince == 0.0) PlaySince = Now;
		if (Humans > 1) bBoth = true;   // split screen: see ShowPanes
		return true;
	}
	if (Map != TEXT("Doboroku_Main")) return false;

	const UObject* P = DoborokuRefl::GetObj(GS, TEXT("DisplayedTurnPlayer"));
	if (DoborokuRefl::GetBool(GS, TEXT("bGameStartExplanationActive"))) { OutKey = TEXT("explain"); Out = { Next }; return true; }
	if (!P)   // title, mode and player setup screens
	{
		if (!KGOpenMenu(W)) return false;
		OutKey = TEXT("title"); Out = { Choose, Decide };
		return true;
	}
	if (DoborokuRefl::GetBool(GS, TEXT("bQuizWidgetVisible")) || DoborokuRefl::GetBool(GS, TEXT("bPostGoalQuizPending")))
	{
		OutKey = TEXT("quiz"); Out = { Choose, Decide };
		return true;
	}
	if (ADoborokuTownFinale::IsPlaying(W)) { OutKey = TEXT("tile"); Out = { Next }; return true; }   // same bubble, same place
	if (DoborokuRefl::GetBool(P, TEXT("IsCPUPlayer"))) return false;   // its explanation goes on by itself
	// "pending" is already set while the piece still walks: the keys then lay on the menu hint of the empty screen
	if (DoborokuRefl::GetBool(GS, TEXT("bTileExplanationWidgetOpen"))) { OutKey = TEXT("tile"); Out = { Next }; return true; }
	if (KGOpenMenu(W)) { OutKey = TEXT("menu"); Out = { Choose, Decide }; return true; }
	bool bBlocked = true;
	DoborokuRefl::Call(const_cast<UObject*>(GS), TEXT("IsTurnInputBlocked"), {}, {}, &bBlocked);
	if (bBlocked) return false;   // a show is running, nothing to press
	OutKey = TEXT("turn"); Out = { { TEXT("サイコロ・すすむ"), Decide.Pad, Decide.Keys } };
	return true;
}

void UDoborokuKeyGuide::NameSwapKeys(UWorld* W) const
{
	const bool bKeys = UDoborokuPadSeat::IsShifted(W) || Device == 2;
	const APlayerController* P1 = W->GetFirstPlayerController();
	const bool bXbox = DoborokuHidGamepad::IsXboxStyle();
	for (TObjectIterator<UUserWidget> It; It; ++It)
	{
		UUserWidget* U = *It;
		if (U->GetWorld() != W || !U->WidgetTree || !U->GetClass()->GetName().StartsWith(TEXT("WBP_MachineName"))) continue;
		const bool bQE = bKeys && U->GetOwningPlayer() == P1;
		const TCHAR* const Left = bQE ? TEXT("Q") : bXbox ? TEXT("LB") : TEXT("L");
		const TCHAR* const Right = bQE ? TEXT("E") : bXbox ? TEXT("RB") : TEXT("R");
		U->WidgetTree->ForEachWidget([Left, Right](UWidget* X)
		{
			UTextBlock* T = Cast<UTextBlock>(X);
			if (!T) return;
			const FString Old = T->GetText().ToString();
			FString New = Old;   // whatever it says now -> { } -> the new names
			for (const TCHAR* A : { TEXT("LB"), TEXT("L"), TEXT("Q") }) New.ReplaceInline(A, TEXT("{"), ESearchCase::CaseSensitive);
			for (const TCHAR* A : { TEXT("RB"), TEXT("R"), TEXT("E") }) New.ReplaceInline(A, TEXT("}"), ESearchCase::CaseSensitive);
			New.ReplaceInline(TEXT("{"), Left); New.ReplaceInline(TEXT("}"), Right);
			if (New != Old) T->SetText(FText::FromString(New));
			// thin and small, nobody saw that these are buttons (user 2026-12-24)
			if (!New.Contains(Left, ESearchCase::CaseSensitive) && !New.Contains(Right, ESearchCase::CaseSensitive)) return;
			FSlateFontInfo F = T->GetFont();
			if (F.OutlineSettings.OutlineSize == 2) return;   // done before
			if (UFont* Bold = LoadObject<UFont>(nullptr, TEXT("/Game/Doboroku/UI/Fonts/F_BIZUDGothicB.F_BIZUDGothicB")))
			{
				F = FSlateFontInfo(Bold, F.Size * 1.3f, TEXT("Bold"));
				F.OutlineSettings = FFontOutlineSettings(2, FLinearColor(0.12f, 0.05f, 0.f));
				T->SetFont(F);
				T->SetColorAndOpacity(FSlateColor(FLinearColor(1.f, 0.80f, 0.12f)));
			}
		});
	}
}

void UDoborokuKeyGuide::NoteInput(int32 User, const FKey& Key, bool bDown)
{
	if (Key.IsMouseButton()) return;
	TSet<FKey>& H = Held.FindOrAdd(User);
	if (bDown) { H.Add(Key); LastInput.Add(User, FPlatformTime::Seconds()); }
	else if (H.Remove(Key) > 0) LastInput.Add(User, FPlatformTime::Seconds());
}

double UDoborokuKeyGuide::Idle(int32 User) const
{
	double Last = SitSince;
	for (const TPair<int32, TSet<FKey>>& P : Held) if ((User < 0 || P.Key == User) && P.Value.Num()) return 0.0;
	for (const TPair<int32, double>& P : LastInput) if (User < 0 || P.Key == User) Last = FMath::Max(Last, P.Value);
	return FPlatformTime::Seconds() - Last;
}

bool UDoborokuKeyGuide::Wanted(const FString& BaseKey)
{
	if (BaseKey != SitKey)
	{
		SitKey = BaseKey;
		SitSince = FPlatformTime::Seconds();
		Held.Reset();   // a release can get lost while a level loads
		if (BaseKey == TEXT("title")) Times.Reset();   // other children play now
		if (!BaseKey.IsEmpty()) Times.FindOrAdd(BaseKey)++;
	}
	if (BaseKey.IsEmpty()) return false;
	if (BaseKey.EndsWith(TEXT("_intro"))) return Idle(-1) > 6.0;   // the picture itself says "press the button"
	if (BaseKey.EndsWith(TEXT("_play"))) return FPlatformTime::Seconds() - SitSince < 15.0 || Idle(-1) > 5.0;
	if (BaseKey == TEXT("menu") || BaseKey == TEXT("turn") || BaseKey == TEXT("quiz")) return Times.FindRef(BaseKey) <= 2 || Idle(-1) > 4.0;
	return Idle(-1) > 3.0;
}

bool UDoborokuKeyGuide::PlaceBesideNext(UWorld* W)
{
	if (!Widget || !Widget->Outer.IsValid()) return false;
	for (TObjectIterator<UUserWidget> It; It; ++It)
	{
		UUserWidget* U = *It;
		if (U->GetWorld() != W || !U->IsInViewport() || U->GetClass()->GetName() != TEXT("WBP_TileExplanation_C")) continue;
		const UWidget* B = U->GetWidgetFromName(TEXT("IMG_FinaleNext"));
		if (!B) B = U->GetWidgetFromName(TEXT("IMG_NextButton"));
		if (!B) return false;
		const FGeometry G = B->GetCachedGeometry(), O = Widget->Outer->GetCachedGeometry();
		if (G.GetLocalSize().X < 10.f || O.GetLocalSize().X < 10.f) return false;
		const FVector2D A = O.AbsoluteToLocal(G.LocalToAbsolute(FVector2D::ZeroVector)), Z = O.AbsoluteToLocal(G.LocalToAbsolute(G.GetLocalSize()));
		const float Mine = Widget->Box->GetDesiredSize().Y;
		Widget->Outer->SetPadding(FMargin(0.f, 0.f, O.GetLocalSize().X - A.X + 14.f, FMath::Max(0.f, O.GetLocalSize().Y - (A.Y + Z.Y) * 0.5f - Mine * 0.5f)));
		return Mine > 1.f;
	}
	return false;
}

void UDoborokuKeyGuide::ShowPanes(UWorld* W, const FString& Key, const TArray<FDoborokuKeyHint>& Hints)
{
	const TArray<ULocalPlayer*>& Players = GetGameInstance()->GetLocalPlayers();
	const bool bShifted = UDoborokuPadSeat::IsShifted(W);
	const bool bKeys1 = bShifted || Device == 2;   // only 1P can be on the keyboard
	FString Now = Key + FString::Printf(TEXT("|%d|%d"), Players.Num(), bKeys1 ? 1 : 0);
	for (const ULocalPlayer* P : Players) Now += P && P->Size.X > 0.75 ? TEXT("w") : TEXT("n");   // the sewer starts as one picture and splits afterwards
	Now += DoborokuHidGamepad::IsXboxStyle() ? TEXT("x") : TEXT("s");
	if (Now == ShownPanes)
	{
		const bool bStart = FPlatformTime::Seconds() - SitSince < 15.0;
		for (int32 I = 0; I < Panes.Num() && I < Players.Num(); ++I)   // everybody for himself: one child may be lost while the others play
			if (Panes[I] && Players[I]) Panes[I]->SetVisibility(bStart || Idle(Players[I]->GetControllerId()) > 5.0 ? ESlateVisibility::HitTestInvisible : ESlateVisibility::Collapsed);
		return;
	}
	for (UDoborokuKeyGuideWidget* P : Panes) if (P) P->RemoveFromParent();
	Panes.Reset();
	for (int32 I = 0; I < Players.Num(); ++I)
	{
		APlayerController* PC = Players[I] ? Players[I]->GetPlayerController(W) : nullptr;
		UDoborokuKeyGuideWidget* P = PC ? CreateWidget<UDoborokuKeyGuideWidget>(PC, UDoborokuKeyGuideWidget::StaticClass()) : nullptr;
		if (!P) return;   // not everybody is there yet: again next time
		Panes.Add(P);
		P->AddToPlayerScreen(800);
		P->SetVisibility(ESlateVisibility::HitTestInvisible);
		const bool bKeys = I == 0 && bKeys1;
		P->Show(Hints, !bKeys, bKeys, UDoborokuKeyGuideWidget::EPlace::Pane, Players[I]->Size.X > 0.75 ? 21 : 17);   // half of the width: the name of the machine is close
	}
	ShownPanes = Now;
}

bool UDoborokuKeyGuide::Tick(float)
{
	UWorld* W = GetGameInstance() ? GetGameInstance()->GetWorld() : nullptr;
	if (!W || !W->IsGameWorld() || W->bIsTearingDown) return true;
	if (!Watch.IsValid() && FSlateApplication::IsInitialized())
	{
		Watch = MakeShared<FDoborokuDeviceWatch>(this);
		FSlateApplication::Get().RegisterInputPreProcessor(Watch, 0);   // first in line: menus consume the keys they use
	}
	if (SeenWorld.Get() != W)
	{
		SeenWorld = W;
		Widget = nullptr;
		Shown.Reset();
		Panes.Reset();
		ShownPanes.Reset();
		PlaySince = 0.0;
		bSawIntro = false;
		Humans = UDoborokuGameLibrary::GetBoardHumanPlayerCount(W, 1);
	}
	APlayerController* PC = W->GetFirstPlayerController();
	if (!PC) return true;
	FString Key;
	TArray<FDoborokuKeyHint> Hints;
	bool bBoth = false;
	bool bShow = Situation(W, Key, Hints, bBoth);
	const bool bWanted = Wanted(bShow ? Key : FString());
	if (bShow && Key.StartsWith(TEXT("Lvl_RaceSwap_play"))) NameSwapKeys(W);
	const bool bPanes = bShow && Key.Contains(TEXT("_play")) && !Key.StartsWith(TEXT("Lvl_BridgeInspection")) && GetGameInstance()->GetNumLocalPlayers() > 1;
	if (!bPanes && Panes.Num())
	{
		for (UDoborokuKeyGuideWidget* P : Panes) if (P) P->RemoveFromParent();
		Panes.Reset();
		ShownPanes.Reset();
	}
	bShow &= bPanes || bWanted;
	if (!bShow || bPanes)
	{
		if (Widget && !Shown.IsEmpty()) Widget->SetVisibility(ESlateVisibility::Collapsed);
		Shown.Reset();
		if (bPanes) ShowPanes(W, Key, Hints);
		return true;
	}
	int32 Use = Device;
	const UObject* Turn = DoborokuRefl::GetObj(W->GetGameState(), TEXT("DisplayedTurnPlayer"));
	if (Turn && UDoborokuPadSeat::IsShifted(W))   // 1P has the keyboard, everybody else a controller
	{
		if (Key == TEXT("quiz")) bBoth = true;
		else if (Key != TEXT("explain")) Use = DoborokuRefl::GetInt(Turn, TEXT("PlayerNumber")) == 1 ? 2 : 1;
	}
	bBoth |= Use == 0;
	Key += FString::Printf(TEXT("|%d%d"), bBoth ? 0 : Use, DoborokuHidGamepad::IsXboxStyle() ? 1 : 0);
	const bool bTile = Key.StartsWith(TEXT("tile|"));
	if (Key == Shown && Widget && Widget->IsInViewport())
	{
		if (bTile) Widget->SetRenderOpacity(PlaceBesideNext(W) ? 1.f : 0.f);
		return true;
	}
	if (!Widget || !Widget->IsInViewport())
	{
		Widget = CreateWidget<UDoborokuKeyGuideWidget>(PC, UDoborokuKeyGuideWidget::StaticClass());
		if (!Widget) return true;
		Widget->AddToViewport(800);
	}
	Widget->SetVisibility(ESlateVisibility::HitTestInvisible);
	Widget->SetRenderOpacity(bTile ? 0.f : 1.f);   // the place is known one tick later
	Widget->Show(Hints, bBoth || Use == 1, bBoth || Use == 2, bTile ? UDoborokuKeyGuideWidget::EPlace::BesideNext
		// the bridge inspection has its table of points along the bottom, and the magnifiers start above it: the sky is free
		: Key.StartsWith(TEXT("Lvl_BridgeInspection")) && Key.Contains(TEXT("_play")) ? UDoborokuKeyGuideWidget::EPlace::UnderClock
		: Key.Contains(TEXT("_play")) && Humans <= 1 ? UDoborokuKeyGuideWidget::EPlace::Corner
		: Key.StartsWith(TEXT("title")) ? UDoborokuKeyGuideWidget::EPlace::BetweenButtons : UDoborokuKeyGuideWidget::EPlace::Middle, 24);
	Shown = Key;
	return true;
}
