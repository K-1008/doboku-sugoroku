#include "DoborokuMasuMenu.h"
#include "DoborokuReflection.h"
#include "DoborokuDiceTurnWidget.h"   // UDoborokuNoFocusButton
#include "DoborokuImitationRecorder.h"
#include "DoborokuGameLibrary.h"

#include "Blueprint/WidgetTree.h"
#include "Blueprint/WidgetBlueprintLibrary.h"
#include "Components/Button.h"
#include "Components/CanvasPanel.h"
#include "Components/CanvasPanelSlot.h"
#include "Components/HorizontalBox.h"
#include "Components/HorizontalBoxSlot.h"
#include "Components/Image.h"
#include "Components/SizeBox.h"
#include "Components/Spacer.h"
#include "Components/TextBlock.h"
#include "Components/VerticalBox.h"
#include "Components/VerticalBoxSlot.h"
#include "Engine/DataTable.h"
#include "Engine/Font.h"
#include "Engine/Texture2D.h"
#include "Engine/World.h"
#include "Framework/Application/IInputProcessor.h"
#include "Framework/Application/SlateApplication.h"
#include "GameFramework/GameStateBase.h"
#include "GameFramework/PlayerController.h"
#include "InputCoreTypes.h"

using namespace DoborokuRefl;

class FDoborokuMasuMenuInput : public IInputProcessor
{
public:
	explicit FDoborokuMasuMenuInput(UDoborokuMasuMenu* W) : Widget(W) {}
	virtual void Tick(const float, FSlateApplication&, TSharedRef<ICursor>) override {}
	virtual bool HandleKeyDownEvent(FSlateApplication&, const FKeyEvent& E) override { UDoborokuMasuMenu* W = Widget.Get(); return W && W->HandleMenuKey(E.GetKey()); }
	virtual const TCHAR* GetDebugName() const override { return TEXT("DoborokuMasuMenu"); }
	TWeakObjectPtr<UDoborokuMasuMenu> Widget;
};

namespace
{
	const TCHAR* const MMTexDir = TEXT("/Game/UI/Common/Textures/");
	const TCHAR* const MMFontPath = TEXT("/Game/Doboroku/UI/Fonts/F_BIZUDGothicB.F_BIZUDGothicB");

	// layout (01 §6 / 02 §6), Content 1920x1080
	const float MMRowX = 363.f, MMRowY = 236.f, MMRowW = 1194.f, MMRowH = 100.f, MMRowStep = 114.f;
	const float MMBarX = 510.f, MMBtnX = 700.f;
	const float MMContentBottom = 1070.f;
	// BIZ UD Gothic's line box is taller than the mock font's: lift the label and open the ruby gap (PIE vs mock C)
	const float MMLabelLift = 12.f, MMRubyGap = 8.f;

	FLinearColor MMHex(uint32 Rgb) { return FLinearColor(FColor((Rgb >> 16) & 0xFF, (Rgb >> 8) & 0xFF, Rgb & 0xFF)); }

	UTexture2D* MMTex(const FString& N) { return N.IsEmpty() ? nullptr : LoadObject<UTexture2D>(nullptr, *(FString(MMTexDir) + N + TEXT(".") + N)); }

	FSlateBrush MMBrush(UTexture2D* T, float W, float H)
	{
		FSlateBrush B;
		B.SetResourceObject(T);
		B.ImageSize = FVector2D(W, H);
		B.DrawAs = ESlateBrushDrawType::Image;
		B.Tiling = ESlateBrushTileType::NoTile;
		return B;
	}

	UCanvasPanelSlot* MMPlace(UCanvasPanel* C, UWidget* W, float X, float Y, float Wd, float Ht)
	{
		UCanvasPanelSlot* S = C->AddChildToCanvas(W);
		S->SetAnchors(FAnchors(0.f, 0.f));
		S->SetAlignment(FVector2D(0.f, 0.f));
		S->SetAutoSize(false);
		S->SetOffsets(FMargin(X, Y, Wd, Ht));
		return S;
	}
	void MMMove(UWidget* W, float X, float Y, float Wd, float Ht)
	{
		if (UCanvasPanelSlot* S = W ? Cast<UCanvasPanelSlot>(W->Slot) : nullptr) S->SetOffsets(FMargin(X, Y, Wd, Ht));
	}
	/** auto-sized content centred in a box */
	void MMPlaceCentred(UCanvasPanel* C, UWidget* W, float X, float Y, float Wd, float Ht)
	{
		UCanvasPanelSlot* S = C->AddChildToCanvas(W);
		S->SetAnchors(FAnchors(0.f, 0.f));
		S->SetAutoSize(true);
		S->SetAlignment(FVector2D(0.5f, 0.5f));
		S->SetPosition(FVector2D(X + Wd * 0.5f, Y + Ht * 0.5f));
	}

	/** spec §5.1.4: UMG font size = px x 0.75 */
	FSlateFontInfo MMFont(float Px, float OutlinePx = 0.f, const FLinearColor& Outline = FLinearColor::Black)
	{
		FSlateFontInfo F;
		F.FontObject = LoadObject<UFont>(nullptr, MMFontPath);
		F.TypefaceFontName = TEXT("Bold");
		F.Size = FMath::RoundToInt(Px * 0.75f);
		F.OutlineSettings.OutlineSize = FMath::RoundToInt(OutlinePx);
		F.OutlineSettings.OutlineColor = Outline;
		return F;
	}
	UTextBlock* MMText(UWidgetTree* Tree, const FString& S, float Px, const FLinearColor& Col, float OutlinePx = 0.f, const FLinearColor& Outline = FLinearColor::Black)
	{
		UTextBlock* T = Tree->ConstructWidget<UTextBlock>(UTextBlock::StaticClass());
		T->SetFont(MMFont(Px, OutlinePx, Outline));
		T->SetColorAndOpacity(FSlateColor(Col));
		T->SetText(FText::FromString(S));
		T->SetJustification(ETextJustify::Center);
		T->SetVisibility(ESlateVisibility::HitTestInvisible);
		return T;
	}
	UHorizontalBoxSlot* MMAddH(UHorizontalBox* H, UWidget* W, EVerticalAlignment V, FMargin Pad = FMargin(0.f))
	{
		UHorizontalBoxSlot* S = H->AddChildToHorizontalBox(W);
		S->SetVerticalAlignment(V);
		S->SetHorizontalAlignment(HAlign_Left);
		S->SetPadding(Pad);
		return S;
	}

	void MMCategoryColours(const FString& Cat, FLinearColor& Fill, FLinearColor& Outline)
	{
		if (Cat == TEXT("便利")) { Fill = MMHex(0x8FD3FF); Outline = MMHex(0x123A66); }
		else if (Cat == TEXT("発展")) { Fill = MMHex(0xFFB870); Outline = MMHex(0x6B3410); }
		else { Fill = MMHex(0x7CE38A); Outline = MMHex(0x1F4A1F); }
	}

	UButton* MMHitButton(UWidgetTree* Tree)
	{
		UButton* B = Tree->ConstructWidget<UButton>(UDoborokuNoFocusButton::StaticClass());
		FButtonStyle St;
		FSlateBrush None; None.DrawAs = ESlateBrushDrawType::NoDrawType;
		St.SetNormal(None); St.SetHovered(None); St.SetPressed(None); St.SetDisabled(None);
		St.NormalPadding = FMargin(0.f); St.PressedPadding = FMargin(0.f);
		B->SetStyle(St);
		return B;
	}

	bool MMSetBool(UObject* O, FName N, bool V)
	{
		if (O) if (FBoolProperty* P = FindFProperty<FBoolProperty>(O->GetClass(), N)) { P->SetPropertyValue_InContainer(O, V); return true; }
		return false;
	}

