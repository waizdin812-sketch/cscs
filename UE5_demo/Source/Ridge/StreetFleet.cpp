#include "StreetFleet.h"
#include "StreetContact.h"
#include "RidgeIsland.h"
#include "Engine/World.h"
#include "Lanwan.h"
#include "Misc/Compression.h"
#include "Misc/FileHelper.h"
#include "Serialization/MemoryReader.h"
#include "Components/BoxComponent.h"
#include "Components/SpotLightComponent.h"
#include "Materials/MaterialInstanceDynamic.h"

namespace
{
// Press the same plate into the two number plate wells. The carrier is
// part of the detailed body, so signalling, opening a door, or swapping
// wheel detail never changes the number. No texture asset per driver.
void StampStreetNumber(FProcMeshSection& Shell,const FStreetFleet::FPattern& Pattern,int32 CarSlot)
{
    constexpr uint8 Digits[10]={0x3f,0x06,0x5b,0x4f,0x66,0x6d,0x7d,0x07,0x7f,0x6f};
    const FColor Ink(12,26,38),Ivory(227,221,184),Sea(11,98,115),Sun(211,134,31);
    for(int32 Side:{-1,1})
    {
        const FVector Normal(Side,0.,0.),Across(0.,-Side,0.);
        const FVector Base(Side>0?Pattern.Bonnet+7.24:-Pattern.Tail-7.24,0.,Side>0?44.6:48.5);
        auto Block=[&](double X,double Z,double Width,double Height,double Lift,const FColor& Dye)
        {
            const uint32 Start=uint32(Shell.ProcVertexBuffer.Num());
            for(int32 Corner=0;Corner<4;++Corner)
            {
                const double U=(Corner==1||Corner==2)?.5:-.5;
                const double V=Corner>=2?.5:-.5;
                auto& Vertex=Shell.ProcVertexBuffer.AddDefaulted_GetRef();
                Vertex.Position=Base+Normal*Lift+Across*(X+U*Width)+FVector(0.,0.,Z+V*Height);
                Vertex.Color=Dye;
                Vertex.Normal=Normal;
                Vertex.Tangent=FProcMeshTangent(Across,false);
                Vertex.UV0=FVector2D(U+.5,V+.5);
                Vertex.UV1=Vertex.UV2=Vertex.UV3=FVector2D::ZeroVector;
                Shell.SectionLocalBox+=Vertex.Position;
            }
            for(uint32 At:{0u,1u,2u,0u,2u,3u})Shell.ProcIndexBuffer.Add(Start+At);
        };
        Block(0.,0.,44.6,11.94,0.,Ivory);
        Block(-19.24,0.,5.6,11.91,.07,Sea);
        Block(-19.24,1.32,2.37,2.37,.14,Sun);
        Block(-19.24,-1.71,3.68,.86,.14,Ivory);
        uint32 Number=uint32(CarSlot);
        for(int32 Column=0;Column<5;++Column)
        {
            const uint8 Glyph=Digits[Number%10u];
            Number/=10u;
            const double X=17.5-Column*7.45;
            for(int32 Bar=0;Bar<7;++Bar)if(Glyph&(1u<<Bar))
            {
                if(Bar==0||Bar==3||Bar==6)
                    Block(X,Bar==0?3.93:Bar==3?-3.93:0.,4.76,.93,.09,Ink);
                else
                    Block(X+(Bar<=2?1.96:-1.96),Bar==1||Bar==5?1.97:-1.97,.93,3.62,.09,Ink);
            }
        }
    }
}
}

bool FStreetFleet::Load(const FString& Source,bool Touring)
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
    if(Version!=(Touring?18363:13252)||Count!=8)return false;
    for(auto& Model:Patterns)for(auto& P:Model)
    {
        float A[11]={};
        Data.Serialize(A,sizeof(A));
        for(float V:A)if(!FMath::IsFinite(V)||FMath::Abs(V)>3.f)return false;
        if(Touring)
        {
            Data<<P.SeatLift;
            if(Data.IsError()||!FMath::IsFinite(P.SeatLift)||P.SeatLift<0.f||P.SeatLift>32.f)return false;
        }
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
                    {
                        S.Painted.Add(J);
                        // This channel follows the turning panel. Rain and
                        // snow are sampled separately in world coordinates.
                        if(Touring)V.UV1=FVector2D(1.,V.Position.Z*.01);
                    }
                }
                Mesh.ProcIndexBuffer.SetNumUninitialized(K);
                Data.Serialize(Mesh.ProcIndexBuffer.GetData(),4*K);
                for(auto J:Mesh.ProcIndexBuffer)if(J>=uint32(N))return false;
            }
        }
        if(P.Parts[0].IsEmpty())return false;
    }
    for(const auto& Pair:Patterns)if(Pair[0].SeatLift!=Pair[1].SeatLift)return false;
    TouringFleet=Touring;
    return Data.AtEnd()&&!Data.IsError();
}

