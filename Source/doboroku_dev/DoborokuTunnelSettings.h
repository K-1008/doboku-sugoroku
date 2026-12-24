// How hard トンネルほり is. In the editor: Edit > Project Settings > Game > "トンネルほり"; saved in Config/DefaultGame.ini.
#pragma once

#include "CoreMinimal.h"
#include "Engine/DeveloperSettings.h"
#include "DoborokuTunnelSettings.generated.h"

UCLASS(config = Game, defaultconfig, meta = (DisplayName = "トンネルほり"))
class DOBOROKU_DEV_API UDoborokuTunnelSettings : public UDeveloperSettings
{
	GENERATED_BODY()
public:
	virtual FName GetCategoryName() const override { return TEXT("Game"); }
	static const UDoborokuTunnelSettings& Get() { return *GetDefault<UDoborokuTunnelSettings>(); }

	// ---- the time
	UPROPERTY(config, EditAnywhere, Category = "時間", meta = (DisplayName = "プレイ時間（秒）", ClampMin = "15", ClampMax = "300"))
	float PlaySeconds = 45.f;

	// ---- the digging
	UPROPERTY(config, EditAnywhere, Category = "ほる", meta = (DisplayName = "進む速さ（1秒に何メートル）", ClampMin = "1", ClampMax = "15"))
	float DigSpeed = 5.2f;
	UPROPERTY(config, EditAnywhere, Category = "ほる", meta = (DisplayName = "スピードアップ1段で速くなる割合", ClampMin = "0", ClampMax = "0.5"))
	float BoostStep = 0.11f;
	UPROPERTY(config, EditAnywhere, Category = "ほる", meta = (DisplayName = "スピードアップの段の数", ClampMin = "0", ClampMax = "9"))
	int32 BoostMax = 5;

	// ---- the dangerous places
	UPROPERTY(config, EditAnywhere, Category = "危ない所", meta = (DisplayName = "危ない所の数", ClampMin = "2", ClampMax = "16"))
	int32 Dangers = 10;
	UPROPERTY(config, EditAnywhere, Category = "危ない所", meta = (DisplayName = "ボタンの表示を出す回数（1 = 最初だけ）", ClampMin = "0", ClampMax = "16"))
	int32 TeachTimes = 1;
	UPROPERTY(config, EditAnywhere, Category = "危ない所", meta = (DisplayName = "ほり続けて落ちるまでの秒数：最初", ClampMin = "0.3", ClampMax = "5"))
	float GraceFirst = 1.50f;
	UPROPERTY(config, EditAnywhere, Category = "危ない所", meta = (DisplayName = "ほり続けて落ちるまでの秒数：出口の近く", ClampMin = "0.3", ClampMax = "5"))
	float GraceLast = 1.00f;
	UPROPERTY(config, EditAnywhere, Category = "危ない所", meta = (DisplayName = "スピード1段ごとに短くなる秒数", ClampMin = "0", ClampMax = "1"))
	float GraceStep = 0.10f;
	UPROPERTY(config, EditAnywhere, Category = "危ない所", meta = (DisplayName = "赤くなってから必ず間に合う秒数：最初", ClampMin = "0.3", ClampMax = "3"))
	float SafeFirst = 1.0f;
	UPROPERTY(config, EditAnywhere, Category = "危ない所", meta = (DisplayName = "赤くなってから必ず間に合う秒数：出口の近く", ClampMin = "0.3", ClampMax = "3"))
	float SafeLast = 0.70f;
	UPROPERTY(config, EditAnywhere, Category = "危ない所", meta = (DisplayName = "出口に近いほど間かくをつめる強さ（0 = 同じ間かく）", ClampMin = "0", ClampMax = "0.6"))
	float Crowd = 0.25f;
	UPROPERTY(config, EditAnywhere, Category = "危ない所", meta = (DisplayName = "落ちるまでの時間のばらつき（0 = いつも同じ、0.3 = 30%早い〜30%遅い）", ClampMin = "0", ClampMax = "0.7"))
	float GraceSpread = 0.4f;
	UPROPERTY(config, EditAnywhere, Category = "危ない所", meta = (DisplayName = "手を止めて待てる秒数：最初", ClampMin = "0.5", ClampMax = "9"))
	float WaitFirst = 2.4f;
	UPROPERTY(config, EditAnywhere, Category = "危ない所", meta = (DisplayName = "手を止めて待てる秒数：出口の近く", ClampMin = "0.5", ClampMax = "9"))
	float WaitLast = 1.6f;
	UPROPERTY(config, EditAnywhere, Category = "危ない所", meta = (DisplayName = "スピードアップになる早さ（何秒以内）", ClampMin = "0.2", ClampMax = "3"))
	float QuickTime = 0.85f;
	UPROPERTY(config, EditAnywhere, Category = "危ない所", meta = (DisplayName = "くずれたとき止まる秒数", ClampMin = "0.8", ClampMax = "6"))
	float StuckTime = 2.2f;
	UPROPERTY(config, EditAnywhere, Category = "危ない所", meta = (DisplayName = "まちがえて支えたとき止まる秒数", ClampMin = "0", ClampMax = "3"))
	float EarlyTime = 0.6f;

	// ---- the CPU: [0] やさしい, [1] ふつう, [2] つよい
	UPROPERTY(config, EditAnywhere, Category = "CPU（0 やさしい・1 ふつう・2 つよい）", meta = (DisplayName = "1秒に押す回数", ClampMin = "1", ClampMax = "10"))
	float CpuPresses[3] = { 3.7f, 4.5f, 5.2f };
	UPROPERTY(config, EditAnywhere, Category = "CPU（0 やさしい・1 ふつう・2 つよい）", meta = (DisplayName = "危ないと気づくまでの秒数", ClampMin = "0.1", ClampMax = "3"))
	float CpuReact[3] = { 0.90f, 0.76f, 0.62f };
	UPROPERTY(config, EditAnywhere, Category = "CPU（0 やさしい・1 ふつう・2 つよい）", meta = (DisplayName = "気づくのがおくれる割合（0〜1）", ClampMin = "0", ClampMax = "1"))
	float CpuLate[3] = { 0.18f, 0.18f, 0.14f };
};
