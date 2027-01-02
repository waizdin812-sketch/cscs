#include "IslandChronicle.h"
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
    TArray<float> Eyelids;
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
        if(Magic!=13401||N!=UV.Num()||Count!=Triangles.Num()||Faces<1||Faces>Count/3||Verts<3||
           Verts>Faces*3||Bytes.Num()<=20+Faces*4+Verts*12)return nullptr;
        TArray<int32> Remove,Indices,Vertices;
        TArray<FVector2D> Coords;
        for(int K=0;K<Faces;++K)
        {
            int32 Face;In<<Face;
            if(Face<0||Face>=Count/3||(K&&Face<=Remove.Last()))return nullptr;
            Remove.Add(Face);
        }
        TArray<int32> Remap;
        Remap.Init(INDEX_NONE,N);
        for(int K=0;K<Verts;++K)
        {
            int32 V;In<<V;
            if(V<0||V>=N)return nullptr;
            Remap[V]=Vertices.Add(V);
        }
        for(int K=0;K<Verts;++K)
        {
            float U,V;In<<U<<V;
            Coords.Emplace(U,V);
        }
        for(int32 Face:Remove)for(int K=0;K<3;++K)
        {
            int32 Local=Remap[Triangles[3*Face+K]];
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
#include "OfficeWardrobe.inl"
struct FPineClerk
{
    // Set only by ShowOperator. A roster id and a resident costume
    // are different namespaces, even if a future id looks like Q24.
    FString OperatorId;
    TArray<float> HandContact;
    TArray<uint8> HandWeights;
    int32 PosedWeapon=INDEX_NONE;
    int32 HeldIndex=INDEX_NONE;
    TSharedPtr<FUniView> HeldProp;
    TWeakObjectPtr<UProceduralMeshComponent> PropMesh;
    FQuat GunBasis=FQuat::Identity;
    FName LastAction=NAME_None;
    TWeakObjectPtr<UProceduralMeshComponent> Body;
    TWeakObjectPtr<USkeletalMeshComponent> Sidearm;
    TWeakObjectPtr<UProceduralMeshComponent> Monitor;
    int DisplayFrame=-1;
    TWeakObjectPtr<UProceduralMeshComponent> CaseMesh;
    int CaseKind=0;
    TWeakObjectPtr<UProceduralMeshComponent> Pocket[2];
    void StowPass(const float* Values)
    {
        for(int J=0;J<2;++J)
        {
            auto* Item=Pocket[J].Get();
            if(!Item)continue;
            const float* Pin=Values+(62-J)*12;
            const float Scale=FMath::Clamp(Values[63*12+7+J*4],0.f,1.f);
            Item->SetRelativeLocationAndRotation(FVector(Pin[3],Pin[7],Pin[11]),FRotator(0.,-4.,J?4.5:-5.));
            Item->SetRelativeScale3D(FVector(Scale));
            Item->SetVisibility(Scale>.03f);
        }
    }
    FVector CaseAt=FVector::ZeroVector;
    void PackUp()
    {
        if(CaseMesh.IsValid())CaseMesh->DestroyComponent();
        CaseMesh.Reset();CaseKind=0;
        for(auto& Part:Pocket)
        {
            if(Part.IsValid())Part->DestroyComponent();
            Part.Reset();
        }
    }
    void LeavePC()
    {
        if(Monitor.IsValid())Monitor->DestroyComponent();
        Monitor.Reset();DisplayFrame=-1;
    }
    bool Officer=false;
    bool Drawing=false;
    bool Wearing=false;
    int32 Worn[2]={INDEX_NONE,INDEX_NONE};
    TWeakObjectPtr<UPrimitiveComponent> Carried[2];
    FVector Anchors[2]={FVector::ZeroVector,FVector::ZeroVector};
    void RemoveKit()
    {
        for(int32 Slot=0;Slot<2;++Slot)
        {
            if(Carried[Slot].IsValid())Carried[Slot]->DestroyComponent();
            Carried[Slot].Reset();
            Worn[Slot]=INDEX_NONE;
        }
    }
    float Elevation=0;
    FVector Grip=FVector::ZeroVector;
    void Close()
    {
        LeavePC();PackUp();RemoveKit();
        if(PropMesh.IsValid())PropMesh->DestroyComponent();
        HeldProp.Reset();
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
    bool SleepingRig=false,HasPropMaterial=false;
    int ExtraMesh=0;
    float BedWidth=142.7f;
    int BedTone=0;
    const float* LastStream=nullptr;
    double Grounding=0,LastPoseTime=-100.;
    bool Throttled=false;
    uint8 PoseDelay=0;
    int32 Level=-1;
    int32 Stride=64;
    int32 Frame=-1,Blend=0,Variant=-1,LastClip=-1;
    bool Open(ARidgeIsland* Owner,const FString& Identity,const FVector& P,float Yaw,int Detail=0,bool CacheOnly=false)
    {
        FString Id=Identity;
        const bool IsOperator=!OperatorId.IsEmpty();
        if(IsOperator)
        {
            if(Id!=OperatorId||Id.Contains(TEXT("/"))||Id.Contains(TEXT("\\"))||
               Id.Contains(TEXT(".."))||Id.Contains(TEXT(":")))return false;
            Id=TEXT("Operator/")+OperatorId;
        }
        ExtraMesh=IsOperator?0:ResidentPose::MeshId(Id);
        if(ExtraMesh)Id.LeftInline(3,EAllowShrinking::No);
        const bool AtRest=Id.Len()==3&&Id[0]=='H'&&Id[1]>='0'&&Id[1]<='2'&&Id[2]=='0';
        if(Id.Len()==4&&Id[0]=='W'&&Id[3]>='a'&&Id[3]<='h')
        {
            Id.LeftInline(3,EAllowShrinking::No);
        }
        const bool AtWork=Id.Len()==3&&Id[0]=='W'&&Id[1]>='0'&&Id[1]<='2'&&Id[2]>='0'&&Id[2]<='2';
        if(AtWork||AtRest)
        {
            SleepingRig=AtRest;
            Id=FString::Printf(TEXT("Q%02d"),12+int(Id[1]-'0'));
        }
        Officer=Id==TEXT("Q17")||Id==TEXT("Q18")||Id==TEXT("Q19");
        if(!IsOperator&&(Id.Len()!=3||(Id[0]!='Q'&&Id[0]!='Z')||Id[1]<'0'||Id[1]>'4'||Id[2]<'0'||Id[2]>'9'))return false;
        Stride=Id[0]=='Z'?128:64;
        if(Id[0]=='Q')
        {
            // Occupation and quest state stay on the resident. Only mesh and material are shared.
            Level=Detail;
            Variant=ResidentPose::Model((Id[1]-'0')*10+Id[2]-'0');
            if(ExtraMesh)
            {
                Variant=ResidentPose::ExtraPalette(ExtraMesh);
                Id=FString::Printf(TEXT("Rocketbox/RB%02d_%d"),ExtraMesh,Detail);
            }
            else Id=FString::Printf(TEXT("Resident%d_%d"),Variant,Detail);
        }
        Rig=Owner->ResidentRigs.FindRef(Id);
        auto* Finish=Owner->ResidentMaterials.FindRef(Id).Get();
        if(!Rig||!Finish)
        {
            TArray<uint8> File;
            const FString FilePath=IsOperator?FPaths::ProjectContentDir()/TEXT("RidgeData/Lobby")/(OperatorId+TEXT(".rig")):
                FPaths::ProjectContentDir()/TEXT("RidgeData/Citizens")/(Id+TEXT(".rig"));
            if(!FFileHelper::LoadFileToArray(File,*FilePath))return false;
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
                for(int K=0;K<4;++K)if(Skin[N*48+4*I+K]>=(IsOperator?63:Stride))return false;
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
            if(ExtraMesh&&FPaths::FileExists(FPaths::ProjectContentDir()/TEXT("RidgeData/Citizens")/(Id+TEXT(".lash"))))
            {
                auto* MaskedParts=Asset->SplitLashes(Owner,Id);
                if(!MaskedParts)return false;
                Owner->ResidentMaterials.Add(Id+TEXT("_Lashes"),MaskedParts);
            }
            if(!ExtraMesh&&Variant>=0&&Variant<3)
            {
                ReadResidentEyelids(*Asset,Variant,Level);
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
            if(IsOperator){UE_LOG(LogTemp,Display,TEXT("ISLAND_OPERATOR %s verts=%d"),*OperatorId,N);}
            else {UE_LOG(LogTemp,Display,TEXT("PINE_STAFF %s verts=%d"),*Id,N);}
        }
        if(IsOperator)
        {
            // Retain a small working set. Visible actors still own their
            // mesh data and material if their cache entry is evicted.
            auto& Recent=Owner->RecentOperators;
            Recent.Remove(Id);Recent.Add(Id);
            while(Recent.Num()>4)
            {
                Owner->ResidentRigs.Remove(Recent[0]);
                Owner->ResidentMaterials.Remove(Recent[0]);
                Recent.RemoveAt(0,1,EAllowShrinking::No);
            }
        }
        if(CacheOnly)return true;
        Body=Coast::Surface(Owner,false);Body->SetLightingChannels(true,false,true);
        if(AtWork||AtRest)
        {
            auto* Cloth=Owner->IslandFinishes.Find(Owner->ClassicFittings?20:34);
            auto* PropMaterial=Cloth?Cloth->Get():(Owner->Surfaces.IsValidIndex(23)?Owner->Surfaces[23].Get():nullptr);
            HasPropMaterial=PropMaterial!=nullptr;
            if(HasPropMaterial)Body->SetMaterial(3,PropMaterial);
        }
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

#include "BedCover.inl"
#include "HandBread.inl"

    void Animate(const float* Loop,int32 Next,const float* FittedPose=nullptr)
    {
        if(Next==Frame&&LastStream==Loop&&Blend<=0&&!Officer&&!Drawing&&PosedWeapon==HeldIndex)return;
        PosedWeapon=HeldIndex;
        const bool Changed=LastStream!=Loop;
        LastStream=Loop;
        Grounding=1000.;
        const bool Init=Frame<0;
        const float* Palette=FittedPose?FittedPose:Variant<0?Loop+Next*Stride*12:
            Loop+Next*ResidentPose::Width+Variant*ResidentPose::Palette;
        // Slot 63 carries the clip id. Loop wrap and skipped LOD frames are not transitions.
        int Clip=Variant<0?-1:int(Palette[63*12+3]);
        if(!Init&&(!OperatorId.IsEmpty()?Changed:Variant<0?FMath::Abs(Frame-Next)>8:LastClip!=Clip))Blend=3;
        if(FittedPose)Blend=0;
        LastClip=Clip;
        const double Alpha=Blend>0?1./(1+Blend--):1.;
        Frame=Next;
        float Armed[ResidentPose::Palette];
        if(Officer)
        {
            const bool Carry=Clip!=ResidentPose::Cabin&&Clip!=ResidentPose::Dead&&Clip!=ResidentPose::Seated&&Clip!=ResidentPose::SeatChat;
            if(Carry&&!Sidearm.IsValid())Equip(CastChecked<ARidgeIsland>(Body->GetOwner()));
            if(Sidearm.IsValid())Sidearm->SetVisibility(Carry);
            if(Carry)
            {
                FMemory::Memcpy(Armed,Palette,sizeof(Armed));Aim(Armed);Palette=Armed;
            }
        }
        if(Wearing&&Variant>=0)
        {
            // Offsets are expressed in the bind pose in centimetres. The
            // carrier's skin transform applies the character reflection.
            auto Attached=[Palette](int32 Joint,const FVector& BindPoint)
            {
                const float* M=Palette+Joint*12;
                auto Row=[&](int32 K){return BindPoint.X*M[K]+BindPoint.Y*M[K+1]+BindPoint.Z*M[K+2]+M[K+3];};
                return FVector(Row(0),Row(4),Row(8));
            };
            Anchors[0]=Attached(0,FVector(18.6,-3.1,96.2));
            Anchors[1]=Attached(16,FVector(-3.1,-18.9,130.4));
            if(Drawing&&!Officer)
            {
                FMemory::Memcpy(Armed,Palette,sizeof(Armed));Aim(Armed);Palette=Armed;
            }
        }
        const float* Bones=Palette;
        // Pack the palette once per pose. Each column transforms x, y and
        // z in parallel. A hair card and a weighted vertex all
        // use the same blend order and the normal still uses full precision.
        alignas(16) VectorRegister4Float Columns[128*4];
        checkSlow(Stride<=128);
        for(int J=0;J<Stride;++J)
        {
            const float* B=Bones+J*12;
            for(int K=0;K<4;++K)
                Columns[4*J+K]=MakeVectorRegister(B[K],B[4+K],B[8+K],0.f);
        }
        const double Blink=Clip==ResidentPose::Bed&&SleepingRig&&!Rig->Eyelids.IsEmpty()?FMath::Clamp(Palette[63*12+7],0.f,1.f):0.;
        auto UpdatePart=[&](int Section,const FCitizenSection& Part)
        {
            const int Count=Part.UV.Num();
            if(!Count)return;
            const auto& Raw=Rig->Skin;
            const int N=Raw.Num()/68;
            const float* Source=reinterpret_cast<const float*>(Raw.GetData());
            const uint8* Joints=FittedPose?HandWeights.GetData():Raw.GetData()+48*N;
            const float* Weights=reinterpret_cast<const float*>(Joints+4*N);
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
                alignas(16) VectorRegister4Float Mixed[4];
                const VectorRegister4Float* M=Columns+4*Joint[0];
                if(Weight[0]!=1.f||Weight[1]>0||Weight[2]>0||Weight[3]>0)
                {
                    const float Amount=FMath::Max(0.f,Weight[0]);
                    const auto First=VectorLoadFloat1(&Amount);
                    for(int J=0;J<4;++J)Mixed[J]=VectorMultiply(M[J],First);
                    for(int K=1;K<4;++K)
                    {
                        if(Weight[K]<=0)continue;
                        const auto* B=Columns+4*Joint[K];
                        const auto Scale=VectorLoadFloat1(Weight+K);
                        for(int J=0;J<4;++J)Mixed[J]=VectorAdd(Mixed[J],VectorMultiply(B[J],Scale));
                    }
                    M=Mixed;
                }
                auto Transform=[&](const float* V,bool Point)
                {
                    auto W=VectorMultiply(M[0],VectorLoadFloat1(V));
                    W=VectorAdd(W,VectorMultiply(M[1],VectorLoadFloat1(V+1)));
                    W=VectorAdd(W,VectorMultiply(M[2],VectorLoadFloat1(V+2)));
                    if(Point)W=VectorAdd(W,M[3]);
                    alignas(16) float XYZ[4];
                    VectorStoreAligned(W,XYZ);
                    return FVector(XYZ[0],XYZ[1],XYZ[2]);
                };
                FVector Vtx=Transform(Src,1);
                if(Blink>0.&&Section<2)
                    Vtx+=Transform(Rig->Eyelids.GetData()+3*Vertex,0)*Blink;
                Pose.Points[I]=Init||Alpha==1.?Vtx:FMath::Lerp(Pose.Points[I],Vtx,Alpha);
                Grounding=FMath::Min(Grounding,Pose.Points[I].Z);
                Pose.Normals[I]=Transform(Src+3,0).GetSafeNormal();
                Pose.Tangents[I]=FProcMeshTangent(Transform(Src+8,0).GetSafeNormal(),Src[11]>0);
            }
            if(Init)Body->CreateMeshSection(Section,Pose.Points,Part.Triangles,Pose.Normals,Part.UV,TArray<FColor>(),Pose.Tangents,false);
            else Body->UpdateMeshSection(Section,Pose.Points,Pose.Normals,Part.UV,TArray<FColor>(),Pose.Tangents);
        };
        UpdatePart(0,*Rig);
        UpdatePart(1,Rig->Lashes);
        UpdatePart(2,Rig->Hair);
        if(HasPropMaterial)
        {
            if(SleepingRig)BedCover(Bones);
            else HoldBread(Bones);
        }
    }
};

#include "AdventurerActions.inl"
#include "AdventurerBody.inl"
#include "CafeScreen.inl"
#include "WorkCase.inl"

// Keep a turned-down quilt on the bed while its occupant is getting ready
// or out. Only the nearest rooms on the current floor need separate surfaces.
// Use the actual initial pose of this bed, including its exit side and width.
void ARidgeIsland::BedLinen(const FIslandBedrooms& Rooms,const FVector& Here)
{
    if(Rooms.Nearby.IsEmpty()&&TurnedBack.IsEmpty())return;
    const auto* Mat=IslandFinishes.Find(ClassicFittings?20:34);
    if(!Mat||!Mat->Get())return;
    TArray<int,TInlineAllocator<8>> Keep;
    int Created=0;
    for(int Id:Rooms.Nearby)
    {
        if(Keep.Num()==8)break;
        const auto& Bed=Rooms.Beds[Id];
        // Hotel registrations point to the clear floor at the foot of
        // the bed. Their actual mattresses and quilts are part of the room.
        if(Bed.GuestRoom)continue;
        const FVector& Anchor=Bed.Path.Last();
        if(FMath::Abs(Anchor.Z+90.-Here.Z)>171.||FVector::DistSquared2D(Here,Anchor)>1980.*1980.)continue;
        Keep.Add(Id);
        const bool Covered=Bed.Figure&&Bed.Figure->LastClip==ResidentPose::Bed;
        auto* Cloth=TurnedBack.FindRef(Id).Get();
        if(!Cloth)
        {
            if(Covered||Created==1)continue;
            ++Created;
            Cloth=Coast::Surface(this,false);
            Cloth->SetLightingChannels(true,false,true);
            Cloth->SetWorldScale3D(FVector(-1,1,1));
            Cloth->SetWorldLocationAndRotation(Anchor,FRotator(0,Bed.Yaw-90.,0));
            Cloth->SetMaterial(0,Mat->Get());
            const float* Frame=Rooms.Poses.GetData()+Rooms.Start[3*Bed.Mirror]*ResidentPose::Width;
            FPineClerk::Spread(Cloth,0,Bed.Mattress,Bed.LinenTone(),Frame,nullptr);
            TurnedBack.Add(Id,Cloth);
        }
        if(Cloth->IsVisible()==Covered)Cloth->SetVisibility(!Covered);
    }
    for(auto It=TurnedBack.CreateIterator();It;++It)
    {
        if(Keep.Contains(It.Key()))continue;
        if(auto* Old=It.Value().Get())Old->DestroyComponent();
        It.RemoveCurrent();
    }
}

// This runs during the existing island loading screen. All residents share
// a small set of rigs and textures. The first pedestrian or LOD change on a
// street must not decompress a rig, decode three PNGs.
void ARidgeIsland::PrepareResidents(bool AtWork,bool AtHome)
{
    const double Started=FPlatformTime::Seconds();
    if(AtWork)LoadCafeAtlas();
    for(int Level=0;Level<=1;++Level)
    for(int Model=0;Model<4;++Model)
    {
        auto Prepare=[&](FString Id)
        {
            FPineClerk Temp;
            if(!Temp.Open(this,Id,FVector::ZeroVector,0,Level,true))
                UE_LOG(LogTemp,Warning,TEXT("Resident load skipped %s level %d"),*Id,Level);
        };
        if(Model==3)Prepare(TEXT("Q17"));
        else
        {
            if(AtWork)Prepare(FString::Printf(TEXT("W%d0"),Model));
            else Prepare(FString::Printf(TEXT("Q%02d"),12+Model));
            if(AtHome)Prepare(FString::Printf(TEXT("H%d0"),Model));
        }
    }
    ResidentExtras.Reset();
    const FString ExtraRoot=FPaths::ProjectContentDir()/TEXT("RidgeData/Citizens/Rocketbox");
    for(int32 Number=1;Number<=ResidentPose::ExtraCount;++Number)
    {
        const FString Stem=ExtraRoot/FString::Printf(TEXT("RB%02d"),Number);
        if(!FPaths::FileExists(Stem+TEXT("_0.rig"))||!FPaths::FileExists(Stem+TEXT("_1.rig")))continue;
        FPineClerk NearBody,FarBody;
        const FString ExtraId=ResidentPose::WithMesh(ResidentPose::ExtraPalette(Number)==3?TEXT("Q17"):TEXT("Q12"),Number);
        if(NearBody.Open(this,ExtraId,FVector::ZeroVector,0,0,true)&&FarBody.Open(this,ExtraId,FVector::ZeroVector,0,1,true))
            ResidentExtras.Add(Number);
        else UE_LOG(LogTemp,Warning,TEXT("Resident mesh RB%02d unavailable, retaining original"),Number);
    }
    UE_LOG(LogTemp,Display,TEXT("Resident extra bodies=%d"),ResidentExtras.Num());
    UE_LOG(LogTemp,Display,TEXT("Resident cache rigs=%d setup_ms=%.2f"),ResidentRigs.Num(),
        1000.*(FPlatformTime::Seconds()-Started));
}

void ARidgeIsland::PineLife()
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
        if(Clerks[J]&&Life.World.Injuries.FindRef(10000+J)>=100&&Life.Moves.Num())
        {
            Life.Lay(*Walker.Get(),10000+J,Clerks[J],Life.CabinFeet[J],Walking&&T>=40?180:S.Yaw,S.Id,40+J);
            continue;
        }
        const FVector Before=Life.CabinFeet[J];
        Walker->Lan.CabinFeet[J]=FVector::ZeroVector;
        bool Show=Walker->Lan.World.Injuries.FindRef(10000+J)<100&&InTown&&Dist<76&&Hour>=S.From&&Hour<S.Until&&
            (!Walking||Walker->Atmosphere.Precip<.85f)&&Life.World.Community.CanServe(10000+J)&&!Life.Guests.Contains(10000+J);
        if(!Show)
        {
            if(Clerks[J]&&Life.Moves.Num())Life.Leave(*Walker.Get(),10000+J,Clerks[J],Before,S.Yaw,S.Id,40+J);
            else if(Clerks[J])StreetPose(Clerks[J],S.Id,Site,0,nullptr,0,false);
            continue;
        }
        if(!Clerks[J])
        {
            if(Loaded)continue;
            FVector Stand=(Site+Shift)*100;
            float Turn=S.Yaw;
            if(Life.Moves.Num()&&!Life.Enter(*Walker.Get(),10000+J,Clerks[J],Stand,Turn,(Site+Shift)*100,S.Id,40+J))continue;
            Loaded=true;
        }
        int Frame=Walking?PineWalkStart+int(Age*36)%PineWalkLength:(int(Age*30)+J*13)%PineWalkStart;
        Walker->Lan.CabinFeet[J]=(Site+Shift)*100;
        if(Life.Moves.Num())Frame=Life.StrideFrame(*Walker.Get(),10000+J,40+J,(Site+Shift)*100,Walking?1:0,Frame);
        StreetPose(Clerks[J],S.Id,(Site+Shift)*100,Walking&&T>=40?180:S.Yaw,Life.Moves.Num()?Life.Moves.GetData():Idle.GetData(),Frame,true);
    }
    if(!InTown)return;

    PineCounter(false);
}

bool ARidgeIsland::PineCounter(bool bUse)
{
    if(Tour||!Walker.IsValid())return false;
    const FVector P=Walker->GetActorLocation()*.01-FVector(Tide?-896:0,0,0);
    // Keep interaction on the customer side of each counter.
    const FVector Sites[]={{631.9,125.35,52},{603.8,152,52}};
    const TCHAR* Prompts[]={TEXT("FIRST AID"),TEXT("FIELD SUPPLY")};
    for(int J=0;J<UE_ARRAY_COUNT(Sites);J++)
    {
        if(Walker->Lan.Panel||FVector::Dist(P,Sites[J])>2.45)continue;
        ServiceHint=Prompts[J];
        if(Age<Available[J]){ServiceHint=Age<Available[J]-26?TEXT("DONE"):TEXT("RESTOCKING");return true;}
        if(!bUse)return true;
        if(J==0)Walker->Health=100;
        if(J==1)for(int Slot:{0,1,3,5})
            Walker->Reserve[Slot]=FMath::Max(Walker->Reserve[Slot],4*Walker->Capacity[Slot]);
        if(Walker->Lan.Playing)
            Walker->Lan.Motion.Hands.Play(J==0?IslandActions::EHands::Treat:IslandActions::EHands::Take,
                J==0?2.1:1.24,J==0?2:8);
        Available[J]=Age+30;
        UE_LOG(LogTemp,Display,TEXT("PINE_SERVICE %d"),J);
        return true;
    }
    return false;
}

// Door glass and opening leaves can block visibility traces while the
// person behind them is still on screen. Shadow-only draws do not count.
bool ARidgeIsland::RecentlyVisible(const TSharedPtr<FPineClerk>& Actor)const
{
    if(!Actor||!Actor->Body.IsValid()||!FApp::CanEverRender())return false;
    const float Shown=Actor->Body->GetLastRenderTimeOnScreen();
    return Shown>0.f&&GetWorld()->GetTimeSeconds()-Shown<.35;
}

// Citizens have their own skinned geometry, material maps and animation bank.
// City clips are addressed by absolute frame in a shared matrix buffer.
void ARidgeIsland::StreetPose(TSharedPtr<FPineClerk>& Actor,const FString& Skin,const FVector& Ground,
                              float Heading,const float* Data,int Frame,bool Refresh,float AimPitch,float Mattress,int Linen,
                              const Isles::FLocalState* Kit,bool RaiseSidearm,const FQuat* Bank)
{
    if(!Data)
    {
        if(Actor)Actor->Close();
        Actor.Reset();
        return;
    }
    const double Distance=Walker.IsValid()?FVector::DistSquared(Walker->GetActorLocation(),Ground):0;
    // Only the view-dependent representation changes. Targeting and
    // locomotion always use the physical position. Keep full detail down
    // a scope and use a dead band to prevent rebuilding at a threshold.
    double VisualRange=Distance;
    if(Walker.IsValid()&&Walker->IsScopeVisible()&&Distance>600.*600.)
    {
        const FVector Ray=Ground+FVector(0,0,90)-Walker->GetPawnViewLocation();
        if(FVector::DotProduct(Ray.GetSafeNormal(),Walker->GetControlRotation().Vector())>.927)
            VisualRange*=.0625;
    }
    const bool Watch=Actor?Actor->Officer:(Skin==TEXT("Q17")||Skin==TEXT("Q18")||Skin==TEXT("Q19"));
    const double Detail=Watch?1350.:930.;
    int Level=VisualRange>Detail*Detail?1:0;
    if(Actor&&Actor->Level>=0)
    {
        if(VisualRange>FMath::Square(Detail*.82)&&VisualRange<FMath::Square(Detail*1.16))
            Level=Actor->Level;
        if(!Skin.IsEmpty()&&(Actor->Level!=Level||Actor->ExtraMesh!=ResidentPose::MeshId(Skin)))
        {
            Actor->Close();
            Actor.Reset();
        }
    }
    if(!Actor)
    {
        Actor=MakeShared<FPineClerk>();
        Actor->BedWidth=Mattress;Actor->BedTone=Linen;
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
        Fill->SetIntensity(9.f);
        Fill->SetSourceRadius(54);
        Fill->SetAttenuationRadius(1540);
        Fill->SetLightColor(FLinearColor(1,.88,.78));
        Fill->RegisterComponent();
        StreetBounce=Fill;
    }
    // Duty belts belong to a named local. Never equip other people
    // just because they happen to wear the same coat or uniform.
    const bool WearingKit=Kit&&Kit->Crew>0&&!Actor->Officer&&Actor->Variant>=0&&
        (Kit->Sidearm>=0||Kit->GuardArm>=0);
    const int32 RaisedSlot=WearingKit&&Kit->GuardArm>=3&&Kit->GuardArm<=5?1:0;
    const bool OfferingAim=WearingKit&&RaiseSidearm&&(RaisedSlot==1||Kit->Sidearm>=0);
    const bool Refit=Actor->Wearing!=WearingKit||Actor->Drawing!=OfferingAim;
    if(Refit)
    {
        Actor->LastStream=nullptr;
        Actor->Wearing=WearingKit;
        Actor->Drawing=OfferingAim;
        if(!WearingKit)Actor->RemoveKit();
        Refresh=true;
    }
    // A fixed driving pose still needs the vehicle transform every frame.
    const bool FixedSeat=Actor->LastClip==ResidentPose::Cabin&&Actor->LastStream==Data&&
        Actor->Frame==Frame&&Actor->Blend<=0;
    if((Refresh||Actor->PoseDelay)&&!FixedSeat)
    {
        const double TimeNow=GetWorld()->GetTimeSeconds();
        bool Hidden=false;
        if(Actor->Frame>=0&&Actor->Variant>=0&&!Actor->Drawing&&Walker.IsValid()&&Distance>205.*205.)
        {
            // The component transform, collision, conversation and the island
            // clock still advance. Only the CPU skin and vertex upload slow down.
            const FVector ToBody=Ground+FVector(0,0,89)-Walker->GetPawnViewLocation();
            const double Depth=FVector::DotProduct(ToBody,Walker->GetControlRotation().Vector());
            const bool Behind=Depth< -110.;
            const bool Outside=Depth+130.<ToBody.Size()*.27;
            const float VisibleAt=Actor->Body->GetLastRenderTimeOnScreen();
            const bool OnScreen=FApp::CanEverRender()&&(VisibleAt>0.?TimeNow-VisibleAt<=.14:
                (!Behind&&Actor->Body->WasRecentlyRendered(.14f)));
            Hidden=!OnScreen&&(Outside||(FApp::CanEverRender()&&VisualRange>315.*315.));
        }
        const bool Remote=Actor->Variant>=0&&Actor->Level==1&&!Actor->Drawing;
        const bool Far=Remote&&VisualRange>2600.*2600.;
        const double Minimum=Hidden?(Far?1.2:Remote?.65:.35):
            Far?(VisualRange>6000.*6000.?.16:.09):Remote&&VisualRange>1310.*1310.?.05:0.;
        const bool Required=Actor->Frame<0||Refit||TimeNow<Actor->LastPoseTime;
        const bool Due=Required||Actor->PoseDelay||(!Hidden&&Actor->Throttled)||TimeNow-Actor->LastPoseTime>=Minimum;
        const bool Urgent=Required||!Remote||VisualRange<=1200.*1200.||VisualRange<Distance||
            (Actor->Officer&&VisualRange<=2500.*2500.);
        if(Due&&CrowdPoses.Allow(GFrameCounter,Actor->PoseDelay,Urgent))
        {
            Actor->LastPoseTime=TimeNow;
            if(!Hidden&&Actor->Throttled)Actor->Blend=0;
            Actor->Elevation=FMath::Clamp(AimPitch,-32.f,30.f);
            Actor->Animate(Data,Frame);
            if(Actor->LastClip==ResidentPose::Prepare&&Actor->Variant>=0&&VisualRange<1110.*1110.)
            {
                WorkCase(Actor,3,Ground,Heading);
                Actor->StowPass(Data+Frame*ResidentPose::Width+Actor->Variant*ResidentPose::Palette);
            }
            else if(Actor->CaseKind==3)Actor->PackUp();
            // The foot minimum is accumulated while touching the vertices.
            // The run's flight and the bed's offset are authored in the clip.
            if(Actor->LastClip==ResidentPose::Cabin||Actor->LastClip==ResidentPose::Bed||Actor->LastClip==ResidentPose::Stairs||
                (Actor->LastClip==ResidentPose::Run&&Actor->Blend==0))Actor->Grounding=0;
        }
        Actor->Throttled=Hidden;
    }
    // Preserve the body at its full draw range while limiting distant shadows.
    if(Actor->Level>=0&&Actor->Body->CastShadow&&Distance>3900.*3900.)Actor->Body->SetCastShadow(false);
    else if(Actor->Level>=0&&!Actor->Body->CastShadow&&Distance<3300.*3300.)Actor->Body->SetCastShadow(true);
    const FQuat BodyHeading=FRotator(0,Heading-90,0).Quaternion();
    Actor->Body->SetWorldLocationAndRotation(Ground-FVector(0,0,Actor->Grounding),
        Bank?(*Bank)*BodyHeading:BodyHeading);
    if(WearingKit)
    {
        const FTransform Carrier=Actor->Body->GetComponentTransform();
        for(int32 Slot=0;Slot<2;++Slot)
        {
            const int32 Index=Slot==0?Kit->Sidearm:Kit->GuardArm;
            auto& Attachment=Actor->Carried[Slot];
            if(Index!=Actor->Worn[Slot])
            {
                if(Attachment.IsValid())Attachment->DestroyComponent();
                Attachment.Reset();
                Actor->Worn[Slot]=Index;
            }
            if(Index<0||Index>5)continue;
            if(!Attachment.IsValid())Attachment=MovingPart(601+Index);
            if(!Attachment.IsValid())continue;
            const bool Raised=OfferingAim&&Slot==RaisedSlot;
            const FVector Mount=Raised?Actor->Grip:Actor->Anchors[Slot];
            const FRotator Tilt=Raised?FRotator(Actor->Elevation,Heading,0.):
                Slot==0?FRotator(-81.,Heading+9.,0.):FRotator(51.,Heading+90.,-10.);
            Attachment->SetWorldLocationAndRotation(Carrier.TransformPosition(Mount),Tilt);
        }
    }
    if(Actor->Sidearm.IsValid()&&Actor->Sidearm->IsVisible())
    {
        const FVector Grip=Actor->Body->GetComponentTransform().TransformPosition(Actor->Grip);
        const FRotator Aim(Actor->Elevation,Heading,0);
        Actor->Sidearm->SetWorldLocationAndRotation(Grip-Aim.RotateVector(FVector(27,12,-14)),Aim);
    }
}
