#include "DoborokuHidGamepad.h"
#include "DoborokuPadSeat.h"

#include "IInputDevice.h"
#include "GenericPlatform/GenericApplication.h"
#include "GenericPlatform/GenericApplicationMessageHandler.h"
#include "GenericPlatform/GenericPlatformInputDeviceMapper.h"
#include "Framework/Application/SlateApplication.h"
#include "Misc/CoreDelegates.h"
#include "HAL/PlatformTime.h"
#include "Engine/Engine.h"
#include "Engine/World.h"
#include "Engine/GameInstance.h"
#include "Engine/LocalPlayer.h"
#include "GameFramework/PlayerController.h"

#if PLATFORM_WINDOWS
#include "Windows/WindowsHWrapper.h"
#include "Windows/WindowsApplication.h"
#include "Windows/AllowWindowsPlatformTypes.h"
THIRD_PARTY_INCLUDES_START
#include <setupapi.h>
#include <hidsdi.h>
#include <cfgmgr32.h>
THIRD_PARTY_INCLUDES_END
#include "Windows/HideWindowsPlatformTypes.h"
#endif

DEFINE_LOG_CATEGORY_STATIC(LogDoborokuHidPad, Log, All);

#if PLATFORM_WINDOWS
namespace
{
	enum class EDbkPadKind : uint8 { NintendoPro, DualShock4 };

	// our own button order; the key sent for each slot
	enum EDbkBtn : int32
	{
		DbkFaceBottom, DbkFaceRight, DbkFaceLeft, DbkFaceTop, DbkLShoulder, DbkRShoulder, DbkSpecialRight, DbkSpecialLeft,
		DbkLThumb, DbkRThumb, DbkLTrigger, DbkRTrigger, DbkDUp, DbkDDown, DbkDLeft, DbkDRight,
		DbkLUp, DbkLDown, DbkLLeft, DbkLRight, DbkRUp, DbkRDown, DbkRLeft, DbkRRight, DbkNumButtons
	};

	const FGamepadKeyNames::Type& DbkKeyFor(int32 I)
	{
		static const FGamepadKeyNames::Type Keys[DbkNumButtons] = {
			FGamepadKeyNames::FaceButtonBottom, FGamepadKeyNames::FaceButtonRight, FGamepadKeyNames::FaceButtonLeft,
			FGamepadKeyNames::FaceButtonTop, FGamepadKeyNames::LeftShoulder, FGamepadKeyNames::RightShoulder,
			FGamepadKeyNames::SpecialRight, FGamepadKeyNames::SpecialLeft, FGamepadKeyNames::LeftThumb,
			FGamepadKeyNames::RightThumb, FGamepadKeyNames::LeftTriggerThreshold, FGamepadKeyNames::RightTriggerThreshold,
			FGamepadKeyNames::DPadUp, FGamepadKeyNames::DPadDown, FGamepadKeyNames::DPadLeft, FGamepadKeyNames::DPadRight,
			FGamepadKeyNames::LeftStickUp, FGamepadKeyNames::LeftStickDown, FGamepadKeyNames::LeftStickLeft,
			FGamepadKeyNames::LeftStickRight, FGamepadKeyNames::RightStickUp, FGamepadKeyNames::RightStickDown,
			FGamepadKeyNames::RightStickLeft, FGamepadKeyNames::RightStickRight };
		return Keys[I];
	}

	// HID button usage (1-based) -> our slot, per pad kind (by printed label; -1 = unused)
	const int32 DbkProButtons[15] = { -1, DbkFaceRight /*B*/, DbkFaceBottom /*A*/, DbkFaceTop /*Y*/, DbkFaceLeft /*X*/,
		DbkLShoulder /*L*/, DbkRShoulder /*R*/, DbkLTrigger /*ZL*/, DbkRTrigger /*ZR*/, DbkSpecialLeft /*-*/,
		DbkSpecialRight /*+*/, DbkLThumb, DbkRThumb, -1 /*Home*/, -1 /*Capture*/ };
	const int32 DbkDs4Buttons[15] = { -1, DbkFaceLeft /*Square*/, DbkFaceBottom /*Cross*/, DbkFaceRight /*Circle*/,
		DbkFaceTop /*Triangle*/, DbkLShoulder, DbkRShoulder, DbkLTrigger /*L2*/, DbkRTrigger /*R2*/,
		DbkSpecialLeft /*Share*/, DbkSpecialRight /*Options*/, DbkLThumb, DbkRThumb, -1 /*PS*/, -1 /*Pad*/ };

	constexpr float DbkStickButtonDeadZone = 0.35f;
	constexpr double DbkInitialRepeat = 0.2;
	constexpr double DbkRepeat = 0.1;
	constexpr double DbkRescanTime = 2.0;
	/** A Pro Controller paired over Bluetooth AND plugged in by USB shows up as two HID pads; its two reports of one press
	 *  do not always arrive in the same poll (2026-09-28: the same-frame check alone could let one pad join twice). */
	constexpr double DbkDupWindow = 0.35;

	struct FDbkPadState
	{
		bool B[DbkNumButtons] = {};
		float LX = 0.f, LY = 0.f, RX = 0.f, RY = 0.f, LT = 0.f, RT = 0.f;
	};

