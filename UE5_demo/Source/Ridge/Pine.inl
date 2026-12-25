// One small set of residents, loaded only while visiting the northern valley.
struct FPineClerk
{
    TWeakObjectPtr<UProceduralMeshComponent> Body;
    TArray<uint8> Skin;
    TArray<FVector> Points,Normals;
    TArray<FVector2D> UV;
    TArray<FProcMeshTangent> Tangents;
    TArray<int32> Triangles;
    int32 Frame=-1;
    bool Attempted=false;
    bool Open(ARidgeIsland* Owner,const FString& Id,const FVector& P,float Yaw)
    {
        Attempted=true;
        TArray<uint8> File;
        if(!FFileHelper::LoadFileToArray(File,*(FPaths::ProjectContentDir()/TEXT("RidgeData/Lobby")/(Id+TEXT(".rig")))))return false;
        FMemoryReader Stream(File);
        int32 Magic,N,Count;
        Stream<<Magic<<N<<Count;
        if(Magic!=7201 || N<=0 || N>500000 || Count<=0 || Count>3000000 || Count%3)return false;
        auto Block=[&](TArray<uint8>& Dest)
        {
            int32 Size=0;Stream<<Size;
            if(Size<=0 || Size>Stream.TotalSize()-Stream.Tell())return false;
            Dest.SetNumUninitialized(Size);Stream.Serialize(Dest.GetData(),Size);
            return !Stream.IsError();
        };
        TArray<uint8> Data;
        Skin.SetNumUninitialized(N*68+Count*4);
        if(!Block(Data)||!FCompression::UncompressMemory(NAME_Zlib,Skin.GetData(),Skin.Num(),Data.GetData(),Data.Num()))return false;
        auto* Base=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/CSCS/Lobby/M_Operator"));
        if(!Base)return false;
        auto* Finish=UMaterialInstanceDynamic::Create(Base,Owner);
        for(const TCHAR* Param:{TEXT("Albedo"),TEXT("Detail"),TEXT("Surface")})
        {
            if(!Block(Data))return false;
            auto* Tex=FImageUtils::ImportBufferAsTexture2D(Data);
            if(!Tex)return false;
            if(FCString::Strcmp(Param,TEXT("Albedo"))!=0){Tex->SRGB=false;Tex->UpdateResource();}
            Finish->SetTextureParameterValue(Param,Tex);
        }
        Triangles.SetNumUninitialized(Count);
        FMemory::Memcpy(Triangles.GetData(),Skin.GetData()+N*68,Count*4);
        for(int I:Triangles)if(I<0||I>=N)return false;
        UV.SetNumUninitialized(N); Points.SetNumUninitialized(N);
        Normals.SetNumUninitialized(N);Tangents.SetNum(N);
        const float* Source=reinterpret_cast<const float*>(Skin.GetData());
        for(int I=0;I<N;++I)
        {
            UV[I]=FVector2D(Source[12*I+6],Source[12*I+7]);
            for(int K=0;K<4;++K)if(Skin[N*48+4*I+K]>=63)return false;
        }
        Body=Coast::Surface(Owner,false);
        Body->SetWorldLocationAndRotation(P,FRotator(0,Yaw,0));Body->SetMaterial(0,Finish);
        UE_LOG(LogTemp,Display,TEXT("PINE_STAFF %s verts=%d"),*Id,N);
        return true;
    }
    void Animate(const float* Loop,int32 Next)
    {
        if(Next==Frame)return;
        const bool Init=Frame<0;
        Frame=Next;
        const float* Bones=Loop+Frame*64*12;
        const int N=Points.Num();
        const float* Src=reinterpret_cast<const float*>(Skin.GetData());
        const uint8* Joint=Skin.GetData()+48*N;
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
            Points[I]=Transform(Src,1);
            Normals[I]=Transform(Src+3,0).GetSafeNormal();
            Tangents[I]=FProcMeshTangent(Transform(Src+8,0).GetSafeNormal(),Src[11]>0);
        }
        if(Init)Body->CreateMeshSection(0,Points,Triangles,Normals,UV,TArray<FColor>(),Tangents,false);
        else Body->UpdateMeshSection(0,Points,Normals,UV,TArray<FColor>(),Tangents);
    }
};

