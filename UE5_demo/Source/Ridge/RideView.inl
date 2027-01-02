// The passenger's surroundings. The street cars are modelled from outside, so
// their bodywork is hidden from the seat and this fitted cabin takes its place.
// Origin on the road under the middle of the car, X forward, Y right.
namespace RideCabin
{
void Build(UProceduralMeshComponent& Mesh,UMaterialInterface* Surface)
{
    using RidgeDrive::FShape;
    const FColor Leather(20,24,28),Dark(7,9,11),Trim(42,49,55),Cloth(46,43,40),Lining(88,86,80),Metal(118,132,139);
    FShape S;
    S.Block({-30,0,31},{128,86,2},Dark);
    for(int Side:{-1,1})
    {
        // Doors below the glass, with a sill, an armrest and a pull.
        S.Block({12,Side*88.,68},{58,3.5,31},Leather);
        S.Block({12,Side*86.,99.5},{58,5,1.6},Trim);
        S.Block({4,Side*82.,78},{30,5,3.2},Cloth);
        S.Block({30,Side*83.6,90},{7,1,1.5},Metal);
        S.Block({40,Side*84.,56},{13,1.2,9},Dark);
        S.Block({-104,Side*88.,68},{48,3.5,31},Leather);
        S.Block({-104,Side*86.,99.5},{48,5,1.6},Trim);
        S.Block({-104,Side*82.,78},{26,5,3.2},Cloth);
        S.Block({-50,Side*82.,133},{5.5,3.5,35},Lining,FRotator(0,0,-Side*9.).Quaternion());
        S.Block({-50,Side*87.,68},{6,4,33},Lining);
        S.Block({-160,Side*76.,132},{15,4,36},Lining,FRotator(24,0,-Side*9.).Quaternion());
        S.Block({-40,Side*76.,166},{112,5,4},Lining);
        // Front seats. The driver sits on the left one.
        S.Block({-6,Side*38.,55},{28,25,8},Cloth);
        S.Block({-6,Side*58.,57},{27,4,9.5},Leather);
        S.Block({-6,Side*18.,57},{27,4,9.5},Leather);
        S.Block({-39,Side*38.,89},{7,24,34},Cloth,FRotator(-9,0,0).Quaternion());
        S.Block({-46,Side*38.,132},{4.5,12,7.5},Leather);
        for(int K:{-1,1})S.Block({-45,Side*38.+K*5.,123},{.6,.6,6},Metal);
        // Sun visor, folded up.
        S.Block({53,Side*36.,163},{8,18,1.1},Lining);
    }
    S.Block({-45,0,171},{118,82,2.4},Lining);
    S.Block({66,0,168},{7,80,4.5},Lining);
    S.Block({-148,0,166},{9,78,6},Lining);
    S.Block({-128,0,56},{26,76,8},Cloth);
    S.Block({-157,0,90},{7,76,30},Cloth,FRotator(-12,0,0).Quaternion());
    S.Block({-176,0,117},{18,78,2},Dark);
    S.Block({16,0,58},{44,10,12},Leather);
    S.Block({-18,0,72},{20,9,3},Cloth);
    S.Block({34,0,77},{1.2,1.2,9},Metal);
    S.Block({34,0,87},{3,3,3.4},Dark);
    // Glove box, screen and the rear mirror.
    S.Block({75,38,87},{1.2,26,6.5},Trim);
    S.Block({73.6,38,91.5},{.5,4,.7},Metal);
    S.Block({72,0,95},{1.2,12,6},Dark);
    S.Block({58,0,157.5},{1.6,12.5,4},Dark);
    S.Block({56.2,0,157.5},{.3,11.6,3.3},Metal);
    S.Block({61,0,163},{1,1,4},Dark);
    S.Finish(Mesh,Surface);
}
}

void ARidgePawn::RideView()
{
    const auto* Ride=Lan.Riding();
    const bool Show=Lan.Playing&&Ride&&Ride->Cabin&&Health&&Island.IsValid();
    if(!Show)
    {
        if(RideRoom&&RideRoom->IsVisible())RideRoom->SetVisibility(false,true);
        return;
    }
    if(!RideRoom)
    {
        auto* Finish=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Cape/M_Graphite.M_Graphite"));
        if(!Finish)return;
        RideRoom=NewObject<UProceduralMeshComponent>(this);
        RideDash=NewObject<UProceduralMeshComponent>(this);
        RideRim=NewObject<UProceduralMeshComponent>(this);
        RideDash->SetupAttachment(RideRoom);RideRim->SetupAttachment(RideDash);
        for(auto* Part:{RideRoom.Get(),RideDash.Get(),RideRim.Get()})
        {
            Part->SetCollisionEnabled(ECollisionEnabled::NoCollision);
            Part->SetOnlyOwnerSee(true);
            Part->SetCastShadow(false);
            Part->SetBoundsScale(6);
            Part->RegisterComponent();
        }
        RideRoom->SetUsingAbsoluteLocation(true);RideRoom->SetUsingAbsoluteRotation(true);
        RideCabin::Build(*RideRoom,Finish);
        RidgeDrive::Build(*RideDash,*RideRim,Finish);
        RideDash->SetRelativeLocation(FVector(12,0,122));
        auto* Lamp=NewObject<UPointLightComponent>(this);
        Lamp->SetupAttachment(RideRoom);
        Lamp->SetRelativeLocation(FVector(-8,0,158));
        Lamp->SetCastShadows(false);
        Lamp->SetAttenuationRadius(210);
        Lamp->SetSourceRadius(9);
        Lamp->SetLightColor(FLinearColor(1.f,.93f,.82f));
        Lamp->SetIntensity(60);
        Lamp->RegisterComponent();
    }
    const FRotator VehicleFrame(Ride->Pitch,Ride->Yaw,Ride->Bank);
    RideRoom->SetWorldLocationAndRotation(Ride->At+VehicleFrame.RotateVector(FVector(0.,0.,Ride->SeatLift)),VehicleFrame);
    // The rim is built about the driver's own seat.
    RideRim->SetRelativeLocationAndRotation(FVector(54,-38,-24),
        FRotator(-12,0,0).Quaternion()*FQuat(FVector::ForwardVector,-FMath::DegreesToRadians(FMath::Clamp(Ride->Steer*5.,-150.,150.))));
    if(!RideRoom->IsVisible())RideRoom->SetVisibility(true,true);
}
