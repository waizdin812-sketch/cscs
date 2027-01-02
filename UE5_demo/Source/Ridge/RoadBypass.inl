#pragma once
// Shared by timetabled cars, responding units and the older road traffic.
namespace OnTheWay
{
static void Route(const FLanwan& L,FNeighbourBody& Body,FVector2D From,FVector2D To,int& Budget);
static bool Footing(UWorld* Scene,const FVector& At,double Rise,double Drop,
                    const FCollisionQueryParams& Probe,FHitResult& Floor,bool Measured,
                    ECollisionChannel Channel=ECC_WorldStatic,double MinNormalZ=.74);
}

struct FRoadBlock
{
    static constexpr int Fixed=-2,Person=-3,Driveway=-4;
    int Who=INDEX_NONE;
    FVector At=FVector::ZeroVector;
    double Half=108.;
};


// Is there room to swing around an obstacle? Returns the smallest offset from
// the lane which clears it without leaving the ground or hitting anyone else.
static bool RoadBypass(const FLanwan& L,const ARidgePawn& P,int Self,const FVector& Lane,const FVector& U,
                       const FRoadBlock& Block,double& Out)
{
    const FVector V(-U.Y,U.X,0.);
    double Side[2];
    StreetYield::Sides((Block.At-Lane)|V,Block.Half,Side);
    auto Hits=[&](const FVector& Other,double Offset,double Width,double Back,double Ahead)
    {
        const FVector D=Other-Lane;
        const double Along=D|U;
        return FMath::Abs(D.Z)<175.&&Along>-Back&&Along<Ahead&&FMath::Abs((D|V)-Offset)<Width;
    };
    for(double Offset:Side)
    {
        if(FMath::Abs(Offset)>StreetYield::MaxShift)continue;
        bool Clear=true;
        for(double Along=0.;Along<=760.&&Clear;Along+=190.)for(double Edge:{-80.,80.})
        {
            const FVector At=Lane+U*Along+V*(Offset+Edge);
            const int X=FMath::FloorToInt(At.X*.01)+1024,Y=FMath::FloorToInt(At.Y*.01)+1024;
            const int K=X+Y*Lan::N;
            if(X<0||Y<0||X>=Lan::N||Y>=Lan::N||!L.Cost.IsValid()||!L.Cost->IsValidIndex(K)||!(*L.Cost)[K]||
               (L.Roof.IsValidIndex(K)&&L.Roof[K])){Clear=false;break;}
        }
        if(!Clear||Hits(P.GetActorLocation(),Offset,150.,120.,700.)||Hits(L.World.CarPos,Offset,204.,420.,800.))continue;
        for(int I:L.LocalTraffic)
        {
            const auto& Other=L.Travellers[I];
            if(I==Self||I==Block.Who||!Other.Vehicle.IsValid())continue;
            if(Hits(Other.Vehicle->GetComponentLocation(),Offset,204.,420.,800.)){Clear=false;break;}
        }
        if(Clear)for(const auto& Unit:L.Units)
            if(Self!=-Unit.FirstKey&&Unit.Car.Vehicle.IsValid()&&Hits(Unit.Car.Feet,Offset,204.,420.,800.))
            {Clear=false;break;}
        if(Clear)for(const auto& Person:L.Locals)
            if(Hits(Person.Feet,Offset,128.,60.,640.)){Clear=false;break;}
        if(!Clear)continue;
        Out=Offset;return true;
    }
    return false;
}