	// fallbacks when the DataTables are missing (same values as the CSVs)
	struct FMMBuild { const TCHAR* Id; const TCHAR* Seg; int32 BC, BP, UC, UP; const TCHAR* Cat; const TCHAR* Icon; };
	const FMMBuild MMBuilds[5] = {
		{ TEXT("Road"),   TEXT("道路舗装:どうろほそう"), 3, 2, 2, 1, TEXT("便利"), TEXT("T_Icon_Road") },
		{ TEXT("Levee"),  TEXT("堤防:ていぼう"), 3, 2, 2, 1, TEXT("安全"), TEXT("T_Icon_Levee") },
		{ TEXT("Bridge"), TEXT("橋:はし"), 4, 3, 3, 1, TEXT("便利"), TEXT("T_Icon_Bridge") },
		{ TEXT("Sewage"), TEXT("下水処理場:げすいしょりじょう"), 4, 3, 3, 1, TEXT("発展"), TEXT("T_Icon_Sewage") },
		{ TEXT("Dam"),    TEXT("ダム"), 5, 4, 4, 1, TEXT("安全"), TEXT("T_Icon_Dam") },
	};
	struct FMMPrev { const TCHAR* Id; const TCHAR* Seg; int32 Cost, Point; const TCHAR* Req; const TCHAR* Icon; };
	const FMMPrev MMPrevs[4] = {
		{ TEXT("BridgeRetrofit"),   TEXT("橋:はし|の|耐震補強:たいしんほきょう"), 2, 1, TEXT("Bridge"), TEXT("T_Icon_Bridge") },
		{ TEXT("BuildingRetrofit"), TEXT("建物:たてもの|の|耐震補強:たいしんほきょう"), 3, 2, TEXT(""), TEXT("T_Icon_BuildingRetrofit") },
		{ TEXT("Floodgate"),        TEXT("水門:すいもん"), 3, 2, TEXT(""), TEXT("T_Icon_Floodgate") },
		{ TEXT("RetainingWall"),    TEXT("擁壁:ようへき"), 4, 3, TEXT(""), TEXT("T_Icon_RetainingWall") },
	};
	// game-bound extras (rules 7.2): repairs of DT_Damages rows 0..5, icon of the facility that protects it
	struct FMMRepair { const TCHAR* Seg; const TCHAR* Icon; int32 Cost; };
	const FMMRepair MMRepairs[6] = {
		{ TEXT("川:かわ|の|氾濫:はんらん|の|修復:しゅうふく"), TEXT("T_Icon_Repair_Dam"), 1 },
		{ TEXT("市街地:しがいち|の|浸水:しんすい|の|修復:しゅうふく"), TEXT("T_Icon_Repair_UrbanFlood"), 1 },
		{ TEXT("下水:げすい|の|逆流:ぎゃくりゅう|の|修復:しゅうふく"), TEXT("T_Icon_Repair_Sewage"), 1 },
		{ TEXT("土砂:どしゃ|崩:くず|れの|修復:しゅうふく"), TEXT("T_Icon_Repair_Landslide"), 1 },
		{ TEXT("橋:はし|の|損傷:そんしょう|の|修復:しゅうふく"), TEXT("T_Icon_Repair_Bridge"), 1 },
		{ TEXT("建物:たてもの|の|損傷:そんしょう|の|修復:しゅうふく"), TEXT("T_Icon_Repair_Building"), 1 },
	};

	/** Calls a BP info function (optional int input); returns its FString output and the bool outputs in order. */
	void MMCallInfo(UObject* O, FName Func, int32 Index, bool bHasIndex, FString& OutStr, TArray<bool>& OutBools)
	{
		OutBools.Reset();
		UFunction* F = O ? O->FindFunction(Func) : nullptr;
		if (!F) return;
		uint8* Buf = static_cast<uint8*>(FMemory_Alloca(FMath::Max<int32>(F->ParmsSize, 1)));
		FMemory::Memzero(Buf, F->ParmsSize);
		for (TFieldIterator<FProperty> It(F); It && It->HasAnyPropertyFlags(CPF_Parm); ++It) It->InitializeValue_InContainer(Buf);
		for (TFieldIterator<FProperty> It(F); It && It->HasAnyPropertyFlags(CPF_Parm); ++It)
			if (!It->HasAnyPropertyFlags(CPF_OutParm | CPF_ReturnParm) && bHasIndex)
				if (const FIntProperty* IP = CastField<FIntProperty>(*It)) IP->SetPropertyValue_InContainer(Buf, Index);
		O->ProcessEvent(F, Buf);
		for (TFieldIterator<FProperty> It(F); It && It->HasAnyPropertyFlags(CPF_Parm); ++It)
		{
			if (!It->HasAnyPropertyFlags(CPF_OutParm | CPF_ReturnParm)) continue;
			if (const FBoolProperty* B = CastField<FBoolProperty>(*It)) OutBools.Add(B->GetPropertyValue_InContainer(Buf));
			else if (const FStrProperty* S = CastField<FStrProperty>(*It)) OutStr = S->GetPropertyValue_InContainer(Buf);
		}
		for (TFieldIterator<FProperty> It(F); It && It->HasAnyPropertyFlags(CPF_Parm); ++It) It->DestroyValue_InContainer(Buf);
	}
	int32 MMParse(const FString& S, const TCHAR* Key, int32 Def)
	{
		const int32 At = S.Find(Key);
		if (At == INDEX_NONE) return Def;
		int32 I = At + FCString::Strlen(Key), V = 0, N = 0;
		while (I < S.Len() && (S[I] == TEXT(' ') || S[I] == TEXT('+') || S[I] == TEXT('＋'))) ++I;
		while (I < S.Len() && FChar::IsDigit(S[I])) { V = V * 10 + (S[I] - TEXT('0')); ++I; ++N; }
		return N ? V : Def;
	}

	EFacilityState MMFacility(UObject* GS, int32 I)
	{
		if (GetStructArrayBool(GS, TEXT("MajorConstructionStates"), I, TEXT("IsUpgraded"))) return EFacilityState::Upgraded;
		if (GetStructArrayBool(GS, TEXT("MajorConstructionStates"), I, TEXT("IsBuilt"))) return EFacilityState::Built;
		return EFacilityState::NotBuilt;
	}
}

// ------------------------------------------------------------------------------------------------ UDoborokuOptionRow

void UDoborokuOptionRow::SetupRow(const FString& InSegments, UTexture2D* InIcon, UTexture2D* InIconDisabled, EOptionRowState InState, EOptionRowMark InMark,
	const FText& InTagText, EOptionRowTagStyle InTagStyle, int32 InCost, const FString& InCategory, int32 InPoint)
{
	Segments = InSegments; Icon = InIcon; IconDisabled = InIconDisabled; State = InState; Mark = InMark;
	TagText = InTagText; TagStyle = InTagStyle; Cost = InCost; Category = InCategory; Point = InPoint;
	Apply();
}

void UDoborokuOptionRow::SetRowState(EOptionRowState InState)
{
	if (State == InState) return;
	State = InState;
	Apply();
}

TSharedRef<SWidget> UDoborokuOptionRow::RebuildWidget()
{
	if (WidgetTree && !WidgetTree->RootWidget) BuildTree();
	TSharedRef<SWidget> W = Super::RebuildWidget();
	Apply();
	return W;
}

void UDoborokuOptionRow::SynchronizeProperties()
{
	Super::SynchronizeProperties();
	Apply();
}

