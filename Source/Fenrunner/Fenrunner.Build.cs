using UnrealBuildTool;
public class Fenrunner : ModuleRules {
    public Fenrunner(ReadOnlyTargetRules Target) : base(Target) {
        PCHUsage=PCHUsageMode.UseExplicitOrSharedPCHs;
        PublicDependencyModuleNames.AddRange(new string[]{"Core","CoreUObject","Engine","InputCore","AIModule"});
    }
}
