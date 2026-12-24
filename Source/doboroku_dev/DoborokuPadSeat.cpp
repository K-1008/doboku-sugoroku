#include "DoborokuPadSeat.h"

#include "DoborokuGameLibrary.h"
#include "DoborokuPauseMenu.h"
#include "DoborokuReflection.h"
#include "Engine/Engine.h"
#include "Engine/GameInstance.h"
#include "Engine/World.h"
#include "GameFramework/GameStateBase.h"
#include "GameFramework/PlayerController.h"
#include "Kismet/GameplayStatics.h"

void UDoborokuPadSeat::Initialize(FSubsystemCollectionBase& Collection)
{
	Super::Initialize(Collection);
	TickHandle = FTSTicker::GetCoreTicker().AddTicker(FTickerDelegate::CreateUObject(this, &UDoborokuPadSeat::Tick), 0.1f);
}

void UDoborokuPadSeat::Deinitialize()
{
	FTSTicker::GetCoreTicker().RemoveTicker(TickHandle);
	if (bShifted) Apply(false);   // the table outlives a PIE session
	Super::Deinitialize();
}

bool UDoborokuPadSeat::IsShifted(const UObject* WorldContextObject)
{
	const UWorld* W = GEngine ? GEngine->GetWorldFromContextObject(WorldContextObject, EGetWorldErrorMode::ReturnNull) : nullptr;
	const UGameInstance* GI = W ? W->GetGameInstance() : nullptr;
	const UDoborokuPadSeat* S = GI ? GI->GetSubsystem<UDoborokuPadSeat>() : nullptr;
	return S && S->bShifted;
}

int32 UDoborokuPadSeat::JoinSeat(FInputDeviceId Device, int32 Seat)
{
	JoinSeats.Add(Device, Seat);
	return Moved(Seat, bAnyShifted);
}

bool UDoborokuPadSeat::WantShift(UWorld* W)
{
	const UDoborokuPauseMenu* Menu = UDoborokuPauseMenu::Get(W);
	if (!Menu || !Menu->IsP1OnKeyboard()) return false;
	const FString Map = UGameplayStatics::GetCurrentLevelName(W, true);
	if (Map == TEXT("Doboroku_Main"))
	{
		// back from a minigame the players are restored a moment later: keep the seats until then
		if (!Menu->IsGameRunning()) return bShifted && SavedHumans >= 2 && !Menu->IsOnTitleScreens();
		int32 Humans = 0;
		for (UObject* P : DoborokuRefl::GetObjArray(W->GetGameState(), TEXT("TurnOrderPlayers")))
			if (P && !DoborokuRefl::GetBool(P, TEXT("IsCPUPlayer"))) ++Humans;
		return Humans >= 2;
	}
	if (Map.StartsWith(TEXT("Lvl_Race")) || Map.StartsWith(TEXT("Lvl_PipeCleaner")) || Map.StartsWith(TEXT("Lvl_BridgeInspection")) || Map == TEXT("Lvl_TunnelDig"))
		return SavedHumans >= 2;
	return false;   // result screen: nobody has a seat there
}

bool UDoborokuPadSeat::Tick(float)
{
	UWorld* W = GetGameInstance() ? GetGameInstance()->GetWorld() : nullptr;
	if (!W || !W->IsGameWorld() || W->bIsTearingDown) return true;
	if (SeenWorld.Get() != W)
	{
		SeenWorld = W;
		SavedHumans = UDoborokuGameLibrary::GetBoardHumanPlayerCount(W, 1);
	}
	const bool bWant = WantShift(W);
	if (bWant || bShifted) Apply(bWant);
	return true;
}

void UDoborokuPadSeat::Apply(bool bShift)
{
	IPlatformInputDeviceMapper& Mapper = IPlatformInputDeviceMapper::Get();
	TArray<FInputDeviceId> Devices;
	Mapper.GetAllConnectedInputDevices(Devices);
	Devices.Remove(Mapper.GetDefaultInputDevice());   // keyboard and mouse
	Devices.Sort();
	for (auto It = Pads.CreateIterator(); It; ++It) if (!Devices.Contains(It.Key())) It.RemoveCurrent();

	bool bChanged = false;
	for (const FInputDeviceId& D : Devices)
	{
		const FPlatformUserId Now = Mapper.GetUserForInputDevice(D);
		FPad* Pad = Pads.Find(D);
		if (!Pad || Pad->Set != Now)
		{
			// new, or plugged in again (the engine gave it a user): that user is its normal seat. While the seats are moved
			// 1P has no controller, so the engine hands 1P out again: then the lowest free seat.
			const int32* Joined = JoinSeats.Find(D);
			int32 Seat = Joined ? *Joined : Mapper.GetUserIndexForPlatformUser(Now);
			auto Taken = [this, &D](int32 S) { for (const TPair<FInputDeviceId, FPad>& P : Pads) if (P.Key != D && P.Value.Seat == S) return true; return false; };
			if (Seat < 0 || (bShifted && Taken(Seat))) { Seat = 0; while (Taken(Seat)) ++Seat; }
			Pad = &Pads.Add(D, FPad{ Seat, Now });
		}
		// the fourth controller has nobody left behind it: it shares 1P with the keyboard
		const int32 Want = Moved(Pad->Seat, bShift);
		const FPlatformUserId User = Mapper.GetPlatformUserForUserIndex(Want);
		if (!User.IsValid()) continue;
		if (User != Now)
		{
			Mapper.Internal_ChangeInputDeviceUserMapping(D, User, Now);
			bChanged = true;
			UE_LOG(LogTemp, Log, TEXT("PadSeat: controller %d plays as %dP (normal seat %dP)"), D.GetId(), Want + 1, Pad->Seat + 1);
		}
		Pad->Set = User;
	}
	if (bShift != bShifted) UE_LOG(LogTemp, Log, TEXT("PadSeat: 1P on the keyboard %s"), bShift ? TEXT("on") : TEXT("off"));
	bShifted = bShift;
	bAnyShifted = bShift;
	if (!bShift) Pads.Reset();
	// a button held through the change is released as another player: nobody may keep it as "down"
	if (bChanged)
		if (UGameInstance* GI = GetGameInstance())
			for (ULocalPlayer* LP : GI->GetLocalPlayers())
				if (APlayerController* PC = LP ? LP->PlayerController.Get() : nullptr) PC->FlushPressedKeys();
}
