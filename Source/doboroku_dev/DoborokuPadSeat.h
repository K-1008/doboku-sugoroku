// 1P on the keyboard, the controllers from 2P on (user 2026-12-23).
//
// The keyboard and the first controller are both platform user 0 = 1P, so two people needed two controllers. With the
// setting "1P の そうさ: キーボード" every connected controller moves one seat back while a game with two or more
// people runs (board + minigames). It is done in the engine's device -> user table, which Slate, Enhanced Input and the
// split screen all read, so it holds for XInput pads and for the HID pads (DoborokuHidGamepad) alike.
// Title / setup / result screens and one-person games keep the normal seats: any controller works there.
#pragma once

#include "CoreMinimal.h"
#include "Containers/Ticker.h"
#include "GenericPlatform/GenericPlatformInputDeviceMapper.h"
#include "Subsystems/GameInstanceSubsystem.h"
#include "DoborokuPadSeat.generated.h"

UCLASS()
class DOBOROKU_DEV_API UDoborokuPadSeat : public UGameInstanceSubsystem
{
	GENERATED_BODY()
public:
	virtual void Initialize(FSubsystemCollectionBase& Collection) override;
	virtual void Deinitialize() override;
	/** True while the controllers sit one seat back, i.e. the whole keyboard belongs to 1P. */
	static bool IsShifted(const UObject* WorldContextObject);

	/** For a pad that joins now with normal seat Seat (0 = 1P): remembers it and returns the seat it plays as. */
	static int32 JoinSeat(FInputDeviceId Device, int32 Seat);

private:
	static int32 Moved(int32 Seat, bool bShift) { return !bShift ? Seat : (Seat < 3 ? Seat + 1 : 0); }
	static inline TMap<FInputDeviceId, int32> JoinSeats;
	static inline bool bAnyShifted = false;
	bool Tick(float DeltaTime);
	bool WantShift(UWorld* W);
	void Apply(bool bShift);

	struct FPad { int32 Seat = 0; FPlatformUserId Set = PLATFORMUSERID_NONE; };   // Seat: without the shift
	TMap<FInputDeviceId, FPad> Pads;
	TWeakObjectPtr<UWorld> SeenWorld;
	int32 SavedHumans = 1;
	bool bShifted = false;
	FTSTicker::FDelegateHandle TickHandle;
};
