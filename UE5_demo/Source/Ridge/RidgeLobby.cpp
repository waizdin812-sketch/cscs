#include "RidgeLobby.h"
#include "RidgeHeritage.h"
#include "UniView.h"
#include "Ridge.h"
#include "RidgeActions.h"
#include "Camera/CameraComponent.h"
#include "Components/SceneCaptureComponent2D.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/PointLightComponent.h"
#include "Engine/Canvas.h"
#include "Engine/TextureRenderTarget2D.h"
#include "Engine/Texture2D.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/World.h"
#include "Engine/GameInstance.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "GameFramework/PlayerController.h"
#include "Animation/AnimSequence.h"
#include "ImageUtils.h"
#include "Misc/FileHelper.h"
#include "Misc/Compression.h"
#include "Serialization/MemoryReader.h"
#include "UnrealClient.h"
#include "Components/AudioComponent.h"
#include "Sound/SoundWaveProcedural.h"

const TArray<FRidgeWeapon>& RidgeArmory()
{
    static const TArray<FRidgeWeapon> Arms=[](){
    TArray<FRidgeWeapon> Items={
        {TEXT("m4a1"),3,0,30,.0875f,{16,18.2,-13},TEXT("M4A1")},
        {TEXT("usp"),0,1,12,.18f,{27,12,-14},TEXT("USP")},
        {TEXT("knife"),7,2,0,0,{0,0,0},TEXT("KNIFE")},
        {TEXT("awp"),4,3,10,1.45f,{19,15.4,-12},TEXT("AWP")},
        {TEXT("hegrenade"),6,4,3,0,{0,0,0},TEXT("HE GRENADE")},
        {TEXT("deagle"),0,1,7,.225f,{21,12,-12},TEXT("DESERT EAGLE")},
        {TEXT("glock18"),0,1,20,.15f,{26,12,-14},TEXT("GLOCK 18")},
        {TEXT("m3"),1,0,8,.875f,{10,12.7,-12},TEXT("M3")},
        {TEXT("xm1014"),1,0,7,.25f,{15,15.5,-13},TEXT("XM1014")},
        {TEXT("mp5navy"),2,0,30,.075f,{17,14.3,-15},TEXT("MP5 NAVY")},
        {TEXT("p90"),2,0,50,.07f,{19,11,-12},TEXT("P90")},
        {TEXT("ak47"),3,0,30,.1f,{17,17,-16},TEXT("AK-47")},
        {TEXT("aug"),3,0,30,.09f,{25,19,-15},TEXT("AUG")},
        {TEXT("scout"),4,3,10,1.25f,{19,13,-12},TEXT("SCOUT")},
        {TEXT("m249"),5,0,100,.08f,{12,13.86,-14},TEXT("M249")},
        {TEXT("mg3"),5,0,200,.07f,{7,12,-17},TEXT("MG3")}
    };
    for(const auto& Entry:FRidgeHeritage::All())Items.Add(Entry.Weapon);
#include "Classic.inl"
    return Items;
    }();
    return Arms;
}

namespace
{
FString FileInLobby(const FString& Name){return FPaths::ProjectContentDir()/TEXT("RidgeData/Lobby")/Name;}
// 7402 files store vertex-specific weights followed by chest-space pose records.
// The template supplies only transforms. Vertex indices never cross character meshes.
using FLobbyPoses = TMap<FName,TArray<float>>;
void ReadLobbyPoses(const FString& Id, FLobbyPoses& Poses, int32 N=0,
                    const uint8* SkinData=nullptr, TArray<uint8>* OutputWeights=nullptr)
{
    Poses.Reset();
    if(OutputWeights)OutputWeights->Reset();
    TArray<uint8> Fits;
    if(!FFileHelper::LoadFileToArray(Fits,*FileInLobby(TEXT("Grips/")+Id+TEXT(".bin"))))return;
    FMemoryReader Input(Fits);
    int32 Version=0,VertexCount=0,Repairs=0;
    Input<<Version<<VertexCount<<Repairs;
    constexpr int32 RecordSize=16+64*12*sizeof(float);
    const int64 Remaining=Fits.Num()-12-6LL*Repairs;
    if(Input.IsError() || Version!=7402 || VertexCount<=0 || (N && VertexCount!=N) ||
       Repairs<0 || Repairs>VertexCount || Remaining<=0 || Remaining%RecordSize!=0)return;
    if(SkinData && OutputWeights)
    {
        auto& GripWeights=*OutputWeights;
        // Split only the distal finger weights. Preserve the original skin
        // buffer for equipment which uses the unmodified animation.
        GripWeights.Append(SkinData+N*48,N*20);
        auto* Weights=reinterpret_cast<float*>(GripWeights.GetData()+4*N);
        for(int K=0;K<Repairs;++K)
        {
            int32 Index=0;
            uint8 Bone=0,Amount=0;
            Input<<Index<<Bone<<Amount;
            // Joined fingers need a wrist-to-knuckle transition before
            // the regular proximal-to-distal blend.
            const bool RootBlend=Bone>=100;
            if(RootBlend)Bone-=100;
            if(Index<0 || Index>=N || !((Bone>=42 && Bone<=48) || (Bone>=53 && Bone<=59)))continue;
            auto* Pair=GripWeights.GetData()+4*Index;
            Pair[0]=RootBlend?(Bone<51?8:16):Bone;
            Pair[1]=RootBlend?Bone:Bone+1;
            Pair[2]=Pair[3]=0;
            float* W=Weights+4*Index;
            W[1]=Amount/255.f;
            W[0]=1.f-W[1];
            W[2]=W[3]=0;
        }
    }
    else Input.Seek(Fits.Num()-Remaining);
    while(!Input.IsError() && Input.Tell()<Input.TotalSize())
    {
        char Key[17]={};
        Input.Serialize(Key,16);
        auto& Matrices=Poses.FindOrAdd(FName(ANSI_TO_TCHAR(Key)));
        Matrices.SetNumUninitialized(64*12);
        Input.Serialize(Matrices.GetData(),64*12*sizeof(float));
    }
}

void ShareSupportArm(const FLobbyPoses& Source, FLobbyPoses& Target)
{
    // The 63-joint rig stores the left arm, forearm helpers and fingers in
    // three separate ranges. The gun and trigger hand stay character-specific.
    for(const auto& Gun:RidgeArmory())
    {
        if(Gun.Group<=0 || Gun.Group>=6 || FRidgeHeritage::Find(Gun.Key))continue;
        const auto* From=Source.Find(Gun.Key);
        if(!From)continue;
        auto& To=Target.FindOrAdd(Gun.Key);
        if(To.IsEmpty())
        {
            // A newly added operator may not have a fitted right hand yet.
            // Preserve its idle bones and anchor the gun to the shared arm.
            To.SetNumZeroed(64*12);
            FMemory::Memcpy(To.GetData()+63*12,From->GetData()+63*12,12*sizeof(float));
        }
        for(int B:{6,7,8,21,22,23,24,25,42,43,44,45,46,47,48,49,50,51})
            FMemory::Memcpy(To.GetData()+B*12,From->GetData()+B*12,12*sizeof(float));
    }
}
struct FAxisData
{
    FVector Offset;
    FQuat Rotation;
    FQuat Align;
};
const FAxisData* Axes(FName Key)
{
    static const TMap<FName,FAxisData> Data=[]()
    {
        TMap<FName,FAxisData> Result;
        TArray<FString> Rows;
        FFileHelper::LoadFileToStringArray(Rows,*FileInLobby(TEXT("Sights.tsv")));
        for(const FString& Row:Rows)
        {
            TArray<FString> Col;
            Row.ParseIntoArrayWS(Col);
            if(Col.Num()<16)continue;
            auto V=[&](int I){return FCString::Atod(*Col[I]);};
            FVector F(V(1),V(2),V(3)),R(V(4),V(5),V(6)),U(V(7),V(8),V(9));
            FQuat Align=FRotationMatrix::MakeFromXY(F,R).ToQuat().Inverse();
            FQuat Aim=FRotationMatrix::MakeFromXY(F+V(14)*U+V(15)*R,R).ToQuat().Inverse();
            Result.Add(FName(*Col[0]),FAxisData{FVector(V(13),0,0)-Aim.RotateVector(F*V(10)+R*V(11)+U*V(12)),Aim,Align});
        }
        return Result;
    }();
    return Data.Find(Key);
}
TArray<int> InGroup(int Group)
{
    TArray<int> Result;
    for(int I=0;I<RidgeArmory().Num();I++)if(RidgeArmory()[I].Group==Group)Result.Add(I);
    return Result;
}
}
bool RidgeWeaponContact(const FString& Identity,const FRidgeWeapon& Gun,
    const TArray<uint8>& Skin,TArray<float>& Pose,TArray<uint8>& Weights)
{
    Pose.Reset();Weights.Reset();
    if(Gun.Group<0||Gun.Group>=6||Skin.IsEmpty())return false;
    const int32 Count=Skin.Num()/68;
    FLobbyPoses Fitted;
    ReadLobbyPoses(Identity,Fitted,Count,Skin.GetData(),&Weights);
    const FName Key=FRidgeHeritage::GripKey(Gun.Key);
    if(Gun.Group>0)
    {
        static const FLobbyPoses Support=[](){
            FLobbyPoses Shared;
            ReadLobbyPoses(TEXT("AnRen"),Shared);
            return Shared;
        }();
        ShareSupportArm(Support,Fitted);
    }
    auto* Match=Fitted.Find(Key);
    if(!Match&&Gun.Group==0)Match=Fitted.Find(TEXT("usp"));
    if(!Match||Match->Num()!=64*12||Weights.Num()!=Count*20)return false;
    const float* Wrist=Match->GetData()+16*12;
    if(Wrist[0]==0.f&&Wrist[1]==0.f&&Wrist[2]==0.f)return false;
    Pose=MoveTemp(*Match);
    return true;
}

