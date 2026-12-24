// The "which button does what" strip at the bottom of the screen (2026-12-23 user request: only the controller was
// written on the screens, so keyboard players could not find the keys - most of all the machine change of the race).
//
// One strip for the whole game: it looks at the level and the game state, and shows the keys of the device that player 1
// used last (both, until something was pressed or when several people play). It never takes input.
#pragma once

#include "CoreMinimal.h"
#include "Blueprint/UserWidget.h"
#include "Containers/Ticker.h"
#include "Subsystems/GameInstanceSubsystem.h"
#include "DoborokuKeyGuide.generated.h"

class SBox;
class UFont;

/** One entry: what it does, and the caps to draw for a controller / the keyboard. */
struct FDoborokuKeyHint
{
	FString Label;
	TArray<FString> Pad, Keys;
};

UCLASS()
class DOBOROKU_DEV_API UDoborokuKeyGuideWidget : public UUserWidget
{
	GENERATED_BODY()
public:
	enum class EPlace : uint8 { Middle, Corner, BesideNext, Pane, UnderClock, BetweenButtons };
	/** Corner: a narrow list in the lower left instead of a strip in the middle - while playing a minigame the player's
	 *  own machine and its name are in the middle.
	 *  BesideNext: only the keyboard keys, left of the "A next" button that the tile explanation already shows.
	 *  Pane: split screen - a small list in the lower left of the player's own part of the screen, one line per action.
	 *  UnderClock: the bridge inspection - one line in the sky below the clock, clear of the bridge and of the table of points. */
	void Show(const TArray<FDoborokuKeyHint>& Hints, bool bPad, bool bKeys, EPlace Place, int32 TextSize = 13);
	/** One line in an orange sign a little above the middle of the picture (race: driving the wrong way). */
	void ShowNotice(const FString& Text, bool bSmallPane);
protected:
	virtual TSharedRef<SWidget> RebuildWidget() override;
	virtual void ReleaseSlateResources(bool bReleaseChildren) override;
private:
	/** A picture instead of a word: the shape of the + pad, the stick, the four arrow keys. */
	const FSlateBrush* Icon(const FString& Name) const;
	mutable TMap<FString, FSlateBrush> Icons;
	UPROPERTY(Transient) mutable TArray<TObjectPtr<class UTexture2D>> IconTextures;
	void AddCaps(TSharedRef<class SHorizontalBox> Row, const TArray<FString>& Caps, int32 Size = 16) const;
	FSlateFontInfo GuideFont(int32 Size, const FLinearColor& Ink) const;
	TSharedRef<SWidget> MakeLabel(const FString& Text, int32 Size, const FLinearColor& Color) const;
	TSharedRef<SWidget> MakeRow(const TArray<FDoborokuKeyHint>& Hints, bool bPad, bool bNameDevice) const;
	UPROPERTY(Transient) TObjectPtr<UFont> Font;
	TSharedPtr<SBox> Box, Outer;
	friend class UDoborokuKeyGuide;
};

UCLASS()
class DOBOROKU_DEV_API UDoborokuKeyGuide : public UGameInstanceSubsystem
{
	GENERATED_BODY()
public:
	virtual void Initialize(FSubsystemCollectionBase& Collection) override;
	virtual void Deinitialize() override;
	/** The last key pressed was on a controller. */
	bool LastWasPad() const { return Device == 1; }
	void NoteDevice(bool bPad) { Device = bPad ? 1 : 2; }
	/** Any key or stick of a seat: Down false = released. */
	void NoteInput(int32 User, const FKey& Key, bool bDown);

private:
	bool Tick(float Dt);
	/** Fills Out for the present moment; false = nothing to press now. bBoth: always name both devices. */
	bool Situation(UWorld* W, FString& OutKey, TArray<FDoborokuKeyHint>& Out, bool& bBoth);

	/** The strip is not there all the time (user 2026-12-23): it comes for the first times a thing is to be done and
	 *  while playing a minigame at its start, afterwards only when nobody presses anything for some seconds. */
	bool Wanted(const FString& BaseKey);
	/** Seconds since the seat (-1 = any) did something; 0 while a key is held. */
	double Idle(int32 User) const;
	/** Left of the "next" button of the tile explanation, wherever the shape of the window has put it. */
	bool PlaceBesideNext(UWorld* W);

	/** The race writes L and R beside the name of the machine: Q and E while 1P is on the keyboard. */
	void NameSwapKeys(UWorld* W) const;
	/** Split screen: every player gets the keys of the own device in the own part of the screen. */
	void ShowPanes(UWorld* W, const FString& Key, const TArray<FDoborokuKeyHint>& Hints);

	UPROPERTY(Transient) TObjectPtr<UDoborokuKeyGuideWidget> Widget;
	UPROPERTY(Transient) TArray<TObjectPtr<UDoborokuKeyGuideWidget>> Panes;
	FString ShownPanes;
	TWeakObjectPtr<UWorld> SeenWorld;
	TSharedPtr<class FDoborokuDeviceWatch> Watch;
	FTSTicker::FDelegateHandle TickHandle;
	FString Shown;
	int32 Device = 0;      // 0 nothing pressed yet, 1 controller, 2 keyboard
	int32 Humans = 1;
	double PlaySince = 0.0;
	FString SitKey;
	double SitSince = 0.0;
	TMap<FString, int32> Times;
	TMap<int32, double> LastInput;
	TMap<int32, TSet<FKey>> Held;
	bool bSawIntro = false;
};
