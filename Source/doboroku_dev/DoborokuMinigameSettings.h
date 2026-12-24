// How long and how hard the minigames are. In the editor: Edit > Project Settings > Game > "レース" / "下水道そうじ" / "橋の点検"
// (トンネルほり: DoborokuTunnelSettings.h); saved in Config/DefaultGame.ini. Put into the Blueprints by UDoborokuMinigameExtras
// when the level starts; the defaults are the values the Blueprints had before (user 2026-12-24).
#pragma once

#include "CoreMinimal.h"
#include "Blueprint/UserWidget.h"
#include "Engine/DeveloperSettings.h"
#include "DoborokuMinigameSettings.generated.h"

UCLASS(config = Game, defaultconfig, meta = (DisplayName = "レース"))
class DOBOROKU_DEV_API UDoborokuRaceSettings : public UDeveloperSettings
{
	GENERATED_BODY()
public:
	virtual FName GetCategoryName() const override { return TEXT("Game"); }

	UPROPERTY(config, EditAnywhere, Category = "時間", meta = (DisplayName = "プレイ時間（秒）", ClampMin = "30", ClampMax = "300"))
	float PlaySeconds = 120.f;
	UPROPERTY(config, EditAnywhere, Category = "時間", meta = (DisplayName = "3人ゴールした後の残り時間（秒）", ClampMin = "3", ClampMax = "60"))
	float SecondsAfterThird = 15.f;
	UPROPERTY(config, EditAnywhere, Category = "難しさ", meta = (DisplayName = "障害物の多さ：コースの前半（1つの道に何こ）", ToolTip = "道は全部で8つ。2.6 なら、2こか3こ（3この方が多い）。0 = なし", ClampMin = "0", ClampMax = "3"))
	float ObstaclesFirstHalf = 2.6f;
	UPROPERTY(config, EditAnywhere, Category = "難しさ", meta = (DisplayName = "障害物の多さ：コースの後半（1つの道に何こ）", ToolTip = "最後の道だけは多くても2こ", ClampMin = "0", ClampMax = "3"))
	float ObstaclesSecondHalf = 3.f;
	UPROPERTY(config, EditAnywhere, Category = "難しさ", meta = (DisplayName = "にがてな重機の速さ（とくいな重機 = 1）", ClampMin = "0.3", ClampMax = "1"))
	float WrongMachineSpeed = 0.6f;
};

UCLASS(config = Game, defaultconfig, meta = (DisplayName = "下水道そうじ"))
class DOBOROKU_DEV_API UDoborokuSewerSettings : public UDeveloperSettings
{
	GENERATED_BODY()
public:
	virtual FName GetCategoryName() const override { return TEXT("Game"); }

	UPROPERTY(config, EditAnywhere, Category = "時間", meta = (DisplayName = "プレイ時間（秒）", ClampMin = "15", ClampMax = "300"))
	float PlaySeconds = 45.f;
	UPROPERTY(config, EditAnywhere, Category = "難しさ", meta = (DisplayName = "ヘドロの数（0 = 出ない）", ClampMin = "0", ClampMax = "6"))
	int32 Slimes = 3;
	UPROPERTY(config, EditAnywhere, Category = "難しさ", meta = (DisplayName = "ヘドロが出てくるまでの秒数", ClampMin = "0", ClampMax = "60"))
	float SlimesAfter = 5.f;
	UPROPERTY(config, EditAnywhere, Category = "難しさ", meta = (DisplayName = "よごれの数", ToolTip = "半分きれいにすると水が流れて、また同じ数が出る", ClampMin = "12", ClampMax = "48"))
	int32 Dirt = 36;
};

UCLASS(config = Game, defaultconfig, meta = (DisplayName = "橋の点検"))
class DOBOROKU_DEV_API UDoborokuBridgeSettings : public UDeveloperSettings
{
	GENERATED_BODY()
public:
	virtual FName GetCategoryName() const override { return TEXT("Game"); }

	UPROPERTY(config, EditAnywhere, Category = "時間", meta = (DisplayName = "プレイ時間（秒）", ClampMin = "10", ClampMax = "300"))
	float PlaySeconds = 30.f;
	UPROPERTY(config, EditAnywhere, Category = "難しさ", meta = (DisplayName = "いたんだ所の数（1つの橋に何こ）", ToolTip = "全部見つけると次の橋へ", ClampMin = "4", ClampMax = "20"))
	int32 Damages = 15;
	UPROPERTY(config, EditAnywhere, Category = "難しさ", meta = (DisplayName = "まちがえたとき止まる秒数", ClampMin = "0", ClampMax = "10"))
	float WrongStopSeconds = 3.f;
	UPROPERTY(config, EditAnywhere, Category = "難しさ", meta = (DisplayName = "虫めがねの速さ", ClampMin = "300", ClampMax = "2000"))
	float GlassSpeed = 900.f;
};

/** Writes the values of the settings into the actors of a minigame level; call before the first BeginPlay. */
namespace DoborokuMinigameSetup
{
	void Race(UWorld& World);
	void Sewer(UWorld& World);
	void Bridge(UWorld& World);
	/** The how-to picture of the sewer says 45 seconds: writes the real number over it. True when there is nothing (more) to do. */
	bool FixSewerPicture(UWorld& World);
	/** One number on a how-to picture. In = the picture, Box = where the old number is (0..1). */
	int32 PaintNumber(FSlateWindowElementList& Out, int32 Layer, const FGeometry& In, const FBox2f& Box, const FLinearColor& Back, const FLinearColor& Ink, int32 Number);
}

UCLASS()
class DOBOROKU_DEV_API UDoborokuTimePatch : public UUserWidget
{
	GENERATED_BODY()
public:
	TWeakObjectPtr<class UImage> Picture;
	int32 Number = 0;
protected:
	virtual int32 NativePaint(const FPaintArgs& Args, const FGeometry& Geo, const FSlateRect& Cull, FSlateWindowElementList& Out, int32 Layer, const FWidgetStyle& Style, bool bEnabled) const override;
};