void UDoborokuOptionRow::BuildTree()
{
	USizeBox* Root = WidgetTree->ConstructWidget<USizeBox>(USizeBox::StaticClass(), TEXT("SizeBox_Row"));
	Root->SetWidthOverride(MMRowW);
	Root->SetHeightOverride(MMRowH);
	Root->SetClipping(EWidgetClipping::Inherit);
	WidgetTree->RootWidget = Root;
	Canvas = WidgetTree->ConstructWidget<UCanvasPanel>(UCanvasPanel::StaticClass(), TEXT("CanvasPanel_Row"));
	Canvas->SetClipping(EWidgetClipping::Inherit);
	Root->AddChild(Canvas);

	ImgRowBase = WidgetTree->ConstructWidget<UImage>(UImage::StaticClass(), TEXT("Img_RowBase"));
	MMPlace(Canvas, ImgRowBase, 0, 0, 1194, 100);
	ImgIcon = WidgetTree->ConstructWidget<UImage>(UImage::StaticClass(), TEXT("Img_Icon"));
	MMPlace(Canvas, ImgIcon, 20, 8, 184, 84);
	ImgMark = WidgetTree->ConstructWidget<UImage>(UImage::StaticClass(), TEXT("Img_Mark"));
	MMPlace(Canvas, ImgMark, 164, 48, 44, 44);
	HBLabel = WidgetTree->ConstructWidget<UHorizontalBox>(UHorizontalBox::StaticClass(), TEXT("HB_Label"));
	MMPlace(Canvas, HBLabel, 262, 4, 438, 88);
	ImgBadge = WidgetTree->ConstructWidget<UImage>(UImage::StaticClass(), TEXT("Img_Badge"));
	MMPlace(Canvas, ImgBadge, 716, 12, 460, 76);
	TxtCost = WidgetTree->ConstructWidget<UHorizontalBox>(UHorizontalBox::StaticClass(), TEXT("Txt_Cost"));
	MMPlaceCentred(Canvas, TxtCost, 716, 12, 230, 76);
	TxtPoint = WidgetTree->ConstructWidget<UHorizontalBox>(UHorizontalBox::StaticClass(), TEXT("Txt_Point"));
	MMPlaceCentred(Canvas, TxtPoint, 946, 12, 230, 76);
	for (UWidget* W : { (UWidget*)ImgRowBase, (UWidget*)ImgIcon, (UWidget*)ImgMark, (UWidget*)HBLabel, (UWidget*)ImgBadge, (UWidget*)TxtCost, (UWidget*)TxtPoint })
		W->SetVisibility(ESlateVisibility::HitTestInvisible);
	BuiltLabelKey.Reset();
}

void UDoborokuOptionRow::RebuildLabel()
{
	const bool bDis = State == EOptionRowState::Disabled;
	const FString Key = Segments + TEXT("#") + TagText.ToString() + FString::Printf(TEXT("#%d#%d"), (int32)bDis, (int32)TagStyle);
	if (Key == BuiltLabelKey) return;
	BuiltLabelKey = Key;
	HBLabel->ClearChildren();
	TArray<FString> Parts;
	Segments.ParseIntoArray(Parts, TEXT("|"), true);
	const FLinearColor BaseCol = bDis ? MMHex(0x77736D) : MMHex(0x2A1F16);
	const FLinearColor RubyCol = bDis ? MMHex(0x8A8680) : MMHex(0x4A3A2C);
	for (const FString& P : Parts)
	{
		FString Base = P, Ruby;
		P.Split(TEXT(":"), &Base, &Ruby);
		UVerticalBox* VB = WidgetTree->ConstructWidget<UVerticalBox>(UVerticalBox::StaticClass());
		USizeBox* RubyBox = WidgetTree->ConstructWidget<USizeBox>(USizeBox::StaticClass());
		RubyBox->SetHeightOverride(22.f);
		if (!Ruby.IsEmpty())
		{
			UTextBlock* R = MMText(WidgetTree, Ruby, 17, RubyCol);
			RubyBox->AddChild(R);
		}
		UVerticalBoxSlot* RS = VB->AddChildToVerticalBox(RubyBox);
		RS->SetHorizontalAlignment(HAlign_Center);
		RS->SetPadding(FMargin(0.f, 0.f, 0.f, MMRubyGap));
		UVerticalBoxSlot* BS = VB->AddChildToVerticalBox(MMText(WidgetTree, Base, 40, BaseCol));
		BS->SetHorizontalAlignment(HAlign_Center);
		MMAddH(HBLabel, VB, VAlign_Bottom, FMargin(0.f, 0.f, 0.f, MMLabelLift));
	}
	if (!TagText.IsEmpty())
	{
		UTextBlock* Tag = TagStyle == EOptionRowTagStyle::Accent && !bDis
			? MMText(WidgetTree, TagText.ToString(), 20, MMHex(0xE8661A), 3, FLinearColor::White)
			: MMText(WidgetTree, TagText.ToString(), 20, MMHex(0x6E6A64));
		MMAddH(HBLabel, Tag, VAlign_Bottom, FMargin(12.f, 0.f, 0.f, 9.f + MMLabelLift));
	}
}

void UDoborokuOptionRow::Apply()
{
	if (!ImgRowBase) return;
	const bool bDis = State == EOptionRowState::Disabled;
	const bool bSel = State == EOptionRowState::Selected;
	if (bSel) { ImgRowBase->SetBrush(MMBrush(MMTex(TEXT("T_Row_Selected")), 1222, 128)); MMMove(ImgRowBase, -14, -14, 1222, 128); }
	else { ImgRowBase->SetBrush(MMBrush(MMTex(bDis ? TEXT("T_Row_Disabled") : TEXT("T_Row_Normal")), 1194, 100)); MMMove(ImgRowBase, 0, 0, 1194, 100); }
	UTexture2D* I = bDis && IconDisabled ? IconDisabled.Get() : Icon.Get();
	ImgIcon->SetBrush(MMBrush(I, 184, 84));
	ImgIcon->SetVisibility(I ? ESlateVisibility::HitTestInvisible : ESlateVisibility::Collapsed);
	const TCHAR* MarkTex = Mark == EOptionRowMark::Lock ? TEXT("T_Mark_Lock")
		: Mark == EOptionRowMark::Up ? (bDis ? TEXT("T_Mark_Up_Disabled") : TEXT("T_Mark_Up"))
		: Mark == EOptionRowMark::Star ? TEXT("T_Mark_Star") : nullptr;
	if (MarkTex) { ImgMark->SetBrush(MMBrush(MMTex(MarkTex), 44, 44)); ImgMark->SetVisibility(ESlateVisibility::HitTestInvisible); }
	else ImgMark->SetVisibility(ESlateVisibility::Collapsed);
	ImgBadge->SetBrush(MMBrush(MMTex(bDis ? TEXT("T_Badge_Disabled") : TEXT("T_Badge_Normal")), 460, 76));

	RebuildLabel();

	const FLinearColor White = bDis ? MMHex(0xEDEDEA) : FLinearColor::White;
	const FLinearColor Edge = bDis ? MMHex(0x6A6A6A) : MMHex(0x4A3423);
	TxtCost->ClearChildren();
	MMAddH(TxtCost, MMText(WidgetTree, TEXT("費用"), 26, White, 3, Edge), VAlign_Bottom, FMargin(0, 0, 4, 6));
	MMAddH(TxtCost, MMText(WidgetTree, FString::FromInt(Cost), 46, White, 4, Edge), VAlign_Bottom);
	MMAddH(TxtCost, MMText(WidgetTree, TEXT("枚"), 26, White, 3, Edge), VAlign_Bottom, FMargin(2, 0, 0, 6));
	FLinearColor CatFill, CatEdge;
	MMCategoryColours(Category, CatFill, CatEdge);
	if (bDis) { CatFill = MMHex(0xD2D6D0); CatEdge = MMHex(0x6A6A6A); }
	TxtPoint->ClearChildren();
	MMAddH(TxtPoint, MMText(WidgetTree, Category, 34, CatFill, 4, CatEdge), VAlign_Bottom, FMargin(0, 0, 10, 2));
	MMAddH(TxtPoint, MMText(WidgetTree, FString::Printf(TEXT("+%d"), Point), 42, White, 4, Edge), VAlign_Bottom);
}

// ---------------------------------------------------------------------------------------------- UDoborokuPlayerPanel

void UDoborokuPlayerPanel::SetupPanel(int32 InPlayerNumber, int32 InCoins)
{
	PlayerNumber = InPlayerNumber; Coins = InCoins;
	Apply();
}

