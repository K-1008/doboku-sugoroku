// Test helpers: write any property on a live object, bypassing the editor's "cannot be edited on instances"
// restriction that blocks Python's set_editor_property on Blueprint variables during PIE.
#pragma once

#include "CoreMinimal.h"
#include "Kismet/BlueprintFunctionLibrary.h"
#include "DoborokuDebugLibrary.generated.h"

UCLASS()
class UDoborokuDebugLibrary : public UBlueprintFunctionLibrary
{
	GENERATED_BODY()
public:
	/** Sets a bool/int/float/double/byte/enum/object property by name. Value is parsed with ImportText (e.g. "true", "3", "2.5"). */
	UFUNCTION(BlueprintCallable, Category = "Doboroku|Debug")
	static bool SetPropertyByName(UObject* Target, FName PropertyName, const FString& Value);

	/** Sets an object-reference property by name. */
	UFUNCTION(BlueprintCallable, Category = "Doboroku|Debug")
	static bool SetObjectPropertyByName(UObject* Target, FName PropertyName, UObject* Value);

	/** Returns the property as text (ExportText). */
	UFUNCTION(BlueprintCallable, Category = "Doboroku|Debug")
	static FString GetPropertyByName(UObject* Target, FName PropertyName);
	/** Presses and releases a key as Slate user UserIndex (0 = player 1's pad / keyboard, 1 = the 2nd pad, ...), through
	 *  the real Slate input path (input pre-processors included). Lets tests act as the 2nd..4th controller. */
	UFUNCTION(BlueprintCallable, Category = "Doboroku|Debug")
	static bool SimulateUserKeyState(int32 UserIndex, FName KeyName, bool bDown);
	/** Press and release in one go. */
	UFUNCTION(BlueprintCallable, Category = "Doboroku|Debug")
	static bool SimulateUserKey(int32 UserIndex, FName KeyName);
	/** "none" / "viewport" / "inside viewport" / "elsewhere": where Slate user UserIndex's keyboard focus is (split-screen
	 *  pad checks: a pad whose user has no focus in the game viewport reaches no PlayerController). */
	UFUNCTION(BlueprintCallable, Category = "Doboroku|Debug")
	static FString GetUserFocusInfo(int32 UserIndex);
};
