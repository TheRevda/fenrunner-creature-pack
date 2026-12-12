using UnrealBuildTool;
public class FenrunnerEditorTarget : TargetRules {
    public FenrunnerEditorTarget(TargetInfo Target) : base(Target) {
        Type=TargetType.Editor; DefaultBuildSettings=BuildSettingsVersion.V6;
        IncludeOrderVersion=EngineIncludeOrderVersion.Unreal5_7; ExtraModuleNames.Add("Fenrunner");
    }
}
