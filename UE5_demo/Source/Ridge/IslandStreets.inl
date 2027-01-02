#include "BridgeFootway.h"
// Residents with scheduled journeys keep their own identities and routes.
// This layer supplies the people working a given counter, passing shoppers,
// parked cars and through traffic on the elevated road. None are save keys.
struct FIslandStreets
{
    using FSample=FBridgeFootway::FSample;
    struct FPost
    {
        FVector A,B;
        double Heading;
        int32 Clip,Mesh,Begin,End;
        TSharedPtr<FPineClerk> Body;
        double RefreshAt=0,CheckAt=0;
    };
    struct FCar
    {
        FIslandTraveller Unit;
        int32 Type=0;
        double Metres=0.,Speed=0.;
        FVector Position=FVector::ZeroVector;
        FRotator Facing=FRotator::ZeroRotator;
    };
    TWeakObjectPtr<ARidgeIsland> City;
    TArray<FSample> Line,Bay;
    FBridgeFootway BayWalk;
    TArray<FVector2D> Circuit;
    TArray<FVector2D> Branches[4];
    TArray<FCar> Moving,Crossing,Parking;
    TArray<FPost> Pedestrians;
    TSharedPtr<FStreetFleet> Fleet;
    double Straight=0.,Lap=0.;
    static constexpr double CurveRadius=3.85,Lead=11.2;
    static constexpr double Arc=CurveRadius*UE_DOUBLE_PI;
    static int32 Load(const FString& File,uint32 Check,TArray<uint8>& Bytes)
    {
        if(!FFileHelper::LoadFileToArray(Bytes,*File)||Bytes.Num()<16)return 0;
        FMemoryReader In(Bytes);
        uint32 Expected=0,Parent=0;
        int32 Version=0,N=0;
        In<<Expected<<Version<<Parent<<N;
        if(Version!=16001||Parent!=Check||Expected!=FCrc::MemCrc32(Bytes.GetData()+4,Bytes.Num()-4))return 0;
        return N;
    }
    static bool Point(const FVector& V)
    {
        return V.X>-1024.&&V.X<3072.&&V.Y>-1024.&&V.Y<3072.&&V.Z>0.&&V.Z<288.;
    }
    bool ReadStreet(const FString& Base,uint32 Check,double Seconds,bool Scheduled)
    {
        TArray<uint8> Bytes;
        const int32 Routes=Load(Base/TEXT("Weathered/Express.rdg"),Check,Bytes);
        if(Routes!=5&&Routes!=6)return false;
        FMemoryReader Input(Bytes);
        Input.Seek(16);
        TArray<FSample> Deck,Sound;
        TArray<FVector2D> Coast;
        TArray<FVector2D> Approaches[4];
        for(int32 K=0;K<Routes;++K)
        {
            int32 N=0;
            Input<<N;
            if(Input.IsError()||N<5||N>8000||N*32>Input.TotalSize()-Input.Tell())return false;
            double Previous=-3.;
            for(int32 I=0;I<N;++I)
            {
                float V[8];
                Input.Serialize(V,sizeof(V));
                const FVector Center(V[0],V[1],V[2]),Side(-V[4],V[3],V[6]);
                if(!Point(Center)||!(V[5]>2.5f&&V[5]<12.f)||!(Side.SizeSquared2D()>.99&&Side.SizeSquared2D()<1.01)
                    ||!(FMath::Abs(Side.Z)<.12)||!(V[7]>Previous&&V[7]-Previous<6.)||(!I&&V[7]!=0.f))return false;
                Previous=V[7];
                if(!K)Deck.Add({Center,Side,V[5],V[7]});
                else if(K==5)Sound.Add({Center,Side,V[5],V[7]});
                else Approaches[K-1].Emplace(Center);
            }
        }
        if(Routes==6)
        {
            int32 Keys=0;
            Input<<Keys;
            if(Input.IsError()||Keys<20||Keys>24000||8*Keys!=Input.TotalSize()-Input.Tell()||
               Sound.Last().Metres<500.)return false;
            Coast.Reserve(Keys);
            for(int32 I=0;I<Keys;++I)
            {
                float East=0,South=0;
                Input<<East<<South;
                if(!(East>-1024.f&&East<3072.f&&South>-1024.f&&South<3072.f))return false;
                FVector2D Station(East,South);
                if(I&&(Station-Coast.Last()).SizeSquared()>FMath::Square(32.))return false;
                Coast.Add(Station);
            }
            if(!Coast[0].Equals(Coast.Last(),.01))return false;
        }
        if(Input.IsError()||!Input.AtEnd()||Deck.Last().Metres<100.)return false;
        Line=MoveTemp(Deck);
        Circuit=MoveTemp(Coast);
        Bay=MoveTemp(Sound);
        BayWalk.Build(Bay);
        for(int32 K=0;K<4;++K)Branches[K]=MoveTemp(Approaches[K]);
        Straight=Line.Last().Metres-Lead*2.;
        Lap=2.*(Straight+Arc);
        // The joined service roster covers these lanes, including tyre
        // noise, collisions and passengers. Keep the chart and footways on
        // both editions. Only an old map without the timetable needs props.
        if(Scheduled)return true;
        // A single through lane per direction leaves a clear overtaking lane.
        constexpr int32 Number=38;
        for(int32 K=0;K<Number;++K)
        {
            auto& C=Moving.AddDefaulted_GetRef();
            C.Unit.Index=21000+K;
            C.Type=(K*7+K/4)%8;
            C.Metres=FMath::Fmod(Seconds*10.4+(K+.237*FMath::Sin(K*2.31))*Lap/Number,Lap);
            C.Speed=8.7;
        }
        if(!Bay.IsEmpty())
        {
            const double BayLap=2.*(Bay.Last().Metres-Lead*2.+Arc);
            constexpr int32 Vehicles=21;
            for(int32 K=0;K<Vehicles;++K)
            {
                auto& C=Crossing.AddDefaulted_GetRef();
                C.Unit.Index=21100+K;
                C.Type=(K*5+K/3)%8;
                C.Metres=FMath::Fmod(Seconds*11.6+(K+.218*FMath::Sin(K*2.74))*BayLap/Vehicles,BayLap);
                C.Speed=8.4;
            }
            UE_LOG(LogTemp,Display,TEXT("ISLAND G2 chart=%d crossing=%.1fm vehicles=%d"),Circuit.Num(),Bay.Last().Metres,Crossing.Num());
        }
        return true;
    }
    bool ReadPeople(const FString& Base,uint32 Check)
    {
        TArray<uint8> Bytes;
        const int32 N=Load(Base/TEXT("Weathered/MarketDay.rdg"),Check,Bytes);
        if(N<=0||N>8192||Bytes.Num()!=16+44*N)return false;
        FMemoryReader Input(Bytes);
        Input.Seek(16);
        TArray<FPost> Entries;
        TArray<FCar> Bays;
        for(int32 I=0;I<N;++I)
        {
            float V[7];
            Input.Serialize(V,sizeof(V));
            int32 Clip=0,Mesh=0,Open=0,Close=0;
            Input<<Clip<<Mesh<<Open<<Close;
            const FVector A(V[0],V[1],V[2]),B(V[3],V[4],V[5]);
            if(Input.IsError()||!Point(A)||!Point(B)||!FMath::IsFinite(V[6])||Mesh<0||Mesh>ResidentPose::ExtraCount||
                Open<0||Open>=Close||Close>24||Clip<0||(Clip>=ResidentPose::Count&&!(Clip>=30&&Clip<38)))return false;
            if(Clip>=30)
            {
                auto& C=Bays.AddDefaulted_GetRef();
                C.Type=Clip-30;C.Unit.Index=23000+I;
                C.Position=A*100.;C.Facing=FRotator(0,V[6],0);
            }
            else
            {
                if(Clip==ResidentPose::Walk&&FVector::DistSquared(A,B)<1.)return false;
                FPost& E=Entries.AddDefaulted_GetRef();
                E.A=A*100.;E.B=B*100.;E.Heading=V[6];
                E.Clip=Clip;E.Mesh=Mesh;E.Begin=Open;E.End=Close;
            }
        }
        if(!Input.AtEnd())return false;
        Pedestrians=MoveTemp(Entries);Parking=MoveTemp(Bays);
        return true;
    }
    static FSample SampleRoad(const TArray<FSample>& Axis,double Metres)
    {
        const double I=Metres*(Axis.Num()-1)/Axis.Last().Metres;
        const int32 J=FMath::Clamp(int32(I),0,Axis.Num()-2);
        const auto& A=Axis[J];
        const auto& B=Axis[J+1];
        const double T=FMath::Clamp((Metres-A.Metres)/(B.Metres-A.Metres),0.,1.);
        return {FMath::Lerp(A.Center,B.Center,T),FMath::Lerp(A.Side,B.Side,T),FMath::Lerp(A.Width,B.Width,T),Metres};
    }
    FSample Ground(double Metres) const {return SampleRoad(Line,Metres);}
    FVector PositionAt(double Progress,bool OnBay=false) const
    {
        const auto& Axis=OnBay?Bay:Line;
        const double RunLength=Axis.Last().Metres-2.*Lead;
        const double CycleLength=2.*(RunLength+Arc);
        Progress=FMath::Fmod(Progress+CycleLength,CycleLength);
        const bool Reverse=Progress>=RunLength+Arc;
        const int32 Sign=Reverse?-1:1;
        const double T=Progress-(Reverse?RunLength+Arc:0.);
        const double S=FMath::Min(T,RunLength);
        const double Coordinate=Lead+(Reverse?RunLength-S:S);
        double Offset=0.,Across=0.;
        if(T>RunLength)
        {
            const double Phase=(T-RunLength)/CurveRadius;
            Across=CurveRadius*FMath::Cos(Phase);
            Offset=CurveRadius*FMath::Sin(Phase);
        }
        else
        {
            const double Blend=FMath::SmoothStep(0.,OnBay?67.:43.,FMath::Min(RunLength-S,S));
            Across=FMath::Lerp(CurveRadius,OnBay?5.952:6.028,Blend);
        }
        const auto Road=SampleRoad(Axis,Coordinate+Sign*Offset);
        if(OnBay)Across=FMath::Min(Across,Road.Width-1.387);
        return (Road.Center+Road.Side*(Sign*Across))*100.+FVector(0.,0.,1.2);
    }
    void Run(float Dt,const FVector& Player,const FVector& Rental,const FRotator& Heading)
    {
        Advance(Moving,false,Dt,Player,Rental,Heading);
        Advance(Crossing,true,Dt,Player,Rental,Heading);
    }
    void Advance(TArray<FCar>& Flow,bool OnBay,float Dt,const FVector& Player,const FVector& Rental,const FRotator& Heading)
    {
        if(Flow.IsEmpty())return;
        const double RunLength=(OnBay?Bay:Line).Last().Metres-Lead*2.;
        const double CycleLength=2.*(RunLength+Arc);
        const double Step=FMath::Clamp(double(Dt),0.,.1);
        for(int32 J=0;J<Flow.Num();++J)
        {
            auto& C=Flow[J];
            const double S=C.Metres;
            C.Position=PositionAt(S,OnBay);
            C.Facing=(PositionAt(S+1.28,OnBay)-PositionAt(S-1.28,OnBay)).Rotation();
            const double Local=FMath::Fmod(S,RunLength+Arc);
            const double Remain=Local>RunLength?0.:FMath::Min(Local,RunLength-Local);
            const double SpeedLimit=FMath::Lerp(2.42,12.3+.16*(J%6),FMath::SmoothStep(0.,44.,Remain));
            const double Gap=FMath::Fmod(Flow[(J+1)%Flow.Num()].Metres-S+CycleLength,CycleLength);
            double Free=Gap-6.5;
            for(const FVector& Avoid:{Player,Rental})
            {
                const FVector V=C.Facing.UnrotateVector(Avoid-C.Position);
                if(V.X<-60||V.X>3300||FMath::Abs(V.Z)>206.)continue;
                const bool IsCar=Avoid==Rental;
                double Extent=158.;
                if(IsCar)
                {
                    const auto LocalX=C.Facing.UnrotateVector(Heading.Vector());
                    Extent+=FMath::Abs(LocalX.X)*82.+FMath::Abs(LocalX.Y)*224.;
                }
                if(FMath::Abs(V.Y)<Extent)Free=FMath::Min(Free,V.X*.01-(IsCar?6.13:4.173));
            }
            const double Target=FMath::Min(SpeedLimit,FMath::Sqrt(2.*4.9*FMath::Max(0.,Free)));
            C.Speed=FMath::FInterpConstantTo(C.Speed,Target,Step,C.Speed<Target?2.51:6.32);
            C.Speed=FMath::Min(C.Speed,FMath::Max(0.,Free)*10.);
            C.Metres=FMath::Fmod(S+C.Speed*Step,CycleLength);
        }
    }
};


