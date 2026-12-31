#if WITH_EDITOR
#include "Rendering/SkeletalMeshModel.h"
#include "Rendering/SkeletalMeshLODModel.h"

namespace RidgeGloves
{
// Opt-in editor output for the offline authoring tool. Use the existing
// skeletal meshes' LOD0 buffers before applying any component overrides.
static bool ExportSource(USkeletalMesh& Mesh,int Profile)
{
    const auto* Imported=Mesh.GetImportedModel();
    auto* Data=Mesh.GetResourceForRendering();
    if(!Imported||Imported->LODModels.IsEmpty()||!Data||Data->LODRenderData.IsEmpty())return false;
    auto& Render=Data->LODRenderData[0];
    const auto& Geometry=Imported->LODModels[0];
    auto& Positions=Render.StaticVertexBuffers.PositionVertexBuffer;
    const auto& Basis=Render.StaticVertexBuffers.StaticMeshVertexBuffer;
    auto& Weights=Render.SkinWeightVertexBuffer;
    if(Profile<2&&(!Positions.GetVertexData()||!Weights.GetNeedsCPUAccess()))return false;
    FString Text;
    const auto& Skeleton=Mesh.GetRefSkeleton();
    for(int I=0;I<Skeleton.GetNum();++I)
    {
        FTransform Ref=Skeleton.GetRefBonePose()[I];
        for(int Parent=Skeleton.GetParentIndex(I);Parent>=0;Parent=Skeleton.GetParentIndex(Parent))
            Ref*=Skeleton.GetRefBonePose()[Parent];
        const FVector Pos=Ref.GetLocation();
        Text+=FString::Printf(TEXT("b %d %.6f %.6f %.6f\n"),I,Pos.X,Pos.Y,Pos.Z);
    }
    if(Geometry.Sections.Num()!=Render.RenderSections.Num())return false;
    for(int I=0;I<Geometry.Sections.Num();++I)
    {
        const auto& Group=Geometry.Sections[I];
        const auto& Draw=Render.RenderSections[I];
        if(Draw.BaseVertexIndex!=Group.BaseVertexIndex||Draw.NumVertices!=uint32(Group.SoftVertices.Num()))return false;
        Text+=FString::Printf(TEXT("s %d\n"),int(Group.MaterialIndex));
        for(int J=0;J<Group.SoftVertices.Num();++J)
        {
            const auto& Vertex=Group.SoftVertices[J];
            const auto Pos=Vertex.Position;
            Text+=FString::Printf(TEXT("v %.6f %.6f %.6f"),Pos.X,Pos.Y,Pos.Z);
            for(int K=0;K<int(UE_ARRAY_COUNT(Vertex.InfluenceWeights));++K)
                if(Vertex.InfluenceWeights[K])
                    Text+=FString::Printf(TEXT(" %d %d"),int(Group.BoneMap[Vertex.InfluenceBones[K]]),int(Vertex.InfluenceWeights[K]));
            Text+=TEXT("\n");
            if(Profile==2)continue;
            const uint32 Index=Draw.BaseVertexIndex+uint32(J);
            if(!Pos.Equals(Positions.VertexPosition(Index),.0001f))return false;
            const auto A=Basis.VertexTangentX(Index);
            const auto B=Basis.VertexTangentY(Index);
            const auto C=Basis.VertexTangentZ(Index);
            Text+=FString::Printf(TEXT("tbn %.6f %.6f %.6f %.6f %.6f %.6f %.6f %.6f %.6f\n"),
                A.X,A.Y,A.Z,B.X,B.Y,B.Z,C.X,C.Y,C.Z);
            Text+=FString::Printf(TEXT("gpu %d %d\n"),int(Index),int(Draw.BoneMap[Weights.GetBoneIndex(Index,0)]));
        }
        const int End=int(Group.BaseIndex+3*Group.NumTriangles);
        for(int J=int(Group.BaseIndex);J<End;J+=3)
            Text+=FString::Printf(TEXT("f %d %d %d\n"),int(Geometry.IndexBuffer[J]),
                int(Geometry.IndexBuffer[J+1]),int(Geometry.IndexBuffer[J+2]));
    }
    const FString ExportDir=FPaths::ProjectSavedDir()/TEXT("GloveRig");
    if(!IFileManager::Get().MakeDirectory(*ExportDir,true))return false;
    const FString Path=ExportDir/FString::Printf(TEXT("knife_%d.txt"),Profile);
    return FFileHelper::SaveStringToFile(Text,*Path,FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
}
}
#endif
