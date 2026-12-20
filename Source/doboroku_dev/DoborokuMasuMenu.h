// 建設マス・防災マス メニュー v1.0 (SourceArt/UI/MasuMenu/1_Specs/00_共通仕様.md, 01_建設マス画面.md, 02_防災マス画面.md).
// 2026-09-26: replaces the simplified construction menu (UDoborokuConstructionMenuWidget) and the v0.1 disaster menu
// (UDoborokuDisasterMenuWidget).
//
// Every position / size / colour / font size comes from the spec tables (1920x1080 reference). Textures are drawn at
// half their pixel size, Draw As Image, never stretched (spec §2). Background = one translucent Img_Dim, no panel.
//
// Common widgets (spec §5): UDoborokuOptionRow (WBP_OptionRow), UDoborokuPlayerPanel (WBP_PlayerPanel),
// UDoborokuWarningBar (WBP_WarningBar). Screens: UDoborokuBuildMenu (WBP_BuildMenu), UDoborokuDisasterMenu
// (WBP_DisasterMenu). All trees are built in C++ (RebuildWidget); the WBP assets are thin children of these classes.
//
// A screen only shows choices and raises events (OnBuildConfirmed / OnUpgradeConfirmed / OnDisasterConfirmed /
// OnDoNothingConfirmed). When it is placed inside the game's own WBP_ConstructionChoice / WBP_DisasterPreventionChoice
// (bBindToGame), it fills Setup from the GameState and answers the events with the game's own SubmitConstructionChoice /
// SubmitPreventionChoice, then closes the owner — GameMode's open/close flow is unchanged.
#pragma once

#include "CoreMinimal.h"
#include "Blueprint/UserWidget.h"
#include "Engine/DataTable.h"
#include "DoborokuMasuMenu.generated.h"

class UCanvasPanel;
class UImage;
class UTextBlock;
class UHorizontalBox;
class USizeBox;
class UButton;
class UTexture2D;
class UFont;
class FDoborokuMasuMenuInput;

UENUM(BlueprintType)
enum class EOptionRowState : uint8 { Normal, Selected, Disabled };

UENUM(BlueprintType)
enum class EOptionRowMark : uint8 { None, Lock, Up, Star };

UENUM(BlueprintType)
enum class EOptionRowTagStyle : uint8 { Accent, Muted };

UENUM(BlueprintType)
enum class EFacilityState : uint8 { NotBuilt, Built, Upgraded };

/** DT_BuildOptions row (01_建設マス画面.md §2; column names = CSV). */
USTRUCT(BlueprintType)
struct FBuildOption : public FTableRowBase
{
	GENERATED_BODY()
	UPROPERTY(EditAnywhere, BlueprintReadWrite) FText Label;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) FString Segments;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) int32 BuildCost = 0;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) int32 BuildPoint = 0;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) int32 UpgradeCost = 0;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) int32 UpgradePoint = 0;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) FString Category;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) TSoftObjectPtr<UTexture2D> Icon;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) TSoftObjectPtr<UTexture2D> IconDisabled;
};

/** DT_DisasterOptions row (02_防災マス画面.md §2; column names = CSV). */
USTRUCT(BlueprintType)
struct FDisasterOption : public FTableRowBase
{
	GENERATED_BODY()
	UPROPERTY(EditAnywhere, BlueprintReadWrite) FText Label;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) FString Segments;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) int32 Cost = 0;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) int32 Point = 0;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) FString Category;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) FString RequiredFacility;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) TSoftObjectPtr<UTexture2D> Icon;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) TSoftObjectPtr<UTexture2D> IconDisabled;
};

/** WBP_OptionRow: one 1194x100 choice row (spec §5.1). */
UCLASS()
class DOBOROKU_DEV_API UDoborokuOptionRow : public UUserWidget
{
	GENERATED_BODY()
public:
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "OptionRow") FString Segments = TEXT("道路舗装:どうろほそう");
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "OptionRow") TObjectPtr<UTexture2D> Icon;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "OptionRow") TObjectPtr<UTexture2D> IconDisabled;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "OptionRow") EOptionRowState State = EOptionRowState::Normal;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "OptionRow") EOptionRowMark Mark = EOptionRowMark::None;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "OptionRow") FText TagText;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "OptionRow") EOptionRowTagStyle TagStyle = EOptionRowTagStyle::Accent;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "OptionRow") int32 Cost = 3;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "OptionRow") FString Category = TEXT("便利");
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "OptionRow") int32 Point = 2;

	UFUNCTION(BlueprintCallable, Category = "OptionRow")
	void SetupRow(const FString& InSegments, UTexture2D* InIcon, UTexture2D* InIconDisabled, EOptionRowState InState, EOptionRowMark InMark,
		const FText& InTagText, EOptionRowTagStyle InTagStyle, int32 InCost, const FString& InCategory, int32 InPoint);
	UFUNCTION(BlueprintCallable, Category = "OptionRow") void SetRowState(EOptionRowState InState);

