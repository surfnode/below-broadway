using UnrealBuildTool;
using System.Collections.Generic;

public class BelowBroadwayEditorTarget : TargetRules
{
	public BelowBroadwayEditorTarget(TargetInfo Target) : base(Target)
	{
		Type = TargetType.Editor;
		DefaultBuildSettings = BuildSettingsVersion.Latest;
		IncludeOrderVersion = EngineIncludeOrderVersion.Latest;
		ExtraModuleNames.Add("BelowBroadway");
	}
}