bool ARidgeLobby::Sight(FName Key,FVector& Offset,FQuat& Rotation)
{
    if(const auto* Data=Axes(Key)){Offset=Data->Offset; Rotation=Data->Rotation;return true;}
    return false;
}
ARidgeLobby::ARidgeLobby()
{
    RootComponent=CreateDefaultSubobject<USceneComponent>(TEXT("Stage"));
    Body=CreateDefaultSubobject<UProceduralMeshComponent>(TEXT("Operator"));
    UniMesh=CreateDefaultSubobject<UProceduralMeshComponent>(TEXT("UniEquipment"));
    Item=CreateDefaultSubobject<USkeletalMeshComponent>(TEXT("Equipment"));
    Lens=CreateDefaultSubobject<USceneCaptureComponent2D>(TEXT("Portrait"));
    for(UPrimitiveComponent* Part:{static_cast<UPrimitiveComponent*>(Body.Get()),static_cast<UPrimitiveComponent*>(UniMesh.Get()),static_cast<UPrimitiveComponent*>(Item.Get())})
    {
        Part->SetupAttachment(RootComponent);
        Part->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Part->SetGenerateOverlapEvents(false);
        Part->SetLightingChannels(false,true,false);
    }
    Lens->SetupAttachment(RootComponent);
    Lens->bCaptureEveryFrame=false;
    Lens->bCaptureOnMovement=false;
    Lens->CaptureSource=ESceneCaptureSource::SCS_SceneColorHDR;
    Lens->PrimitiveRenderMode=ESceneCapturePrimitiveRenderMode::PRM_UseShowOnlyList;
    Lens->SetRelativeLocationAndRotation(FVector(0,500,88),FRotator(0,-90,0));
    Lens->FOVAngle=23.6f;
    Lens->ShowFlags.SetAtmosphere(false);
    Lens->ShowFlags.SetFog(false);
    Lens->ShowFlags.SetVolumetricFog(false);
    Lens->ShowFlags.SetMotionBlur(false);
    Lens->ShowFlags.SetSkyLighting(false);
    Lens->ShowFlags.SetBloom(false);
    Lens->ShowFlags.SetEyeAdaptation(false);
    auto Light=[&](FName Name,FVector Pos,FLinearColor Tint,float Power)
    {
        auto* L=CreateDefaultSubobject<UPointLightComponent>(Name);
        L->SetupAttachment(RootComponent);
        L->SetRelativeLocation(Pos);
        L->SetLightingChannels(false,true,false);
        L->SetLightColor(Tint);
        L->SetIntensityUnits(ELightUnits::Candelas);
        L->SetIntensity(Power);
        L->SetAttenuationRadius(540);
        L->SetSourceRadius(22);
        L->SetCastShadows(false);
    };
    Light(TEXT("Key"),FVector(-118,175,218),FLinearColor(1,.89,.77),45);
    Light(TEXT("Fill"),FVector(142,135,108),FLinearColor(.56,.72,1),25);
    Light(TEXT("Edge"),FVector(86,-94,220),FLinearColor(.56,.80,1),86);
    Light(TEXT("Rim"),FVector(-110,-60,85),FLinearColor(1,.58,.29),22);
}

