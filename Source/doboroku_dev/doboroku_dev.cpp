// Copyright Epic Games, Inc. All Rights Reserved.

#include "doboroku_dev.h"
#include "Modules/ModuleManager.h"
#include "DoborokuHidGamepad.h"

class FDoborokuGameModule : public FDefaultGameModuleImpl
{
public:
	virtual void StartupModule() override
	{
		// Switch Pro Controller / DualShock 4 read straight from HID (UE only reads XInput pads by itself)
		DoborokuHidGamepad::Register();
	}
};

IMPLEMENT_PRIMARY_GAME_MODULE( FDoborokuGameModule, doboroku_dev, "doboroku_dev" );
