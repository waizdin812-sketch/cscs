// Baked sound fields share the CRC of the city that was actually loaded.
// The listener visits a single 128 m cell. Adjacent stores using the same
// sample crossfade to the closer emitter without doubling their loudness.
struct FPlaceSounds
{
    enum EClip : int32
    {
        Croak,IronDoor,Seep,Duct,Hawser,Pool,Quay,Derrick,Pierhorn,Turbine,Regional,Bus,Rubber,Rustle,Basin,Steam,
        Market,Trays,Clinic,Classbell,Generator,Timber,Trestle,Metro,Platform,Chiller,Pass,Tin,Village,Pulse,
        Washday,Grocer,Counting,Spray,Barnyard,Bovine,Aerator,Forebay,Liftpump,
        Welding,Joiner,Grinder,Rotor,Porcelain,Relay,Mill,Pierbell,Turboprop,Cloudseat,Tarmac,
        Practice,Courtyard,Workshop,Toll,Gondola,Funfair,ClipCount
    };
    static const FString& Sample(int32 Which)
    {
        static const FString Names[]={
            TEXT("Estuary/Croak"),TEXT("Estuary/IronDoor"),TEXT("Estuary/Seep"),TEXT("Estuary/Duct"),
            TEXT("Estuary/Hawser"),TEXT("Estuary/Pool"),TEXT("Estuary/Quay"),TEXT("Estuary/Derrick"),
            TEXT("Estuary/Pierhorn"),TEXT("Estuary/Turbine"),TEXT("Estuary/Regional"),TEXT("Estuary/Bus"),
            TEXT("Estuary/Rubber"),TEXT("Estuary/Rustle"),TEXT("Estuary/Basin"),TEXT("Estuary/Steam"),
            TEXT("Estuary/Market"),TEXT("Estuary/Trays"),TEXT("Estuary/Clinic"),TEXT("Estuary/Classbell"),
            TEXT("Estuary/Generator"),TEXT("Estuary/Timber"),TEXT("Estuary/Trestle"),TEXT("Estuary/Metro"),
            TEXT("Estuary/Platform"),TEXT("Estuary/Chiller"),TEXT("Estuary/Pass"),TEXT("Estuary/Tin"),
            TEXT("Estuary/Village"),TEXT("Estuary/Pulse"),
            TEXT("Estuary/Washday"),TEXT("Estuary/Grocer"),TEXT("Estuary/Counting"),TEXT("Estuary/Spray"),
            TEXT("Estuary/Barnyard"),TEXT("Estuary/Bovine"),TEXT("Estuary/Aerator"),TEXT("Estuary/Forebay"),
            TEXT("Estuary/Liftpump"),TEXT("Estuary/Welding"),TEXT("Estuary/Joiner"),TEXT("Estuary/Grinder"),
            TEXT("Estuary/Rotor"),TEXT("Estuary/Porcelain"),TEXT("Estuary/Relay"),TEXT("Estuary/Mill"),
            TEXT("Estuary/Pierbell"),TEXT("Estuary/Turboprop"),TEXT("Estuary/Cloudseat"),TEXT("Estuary/Tarmac"),
            TEXT("Estuary/Practice"),TEXT("Estuary/Courtyard"),TEXT("Estuary/Workshop"),TEXT("Estuary/Toll"),
            TEXT("Estuary/Gondola"),TEXT("Estuary/Funfair")
        };
        static_assert(UE_ARRAY_COUNT(Names)==ClipCount);
        return Names[Which];
    }
    struct FEmitter
    {
        FVector At;
        int32 Index,Begin,End;
        float Inner,Outer,Volume,Pitch,Shortest,Longest;
        double Next=0.;
    };
    TWeakObjectPtr<ARidgeIsland> District;
    TArray<FEmitter> Bank;
    TMap<FIntPoint,TArray<int32>> Cells;
    double LastEvent[ClipCount]={};
    double HeardFlight=-1.;
    double PreviousClock=-1.;
    static FIntPoint Cell(const FVector& Location)
    {
        return FIntPoint(FMath::FloorToInt32(Location.X/12800.),FMath::FloorToInt32(Location.Y/12800.));
    }
    bool Load(uint32 MapCRC)
    {
        TArray<uint8> Data;
        if(!FFileHelper::LoadFileToArray(Data,*(FPaths::ProjectContentDir()/TEXT("RidgeData/Weathered/Ambience.rdg")))||
           Data.Num()<16||Data.Num()>16+48*4096)return false;
        FMemoryReader In(Data);
        uint32 Check=0,Parent=0;
        int32 Version=0,Count=0;
        In<<Check<<Version<<Parent<<Count;
        if(Version!=16001||Parent!=MapCRC||Count<1||Count>4096||Data.Num()!=16+48*Count||
           Check!=FCrc::MemCrc32(Data.GetData()+4,Data.Num()-4))return false;
        TArray<FEmitter> Pending;
        Pending.Reserve(Count);
        for(int32 I=0;I<Count;++I)
        {
            auto& Source=Pending.AddDefaulted_GetRef();
            float X,Y,Z;
            In<<Source.Index<<Source.Begin<<Source.End<<X<<Y<<Z<<Source.Inner<<Source.Outer
              <<Source.Volume<<Source.Pitch<<Source.Shortest<<Source.Longest;
            if(Source.Index<0||Source.Index>=ClipCount||Source.Begin<0||Source.End>24||Source.Begin>=Source.End||
               !(FMath::Abs(X)<3300.f&&FMath::Abs(Y)<3300.f&&FMath::Abs(Z)<1300.f&&
                 Source.Inner>=0.f&&Source.Outer>Source.Inner&&Source.Outer<=285.f&&
                 Source.Volume>0.f&&Source.Volume<=1.41f&&Source.Pitch>.56f&&Source.Pitch<1.49f&&
                 Source.Shortest>=0.f&&Source.Longest>=Source.Shortest&&Source.Longest<=300.f))return false;
            Source.At=FVector(X,Y,Z)*100.;
            Source.Inner*=100.f;
            Source.Outer*=100.f;
        }
        if(In.IsError())return false;
        Bank=MoveTemp(Pending);
        for(int32 I=0;I<Bank.Num();++I)
        {
            const auto& Source=Bank[I];
            const auto A=Cell(Source.At-FVector(Source.Outer));
            const auto B=Cell(Source.At+FVector(Source.Outer));
            for(int32 Y=A.Y;Y<=B.Y;++Y)for(int32 X=A.X;X<=B.X;++X)
                Cells.FindOrAdd(FIntPoint(X,Y)).Add(I);
        }
        return true;
    }
};