TSharedRef<SWidget> UDoborokuPlayerPanel::RebuildWidget()
{
	if (WidgetTree && !WidgetTree->RootWidget)
	{
		USizeBox* Root = WidgetTree->ConstructWidget<USizeBox>(USizeBox::StaticClass(), TEXT("SizeBox_Panel"));
		Root->SetWidthOverride(392); Root->SetHeightOverride(138);
		WidgetTree->RootWidget = Root;
		UCanvasPanel* C = WidgetTree->ConstructWidget<UCanvasPanel>(UCanvasPanel::StaticClass(), TEXT("CanvasPanel_Panel"));
		Root->AddChild(C);
		ImgPlayerPanel = WidgetTree->ConstructWidget<UImage>(UImage::StaticClass(), TEXT("Img_PlayerPanel"));
		MMPlace(C, ImgPlayerPanel, 0, 0, 392, 138);
		UHorizontalBox* H = WidgetTree->ConstructWidget<UHorizontalBox>(UHorizontalBox::StaticClass(), TEXT("Txt_CoinCount"));
		MMPlaceCentred(C, H, 201, 81, 165, 39);
		TxtNumber = MMText(WidgetTree, TEXT("3"), 32, MMHex(0x1C2448));
		MMAddH(H, TxtNumber, VAlign_Bottom, FMargin(0, 0, 6, 0));
		MMAddH(H, MMText(WidgetTree, TEXT("まい"), 20, MMHex(0x1C2448)), VAlign_Bottom, FMargin(0, 0, 0, 3));
	}
	TSharedRef<SWidget> W = Super::RebuildWidget();
	Apply();
	return W;
}

void UDoborokuPlayerPanel::SynchronizeProperties() { Super::SynchronizeProperties(); Apply(); }

void UDoborokuPlayerPanel::Apply()
{
	if (!ImgPlayerPanel) return;
	const int32 Seat = FMath::Clamp(PlayerNumber, 1, 4);
	ImgPlayerPanel->SetBrush(MMBrush(MMTex(FString::Printf(TEXT("T_PlayerPanel_%dP"), Seat)), 392, 138));
	TxtNumber->SetText(FText::AsNumber(Coins));
}

// ----------------------------------------------------------------------------------------------- UDoborokuWarningBar

void UDoborokuWarningBar::SetMessage(const FText& InMessage)
{
	Message = InMessage;
	if (TxtWarning) TxtWarning->SetText(Message);
}

TSharedRef<SWidget> UDoborokuWarningBar::RebuildWidget()
{
	if (WidgetTree && !WidgetTree->RootWidget)
	{
		USizeBox* Root = WidgetTree->ConstructWidget<USizeBox>(USizeBox::StaticClass(), TEXT("SizeBox_Warning"));
		Root->SetWidthOverride(900); Root->SetHeightOverride(90);
		WidgetTree->RootWidget = Root;
		UCanvasPanel* C = WidgetTree->ConstructWidget<UCanvasPanel>(UCanvasPanel::StaticClass(), TEXT("CanvasPanel_Warning"));
		Root->AddChild(C);
		UImage* Base = WidgetTree->ConstructWidget<UImage>(UImage::StaticClass(), TEXT("Img_WarningBase"));
		Base->SetBrush(MMBrush(MMTex(TEXT("T_WarningBar")), 900, 90));
		MMPlace(C, Base, 0, 0, 900, 90);
		TxtWarning = MMText(WidgetTree, Message.ToString(), 30, MMHex(0xFFD91A));
		MMPlaceCentred(C, TxtWarning, 120, 0, 760, 90);
	}
	TSharedRef<SWidget> W = Super::RebuildWidget();
	if (TxtWarning) TxtWarning->SetText(Message);
	return W;
}

void UDoborokuWarningBar::SynchronizeProperties() { Super::SynchronizeProperties(); if (TxtWarning) TxtWarning->SetText(Message); }

// ------------------------------------------------------------------------------------------------- UDoborokuMasuMenu

UTexture2D* UDoborokuMasuMenu::CommonTex(const TCHAR* Name) { return MMTex(Name); }

UObject* UDoborokuMasuMenu::GetGS() const
{
	const UWorld* W = GetWorld();
	return W ? W->GetGameState() : nullptr;
}

FText UDoborokuMasuMenu::AllDisabledMessage() const
{
	return FText::FromString(TEXT("こうじコインが足りないため、今回は何もできません"));
}

TSharedRef<SWidget> UDoborokuMasuMenu::RebuildWidget()
{
	if (WidgetTree && !WidgetTree->RootWidget) BuildFrame();
	return Super::RebuildWidget();
}

void UDoborokuMasuMenu::BuildFrame()
{
	RootCanvas = WidgetTree->ConstructWidget<UCanvasPanel>(UCanvasPanel::StaticClass(), TEXT("MasuMenuRoot"));
	WidgetTree->RootWidget = RootCanvas;

	UImage* Dim = WidgetTree->ConstructWidget<UImage>(UImage::StaticClass(), TEXT("Img_Dim"));
	FSlateBrush DimBrush; DimBrush.DrawAs = ESlateBrushDrawType::Image; DimBrush.TintColor = FSlateColor(FLinearColor::White);
	Dim->SetBrush(DimBrush);
	Dim->SetColorAndOpacity(FLinearColor(0.f, 0.f, 0.f, 0.55f));
	UCanvasPanelSlot* DS = RootCanvas->AddChildToCanvas(Dim);
	DS->SetAnchors(FAnchors(0.f, 0.f, 1.f, 1.f));
	DS->SetOffsets(FMargin(0.f));

	USizeBox* Box = WidgetTree->ConstructWidget<USizeBox>(USizeBox::StaticClass(), TEXT("SizeBox_Content"));
	Box->SetWidthOverride(1920.f); Box->SetHeightOverride(1080.f);
	UCanvasPanelSlot* BS = RootCanvas->AddChildToCanvas(Box);
	BS->SetAnchors(FAnchors(0.5f, 0.5f));
	BS->SetAlignment(FVector2D(0.5f, 0.5f));
	BS->SetAutoSize(false);
	BS->SetOffsets(FMargin(0.f, 0.f, 1920.f, 1080.f));
	Content = WidgetTree->ConstructWidget<UCanvasPanel>(UCanvasPanel::StaticClass(), TEXT("CanvasPanel_Content"));
	Box->AddChild(Content);

	ImgHeader = WidgetTree->ConstructWidget<UImage>(UImage::StaticClass(), TEXT("Img_Header"));
	ImgHeader->SetVisibility(ESlateVisibility::HitTestInvisible);
	MMPlace(Content, ImgHeader, 262, 28, 1030, 187);
	PlayerPanel = WidgetTree->ConstructWidget<UDoborokuPlayerPanel>(UDoborokuPlayerPanel::StaticClass(), TEXT("WBP_PlayerPanel"));
	PlayerPanel->SetVisibility(ESlateVisibility::HitTestInvisible);
	MMPlace(Content, PlayerPanel, 1300, 40, 392, 138);
	WarningBar = WidgetTree->ConstructWidget<UDoborokuWarningBar>(UDoborokuWarningBar::StaticClass(), TEXT("Img_WarningBar"));
	WarningBar->SetVisibility(ESlateVisibility::Collapsed);
	MMPlace(Content, WarningBar, MMBarX, 812, 900, 90);
	ImgDoNothing = WidgetTree->ConstructWidget<UImage>(UImage::StaticClass(), TEXT("Btn_DoNothing"));
	ImgDoNothing->SetVisibility(ESlateVisibility::Collapsed);
	MMPlace(Content, ImgDoNothing, MMBtnX, 922, 520, 111);
	DoNothingHit = MMHitButton(WidgetTree);
	DoNothingHit->OnClicked.AddDynamic(this, &UDoborokuMasuMenu::OnHitClicked);
	DoNothingHit->OnHovered.AddDynamic(this, &UDoborokuMasuMenu::OnHitHovered);
	DoNothingHit->SetVisibility(ESlateVisibility::Collapsed);
	MMPlace(Content, DoNothingHit, MMBtnX, 922, 520, 111);
	ImgCursor = WidgetTree->ConstructWidget<UImage>(UImage::StaticClass(), TEXT("Img_Cursor"));
	ImgCursor->SetBrush(MMBrush(MMTex(TEXT("T_Cursor")), 62, 76));
	ImgCursor->SetVisibility(ESlateVisibility::Collapsed);
	MMPlace(Content, ImgCursor, 290, MMRowY + 12, 62, 76);
}

