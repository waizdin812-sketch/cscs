#pragma once

// The city navigation raster ends before the outer roads. For a stopped
// through car, check both wheel tracks, body clearance and opposing traffic
// directly on the same deck. Do this only when the front driver has waited.
namespace StreetYield
{
static bool PassingSpace(const FLanwan& Town,const ARidgePawn& PlayerPawn,
                         const FIslandTraveller& Driver,const IslandTransit::FSchedule& Plan,
                         const FPreview& Path,const FRoadBlock& Obstacle,
                         const FCollisionQueryParams& GroundQuery,double& Across,double& Run)
{
    const auto& Frame=Plan.Now;
    const auto Block=Path.At(Frame,Obstacle.At);
    const bool Rolling=Block.Ahead>=PassStart-20.;
    const double Distance=FMath::Max(990.,Block.Ahead+623.)+(Rolling?LaneChange:0.);
    if(Block.Ahead<0.||Distance+252.>Path.Length||FMath::Abs(Frame.Side)>12.)return false;
    auto* Scene=PlayerPawn.GetWorld();
    if(!Scene)return false;
    const auto* Passenger=Town.Riding();
    double Options[2];
    Sides(Frame.Side+Block.Across,Obstacle.Half,Options);
    for(double Side:Options)
    {
        if(FMath::Abs(Side)>MaxShift)continue;
        const double Lateral=Side-Frame.Side;
        // Check the entire lane change before committing. In a slow urban
        // queue the vehicle can already be too close for a full approach.
        auto Close=[&](FVector At,double Radius,double Advance)
        {
            const auto Seen=Path.At(Frame,At);
            if(FMath::Abs(Seen.Above)>184.||Seen.Ahead< -Radius-300.||Seen.Ahead>Distance+Radius+Advance)return false;
            return FMath::Abs(Seen.Across-Lateral)<Radius+112.;
        };
        if((!Passenger||Passenger->Plan!=Driver.Service)&&Close(PlayerPawn.GetActorLocation(),42.,300.))continue;
        if(Close(Town.World.CarPos,106.,490.))continue;
        bool Clear=true;
        for(const auto& Body:Town.Locals)
            if(Body.Key!=Plan.Key&&Close(Body.Feet,34.,286.)){Clear=false;break;}
        if(!Clear)continue;
        for(const auto& Unit:Town.Units)
            if(Unit.Car.Vehicle.IsValid()&&Close(Unit.Car.Feet,110.,1700.)){Clear=false;break;}
        if(!Clear)continue;
        for(const auto& Pair:Town.LocalCars)
        {
            const auto& Car=Pair.Value;
            const auto* Body=Car.Hull.Get();
            if(!Body)continue;
            const FVector Box=Body->GetScaledBoxExtent();
            const FVector At=Body->GetComponentLocation()-Body->GetUpVector()*Box.Z;
            const auto Sight=Path.At(Frame,At);
            const FVector Forward=Body->GetForwardVector();
            const double Facing=Sight.Heading|Forward;
            const double Width=FMath::Abs(Facing)*Box.Y/.95+
                FMath::Abs(Forward.X*Sight.Heading.Y-Forward.Y*Sight.Heading.X)*Box.X/.96;
            const double Advance=Car.OnRoad?(Facing*Car.Advance<0.?7800.:1770.):465.;
            if(Close(At,Width,Advance)){Clear=false;break;}
        }
        if(!Clear)continue;
        for(int32 Index:Town.LocalTraffic)
        {
            const auto& Peer=Town.Travellers[Index];
            if(&Peer==&Driver)continue;
            if(Peer.Figure&&Close(Peer.Feet,36.,292.)){Clear=false;break;}
            if(!Peer.Vehicle.IsValid()||Index==Obstacle.Who)continue;
            const FVector At=Peer.Vehicle->GetComponentLocation();
            const auto Seen=Path.At(Frame,At);
            const double Facing=Seen.Heading|Peer.Vehicle->GetForwardVector();
            // Do not borrow the opposing lane with traffic approaching.
            const double Advance=Peer.Parked?420.:Facing<-.55?8200.:1670.;
            if(Close(At,FMath::Abs(Facing)>.93?108.:251.,Advance)){Clear=false;break;}
        }
        if(!Clear)continue;
        for(double Along=-196.;Along<=Distance+250.;Along+=98.)
        {
            FVector Point,Forward;
            const double Ratio=Rolling?PassFraction(FMath::Min(Along,Distance-Along)):1.;
            if(!Path.Sample(Along,Lateral*Ratio,Point,Forward)||(Frame.Step|Forward)<.82)
            {Clear=false;break;}
            const FVector Right(-Forward.Y,Forward.X,0.);
            for(double Track:{-87.,87.})
            {
                const FVector Tyre=Point+Right*Track;
                FHitResult Floor;
                if(!Scene->LineTraceSingleByChannel(Floor,Tyre+FVector(0,0,62),Tyre-FVector(0,0,65),
                                                     ECC_Pawn,GroundQuery)||
                   Floor.ImpactNormal.Z<.90||FMath::Abs(Floor.ImpactPoint.Z-Tyre.Z)>19.)
                {Clear=false;break;}
            }
            if(!Clear)break;
            const FVector Centre=Point+FVector(0,0,142);
            if(Scene->OverlapBlockingTestByChannel(Centre,Forward.Rotation().Quaternion(),ECC_Pawn,
                    FCollisionShape::MakeBox(FVector(53,106,115)),GroundQuery))
            {Clear=false;break;}
        }
        if(!Clear)continue;
        Across=Side;
        Run=Distance;
        return true;
    }
    return false;
}
}