	struct FDbkHidPad
	{
		FString Path;
		FString Label;                // for the log: "USB 6&35c399e5&0&0000" / "BT 748469DBD3FA"
		EDbkPadKind Kind = EDbkPadKind::NintendoPro;
		HANDLE File = INVALID_HANDLE_VALUE;
		HANDLE Event = nullptr;
		PHIDP_PREPARSED_DATA Pre = nullptr;
		HIDP_CAPS Caps = {};
		TArray<uint8> ReadBuf;
		TArray<uint8> Latest;
		OVERLAPPED Ov = {};
		bool bPending = false;
		bool bDead = false;
		/** Player slot (0 = 1P ...), given on the pad's FIRST button press, -1 until then (2026-09-27): numbering by
		 *  enumeration order shifted every player when an unused pad / a second HID interface of one pad was present,
		 *  e.g. the 2nd player's pad became 3P and did nothing in a 2-player minigame. */
		int32 ControllerId = -1;
		int32 LampSeat = -1;
		/** Another HID interface of a pad that already joined (it fired the same first press within DbkDupWindow of it). */
		bool bDuplicate = false;
		/** Path of the pad this one was taken for a duplicate of; if the two ever disagree, this one joins after all. */
		FString DupOf;
		/** Buttons held at the last poll (for the duplicate check). */
		uint32 LastMask = 0;
		double DisagreeSince = -1.0;  // when a duplicate started pressing something its twin does not
		FPlatformUserId User = PLATFORMUSERID_NONE;
		FInputDeviceId Device = INPUTDEVICEID_NONE;
		FDbkPadState Sent;            // what the game has been told
		double NextRepeat[DbkNumButtons] = {};
		uint8 LoggedReportId = 0;
		/** The pad's Bluetooth MAC (12 hex digits; USB: from the 0x81 0x01 reply, Bluetooth: from the parent device id),
		 *  and the same bytes reversed (the USB reply's byte order is not documented). Empty until known.
		 *  One Pro Controller on a USB cable AND paired over Bluetooth is two HID pads with the same MAC: they are one
		 *  player (2026-09-28: suspected cause of "2P / 3P do nothing in the minigames": a second link joins as its own
		 *  player but never sends input). */
		FString Mac, MacRev;
		double LastReportTime = 0.0;  // newest input report of any kind
		double InfoAskTime = 0.0;     // last device-info request (to learn the MAC over USB)
		int32 InfoTries = 0;
		// "where did this press go" trace (2026-09-28, 2P/3P input missing in the minigames)
		double NextTraceTime = 0.0;
		FString TracedMap;

		// output reports (USB start-up handshake, player lamp), 2026-09-27
		bool bUsb = false;              // Pro Controller on a USB cable: sends nothing until it gets the handshake
		int32 InitStep = -1;            // -1 = not needed / finished
		double InitTime = 0.0;          // when the current step was sent
		int32 InitTries = 0;
		double LastFullReport = 0.0;    // time of the newest 0x30 / 0x21 report
		uint8 LastReply = 0;            // command byte of the newest 0x81 reply
		uint8 SubCounter = 0;
		HANDLE WEvent = nullptr;
		OVERLAPPED WOv = {};
		bool bWritePending = false;
		TArray<uint8> WriteBuf;

		~FDbkHidPad()
		{
			if (File != INVALID_HANDLE_VALUE)
			{
				if (bPending)
				{
					CancelIoEx(File, &Ov);
					DWORD Got = 0;
					GetOverlappedResult(File, &Ov, &Got, 1);    // the buffer must not be written after we free it
				}
				if (bWritePending)
				{
					CancelIoEx(File, &WOv);
					DWORD Got = 0;
					GetOverlappedResult(File, &WOv, &Got, 1);
				}
				CloseHandle(File);
			}
			if (Event) CloseHandle(Event);
			if (WEvent) CloseHandle(WEvent);
			if (Pre) HidD_FreePreparsedData(Pre);
		}

		/** Drains every report that has arrived; keeps the newest. */
		void Poll()
		{
			for (int32 N = 0; N < 64 && !bDead; ++N)
			{
				DWORD Got = 0;
				if (!bPending)
				{
					ResetEvent(Event);
					if (ReadFile(File, ReadBuf.GetData(), (DWORD)ReadBuf.Num(), &Got, &Ov))
					{
						Take(Got);
						continue;
					}
					if (GetLastError() != ERROR_IO_PENDING) { bDead = true; break; }
					bPending = true;
				}
				if (GetOverlappedResult(File, &Ov, &Got, 0))
				{
					bPending = false;
					Take(Got);
					continue;
				}
				if (GetLastError() != ERROR_IO_INCOMPLETE) bDead = true;
				break;
			}
		}

		/** Stores one received report: a Pro Controller's 0x81 (USB command reply) is not pad state. */
		void Take(DWORD Got)
		{
			if (!Got) return;
			const uint8 Id = ReadBuf[0];
			if (Kind == EDbkPadKind::NintendoPro)
			{
				if (Id == 0x81)
				{
					LastReply = Got > 1 ? ReadBuf[1] : 0;
					// 81 01 00 <type> <MAC x6>: the reply to the USB status request (handshake step 0)
					if (LastReply == 0x01 && Got >= 10 && Mac.IsEmpty())
					{
						for (int32 I = 4; I < 10; ++I) Mac += FString::Printf(TEXT("%02X"), ReadBuf[I]);
						for (int32 I = 9; I >= 4; --I) MacRev += FString::Printf(TEXT("%02X"), ReadBuf[I]);
						UE_LOG(LogDoborokuHidPad, Log, TEXT("USB Pro Controller %s: MAC %s"), *Label, *Mac);
					}
					return;
				}
				if (Id != 0x30 && Id != 0x21 && Id != 0x3F) return;
				if (Id != 0x3F) LastFullReport = FPlatformTime::Seconds();
				// reply to subcommand 0x02 (device info): [13] ack, [14] 0x02, [15..16] firmware, [17] type, [18] 0x02,
				// [19..24] MAC (the same order as the Bluetooth device id)
				if (Id == 0x21 && Got >= 25 && ReadBuf[14] == 0x02 && Mac.IsEmpty())
				{
					for (int32 I = 19; I < 25; ++I) Mac += FString::Printf(TEXT("%02X"), ReadBuf[I]);
					for (int32 I = 24; I >= 19; --I) MacRev += FString::Printf(TEXT("%02X"), ReadBuf[I]);
					UE_LOG(LogDoborokuHidPad, Log, TEXT("pad %s: MAC %s"), *Label, *Mac);
				}
			}
			LastReportTime = FPlatformTime::Seconds();
			Latest = TArray<uint8>(ReadBuf.GetData(), (int32)Got);
		}

