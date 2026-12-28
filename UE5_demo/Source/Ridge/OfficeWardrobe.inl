// Reuse each citizen's own face, hand weights, lash and hair sections.
// Clothes and shoes have their own pattern, UVs, topology and bone weights.
struct FOfficeWardrobe
{
    struct FSet : FCitizenSection
    {
        TArray<uint8> Skin;
        TArray<FColor> Color;
        // Prepared once per rig, cut and LOD. A dyed shirt has no extra
        // section, dynamic material or per-tick colour calculations.
        TArray<FColor> Dye[8];
        const TArray<FColor>& Fabric(int Index)const
        {
            return Index>=0&&Index<8&&!Dye[Index].IsEmpty()?Dye[Index]:Color;
        }
    };
    bool ReadThread(int Model,int Detail,const TArray<uint8>& SuitFile)
    {
        const FString Name=FString::Printf(TEXT("Thread%d_%d.bin"),Model,Detail);
        TArray<uint8> File;
        if(!FFileHelper::LoadFileToArray(File,*(FPaths::ProjectContentDir()/TEXT("RidgeData/Citizens")/Name)))return false;
        int32 Tag=0;
        uint32 Pattern=0;
        FMemoryReader In(File);
        In<<Tag<<Pattern;
        if(In.IsError()||Tag!=13811||Pattern!=FCrc::MemCrc32(SuitFile.GetData(),SuitFile.Num()))return false;
        const uint8* Masks[3]{};
        for(int K=0;K<3;++K)
        {
            int N=0;In<<N;
            if(In.IsError()||N!=Clothes[K].Color.Num()||In.TotalSize()-In.Tell()<N)return false;
            Masks[K]=File.GetData()+In.Tell();In.Seek(In.Tell()+N);
        }
        if(!In.AtEnd())return false;
        const FColor Colours[]={
            FColor(107,36,28),FColor(24,80,71),FColor(32,62,109),FColor(145,98,45),
            FColor(91,61,109),FColor(33,38,48),FColor(138,154,174),FColor(184,161,122)};
        for(int K=0;K<3;++K)
        {
            auto& Suit=Clothes[K];
            for(int D=0;D<8;++D)
            {
                auto& Tone=Suit.Dye[D];
                Tone=Suit.Color;
                for(int J=0;J<Tone.Num();++J)
                {
                    if(!Masks[K][J])continue;
                    const int Gain=int(Masks[K][J])*(K==0?72:K==1?133:95);
                    auto Shade=[Gain](int Channel){return FMath::Min(255,(Channel*Gain+6400)/12800);};
                    Tone[J]=FColor(Shade(Colours[D].R),Shade(Colours[D].G),Shade(Colours[D].B));
                }
            }
        }
        return true;
    }
    FCitizenSection HeadAndHands;
    FSet Clothes[3];
    TArray<float> Eyelids;

    bool Load(const FCitizenRig& Resident,int Model,int Detail,bool AtRest=false,bool Classic=false)
    {
        TArray<uint8> File;
        // Thread masks are indexed by the citizen mesh, including its LOD.
        const FString Bare=!AtRest?FPaths::ProjectContentDir()/TEXT("RidgeData/Citizens")/
            (Model==1?FString::Printf(TEXT("Indoor1_%d.bin"),Detail):
                      FString::Printf(TEXT("Wardrobe%d_%d.bin"),Model,Detail)):FString();
        const FString Path=!Bare.IsEmpty()&&FPaths::FileExists(Bare)?Bare:AtRest?FPaths::ProjectContentDir()/TEXT("RidgeData/Citizens")/
            FString::Printf(TEXT("Home%d_%d.bin"),Model,Detail):
            FPaths::ProjectContentDir()/(Classic?TEXT("RidgeData/Citizens"):TEXT("RidgeData/Union"))/
            FString::Printf(TEXT("Wardrobe%d_%d.bin"),Model,Detail);
        if(!FFileHelper::LoadFileToArray(File,*Path)||File.Num()<24)return false;
        FMemoryReader In(File);
        int32 Magic,N,Variant,Lod;
        In<<Magic<<N<<Variant<<Lod;
        if(In.IsError()||Magic!=(AtRest?13802:13244)||N!=Resident.Skin.Num()/68||Variant!=Model||Lod!=Detail||
           N<1||In.TotalSize()-In.Tell()<N)return false;
        TArray<uint8> Keep;
        Keep.SetNumUninitialized(N);
        In.Serialize(Keep.GetData(),N);
        if(AtRest)
        {
            if(In.TotalSize()-In.Tell()<12*N)return false;
            Eyelids.SetNumUninitialized(N*3);
            In.Serialize(Eyelids.GetData(),N*12);
            for(float F:Eyelids)if(!FMath::IsFinite(F)||FMath::Abs(F)>4)return false;
        }
        TArray<int32> Local;
        Local.Init(INDEX_NONE,N);
        for(int K=0;K<Resident.Triangles.Num();K+=3)
        {
            int32 Source[3];
            bool Included=true;
            for(int J=0;J<3;++J)
            {
                const int32 V=Resident.Triangles[K+J];
                Source[J]=Resident.Source.Num()?Resident.Source[V]:V;
                if(!Keep.IsValidIndex(Source[J])||!Keep[Source[J]])Included=false;
            }
            if(!Included)continue;
            for(int J=0;J<3;++J)
            {
                const int32 V=Source[J];
                if(Local[V]==INDEX_NONE)
                {
                    Local[V]=HeadAndHands.Source.Add(V);
                    HeadAndHands.UV.Add(Resident.UV[Resident.Triangles[K+J]]);
                }
                HeadAndHands.Triangles.Add(Local[V]);
            }
        }
        if(HeadAndHands.Triangles.Num()<300)return false;
        for(int Index=0;Index<(AtRest?1:3);++Index)
        {
            auto& Suit=Clothes[Index];
            int32 Verts=0,Faces=0;In<<Verts<<Faces;
            if(In.IsError()||Verts<=0||Verts>65000||Faces<=0||Faces%3||Faces>300000||
                72*Verts+4*Faces>In.TotalSize()-In.Tell())return false;
            Suit.Skin.SetNumUninitialized(68*Verts);
            Suit.Color.SetNumUninitialized(Verts);
            Suit.Triangles.SetNumUninitialized(Faces);
            In.Serialize(Suit.Skin.GetData(),Suit.Skin.Num());
            In.Serialize(Suit.Color.GetData(),Verts*sizeof(FColor));
            In.Serialize(Suit.Triangles.GetData(),Faces*4);
            for(int32 I:Suit.Triangles)if(I<0||I>=Verts)return false;
            const float* P=reinterpret_cast<const float*>(Suit.Skin.GetData());
            for(int32 I=0;I<Verts;++I)
            {
                Suit.UV.Emplace(P[12*I+6],P[12*I+7]);
                for(int J=0;J<4;++J)if(Suit.Skin[48*Verts+4*I+J]>=ResidentPose::Bones)return false;
            }
        }
        if(In.IsError()||!In.AtEnd())return false;
        if(!AtRest&&!ReadThread(Model,Detail,File))
            UE_LOG(LogTemp,Warning,TEXT("RESIDENTS using original fabric for rig %d LOD %d"),Model,Detail);
        return true;
    }
};
