// Connect a reachable landing to a verified outdoor cell. Account for
// doors added to the original porches and the flight above a shop.
if(P.Island.IsValid())
{
    for(const auto& Porch:P.Island->VillagePorches)
    {
        const V D(Porch.Sill);
        const double Distance=(D-Here).Size();
        if(Distance>=Best||Distance>1250.)continue;
        const double Level=Start.Z-Porch.Sill.Z-Walk.Half;
        if(Level< -85.||Level>435.)continue;
        const V Approach=D-Porch.Outward*95.;
        const int Inner=Cell(Approach);
        if(!Roof.IsValidIndex(Inner)||!Roof[Inner])continue;

        FVector Stop,Landing=Start;
        V Marker=D;
        if(Level>85.)
        {
            if(Porch.Upper.Z<=Porch.Lower.Z)continue;
            const FVector Lift(0,0,Walk.Half+2.);
            const V Top(Porch.Upper),Bottom(Porch.Lower);
            const V Flight=Bottom-Top;
            const double Along=FMath::Clamp(((Here-Top)|Flight)/FMath::Max(1.,Flight.SizeSquared()),0.,1.);
            const bool OnStairs=(Here-Top-Flight*Along).Size()<65.;
            if(!OnStairs&&!Walk.Leg(Start,Top,Stop))
            {
                // A straight segment can cut through the guard rail at its returned end.
                // Align with the top landing before approaching the stair transversely.
                const V Turn=Here-Flight*((Here-Top)|Flight)/FMath::Max(1.,Flight.SizeSquared());
                FVector Corner;
                const bool Clear=Walk.Leg(Start,Turn,Corner)&&Walk.Leg(Corner,Top,Stop);
                if(!Clear&&Walk.Detour(Start,Top).IsEmpty())continue;
            }
            if(!Walk.Leg(OnStairs?Start:Porch.Upper+Lift,Bottom,Landing))continue;
            Marker=OnStairs?Bottom:Top;
        }
        if(!Walk.Leg(Landing,Approach,Stop)&&Walk.Detour(Landing,Approach).IsEmpty())continue;
        const FVector Foot(Approach,Porch.Sill.Z+Walk.Half+2.);
        Lan::FWalkProbe ThroughPorch(P);
        for(TActorIterator<ARidgeDoor> It(P.GetWorld());It;++It)
            if(It->ActorHasTag(TEXT("StreetLeaf"))&&FVector::DistSquared(Porch.Sill,It->GetActorLocation())<180.*180.)
                ThroughPorch.Query.AddIgnoredActor(*It);
        for(double Len:{165.,235.,305.})
        {
            const int Index=Cell(D+Porch.Outward*Len);
            if(!Cost->IsValidIndex(Index)||!(*Cost)[Index]||Roof[Index])continue;
            if(!ThroughPorch.Leg(Foot,Lan::Point(Index),Stop))continue;
            Best=Distance;Door=Marker;Outside=Lan::Point(Index);
            break;
        }
    }
}
