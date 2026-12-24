// "じゅんびちゅう" screen between levels (2026-12-23).
//
// While a map loads the engine's movie player shows it from its own thread (the picture used to freeze). Once the map
// is open the same picture stays on top, with the game paused, until the shaders requested by the level are ready and
// the textures in view have streamed in - at most MaxWait seconds, so it can never hang. Not in the editor (PIE).
//
// The picture is one of the civil engineering cards /Game/Doboroku/UI/LoadingTips/T_Tip_01 .. (user 2026-12-23), drawn
// in a random order, each once before any comes again. It stays at least ReadTime seconds so that it can be read.
// Before the final result (L_Result) it is the picture T_Loading_Result instead: a card about road works there felt out of place
// (user 2026-12-23). No music plays while the cover is up; what the new level started already waits for the picture.
#pragma once

#include "CoreMinimal.h"
#include "Containers/Ticker.h"
#include "Styling/SlateBrush.h"
#include "Subsystems/GameInstanceSubsystem.h"
#include "DoborokuLoadingScreen.generated.h"

class SWidget;
class UGameViewportClient;
class UFont;

UCLASS()
class DOBOROKU_DEV_API UDoborokuLoadingScreen : public UGameInstanceSubsystem
{
	GENERATED_BODY()
public:
	virtual void Initialize(FSubsystemCollectionBase& Collection) override;
	virtual void Deinitialize() override;
	/** The cover is up after a map was opened. */
	bool IsCovering() const { return Cover.IsValid(); }

private:
	void OnPreLoad(const struct FWorldContext& Context, const FString& MapName);
	void OnPrepare();
	void EnsureCardReady();
	void OnMapLoaded(UWorld* World);
	bool Tick(float DeltaTime);
	void RemoveCover();
	TSharedRef<SWidget> MakeScreen() const;
	/** Loads the next card; done right after a cover goes away, so nothing has to be read when a level change starts. */
	void NextCard();

	UPROPERTY(Transient) TObjectPtr<UFont> Font;
	UPROPERTY(Transient) TObjectPtr<class UTexture2D> Card;
	UPROPERTY(Transient) TObjectPtr<class UTexture2D> ResultCard;
	FSlateBrush CardBrush, ResultBrush;
	bool bToResult = false;
	class UTexture2D* Picture() const { return bToResult && ResultCard ? ResultCard : Card; }
	TArray<TWeakObjectPtr<class UAudioComponent>> Waiting;   // sounds of the new level, paused behind the cover
	TArray<int32> Deck;
	int32 LastCard = 0;
	double ShownSince = 0.0;
	TSharedPtr<SWidget> Cover;
	TWeakObjectPtr<UWorld> CoverWorld;
	TWeakObjectPtr<UGameViewportClient> CoverViewport;
	FTSTicker::FDelegateHandle TickHandle;
	FDelegateHandle PreLoadHandle, PrepareHandle, LoadedHandle;
	double CoverStart = 0.0;
	int32 QuietTicks = 0;
	bool bPausedByUs = false;
	static constexpr double MinWait = 0.3;
	static constexpr double MaxWait = 6.0;
	static constexpr double ReadTime = 4.0;
	static constexpr double ResultTime = 2.5;
	static constexpr int32 MaxCards = 30;
};