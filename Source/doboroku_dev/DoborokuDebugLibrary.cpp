#include "DoborokuDebugLibrary.h"
#include "Framework/Application/SlateApplication.h"
#include "Widgets/SViewport.h"
#include "GenericPlatform/GenericPlatformInputDeviceMapper.h"

namespace
{
	FProperty* FindProp(UObject* Target, FName Name)
	{
		if (!Target) return nullptr;
		if (FProperty* P = Target->GetClass()->FindPropertyByName(Name)) return P;
		// user-defined names can carry a GUID suffix; match by prefix
		const FString Prefix = Name.ToString() + TEXT("_");
		for (TFieldIterator<FProperty> It(Target->GetClass()); It; ++It)
			if (It->GetName().StartsWith(Prefix)) return *It;
		return nullptr;
	}
}

bool UDoborokuDebugLibrary::SetPropertyByName(UObject* Target, FName PropertyName, const FString& Value)
{
	FProperty* P = FindProp(Target, PropertyName);
	if (!P) return false;
	void* Addr = P->ContainerPtrToValuePtr<void>(Target);
	return P->ImportText_Direct(*Value, Addr, Target, PPF_None) != nullptr;
}

bool UDoborokuDebugLibrary::SetObjectPropertyByName(UObject* Target, FName PropertyName, UObject* Value)
{
	FObjectPropertyBase* P = CastField<FObjectPropertyBase>(FindProp(Target, PropertyName));
	if (!P) return false;
	if (Value && !Value->IsA(P->PropertyClass)) return false;
	P->SetObjectPropertyValue_InContainer(Target, Value);
	return true;
}

FString UDoborokuDebugLibrary::GetPropertyByName(UObject* Target, FName PropertyName)
{
	FProperty* P = FindProp(Target, PropertyName);
	if (!P) return FString();
	FString Out;
	P->ExportTextItem_Direct(Out, P->ContainerPtrToValuePtr<void>(Target), nullptr, Target, PPF_None);
	return Out;
}

bool UDoborokuDebugLibrary::SimulateUserKey(int32 UserIndex, FName KeyName)
{
	const bool bHandled = SimulateUserKeyState(UserIndex, KeyName, true);
	SimulateUserKeyState(UserIndex, KeyName, false);
	return bHandled;
}

bool UDoborokuDebugLibrary::SimulateUserKeyState(int32 UserIndex, FName KeyName, bool bDown)
{
	const FKey Key(KeyName);
	if (!Key.IsValid() || !FSlateApplication::IsInitialized()) return false;
	FSlateApplication& App = FSlateApplication::Get();
	// like a real pad (DoborokuHidGamepad): its own input device, registered to the platform user of UserIndex.
	// The FKeyEvent(user index) constructor uses the user index AS the device id, which may belong to player 1.
	static TMap<int32, FInputDeviceId> Devices;
	IPlatformInputDeviceMapper& Mapper = IPlatformInputDeviceMapper::Get();
	FInputDeviceId& Dev = Devices.FindOrAdd(UserIndex, INPUTDEVICEID_NONE);
	if (!Dev.IsValid() || !Mapper.GetUserForInputDevice(Dev).IsValid())
	{
		if (!Dev.IsValid()) Dev = Mapper.AllocateNewInputDeviceId();
		FPlatformUserId U = Mapper.GetPlatformUserForUserIndex(UserIndex);
		if (!U.IsValid()) return false;
		Mapper.Internal_MapInputDeviceToUser(Dev, U, EInputDeviceConnectionState::Connected);
	}
	// player 1's keyboard is the default device; a pad's seat may have been moved (UDoborokuPadSeat)
	const FInputDeviceId Use = UserIndex == 0 && !Key.IsGamepadKey() ? Mapper.GetDefaultInputDevice() : Dev;
	const int32 Seat = Mapper.GetUserIndexForPlatformUser(Mapper.GetUserForInputDevice(Use));
	const FKeyEvent E(Key, FModifierKeysState(), Use, false, 0, 0, Seat);
	return bDown ? App.ProcessKeyDownEvent(E) : App.ProcessKeyUpEvent(E);
}

FString UDoborokuDebugLibrary::GetUserFocusInfo(int32 UserIndex)
{
	if (!FSlateApplication::IsInitialized()) return TEXT("no slate");
	FSlateApplication& App = FSlateApplication::Get();
	const TSharedPtr<SViewport> VP = App.GetGameViewport();
	if (VP.IsValid() && VP->HasUserFocus(UserIndex).IsSet()) return TEXT("viewport");
	if (VP.IsValid() && VP->HasUserFocusedDescendants(UserIndex)) return TEXT("inside viewport");
	return App.GetUserFocusedWidget(UserIndex).IsValid() ? TEXT("elsewhere") : TEXT("none");
}
