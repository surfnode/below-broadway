using UnrealBuildTool;

public class BelowBroadway : ModuleRules
{
	public BelowBroadway(ReadOnlyTargetRules Target) : base(Target)
	{
		PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
		// Files define their own file-local S scale constant; unity builds merge them and clash once files are committed to git
		bUseUnity = false;

		PublicDependencyModuleNames.AddRange(new string[]
		{
			"Core",
			"CoreUObject",
			"Engine",
			"InputCore",
			"EnhancedInput",
			"GameplayTags",
			"CinematicCamera",
			"Slate",
			"SlateCore"
		});
	}
}