void UDoborokuMasuMenu::SynchronizeProperties()
{
	Super::SynchronizeProperties();
	if (IsDesignTime())
	{
		FString Mock = PreviewMock;
		const FString Cls = GetClass()->GetName();
		const int32 At = Cls.Find(TEXT("_Mock"));
		if (Mock.IsEmpty() && At != INDEX_NONE) Mock = Cls.Mid(At + 5).LeftChop(2);   // WBP_BuildMenu_MockC_C -> "C"
		if (Mock.IsEmpty()) Mock = TEXT("C");
		if (WidgetTree && !WidgetTree->RootWidget) BuildFrame();
		ApplyMock(Mock);
	}
}

void UDoborokuMasuMenu::NativeConstruct()
{
	Super::NativeConstruct();
	bDecided = false;
	UObject* GS = GetGS();
	bGameBound = false;
	if (bBindToGame && GS)
	{
		// hide the owning game WBP's own (old) contents
		if (UCanvasPanelSlot* S = Cast<UCanvasPanelSlot>(Slot)) { S->SetAnchors(FAnchors(0.f, 0.f, 1.f, 1.f)); S->SetOffsets(FMargin(0.f)); }
		if (UPanelWidget* P = Cast<UPanelWidget>(GetParent()))
		{
			TArray<UWidget*> Others;
			for (int32 I = 0; I < P->GetChildrenCount(); ++I) if (P->GetChildAt(I) != this) Others.Add(P->GetChildAt(I));
			// only hide them: removing a sibling here changes the parent's slot array while the owner is still
			// constructing its children ("Array has changed during ranged-for iteration" ensure, 2026-09-26)
			for (UWidget* W : Others) W->SetVisibility(ESlateVisibility::Collapsed);
		}
		BindFromGame();
	}
	if (!bGameBound)
	{
		FString Mock = PreviewMock;
		const FString Cls = GetClass()->GetName();
		const int32 At = Cls.Find(TEXT("_Mock"));
		if (Mock.IsEmpty() && At != INDEX_NONE) Mock = Cls.Mid(At + 5).LeftChop(2);
		if (!Mock.IsEmpty()) ApplyMock(Mock); else Present();
	}
	SetVisibility(ESlateVisibility::SelfHitTestInvisible);

	bOpen = true;
	HideHUD();
	SetIsFocusable(true);
	if (APlayerController* PC = GetOwningPlayer())
	{
		FInputModeUIOnly M;
		M.SetWidgetToFocus(TakeWidget());
		M.SetLockMouseToViewportBehavior(EMouseLockMode::DoNotLock);
		PC->SetInputMode(M);
	}
	SetKeyboardFocus();
	if (!Input.IsValid() && FSlateApplication::IsInitialized())
	{
		Input = MakeShared<FDoborokuMasuMenuInput>(this);
		FSlateApplication::Get().RegisterInputPreProcessor(Input);
	}
}

void UDoborokuMasuMenu::NativeDestruct()
{
	if (Input.IsValid())
	{
		Input->Widget.Reset();
		if (FSlateApplication::IsInitialized()) FSlateApplication::Get().UnregisterInputPreProcessor(Input);
		Input.Reset();
	}
	if (bOpen)
	{
		bOpen = false;
		RestoreHUD();
		if (APlayerController* PC = GetOwningPlayer()) PC->SetInputMode(FInputModeGameAndUI());
		FSlateApplication::Get().SetAllUserFocusToGameViewport();
	}
	Super::NativeDestruct();
}

void UDoborokuMasuMenu::HideHUD()
{
	HiddenHUD.Reset(); HiddenHUDVis.Reset();
	TArray<UUserWidget*> Found;
	UWidgetBlueprintLibrary::GetAllWidgetsOfClass(this, Found, UUserWidget::StaticClass(), true);
	UUserWidget* Owner = nullptr;
	for (UObject* O = GetOuter(); O; O = O->GetOuter()) if (UUserWidget* W = Cast<UUserWidget>(O)) { Owner = W; break; }
	for (UUserWidget* W : Found)
	{
		if (!W || W == this || W == Owner || !W->IsInViewport()) continue;
		if (!W->GetClass()->GetName().Contains(TEXT("HUD"))) continue;
		HiddenHUD.Add(W);
		HiddenHUDVis.Add(W->GetVisibility());
		W->SetVisibility(ESlateVisibility::Collapsed);
	}
}

void UDoborokuMasuMenu::RestoreHUD()
{
	for (int32 I = 0; I < HiddenHUD.Num(); ++I)
		if (HiddenHUD[I]) HiddenHUD[I]->SetVisibility(HiddenHUDVis[I]);
	HiddenHUD.Reset(); HiddenHUDVis.Reset();
}

void UDoborokuMasuMenu::Present()
{
	if (!Content) return;
	ImgHeader->SetBrush(MMBrush(HeaderTexture(), 1030, 187));
	PlayerPanel->SetupPanel(Seat, CoinCount);
	// rows: reuse / grow / shrink
	UClass* RowClass = LoadClass<UDoborokuOptionRow>(nullptr, TEXT("/Game/UI/Common/WBP_OptionRow.WBP_OptionRow_C"));
	if (!RowClass) RowClass = UDoborokuOptionRow::StaticClass();
	while (Rows.Num() < RowData.Num())
	{
		const int32 I = Rows.Num();
		UDoborokuOptionRow* R = WidgetTree->ConstructWidget<UDoborokuOptionRow>(RowClass, *FString::Printf(TEXT("Row_%d"), I));
		R->SetVisibility(ESlateVisibility::HitTestInvisible);
		MMPlace(Content, R, MMRowX, MMRowY + MMRowStep * I, MMRowW, MMRowH);
		Rows.Add(R);
		UButton* H = MMHitButton(WidgetTree);
		H->OnClicked.AddDynamic(this, &UDoborokuMasuMenu::OnHitClicked);
		H->OnHovered.AddDynamic(this, &UDoborokuMasuMenu::OnHitHovered);
		MMPlace(Content, H, MMRowX, MMRowY + MMRowStep * I, MMRowW, MMRowH);
		RowHits.Add(H);
	}
	for (int32 I = 0; I < Rows.Num(); ++I)
	{
		const bool bUsed = I < RowData.Num();
		Rows[I]->SetVisibility(bUsed ? ESlateVisibility::HitTestInvisible : ESlateVisibility::Collapsed);
		RowHits[I]->SetVisibility(bUsed ? ESlateVisibility::Visible : ESlateVisibility::Collapsed);
	}
	// keep the cursor / 何もしない / warning above the rows
	for (UWidget* W : { (UWidget*)WarningBar, (UWidget*)ImgDoNothing, (UWidget*)DoNothingHit, (UWidget*)ImgCursor })
	{
		UCanvasPanelSlot* S = Cast<UCanvasPanelSlot>(W->Slot);
		const FMargin O = S ? S->GetOffsets() : FMargin(0);
		Content->RemoveChild(W);
		MMPlace(Content, W, O.Left, O.Top, O.Right, O.Bottom);
	}
	if (Focus < 0 || !RowData.IsValidIndex(Focus) || !RowData[Focus].bSelectable)
	{
		Focus = -1;
		for (int32 I = 0; I < RowData.Num(); ++I) if (RowData[I].bSelectable) { Focus = I; break; }
	}
	Layout();
	Refresh();
}