bool ARidgeLobby::Open(ARidgePawn* OwnerPawn)
{
    Player=OwnerPawn;
    Kit=GetGameInstance()->GetSubsystem<URidgeLoadout>();
    SetActorLocation(FVector(0,0,150000));
    TArray<FString> Lines;
    FFileHelper::LoadFileToStringArray(Lines,*FileInLobby(TEXT("Roster.tsv")));
    for(auto& Row:Lines)
    {
        TArray<FString> Col;
        Row.ParseIntoArray(Col,TEXT("\t"),false);
        if(Col.Num()!=7)continue;
        if(Col[0]==Kit->Id)Selected=Roster.Num();
        Roster.Add(FRidgeProfile{Col[0],Col[1],Col[2],Col[3],Col[4],Col[5],Col[6]});
    }
    for(int B=0;B<2;++B)
    {
        FFileHelper::LoadFileToStringArray(Lines,*FileInLobby(FString::Printf(TEXT("Font%d.txt"),B)));
        for(int J=0;J<Lines.Num();++J)
        {
            FString Code,Size;
            if(Lines[J].Split(TEXT(" "),&Code,&Size))Fonts[B].Add(FCString::Atoi(*Code),FIntPoint(J,FCString::Atoi(*Size)));
        }
    }
    FFileHelper::LoadFileToStringArray(Contacts,*FileInLobby(TEXT("Contact.txt")));
    for(const auto& Gear:RidgeArmory())
        if(Gear.Group>0 && Gear.Group<6 && !Contacts.Contains(FRidgeHeritage::GripKey(Gear.Key).ToString().ToLower()))return false;
    TArray<uint8> Bytes;
    if(!Roster.Num() || !Fonts[1].Num() || !FFileHelper::LoadFileToArray(Bytes,*FileInLobby(TEXT("Idle.bin"))) || Bytes.Num()!=(2+Contacts.Num())*180*64*12*4)return false;
    Loop.SetNumUninitialized(Bytes.Num()/4);
    FMemory::Memcpy(Loop.GetData(),Bytes.GetData(),Bytes.Num());
    auto* Screen=NewObject<UTextureRenderTarget2D>(this);
    Screen->ClearColor=FLinearColor(0,0,0,1);
    Screen->InitCustomFormat(1536,1536,PF_FloatRGBA,true);
    Screen->UpdateResourceImmediate();
    Lens->TextureTarget=Screen;
    Lens->ShowOnlyComponent(Body);
    Lens->ShowOnlyComponent(Item);
    Lens->ShowOnlyComponent(UniMesh);
    auto* Base=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/CSCS/Lobby/M_Live"));
    if(!Base)return false;
    Matte=UMaterialInstanceDynamic::Create(Base,this);
    Matte->SetTextureParameterValue(TEXT("Feed"),Screen);
    ReadLobbyPoses(TEXT("AnRen"),SupportTemplate);
    for(const auto& Gun:RidgeArmory())
        if(Gun.Group>0 && Gun.Group<6 && !SupportTemplate.Contains(FRidgeHeritage::GripKey(Gun.Key)))
            UE_LOG(LogTemp,Warning,TEXT("Missing AnRen support pose for %s; using local grip"),*Gun.Key.ToString());
    Player->Lan.Open(*Player);
    Player->Lan.Stand=this;
    Player->LanFigure=Matte;
    Player->LanStudio=Image(TEXT("Studio.jpg"));
    if(Player->Lan.World.Revision)Kit->Id=Player->Lan.World.Owner;
    Selected=FMath::Max(0,Roster.IndexOfByPredicate([&](auto& R){return R.Id==Kit->Id&&Player->Lan.IsOpen(R.Id);}));
    FilterBy(0);
    Choose(Selected);
    ShowLoadout(-1);
    if(FParse::Param(FCommandLine::Get(),TEXT("LobbyTour")))Tour=0;
    UE_LOG(LogTemp,Display,TEXT("ROSTER %d operators"),Roster.Num());
    return true;
}

void ARidgeLobby::Choose(int Id)
{
    if(!Roster.IsValidIndex(Id)||(!Player->Lan.IsOpen(Roster[Id].Id)&&Tour<0))return;
    Ready=false;
    Selected=Id;
    const auto& Profile=Roster[Id];
    TArray<uint8> File;
    if(!FFileHelper::LoadFileToArray(File,*FileInLobby(Profile.Id+TEXT(".rig"))))return;
    FMemoryReader Stream(File);
    int32 Magic,N,Count;
    Stream<<Magic<<N<<Count;
    if(Magic!=7201 || N<=0 || N>500000 || Count<=0 || Count>3000000 || Count%3)return;
    auto Block=[&](TArray<uint8>& Dest)
    {
        int32 Size=0;Stream<<Size;
        if(Size<=0 || Size>Stream.TotalSize()-Stream.Tell())return false;
        Dest.SetNumUninitialized(Size);
        Stream.Serialize(Dest.GetData(),Size);
        return !Stream.IsError();
    };
    TArray<uint8> Data;
    Skin.SetNumUninitialized(N*68+Count*4);
    if(!Block(Data)||!FCompression::UncompressMemory(NAME_Zlib,Skin.GetData(),Skin.Num(),Data.GetData(),Data.Num()))return;
    auto* Surface=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/CSCS/Lobby/M_Operator"));
    if(!Surface)return;
    auto* Finish=UMaterialInstanceDynamic::Create(Surface,this);
    for(const TCHAR* Param:{TEXT("Albedo"),TEXT("Detail"),TEXT("Surface")})
    {
        if(!Block(Data))return;
        auto* Tex=FImageUtils::ImportBufferAsTexture2D(Data);
        if(!Tex)return;
        if(FCString::Strcmp(Param,TEXT("Albedo"))!=0){Tex->SRGB=false;Tex->UpdateResource();}
        Finish->SetTextureParameterValue(Param,Tex);
    }
    Triangles.SetNumUninitialized(Count);
    FMemory::Memcpy(Triangles.GetData(),Skin.GetData()+N*68,Count*4);
    for(int I:Triangles)if(I<0||I>=N)return;
    UV.SetNumUninitialized(N); Points.SetNumUninitialized(N);
    Normals.SetNumUninitialized(N);Tangents.SetNum(N);
    const float* Source=reinterpret_cast<const float*>(Skin.GetData());
    for(int I=0;I<N;++I)
    {
        UV[I]=FVector2D(Source[12*I+6],Source[12*I+7]);
        for(int K=0;K<4;++K)if(Skin[N*48+4*I+K]>=63)return;
    }
    Body->SetMaterial(0,Finish);
    ReadLobbyPoses(Profile.Id,GripPoses,N,Skin.GetData(),&GripWeights);
    ShareSupportArm(SupportTemplate,GripPoses);
    Kit->Id=Profile.Id;
    if(Tour<0&&!Player->Lan.World.InRaid())
    {
        Player->Lan.World.Account(Profile.Id);
        Player->Lan.Id=Profile.Id;
    }
    Kit->Hands=Profile.Hands;
    Ready=true;
    Turn=-10;
    Pose(true);
    UE_LOG(LogTemp,Display,TEXT("OPERATOR %s %d %s"),*Kit->Id,N,*Kit->Hands);
}

void ARidgeLobby::Arm(int Id)
{
    if(!RidgeArmory().IsValidIndex(Id))return;
    const auto& Gun=RidgeArmory()[Id];
    if(!RidgeEquipModel(Gun,Item,UniMesh,Uni,Basis))return;
    Kit->Slots[Gun.Slot]=Id;Kit->Active=Gun.Slot;Group=Gun.Group;
    WeaponPage=InGroup(Group).Find(Id)/4;
    UE_LOG(LogTemp,Display,TEXT("PREVIEW %s %s"),*Gun.Label,*GetNameSafe(Item->GetSkeletalMeshAsset()));
    Pose(false);
}

