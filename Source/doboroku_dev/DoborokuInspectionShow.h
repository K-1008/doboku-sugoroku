// Short presentation for the disaster-prevention inspection (仕様書 §9.2 「短い点検演出だけを行う」, 2026-09-25).
// It never touches the rules: the Blueprint InspectDisasterPrevention adds 1 to GameState.InspectionCount when an
// inspection succeeds, and this actor plays the show for each increase. The camera visits every prevention facility
// (Stops), makes it glow and says it is fine, then shows the result and hands the camera back.
// Turn input is held with GameState.bInspectionEventBlocking (OR'd into IsTurnInputBlocked) and the show takes the
// shared slot of DoborokuShowArbiter, so it never overlaps the other map shows.
#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Blueprint/UserWidget.h"
#include "DoborokuGlowFx.h"
#include "DoborokuInspectionShow.generated.h"

class ACameraActor;
class UMaterialInstanceDynamic;
class UMaterialInterface;
class UStaticMeshComponent;
class UUserWidget;
class UImage;
class UTexture2D;

/** 2D portrait of the inspection worker, bottom-left of the screen: slides in, bounces on each "all clear". */
UCLASS()
class DOBOROKU_DEV_API UDoborokuInspectorPortrait : public UUserWidget
{
	GENERATED_BODY()

public:
	UPROPERTY(Transient) TObjectPtr<UTexture2D> Texture;
	/** Height on screen in design pixels (1080p). */
	float Height = 470.f;
	void Pop() { PopAge = 0.f; }

protected:
	virtual TSharedRef<SWidget> RebuildWidget() override;
	virtual void NativeTick(const FGeometry& MyGeometry, float InDeltaTime) override;

private:
	UPROPERTY(Transient) TObjectPtr<UImage> Img;
	float Age = 0.f;
	float PopAge = 10.f;
};

USTRUCT(BlueprintType)
struct FDoborokuInspectionStop
{
	GENERATED_BODY()

	/** The facility shown (the stop is skipped while it is hidden in game). */
	UPROPERTY(EditAnywhere, Category = "Inspection") TObjectPtr<AActor> Target;
	/** Extra actors that glow together with Target (e.g. every reinforced house). */
	UPROPERTY(EditAnywhere, Category = "Inspection") TArray<TObjectPtr<AActor>> GlowActors;
	UPROPERTY(EditAnywhere, Category = "Inspection") FVector CameraLocation = FVector::ZeroVector;
	UPROPERTY(EditAnywhere, Category = "Inspection") FRotator CameraRotation = FRotator(-35.f, 90.f, 0.f);
	/** Facility name, "{漢字|よみ}" notation allowed. */
	UPROPERTY(EditAnywhere, Category = "Inspection") FString Name;
};

UCLASS()
class DOBOROKU_DEV_API ADoborokuInspectionShow : public AActor
{
	GENERATED_BODY()

public:
	ADoborokuInspectionShow();
	virtual void Tick(float DeltaSeconds) override;

	UPROPERTY(EditAnywhere, Category = "Inspection") TArray<FDoborokuInspectionStop> Stops;
	UPROPERTY(EditAnywhere, Category = "Inspection") TSubclassOf<UUserWidget> MessageWidgetClass;
	/** Inspection worker portrait shown bottom-left for the whole show (none = no portrait). */
	UPROPERTY(EditAnywhere, Category = "Inspection") TObjectPtr<UTexture2D> InspectorTexture;
	UPROPERTY(EditAnywhere, Category = "Inspection") float InspectorHeight = 470.f;
	UPROPERTY(EditAnywhere, Category = "Inspection") FString StartMessage = TEXT("{防災施設|ぼうさいしせつ}を{点検|てんけん}するよ！");
	UPROPERTY(EditAnywhere, Category = "Inspection") FString OkMessage = TEXT("{異常|いじょう}なし！");
	UPROPERTY(EditAnywhere, Category = "Inspection") FString DoneMessage = TEXT("{点検完了|てんけんかんりょう}！\n町の{防災施設|ぼうさいしせつ}はどこも{異常|いじょう}なし");
	UPROPERTY(EditAnywhere, Category = "Inspection") FString PointsMessage = TEXT("安全ポイント +1");
	/** Seconds the camera takes from one facility to the next / from the board to the first one. */
	UPROPERTY(EditAnywhere, Category = "Inspection") float MoveTime = 0.9f;
	/** Seconds each facility is shown (glowing, "異常なし"). */
	UPROPERTY(EditAnywhere, Category = "Inspection") float HoldTime = 1.6f;
	UPROPERTY(EditAnywhere, Category = "Inspection") float DoneTime = 2.0f;
	UPROPERTY(EditAnywhere, Category = "Inspection") float BlendBackTime = 0.9f;
	/** Brightness multiplier at the peak of the facility glow. */
	UPROPERTY(EditAnywhere, Category = "Inspection") float GlowStrength = 3.5f;

protected:
	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type Reason) override;

private:
	void SetBlocking(bool bOn) const;
	void StartShow();
	void TickShow(float Dt);
	void EndShow();
	void BeginStop(int32 I);
	void StartGlow(const FDoborokuInspectionStop& S);
	void EndGlow();
	void ShowMessage(const FString& Main, const FString& Sub);
	void HideMessage();
	void ShowPortrait();
	void HidePortrait();

	bool bHaveCount = false;
	int32 LastCount = 0;
	bool bQueued = false;
	bool bRunning = false;
	int32 Phase = 0;          // 0 = move to stop, 1 = hold at stop, 2 = done message, 3 = blend back
	int32 StopIndex = 0;
	float PhaseTime = 0.f;
	FVector FromLoc = FVector::ZeroVector;
	FRotator FromRot = FRotator::ZeroRotator;
	TArray<int32> Order;      // indices of the stops actually shown
	FDoborokuMeshGlow Glow;

	UPROPERTY(Transient) TObjectPtr<ACameraActor> ViewCamera;
	UPROPERTY(Transient) TObjectPtr<AActor> PreviousViewTarget;
	UPROPERTY(Transient) TObjectPtr<UUserWidget> MessageWidget;
	UPROPERTY(Transient) TObjectPtr<UDoborokuInspectorPortrait> Portrait;
};