void UDoborokuMasuMenu::Layout()
{
	const int32 N = RowData.Num();
	const bool bWarn = !AnySelectable();
	// rows + (warning 6+90, only when nothing is choosable) + 何もしない 20+111 must end above the Content bottom; shrink
	// the step if they would not. 何もしない is always offered (user 2026-09-27: saving coins for a bigger build is a
	// strategy), the warning bar only when nothing else can be chosen.
	const float Tail = (bWarn ? 6.f + 90.f : 0.f) + 20.f + 111.f;
	const float Avail = MMContentBottom - Tail - MMRowY;
	const float Step = N > 0 ? FMath::Min(MMRowStep, Avail / N) : MMRowStep;
	const float Scale = FMath::Min(1.f, Step / MMRowStep);
	RowScale = Scale;
	for (int32 I = 0; I < N; ++I)
	{
		const float Y = MMRowY + Step * I;
		MMMove(Rows[I], MMRowX, Y, MMRowW, MMRowH);
		Rows[I]->SetRenderTransformPivot(FVector2D(0.5f, 0.f));
		Rows[I]->SetRenderScale(FVector2D(Scale, Scale));
		MMMove(RowHits[I], MMRowX, Y, MMRowW, MMRowH * Scale);
	}
	const float BarY = MMRowY + Step * N + 6.f;
	MMMove(WarningBar, MMBarX, BarY, 900, 90);
	MMMove(DoNothingHit, MMBtnX, bWarn ? BarY + 110.f : MMRowY + Step * N + 20.f, 520, 111);
	WarningBar->SetMessage(AllDisabledMessage());
	WarningBar->SetVisibility(bWarn ? ESlateVisibility::HitTestInvisible : ESlateVisibility::Collapsed);
	ImgDoNothing->SetVisibility(ESlateVisibility::HitTestInvisible);
	DoNothingHit->SetVisibility(ESlateVisibility::Visible);
}

void UDoborokuMasuMenu::Refresh()
{
	for (int32 I = 0; I < RowData.Num() && I < Rows.Num(); ++I)
	{
		const FDoborokuMasuRow& D = RowData[I];
		const EOptionRowState St = !D.bSelectable ? EOptionRowState::Disabled : (I == Focus ? EOptionRowState::Selected : EOptionRowState::Normal);
		Rows[I]->SetupRow(D.Segments, D.Icon, D.IconDisabled, St, D.Mark, D.Tag, D.TagStyle, D.Cost, D.Category, D.Point);
	}
	if (Rows.IsValidIndex(Focus) && Focus >= 0)
	{
		const UCanvasPanelSlot* S = Cast<UCanvasPanelSlot>(Rows[Focus]->Slot);
		ImgCursor->SetVisibility(ESlateVisibility::HitTestInvisible);
		// unscaled: cursor 62x76 at x 290 (11 px left of the row), vertically centred on the 100-high row.
		// A shrunk row keeps its top centre, so its left edge moves in by W*(1-S)/2: scale the cursor and its gap too.
		const float Sc = RowScale;
		const float W = 62.f * Sc, H = 76.f * Sc;
		const float RowLeft = MMRowX + MMRowW * (1.f - Sc) * 0.5f;
		const float Top = S ? S->GetOffsets().Top : MMRowY;
		MMMove(ImgCursor, RowLeft - (MMRowX - 290.f - 62.f) * Sc - W, Top + (MMRowH * Sc - H) * 0.5f, W, H);
	}
	else ImgCursor->SetVisibility(ESlateVisibility::Collapsed);
	{
		const UCanvasPanelSlot* HS = Cast<UCanvasPanelSlot>(DoNothingHit->Slot);
		const float Y = HS ? HS->GetOffsets().Top : 922.f;
		const bool bSel = Focus < 0;
		ImgDoNothing->SetBrush(bSel ? MMBrush(MMTex(TEXT("T_Btn_DoNothing_Selected")), 550, 141) : MMBrush(MMTex(TEXT("T_Btn_DoNothing_Normal")), 520, 111));
		if (bSel) MMMove(ImgDoNothing, MMBtnX - 15.f, Y - 15.f, 550, 141); else MMMove(ImgDoNothing, MMBtnX, Y, 520, 111);
	}
}

bool UDoborokuMasuMenu::AnySelectable() const
{
	for (const FDoborokuMasuRow& R : RowData) if (R.bSelectable) return true;
	return false;
}

void UDoborokuMasuMenu::Move(int32 Dir)
{
	TArray<int32> Order;
	for (int32 I = 0; I < RowData.Num(); ++I) if (RowData[I].bSelectable) Order.Add(I);
	Order.Add(-1);   // 何もしない is always the last stop
	if (Order.Num() <= 1) return;
	int32 At = Order.IndexOfByKey(Focus);
	if (At == INDEX_NONE) At = 0;
	Focus = Order[(At + Dir + Order.Num()) % Order.Num()];
	Refresh();
}

void UDoborokuMasuMenu::Decide(int32 RowIndex)
{
	if (bDecided) return;
	if (RowData.IsValidIndex(RowIndex)) { if (!RowData[RowIndex].bSelectable) return; }
	bDecided = true;
	Confirm(RowData.IsValidIndex(RowIndex) ? RowIndex : -1);
}

void UDoborokuMasuMenu::CloseMenu()
{
	if (bGameBound)
		for (UObject* O = GetOuter(); O; O = O->GetOuter())
			if (UUserWidget* W = Cast<UUserWidget>(O)) { if (W != this) { W->RemoveFromParent(); return; } }
	RemoveFromParent();
}

void UDoborokuMasuMenu::OnHitHovered()
{
	for (int32 I = 0; I < RowHits.Num() && I < RowData.Num(); ++I)
		if (RowHits[I]->IsHovered()) { if (RowData[I].bSelectable && Focus != I) { Focus = I; Refresh(); } return; }
	if (DoNothingHit->IsHovered() && Focus != -1) { Focus = -1; Refresh(); }
}

void UDoborokuMasuMenu::OnHitClicked()
{
	for (int32 I = 0; I < RowHits.Num() && I < RowData.Num(); ++I)
		if (RowHits[I]->IsHovered()) { Decide(I); return; }
	if (DoNothingHit->IsHovered()) Decide(-1);
}

void UDoborokuMasuMenu::DebugAutoChoose()
{
	TArray<int32> Ok;
	for (int32 I = 0; I < RowData.Num(); ++I) if (RowData[I].bSelectable) Ok.Add(I);
	TGuardValue<bool> Guard(bDebugChoosing, true);
	Decide(Ok.Num() ? Ok[FMath::RandRange(0, Ok.Num() - 1)] : -1);
}

bool UDoborokuMasuMenu::HandleMenuKey(const FKey& K)
{
	if (!bOpen || bDecided || !IsVisible()) return false;
	if (K == EKeys::Up || K == EKeys::W || K == EKeys::Gamepad_DPad_Up || K == EKeys::Gamepad_LeftStick_Up) { Move(-1); return true; }
	if (K == EKeys::Down || K == EKeys::S || K == EKeys::Gamepad_DPad_Down || K == EKeys::Gamepad_LeftStick_Down) { Move(1); return true; }
	if (K == EKeys::Enter || K == EKeys::SpaceBar || K == EKeys::Gamepad_FaceButton_Bottom) { Decide(Focus); return true; }
	return false;
}

FReply UDoborokuMasuMenu::NativeOnKeyDown(const FGeometry& InGeometry, const FKeyEvent& InKeyEvent)
{
	return HandleMenuKey(InKeyEvent.GetKey()) ? FReply::Handled() : Super::NativeOnKeyDown(InGeometry, InKeyEvent);
}

void UDoborokuMasuMenu::NativeTick(const FGeometry& MyGeometry, float InDeltaTime)
{
	Super::NativeTick(MyGeometry, InDeltaTime);
}

UUserWidget* UDoborokuMasuMenu::OpenMasuMenuMock(const UObject* WorldContextObject, bool bBuild, const FString& Mock)
{
	UWorld* W = GEngine ? GEngine->GetWorldFromContextObject(WorldContextObject, EGetWorldErrorMode::ReturnNull) : nullptr;
	if (!W) return nullptr;
	UClass* C = bBuild ? LoadClass<UDoborokuMasuMenu>(nullptr, TEXT("/Game/UI/BuildMenu/WBP_BuildMenu.WBP_BuildMenu_C"))
		: LoadClass<UDoborokuMasuMenu>(nullptr, TEXT("/Game/UI/DisasterMenu/WBP_DisasterMenu.WBP_DisasterMenu_C"));
	if (!C) C = bBuild ? UDoborokuBuildMenu::StaticClass() : UDoborokuDisasterMenu::StaticClass();
	APlayerController* PC = W->GetFirstPlayerController();
	UDoborokuMasuMenu* M = PC ? CreateWidget<UDoborokuMasuMenu>(PC, C) : CreateWidget<UDoborokuMasuMenu>(W, C);
	if (!M) return nullptr;
	M->bBindToGame = false;
	M->PreviewMock = Mock;
	M->AddToViewport(100);
	return M;
}