void ARidgeIsland::PineLife(APlayerController* PC)
{
    if(Tide)return;
    const FVector P=Walker->GetActorLocation()*.01;
    const bool InTown=P.X>448 && P.X<735 && P.Y>58 && P.Y<290 && P.Z<112;
    ServiceHint.Reset();
    if(!InTown)
    {
        if(Passer){Passer->SetVisibility(false);Passer->SetComponentTickEnabled(false);}
        for(auto& C:Clerks)if(C->Body.IsValid())C->Body->SetVisibility(false);
        return;
    }
    struct FShift { const TCHAR* Id; double X,Y,Z; float Yaw,From,Until; };
    static constexpr FShift Shifts[]={
        {TEXT("HarperLane"),514.2,121.62,51.18f,0,6,20},
        {TEXT("Ailsa"),531,121.62,51.18f,0,5,18},
        {TEXT("Amber"),555,151.02,51.07f,180,7,17},
        {TEXT("Ara"),565,151.02,51.07f,180,7,17},
        {TEXT("Anya"),547,121.62,51.18f,0,15,24}
    };
    if(!Clerks.Num())
    {
        TArray<uint8> Data;
        if(FFileHelper::LoadFileToArray(Data,*(FPaths::ProjectContentDir()/TEXT("RidgeData/Lobby/Idle.bin"))) && Data.Num()>=180*64*12*4)
        {
            Idle.SetNumUninitialized(180*64*12);FMemory::Memcpy(Idle.GetData(),Data.GetData(),Idle.Num()*4);
        }
        for(int J=0;J<int(UE_ARRAY_COUNT(Shifts));++J)Clerks.Add(MakeShared<FPineClerk>());
        auto* Model=LoadObject<USkeletalMesh>(nullptr,TEXT("/Game/CAST/AnRen/SK_AnRen.SK_AnRen"));
        if(auto* Clip=URidgeActions::BodyAction(Model,TEXT("Unarmed.Walk"),NAME_None))
        {
            Passer=NewObject<USkeletalMeshComponent>(this);
            Passer->SetupAttachment(RootComponent);Passer->SetCollisionEnabled(ECollisionEnabled::NoCollision);
            Passer->SetSkeletalMesh(Model);Passer->RegisterComponent();
            Passer->SetAnimationMode(EAnimationMode::AnimationSingleNode);Passer->PlayAnimation(Clip,true);
            UE_LOG(LogTemp,Display,TEXT("PINE_WALK %s"),*Clip->GetName());
        }
    }
    if(Passer)
    {
        float T=FMath::Fmod(Age+7.f,80.f);
        const bool Back=T>=40.f;
        float X=Back?566.f-1.4f*(T-40.f):510.f+1.4f*T;
        Passer->SetComponentTickEnabled(true);
        Passer->SetVisibility(Hour>6 && Hour<21 && Walker->Atmosphere.Precip<.85f);
        Passer->SetWorldLocationAndRotation(FVector(X*100,13115,5109),FRotator(0,Back?90:-90,0));
    }
    bool Loaded=false;
    for(int J=0;J<Clerks.Num() && Idle.Num();++J)
    {
        auto& C=*Clerks[J];const auto& S=Shifts[J];
        FVector Site(S.X,S.Y,S.Z);
        double Dist=FVector::Dist(P,Site);
        bool Show=Dist<43 && Hour>=S.From && Hour<S.Until;
        if(Show && !C.Attempted && !Loaded)
        {
            Loaded=true;
            if(!C.Open(this,S.Id,Site*100,S.Yaw))UE_LOG(LogTemp,Warning,TEXT("Staff load failed %s"),S.Id);
        }
        if(!C.Body.IsValid())continue;
        C.Body->SetVisibility(Show);
        if(Show)C.Animate(Idle.GetData(),(int(Age*15)*2+J*33)%180);
    }
    if(Tour)return;
    // Keep interaction on the customer side of each counter.
    const FVector Sites[]={{631.9,125.35,52},{603.8,152,52},{656,211,52}};
    const TCHAR* Prompts[]={TEXT("F   FIRST AID"),TEXT("F   FIELD SUPPLY"),TEXT("F   REST  6H")};
    for(int J=0;J<3;J++)
    {
        if(FVector::Dist(P,Sites[J])>2.45)continue;
        ServiceHint=Prompts[J];
        if(Age<Available[J]){ServiceHint=Age<Available[J]-26?TEXT("DONE"):TEXT("RESTOCKING");break;}
        if(!PC->WasInputKeyJustPressed(EKeys::F))break;
        if(J==0)Walker->Health=100;
        if(J==1)for(int Slot:{0,1,3,5})
            Walker->Reserve[Slot]=FMath::Max(Walker->Reserve[Slot],4*Walker->Capacity[Slot]);
        if(J==2)Hour=FMath::Fmod(Hour+6,24.f);
        Available[J]=Age+30;
        UE_LOG(LogTemp,Display,TEXT("PINE_SERVICE %d"),J);
        break;
    }
}