bool RidgeEquipModel(const FRidgeWeapon& Gun,USkeletalMeshComponent* Item,
    UProceduralMeshComponent* UniMesh,TSharedPtr<FUniView>& Uni,FQuat& Basis)
{
    USkeletalMesh* Mesh=nullptr;
    UAnimSequence* Anim=nullptr;
    Uni.Reset();
    UniMesh->ClearAllMeshSections();
    UniMesh->EmptyOverrideMaterials();
    const auto* Old=FRidgeHeritage::Find(Gun.Key);
    if(Old && (Old->IsRevival() || Old->IsFrontier()))
    {
        const FString Path=Old->Asset(!Old->IsFrontier());
        const FString Preview=Old->IsFrontier()?Old->Directory()+TEXT("TP_")+Gun.Key.ToString().ToLower():Path;
        Mesh=LoadObject<USkeletalMesh>(nullptr,*Preview);
        Anim=LoadObject<UAnimSequence>(nullptr,*(Path+TEXT("_Anim_RootRig_Hold")));
    }
    else if(Old)
    {
        Uni=MakeShared<FUniView>();
        if(!Uni->Load(UniMesh,Gun.Key,0)){Uni.Reset();return false;}
    }
    else if(Gun.Group>=6)
        Mesh=LoadObject<USkeletalMesh>(nullptr,*FString::Printf(TEXT("/Game/CSCS/Held/%s/SK_%s"),*Gun.Key.ToString(),*Gun.Key.ToString()));
    else
    {
        Mesh=URidgeActions::WeaponMesh(Gun.Key,true,true);
        Anim=URidgeActions::WeaponAction(Gun.Key,true,true,TEXT("idle"));
    }
    if(!Uni && (!Mesh || (!Anim && Gun.Group<6))){UE_LOG(LogTemp,Error,TEXT("Missing equipment model %s"),*Gun.Key.ToString());return false;}
    Item->SetVisibility(!Uni);UniMesh->SetVisibility(Uni.IsValid());
    if(Item->GetSkeletalMeshAsset())
        for(FName Bone:{FName(TEXT("Bone56")),FName(TEXT("Bone54"))})
            if(Item->GetBoneIndex(Bone)>=0 && Item->IsBoneHiddenByName(Bone))Item->UnHideBoneByName(Bone);
    Item->EmptyOverrideMaterials();
    Item->SetAnimationMode(EAnimationMode::AnimationCustomMode);
    Item->SetSkeletalMesh(Mesh);
    if(Anim)
    {
        Item->SetAnimationMode(EAnimationMode::AnimationSingleNode);
        Item->SetAnimation(Anim);
        Item->SetPosition(0,false);
        // Stowed attachments are parked off camera by the first-person animation.
        if(Gun.Key==TEXT("usp"))Item->HideBoneByName(TEXT("Bone56"),EPhysBodyOp::PBO_None);
        if(Gun.Key==TEXT("m3"))Item->HideBoneByName(TEXT("Bone54"),EPhysBodyOp::PBO_None);
        auto* Mask=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/CSCS/BareHands/M_GloveOff"));
        for(int I=0;I<Mesh->GetMaterials().Num();++I)
        {
            auto* M=Mesh->GetMaterials()[I].MaterialInterface.Get();
            if(M && (M->GetFName()==TEXT("M_70c6f22ebaf4b92530") ||
                M->GetFName()==TEXT("M_7041b57b270910baa3") || M->GetFName()==TEXT("M_377dbfaeaf9266ce7f") || M->GetFName()==TEXT("M_3c6e17794383aed688")))
                Item->SetMaterial(I,Mask);
        }
    }
    Item->SetRelativeScale3D(Anim?FVector(-1,1,1):FVector::OneVector);
    const auto* View=Axes(Gun.Key);
    Basis=View?View->Align:FQuat::Identity;
    return true;
}

#include "OperatorMotion.inl"
void ARidgeLobby::Pose(bool Init)
{
    if(!Ready)return;
    const FRidgeWeapon& Gun=RidgeArmory()[Observing&&ObserveGun>=0?ObserveGun:Kit->Slots[Kit->Active]];
    const int Stance=EmptyPose?0:Gun.Group>=6?1:Gun.Group==0?0:2+Contacts.IndexOfByKey(FRidgeHeritage::GripKey(Gun.Key).ToString().ToLower());
    const float* Bones=Loop.GetData()+(Stance*180+int(Age*30)%180)*64*12;
    // The hand-weapon contacts are rigid in chest space. Compose with the
    // breathing loop once per joint, before skinning the original vertices.
    float Posed[64*12];
    float Rest[64*12];
    if(ActionPalette)Bones=ActionPalette;
    else if(EmptyPose)
    {
        // Reflect the free arm in the chest plane. Preserve each mesh's skin weights.
        FMemory::Memcpy(Rest,Bones,sizeof(Rest));
        auto Mirror=[&](int To,int From){
            for(int R=0;R<3;++R)for(int C=0;C<4;++C)
                Rest[To*12+R*4+C]=Bones[From*12+R*4+C]*((R==0)!=(C==0)?-1.f:1.f);
        };
        for(int I=5;I<=8;++I)Mirror(I+8,I);
        // The two biceps, two forearm supports and elbow fold must all
        // follow the free arm. Leaving the helpers posed twists male sleeves.
        for(int I=21;I<=25;++I)Mirror(I+9,I);
        for(int I=42;I<=51;++I)Mirror(I+11,I);
        Bones=Rest;
    }
    else if(const auto* Fit=GripPoses.Find(FRidgeHeritage::GripKey(Gun.Key)))
    {
        const float* Chest=Bones+12;
        FMemory::Memcpy(Posed,Bones,sizeof(Posed));
        for(int B=0;B<64;++B)
        {
            const float* Local=Fit->GetData()+B*12;
            if(Local[0]==0 && Local[1]==0 && Local[2]==0)continue;
            for(int I=0;I<12;I+=4)
                for(int J=0;J<4;++J)
                    Posed[B*12+I+J]=Chest[I]*Local[J]+Chest[I+1]*Local[J+4]+Chest[I+2]*Local[J+8]+(J==3?Chest[I+3]:0.f);
        }
        Bones=Posed;
    }
    int N=Points.Num();
    const float* Src=reinterpret_cast<const float*>(Skin.GetData());
    const uint8* Joint=Bones==Posed && !GripWeights.IsEmpty()?GripWeights.GetData():Skin.GetData()+48*N;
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
    if(ActionPalette){Body->SetRelativeRotation(FRotator::ZeroRotator);return;}
    const float* G=Bones+63*12;
    auto Col=[&](int I){return FVector(G[I],G[I+4],G[I+8]);};
    FQuat Spin=FRotator(0,Turn,0).Quaternion();
    Body->SetRelativeRotation(Spin);
    FQuat R=Spin*FRotationMatrix::MakeFromXY(Col(0),Col(1)).ToQuat();
    FVector Pivot=Gun.Grip;
    if(Uni && Gun.Group>=6)Pivot=UniMesh->CalcBounds(FTransform::Identity).Origin;
    else if(Gun.Group>=6)
    {
        FBoxSphereBounds Box=Item->GetSkeletalMeshAsset()->GetBounds();
        Pivot=Box.Origin;
        if(Gun.Group==7)Pivot+=FVector(0,11,0);
    }
    if(Uni)UniMesh->SetRelativeLocationAndRotation(Spin.RotateVector(Col(3))-R.RotateVector(Pivot),R);
    else Item->SetRelativeLocationAndRotation(Spin.RotateVector(Col(3))-R.RotateVector(Pivot),R*Basis);
    if(!Observing)Lens->CaptureSceneDeferred();
}


