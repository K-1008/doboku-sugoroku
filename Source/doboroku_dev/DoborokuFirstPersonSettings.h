// Per-player on/off switch for the first-person walk camera (2026-09-25 request: selectable, per player,
// changeable at any time during the game, default OFF).
//
// Lives on the GameInstance so the choice survives the minigame level trips. A new board (Doboroku_Main opened
// while BP_DoborokuGameInstance.bHasSavedGame is false: title screen, "もういちど") resets every player to OFF.
// BP_BoardCamera asks UDoborokuGameLibrary::IsFirstPersonEnabled(PlayerNumber); the dice HUD toggles it.
#pragma once

#include "CoreMinimal.h"
#include "Subsystems/GameInstanceSubsystem.h"
#include "DoborokuFirstPersonSettings.generated.h"

UCLASS()
class DOBOROKU_DEV_API UDoborokuFirstPersonSettings : public UGameInstanceSubsystem
{
	GENERATED_BODY()
public:
	virtual void Initialize(FSubsystemCollectionBase& Collection) override;
	virtual void Deinitialize() override;

	static UDoborokuFirstPersonSettings* Get(const UObject* WorldContextObject);

	bool IsEnabled(int32 PlayerNumber) const { return PlayerNumber >= 1 && PlayerNumber <= 4 && bEnabled[PlayerNumber - 1]; }
	void SetEnabled(int32 PlayerNumber, bool bOn) { if (PlayerNumber >= 1 && PlayerNumber <= 4) bEnabled[PlayerNumber - 1] = bOn; }
	void ResetAll() { for (bool& B : bEnabled) B = false; }

private:
	void OnWorldActorsInitialized(const FActorsInitializedParams& Params);
	bool bEnabled[4] = { false, false, false, false };
	FDelegateHandle WorldHandle;
};
