using UnrealBuildTool;
public class FenrunnerTarget : TargetRules {
    public FenrunnerTarget(TargetInfo Target) : base(Target) {
        Type=TargetType.Game; DefaultBuildSettings=BuildSettingsVersion.V6;
        IncludeOrderVersion=EngineIncludeOrderVersion.Unreal5_7; ExtraModuleNames.Add("Fenrunner");
    }
}
