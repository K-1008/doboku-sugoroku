// Switch Pro Controller / DualShock 4 support without Steam Input (2026-09-26).
//
// UE on Windows only reads XInput pads. A Pro Controller or a DualShock 4 is a plain HID device, so unless Steam
// Input translates it (it did not when the editor was started from Steam) the game never sees a button. This input
// device reads those pads straight from HID and sends the same Gamepad_* keys the XInput plugin sends, so every
// menu (IInputProcessor), the board camera and the minigames' Enhanced Input work unchanged.
//
// Buttons follow the printed labels: Pro Controller A (right) = Gamepad_FaceButton_Bottom (confirm), B = back,
// X = FaceButton_Left, Y = FaceButton_Top. DualShock 4: Cross = confirm, Circle = back.
// While Steam Input (or a real Xbox pad) shows up as XInput, these pads are left alone so nothing is doubled.
// Player slots (1P, 2P, ...) are given in the order the pads' first buttons are pressed, not in enumeration order
// (2026-09-27): an unused pad or a second HID interface of one pad used to shift everybody (2P became 3P).
// A Pro Controller on a USB cable sends nothing until it gets the start-up handshake (0x80 01/02/03/02/04 + input
// mode 0x30); the reader sends it (2026-09-27). Joined Pro Controllers light their player lamp 1-4.
#pragma once

#include "CoreMinimal.h"

namespace DoborokuHidGamepad
{
	/** Adds the HID pad reader to the platform application (once). Safe to call before Slate is up. */
	void Register();
	/** Only Xbox style pads are connected (LB / RB / RT / the menu button instead of L / R / ZR / +). */
	bool IsXboxStyle();
}