void FLanwan::PrepareStreets(ARidgeIsland* District)
{
    if(!District||!District->RegionCheck)return;
    if(!Streets||Streets->City.Get()!=District)
    {
        Streets=MakeShared<FIslandStreets>();
        Streets->City=District;
        const auto BaseDir=FPaths::ProjectContentDir()/TEXT("RidgeData");
        Streets->ReadStreet(BaseDir,District->RegionCheck,World.Time/24.,!Transit.Highway.IsEmpty());
        Streets->ReadPeople(BaseDir,District->RegionCheck);
        Streets->Fleet=StreetCars;
        if(!Streets->Fleet&&(!Streets->Moving.IsEmpty()||!Streets->Parking.IsEmpty()))
        {
            auto Roster160=MakeShared<FStreetFleet>();
            if(Roster160->Load(BaseDir/TEXT("Union/Fleet.rdg")))Streets->Fleet=MoveTemp(Roster160);
        }
        UE_LOG(LogTemp,Display,TEXT("ISLAND street life passers=%d parked=%d motorway=%d vehicles=%d"),
            Streets->Pedestrians.Num(),Streets->Parking.Num(),Streets->Moving.Num(),Streets->Fleet.IsValid());
    }
}

void FLanwan::StreetScenery(ARidgePawn& P,float Dt,FCollisionQueryParams& RoadQuery)
{
    ARidgeIsland* District=P.Island.Get();
    if(!District||!District->RegionCheck)return;
    PrepareStreets(District);
    auto& Scene160=*Streets;
    const FVector Viewpoint160=P.GetActorLocation();
    const double T160=World.Time/24.;
    const int32 Hour160=int32(FMath::Fmod(World.Time/3600.,24.));
    const bool Surface160=!District->BelowStreet();
    auto Drop160=[District](TSharedPtr<FPineClerk>& Unit)
    {
        if(Unit)District->StreetPose(Unit,FString(),FVector::ZeroVector,0,nullptr,0,false);
    };
    int32 Made160=0;
    auto Show160=[&](FIslandStreets::FCar& C,bool Active)
    {
        auto& Unit=C.Unit;
        const double D2=FVector::DistSquared(C.Position,Viewpoint160);
        const bool Seen=Unit.Vehicle.IsValid();
        const double Range=Active?15400.:9910.;
        if(!Scene160.Fleet||!Surface160||(D2>FMath::Square(Range+(Seen?1770.:0.))&&
            !(Seen&&Unit.Vehicle->WasRecentlyRendered(.5f))))
        {
            if(Seen||Unit.Driver||Unit.Gear)HideCar(P,Unit);
            return;
        }
        const bool Detail160=D2<FMath::Square(Unit.Gear&&Unit.Gear->Detailed?4450.:3720.);
        if(!Seen||(Unit.Gear&&Unit.Gear->Detailed!=Detail160))
        {
            if(Made160>=2&&!Seen)return;
            if(Made160<2)
            {
                if(!Seen)
                {
                    if(Observed(P,C.Position,Range))return;
                    for(const FVector& Other160:{Viewpoint160,World.CarPos})
                    {
                        const FVector V=C.Facing.UnrotateVector(Other160-C.Position);
                        if(FMath::Abs(V.Z)<182.&&FMath::Abs(V.X)<487.&&FMath::Abs(V.Y)<192.)return;
                    }
                }
                ++Made160;
                if(Unit.Gear)Unit.Gear->Disassemble();
                Unit.Gear=MakeShared<FRidgeVehicle>();
                Scene160.Fleet->Assemble(District,District->Surfaces,Unit,*Unit.Gear,C.Type,Unit.Index,Detail160);
            }
        }
        if(!Unit.Vehicle.IsValid()||!Unit.Gear)return;
        if(Unit.Hull.IsValid())RoadQuery.AddIgnoredComponent(Unit.Hull.Get());
        Unit.CarFeet=C.Position;
        if(Active||!Seen||!Unit.Vehicle->GetComponentLocation().Equals(C.Position,1.))
            Unit.Vehicle->SetWorldLocationAndRotation(C.Position,C.Facing);
        Unit.Gear->SetMovement(*Unit.Vehicle.Get(),Dt,Active&&C.Speed<1.?2:0,0.f,Active&&(Hour160<6||Hour160>=18));
        if(Active&&Detail160&&D2<FMath::Square(2760.))
        {
            const int32 Model160=18+Unit.Index%3;
            const FString Who=ResidentPose::WithMesh(TEXT("Q02"),District->ResidentExtras.Contains(Model160)?Model160:0);
            Rider(P,Unit,Unit.Driver,Who,C.Position,C.Facing.Yaw,1.,-1,C.Position);
        }
        else Drop160(Unit.Driver);
    };
    // The map can be opened before the first resident service tick.
    if(!Transit.Highway.IsEmpty()&&(!Scene160.Moving.IsEmpty()||!Scene160.Crossing.IsEmpty()))
    {
        for(auto& C:Scene160.Moving)HideCar(P,C.Unit);
        for(auto& C:Scene160.Crossing)HideCar(P,C.Unit);
        Scene160.Moving.Reset();
        Scene160.Crossing.Reset();
    }
    Scene160.Run(Dt,Viewpoint160,World.CarPos,FRotator(0,World.Yaw,0));
    for(auto& C:Scene160.Moving)Show160(C,true);
    for(auto& C:Scene160.Crossing)Show160(C,true);
    for(auto& C:Scene160.Parking)Show160(C,false);

    int32 New160=0;
    for(int32 J=0;J<Scene160.Pedestrians.Num();++J)
    {
        auto& Post=Scene160.Pedestrians[J];
        const bool OnDuty160=Surface160&&Hour160>=Post.Begin&&Hour160<Post.End;
        // The schedule can change while the player is facing a queue or
        // a cafe. Keep that group in view until the sight line breaks.
        const double Reach160=CharacterRange::IslandPost.Cm(Post.Body.IsValid(),District->RecentlyVisible(Post.Body));
        if((!Post.Body&&!OnDuty160)||
           !FBox(Post.A.ComponentMin(Post.B),Post.A.ComponentMax(Post.B)).ExpandBy(Reach160).IsInside(Viewpoint160))
        {
            Drop160(Post.Body);continue;
        }
        const bool Walking160=Post.Clip==ResidentPose::Walk;
        int32 Clip160=Post.Clip;
        FVector At160=Post.A;
        double Heading160=Post.Heading;
        double Stride160=29.;
        if(Walking160)
        {
            const double Speed160=111.+double((J*17)%24);
            const double Walk160=FVector::Dist(Post.A,Post.B)/Speed160;
            const double Duration160=Walk160+1.32+(J%3)*.42;
            const double Along160=FMath::Fmod(T160+J*3.17,Duration160*2.);
            const bool Back160=Along160>=Duration160;
            const double Elapsed160=Along160-(Back160?Duration160:0.);
            const double U160=FMath::Min(1.,Elapsed160/Walk160);
            At160=FMath::Lerp(Post.A,Post.B,Back160?1.-U160:U160);
            Heading160=(Post.B-Post.A).Rotation().Yaw+(Back160?180.:0.);
            Stride160=30.*Speed160/122.;
            if(Elapsed160>=Walk160)
            {
                Clip160=ResidentPose::Idle;
                Heading160+=FMath::SmoothStep(Duration160-.83,Duration160,Elapsed160)*180.;
            }
        }
        const double Dist160=FVector::DistSquared(Viewpoint160,At160);
        if(Dist160>FMath::Square(Reach160)||!ClipCount[Clip160])
        {
            Drop160(Post.Body);continue;
        }
        if(!Post.Body)
        {
            if(New160>=2||Post.CheckAt>District->Age)continue;
            if(Observed(P,At160,CharacterRange::IslandPost.Protected()*100.))
            {
                Post.CheckAt=District->Age+.20+.013*(J%9);
                continue;
            }
            ++New160;
            Post.CheckAt=0.;
        }
        else if((!OnDuty160||Dist160>FMath::Square(CharacterRange::IslandPost.Cm(false)))&&District->Age>=Post.CheckAt)
        {
            if(!District->RecentlyVisible(Post.Body)&&!Observed(P,At160))
            {
                Drop160(Post.Body);continue;
            }
            Post.CheckAt=District->Age+.16+.011*(J%9);
        }
        const bool Draw160=!Post.Body||District->Age>=Post.RefreshAt;
        if(!Draw160&&!Walking160)continue;
        if(Draw160)Post.RefreshAt=District->Age+(Dist160<1090.*1090.?.029:Dist160<2240.*2240.?.065:.129);
        const int32 Variant160=District->ResidentExtras.Contains(Post.Mesh)?Post.Mesh:0;
        const auto Outfit160=ResidentPose::WithMesh(FString::Printf(TEXT("Q%02d"),(J+1)%3),Variant160);
        const int32 Sample160=ClipStart[Clip160]+int32(FMath::Fmod(T160*Stride160+J*31.,double(ClipCount[Clip160])));
        District->StreetPose(Post.Body,Outfit160,At160,float(Heading160),Moves.GetData(),Sample160,Draw160);
    }
}