void ARidgeLobby::FilterBy(int Mode)
{
    Filter=Mode;Choices.Reset();
    for(int I=0;I<Roster.Num();++I)
        if(Player->Lan.IsOpen(Roster[I].Id)&&(!Mode || (Roster[I].Hands==TEXT("male"))==(Mode==2)))Choices.Add(I);
    First=FMath::Max(0,Choices.Find(Selected))/4*4;
}
void ARidgeLobby::Page(int Offset)
{
    if(Panel==0)
    {
        const int Pages=FMath::DivideAndRoundUp(Choices.Num(),4);
        if(Pages)First=((First/4+Offset+Pages)%Pages)*4;
        for(auto It=Images.CreateIterator();It;++It)
            if(It.Key().EndsWith(TEXT(".jpg")) && It.Key()!=TEXT("Studio.jpg"))It.RemoveCurrent();
    }
    else if(Panel==1)
    {
        const int Pages=FMath::DivideAndRoundUp(InGroup(Group).Num(),4);
        if(Pages>1)WeaponPage=(WeaponPage+Offset+Pages)%Pages;
        else {Group=(Group+Offset+8)%8; WeaponPage=0;}
    }
}
FVector2D ARidgeLobby::Pointer() const
{
    auto* PC=Cast<APlayerController>(Player->GetController());
    float X,Y;
    if(PC && PC->GetMousePosition(X,Y))return (FVector2D(X,Y)-Origin)/UiScale;
    return FVector2D(-1,-1);
}
void ARidgeLobby::Press(){Click(Pointer());}
void ARidgeLobby::Click(FVector2D P)
{
    if(!Started||Player->Lan.Panel||Boarding)return;
    auto In=[&](int X,int Y,int W,int H){return P.X>=X && P.X<X+W && P.Y>=Y && P.Y<Y+H;};
    if(In(1490,959,350,83)){if(auto* PC=Cast<APlayerController>(Player->GetController()))PC->ConsoleCommand(TEXT("quit"));return;}
    if(In(1260,959,206,84)||In(960,22,229,79)){Player->Lan.Panel=6;return;}
    if(In(1190,22,229,79))
    {
        auto& L=Player->Lan;
        if(L.StashSkin.IsEmpty())L.StashSkin=L.World.Owner;
        L.StashPage=0;L.StashList=FMath::Max(0,L.World.Peers.IndexOfByPredicate([&](const FLanPeer& B){return B.Id==L.StashSkin;}))/12;
        L.Panel=L.StashPanel;return;
    }
    if(Player->Lan.World.InRaid())
    {
        if(In(890,959,342,84))Board();
        return;
    }
    if(In(635,959,228,84)){Pose(false);Player->Lan.SetLoadoutPage(false);return;}
    if(In(890,959,342,84)){Board();return;}

    for(int I=0;I<3;++I)if(In(500+I*230,22,229,79))
    {
        if(I==1&&!Player->Lan.Blocked)
        {
            Player->Lan.Panel=7;Player->Lan.Locker=false;
            Player->Lan.Offer=Player->Lan.FilterShop=Player->Lan.PageShop=0;return;
        }
        Panel=I;
        if(Panel==1)
        {
            const int Current=Kit->Slots[Kit->Active];
            Group=RidgeArmory()[Current].Group;
            WeaponPage=InGroup(Group).Find(Current)/4;
        }
        return;
    }
    if(Panel==0)
    {
        for(int I=0;I<3;++I)if(In(395+I*80,148,76,47)){FilterBy(I);return;}
        for(int I=0;I<4;++I)if(In(80,224+I*152,555,140) && Choices.IsValidIndex(First+I))
        {Choose(Choices[First+I]);return;}
        if(In(80,842,106,60)){Page(-1);return;}
        if(In(523,842,112,60)){Page(1);return;}
    }
    if(Panel==1)
    {
        for(int I=0;I<8;++I)if(In(80,230+I*79,153,70)){Group=I;WeaponPage=0;return;}
        const auto Ids=InGroup(Group);
        if(Ids.Num()>4)
        {
            if(In(349,143,71,60)){Page(-1);return;}
            if(In(528,143,71,60)){Page(1);return;}
        }
        for(int I=0;I<4 && Ids.IsValidIndex(WeaponPage*4+I);++I)
            if(In(252,230+I*159,427,147)){Arm(Ids[WeaponPage*4+I]);return;}
    }
    if(Panel==2)for(int I=0;I<3;++I)if(In(80,230+I*197,555,181)){Kit->Gear^=1<<I;return;}
    if(In(745,120,853,800)){Drag=true;LastX=P.X;}
}
void ARidgeLobby::Board()
{
    auto& W=Player->Lan.World;
    if(W.RestingOperator(Kit->Id))
    {
        const double Delay=W.WaitForRoster();
        if(Delay>0&&!W.InRaid())
        {
            W.Advance(Delay);
            if(!W.Save())Player->Lan.Blocked=true;
        }
        return;
    }
    if(Ready&&!Player->Lan.Blocked&&Player->Lan.IsOpen(Kit->Id))
    {
        Drag=false;
        Boarding=1;
    }
}
void ARidgeLobby::Advance(APlayerController* PC,float Delta)
{
    if(Boarding)
    {
        if(++Boarding>=4){Boarding=0;Enter();}
        return;
    }
    if(!Started)
    {
        StartMusic();
        PC->bShowMouseCursor=true;
        PC->SetInputMode(FInputModeGameAndUI().SetHideCursorDuringCapture(false).SetLockMouseToViewportBehavior(EMouseLockMode::DoNotLock));
        Started=true;
    }
    Age+=Delta;
    MusicTick();
    if(Tour>=0){TourFrame();if(!Player->Lobby)return;}
    auto Key=[&](const FKey& K){return PC->WasInputKeyJustPressed(K);};
    bool Overlay=Player->Lan.Panel!=0;
    Player->Lan.Update(*Player,*PC,Delta);
    if(Overlay)return;
    if(Player->Lan.Panel)return;
    if(Key(EKeys::Enter)){Board();return;}
    if(Key(EKeys::Tab)&&!Player->Lan.World.InRaid()&&!Player->Lan.Blocked)
    {Player->Lan.Panel=7;Player->Lan.Locker=false;Player->Lan.Offer=Player->Lan.FilterShop=Player->Lan.PageShop=0;return;}
    if(Key(EKeys::MouseScrollDown)||Key(EKeys::PageDown)||Key(EKeys::Right))Page(1);
    if(Key(EKeys::MouseScrollUp)||Key(EKeys::PageUp)||Key(EKeys::Left))Page(-1);
    if(Key(EKeys::RightMouseButton))Turn=-10;
    if(Drag && PC->IsInputKeyDown(EKeys::LeftMouseButton))
    {
        float X=Pointer().X;
        if(X>=0){Turn-=(X-LastX)*.34f;LastX=X;}
    }
    else Drag=false;
    if(Panel==0)
    {
        for(int Letter='A';Letter<='Z';++Letter)
        {
            const FKey K=FKey(FName(*FString::Chr(Letter)));
            if(!Key(K))continue;
            int Start=Choices.Find(Selected)+1;
            for(int I=0;I<Choices.Num();++I)
            {
                int J=(Start+I)%Choices.Num();
                if(Roster[Choices[J]].Id.StartsWith(FString::Chr(Letter)))
                {First=J/4*4;Choose(Choices[J]);break;}
            }
        }
    }
    SincePose+=Delta;
    if(SincePose>=1.f/30 || Drag){Pose(false);SincePose=0;}
}
void ARidgeLobby::ShowLoadout(int Index)
{
    if(!Ready||!Kit||!Lens||!Lens->TextureTarget)return;
    const int Previous=Kit->Active;
    int Saved[5];
    FMemory::Memcpy(Saved,Kit->Slots,sizeof(Saved));
    EmptyPose=Index<0;
    Arm(Index<0?1:Index);
    if(Index<0){Item->SetVisibility(false);UniMesh->SetVisibility(false);}
    Kit->Active=Previous;
    FMemory::Memcpy(Kit->Slots,Saved,sizeof(Saved));
    if(!Observing)Lens->CaptureSceneDeferred();
}

