// Geometry is immutable. Share it across people, never share their pose or transform.
struct FCitizenSection
{
    TArray<FVector2D> UV;
    TArray<int32> Triangles;
    // Empty for meshes with no section split. Otherwise points into the original skin.
    TArray<int32> Source;
};
struct FCitizenRig : FCitizenSection
{
    TArray<uint8> Skin;
    FCitizenSection Lashes,Hair;

    bool SplitHair(int Variant,int Level)
    {
        // Invert the atlas layout from the resident rig bake, including its four-pixel gutter.
        constexpr int Grids[]={3,4,3},Tiles[]={7,5,3};
        const int Grid=Grids[Variant],Tile=Tiles[Variant];
        const double Size=Level?512.:1024.;
        const FVector2D Cell(Tile%Grid,Tile/Grid);
        FCitizenSection Opaque,Cards;
        TArray<int32> Local;
        Local.Init(INDEX_NONE,UV.Num());
        for(int Face=0;Face<Triangles.Num();Face+=3)
        {
            FCitizenSection* Part=nullptr;
            for(int Corner=0;Corner<3;++Corner)
            {
                const int V=Triangles[Face+Corner];
                const FVector2D InTile=UV[V]*Grid-Cell;
                const bool IsHair=InTile.X>=0&&InTile.X<1&&InTile.Y>=0&&InTile.Y<1;
                FCitizenSection* Current=IsHair?&Cards:&Opaque;
                if(Part&&Part!=Current)return false;
                Part=Current;
                if(Local[V]==INDEX_NONE)
                {
                    Local[V]=Part->Source.Add(V);
                    Part->UV.Add(IsHair?(InTile*Size-FVector2D(4,4))/(Size-8.):UV[V]);
                }
                Part->Triangles.Add(Local[V]);
            }
        }
        if(!Opaque.Triangles.Num()||!Cards.Triangles.Num())return false;
        static_cast<FCitizenSection&>(*this)=MoveTemp(Opaque);
        Hair=MoveTemp(Cards);
        return true;
    }

