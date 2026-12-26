using UnrealBuildTool;
using System.Collections.Generic;

public class BelowBroadwayTarget : TargetRules
{
	public BelowBroadwayTarget(TargetInfo Target) : base(Target)
	{
		Type = TargetType.Game;
		DefaultBuildSettings = BuildSettingsVersion.Latest;
		IncludeOrderVersion = EngineIncludeOrderVersion.Latest;
		ExtraModuleNames.Add("BelowBroadway");
	}
}