void ARidgeLobby::Enter()
{
    if(!Ready||!Player->Lan.World.CanDeploy(Kit->Id))return;
    if(Player->Lan.Blocked)return;
    Player->SurvivalLaunch=true;
    auto* PC=Cast<APlayerController>(Player->GetController());
    if(!PC)return;
    PC->bShowMouseCursor=false;
    PC->SetInputMode(FInputModeGameOnly());
    if(Player->SurvivalLaunch)
    {
        Player->LanFigure=Matte;
        Player->LanStudio=Image(TEXT("Studio.jpg"));
        Player->Lan.Stand=this;
        Body->SetVisibleInSceneCaptureOnly(true);
        Item->SetVisibleInSceneCaptureOnly(true);
        UniMesh->SetVisibleInSceneCaptureOnly(true);
        Turn=-10;
    }
    Player->Lobby=nullptr;
    Player->TourEnd=Tour>=0?1:0;
    Player->Deploy();
    if(!Player->Lan.Playing)Destroy();
}
#include "LobbyMusic.inl"
void ARidgeLobby::TourFrame()
{
    int F=Tour++;
    auto Snap=[](const FString& S){FScreenshotRequest::RequestScreenshot(S+TEXT(".png"),false,false);};
    if(FParse::Param(FCommandLine::Get(),TEXT("LobbyMovie")))
    {
        if(F==152)Click({200,448});
        if(F==206)Click({205,586});
        if(F==253)Click({204,736});
        if(F==308){Click({812,54});Click({133,244});Click({355,428});}
        if(F==375){Click({107,570});Click({345,263});}
        if(F==427){Click({115,495});Click({383,433});}
        if(F==496){Click({1046,58});Click({156,296});Click({172,702});}
        if(F>=74 && F<=151)Turn=-10+38*FMath::Sin((F-74)*PI/77.);
        if(F>=65)Player->LobbyFrame();
        if(F==549)Click({1683,990});
        return;
    }
    if(F==53)Turn=53;
    if(F==61)Snap(TEXT("Support"));
    if(F==64)Turn=-10;
    if(F==78)Snap(TEXT("AnRen"));
    if(F==82)Click({200,440});
    if(F==112)Snap(TEXT("Gign"));
    if(F==115)Click({240,591});
    if(F==145)Snap(TEXT("Gsg9"));
    if(F==149)Click({240,740});
    if(F==179)Snap(TEXT("Harper"));
    if(F==182){Page(14);Click({295,278});}
    if(F==207)Snap(TEXT("Extra"));
    if(F==210){Page(-15);Click({291,257});}
    if(F==229)Snap(TEXT("Last"));
    if(F==232){Page(1);Click({200,721});Click({810,57});}
    if(F>=237 && F<237+RidgeArmory().Num()*15)
    {
        int I=(F-237)/15;
        if((F-237)%15==0)Arm(I);
        if((F-237)%15==13)Snap(RidgeArmory()[I].Key.ToString());
    }
    if(F==493){Click({117,481});Click({325,427});}
    if(F==521)Snap(TEXT("Rifle"));
    if(F==525){Click({1050,53});Click({180,290});Click({180,726});}
    if(F==549)Snap(TEXT("Kit"));
    if(F==555)Click({1710,980});
}
UTexture2D* ARidgeLobby::Image(const FString& File)
{
    if(auto* Ptr=Images.Find(File))return Ptr->Get();
    if(File.EndsWith(TEXT(".jpg")) && File!=TEXT("Studio.jpg") && Images.Num()>35)
        for(auto It=Images.CreateIterator();It;++It)
            if(It.Key().EndsWith(TEXT(".jpg")) && It.Key()!=TEXT("Studio.jpg"))It.RemoveCurrent();
    TArray<uint8> Bytes;
    if(!FFileHelper::LoadFileToArray(Bytes,*FileInLobby(File)))return nullptr;
    auto* Tex=FImageUtils::ImportBufferAsTexture2D(Bytes);
    Images.Add(File,Tex);
    return Tex;
}
void ARidgeLobby::Paint(UCanvas* C)
{
    UiScale=FMath::Min(C->SizeX/1920.f,C->SizeY/1080.f);
    Origin=FVector2D((C->SizeX-1920*UiScale)/2,(C->SizeY-1080*UiScale)/2);
    auto Pt=[&](double X,double Y){return Origin+FVector2D(X,Y)*UiScale;};
    auto Size=[&](double X,double Y){return FVector2D(X,Y)*UiScale;};
    const auto Mouse=Pointer();
    auto Hot=[&](float X,float Y,float W,float H)
    {return Mouse.X>=X && Mouse.X<X+W && Mouse.Y>=Y && Mouse.Y<Y+H;};
    FLinearColor White(.91,.94,.98),Gold(1,.59,.16),Ash(.47,.60,.70),Ink(.004,.009,.017),Blue(.22,.85,.80);
    const FLinearColor Line(.49,.67,.82,.25),Slate(.018,.043,.068,.95),Hover(.06,.111,.154);
    auto Rect=[&](float X,float Y,float W,float H,FLinearColor Tint)
    {C->K2_DrawTexture(nullptr,Pt(X,Y),Size(W,H),FVector2D::ZeroVector,FVector2D(1,1),Tint);};
    auto Pic=[&](const FString& Name,float X,float Y,float W,float H,FLinearColor Tint=FLinearColor::White,float Top=0.f,float Slice=1.f)
    {
        if(auto* T=Image(Name))
            C->K2_DrawTexture(T,Pt(X,Y),Size(W,H),FVector2D(0,Top),FVector2D(1,Slice),Tint);
    };
    auto Txt=[&](const FString& S,float X,float Y,float H,FLinearColor Col,int Bold=0,float Spacing=0,float Max=999.f,float Anchor=0.f)
    {
        auto* T=Image(Bold?TEXT("Font1.png"):TEXT("Font0.png"));
        if(!T)return;
        float Length=0,Scale=H/44;
        for(auto Ch:S)if(auto* G=Fonts[Bold].Find(Ch))Length+=G->Y*Scale+Spacing;
        float Fit=FMath::Min(1.f,Max/FMath::Max(.1f,Length));Scale*=Fit;Spacing*=Fit;
        X-=Anchor*Length*Fit;
        for(auto Ch:S)
        {
            auto* G=Fonts[Bold].Find(Ch);
            if(!G)continue;
            if(Ch!=' ')C->K2_DrawTexture(T,Pt(X-5*Scale,Y-9*Scale),Size(56*Scale,60*Scale),
                FVector2D((G->X%36)*56/2048.,(G->X/36)*60/2048.),FVector2D(56/2048.,60/2048.),Col);
            X+=G->Y*Scale+Spacing;
        }
    };
    auto Stroke=[&](float X,float Y,float U,float V,float Width,FLinearColor Tint)
    {C->K2_DrawLine(Pt(X,Y),Pt(U,V),Width*UiScale,Tint);};
    auto Check=[&](float X,float Y)
    {Rect(X,Y,28,28,Gold);Stroke(X+6,Y+14,X+12,Y+20,3,Ink);Stroke(X+12,Y+20,X+23,Y+8,3,Ink);};
    auto Arrow=[&](float X,float Y,int D,FLinearColor Tint)
    {Stroke(X-8*D,Y-8,X,Y,2,Tint);Stroke(X-8*D,Y+8,X,Y,2,Tint);};
    auto Num=[](int V){return FString::Printf(TEXT("%02d"),V);};
    Rect(-Origin.X/UiScale,-Origin.Y/UiScale,C->SizeX/UiScale,C->SizeY/UiScale,Ink);
    Pic(TEXT("Studio.jpg"),0,0,1920,1080);
    if(Boarding)
    {
        Rect(0,0,1920,1080,FLinearColor(.002,.008,.014,.78));
        Txt(TEXT("LANWAN    /    LOADING"),560,474,32,White,1,3);
        Rect(560,550,800,8,Slate);
        Rect(560,550,Boarding*40,8,Blue);
        return;
    }
    const auto& Who=Roster[Selected];
    const auto& Gun=RidgeArmory()[Kit->Slots[Kit->Active]];
    Txt(Who.Id.ToUpper(),1192,285,204,FLinearColor(.8,.94,1,.065),1,10,950,.5);
    if(Ready)C->K2_DrawMaterial(Matte,Pt(768,86),Size(848,848),FVector2D::ZeroVector,FVector2D(1,1));
    else Txt(TEXT("载入失败"),1192,470,35,Gold,1,3,400,.5);
    Rect(0,0,1920,107,FLinearColor(.004,.01,.018,.85));
    Rect(0,106,1920,1,Line);
    Pic(TEXT("Ridge.png"),77,18,72,72,Gold);
    Txt(TEXT("RIDGE"),164,26,39,White,1,6);
    Txt(TEXT("OPERATIONS"),166,70,12,Gold,1,4);
    const TCHAR* Tabs[]={TEXT("角色选择"),TEXT("武器配置"),TEXT("战术装备")};
    for(int I=0;I<3;++I)
    {
        int X=500+I*230;
        bool On=Panel==I;
        if(On || Hot(X,22,229,79))Rect(X,0,229,106,FLinearColor(.92,.65,.20,On?.09f:.045f));
        Txt(Num(I+1),X+29,44,16,On?Gold:Ash,1,1);
        if(I==0)Txt(Tabs[I],X+70,36,27,On?Gold:White,On,4);
        if(On)Rect(X,103,229,4,Gold);
    }
    Rect(1598,49,8,8,Blue);
    Txt(TEXT("SYSTEM ONLINE"),1623,43,16,Blue,1,2);
    Rect(1796,35,1,36,Line);
    Txt(TEXT("01"),1815,40,21,White,1,2);
    if(!Panel)
    {
        Txt(TEXT("干员档案"),80,146,36,White,1,4);
        Txt(FString::Printf(TEXT("/  %03d"),Choices.Num()),275,160,21,Gold,1,1);
        const TCHAR* Labels[]={TEXT("全部"),TEXT("女"),TEXT("男")};
        for(int I=0;I<3;++I)
        {
            int X=395+I*80;bool On=Filter==I;
            Rect(X,148,76,47,On?Gold:Hot(X,148,76,47)?Hover:Slate);
            Txt(Labels[I],X+38,158,21,On?Ink:White,1,2,70,.5);
        }
        for(int I=0;I<4;++I)
        {
            if(!Choices.IsValidIndex(First+I))continue;
            int Id=Choices[First+I],Y=224+I*152;
            bool Active=Id==Selected;
            const auto& Person=Roster[Id];
            auto Edge=Active?Gold:Hot(80,Y,555,140)?White:Line;
            Rect(80,Y,555,140,Edge);
            Rect(82,Y+2,551,136,Ink);
            Pic(Person.Id+TEXT(".jpg"),294,Y+2,339,136,Active?White:FLinearColor(.73,.76,.8),.045f,.524f);
            Pic(TEXT("Shade.png"),165,Y+2,406,136);
            if(Active){Rect(80,Y,6,140,Gold);Check(605,Y+2);}
            Txt(Person.Id.ToUpper(),106,Y+18,15,Active?Gold:Ash,1,2,238);
            Txt(Person.Name,105,Y+49,31,White,1,1,250);
            Txt(Person.Job,107,Y+100,18,Ash,0,1,225);
        }
        for(int I=0;I<2;++I)
        {
            int X=I?523:80;
            Rect(X,842,112,56,Hot(X,842,112,56)?Hover:Slate);
            Arrow(X+(I?60:52),870,I?1:-1,White);
        }
        Txt(Num(First/4+1)+TEXT("   /   ")+Num(FMath::DivideAndRoundUp(Choices.Num(),4)),357,856,22,White,1,2,245,.5);

    }
    if(Panel==1)
    {
        Txt(TEXT("武器配置"),80,146,36,White,1,4);
        if(InGroup(Group).Num()<=4)Txt(TEXT("ARSENAL    /    ")+Num(RidgeArmory().Num()),675,163,16,Gold,1,3,300,1);
        const TCHAR* Groups[]={TEXT("手枪"),TEXT("霰弹枪"),TEXT("冲锋枪"),TEXT("步枪"),TEXT("狙击步枪"),TEXT("机关枪"),TEXT("手雷"),TEXT("近战")};
        for(int I=0;I<8;++I)
        {
            int Y=230+I*79;
            bool On=Group==I;
            Rect(80,Y,153,70,On?Gold:Hot(80,Y,153,70)?Hover:Slate);
            Txt(Groups[I],155,Y+21,21,On?Ink:White,1,2,146,.5);
        }
        const auto Ids=InGroup(Group);
        if(Ids.Num()>4)
        {
            for(int D:{-1,1})
            {
                const int X=D<0?349:528;
                Rect(X,143,71,60,Hot(X,143,71,60)?Hover:Slate);
                Arrow(X+35,173,D,White);
            }
            Txt(Num(WeaponPage+1)+TEXT(" / ")+Num(FMath::DivideAndRoundUp(Ids.Num(),4)),474,161,20,Gold,1,1,104,.5);
        }
        for(int I=WeaponPage*4;I<FMath::Min(Ids.Num(),WeaponPage*4+4);++I)
        {
            int Y=230+(I%4)*159;
            const auto& W=RidgeArmory()[Ids[I]];
            bool On=Kit->Slots[Kit->Active]==Ids[I];
            Rect(252,Y,427,147,On?Gold:Line);
            Rect(254,Y+2,423,143,Hot(252,Y,427,147)?Hover:Slate);
            Txt(W.Label,274,Y+15,22,On?Gold:White,1,2,300);
            Pic(TEXT("Icon_")+W.Key.ToString().ToLower()+TEXT(".png"),309,Y+49,310,83,On?Gold:Ash);
            if(On)Check(649,Y+2);
            else Txt(TEXT("0")+FString::FromInt(W.Slot+1),653,Y+18,15,Ash,1,1,50,1);
        }
        Txt(TEXT("主武器   /   ")+RidgeArmory()[Kit->Slots[0]].Label+TEXT("     +     ")+RidgeArmory()[Kit->Slots[1]].Label,80,886,20,Ash,1,1,610);
    }
    if(Panel==2)
    {
        Txt(TEXT("战术装备"),80,146,36,White,1,4);
        const TCHAR* Name[]={TEXT("防弹衣"),TEXT("头盔"),TEXT("夜视仪")};
        const TCHAR* En[]={TEXT("BODY ARMOR"),TEXT("BALLISTIC HELMET"),TEXT("NIGHT VISION")};
        const TCHAR* Info[]={TEXT("受到的伤害减少 30%"),TEXT("受到的伤害减少 15%"),TEXT("按 N 键开启或关闭绿色增亮视野")};
        for(int I=0;I<3;++I)
        {
            int Y=230+I*197;bool On=Kit->Gear&(1<<I);
            Rect(80,Y,555,181,On?Gold:Line);
            Rect(82,Y+2,551,177,Hot(80,Y,555,181)?Hover:Slate);
            Txt(Num(I+1)+TEXT("   /   ")+En[I],109,Y+20,16,On?Gold:Ash,1,2);
            Txt(Name[I],108,Y+60,35,White,1,2);
            Txt(Info[I],110,Y+126,19,Ash,0,1,501);
            if(On)Check(575,Y+67);else Txt(TEXT("+"),577,Y+58,39,Ash);
        }
    }
    Rect(1576,208,46,4,Gold);
    Txt(TEXT("OPERATOR     /     ")+FString::Printf(TEXT("%03d"),Selected+1),1576,232,15,Gold,1,2);
    Txt(Who.Name,1574,272,39,White,1,3,267);
    Txt(Who.Id.ToUpper(),1576,328,19,White,1,3,260);
    Txt(Who.Country+TEXT("    /    ")+Who.Height+TEXT(" CM"),1576,377,18,Ash,0,1,260);
    Txt(Who.Team,1576,410,18,Ash,0,1,260);
    Rect(1576,466,264,1,Line);
    Txt(TEXT("LOADOUT"),1576,500,16,Gold,1,3);
    if(Panel==1){Txt(Gun.Label,1576,539,28,White,1,1,268);
    Pic(TEXT("Icon_")+Gun.Key.ToString().ToLower()+TEXT(".png"),1576,586,248,66,White);}
    else Txt(TEXT("UNARMED"),1576,539,24,Ash,1,2,268);
    Txt(Who.Hands==TEXT("male")?TEXT("默认男式手套"):Who.Hands==TEXT("bare")?TEXT("专属裸手"):Who.Hands==TEXT("ember")?TEXT("专属红黑手套"):TEXT("默认女式手套"),1576,686,19,Ash,0,1);
    Rect(0,944,1920,136,FLinearColor(.003,.008,.013,.88));Rect(0,944,1920,1,Line);

}