// ------------------------------------------------------------------------------------------------ UDoborokuBuildMenu

UTexture2D* UDoborokuBuildMenu::HeaderTexture() const { return MMTex(TEXT("T_Header_Build")); }

FText UDoborokuBuildMenu::AllDisabledMessage() const
{
	return bAllUpgraded ? FText::FromString(TEXT("もう つくれるものが ありません")) : Super::AllDisabledMessage();
}

void UDoborokuBuildMenu::Setup(int32 PlayerNumber, int32 Coins, const TMap<FName, EFacilityState>& FacilityStates)
{
	Seat = FMath::Clamp(PlayerNumber, 1, 4);
	CoinCount = Coins;
	RowData.Reset();
	const UDataTable* DT = LoadObject<UDataTable>(nullptr, TEXT("/Game/UI/BuildMenu/DT_BuildOptions.DT_BuildOptions"));
	bAllUpgraded = true;
	for (int32 I = 0; I < 5; ++I)
	{
		const FMMBuild& B = MMBuilds[I];
		FDoborokuMasuRow R;
		R.Id = B.Id;
		R.Action = I;
		R.Segments = B.Seg; R.Category = B.Cat;
		int32 BC = B.BC, BP = B.BP, UC = B.UC, UP = B.UP;
		R.Icon = MMTex(B.Icon); R.IconDisabled = MMTex(FString(B.Icon) + TEXT("_Disabled"));
		if (const FBuildOption* O = DT ? DT->FindRow<FBuildOption>(R.Id, TEXT("BuildMenu"), false) : nullptr)
		{
			R.Segments = O->Segments; R.Category = O->Category;
			BC = O->BuildCost; BP = O->BuildPoint; UC = O->UpgradeCost; UP = O->UpgradePoint;
			if (UTexture2D* T = O->Icon.LoadSynchronous()) R.Icon = T;
			if (UTexture2D* T = O->IconDisabled.LoadSynchronous()) R.IconDisabled = T;
		}
		const EFacilityState* St = FacilityStates.Find(R.Id);
		const EFacilityState S = St ? *St : EFacilityState::NotBuilt;
		if (S != EFacilityState::Upgraded) bAllUpgraded = false;
		switch (S)
		{
		case EFacilityState::NotBuilt:
			R.Cost = BC; R.Point = BP; R.bSelectable = Coins >= BC; R.Mark = EOptionRowMark::None;
			break;
		case EFacilityState::Built:
			R.Cost = UC; R.Point = UP; R.bSelectable = Coins >= UC; R.Mark = EOptionRowMark::Up;
			R.Tag = FText::FromString(TEXT("グレードアップ")); R.TagStyle = R.bSelectable ? EOptionRowTagStyle::Accent : EOptionRowTagStyle::Muted;
			break;
		default:
			R.Cost = UC; R.Point = UP; R.bSelectable = false; R.Mark = EOptionRowMark::Star;
			R.Tag = FText::FromString(TEXT("グレードアップずみ")); R.TagStyle = EOptionRowTagStyle::Muted;
			break;
		}
		R.Action = I + (S == EFacilityState::Built ? 100 : 0);   // 100+ = grade-up
		RowData.Add(R);
	}
	Present();
}

void UDoborokuBuildMenu::BindFromGame()
{
	UObject* GS = GetGS();
	UObject* P = GetObj(GS, TEXT("ConstructionChoicePlayer"));
	if (!P) return;
	bGameBound = true;
	TMap<FName, EFacilityState> States;
	for (int32 I = 0; I < 5; ++I) States.Add(MMBuilds[I].Id, MMFacility(GS, I));
	Setup(GetInt(P, TEXT("PlayerNumber"), 1), GetInt(P, TEXT("Coins")), States);
	// a damage this facility protects against is still active -> repair first (2026-09-27 rule)
	bool bChanged = false;
	for (int32 I = 0; I < 5 && I < RowData.Num(); ++I)
	{
		FDoborokuMasuRow& R = RowData[I];
		if (R.Mark == EOptionRowMark::Star || !UDoborokuGameLibrary::IsBlockedByDamage(GS, false, I)) continue;
		R.bSelectable = false; R.Mark = EOptionRowMark::Lock;
		R.Tag = FText::FromString(TEXT("しゅうふくしてから")); R.TagStyle = EOptionRowTagStyle::Muted;
		bChanged = true;
	}
	if (bChanged) Present();
}

void UDoborokuBuildMenu::ApplyMock(const FString& Mock)
{
	TMap<FName, EFacilityState> S;
	const TCHAR* Ids[5] = { TEXT("Road"), TEXT("Levee"), TEXT("Bridge"), TEXT("Sewage"), TEXT("Dam") };
	if (Mock == TEXT("E"))
	{
		for (const TCHAR* Id : Ids) S.Add(Id, EFacilityState::Upgraded);
		Setup(4, 6, S);
		return;
	}
	S.Add(TEXT("Road"), EFacilityState::Built);
	S.Add(TEXT("Sewage"), EFacilityState::Upgraded);
	if (Mock == TEXT("D")) { Setup(3, 1, S); return; }
	Setup(1, 4, S);
	// mock C: 堤防 is the selected row
	if (RowData.IsValidIndex(1) && RowData[1].bSelectable) { Focus = 1; Present(); }
}

void UDoborokuBuildMenu::Confirm(int32 RowIndex)
{
	const bool bUpgrade = RowData.IsValidIndex(RowIndex) && RowData[RowIndex].Action >= 100;
	const FName Id = RowData.IsValidIndex(RowIndex) ? RowData[RowIndex].Id : NAME_None;
	if (RowIndex < 0) OnDoNothingConfirmed.Broadcast();
	else if (bUpgrade) OnUpgradeConfirmed.Broadcast(Id);
	else OnBuildConfirmed.Broadcast(Id);
	UE_LOG(LogTemp, Log, TEXT("BuildMenu: %s %s"), RowIndex < 0 ? TEXT("DoNothing") : (bUpgrade ? TEXT("Upgrade") : TEXT("Build")), *Id.ToString());
	if (bGameBound)
	{
		UObject* GS = GetGS();
		// the game submits either a build or a grade-up; since 2026-09-26 (spec 01 §1) a grade-up of a finished
		// facility is allowed while others are still unbuilt, so the mode follows the chosen row
		// imitation learning demo (2026-09-27): snapshot the state before the game applies the human's choice
		UObject* Chooser = GetObj(GS, TEXT("ConstructionChoicePlayer"));
		DoborokuImitation::FConstructionSample Before;
		const bool bDemo = GetBool(GS, TEXT("bConstructionChoicePending")) && Chooser && !GetBool(Chooser, TEXT("IsCPUPlayer"))
			&& DoborokuImitation::GatherConstructionSample(GS, Chooser, Before);
		const int32 DemoAction = RowIndex < 0 ? DoborokuImitation::ActionDoNothing : (RowData[RowIndex].Action % 100) + (bUpgrade ? DoborokuImitation::FacilityNum : 0);
		if (RowIndex >= 0) MMSetBool(GS, TEXT("bConstructionUpgradeMode"), bUpgrade);
		Call(GS, TEXT("SubmitConstructionChoice"), { RowIndex < 0 ? -1 : RowData[RowIndex].Action % 100 });
		if (bDemo)
			if (UDoborokuImitationRecorder* Rec = UDoborokuImitationRecorder::Get(this))
				Rec->RecordConstructionDecision(GS, Chooser, Before, DemoAction, DoborokuImitation::WasConstructionActionApplied(GS, DemoAction, Before),
					bDebugChoosing ? TEXT("test_driver") : TEXT("human_input"));
	}
	CloseMenu();
}

// ---------------------------------------------------------------------------------------------- UDoborokuDisasterMenu

UTexture2D* UDoborokuDisasterMenu::HeaderTexture() const { return MMTex(TEXT("T_Header_Disaster")); }

