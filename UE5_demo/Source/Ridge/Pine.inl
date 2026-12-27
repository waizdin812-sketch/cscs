// Geometry is immutable. Share it across people, never share their pose or transform.
struct FCitizenRig
{
    TArray<uint8> Skin;
    TArray<FVector2D> UV;
    TArray<int32> Triangles;
};
struct FPineClerk
{
    TWeakObjectPtr<UProceduralMeshComponent> Body;
    TSharedPtr<const FCitizenRig> Rig;
    TArray<FVector> Points,Normals;
    TArray<FProcMeshTangent> Tangents;
    double Grounding=0;
    int32 Level=-1;
    int32 Stride=64;
    int32 Frame=-1,Blend=0,Variant=-1,LastClip=-1;
    bool Open(ARidgeIsland* Owner,const FString& Identity,const FVector& P,float Yaw,int Detail=0)
    {
        FString Id=Identity;
        if(Id.Len()!=3||(Id[0]!='Q'&&Id[0]!='Z')||Id[1]<'0'||Id[1]>'4'||Id[2]<'0'||Id[2]>'9')return false;
        Stride=Id[0]=='Z'?128:64;
        if(Id[0]=='Q')
        {
            // Occupation and quest state stay on the resident. Only mesh and material are shared.
            Level=Detail;
            Variant=ResidentPose::Model((Id[1]-'0')*10+Id[2]-'0');
            Id=FString::Printf(TEXT("Resident%d_%d"),Variant,Detail);
        }
        Rig=Owner->ResidentRigs.FindRef(Id);
        auto* Finish=Owner->ResidentMaterials.FindRef(Id).Get();
        if(!Rig||!Finish)
        {
            TArray<uint8> File;
            if(!FFileHelper::LoadFileToArray(File,*(FPaths::ProjectContentDir()/TEXT("RidgeData/Citizens")/(Id+TEXT(".rig")))))return false;
            FMemoryReader Stream(File);
            int32 Magic=0,N=0,Count=0;
            Stream<<Magic<<N<<Count;
            if(Stream.IsError()||Magic!=7201||N<=0||N>500000||Count<=0||Count>3000000||Count%3)return false;
            auto Block=[&](TArray<uint8>& Dest)
            {
                int32 Size=0;Stream<<Size;
                if(Stream.IsError()||Size<=0||Size>Stream.TotalSize()-Stream.Tell())return false;
                Dest.SetNumUninitialized(Size);Stream.Serialize(Dest.GetData(),Size);
                return !Stream.IsError();
            };
            auto Asset=MakeShared<FCitizenRig>();
            TArray<uint8> Data;
            auto& Skin=Asset->Skin;
            Skin.SetNumUninitialized(N*68+Count*4);
            if(!Block(Data)||!FCompression::UncompressMemory(NAME_Zlib,Skin.GetData(),Skin.Num(),Data.GetData(),Data.Num()))return false;
            Asset->Triangles.SetNumUninitialized(Count);
            FMemory::Memcpy(Asset->Triangles.GetData(),Skin.GetData()+N*68,Count*4);
            for(int I:Asset->Triangles)if(I<0||I>=N)return false;
            Skin.SetNum(N*68,EAllowShrinking::Yes);
            Asset->UV.SetNumUninitialized(N);
            const float* Source=reinterpret_cast<const float*>(Skin.GetData());
            for(int I=0;I<N;++I)
            {
                Asset->UV[I]=FVector2D(Source[12*I+6],Source[12*I+7]);
                for(int K=0;K<4;++K)if(Skin[N*48+4*I+K]>=Stride)return false;
            }
            if(!Finish)
            {
                auto* Base=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/CSCS/Lobby/M_Operator"));
                if(!Base)return false;
                Finish=UMaterialInstanceDynamic::Create(Base,Owner);
                for(const TCHAR* Param:{TEXT("Albedo"),TEXT("Detail"),TEXT("Surface")})
                {
                    if(!Block(Data))return false;
                    auto* Tex=FImageUtils::ImportBufferAsTexture2D(Data);
                    if(!Tex)return false;
                    if(FCString::Strcmp(Param,TEXT("Albedo"))!=0){Tex->SRGB=false;Tex->UpdateResource();}
                    Finish->SetTextureParameterValue(Param,Tex);
                }
                Owner->ResidentMaterials.Add(Id,Finish);
            }
            Rig=Asset;
            Owner->ResidentRigs.Add(Id,Asset);
            UE_LOG(LogTemp,Display,TEXT("PINE_STAFF %s verts=%d"),*Id,N);
        }
        const int32 Vertices=Rig->UV.Num();
        Points.SetNumUninitialized(Vertices);
        Normals.SetNumUninitialized(Vertices);
        Tangents.SetNum(Vertices);
        Body=Coast::Surface(Owner,false);Body->SetLightingChannels(true,false,true);
        // The source skeleton faces +Y with anatomical left on -X.
        // UE faces +Y with left on +X. Reflect once for the resident geometry only.
        if(Variant>=0)Body->SetWorldScale3D(FVector(-1,1,1));
        Body->SetWorldLocationAndRotation(P,FRotator(0,Yaw,0));Body->SetMaterial(0,Finish);
        return true;
    }

