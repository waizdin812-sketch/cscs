// Indoor page policy for the island extension. A room is anchored on its own
// slab, not the ground elevation below a tower. All distances here are metres.
namespace IslandRooms
{
    constexpr int32 Version=8133;
    constexpr int32 Close=17;
    constexpr int32 Solid=18;
    constexpr int32 Concourse=45;
    constexpr int32 Tablet=46,Forest=47,Bark=48,Sedge=49;
    constexpr int32 ClearGlass=50;
    constexpr int32 SurfaceLast=ClearGlass;

    // The original towers use the same ceramic slot on stair cores, cups
    // and entire storeys. Recognise the slab by its actual planar extent.
    // Leave steps, street furniture, stairs and all collision data alone.
    template<typename Point>
    bool StoreySheet(const Point* Points,int32 Count)
    {
        if(Count<3)return false;
        float NearX=Points[0].X,FarX=NearX,NearY=Points[0].Z,FarY=NearY;
        for(int32 J=1;J<Count;++J)
        {
            if(FMath::Abs(Points[J].Y-Points[0].Y)>.008f)return false;
            NearX=FMath::Min(NearX,Points[J].X);
            FarX=FMath::Max(FarX,Points[J].X);
            NearY=FMath::Min(NearY,Points[J].Z);
            FarY=FMath::Max(FarY,Points[J].Z);
        }
        return FarX-NearX>10.f&&FarY-NearY>10.f;
    }

    bool Removable(int32 Type,int32 Model,int32 Base)
    {
        // Only the former tables, their fittings and potted plants are replaceable.
        // Never suppress a structural member, moving doorway or shatterable window.
        return ((Type==3||Type==13)&&Model>=6575&&Model<6630)
            || (Type==13&&Model>=1405&&Model<=1410)
            || (Type==16&&Model>=6910&&Model<Base);
    }

    // All new kit origins are snapped to a cell on a single floor. A capsule can
    // move two and a half metres between stream checks, including on a stairway.
    bool OnLevel(int32 Type,double Delta)
    {
        if(Type==Close)return FMath::Abs(Delta)<4.98;
        if(Type==Solid)return FMath::Abs(Delta)<6.0;
        return FMath::Abs(Delta)<8.8;
    }

    // Only a furnace (not the surrounding rubble) is subject to this temperature field.
    // Fired surfaces in the throat are darkest. The exposed shoulders wash clean.
    double Soot(double X,double Y,double Z)
    {
        if(Y<2.85||Y>9.||FMath::Abs(FMath::Abs(X)-7.)>2.6)return 0.;
        const double Horizontal=FMath::Abs(FMath::Abs(X)-7.);
        const double Firebox=(1.-FMath::SmoothStep(.78,1.36,Horizontal))*
            (1.-FMath::SmoothStep(1.,1.63,Z))*(1.-FMath::SmoothStep(5.2,5.63,Y));
        const double Chimney=FMath::SmoothStep(5.,X<0?9.3:6.,Z);
        return FMath::Max(Firebox*.85,Chimney*.743);
    }

    // Cluster just the points of a lamp diffuser, in world centimetres. A desk
    // screen or a sign never contributes, and separate pendants keep their centres.
    void Diffusers(const FProcMeshSection& Part,TArray<FVector>& Centres)
    {
        TArray<FBox,TInlineAllocator<8>> Groups;
        for(const FProcMeshVertex& V:Part.ProcVertexBuffer)
        {
            const FVector P(V.Position);
            FBox* Box=Groups.FindByPredicate([&](const FBox& B){
                return FMath::Abs(P.Z-B.GetCenter().Z)<11. && B.ComputeSquaredDistanceToPoint(P)<FMath::Square(43.);
            });
            if(Box)*Box+=P;
            else Groups.Emplace(P,P);
        }
        // An area source can be 2.25 metres wide. Weld opposite edges at the same
        // height when the long, narrow strip is represented by four corner pairs.
        for(int32 I=0;I<Groups.Num();++I)
        {
            FBox A=Groups[I];
            for(int32 J=I+1;J<Groups.Num();)
            {
                const FVector Delta=Groups[J].GetCenter()-A.GetCenter();
                if(FMath::Abs(Delta.Z)<1.5&&Delta.SizeSquared()<FMath::Square(244.)&&
                    A.GetSize().Z<4.9&&Groups[J].GetSize().Z<4.9&&
                    FMath::Min(A.GetSize().X,A.GetSize().Y)<22.&&
                    FMath::Min(Groups[J].GetSize().X,Groups[J].GetSize().Y)<22.)
                {
                    A+=Groups[J];Groups.RemoveAtSwap(J,1,EAllowShrinking::No);
                }
                else ++J;
            }
            Centres.Add(A.GetCenter()-FVector(0,0,7));
        }
    }

