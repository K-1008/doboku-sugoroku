// Copyright Epic Games, Inc. All Rights Reserved.

using UnrealBuildTool;

public class doboroku_dev : ModuleRules
{
	public doboroku_dev(ReadOnlyTargetRules Target) : base(Target)
	{
		PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;

		// The .cpp files define helpers with the same names in anonymous namespaces, so they cannot be merged into one
		// unity file. It only worked while git listed them as changed (adaptive build); once committed the build failed.
		bUseUnity = false;
	
		PublicDependencyModuleNames.AddRange(new string[] { "Core", "CoreUObject", "Engine", "InputCore", "EnhancedInput" });

		PrivateDependencyModuleNames.AddRange(new string[] { "UMG", "Slate", "SlateCore", "Landscape", "Niagara", "ApplicationCore", "InputDevice", "Json", "RHI", "RenderCore", "MoviePlayer", "DeveloperSettings",
			// imitation-learning CPU (DoborokuImitation*): Learning Agents (experimental, UE 5.8)
			"LearningAgents", "LearningAgentsTraining", "Learning", "LearningTraining", "GameplayTags" });

		// DoborokuHidGamepad: Switch Pro Controller / DualShock 4 read from HID
		if (Target.Platform == UnrealTargetPlatform.Win64)
		{
			PublicSystemLibraries.AddRange(new string[] { "hid.lib", "setupapi.lib", "cfgmgr32.lib" });
		}

		// Uncomment if you are using Slate UI
		// PrivateDependencyModuleNames.AddRange(new string[] { "Slate", "SlateCore" });
		
		// Uncomment if you are using online features
		// PrivateDependencyModuleNames.Add("OnlineSubsystem");

		// To include OnlineSubsystemSteam, add it to the plugins section in your uproject file with the Enabled attribute set to true
	}
}