void FStreetFleet::Assemble(AActor* Owner,const TArray<TObjectPtr<UMaterialInstanceDynamic>>& Palette,
    FIslandTraveller& Car,FRidgeVehicle& Gear,int32 Kind,int32 Resident,bool Near)const
{
    if(!Owner||Kind<0||Kind>=8||!Palette.IsValidIndex(19))return;
    const FPattern& Pattern=Patterns[Kind][Near?0:1];
    Gear.Detailed=Near;Gear.Radius=Pattern.Radius;Gear.Axles=Pattern.Front-Pattern.Rear;
    Gear.ForeAxle=Pattern.Front;Gear.HalfTrack=Pattern.Track;
    Gear.Touring=TouringFleet;
    Gear.SeatLift=Pattern.SeatLift;
    Gear.DriverHinge=Pattern.Hinge;
    Gear.DriverStyle=Kind;
    if(Near)
    {
        // Include only the forward lenses of the running-light circuit.
        // The same circuit can also light up number plates and tail lamps.
        FBox Lens(ForceInit);
        for(const auto& LightLayer:Pattern.Parts[4])
            for(const auto& Vertex:LightLayer.Mesh.ProcVertexBuffer)
            {
                const FVector& P=Vertex.Position;
                if(P.X>Pattern.Bonnet-9.&&P.Y>Pattern.Width*.22)Lens+=P;
            }
        Gear.Headlight=Lens.IsValid?Lens.GetCenter():FVector(Pattern.Bonnet,Pattern.Width*.64,68.);
        Gear.Headlight.X=Pattern.Bonnet+9.;
    }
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
    // Stable across streaming, both mesh ranges and every leg of a day.
    const uint32 TintKey=uint32(Resident)*2654435761u>>8;
    const FColor Enamel=Kind==3?FColor(230,131,12):Kind==6?FColor(181,194,190):
        Colours[TintKey%UE_ARRAY_COUNT(Colours)];
    static const FColor TourColours[]={
        FColor(19,62,74),FColor(149,34,20),FColor(113,166,178),FColor(31,66,41),
        FColor(165,115,71),FColor(32,44,76),FColor(230,218,189),FColor(187,135,37),
        FColor(51,93,125),FColor(123,142,154),FColor(76,20,41),FColor(68,77,71),
        FColor(25,29,34),FColor(34,89,77),FColor(185,190,201),FColor(217,223,218),
        FColor(95,132,73),FColor(59,42,30),FColor(175,54,32),FColor(54,64,93)};
    auto* Coat=CoachFinish.Get();
    const FColor Pigment=Coat&&Kind!=3&&Kind!=6?TourColours[TintKey%UE_ARRAY_COUNT(TourColours)]:Enamel;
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
                    V.Color=FMath::Lerp(Pigment.ReinterpretAsLinear(),FLinearColor(.156,.131,.09),
                        Coat?Film*.43f:Film).ToFColor(false);
                }
                if(Near&&Slot==0&&Layer.Material==9&&Car.Index>=0&&Car.Index<100000)
                    StampStreetNumber(Copy,Pattern,Car.Index);
                Mesh->SetProcMeshSection(Index,Copy);
            }
            Mesh->SetMaterial(Index,Coat&&Layer.Material==9?Coat:Palette[Layer.Material].Get());
            if(Slot>=3){Gear.Signals[Slot-3]=Index;Mesh->SetMeshSectionVisible(Index,false);}
        }
    };
    Install(Body,0);
    // Touring cars retain their five signal circuits at bridge distances.
    // The low-detail city patterns have empty slots and cost nothing here.
    for(int J=3;J<8;++J)Install(Body,J);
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