void ARidgeLobby::Observe(bool Active,float Dt,int WeaponIndex)
{
    if(!Active)
    {
        SetActorTransform(StudioTransform);
        Turn=StudioTurn;
        for(UPrimitiveComponent* Part:{static_cast<UPrimitiveComponent*>(Body.Get()),static_cast<UPrimitiveComponent*>(Item.Get()),static_cast<UPrimitiveComponent*>(UniMesh.Get())})
        {
            Part->SetVisibleInSceneCaptureOnly(true);
            Part->SetLightingChannels(false,true,false);
        }
        Player->Lan.DisplaySlot=-2;
        Observing=false;
        return;
    }
    if(!Observing)
    {
        StudioTransform=GetActorTransform();StudioTurn=Turn;Turn=0;
        Observing=true;ObserveGun=WeaponIndex;
        ShowLoadout(WeaponIndex);
        for(UPrimitiveComponent* Part:{static_cast<UPrimitiveComponent*>(Body.Get()),static_cast<UPrimitiveComponent*>(Item.Get()),static_cast<UPrimitiveComponent*>(UniMesh.Get())})
        {
            Part->SetVisibleInSceneCaptureOnly(false);
            Part->SetLightingChannels(true,false,false);
        }
        SincePose=1;
    }
    Age+=Dt;SincePose+=Dt;
    if(SincePose>=1.f/30)
    {
        Pose(false);SincePose=0;
        float Bottom=1000;
        for(const auto& V:Points)Bottom=FMath::Min(Bottom,float(V.Z));
        FVector Feet=Player->GetActorLocation();
        Feet.Z-=Player->GetSimpleCollisionHalfHeight()+Bottom+2.;
        SetActorLocationAndRotation(Feet,FRotator(0,Player->GetActorRotation().Yaw-90,0));
    }
}