		/** Sends an output report (padded to the pad's output report length). False if it could not be queued. */
		bool Write(const uint8* Data, int32 Len)
		{
			if (bDead || File == INVALID_HANDLE_VALUE) return false;
			DWORD Got = 0;
			if (bWritePending)
			{
				if (!GetOverlappedResult(File, &WOv, &Got, 0)) return false;   // the previous write is still going
				bWritePending = false;
			}
			if (!WEvent) WEvent = CreateEventW(nullptr, 1, 0, nullptr);
			const int32 OutLen = FMath::Max<int32>(Caps.OutputReportByteLength, Len);
			WriteBuf.SetNumZeroed(OutLen);
			FMemory::Memcpy(WriteBuf.GetData(), Data, Len);
			FMemory::Memzero(&WOv, sizeof(WOv));
			WOv.hEvent = WEvent;
			ResetEvent(WEvent);
			if (WriteFile(File, WriteBuf.GetData(), (DWORD)OutLen, &Got, &WOv)) return true;
			if (GetLastError() == ERROR_IO_PENDING) { bWritePending = true; return true; }
			return false;
		}

		/** Pro Controller subcommand (output report 0x01 with a neutral rumble block). */
		bool SubCommand(uint8 Cmd, uint8 Arg)
		{
			const uint8 B[12] = { 0x01, uint8(SubCounter++ & 0x0F), 0x00, 0x01, 0x40, 0x40, 0x00, 0x01, 0x40, 0x40, Cmd, Arg };
			return Write(B, 12);
		}

		/** USB start-up: status, handshake, 3 Mbit, handshake, USB only (no Bluetooth timeout), full input reports.
		 *  Each 0x80 command waits for its 0x81 reply (or a short timeout); repeated if no input arrives. */
		void TickUsbInit(double Now)
		{
			if (!bUsb) return;
			if (InitStep < 0)
			{
				// running: restart if the pad went quiet (unplugged and re-plugged, or it dropped the mode)
				if (LastFullReport > 0.0 && Now - LastFullReport > 3.0 && InitTries < 5) { InitStep = 0; InitTime = 0.0; LastFullReport = 0.0; }
				return;
			}
			static const uint8 Cmds[4] = { 0x01, 0x02, 0x03, 0x02 };
			const bool bSent = InitTime > 0.0;
			if (InitStep < 4)
			{
				if (!bSent) { LastReply = 0; const uint8 B[2] = { 0x80, Cmds[InitStep] }; if (Write(B, 2)) InitTime = Now; return; }
				if (LastReply == Cmds[InitStep] || Now - InitTime > 0.3) { ++InitStep; InitTime = 0.0; }
				return;
			}
			if (InitStep == 4)
			{
				if (!bSent) { const uint8 B[2] = { 0x80, 0x04 }; if (Write(B, 2)) InitTime = Now; return; }
				if (Now - InitTime > 0.1) { ++InitStep; InitTime = 0.0; }
				return;
			}
			if (InitStep == 5)
			{
				if (!bSent) { if (SubCommand(0x03, 0x30)) InitTime = Now; return; }   // input report mode: full (0x30)
				if (Now - InitTime > 0.1) { ++InitStep; InitTime = 0.0; }
				return;
			}
			// wait for the first full report; try again from the start if none comes
			if (LastFullReport > 0.0)
			{
				InitStep = -1;
				UE_LOG(LogDoborokuHidPad, Log, TEXT("USB Pro Controller %s started"), *Label);
			}
			else if (InitTime == 0.0) InitTime = Now;
			else if (Now - InitTime > 1.5)
			{
				++InitTries;
				InitStep = InitTries < 5 ? 0 : -1;
				InitTime = 0.0;
				UE_LOG(LogDoborokuHidPad, Log, TEXT("USB Pro Controller %s: no input after the handshake (try %d)"), *Label, InitTries);
			}
		}

		/** Normalised 0..1 value of a generic-desktop usage, or -1 if the report has none. */
		float Value01(USAGE Usage) const
		{
			HIDP_VALUE_CAPS VC[16];
			USHORT Num = 16;
			if (HidP_GetSpecificValueCaps(HidP_Input, HID_USAGE_PAGE_GENERIC, 0, Usage, VC, &Num, Pre) != HIDP_STATUS_SUCCESS || Num == 0) return -1.f;
			ULONG Raw = 0;
			if (HidP_GetUsageValue(HidP_Input, HID_USAGE_PAGE_GENERIC, 0, Usage, &Raw, Pre, (PCHAR)Latest.GetData(), (ULONG)Latest.Num()) != HIDP_STATUS_SUCCESS) return -1.f;
			double Min = VC[0].LogicalMin, Max = VC[0].LogicalMax;
			if (Max <= Min) { Min = 0.0; Max = double((1ull << FMath::Clamp<int32>(VC[0].BitSize, 1, 31)) - 1); }   // unsigned 16-bit reported as -1
			return float(FMath::Clamp((double(Raw) - Min) / FMath::Max(Max - Min, 1.0), 0.0, 1.0));
		}

		bool Hat(bool& Up, bool& Down, bool& Left, bool& Right) const
		{
			HIDP_VALUE_CAPS VC[4];
			USHORT Num = 4;
			if (HidP_GetSpecificValueCaps(HidP_Input, HID_USAGE_PAGE_GENERIC, 0, HID_USAGE_GENERIC_HATSWITCH, VC, &Num, Pre) != HIDP_STATUS_SUCCESS || Num == 0) return false;
			ULONG Raw = 0;
			if (HidP_GetUsageValue(HidP_Input, HID_USAGE_PAGE_GENERIC, 0, HID_USAGE_GENERIC_HATSWITCH, &Raw, Pre, (PCHAR)Latest.GetData(), (ULONG)Latest.Num()) != HIDP_STATUS_SUCCESS) return false;
			const int32 D = int32(Raw) - VC[0].LogicalMin;      // 0 = up, clockwise; anything past 7 = centred
			if (D < 0 || D > 7) return true;
			Up = D == 7 || D == 0 || D == 1;
			Right = D >= 1 && D <= 3;
			Down = D >= 3 && D <= 5;
			Left = D >= 5 && D <= 7;
			return true;
		}