    void Animate(const float* Loop,int32 Next)
    {
        if(Next==Frame&&Blend<=0)return;
        const bool Init=Frame<0;
        const float* Palette=Variant<0?Loop+Next*Stride*12:
            Loop+Next*ResidentPose::Width+Variant*ResidentPose::Palette;
        // Slot 63 carries the clip id. Loop wrap and skipped LOD frames are not transitions.
        int Clip=Variant<0?-1:int(Palette[63*12+3]);
        if(!Init&&(Variant<0?FMath::Abs(Frame-Next)>8:LastClip!=Clip))Blend=3;
        LastClip=Clip;
        const double Alpha=Blend>0?1./(1+Blend--):1.;
        Frame=Next;
        const float* Bones=Palette;
        const int N=Points.Num();
        const float* Src=reinterpret_cast<const float*>(Rig->Skin.GetData());
        const uint8* Joint=Rig->Skin.GetData()+48*N;
        const float* Weight=reinterpret_cast<const float*>(Joint+4*N);
        for(int I=0;I<N;++I,Src+=12,Joint+=4,Weight+=4)
        {
            float M[12]={};
            for(int K=0;K<4;++K)
            {
                if(Weight[K]<=0)continue;
                const float* B=Bones+12*Joint[K];
                for(int J=0;J<12;++J)M[J]+=Weight[K]*B[J];
            }
            auto Transform=[&](const float* V,float W)
            {
                auto Row=[&](int J){return M[J]*V[0]+M[J+1]*V[1]+M[J+2]*V[2]+M[J+3]*W;};
                return FVector(Row(0),Row(4),Row(8));
            };
            const FVector Vtx=Transform(Src,1);
            Points[I]=Init?Vtx:FMath::Lerp(Points[I],Vtx,Alpha);
            Normals[I]=Transform(Src+3,0).GetSafeNormal();
            Tangents[I]=FProcMeshTangent(Transform(Src+8,0).GetSafeNormal(),Src[11]>0);
        }
        if(Init)Body->CreateMeshSection(0,Points,Rig->Triangles,Normals,Rig->UV,TArray<FColor>(),Tangents,false);
        else Body->UpdateMeshSection(0,Points,Normals,Rig->UV,TArray<FColor>(),Tangents);
    }
};

void ARidgeIsland::PineLife(APlayerController* PC)
{
    const FVector Shift(Tide?-896:0,0,0);
    const FVector P=Walker->GetActorLocation()*.01-Shift;
    const bool InTown=P.X>448 && P.X<735 && P.Y>58 && P.Y<290 && P.Z<112;
    ServiceHint.Reset();
    struct FShift { const TCHAR* Id; double X,Y,Z; float Yaw,From,Until; };
    static constexpr FShift Shifts[]={
        {TEXT("Q40"),514.2,121.62,51.18f,90,6,20},
        {TEXT("Q41"),531,121.62,51.18f,90,5,18},
        {TEXT("Q42"),555,151.02,51.07f,-90,7,17},
        {TEXT("Q43"),565,151.02,51.07f,-90,7,17},
        {TEXT("Q44"),547,121.62,51.18f,90,15,24},
        {TEXT("Q45"),510,131.15,51.09f,0,6,21}
    };
    if(!InTown&&!Clerks.Num())return;
    if(!Clerks.Num())
    {
        int Starts[2],Lengths[2];
        if(!ResidentPose::Load(Idle,Starts,Lengths,true))return;
        PineWalkStart=Starts[1];
        PineWalkLength=Lengths[1];
        Clerks.SetNum(UE_ARRAY_COUNT(Shifts));
    }
    bool Loaded=false;
    for(int J=0;J<Clerks.Num();++J)
    {
        const auto& S=Shifts[J];
        bool Walking=J==5;
        float T=FMath::Fmod(Age+7.f,80.f);
        FVector Site(Walking?(T>=40?566.-1.4*(T-40):510.+1.4*T):S.X,S.Y,S.Z);
        double Dist=FVector::Dist(P,Site);
        auto& Life=Walker->Lan;
        if(Clerks[J]&&Life.World.Injuries.FindRef(10000+J)>=100&&Life.Moves.Num()&&
           Life.World.Time-Life.World.FatalAt.FindRef(10000+J)<Life.BodyDuration(10000+J))
        {
            const FVector At=Life.CabinFeet[J];
            StreetPose(Clerks[J],S.Id,At,Walking&&T>=40?180:S.Yaw,Life.Moves.GetData(),
                       Life.FallFrame(*Walker.Get(),10000+J,40+J,At),true);
            continue;
        }
        Walker->Lan.CabinFeet[J]=FVector::ZeroVector;
        bool Show=Walker->Lan.World.Injuries.FindRef(10000+J)<100&&InTown&&Dist<43&&Hour>=S.From&&Hour<S.Until&&(!Walking||Walker->Atmosphere.Precip<.85f);
        if(!Show)
        {
            if(Clerks[J])StreetPose(Clerks[J],S.Id,Site,0,nullptr,0,false);
            continue;
        }
        if(!Clerks[J])
        {
            if(Loaded)continue;
            Loaded=true;
        }
        int Frame=Walking?PineWalkStart+int(Age*36)%PineWalkLength:(int(Age*30)+J*13)%PineWalkStart;
        Walker->Lan.CabinFeet[J]=(Site+Shift)*100;
        if(Walking&&Walker->Lan.Moves.Num())Frame=Walker->Lan.StrideFrame(*Walker.Get(),10000+J,40+J,(Site+Shift)*100,1,Frame);
        StreetPose(Clerks[J],S.Id,(Site+Shift)*100,Walking&&T>=40?180:S.Yaw,Idle.GetData(),Frame,true);
    }
    if(!InTown)return;

    if(Tour)return;
    // Keep interaction on the customer side of each counter.
    const FVector Sites[]={{631.9,125.35,52},{603.8,152,52},{656,211,52}};
    const TCHAR* Prompts[]={TEXT("FIRST AID"),TEXT("FIELD SUPPLY"),TEXT("REST  6H")};
    for(int J=0;J<3;J++)
    {
        if(Walker->Lan.Panel||FVector::Dist(P,Sites[J])>2.45)continue;
        ServiceHint=Prompts[J];
        if(Age<Available[J]){ServiceHint=Age<Available[J]-26?TEXT("DONE"):TEXT("RESTOCKING");break;}
        if(!PC->WasInputKeyJustPressed(EKeys::F))break;
        if(J==0)Walker->Health=100;
        if(J==1)for(int Slot:{0,1,3,5})
            Walker->Reserve[Slot]=FMath::Max(Walker->Reserve[Slot],4*Walker->Capacity[Slot]);
        if(J==2)
        {
            if(Tide)Walker->Lan.World.Advance(6*3600);
            Hour=FMath::Fmod(Hour+6,24.f);
        }
        Available[J]=Age+30;
        UE_LOG(LogTemp,Display,TEXT("PINE_SERVICE %d"),J);
        break;
    }
}

