// Startup fix for Intel integrated graphics (2026-12-12).
//
// On Intel GPUs UE 5.8's D3D12 RHI turns on Intel's "64-bit atomics emulation" while probing the adapter, but the
// Intel extension context it creates afterwards for the real device can come back null (seen with Intel(R) Graphics,
// driver 32.0.101.5869). The first texture that needs 64-bit atomics (Nanite / VSM) then calls
// INTC_D3D12_GetResourceAllocationInfo with that null context and the game crashes about one second after the board
// map loads (EXCEPTION_ACCESS_VIOLATION reading 0x8 in igdext64.dll). The engine's own switch "-novendordevice"
// skips the vendor extensions; the GPU then uses its native 64-bit atomics (DX12 SM 6.6) instead.
//
// This module is loaded at PostConfigInit, i.e. before the RHI is created, and adds -novendordevice to the command
// line when the game will render on an Intel GPU: -preferIntel was given, or there is no NVIDIA / AMD GPU at all.
// A laptop with Intel + NVIDIA renders on the NVIDIA GPU (the engine prefers it) and keeps its vendor extensions.
// Not in the editor (game builds only). Opt out with -DoborokuKeepVendorDevice.
#include "CoreMinimal.h"
#include "Misc/CommandLine.h"
#include "Modules/ModuleManager.h"

#if PLATFORM_WINDOWS && !WITH_EDITOR
#include "Windows/AllowWindowsPlatformTypes.h"
#include <dxgi1_6.h>
#include "Windows/HideWindowsPlatformTypes.h"
#endif

class FDoborokuBootModule : public IModuleInterface
{
public:
	virtual void StartupModule() override
	{
#if PLATFORM_WINDOWS && !WITH_EDITOR
		const TCHAR* Cmd = FCommandLine::Get();
		if (FParse::Param(Cmd, TEXT("novendordevice")) || FParse::Param(Cmd, TEXT("DoborokuKeepVendorDevice"))) return;

		bool bIntel = false, bOtherHardware = false;
		IDXGIFactory1* Factory = nullptr;
		if (SUCCEEDED(CreateDXGIFactory1(__uuidof(IDXGIFactory1), reinterpret_cast<void**>(&Factory))) && Factory)
		{
			IDXGIAdapter1* Adapter = nullptr;
			for (UINT I = 0; Factory->EnumAdapters1(I, &Adapter) != DXGI_ERROR_NOT_FOUND; ++I)
			{
				DXGI_ADAPTER_DESC1 Desc;
				if (Adapter && SUCCEEDED(Adapter->GetDesc1(&Desc)) && !(Desc.Flags & DXGI_ADAPTER_FLAG_SOFTWARE))
				{
					if (Desc.VendorId == 0x8086) bIntel = true;
					else if (Desc.VendorId == 0x10DE || Desc.VendorId == 0x1002) bOtherHardware = true;
				}
				if (Adapter) Adapter->Release();
				Adapter = nullptr;
			}
			Factory->Release();
		}
		const bool bRendersOnIntel = bIntel && (!bOtherHardware || FParse::Param(Cmd, TEXT("preferIntel")));
		if (bRendersOnIntel)
		{
			FCommandLine::Append(TEXT(" -novendordevice"));
		}
#endif
	}
};

IMPLEMENT_MODULE(FDoborokuBootModule, DoborokuBoot)