protected:
	virtual TSharedRef<SWidget> RebuildWidget() override;
	virtual void SynchronizeProperties() override;

private:
	void BuildTree();
	void Apply();
	void RebuildLabel();

	UPROPERTY(Transient) TObjectPtr<UCanvasPanel> Canvas;
	UPROPERTY(Transient) TObjectPtr<UImage> ImgRowBase;
	UPROPERTY(Transient) TObjectPtr<UImage> ImgIcon;
	UPROPERTY(Transient) TObjectPtr<UImage> ImgMark;
	UPROPERTY(Transient) TObjectPtr<UHorizontalBox> HBLabel;
	UPROPERTY(Transient) TObjectPtr<UImage> ImgBadge;
	UPROPERTY(Transient) TObjectPtr<UHorizontalBox> TxtCost;
	UPROPERTY(Transient) TObjectPtr<UHorizontalBox> TxtPoint;
	FString BuiltLabelKey;
};

/** WBP_PlayerPanel: whose turn + coins (spec §5.2). */
UCLASS()
class DOBOROKU_DEV_API UDoborokuPlayerPanel : public UUserWidget
{
	GENERATED_BODY()
public:
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "PlayerPanel") int32 PlayerNumber = 1;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "PlayerPanel") int32 Coins = 3;
	UFUNCTION(BlueprintCallable, Category = "PlayerPanel") void SetupPanel(int32 InPlayerNumber, int32 InCoins);
protected:
	virtual TSharedRef<SWidget> RebuildWidget() override;
	virtual void SynchronizeProperties() override;
private:
	void Apply();
	UPROPERTY(Transient) TObjectPtr<UImage> ImgPlayerPanel;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> TxtNumber;
};

/** WBP_WarningBar (spec §5.3). */
UCLASS()
class DOBOROKU_DEV_API UDoborokuWarningBar : public UUserWidget
{
	GENERATED_BODY()
public:
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "WarningBar") FText Message;
	UFUNCTION(BlueprintCallable, Category = "WarningBar") void SetMessage(const FText& InMessage);
protected:
	virtual TSharedRef<SWidget> RebuildWidget() override;
	virtual void SynchronizeProperties() override;
private:
	UPROPERTY(Transient) TObjectPtr<UTextBlock> TxtWarning;
};

/** One row of a menu screen (what the row shows + what deciding it means). */
USTRUCT()
struct FDoborokuMasuRow
{
	GENERATED_BODY()
	FString Segments;
	UPROPERTY() TObjectPtr<UTexture2D> Icon;
	UPROPERTY() TObjectPtr<UTexture2D> IconDisabled;
	bool bSelectable = false;
	EOptionRowMark Mark = EOptionRowMark::None;
	FText Tag;
	EOptionRowTagStyle TagStyle = EOptionRowTagStyle::Muted;
	int32 Cost = 0;
	FString Category;
	int32 Point = 0;
	FName Id;          // option ID (Road, BridgeRetrofit, ...)
	int32 Action = 0;  // screen-specific payload
};

/** Common screen frame: Img_Dim, 1920x1080 Content, header, player panel, rows, warning bar, 何もしない, cursor
 *  (spec §3-§5), HUD hiding and input (spec §4, §5.5). */
UCLASS(Abstract)
class DOBOROKU_DEV_API UDoborokuMasuMenu : public UUserWidget
{
	GENERATED_BODY()
public:
	/** Placed inside the game's own choice WBP: take the state from the GameState and answer with the game's submit. */
	UPROPERTY(EditAnywhere, Category = "MasuMenu") bool bBindToGame = true;
	/** Mock state for editor previews / tests: "C", "D", "E" (build) or "A", "B", "C" (disaster). Empty = none. */
	UPROPERTY(EditAnywhere, Category = "MasuMenu") FString PreviewMock;

	bool HandleMenuKey(const FKey& Key);

	/** Test driver: decides a random choosable row (or 何もしない when nothing can be chosen). */
	UFUNCTION(BlueprintCallable, Category = "MasuMenu") void DebugAutoChoose();
	/** True while DebugAutoChoose decides: the imitation log marks that choice as a test-driver one (not a human demo). */
	bool bDebugChoosing = false;

	/** Test helper (spec 依頼文 §7): opens a screen in the mock state, standalone (events only log). */
	UFUNCTION(BlueprintCallable, Category = "MasuMenu", meta = (WorldContext = "WorldContextObject"))
	static UUserWidget* OpenMasuMenuMock(const UObject* WorldContextObject, bool bBuild, const FString& Mock);

protected:
	virtual TSharedRef<SWidget> RebuildWidget() override;
	virtual void NativeConstruct() override;
	virtual void NativeDestruct() override;
	virtual void NativeTick(const FGeometry& MyGeometry, float InDeltaTime) override;
	virtual FReply NativeOnKeyDown(const FGeometry& InGeometry, const FKeyEvent& InKeyEvent) override;
	virtual void SynchronizeProperties() override;