// Citizens have their own skinned geometry, material maps and animation bank.
// City clips are addressed by absolute frame in a shared matrix buffer.
void ARidgeIsland::StreetPose(TSharedPtr<FPineClerk>& Actor,const FString& Skin,const FVector& Ground,
                              float Heading,const float* Data,int Frame,bool Refresh)
{
    if(!Data)
    {
        if(Actor && Actor->Body.IsValid())Actor->Body->DestroyComponent();
        Actor.Reset();
        return;
    }
    const double Distance=Walker.IsValid()?FVector::DistSquared(Walker->GetActorLocation(),Ground):0;
    int Level=Distance>1350.*1350.?1:0;
    if(Actor&&Actor->Level>=0)
    {
        if(Distance>1050.*1050.&&Distance<1580.*1580.)Level=Actor->Level;
        if(Actor->Level!=Level&&!Skin.IsEmpty())
        {
            if(Actor->Body.IsValid())Actor->Body->DestroyComponent();
            Actor.Reset();
        }
    }
    if(!Actor)
    {
        Actor=MakeShared<FPineClerk>();
        if(!Actor->Open(this,Skin,Ground,Heading,Level))
        {
            UE_LOG(LogTemp,Warning,TEXT("CITY_SKIN_ERROR %s"),*Skin);
            Actor.Reset();
            return;
        }
        Refresh=true;
    }
    if(!Actor->Body.IsValid())return;
    if(!StreetBounce.IsValid()&&Walker.IsValid())
    {
        // One shared diffused fill for nearby faces. Avoid relighting buildings or props.
        auto* Fill=NewObject<UPointLightComponent>(this);
        Fill->SetMobility(EComponentMobility::Movable);
        Fill->SetupAttachment(Walker->GetRootComponent());
        Fill->SetRelativeLocation(FVector(-140,105,177));
        Fill->SetLightingChannels(false,false,true);
        Fill->SetCastShadows(false);
        Fill->SetIntensityUnits(ELightUnits::Candelas);
        Fill->SetIntensity(46.f);
        Fill->SetSourceRadius(54);
        Fill->SetAttenuationRadius(1540);
        Fill->SetLightColor(FLinearColor(1,.88,.78));
        Fill->RegisterComponent();
        StreetBounce=Fill;
    }
    if(Refresh)Actor->Animate(Data,Frame);
    double Sole=0;
    if(Refresh)
    {
        Sole=1000;
        for(const auto& Vertex:Actor->Points)Sole=FMath::Min(Sole,Vertex.Z);
        // Preserve the baked flight phase. The other clips use the current LOD's actual sole.
        Actor->Grounding=Actor->LastClip==ResidentPose::Run&&Actor->Blend==0?0:Sole;
    }
    Actor->Body->SetWorldLocationAndRotation(Ground-FVector(0,0,Actor->Grounding),FRotator(0,Heading-90,0));
}