void UDoborokuDisasterMenu::Setup(int32 PlayerNumber, int32 Coins, const TArray<FName>& BuiltDisasterIDs, const TMap<FName, EFacilityState>& FacilityStates)
{
	Seat = FMath::Clamp(PlayerNumber, 1, 4);
	CoinCount = Coins;
	RowData.Reset();
	const UDataTable* DT = LoadObject<UDataTable>(nullptr, TEXT("/Game/UI/DisasterMenu/DT_DisasterOptions.DT_DisasterOptions"));
	for (int32 I = 0; I < 4; ++I)
	{
		const FMMPrev& B = MMPrevs[I];
		FDoborokuMasuRow R;
		R.Id = B.Id; R.Action = I; R.Segments = B.Seg; R.Category = TEXT("安全");
		R.Cost = B.Cost; R.Point = B.Point;
		FString Req = B.Req;
		R.Icon = MMTex(B.Icon); R.IconDisabled = MMTex(FString(B.Icon) + TEXT("_Disabled"));
		if (const FDisasterOption* O = DT ? DT->FindRow<FDisasterOption>(R.Id, TEXT("DisasterMenu"), false) : nullptr)
		{
			R.Segments = O->Segments; R.Category = O->Category; R.Cost = O->Cost; R.Point = O->Point; Req = O->RequiredFacility;
			if (UTexture2D* T = O->Icon.LoadSynchronous()) R.Icon = T;
			if (UTexture2D* T = O->IconDisabled.LoadSynchronous()) R.IconDisabled = T;
		}
		const EFacilityState* ReqSt = Req.IsEmpty() ? nullptr : FacilityStates.Find(FName(*Req));
		const bool bReqMissing = !Req.IsEmpty() && (!ReqSt || *ReqSt == EFacilityState::NotBuilt);
		if (BuiltDisasterIDs.Contains(R.Id)) { R.bSelectable = false; R.Tag = FText::FromString(TEXT("かんせいずみ")); }
		else if (bReqMissing) { R.bSelectable = false; R.Mark = EOptionRowMark::Lock; R.Tag = FText::FromString(TEXT("橋ができてから")); }
		else R.bSelectable = Coins >= R.Cost;
		R.TagStyle = EOptionRowTagStyle::Muted;
		RowData.Add(R);
	}
	Present();
}

void UDoborokuDisasterMenu::BindFromGame()
{
	UObject* GS = GetGS();
	UObject* P = GetObj(GS, TEXT("PreventionChoicePlayer"));
	if (!P) return;
	bGameBound = true;
	TMap<FName, EFacilityState> States;
	for (int32 I = 0; I < 5; ++I) States.Add(MMBuilds[I].Id, MMFacility(GS, I));
	TArray<FName> Built;
	for (int32 I = 0; I < 4; ++I) if (GetStructArrayBool(GS, TEXT("DisasterPreventionStates"), I, TEXT("IsBuilt"))) Built.Add(MMPrevs[I].Id);
	const int32 Coins = GetInt(P, TEXT("Coins"));
	Seat = FMath::Clamp(GetInt(P, TEXT("PlayerNumber"), 1), 1, 4);
	Setup(Seat, Coins, Built, States);
	// the rules decide: a build row is choosable only if GetPreventionBuildOptionInfo says so
	FString Str; TArray<bool> Bools;
	for (int32 I = 0; I < 4 && I < RowData.Num(); ++I)
	{
		MMCallInfo(GS, TEXT("GetPreventionBuildOptionInfo"), I, true, Str, Bools);
		if (Bools.Num() > 0) RowData[I].bSelectable = RowData[I].bSelectable && Bools[0];
		if (RowData[I].Tag.IsEmpty() && UDoborokuGameLibrary::IsBlockedByDamage(GS, true, I))
		{
			RowData[I].bSelectable = false; RowData[I].Mark = EOptionRowMark::Lock;
			RowData[I].Tag = FText::FromString(TEXT("しゅうふくしてから"));
		}
	}
	// repairs / inspection that the rules offer now (game rules 7.2)
	for (int32 D = 0; D < 6; ++D)
	{
		Str.Reset();
		MMCallInfo(GS, TEXT("GetDamageRepairOptionInfo"), D, true, Str, Bools);
		if (!(Bools.Num() > 1 && Bools[1])) continue;   // not damaged
		FDoborokuMasuRow R;
		R.Id = *FString::Printf(TEXT("Repair%d"), D);
		R.Action = 4 + D;
		R.Segments = MMRepairs[D].Seg;
		R.Icon = MMTex(MMRepairs[D].Icon); R.IconDisabled = MMTex(FString(MMRepairs[D].Icon) + TEXT("_Disabled"));
		R.Cost = MMParse(Str, TEXT("費用"), MMRepairs[D].Cost);
		R.Point = MMParse(Str, TEXT("安全"), 1);
		R.Category = TEXT("安全");
		R.bSelectable = Bools[0];
		RowData.Add(R);
	}
	Str.Reset();
	MMCallInfo(GS, TEXT("GetInspectOptionInfo"), 0, false, Str, Bools);
	if (Bools.Num() > 1 && Bools[1])
	{
		FDoborokuMasuRow R;
		R.Id = TEXT("Inspect");
		R.Action = 10;
		R.Segments = TEXT("点検:てんけん");
		R.Icon = MMTex(TEXT("T_Icon_Inspect")); R.IconDisabled = MMTex(TEXT("T_Icon_Inspect_Disabled"));
		R.Cost = MMParse(Str, TEXT("費用"), 1);
		R.Point = MMParse(Str, TEXT("安全"), 1);
		R.Category = TEXT("安全");
		R.bSelectable = Bools[0];
		RowData.Add(R);
	}
	Present();
}

void UDoborokuDisasterMenu::ApplyMock(const FString& Mock)
{
	TMap<FName, EFacilityState> S;
	TArray<FName> Built;
	if (Mock == TEXT("B")) { S.Add(TEXT("Bridge"), EFacilityState::Built); Setup(2, 0, Built, S); return; }
	if (Mock == TEXT("C"))
	{
		S.Add(TEXT("Bridge"), EFacilityState::Built);
		Built.Add(TEXT("Floodgate"));
		Setup(2, 5, Built, S);
		if (RowData.IsValidIndex(3) && RowData[3].bSelectable) { Focus = 3; Present(); }
		return;
	}
	Setup(1, 3, Built, S);   // A: 建物の耐震補強 selected (the first choosable row)
}

void UDoborokuDisasterMenu::Confirm(int32 RowIndex)
{
	const FName Id = RowData.IsValidIndex(RowIndex) ? RowData[RowIndex].Id : NAME_None;
	if (RowIndex < 0) OnDoNothingConfirmed.Broadcast(); else OnDisasterConfirmed.Broadcast(Id);
	UE_LOG(LogTemp, Log, TEXT("DisasterMenu: %s"), RowIndex < 0 ? TEXT("DoNothing") : *Id.ToString());
	if (bGameBound)
	{
		UObject* GS = GetGS();
		// imitation learning demo (2026-09-27): snapshot before the game applies the human's choice
		UObject* Chooser = GetObj(GS, TEXT("PreventionChoicePlayer"));
		DoborokuImitation::FPreventionSample Before;
		const bool bDemo = GetBool(GS, TEXT("bPreventionChoicePending")) && Chooser && !GetBool(Chooser, TEXT("IsCPUPlayer"))
			&& DoborokuImitation::GatherPreventionSample(GS, Chooser, Before);
		const int32 DemoAction = RowIndex < 0 ? DoborokuImitation::PreventionActionDoNothing : RowData[RowIndex].Action;
		Call(GS, TEXT("SubmitPreventionChoice"), { RowIndex < 0 ? -1 : RowData[RowIndex].Action });
		if (bDemo)
			if (UDoborokuImitationRecorder* Rec = UDoborokuImitationRecorder::Get(this))
				Rec->RecordPreventionDecision(GS, Chooser, Before, DemoAction, DoborokuImitation::WasPreventionActionApplied(GS, DemoAction, Before),
					bDebugChoosing ? TEXT("test_driver") : TEXT("human_input"));
	}
	CloseMenu();
}