		/** Current state from the newest report; false if there is nothing usable yet. */
		bool Read(FDbkPadState& S)
		{
			if (Latest.Num() == 0) return false;
			const uint8* D = Latest.GetData();
			if (LoggedReportId != D[0])
			{
				LoggedReportId = D[0];
				UE_LOG(LogDoborokuHidPad, Log, TEXT("pad %s player %d (%s) report id 0x%02X, %d bytes"), *Label, ControllerId + 1,
					Kind == EDbkPadKind::NintendoPro ? TEXT("Pro Controller") : TEXT("DualShock 4"), D[0], Latest.Num());
			}
			// Pro Controller in full report mode (Steam or another app may have switched it): vendor layout
			if (Kind == EDbkPadKind::NintendoPro && (D[0] == 0x30 || D[0] == 0x21) && Latest.Num() >= 12)
			{
				const uint8 R = D[3], M = D[4], L = D[5];
				S.B[DbkFaceTop] = R & 0x01;  S.B[DbkFaceLeft] = R & 0x02;  S.B[DbkFaceRight] = R & 0x04;  S.B[DbkFaceBottom] = R & 0x08;
				S.B[DbkRShoulder] = R & 0x40; S.B[DbkRTrigger] = R & 0x80;
				S.B[DbkSpecialLeft] = M & 0x01; S.B[DbkSpecialRight] = M & 0x02; S.B[DbkRThumb] = M & 0x04; S.B[DbkLThumb] = M & 0x08;
				S.B[DbkDDown] = L & 0x01; S.B[DbkDUp] = L & 0x02; S.B[DbkDRight] = L & 0x04; S.B[DbkDLeft] = L & 0x08;
				S.B[DbkLShoulder] = L & 0x40; S.B[DbkLTrigger] = L & 0x80;
				auto Stick = [](int32 V) { return FMath::Clamp((V - 2048) / 1400.f, -1.f, 1.f); };
				S.LX = Stick(D[6] | ((D[7] & 0x0F) << 8));
				S.LY = Stick((D[7] >> 4) | (D[8] << 4));          // Nintendo sticks already grow upward
				S.RX = Stick(D[9] | ((D[10] & 0x0F) << 8));
				S.RY = Stick((D[10] >> 4) | (D[11] << 4));
				S.LT = S.B[DbkLTrigger] ? 1.f : 0.f;
				S.RT = S.B[DbkRTrigger] ? 1.f : 0.f;
				return true;
			}
			// standard HID gamepad report (Pro Controller simple mode 0x3F, DualShock 4)
			USAGE Usages[32];
			ULONG Num = 32;
			if (HidP_GetUsages(HidP_Input, HID_USAGE_PAGE_BUTTON, 0, Usages, &Num, Pre, (PCHAR)Latest.GetData(), (ULONG)Latest.Num()) != HIDP_STATUS_SUCCESS) return false;
			const int32* Map = Kind == EDbkPadKind::NintendoPro ? DbkProButtons : DbkDs4Buttons;
			for (ULONG I = 0; I < Num; ++I)
			{
				if (Usages[I] >= 1 && Usages[I] <= 14 && Map[Usages[I]] >= 0) S.B[Map[Usages[I]]] = true;
			}
			Hat(S.B[DbkDUp], S.B[DbkDDown], S.B[DbkDLeft], S.B[DbkDRight]);
			auto Axis = [](float V01) { return V01 < 0.f ? 0.f : V01 * 2.f - 1.f; };
			S.LX = Axis(Value01(HID_USAGE_GENERIC_X));
			S.LY = -Axis(Value01(HID_USAGE_GENERIC_Y));          // HID Y grows downward
			const bool bRxRy = Kind == EDbkPadKind::NintendoPro && Value01(HID_USAGE_GENERIC_RX) >= 0.f;
			S.RX = Axis(Value01(bRxRy ? HID_USAGE_GENERIC_RX : HID_USAGE_GENERIC_Z));
			S.RY = -Axis(Value01(bRxRy ? HID_USAGE_GENERIC_RY : HID_USAGE_GENERIC_RZ));
			if (Kind == EDbkPadKind::DualShock4)
			{
				S.LT = FMath::Max(0.f, Value01(HID_USAGE_GENERIC_RX));
				S.RT = FMath::Max(0.f, Value01(HID_USAGE_GENERIC_RY));
			}
			else
			{
				S.LT = S.B[DbkLTrigger] ? 1.f : 0.f;
				S.RT = S.B[DbkRTrigger] ? 1.f : 0.f;
			}
			return true;
		}
	};

	bool GDbkXboxStyle = false;
	typedef DWORD(WINAPI* FDbkXInputGetState)(DWORD, void*);

	class FDbkHidInputDevice : public IInputDevice
	{
	public:
		explicit FDbkHidInputDevice(const TSharedRef<FGenericApplicationMessageHandler>& InHandler) : Handler(InHandler)
		{
			HMODULE X = GetModuleHandleW(L"xinput1_4.dll");
			if (!X) X = LoadLibraryW(L"xinput1_4.dll");
			XInputGetStateFn = X ? (FDbkXInputGetState)(void*)GetProcAddress(X, "XInputGetState") : nullptr;
		}

		virtual void Tick(float) override {}

