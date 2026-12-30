// LOD0 of the two CSCS knife assets. Keep the original positions, UVs,
// skeleton and skin selection. Overrides belong to this component only.
namespace RidgeGloves
{
// All hand-only views resolve the same asset and slot selection. The
// ungloved mesh is reserved for characters explicitly using that style.
struct FSource
{
    ARidgePawn::EHandStyle Style;
    USkeletalMesh* Original;
    USkeletalMesh* Skin;
    UMaterialInterface* Mask;
    explicit FSource(ARidgePawn::EHandStyle Selected)
        :Style(Selected),Original(URidgeActions::WeaponMesh(TEXT("knife"),Selected!=ARidgePawn::Male,false)),
        Skin(Selected==ARidgePawn::Bare?LoadObject<USkeletalMesh>(nullptr,TEXT("/Game/CSCS/BareHands/SK_Bare_knife")):Original),
        Mask(Selected==ARidgePawn::Bare?nullptr:LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/CSCS/BareHands/M_GloveOff"))){}
    bool Valid()const
    {
        return Original&&Skin&&(Style==ARidgePawn::Bare||Mask)&&Skin->GetSkeleton()==Original->GetSkeleton();
    }
    void Apply(USkinnedMeshComponent& Arms)const
    {
        if(Arms.GetSkinnedAsset())
        {
            Arms.ClearSkinWeightOverride(0);
            Arms.ClearVertexColorOverride(0);
        }
        Arms.EmptyOverrideMaterials();
        Arms.SetSkinnedAssetAndUpdate(Skin,true);
        if(Mask)
        {
            ARidgePawn::ApplyHandFinish(Arms,*Skin,Style);
            Arms.SetMaterial(0,Mask);
        }
        ARidgePawn::FitHandSurface(Arms,Style);
    }
};

static bool Soften(USkinnedMeshComponent& Arms,bool UseMale)
{
    const auto* Data=Arms.GetSkeletalMeshRenderData();
    if(!Data||!Data->LODRenderData.IsValidIndex(0))return false;
    const auto& LOD=Data->LODRenderData[0];
    const int32 Count=UseMale?2721:3080;
    const int32 Start=UseMale?764:344;
    if(LOD.GetNumVertices()!=uint32(Count)||LOD.RenderSections.Num()!=2||
        LOD.RenderSections[0].NumVertices!=uint32(Start)||LOD.RenderSections[1].BaseVertexIndex!=uint32(Start)||
        LOD.RenderSections[1].NumVertices!=uint32(Count-Start))return false;
    const FString Profile=FPaths::ProjectContentDir()/TEXT("RidgeData/Lanwan/Gloves")/
        (UseMale?TEXT("knife_0.weights"):TEXT("knife_1.weights"));
    TArray<uint8> Bytes;
    if(!FFileHelper::LoadFileToArray(Bytes,*Profile)||Bytes.Num()!=8+12*Count||
        FMemory::Memcmp(Bytes.GetData(),"GVA1",4)!=0||
        (Bytes[4]+256*Bytes[5])!=Count||(Bytes[6]+256*Bytes[7])!=Start)return false;
    TArray<FSkelMeshSkinWeightInfo> Influence;
    TArray<FColor> Colors;
    Influence.SetNum(Count);
    Colors.Reserve(Count);
    for(int32 I=0;I<Count;++I)
    {
        const auto& Section=LOD.RenderSections[I<Start?0:1];
        const uint8* V=Bytes.GetData()+8+12*I;
        int32 Total=0;
        for(int32 J=0;J<4;++J)
        {
            if(!V[4+J])continue;
            if(!Section.BoneMap.Contains(uint16(V[J])))return false;
            Influence[I].Bones[J]=int32(V[J]);
            Influence[I].Weights[J]=V[4+J];
            Total+=V[4+J];
        }
        if(Total!=255)return false;
        // Contact-independent tangent normal in RGB, cuff mask in alpha.
        Colors.Emplace(V[8],V[9],V[10],V[11]);
    }
    Arms.SetSkinWeightOverride(0,Influence);
    Arms.SetVertexColorOverride(0,Colors);
    return true;
}
}

void ARidgePawn::FitHandSurface(USkinnedMeshComponent& Arms,EHandStyle Style)
{
    if(FParse::Param(FCommandLine::Get(),TEXT("OriginalGloves")))return;
    const TCHAR* FinishName=Style==Male?TEXT("M_Grip_Male"):Style==Ember?TEXT("M_Grip_Ember"):
        Style==Bare?TEXT("M_Grip_Bare"):TEXT("M_Grip_Grey");
    const FString AssetPath=FString(TEXT("/Game/Cape/Lanwan/GloveActions/"))+FinishName;
    auto* Finish=LoadObject<UMaterialInterface>(nullptr,*AssetPath);
    if(!Finish||(Style!=Bare&&(!Arms.GetSkinnedAsset()||
        Arms.GetSkinnedAsset()->GetName()!=(Style==Male?TEXT("SK_knife_0"):TEXT("SK_knife_1"))||
        !RidgeGloves::Soften(Arms,Style==Male))))
    {
        UE_LOG(LogTemp,Warning,TEXT("Glove profile unavailable for %s, keeping original surface"),FinishName);
        return;
    }
    Arms.SetMaterial(Style==Bare?0:1,Finish);
}