void FRidgeVehicle::FollowRoad(UWorld& Scene,const FCollisionQueryParams& Query,FVector& Centre,FRotator& Pose,
                               const USceneComponent& Body,float Seconds,double Weight)
{
    // A lowered drive can be completely between the axles. Sampling only
    // the centre there used to throw the whole car down by one kerb.
    StreetContact::FPatch Surface;
    auto Probe=[&](const FVector& Foot,double& Height)
    {
        FHitResult Ground;
        const FVector Up(0.,0.,43.);
        if(!Scene.LineTraceSingleByChannel(Ground,Foot+Up,Foot-Up,ECC_Pawn,Query)||
           Ground.ImpactNormal.Z<.75||ARidgeIsland::VehicleRoof(Ground))return false;
        Height=Ground.ImpactPoint.Z+.81;
        return true;
    };
    const bool Supported=Weight>0.&&Surface.Measure(Centre,Pose,ForeAxle,double(ForeAxle)-Axles,HalfTrack,Probe);
    if(Supported)
    {
        Centre.Z+=Weight*Surface.Lift;
        Pose.Pitch+=Weight*Surface.Pitch;
        Pose.Roll+=Weight*Surface.Roll;
        if(HasSupport&&Seconds>0.f&&Seconds<.18f)
        {
            const FVector Previous=Body.GetComponentLocation();
            const FVector Travel=Centre-Previous;
            const double Run=Travel.Size2D();
            if(Run<220.&&FMath::Abs(Travel.Z)<65.)
            {
                // Dampen a step under one corner. Predict the height over
                // this frame's travel so a steady incline has no lag.
                const FVector Normal=Body.GetUpVector();
                const FRotator Prior=Body.GetComponentRotation();
                const double Lag=FMath::Exp(-FMath::Max(18.*double(Seconds),Run/37.))*Weight;
                Centre.Z-=FMath::Clamp(Lag*(Travel|Normal)/FMath::Max(.7,Normal.Z),-2.2,2.2);
                Pose.Pitch+=FMath::Clamp(Lag*(Prior.Pitch-Pose.Pitch),-.91,.91);
                Pose.Roll+=FMath::Clamp(Lag*(Prior.Roll-Pose.Roll),-.85,.85);
            }
        }
    }
    if(Detailed&&(Supported||HasSupport))
    {
        const FQuat Facing=Pose.Quaternion();
        for(int32 I=0;I<4;++I)if(auto* Hub=Wheels[I].Get())
        {
            FVector Offset=Hub->GetRelativeLocation();
            Offset.Z=Radius+(Supported?Surface.Travel(I,Centre,Facing)*Weight:0.);
            if(FMath::Abs(Offset.Z-Hub->GetRelativeLocation().Z)>.035)Hub->SetRelativeLocation(Offset);
        }
    }
    HasSupport=Supported;
}

void FRidgeVehicle::SetMovement(UProceduralMeshComponent& Body,float Seconds,int32 Flags,float Open,bool Night,double Distance)
{
    const bool Light[]={!!(Flags&2),Night,!!(Flags&8),!!(Flags&4),!!(Flags&1)};
    for(int K=0;K<5;++K)if(Signals[K]>=0&&Body.IsMeshSectionVisible(Signals[K])!=Light[K])
        Body.SetMeshSectionVisible(Signals[K],Light[K]);
    if(!Detailed)return;
    // Let the two dipped beams meet ahead of the bumper. Keep road
    // markings, texture and the traffic beyond the car visible in fog.
    const float Fade=Night?float(FMath::Clamp((2810.-Distance)/870.,0.,1.)):0.f;
    for(int32 Side=0;Side<2;++Side)
    {
        auto& Slot=LowBeam[Side];
        if(Fade>0.f&&!Slot.IsValid()&&Body.GetOwner())
        {
            FVector Centre=Headlight;
            Centre.Y*=Side?1.:-1.;
            auto* Beam=NewObject<USpotLightComponent>(Body.GetOwner());
            Beam->SetupAttachment(&Body);
            Beam->SetMobility(EComponentMobility::Movable);
            Beam->SetRelativeLocationAndRotation(Centre,FRotator(Side?-4.8:-4.,Side?2.1:-1.,0.));
            Beam->SetCastShadows(false);
            Beam->SetIntensityUnits(ELightUnits::Candelas);
            Beam->SetAttenuationRadius(2580.f);
            Beam->SetInnerConeAngle(4.f);
            Beam->SetOuterConeAngle(Side?19.f:16.f);
            Beam->SetSourceRadius(5.f);
            Beam->SetVolumetricScatteringIntensity(.071f);
            Beam->SetSpecularScale(.23f);
            Beam->SetLightColor(FLinearColor(1.f,.925f,.805f));
            Beam->SetIntensity(37.f*Fade);
            Beam->RegisterComponent();
            Slot=Beam;
        }
        if(auto* ActiveBeam=Slot.Get())
        {
            if(ActiveBeam->IsVisible()!=(Fade>0.f))ActiveBeam->SetVisibility(Fade>0.f);
            if(Fade>0.f)ActiveBeam->SetIntensity(37.f*Fade);
        }
    }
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
    if(Door.IsValid())Door->SetRelativeRotation(FRotator(0.,Open*(Touring?IslandActions::FDriverDoor::Angle:53.),0.));
}
void FRidgeVehicle::Disassemble()
{
    for(auto& Slot:LowBeam)if(auto* Beam=Slot.Get())Beam->DestroyComponent();
    if(Door.IsValid())Door->DestroyComponent();
    for(auto& W:Wheels)if(W.IsValid())W->DestroyComponent();
}