		virtual void SendControllerEvents() override
		{
			const double Now = FPlatformTime::Seconds();
			if (Now >= NextScan)
			{
				NextScan = Now + DbkRescanTime;
				Rescan();
				const bool bX = AnyXInputPad();
				if (bX != bXInputPresent)
				{
					UE_LOG(LogDoborokuHidPad, Warning, TEXT("%s"), bX
						? TEXT("an XInput pad is connected: Pro Controller / DualShock 4 pads are PAUSED (so Steam Input cannot send every press twice)")
						: TEXT("no XInput pad any more: Pro Controller / DualShock 4 pads are read again"));
				}
				bXInputPresent = bX;
				GDbkXboxStyle = bX && Pads.Num() == 0;   // a Switch pad next to it: Steam shows it as XInput, keep its names
			}
			RecentJoins.RemoveAll([Now](const FDbkJoin& J) { return Now - J.Time > DbkDupWindow; });
			for (int32 I = Pads.Num() - 1; I >= 0; --I)
			{
				FDbkHidPad& P = *Pads[I];
				P.Poll();
				P.TickUsbInit(Now);
				// a USB Pro Controller does not show its MAC anywhere else: ask for the device info once it streams
				if (P.Kind == EDbkPadKind::NintendoPro && P.bUsb && P.Mac.IsEmpty() && P.InitStep < 0 && P.LastFullReport > 0.0
					&& Now - P.InfoAskTime > 1.0 && P.InfoTries < 5)
				{
					if (P.SubCommand(0x02, 0x00)) { P.InfoAskTime = Now; ++P.InfoTries; }
				}
				FDbkPadState S;
				// a link in full report mode (0x30) streams ~60 reports a second; if it stops, its last report is stale
				// (e.g. the pad now talks over its other link) and must not keep a button held
				const bool bStale = P.Latest.Num() > 0 && P.Latest[0] == 0x30 && P.Kind == EDbkPadKind::NintendoPro
					&& Now - P.LastReportTime > 0.5;
				const bool bHave = !P.bDead && !bXInputPresent && !bStale && P.Read(S);
				if (!bHave) S = FDbkPadState();          // release everything (pad gone, or Steam Input took over)
				const uint32 Mask = bHave ? ButtonMask(S) : 0u;
				P.LastMask = Mask;
				if (P.bDuplicate)
				{
					// a real second pad that happened to press the same button at the same moment: once it keeps pressing
					// something its supposed twin does not (longer than the two interfaces of one pad can lag), it is its own pad
					const TUniquePtr<FDbkHidPad>* Twin = Pads.FindByPredicate([&P](const TUniquePtr<FDbkHidPad>& Q) { return Q->Path == P.DupOf; });
					const bool bDisagree = Mask != 0 && (!Twin || (*Twin)->LastMask != Mask);
					if (!bDisagree) P.DisagreeSince = -1.0;
					else if (P.DisagreeSince < 0.0) P.DisagreeSince = Now;
					if (bDisagree && Now - P.DisagreeSince > DbkDupWindow)
					{
						P.bDuplicate = false;
						P.DupOf.Reset();
						UE_LOG(LogDoborokuHidPad, Log, TEXT("pad %s is a separate pad after all"), *P.Label);
					}
				}
				if (P.ControllerId < 0 && bHave && Mask != 0)
				{
					// the other link (USB / Bluetooth) of a pad that already plays: same MAC -> the same player, whichever
					// link the pad talks over
					const TUniquePtr<FDbkHidPad>* Twin = Pads.FindByPredicate([&P](const TUniquePtr<FDbkHidPad>& Q)
						{ return Q.Get() != &P && Q->ControllerId >= 0 && SameMac(P, *Q); });
					if (Twin)
					{
						LinkTo(P, **Twin);
					}
					else if (!P.bDuplicate)
					{
						const FDbkJoin* Same = RecentJoins.FindByPredicate([Mask](const FDbkJoin& J) { return J.Mask == Mask; });
						const TUniquePtr<FDbkHidPad>* SamePad = Same ? Pads.FindByPredicate([Same](const TUniquePtr<FDbkHidPad>& Q) { return Q->Path == Same->Path; }) : nullptr;
						// two pads whose MACs are both known and differ are two pads, however close their first presses were
						const bool bKnownDifferent = SamePad && !P.Mac.IsEmpty() && !(*SamePad)->Mac.IsEmpty() && !SameMac(P, **SamePad);
						if (Same && !bKnownDifferent)
						{
							P.bDuplicate = true;   // one physical pad seen twice (e.g. USB + Bluetooth): only one of them plays
							P.DupOf = Same->Path;
							UE_LOG(LogDoborokuHidPad, Log, TEXT("pad %s ignored: same first press as pad %s that just joined"), *P.Label,
								SamePad ? *(*SamePad)->Label : TEXT("?"));
						}
						else
						{
							RecentJoins.Add({ Mask, Now, P.Path });
							Assign(P, Mask);
						}
					}
				}
				if (P.ControllerId >= 0) Send(P, S, Now);
				if (P.bDead)
				{
					UE_LOG(LogDoborokuHidPad, Log, TEXT("pad %s (player %d) disconnected"), *P.Label, P.ControllerId + 1);
					// the pad's other link may still use the same device id
					const bool bShared = P.Device.IsValid() && Pads.ContainsByPredicate([&P](const TUniquePtr<FDbkHidPad>& Q)
						{ return Q.Get() != &P && Q->Device == P.Device; });
					if (P.Device.IsValid() && !bShared)
					{
						IPlatformInputDeviceMapper::Get().Internal_SetInputDeviceConnectionState(P.Device, EInputDeviceConnectionState::Disconnected);
					}
					Pads.RemoveAt(I);
				}
			}
		}

		virtual void SetMessageHandler(const TSharedRef<FGenericApplicationMessageHandler>& InHandler) override { Handler = InHandler; }
		virtual bool Exec(UWorld*, const TCHAR*, FOutputDevice&) override { return false; }
		virtual void SetChannelValue(int32, FForceFeedbackChannelType, float) override {}
		virtual void SetChannelValues(int32, const FForceFeedbackValues&) override {}
		virtual bool SupportsForceFeedback(int32) override { return false; }
		virtual bool IsGamepadAttached() const override { return Pads.Num() > 0; }