	// per screen
	virtual UTexture2D* HeaderTexture() const { return nullptr; }
	virtual void BindFromGame() {}
	virtual void ApplyMock(const FString& Mock) {}
	virtual void Confirm(int32 RowIndex) {}      // -1 = 何もしない
	virtual FText AllDisabledMessage() const;

	/** Rebuilds the rows from RowData / Seat / Coins. */
	void Present();
	void CloseMenu();
	UObject* GetGS() const;
	static UTexture2D* CommonTex(const TCHAR* Name);

	UPROPERTY(Transient) TArray<FDoborokuMasuRow> RowData;
	int32 Seat = 1;
	int32 CoinCount = 0;
	bool bGameBound = false;
	int32 Focus = -1;       // row index, -1 = 何もしない
	float RowScale = 1.f;   // Layout(): rows shrink (around their top centre) when there are many; the cursor follows

private:
	void BuildFrame();
	void Layout();
	void Refresh();
	void Move(int32 Dir);
	void Decide(int32 RowIndex);
	bool AnySelectable() const;
	void HideHUD();
	void RestoreHUD();
	UFUNCTION() void OnHitClicked();
	UFUNCTION() void OnHitHovered();

	UPROPERTY(Transient) TObjectPtr<UCanvasPanel> RootCanvas;
	UPROPERTY(Transient) TObjectPtr<UCanvasPanel> Content;
	UPROPERTY(Transient) TObjectPtr<UImage> ImgHeader;
	UPROPERTY(Transient) TObjectPtr<UDoborokuPlayerPanel> PlayerPanel;
	UPROPERTY(Transient) TArray<TObjectPtr<UDoborokuOptionRow>> Rows;
	UPROPERTY(Transient) TArray<TObjectPtr<UButton>> RowHits;
	UPROPERTY(Transient) TObjectPtr<UDoborokuWarningBar> WarningBar;
	UPROPERTY(Transient) TObjectPtr<UImage> ImgDoNothing;
	UPROPERTY(Transient) TObjectPtr<UButton> DoNothingHit;
	UPROPERTY(Transient) TObjectPtr<UImage> ImgCursor;
	UPROPERTY(Transient) TArray<TObjectPtr<UUserWidget>> HiddenHUD;
	TArray<ESlateVisibility> HiddenHUDVis;

	bool bDecided = false;
	bool bOpen = false;
	float Pulse = 0.f;
	TSharedPtr<FDoborokuMasuMenuInput> Input;
};

DECLARE_DYNAMIC_MULTICAST_DELEGATE_OneParam(FDoborokuMasuIdEvent, FName, ID);
DECLARE_DYNAMIC_MULTICAST_DELEGATE(FDoborokuMasuEvent);

/** WBP_BuildMenu (01_建設マス画面.md). */
UCLASS()
class DOBOROKU_DEV_API UDoborokuBuildMenu : public UDoborokuMasuMenu
{
	GENERATED_BODY()
public:
	UFUNCTION(BlueprintCallable, Category = "BuildMenu")
	void Setup(int32 PlayerNumber, int32 Coins, const TMap<FName, EFacilityState>& FacilityStates);

	UPROPERTY(BlueprintAssignable, Category = "BuildMenu") FDoborokuMasuIdEvent OnBuildConfirmed;
	UPROPERTY(BlueprintAssignable, Category = "BuildMenu") FDoborokuMasuIdEvent OnUpgradeConfirmed;
	UPROPERTY(BlueprintAssignable, Category = "BuildMenu") FDoborokuMasuEvent OnDoNothingConfirmed;

protected:
	virtual UTexture2D* HeaderTexture() const override;
	virtual void BindFromGame() override;
	virtual void ApplyMock(const FString& Mock) override;
	virtual void Confirm(int32 RowIndex) override;
	virtual FText AllDisabledMessage() const override;
private:
	bool bAllUpgraded = false;
};

/** WBP_DisasterMenu (02_防災マス画面.md). Bound to the game it also lists the repair / inspection rows the rules
 *  offer (spec §8-1 is open; the game rules 7.2 need them), below the four prevention builds. */
UCLASS()
class DOBOROKU_DEV_API UDoborokuDisasterMenu : public UDoborokuMasuMenu
{
	GENERATED_BODY()
public:
	UFUNCTION(BlueprintCallable, Category = "DisasterMenu")
	void Setup(int32 PlayerNumber, int32 Coins, const TArray<FName>& BuiltDisasterIDs, const TMap<FName, EFacilityState>& FacilityStates);

	UPROPERTY(BlueprintAssignable, Category = "DisasterMenu") FDoborokuMasuIdEvent OnDisasterConfirmed;
	UPROPERTY(BlueprintAssignable, Category = "DisasterMenu") FDoborokuMasuEvent OnDoNothingConfirmed;

protected:
	virtual UTexture2D* HeaderTexture() const override;
	virtual void BindFromGame() override;
	virtual void ApplyMock(const FString& Mock) override;
	virtual void Confirm(int32 RowIndex) override;
};
