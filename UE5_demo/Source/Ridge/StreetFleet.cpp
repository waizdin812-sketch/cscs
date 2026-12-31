#include "StreetFleet.h"
#include "Lanwan.h"
#include "Misc/Compression.h"
#include "Misc/FileHelper.h"
#include "Serialization/MemoryReader.h"
#include "Components/BoxComponent.h"
#include "Materials/MaterialInstanceDynamic.h"

bool FStreetFleet::Load(const FString& Source)
{
    TArray<uint8> Packed,Raw;
    if(!FFileHelper::LoadFileToArray(Packed,*Source)||Packed.Num()<12)return false;
    int32 Size=0;
    FMemory::Memcpy(&Size,Packed.GetData(),4);
    if(Size<12||Size>18*1024*1024)return false;
    Raw.SetNumUninitialized(Size);
    if(!FCompression::UncompressMemory(NAME_Zlib,Raw.GetData(),Size,Packed.GetData()+4,Packed.Num()-4))return false;
    FMemoryReader Data(Raw);
    int32 Version=0,Count=0;
    Data<<Version<<Count;
    if(Version!=13252||Count!=8)return false;
    for(auto& Model:Patterns)for(auto& P:Model)
    {
        float A[11]={};
        Data.Serialize(A,sizeof(A));
        for(float V:A)if(!FMath::IsFinite(V)||FMath::Abs(V)>3.f)return false;
        P.Hinge=FVector(A[0],A[1],A[2])*100.;
        P.Front=A[3]*100;P.Rear=A[4]*100;P.Track=A[5]*100;P.Radius=A[6]*100;
        P.Bonnet=A[7]*100;P.Tail=A[8]*100;P.Width=A[9]*100;P.Top=A[10]*100;
        if(P.Front<=0||P.Rear>=0||P.Track<55||P.Radius<18||P.Width<70||P.Top<100)return false;
        for(auto& Component:P.Parts)
        {
            int32 Sections=0;Data<<Sections;
            if(Data.IsError()||Sections<0||Sections>6)return false;
            for(int32 I=0;I<Sections;++I)
            {
                int32 Material=0,N=0,K=0;
                Data<<Material<<N<<K;
                if(Data.IsError()||N<=0||K<=0||N>90000||K>270000||K%3||
                   (Material!=9&&Material!=19&&Material!=12)||
                   int64(N)*44+int64(K)*4>Data.TotalSize()-Data.Tell())return false;
                auto& S=Component.AddDefaulted_GetRef();
                S.Material=Material;
                auto& Mesh=S.Mesh;
                Mesh.bEnableCollision=false;
                Mesh.ProcVertexBuffer.SetNum(N);
                for(int32 J=0;J<N;++J)
                {
                    float W[11];Data.Serialize(W,sizeof(W));
                    auto& V=Mesh.ProcVertexBuffer[J];
                    V.Position=FVector(W[0],W[1],W[2])*100.;
                    V.Normal=FVector(W[3],W[4],W[5]);
                    if(V.Position.ContainsNaN()||V.Position.GetAbsMax()>420.||V.Normal.ContainsNaN())return false;
                    V.UV0=FVector2D(W[9],W[10]);
                    V.UV1=V.UV2=V.UV3=FVector2D::ZeroVector;
                    V.Color=FLinearColor(W[6],W[7],W[8]).ToFColor(false);
                    const FVector Right=FMath::Abs(V.Normal.Z)<.86?FVector::UpVector:FVector::RightVector;
                    V.Tangent=FProcMeshTangent((Right^V.Normal).GetSafeNormal(),false);
                    Mesh.SectionLocalBox+=V.Position;
                    if(Material==9&&FMath::Abs(W[6]-.117f)<.0004f&&FMath::Abs(W[7]-.239f)<.0004f&&FMath::Abs(W[8]-.316f)<.0004f)
                        S.Painted.Add(J);
                }
                Mesh.ProcIndexBuffer.SetNumUninitialized(K);
                Data.Serialize(Mesh.ProcIndexBuffer.GetData(),4*K);
                for(auto J:Mesh.ProcIndexBuffer)if(J>=uint32(N))return false;
            }
        }
        if(P.Parts[0].IsEmpty())return false;
    }
    return Data.AtEnd()&&!Data.IsError();
}