	private:
		void Send(FDbkHidPad& P, const FDbkPadState& S, double Now)
		{
			if (!EnsureMapped(P)) return;
			const FPlatformUserId User = P.User;
			const FInputDeviceId Device = P.Device;
			FDbkPadState B = S;
			B.B[DbkLUp] = S.LY > DbkStickButtonDeadZone;  B.B[DbkLDown] = S.LY < -DbkStickButtonDeadZone;
			B.B[DbkLLeft] = S.LX < -DbkStickButtonDeadZone; B.B[DbkLRight] = S.LX > DbkStickButtonDeadZone;
			B.B[DbkRUp] = S.RY > DbkStickButtonDeadZone;  B.B[DbkRDown] = S.RY < -DbkStickButtonDeadZone;
			B.B[DbkRLeft] = S.RX < -DbkStickButtonDeadZone; B.B[DbkRRight] = S.RX > DbkStickButtonDeadZone;

			auto Analog = [&](const FGamepadKeyNames::Type& Key, float New, float& Old)
			{
				if (New != Old || FMath::Abs(New) > 0.1f) Handler->OnControllerAnalog(Key, User, Device, New);
				Old = New;
			};
			Analog(FGamepadKeyNames::LeftAnalogX, B.LX, P.Sent.LX);
			Analog(FGamepadKeyNames::LeftAnalogY, B.LY, P.Sent.LY);
			Analog(FGamepadKeyNames::RightAnalogX, B.RX, P.Sent.RX);
			Analog(FGamepadKeyNames::RightAnalogY, B.RY, P.Sent.RY);
			Analog(FGamepadKeyNames::LeftTriggerAnalog, B.LT, P.Sent.LT);
			Analog(FGamepadKeyNames::RightTriggerAnalog, B.RT, P.Sent.RT);

			for (int32 I = 0; I < DbkNumButtons; ++I)
			{
				if (B.B[I] != P.Sent.B[I])
				{
					if (B.B[I])
					{
						Handler->OnControllerButtonPressed(DbkKeyFor(I), User, Device, false);
						TracePress(P, DbkKeyFor(I), Now);
						P.NextRepeat[I] = Now + DbkInitialRepeat;
					}
					else
					{
						Handler->OnControllerButtonReleased(DbkKeyFor(I), User, Device, false);
					}
				}
				else if (B.B[I] && P.NextRepeat[I] <= Now)
				{
					Handler->OnControllerButtonPressed(DbkKeyFor(I), User, Device, true);
					P.NextRepeat[I] = Now + DbkRepeat;
				}
				P.Sent.B[I] = B.B[I];
			}
		}

		/** Logs where a press goes: which local player the engine picks for the pad's device, its PlayerController, and
		 *  what the Slate user has focused. Once per map per pad, then at most every 5 s (2026-09-28 diagnosis of
		 *  "2P / 3P do nothing in the minigames"). */
		void TracePress(FDbkHidPad& P, FName Key, double Now)
		{
			UWorld* World = nullptr;
			if (GEngine)
			{
				for (const FWorldContext& C : GEngine->GetWorldContexts())
				{
					if ((C.WorldType == EWorldType::PIE || C.WorldType == EWorldType::Game) && C.World()) { World = C.World(); break; }
				}
			}
			const FString Map = World ? World->GetMapName() : TEXT("(no game world)");
			if (Map == P.TracedMap && Now < P.NextTraceTime) return;
			P.TracedMap = Map;
			P.NextTraceTime = Now + 5.0;
			FString Target = TEXT("NO local player");
			if (World && GEngine)
			{
				if (ULocalPlayer* LP = GEngine->GetLocalPlayerFromInputDevice(World, P.Device))
				{
					APlayerController* PC = LP->GetPlayerController(World);
					Target = FString::Printf(TEXT("local player cid %d (%s)"), LP->GetControllerId(), PC ? *PC->GetName() : TEXT("no PC"));
				}
				const int32 NumLP = World->GetGameInstance() ? World->GetGameInstance()->GetNumLocalPlayers() : 0;
				Target += FString::Printf(TEXT(", %d local players"), NumLP);
			}
			FString Focus = TEXT("?");
			if (FSlateApplication::IsInitialized())
			{
				const TOptional<int32> UI = FSlateApplication::Get().GetUserIndexForInputDevice(P.Device);
				if (UI.IsSet())
				{
					const TSharedPtr<SWidget> W = FSlateApplication::Get().GetUserFocusedWidget(UI.GetValue());
					Focus = FString::Printf(TEXT("slate user %d focus %s"), UI.GetValue(), W.IsValid() ? *W->GetTypeAsString() : TEXT("none"));
				}
				else Focus = TEXT("no slate user for this device");
			}
			UE_LOG(LogDoborokuHidPad, Log, TEXT("[%s] player %d (%s) pressed %s -> %s; %s"), *Map, P.ControllerId + 1, *P.Label,
				*Key.ToString(), *Target, *Focus);
		}

		// Slate resolves the user from the device -> user table (GetUserForInputDevice), not from the
		// user argument, so a device that is not registered to a user trips its UserIndex >= 0 check.
		// Give each HID pad its own device id and register it to a valid local user.
		bool EnsureMapped(FDbkHidPad& P)
		{
			IPlatformInputDeviceMapper& Mapper = IPlatformInputDeviceMapper::Get();
			if (P.Device.IsValid() && Mapper.GetUserForInputDevice(P.Device).IsValid())
			{
				const FPlatformUserId Now = Mapper.GetUserForInputDevice(P.Device);
				if (Now != P.User) { P.User = Now; Lamp(P); }   // UDoborokuPadSeat moved the seats
				return true;
			}
			if (!P.Device.IsValid()) P.Device = Mapper.AllocateNewInputDeviceId();
			FPlatformUserId U = Mapper.GetPlatformUserForUserIndex(UDoborokuPadSeat::JoinSeat(P.Device, P.ControllerId));
			if (!U.IsValid()) U = Mapper.GetPrimaryPlatformUser();
			if (!P.Device.IsValid() || !U.IsValid()) return false;
			Mapper.Internal_MapInputDeviceToUser(P.Device, U, EInputDeviceConnectionState::Connected);
			P.User = Mapper.GetUserForInputDevice(P.Device);
			Lamp(P);
			const bool bOk = P.User.IsValid();
			UE_LOG(LogDoborokuHidPad, Log, TEXT("pad %d mapped to device %d user %d (%s)"), P.ControllerId,
				P.Device.GetId(), P.User.GetInternalId(), bOk ? TEXT("ok") : TEXT("FAILED"));
			return bOk;
		}