void FLanwan::MixPlaces(ARidgePawn& P,FVector Here,double Now,float Hour,FPlaceMixer Mix)
{
    using FBank=FPlaceSounds;
    ARidgeIsland* District=P.Island.Get();
    if(!District||!District->RegionCheck)return;
    if(!PlaceSounds||PlaceSounds->District.Get()!=District)
    {
        PlaceSounds=MakeShared<FBank>();
        PlaceSounds->District=District;
        if(PlaceSounds->Load(District->RegionCheck))
        {
            UE_LOG(LogTemp,Display,TEXT("Island ambience: %d locations in %d cells"),PlaceSounds->Bank.Num(),PlaceSounds->Cells.Num());
        }
        else
        {
            UE_LOG(LogTemp,Warning,TEXT("No matching Ambience.rdg, keeping the island base mix"));
        }
    }
    if(PlaceSounds->Bank.IsEmpty())return;
    constexpr int32 BaseKey=-100000000;
    const double ClockSeconds=World.Time/24.;
    const double PreviousReading=PlaceSounds->PreviousClock;
    PlaceSounds->PreviousClock=ClockSeconds;
    // The bell is an event on the island time line. Do not toll upon
    // entering a cell, loading the map, or skipping to a later train.
    const bool StruckHour=PreviousReading>=0.&&ClockSeconds>PreviousReading&&
        ClockSeconds-PreviousReading<1.2&&
        FMath::FloorToDouble(ClockSeconds/150.)>FMath::FloorToDouble(PreviousReading/150.);
    if(District->BelowStreet()&&District->Metro.Operational())
    {
        const auto& Rider=District->Passenger;
        float Roll=0.f,DoorVolume=1.f;
        if(Rider.Riding())
        {
            const auto Ride=District->Metro.Sample(Rider.Side,Rider.Train,ClockSeconds);
            Roll=FMath::Clamp(float(Ride.Speed/25.),0.f,1.f);
            DoorVolume=float(Ride.Doors);
        }
        Mix(BaseKey-101,FBank::Sample(FBank::Metro),Here-FVector(0,0,84),.31f*Roll,.79f+Roll*.27f,1700.f,.19f);
        Mix(BaseKey-102,FBank::Sample(FBank::Platform),Here+FVector(0,0,114),.197f*DoorVolume,.91f,1500.f,0.f);
        return;
    }
    if(District->BusLine.Operational())
    {
        const auto& RouteLine=District->BusLine;
        for(int32 I=0;I<RouteLine.Count;++I)
        {
            const auto Trip=RouteLine.Sample(0,I,ClockSeconds);
            const auto Frame=RouteLine.Car(Trip.Metres,0);
            const FVector Motor=Frame.World(-3.11,0.,.84);
            if(FVector::DistSquared(Here,Motor)>4800.*4800.)continue;
            const bool Seated=District->OnBus()&&District->Passenger.Train==I;
            const float Rev=FMath::Clamp(float(Trip.Speed/12.),0.f,1.f);
            const float Muted=Seated?.16f:IslandMuffled(P,Here,Motor)?.91f:.05f;
            Mix(BaseKey-200-I,FBank::Sample(FBank::Bus),Seated?Here:Motor,.245f+.216f*Rev,.81f+.38f*Rev,4800.f,Muted);
        }
    }
    if(District->Flight.Operational())
    {
        const auto Journey=District->Flight.Sample(ClockSeconds);
        const FVector Engine=Journey.Local(2.638,.0,3.274);
        const bool Boarded=District->OnFlight();
        const bool Inside=Boarded&&District->AirCamera!=0;
        const float Power=float(Journey.Throttle);
        const float Wind=float(Journey.Speed/48.);
        if(!Inside&&Power>.002f&&FVector::DistSquared(Here,Engine)<FMath::Square(41600.))
        {
            const double Closing=Boarded?0.:FVector::DotProduct((Here-Engine).GetSafeNormal(),Journey.Attitude.Vector())*Journey.Speed;
            const float PropPitch=float(343./(343.-Closing))*(.676f+.428f*Power);
            const float Barrier=Boarded?.21f:IslandMuffled(P,Here,Engine)?.82f:.057f;
            Mix(BaseKey-310,FBank::Sample(FBank::Turboprop),Engine,.633f*FMath::Sqrt(Power),PropPitch,41600.f,Barrier);
        }
        if(Boarded)
            Mix(BaseKey-311,FBank::Sample(FBank::Cloudseat),Here,(Inside?.419f:.092f)*(.116f+Power+.18f*Wind),
                .742f+.293f*Power+.049f*Wind,1500.f,.04f);
        const double Elapsed=Journey.Seconds-District->Flight.Gates[Journey.Leg].Touchdown;
        if(Elapsed>=0.&&Elapsed<.6&&PlaceSounds->HeardFlight>=0.&&ClockSeconds>=PlaceSounds->HeardFlight&&
           ClockSeconds-PlaceSounds->HeardFlight<1.2&&Now>=PlaceSounds->LastEvent[FBank::Tarmac])
        {
            PlaceSounds->LastEvent[FBank::Tarmac]=Now+2.6;
            CueAt(P,FBank::Sample(FBank::Tarmac),Boarded?Here:Journey.At,.748f,1.f,9100.f);
        }
        PlaceSounds->HeardFlight=ClockSeconds;
        if(Boarded)return;
    }
    if(Streets&&Streets->City.Get()==District)
    {
        const int32 ExpressCount=Streets->Moving.Num();
        for(int32 I=0;I<ExpressCount+Streets->Crossing.Num();++I)
        {
            const auto& Car160=I<ExpressCount?Streets->Moving[I]:Streets->Crossing[I-ExpressCount];
            const FVector Wheels=Car160.Position+FVector(0,0,31.);
            if(Car160.Speed<1.5||FVector::DistSquared(Here,Wheels)>3900.*3900.)continue;
            const float Tyres=FMath::Clamp(float(Car160.Speed/12.3),0.f,1.f);
            Mix(BaseKey-400-I,FBank::Sample(FBank::Rubber),Wheels,.294f*Tyres,.8f+Tyres*.28f,3900.f,
                IslandMuffled(P,Here,Wheels)?.81f:Enclosure*.59f);
        }
    }
    const auto* Audible=PlaceSounds->Cells.Find(FBank::Cell(Here));
    if(!Audible)return;
    struct FCandidate
    {
        FBank::FEmitter* Source=nullptr;
        float Weight=0.f;
    };
    FCandidate Winners[FBank::ClipCount];
    for(int32 J:*Audible)
    {
        auto& Source=PlaceSounds->Bank[J];
        if(Hour<Source.Begin||Hour>=Source.End)continue;
        const float Dist=float(FVector::Dist(Here,Source.At));
        if(Dist>=Source.Outer)continue;
        const float Weight=Source.Volume*(1.f-FMath::SmoothStep(Source.Inner,Source.Outer,Dist));
        if(Source.Index==FBank::Gondola)
        {
            // The drive runs for nine seconds, followed by loading.
            // Avoid firing when first entering range or skipping a ride.
            if(PreviousReading>=0.&&ClockSeconds>PreviousReading&&ClockSeconds-PreviousReading<1.2&&
               FMath::FloorToDouble((ClockSeconds-CoastWheel::Dwell)/CoastWheel::Interval)>
               FMath::FloorToDouble((PreviousReading-CoastWheel::Dwell)/CoastWheel::Interval)&&
               Now>=PlaceSounds->LastEvent[FBank::Gondola])
            {
                PlaceSounds->LastEvent[FBank::Gondola]=Now+9.;
                CueAt(P,FBank::Sample(FBank::Gondola),Here+(Source.At-Here)*.37,Weight,Source.Pitch,Source.Outer);
            }
            continue;
        }
        if(Source.Index==FBank::Toll)
        {
            if(StruckHour&&Now>=PlaceSounds->LastEvent[FBank::Toll])
            {
                PlaceSounds->LastEvent[FBank::Toll]=Now+12.;
                CueAt(P,FBank::Sample(FBank::Toll),Here+(Source.At-Here)*.21,Weight,Source.Pitch,Source.Outer);
            }
            continue;
        }
        auto& Best=Winners[Source.Index];
        if(Weight>Best.Weight)Best={&Source,Weight};
    }
    for(int32 I=0;I<5;++I)
    {
        FCandidate Top;
        for(const auto& Candidate:Winners)if(Candidate.Weight>Top.Weight)Top=Candidate;
        if(!Top.Source||Top.Weight<.004f)break;
        auto& Source=*Top.Source;
        const int32 ClipID=Source.Index;
        Winners[ClipID].Weight=0.f;
        // Spread large area sounds over the inner radius. Preserve the real
        // acoustic path for occlusion through walls, even for a broad bed.
        const FVector Position=Here+(Source.At-Here)*.117;
        const float Range=FMath::Max(1800.f,Source.Outer);
        if(Source.Longest>0.f)
        {
            if(Source.Next==0.||Now>Source.Next+Source.Longest)
                Source.Next=Now+FMath::FRandRange(1.5f,5.5f);
            if(Now<Source.Next||Now<PlaceSounds->LastEvent[ClipID])continue;
            Source.Next=Now+FMath::FRandRange(Source.Shortest,Source.Longest);
            PlaceSounds->LastEvent[ClipID]=Source.Next;
            const float Heard=IslandMuffled(P,Here,Source.At)?.46f:1.f;
            CueAt(P,FBank::Sample(ClipID),Position,Top.Weight*Heard,Source.Pitch,Range);
            continue;
        }
        const float Screen=IslandMuffled(P,Here,Source.At)?.76f:.04f;
        Mix(BaseKey-ClipID,FBank::Sample(ClipID),Position,Top.Weight,Source.Pitch,Range,Screen);
    }
}