void FStreetFleet::Assemble(AActor* Owner,const TArray<TObjectPtr<UMaterialInstanceDynamic>>& Palette,
    FIslandTraveller& Car,FRidgeVehicle& Gear,int32 Kind,int32 Resident,bool Near)const
{
    if(!Owner||Kind<0||Kind>=8||!Palette.IsValidIndex(19))return;
    const FPattern& Pattern=Patterns[Kind][Near?0:1];
    Gear.Detailed=Near;Gear.Radius=Pattern.Radius;Gear.Axles=Pattern.Front-Pattern.Rear;
    auto Part=[&](USceneComponent* Root=nullptr)
    {
        auto* Mesh=NewObject<UProceduralMeshComponent>(Owner);
        Mesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Mesh->SetCanEverAffectNavigation(false);
        if(Root)Mesh->SetupAttachment(Root);
        Mesh->SetCastShadow(!Root||Near);
        return Mesh;
    };
    // Detail changes replace mesh sections, never the car or its collider.
    auto* Body=Car.Vehicle.Get();
    if(Body)Body->ClearAllMeshSections();
    else Body=Part();
    Car.Vehicle=Body;
    static const FColor Colours[]={
        FColor(176,176,161),FColor(20,35,58),FColor(123,136,147),FColor(210,215,211),
        FColor(62,12,9),FColor(22,41,32),FColor(47,48,51),FColor(115,92,63),
        FColor(190,198,201),FColor(11,17,26),FColor(28,69,71),FColor(63,71,83)};
    const FColor Enamel=Kind==3?FColor(230,131,12):Kind==6?FColor(181,194,190):
        Colours[(uint32(Resident)*2654435761u>>8)%UE_ARRAY_COUNT(Colours)];
    auto Install=[&](UProceduralMeshComponent* Mesh,int32 Slot)
    {
        for(auto& Layer:Pattern.Parts[Slot])
        {
            const int32 Index=Mesh->GetNumSections();
            if(Layer.Painted.IsEmpty())Mesh->SetProcMeshSection(Index,Layer.Mesh);
            else
            {
                FProcMeshSection Copy=Layer.Mesh;
                for(int32 J:Layer.Painted)
                {
                    auto& V=Copy.ProcVertexBuffer[J];
                    const double Sill=FMath::Clamp((65.-V.Position.Z)/51.,0.,1.);
                    const double Wheel=FMath::Max(0.,1.-FMath::Min(FMath::Abs(V.Position.X-Pattern.Front+39.),
                        FMath::Abs(V.Position.X-Pattern.Rear+39.))/62.);
                    const float Film=float(Sill*(.088+.109*Wheel)*(Kind==5?1.72:.87));
                    V.Color=FMath::Lerp(Enamel.ReinterpretAsLinear(),FLinearColor(.156,.131,.09),Film).ToFColor(false);
                }
                Mesh->SetProcMeshSection(Index,Copy);
            }
            Mesh->SetMaterial(Index,Palette[Layer.Material].Get());
            if(Slot>=3){Gear.Signals[Slot-3]=Index;Mesh->SetMeshSectionVisible(Index,false);}
        }
    };
    Install(Body,0);
    if(Near)for(int J=3;J<8;++J)Install(Body,J);
    if(!Body->IsRegistered())Body->RegisterComponent();
    if(!Car.Hull.IsValid())
    {
        const auto& Shape=Patterns[Kind][0];
        auto* Hit=NewObject<UBoxComponent>(Owner);
        Hit->SetupAttachment(Body);
        Hit->InitBoxExtent(FVector((Shape.Tail+Shape.Bonnet)*.486,Shape.Width-3,Shape.Top*.487));
        Hit->SetRelativeLocation(FVector((Shape.Bonnet-Shape.Tail)*.5,0,Shape.Top*.51));
        Hit->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
        Hit->SetCollisionResponseToAllChannels(ECR_Ignore);
        Hit->SetCollisionResponseToChannel(ECC_Pawn,ECR_Block);
        Hit->SetCollisionResponseToChannel(ECC_Visibility,ECR_Block);
        Hit->SetGenerateOverlapEvents(false);
        Hit->SetCanEverAffectNavigation(false);
        Hit->RegisterComponent();
        Car.Hull=Hit;
    }
    if(!Near)return;
    auto* Door=Part(Body);
    Install(Door,1);
    Door->SetRelativeLocation(Pattern.Hinge);
    Door->RegisterComponent();
    Gear.Door=Door;
    for(int32 J=0;J<4;++J)
    {
        auto* Wheel=Part(Body);
        Install(Wheel,2);
        Wheel->SetRelativeLocation(FVector(J<2?Pattern.Front:Pattern.Rear,J%2?Pattern.Track:-Pattern.Track,Pattern.Radius));
        Wheel->SetRelativeRotation(FRotator(0,J%2?0:180,0));
        Wheel->RegisterComponent();Gear.Wheels[J]=Wheel;
    }
}

void FRidgeVehicle::SetMovement(UProceduralMeshComponent& Body,float Seconds,int32 Flags,float Open,bool Night)
{
    if(!Detailed)return;
    const FVector Here=Body.GetComponentLocation();
    const float Heading=Body.GetComponentRotation().Yaw;
    const double Step=(Here-Last)|Body.GetForwardVector();
    if(!Last.IsZero()&&FMath::Abs(Step)<425.)
    {
        const double Delta=FMath::DegreesToRadians(FMath::FindDeltaAngleDegrees(LastHeading,Heading));
        Angle=FMath::Fmod(Angle+float(FMath::RadiansToDegrees(Step/Radius)),360.f);
        const float Target=FMath::Abs(Step)>.62?FMath::Clamp(float(FMath::RadiansToDegrees(FMath::Atan(Axles*Delta/Step))),-34.f,34.f):0.f;
        Steer=FMath::FInterpTo(Steer,Target,Seconds,9.f);
    }
    Last=Here;LastHeading=Heading;
    for(int J=0;J<4;++J)if(auto* W=Wheels[J].Get())
        W->SetRelativeRotation(FRotator(J%2?Angle:-Angle,(J%2?0:180)+(J<2?Steer:0),0));
    if(Door.IsValid())Door->SetRelativeRotation(FRotator(0,Open*53.,0));
    const bool Light[]={!!(Flags&2),Night,!!(Flags&8),!!(Flags&4),!!(Flags&1)};
    for(int K=0;K<5;++K)if(Signals[K]>=0&&Body.IsMeshSectionVisible(Signals[K])!=Light[K])
        Body.SetMeshSectionVisible(Signals[K],Light[K]);
}
void FRidgeVehicle::Disassemble()
{
    if(Door.IsValid())Door->DestroyComponent();
    for(auto& W:Wheels)if(W.IsValid())W->DestroyComponent();
}