		bool AnyXInputPad() const
		{
			if (!XInputGetStateFn) return false;
			uint8 State[16];
			for (DWORD I = 0; I < 4; ++I)
			{
				if (XInputGetStateFn(I, State) == ERROR_SUCCESS) return true;
			}
			return false;
		}

		static bool KindOf(USHORT Vid, USHORT Pid, EDbkPadKind& Out)
		{
			if (Vid == 0x057E && Pid == 0x2009) { Out = EDbkPadKind::NintendoPro; return true; }
			if (Vid == 0x054C && (Pid == 0x05C4 || Pid == 0x09CC || Pid == 0x0BA0)) { Out = EDbkPadKind::DualShock4; return true; }
			return false;
		}

		static bool AnyButton(const FDbkPadState& S)
		{
			for (int32 I = 0; I < DbkNumButtons; ++I) if (S.B[I]) return true;
			return false;
		}
		static uint32 ButtonMask(const FDbkPadState& S)
		{
			uint32 M = 0;
			for (int32 I = 0; I < DbkNumButtons && I < 32; ++I) if (S.B[I]) M |= 1u << I;
			return M;
		}

		static bool SameMac(const FDbkHidPad& A, const FDbkHidPad& B)
		{
			if (A.Mac.IsEmpty() || B.Mac.IsEmpty()) return false;
			return A.Mac == B.Mac || A.Mac == B.MacRev || A.MacRev == B.Mac;
		}

		/** P is the other link of Twin's pad: same player, same input device (so the game sees one pad). */
		void LinkTo(FDbkHidPad& P, const FDbkHidPad& Twin)
		{
			P.ControllerId = Twin.ControllerId;
			P.Device = Twin.Device;
			P.User = Twin.User;
			P.bDuplicate = false;
			P.DupOf.Reset();
			UE_LOG(LogDoborokuHidPad, Log, TEXT("pad %s is the other link of player %d (%s, same MAC %s): it plays as player %d too"),
				*P.Label, Twin.ControllerId + 1, *Twin.Label, *P.Mac, Twin.ControllerId + 1);
		}

		/** First button press: the lowest free player slot (a slot is freed when its pad disconnects). */
		void Assign(FDbkHidPad& P, uint32 Mask)
		{
			int32 Id = 0;
			while (Pads.ContainsByPredicate([Id](const TUniquePtr<FDbkHidPad>& Q) { return Q->ControllerId == Id; })) ++Id;
			P.ControllerId = Id;
			UE_LOG(LogDoborokuHidPad, Log, TEXT("pad %s (MAC %s) joined as player %d (buttons 0x%X)"), *P.Label,
				P.Mac.IsEmpty() ? TEXT("unknown") : *P.Mac, Id + 1, Mask);
			Lamp(P);
		}

		/** Player lamp 1..4 on the Pro Controller, so everybody can see which pad is which player. */
		void Lamp(FDbkHidPad& P)
		{
			const int32 Seat = P.User.IsValid() ? IPlatformInputDeviceMapper::Get().GetUserIndexForPlatformUser(P.User) : P.ControllerId;
			if (P.Kind != EDbkPadKind::NintendoPro || Seat < 0 || Seat > 3 || Seat == P.LampSeat) return;
			P.LampSeat = Seat;
			P.SubCommand(0x30, uint8(1u << Seat));
		}

		void Rescan()
		{
			GUID HidGuid;
			HidD_GetHidGuid(&HidGuid);
			HDEVINFO Info = SetupDiGetClassDevsW(&HidGuid, nullptr, nullptr, DIGCF_PRESENT | DIGCF_DEVICEINTERFACE);
			if (Info == INVALID_HANDLE_VALUE) return;
			SP_DEVICE_INTERFACE_DATA If = {};
			If.cbSize = sizeof(If);
			for (DWORD Idx = 0; SetupDiEnumDeviceInterfaces(Info, nullptr, &HidGuid, Idx, &If); ++Idx)
			{
				DWORD Need = 0;
				SetupDiGetDeviceInterfaceDetailW(Info, &If, nullptr, 0, &Need, nullptr);
				if (Need == 0) continue;
				TArray<uint8> Buf;
				Buf.SetNumZeroed(Need);
				PSP_DEVICE_INTERFACE_DETAIL_DATA_W Detail = (PSP_DEVICE_INTERFACE_DETAIL_DATA_W)Buf.GetData();
				Detail->cbSize = sizeof(SP_DEVICE_INTERFACE_DETAIL_DATA_W);
				SP_DEVINFO_DATA DevData = {};
				DevData.cbSize = sizeof(DevData);
				if (!SetupDiGetDeviceInterfaceDetailW(Info, &If, Detail, Need, nullptr, &DevData)) continue;
				const FString Path(Detail->DevicePath);
				if (Pads.ContainsByPredicate([&](const TUniquePtr<FDbkHidPad>& P) { return P->Path == Path; })) continue;
				TryOpen(Path, ParentId(DevData.DevInst));
			}
			SetupDiDestroyDeviceInfoList(Info);
		}

		/** Device instance id of the HID collection's parent: "USB\VID_057E&PID_2009\..." or, over Bluetooth,
		 *  "BTHENUM\{00001124-...}_VID&0002057e_PID&2009\7&2e55a187&0&748469DBD3FA_C00000000" (ends in the pad's MAC). */
		static FString ParentId(DWORD DevInst)
		{
			DEVINST Parent = 0;
			if (CM_Get_Parent(&Parent, DevInst, 0) != CR_SUCCESS) return FString();
			WCHAR Buf[512] = {};
			if (CM_Get_Device_IDW(Parent, Buf, 511, 0) != CR_SUCCESS) return FString();
			return FString(Buf);
		}