    UMaterialInstanceDynamic* SplitLashes(ARidgeIsland* Owner,const FString& Id)
    {
        TArray<uint8> Bytes;
        if(!FFileHelper::LoadFileToArray(Bytes,*(FPaths::ProjectContentDir()/TEXT("RidgeData/Citizens")/(Id+TEXT(".lash"))))||Bytes.Num()<20)return nullptr;
        FMemoryReader In(Bytes);
        int32 Magic,N,Count,Faces,Verts;
        In<<Magic<<N<<Count<<Faces<<Verts;
        if(Magic!=13401||N!=UV.Num()||Count!=Triangles.Num()||Faces<1||Faces>500||Verts<3||
           Verts>Faces*3||Bytes.Num()<=20+Faces*4+Verts*12)return nullptr;
        TArray<int32> Remove,Indices,Vertices;
        TArray<FVector2D> Coords;
        for(int K=0;K<Faces;++K)
        {
            int32 Face;In<<Face;
            if(Face<0||Face>=Count/3||(K&&Face<=Remove.Last()))return nullptr;
            Remove.Add(Face);
        }
        for(int K=0;K<Verts;++K)
        {
            int32 V;In<<V;
            if(V<0||V>=N)return nullptr;
            Vertices.Add(V);
        }
        for(int K=0;K<Verts;++K)
        {
            float U,V;In<<U<<V;
            Coords.Emplace(U,V);
        }
        for(int32 Face:Remove)for(int K=0;K<3;++K)
        {
            int32 Local=Vertices.IndexOfByKey(Triangles[3*Face+K]);
            if(Local==INDEX_NONE)return nullptr;
            Indices.Add(Local);
        }
        auto* Base=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/CSCS/Lobby/M_ResidentLash"));
        if(!Base)return nullptr;
        Bytes.RemoveAt(0,int32(In.Tell()),EAllowShrinking::No);
        auto* Texture=FImageUtils::ImportBufferAsTexture2D(Bytes);
        if(!Texture)return nullptr;
        auto* Mat=UMaterialInstanceDynamic::Create(Base,Owner);
        Mat->SetTextureParameterValue(TEXT("Lashes"),Texture);
        for(int K=Remove.Num()-1;K>=0;--K)Triangles.RemoveAtSwap(Remove[K]*3,3,EAllowShrinking::No);
        Lashes.Triangles=MoveTemp(Indices);Lashes.Source=MoveTemp(Vertices);Lashes.UV=MoveTemp(Coords);
        UE_LOG(LogTemp,Display,TEXT("LASH_SECTION %s triangles=%d"),*Id,Faces);
        return Mat;
    }
};
struct FPineClerk
{
    TWeakObjectPtr<UProceduralMeshComponent> Body;
    TWeakObjectPtr<USkeletalMeshComponent> Sidearm;
    bool Officer=false;
    float Elevation=0;
    FVector Grip=FVector::ZeroVector;
    void Close()
    {
        if(Sidearm.IsValid())Sidearm->DestroyComponent();
        if(Body.IsValid())Body->DestroyComponent();
    }
    void Equip(ARidgeIsland* Owner)
    {
        // Match the lobby USP's idle pose, handedness and hidden first-person gloves.
        auto* Mesh=URidgeActions::WeaponMesh(TEXT("usp"),true,true);
        auto* Idle=URidgeActions::WeaponAction(TEXT("usp"),true,true,TEXT("idle"));
        if(!Mesh||!Idle)return;
        auto* Gun=NewObject<USkeletalMeshComponent>(Owner);
        Gun->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Gun->SetSkeletalMesh(Mesh);
        Gun->SetAnimationMode(EAnimationMode::AnimationSingleNode);
        Gun->RegisterComponent();
        Gun->SetAnimation(Idle);Gun->SetPosition(0,false);
        Gun->HideBoneByName(TEXT("Bone56"),EPhysBodyOp::PBO_None);
        auto* Mask=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/CSCS/BareHands/M_GloveOff"));
        for(int I=0;I<Mesh->GetMaterials().Num();++I)
        {
            auto* M=Mesh->GetMaterials()[I].MaterialInterface.Get();
            if(M&&(M->GetFName()==TEXT("M_70c6f22ebaf4b92530")||M->GetFName()==TEXT("M_7041b57b270910baa3")||
                   M->GetFName()==TEXT("M_377dbfaeaf9266ce7f")||M->GetFName()==TEXT("M_3c6e17794383aed688")))
                Gun->SetMaterial(I,Mask);
        }
        Gun->SetWorldScale3D(FVector(-1,1,1));Sidearm=Gun;
    }
    // Sentry bind pose, centimetres in +Y forward space. Solve both arms to a shared grip.
    void Aim(float* Matrices)
    {
        auto Read=[&](int J,FVector V){
            const float* M=Matrices+12*J;
            auto Row=[&](int K){return M[K]*V.X+M[K+1]*V.Y+M[K+2]*V.Z+M[K+3];};
            return FVector(Row(0),Row(4),Row(8));
        };
        auto Put=[&](int J,FVector Pivot,FVector Target,FQuat R){
            float* M=Matrices+12*J;
            const FVector X=R.GetAxisX(),Y=R.GetAxisY(),Z=R.GetAxisZ(),T=Target-R.RotateVector(Pivot);
            for(int K=0;K<3;++K){M[4*K]=X[K];M[4*K+1]=Y[K];M[4*K+2]=Z[K];M[4*K+3]=T[K];}
        };
        const FVector Axis(1,0,0);
        const FQuat Pitch(Axis,FMath::DegreesToRadians(Elevation));
        const FVector Center=Read(16,FVector(0,0,146));
        Grip=Center+Pitch.RotateVector(FVector(1,55,-2));
        for(int Side:{1,-1})
        {
            const int Arm=Side>0?12:6,First=Side>0?37:22;
            const FVector Shoulder=Read(Side>0?19:18,FVector(21*Side,0,146));
            const FVector Wrist=Grip+Pitch.RotateVector(FVector(4*Side,Side>0?-8:-6,Side>0?0:-3));
            const FVector Line=Wrist-Shoulder,Dir=Line.GetSafeNormal();
            const double D=FMath::Clamp(Line.Size(),4.,60.95);
            const double Along=(D*D+32*32-29*29)/(2*D);
            const FVector Pole=FVector::VectorPlaneProject(FVector(.48*Side,0,-1),Dir).GetSafeNormal();
            const FVector Elbow=Shoulder+Dir*Along+Pole*FMath::Sqrt(FMath::Max(0.,32*32-Along*Along));
            Put(Arm,FVector(21*Side,0,146),Shoulder,FQuat::FindBetweenNormals(-FVector::UpVector,(Elbow-Shoulder).GetSafeNormal()));
            Put(Arm+1,FVector(21*Side,0,114),Elbow,FQuat::FindBetweenNormals(-FVector::UpVector,(Wrist-Elbow).GetSafeNormal()));
            const FQuat Palm=Pitch*FQuat(Axis,PI*.5);
            const FVector Bind(21*Side,0,85);
            Put(Arm+2,Bind,Wrist,Palm);
            const FVector Knuckle[]={FVector(18.95,2.33,82.53),FVector(20.67,2.9,75.86),FVector(21.08,.38,75.4),
                                      FVector(21.59,-1.77,76.18),FVector(21.06,-3.68,76.85)};
            for(int F=0;F<5;++F)
            {
                FVector Pivot=Knuckle[F];Pivot.X*=Side;
                const double Curl=F==0?12.:F==1&&Side>0?15.:50.;
                const FQuat Bent=Palm*FQuat(FVector::RightVector,FMath::DegreesToRadians(Curl*Side));
                Put(First+F*3,Pivot,Wrist+Palm.RotateVector(Pivot-Bind),Bent);
                for(int K=1;K<3;++K)
                {
                    Pivot.Z-=K==1?3.2:2.5;
                    Put(First+F*3+K,Pivot,Read(First+F*3+K-1,Pivot),
                        Bent*FQuat(FVector::RightVector,FMath::DegreesToRadians(Curl*Side*K)));
                }
            }
        }
    }
    TSharedPtr<const FCitizenRig> Rig;
    struct FSectionPose
    {
        TArray<FVector> Points,Normals;
        TArray<FProcMeshTangent> Tangents;
    };
    FSectionPose Sections[3];
    double Grounding=0;
    int32 Level=-1;
    int32 Stride=64;
    int32 Frame=-1,Blend=0,Variant=-1,LastClip=-1;
    bool Open(ARidgeIsland* Owner,const FString& Identity,const FVector& P,float Yaw,int Detail=0)
    {
        FString Id=Identity;
        Officer=Id==TEXT("Q17")||Id==TEXT("Q18")||Id==TEXT("Q19");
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
            if(Variant>=0&&Variant<3)
            {
                if(auto* Lashes=Asset->SplitLashes(Owner,Id))Owner->ResidentMaterials.Add(Id+TEXT("_Lashes"),Lashes);
                else UE_LOG(LogTemp,Warning,TEXT("Missing or incompatible lash section %s"),*Id);

                // Share the high resolution alpha and its mip chain across both LODs.
                const FString Key=FString::Printf(TEXT("Hair%d"),Variant);
                auto* HairMat=Owner->ResidentMaterials.FindRef(Key).Get();
                if(!HairMat)
                {
                    auto* Parent=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/CSCS/Lobby/M_ResidentHair"));
                    auto* Cards=LoadObject<UTexture2D>(nullptr,*FString::Printf(TEXT("/Game/CSCS/Lobby/T_ResidentHair%d"),Variant));
                    if(Parent&&Cards)
                    {
                        HairMat=UMaterialInstanceDynamic::Create(Parent,Owner);
                        HairMat->SetTextureParameterValue(TEXT("HairCards"),Cards);
                        Owner->ResidentMaterials.Add(Key,HairMat);
                    }
                }
                if(HairMat&&Asset->SplitHair(Variant,Level))
                {
                    UE_LOG(LogTemp,Display,TEXT("HAIR_SECTION %s triangles=%d"),*Id,Asset->Hair.Triangles.Num()/3);
                }
                else
                {
                    UE_LOG(LogTemp,Warning,TEXT("Missing or incompatible hair section %s"),*Id);
                }
            }
            Rig=Asset;
            Owner->ResidentRigs.Add(Id,Asset);
            UE_LOG(LogTemp,Display,TEXT("PINE_STAFF %s verts=%d"),*Id,N);
        }
        Body=Coast::Surface(Owner,false);Body->SetLightingChannels(true,false,true);
        // The source skeleton faces +Y with anatomical left on -X.
        // UE faces +Y with left on +X. Reflect once for the resident geometry only.
        if(Variant>=0)Body->SetWorldScale3D(FVector(-1,1,1));
        Body->SetWorldLocationAndRotation(P,FRotator(0,Yaw,0));Body->SetMaterial(0,Finish);
        if(Rig->Lashes.Source.Num())
            Body->SetMaterial(1,Owner->ResidentMaterials.FindRef(Id+TEXT("_Lashes")).Get());
        if(Rig->Hair.Source.Num())
            Body->SetMaterial(2,Owner->ResidentMaterials.FindRef(FString::Printf(TEXT("Hair%d"),Variant)).Get());
        return true;
    }

    void Animate(const float* Loop,int32 Next)
    {
        if(Next==Frame&&Blend<=0&&!Officer)return;
        const bool Init=Frame<0;
        const float* Palette=Variant<0?Loop+Next*Stride*12:
            Loop+Next*ResidentPose::Width+Variant*ResidentPose::Palette;
        // Slot 63 carries the clip id. Loop wrap and skipped LOD frames are not transitions.
        int Clip=Variant<0?-1:int(Palette[63*12+3]);
        if(!Init&&(Variant<0?FMath::Abs(Frame-Next)>8:LastClip!=Clip))Blend=3;
        LastClip=Clip;
        const double Alpha=Blend>0?1./(1+Blend--):1.;
        Frame=Next;
        float Armed[ResidentPose::Palette];
        if(Officer)
        {
            const bool Carry=Clip!=ResidentPose::Dead&&Clip!=ResidentPose::Seated&&Clip!=ResidentPose::SeatChat;
            if(Carry&&!Sidearm.IsValid())Equip(CastChecked<ARidgeIsland>(Body->GetOwner()));
            if(Sidearm.IsValid())Sidearm->SetVisibility(Carry);
            if(Carry)
            {
                FMemory::Memcpy(Armed,Palette,sizeof(Armed));Aim(Armed);Palette=Armed;
            }
        }
        const float* Bones=Palette;
        const int N=Rig->Skin.Num()/68;
        const float* Source=reinterpret_cast<const float*>(Rig->Skin.GetData());
        const uint8* Joints=Rig->Skin.GetData()+48*N;
        const float* Weights=reinterpret_cast<const float*>(Joints+4*N);
        auto UpdatePart=[&](int Section,const FCitizenSection& Part)
        {
            const int Count=Part.UV.Num();
            if(!Count)return;
            auto& Pose=Sections[Section];
            if(Init)
            {
                Pose.Points.SetNumUninitialized(Count);
                Pose.Normals.SetNumUninitialized(Count);
                Pose.Tangents.SetNum(Count);
            }
            for(int I=0;I<Count;++I)
            {
                const int Vertex=Part.Source.Num()?Part.Source[I]:I;
                const float* Src=Source+12*Vertex;
                const uint8* Joint=Joints+4*Vertex;
                const float* Weight=Weights+4*Vertex;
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
                Pose.Points[I]=Init?Vtx:FMath::Lerp(Pose.Points[I],Vtx,Alpha);
                Pose.Normals[I]=Transform(Src+3,0).GetSafeNormal();
                Pose.Tangents[I]=FProcMeshTangent(Transform(Src+8,0).GetSafeNormal(),Src[11]>0);
            }
            if(Init)Body->CreateMeshSection(Section,Pose.Points,Part.Triangles,Pose.Normals,Part.UV,TArray<FColor>(),Pose.Tangents,false);
            else Body->UpdateMeshSection(Section,Pose.Points,Pose.Normals,Part.UV,TArray<FColor>(),Pose.Tangents);
        };
        UpdatePart(0,*Rig);
        UpdatePart(1,Rig->Lashes);
        UpdatePart(2,Rig->Hair);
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
        if(Life.Moves.Num())Frame=Life.StrideFrame(*Walker.Get(),10000+J,40+J,(Site+Shift)*100,Walking?1:0,Frame);
        StreetPose(Clerks[J],S.Id,(Site+Shift)*100,Walking&&T>=40?180:S.Yaw,Life.Moves.Num()?Life.Moves.GetData():Idle.GetData(),Frame,true);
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
                              float Heading,const float* Data,int Frame,bool Refresh,float AimPitch)
{
    if(!Data)
    {
        if(Actor)Actor->Close();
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
            Actor->Close();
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
    if(Refresh)
    {
        Actor->Elevation=FMath::Clamp(AimPitch,-32.f,30.f);
        Actor->Animate(Data,Frame);
    }
    double Sole=0;
    if(Refresh)
    {
        Sole=1000;
        for(const auto& Part:Actor->Sections)
            for(const auto& Vertex:Part.Points)Sole=FMath::Min(Sole,Vertex.Z);
        // Preserve the baked flight phase. The other clips use the current LOD's actual sole.
        Actor->Grounding=Actor->LastClip==ResidentPose::Run&&Actor->Blend==0?0:Sole;
    }
    Actor->Body->SetWorldLocationAndRotation(Ground-FVector(0,0,Actor->Grounding),FRotator(0,Heading-90,0));
    if(Actor->Sidearm.IsValid()&&Actor->Sidearm->IsVisible())
    {
        const FVector Grip=Actor->Body->GetComponentTransform().TransformPosition(Actor->Grip);
        const FRotator Aim(Actor->Elevation,Heading,0);
        Actor->Sidearm->SetWorldLocationAndRotation(Grip-Aim.RotateVector(FVector(27,12,-14)),Aim);
    }
}
