using UnrealBuildTool;
public class Ridge : ModuleRules
{
    public Ridge(ReadOnlyTargetRules Target) : base(Target)
    {
        PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
        PrivateDependencyModuleNames.AddRange(new[] { "MoviePlayer", "MediaAssets", "AudioMixer", "Slate", "SlateCore", "Json", "ImageCore", "RHI" });
        PublicDependencyModuleNames.AddRange(new[] { "Core", "CoreUObject", "Engine", "InputCore", "ProceduralMeshComponent", "MeshDescription", "StaticMeshDescription", "PhysicsCore" });
    }
}