    void RoomLighting(UWorld& World,const AActor* Player,double Hour,
        const TMap<int32,TArray<FVector>>& Loaded,TArray<TObjectPtr<UPointLightComponent>>& Pool,
        USpotLightComponent* Focus)
    {
        // Keep the existing fourteen-light limit. Only use a pool slot while its
        // diffuser is loaded on this floor and visible to a nearby occupant.
        const double Night=1.-FMath::SmoothStep(5.8,7.7,Hour)+FMath::SmoothStep(16.9,19.1,Hour);
        if(!Player||Loaded.IsEmpty()||Pool.Num()<4)
        {
            if(Focus)Focus->SetIntensity(0.f);
            return;
        }
        const FVector Here=Player->GetActorLocation();
        const FVector Eye=Here+FVector(0.,0.,58.);
        struct FRoomSource { FVector Centre;float Power; };
        TArray<FRoomSource,TInlineAllocator<32>> Nearby;
        for(const auto& Tile:Loaded)
        {
            const float Power=IslandClimate::RoomPower(IslandClimate::RoomCircuit(Tile.Key),Hour);
            if(Power<=0.f)continue;
            for(const FVector& L:Tile.Value)
                if(L.Z>Here.Z+69.&&L.Z<Here.Z+266.&&(Night>.001||L.Z>Here.Z+149.)&&
                   FVector::DistSquared(Here,L)<FMath::Square(810.))
                    Nearby.Add(FRoomSource{L,Power});
        }
        // Keep the same lamp while walking across a desk group. Never
        // drag a light through the wall toward the next room.
        auto Rank=[Here,Focus](const FVector& L)
        {
            double Dist=FVector::Dist(Here,L);
            if(Focus&&Focus->GetComponentLocation().Equals(L,1.))Dist-=68.;
            return Dist;
        };
        Nearby.Sort([&Rank](const FRoomSource& A,const FRoomSource& B){
            return Rank(A.Centre)<Rank(B.Centre);
        });
        FCollisionQueryParams Query(NAME_None,false,Player);
        int32 Used=0;
        bool HasFocus=false;
        for(int32 I=0;I<FMath::Min(9,Nearby.Num())&&Used<4;++I)
        {
            const FVector& L=Nearby[I].Centre;
            const bool Pendant=L.Z>Here.Z+149.;
            if(World.LineTraceTestByChannel(Eye,L,ECC_Visibility,Query))continue;
            UPointLightComponent* Light=Pool[Pool.Num()-1-Used++].Get();
            const double Fade=Nearby[I].Power*(1.-FMath::SmoothStep(505.,810.,FVector::Dist(Here,L)));
            if(Pendant&&Focus&&!HasFocus&&FVector::DistSquared(Here,L)<FMath::Square(552.))
            {
                // Exchange the closest point source for a shaded downlight.
                // Keep the same total active-light ceiling even in a full lobby.
                Light->SetIntensity(0.f);
                Focus->SetWorldLocation(L);
                Focus->SetIntensity(float((5290.+840.*Night)*Fade));
                HasFocus=true;
                continue;
            }
            Light->SetWorldLocation(L);
            Light->SetLightColor(Pendant?FLinearColor(1.f,.927f,.831f):FLinearColor(1.f,.79f,.59f));
            Light->SetAttenuationRadius(Pendant?467.f:418.f);
            Light->SetIntensity(float((Pendant?2180.+490.*Night:2670.*Night)*Fade));
        }
        if(Focus&&!HasFocus)Focus->SetIntensity(0.f);
    }
}