		/** "..._748469DBD3FA_C00000000" -> "748469DBD3FA" (empty if the id has no MAC). */
		static FString MacFromBluetoothId(const FString& Id)
		{
			if (!Id.StartsWith(TEXT("BTHENUM"), ESearchCase::IgnoreCase)) return FString();
			FString Last = Id;
			int32 Cut;
			if (Id.FindLastChar(TEXT('\\'), Cut)) Last = Id.Mid(Cut + 1);
			if (Last.FindLastChar(TEXT('&'), Cut)) Last = Last.Mid(Cut + 1);
			const FString M = Last.Left(12).ToUpper();
			if (M.Len() != 12) return FString();
			for (const TCHAR C : M) if (!FChar::IsHexDigit(C)) return FString();
			return M;
		}

		void TryOpen(const FString& Path, const FString& Parent)
		{
			HANDLE F = CreateFileW(*Path, GENERIC_READ | GENERIC_WRITE, FILE_SHARE_READ | FILE_SHARE_WRITE, nullptr, OPEN_EXISTING, FILE_FLAG_OVERLAPPED, nullptr);
			if (F == INVALID_HANDLE_VALUE)
				F = CreateFileW(*Path, GENERIC_READ, FILE_SHARE_READ | FILE_SHARE_WRITE, nullptr, OPEN_EXISTING, FILE_FLAG_OVERLAPPED, nullptr);
			if (F == INVALID_HANDLE_VALUE) return;
			HIDD_ATTRIBUTES A = {};
			A.Size = sizeof(A);
			EDbkPadKind Kind;
			if (!HidD_GetAttributes(F, &A) || !KindOf(A.VendorID, A.ProductID, Kind)) { CloseHandle(F); return; }
			TUniquePtr<FDbkHidPad> P = MakeUnique<FDbkHidPad>();
			P->Path = Path;
			P->Kind = Kind;
			P->File = F;
			if (!HidD_GetPreparsedData(F, &P->Pre) || HidP_GetCaps(P->Pre, &P->Caps) != HIDP_STATUS_SUCCESS
				|| P->Caps.UsagePage != HID_USAGE_PAGE_GENERIC
				|| (P->Caps.Usage != HID_USAGE_GENERIC_GAMEPAD && P->Caps.Usage != HID_USAGE_GENERIC_JOYSTICK)
				|| P->Caps.InputReportByteLength == 0)
			{
				return;    // not the pad's input collection (the destructor closes it)
			}
			P->Event = CreateEventW(nullptr, 1, 0, nullptr);
			P->Ov.hEvent = P->Event;
			P->ReadBuf.SetNumZeroed(FMath::Max<int32>(P->Caps.InputReportByteLength, 64));
			// a wired Pro Controller's path is "hid#vid_057e&pid_2009..."; over Bluetooth it is "hid#{00001124-...}_vid&0002057e..."
			P->bUsb = Kind == EDbkPadKind::NintendoPro && Path.ToLower().Contains(TEXT("vid_057e&pid_2009"));
			if (P->bUsb) { P->InitStep = 0; P->InitTime = 0.0; }
			P->Mac = MacFromBluetoothId(Parent);
			for (int32 I = P->Mac.Len() - 2; I >= 0; I -= 2) P->MacRev += P->Mac.Mid(I, 2);
			if (!P->Mac.IsEmpty()) P->Label = TEXT("BT ") + P->Mac;
			else
			{
				// "\\?\hid#vid_057e&pid_2009#6&35c399e5&0&0000#{guid}" -> "USB 6&35c399e5&0&0000"
				TArray<FString> Parts;
				Path.ParseIntoArray(Parts, TEXT("#"));
				P->Label = FString(P->bUsb ? TEXT("USB ") : TEXT("HID ")) + (Parts.Num() >= 3 ? Parts[2] : Path.Right(24));
			}
			UE_LOG(LogDoborokuHidPad, Log, TEXT("pad connected (no player until its first button press): %s over %s [%s] (VID %04X PID %04X), input report %d bytes"),
				Kind == EDbkPadKind::NintendoPro ? TEXT("Switch Pro Controller") : TEXT("DualShock 4"), P->bUsb ? TEXT("USB") : TEXT("Bluetooth/other"),
				*P->Label, A.VendorID, A.ProductID, P->Caps.InputReportByteLength);
			Pads.Add(MoveTemp(P));
		}

		TSharedRef<FGenericApplicationMessageHandler> Handler;
		TArray<TUniquePtr<FDbkHidPad>> Pads;
		FDbkXInputGetState XInputGetStateFn = nullptr;
		double NextScan = 0.0;
		bool bXInputPresent = false;
		struct FDbkJoin { uint32 Mask; double Time; FString Path; };
		TArray<FDbkJoin> RecentJoins;
	};

	bool GDbkHidRegistered = false;

	void DbkAddDevice()
	{
		if (GDbkHidRegistered || !FSlateApplication::IsInitialized()) return;
		TSharedPtr<GenericApplication> App = FSlateApplication::Get().GetPlatformApplication();
		if (!App.IsValid()) return;
		GDbkHidRegistered = true;
		// the platform application is always FWindowsApplication on Windows (editor and game)
		static_cast<FWindowsApplication*>(App.Get())->AddExternalInputDevice(MakeShared<FDbkHidInputDevice>(App->GetMessageHandler()));
		UE_LOG(LogDoborokuHidPad, Log, TEXT("HID gamepad reader registered (Switch Pro Controller / DualShock 4)"));
	}
}
#endif

bool DoborokuHidGamepad::IsXboxStyle()
{
#if PLATFORM_WINDOWS
	return GDbkXboxStyle;
#else
	return false;
#endif
}

void DoborokuHidGamepad::Register()
{
#if PLATFORM_WINDOWS
	if (FSlateApplication::IsInitialized())
	{
		DbkAddDevice();
	}
	else
	{
		FCoreDelegates::GetOnPostEngineInit().AddLambda([]() { DbkAddDevice(); });
	}
#endif
}
