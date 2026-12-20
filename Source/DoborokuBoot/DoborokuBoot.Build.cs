using UnrealBuildTool;

// Tiny module loaded at PostConfigInit (before the RHI starts) - see DoborokuBoot.cpp.
public class DoborokuBoot : ModuleRules
{
	public DoborokuBoot(ReadOnlyTargetRules Target) : base(Target)
	{
		PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
		PrivateDependencyModuleNames.AddRange(new string[] { "Core" });
		if (Target.Platform == UnrealTargetPlatform.Win64)
		{
			PublicSystemLibraries.Add("dxgi.lib");
		}
	}
}
