// The Home files also contain the eyelid deltas for the original three faces.
// Skip the clothing mask and never replace any part of the resident mesh.
static void ReadResidentEyelids(FCitizenRig& Resident,int Model,int Detail)
{
    const FString Filename=FPaths::ProjectContentDir()/TEXT("RidgeData/Citizens")/
        FString::Printf(TEXT("Home%d_%d.bin"),Model,Detail);
    TArray<uint8> File;
    if(!FFileHelper::LoadFileToArray(File,*Filename)||File.Num()<16)return;
    FMemoryReader In(File);
    int32 Magic=0,N=0,Variant=0,Lod=0;
    In<<Magic<<N<<Variant<<Lod;
    if(In.IsError()||Magic!=13802||N!=Resident.Skin.Num()/68||Variant!=Model||Lod!=Detail||
        N<1||In.TotalSize()-In.Tell()<13*N)return;
    In.Seek(In.Tell()+N);
    Resident.Eyelids.SetNumUninitialized(N*3);
    In.Serialize(Resident.Eyelids.GetData(),N*12);
    for(float Delta:Resident.Eyelids)
        if(!FMath::IsFinite(Delta)||FMath::Abs(Delta)>4){Resident.Eyelids.Reset();return;}
}
