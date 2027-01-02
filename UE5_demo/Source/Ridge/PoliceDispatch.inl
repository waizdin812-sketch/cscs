#include "StationYard.inl"
#include "RoadBypass.inl"
// The road bake labels every destination with the nearest reachable precinct.
// The clock, report and car route exist even outside the player's streaming radius.
void FLanwan::LoadPoliceRoads(ARidgePawn& P)
{
    if(PoliceRoads.Num())return;
    TArray<uint8> Bytes;
    const FString PoliceRoadsPath=FPaths::ProjectContentDir()/TEXT("RidgeData/Lanwan/PoliceRoads.bin");
    if(!FFileHelper::LoadFileToArray(Bytes,*PoliceRoadsPath))
    {
        UE_LOG(LogTemp,Warning,TEXT("Missing PoliceRoads.bin, district expansion unavailable"));return;
    }
    if(Bytes.Num()<12){Blocked=true;return;}
    FMemoryReader In(Bytes);
    int Magic=0,Count=0,Offices=0;In<<Magic<<Count<<Offices;
    if(Magic!=13502||Count<20||Count>512||Offices<1||Offices>64){Blocked=true;return;}
    for(int I=0;I<Offices;++I)
    {
        auto& S=Stations.AddDefaulted_GetRef();
        FVector3f Origin;
        In<<S.Door;In.Serialize(&Origin,12);In<<S.Yaw<<S.Name;
        if(In.IsError()||Origin.ContainsNaN()||S.Name.IsEmpty()||S.Door!=(I?Doors.Num():44))
        {Blocked=true;return;}
        S.Center=FVector(Origin);
        if(!I)continue;
        Doors.Add(S.Point(550,0,0));
        Addresses.Add(S.Name+TEXT("区 ")+S.Name+TEXT("警察局"));
    }
    for(int I=0;I<Count;++I)
    {
        auto& R=PoliceRoads.AddDefaulted_GetRef();
        int N=0;In<<R.Start<<N;
        if(In.IsError()||!Doors.IsValidIndex(R.Start)||N<2||N>8192||N*12>In.TotalSize()-In.Tell())
        {Blocked=true;return;}
        for(int J=0;J<N;++J)
        {
            FVector3f Point;In.Serialize(&Point,12);
            if(Point.ContainsNaN()){Blocked=true;return;}
            R.Points.Add(FVector(Point));
            const float Arc=J?R.Arc.Last()+FVector::Dist2D(R.Points[J-1],R.Points[J]):0.;
            R.Arc.Add(Arc);
        }
        if(R.Arc.Last()<600){Blocked=true;return;}
    }
    if(!OpenBlocks(P,In)||!In.AtEnd())Blocked=true;
}
bool FLanwan::OpenBlocks(ARidgePawn& P,FArchive& In)
{
    auto* Map=P.Island.Get();
    int Count=0;In<<Count;
    if(!Map||Count<Stations.Num()||Count>512||Map->Surfaces.Num()<=31)return false;
    const bool DetailedBlocks=Map->DistrictHeights.Num()==Count;
    Map->StreetClearance.Init(false,Lan::N*Lan::N);
    auto Reserve=[&](FVector Point,int Radius)
    {
        const int X=FMath::FloorToInt(Point.X*.01)+1024,Y=FMath::FloorToInt(Point.Y*.01)+1024;
        for(int Row=Y-Radius;Row<=Y+Radius;++Row)
            if(Row>=0&&Row<Lan::N&&X>=Radius&&X+Radius<Lan::N)
                Map->StreetClearance.SetRange(Row*Lan::N+X-Radius,2*Radius+1,true);
    };
    // Road samples are at most one diagonal of the two-metre grid apart.
    for(const auto& Road:PoliceRoads)
        for(const auto& Point:Road.Points)Reserve(Point,3);
    auto* Parent=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Lanwan/M_LanScan.M_LanScan"));
    if(!Parent)return false;
    auto* Boards=UMaterialInstanceDynamic::Create(Parent,Map);
    for(int I=0;I<Count;++I)
    {
        int District=0,Role=0,Parts=0;
        FVector3f Origin;
        FIslandPrecinct Site;
        In<<District<<Role<<Site.Yaw;
        In.Serialize(&Origin,12);In<<Site.Name<<Parts;
        if(In.IsError()||!Stations.IsValidIndex(District)||Role<0||Role>5||Origin.ContainsNaN()||Parts<1||Parts>32)return false;
        auto& Office=Stations[District];
        Site.Center=FVector(Origin);
        // Include the rear wall, sidewalk, opposite verge and overhanging branches.
        Reserve(Site.Center,8);
        Reserve(Site.Point(1000,0,0),8);
        auto* Body=NewObject<UProceduralMeshComponent>(Map);
        Body->SetMobility(EComponentMobility::Static);
        Body->SetWorldLocationAndRotation(Site.Center,FRotator(0,Site.Yaw+90,0));
        Body->SetCollisionProfileName(TEXT("BlockAll"));
        Body->SetCullDistance(42000);
        TArray<FVector> Solid;
        TArray<int> Faces;
        for(int J=0;J<Parts;++J)
        {
            int M=0,N=0,K=0;In<<M<<N<<K;
            if(In.IsError()||M<0||M>31||N<3||N>100000||K<3||K%3||K>300000||44*N+4*K>In.TotalSize()-In.Tell())return false;
            // Preserve the live sign atlas, dispatch routes, door IDs, staff
            // and block map. The matching Union layer streams the rest once.
            if(DetailedBlocks&&M!=31){In.Seek(In.Tell()+44*N+4*K);continue;}
            TArray<FVector> V,Normals;TArray<FColor> Colors;TArray<FVector2D> UV;TArray<int> Tri;
            for(int A=0;A<N;++A)
            {
                float B[11];In.Serialize(B,sizeof(B));
                V.Emplace(B[0]*100,B[1]*100,B[2]*100);
                Normals.Emplace(B[3],B[4],B[5]);
                Colors.Add(FLinearColor(B[6],B[7],B[8]).ToFColor(false));UV.Emplace(B[9],B[10]);
            }
            Tri.SetNumUninitialized(K);In.Serialize(Tri.GetData(),4*K);
            if(In.IsError())return false;
            for(int A:Tri)
            {
                if(!V.IsValidIndex(A))return false;
                if(M!=31)Faces.Add(Solid.Num()+A);
            }
            if(M!=31)Solid.Append(V);
            Body->CreateMeshSection(M,V,Tri,Normals,UV,Colors,{},false);
            Body->SetMaterial(M,M==31?Boards:Map->Surfaces[M].Get());
        }
        // Cook the collision only once, after collecting all of the visible sections.
        if(!DetailedBlocks)
        {
            Body->CreateMeshSection(32,Solid,Faces,{},{},{},{},true);
            Body->SetMeshSectionVisible(32,false);
        }
        else Body->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Body->RegisterComponent();
        auto& Block=Blocks.AddDefaulted_GetRef();
        Block.Center=FVector2D(Site.Center);
        Block.Height=DetailedBlocks?Map->DistrictHeights[I]:FMath::RoundToInt(Body->Bounds.BoxExtent.Z*2.);
        for(const auto& Offset:{FVector2D(-380,-495),FVector2D(380,-495),FVector2D(380,495),FVector2D(-380,495)})
            Block.Outline.Emplace(Site.Point(Offset.X,Offset.Y,0));
        Block.Radius=630;
        Block.Indices={0,1,2,0,2,3};
        auto& Room=Rooms.AddDefaulted_GetRef();
        Room.Role=Role;
        if(Site.Name.EndsWith(TEXT("游戏厅")))Room.ActivitySound=TEXT("Arcade");
        else if(Site.Name.EndsWith(TEXT("电影院")))Room.ActivitySound=TEXT("Projector");
        else if(Site.Name.EndsWith(TEXT("机修厂")))Room.ActivitySound=TEXT("Tools");
        else if(Role==5)Room.ActivitySound=TEXT("Register");
        else if(Role==4||Role==1)Room.ActivitySound=TEXT("Keys");
        else if(Role==2)Room.ActivitySound=TEXT("Crockery");
        else Room.ActivitySound=TEXT("Latch");
        Room.A=Site.Point(-218,-108,2);Room.B=Site.Point(-176,90,2);
        if(DetailedBlocks&&Room.ActivitySound==TEXT("Projector"))
        {
            // Keep the attendant at the side of the screen. The original
            // office strip would leave them standing among the seats.
            Room.A=Site.Point(-236,-313,2);
            Room.B=Site.Point(-152,-286,2);
        }
        else if(DetailedBlocks&&Site.Name.EndsWith(TEXT("机修厂")))
        {
            Room.A=Site.Point(-118,199,2);
            Room.B=Site.Point(-124,-173,2);
        }
        if(DetailedBlocks&&Role==0)
        {
            // The row houses have their own street-facing door. The knock
            // point is the real pivot, in front of the galley and living
            // room. Never erect a second, free-standing flat inside.
            Room.HomeStyle=-2;
            Room.Landing=Site.Point(328.1,-74,0);
            Room.A=Site.Point(70,62,2);
            Room.B=Site.Point(214,17,2);
        }
        if(Role==4)
        {
            Room.Door=Office.Door;
            Addresses[Room.Door]=Office.Name+TEXT("区 ")+Site.Name;
        }
        else
        {
            Room.Door=Doors.Add(Site.Point(550,0,0));
            Addresses.Add(Office.Name+TEXT("区 ")+Site.Name);
        }
        for(int X=-4;X<=4;++X)for(int Y=-5;Y<=5;++Y)
        {
            FVector Point=Site.Point(X*100,Y*100,0);
            int Index=FMath::FloorToInt(Point.X/100.)+1024+Lan::N*(FMath::FloorToInt(Point.Y/100.)+1024);
            if(!Roof.IsValidIndex(Index))return false;
            Roof[Index]=1;
            (*Cost)[Index]=0;
        }
    }
    int Size=0;In<<Size;
    if(In.IsError()||Size<=0||Size>8000000||Size!=In.TotalSize()-In.Tell())return false;
    TArray<uint8> PNG;PNG.SetNumUninitialized(Size);In.Serialize(PNG.GetData(),Size);
    auto* Labels=FImageUtils::ImportBufferAsTexture2D(PNG);
    if(!Labels)return false;
    Boards->SetTextureParameterValue(TEXT("Albedo"),Labels);
    if(const auto* Station=MotorStation())
    {
        Reserve(Station->Point(2230,-400,0),11);
        PrecinctYard::Build(*Map,*Station,Map->Surfaces);
    }
    Map->ClearStreetPlants();
    UE_LOG(LogTemp,Display,TEXT("POLICE_BLOCKS districts=%d buildings=%d roads=%d"),Stations.Num(),Count,PoliceRoads.Num());
    return !In.IsError();
}
void FLanwan::ClearUnits(ARidgePawn& P)
{
    for(auto& U:Units)
    {
        HideCar(P,U.Car);
        for(int J=0;J<U.Crew;++J)
        {
            auto& Officer=U.Officers[J];
            int Key=U.FirstKey+J;
            if(World.Injuries.FindRef(Key)>=100)Lay(P,Key,Officer.Figure,Officer.Feet,Officer.Heading,TEXT("Q17"),17);
            else Leave(P,Key,Officer.Figure,Officer.Feet,Officer.Heading,TEXT("Q17"),17);
            World.Injuries.Remove(Key);World.FatalAt.Remove(Key);World.Converted.Remove(Key);
            GuardFire.Remove(Key);Cover.Remove(Key);ReactionUntil.Remove(Key);
        }
    }
    Units.Reset();
    World.Calls.Reset();
}
void FLanwan::Dispatch(ARidgePawn* ListenerPawn)
{
    // The log fixes crew identities and start times even if a different site is cleared before saving.
    auto Send=[&](const FPoliceCall& Call,int Slot){
        if(!PoliceRoads.IsValidIndex(Call.Route))return;
        if(Slot>=Units.Num())Units.SetNum(Slot+1);
        auto& U=Units[Slot];
        U=FPoliceUnit();
        static_cast<FPoliceCall&>(U)=Call;
        U.FirstKey=11000+Slot*2;
        U.Car.Index=U.FirstKey;U.Car.Police=true;
        const auto& Road=PoliceRoads[Call.Route];
        if(Road.Points.Num()<2||Road.Points.Num()!=Road.Arc.Num())return;
        U.ReportStop=Road.Arc.Last();
        // A witness may report an incident on the way to the road's original
        // endpoint. Pull up short of the reported position, preserving the road.
        for(auto& Z:World.Wild)if(Z.HP&&Z.DispatchRoute==Call.Route)
        {
            if(FVector::DistSquared2D(Z.Position,Road.Points.Last())>4500.*4500.)
            {
                double Best=1400.*1400.;
                for(int I=0;I<Road.Points.Num();++I)
                {
                    const double D=FVector::DistSquared2D(Road.Points[I],Z.Position);
                    if(D<Best){Best=D;U.ReportStop=FMath::Max(0.,Road.Arc[I]-750.);}
                }
            }
            break;
        }
        const auto* S=MotorStation();
        if(S&&S->Door==Road.Start)
        {
            for(int Bay:{Call.Crew==2?1:0,2,Call.Crew==2?0:1})
            {
                if(Pursuit.Bay==Bay||Units.ContainsByPredicate([Bay](const auto& Other){return Other.Bay==Bay;}))continue;
                U.Bay=Bay;
                U.Car=MoveTemp(MotorPool[Bay]);MotorPool[Bay]=FIslandTraveller();
                U.Car.Police=true;U.Car.Parked=false;U.Car.Index=11000+Bay*2;
                LeaveYard(*S,U,Road);
                break;
            }
        }
    };
    if(!Units.Num())for(int J=0;J<World.Calls.Num();++J)Send(World.Calls[J],J);
    TMap<int,int> Groups;
    for(auto& Z:World.Wild)
    {
        if(!Z.HP||Z.DispatchRoute<INDEX_NONE)continue;
        if(!PoliceRoads.IsValidIndex(Z.DispatchRoute))
        {
            double Best=DBL_MAX;
            for(int K=0;K<PoliceRoads.Num();++K)
            {
                const double D=FVector::DistSquared2D(Z.Position,PoliceRoads[K].Points.Last());
                if(D<Best){Best=D;Z.DispatchRoute=K;}
            }
        }
        if(PoliceRoads.IsValidIndex(Z.DispatchRoute))++Groups.FindOrAdd(Z.DispatchRoute);
    }
    TSet<int> Notified;
    for(const auto& Call:Groups)
    {
        for(int Car=0;Car<CarsFor(Call.Value);++Car)
        {
            const int Existing=Units.IndexOfByPredicate([&](const FPoliceUnit& Unit){return Unit.Route==Call.Key&&Unit.Order==Car;});
            if(Existing>=0&&!Units[Existing].Released)continue;
            if(Existing<0&&World.Calls.Num()>=FLanWorld::WildLimit)continue;
            FPoliceCall U;
            U.Route=Call.Key;U.Order=Car;U.Crew=Call.Value-2*Car>=2?2:1;
            U.Depart=World.Time+24.*IslandActions::Seconds;
            for(const auto& Previous:Units)
                if(!Previous.Released&&PoliceRoads[Previous.Route].Start==PoliceRoads[U.Route].Start)
                    U.Depart=FMath::Max(U.Depart,Previous.Depart+24.*1.4);
            const int Slot=Existing>=0?Existing:World.Calls.Add(U);
            World.Calls[Slot]=U;
            Send(U,Slot);
            const int Station=PoliceRoads[U.Route].Start;
            if(ListenerPawn&&!Notified.Contains(Station))
            {
                Notified.Add(Station);
                CueAt(*ListenerPawn,TEXT("Dispatch"),Doors[Station]+FVector(0,0,120),.46f);
            }
            UE_LOG(LogTemp,Display,TEXT("POLICE_REPORT station=%d route=%d threats=%d car=%d/%d crew=%d"),
                PoliceRoads[U.Route].Start,U.Route,Call.Value,Car+1,CarsFor(Call.Value),U.Crew);
        }
    }
}
void FLanwan::SendPatrol(const FVector& Destination)
{
    int Selected=INDEX_NONE;
    double BestScore=DBL_MAX,StopAt=0.;
    for(int I=0;I<PoliceRoads.Num();++I)
    {
        const auto& Road=PoliceRoads[I];
        if(Road.Points.Num()<2||Road.Points.Num()!=Road.Arc.Num())continue;
        for(int J=1;J<Road.Points.Num();++J)
        {
            const double Score=FVector::Dist2D(Destination,Road.Points[J])+Road.Arc[J]*.05;
            if(Score<BestScore){BestScore=Score;Selected=I;StopAt=Road.Arc[J];}
        }
    }
    if(Selected<0)return;
    const auto& Road=PoliceRoads[Selected];
    Pursuit=FPoliceUnit();
    auto& U=Pursuit;
    U.Route=Selected;U.FirstKey=10010;U.Depart=FMath::Max(World.CallAt,World.Time+24.*IslandActions::Seconds);
    U.ReportStop=FMath::Max(FMath::Min(StopAt,150.),StopAt-520.);
    if(const auto* S=MotorStation();S&&S->Door==Road.Start)
    {
        for(int Bay:{0,2,1})
        {
            if(Units.ContainsByPredicate([Bay](const auto& Other){return Other.Bay==Bay;}))continue;
            U.Bay=Bay;
            U.Car=MoveTemp(MotorPool[Bay]);MotorPool[Bay]=FIslandTraveller();
            LeaveYard(*S,U,Road);
            break;
        }
        if(U.Bay==INDEX_NONE){U.Route=INDEX_NONE;return;}
    }
    U.Car.Index=U.FirstKey;U.Car.Police=true;U.Car.Parked=false;
    World.CallAt=U.Depart;
    World.Injuries.Remove(U.FirstKey);World.FatalAt.Remove(U.FirstKey);
    ChasePlan=TFuture<TArray<FVector2D>>();
}

void FLanwan::Apprehend(ARidgePawn& P,FIslandResponse& Officer,float Dt)
{
    const FVector Here=P.GetActorLocation(),Lift(0,0,90);
    auto* Scene=P.GetWorld();
    FCollisionQueryParams Query(NAME_None,false,&P);
    for(const auto& Space:PersonalSpace)if(Space.Value.IsValid())Query.AddIgnoredComponent(Space.Value.Get());
    const bool Clear=!Scene->LineTraceTestByChannel(Officer.Feet+Lift,Here,ECC_Visibility,Query);
    const double Range=FVector::Dist(Officer.Feet+Lift,Here);
    const bool InTransport=InCar()||P.Island->OnBus()||P.Island->OnTrain()||P.Island->OnScenicRide();
    const FVector Previous=Officer.Feet;
    if(Clear&&Range<185.&&!InTransport&&P.Health>0)
    {
        World.Warrants.Remove(Id);
        World.WantedUntil=World.CallAt=0.;
        DetainedUntil=World.Time+120.;
        P.GetCharacterMovement()->StopMovementImmediately();
        Say(TEXT("已被巡警抓获    暂时限制行动"));
    }
    else
    {
        if(ChasePlan.IsValid()&&ChasePlan.IsReady())
        {
            Officer.Route=ChasePlan.Get();Officer.Next=0;
        }
        if((!Clear||Range>1800.)&&Cost&&!ChasePlan.IsValid()&&World.Time>=Officer.Strike)
        {
            Officer.Strike=World.Time+72.;
            ChasePlan=Async(EAsyncExecution::ThreadPool,[Grid=Cost,Net=Itinerary,StartCm=FVector2D(Officer.Feet),
                To=FVector2D(Here),When=World.Time,Dry=LandOnly](){
                return Net?Net->Plan(*Grid,StartCm,To,When,false,Lan::Solve,Dry):Lan::Solve(*Grid,StartCm,To);
            });
        }
        while(Officer.Route.IsValidIndex(Officer.Next)&&
              FVector2D::Distance(FVector2D(Officer.Feet),Officer.Route[Officer.Next])<115.)++Officer.Next;
        FVector GoalPoint=Here;
        if((!Clear||Range>1800.)&&Officer.Route.IsValidIndex(Officer.Next))
            GoalPoint=FVector(Officer.Route[Officer.Next],Officer.Feet.Z);
        const double Bearing=(GoalPoint-Officer.Feet).Rotation().Yaw;
        for(double Angle:{0.,35.,-35.,75.,-75.,105.,-105.})
        {
            FVector Next=Previous+FRotator(0,Bearing+Angle,0).Vector()*FMath::Min(Dt,.08f)*450.;
            FHitResult Floor;
            if(!Scene->LineTraceSingleByChannel(Floor,Next+Lift,Next-FVector(0,0,100),ECC_Pawn,Query)||
               Floor.ImpactNormal.Z<.72||ARidgeIsland::VehicleRoof(Floor))continue;
            Next.Z=Floor.ImpactPoint.Z+1.;
            if(FMath::Abs(Next.Z-Previous.Z)>36.||Scene->SweepTestByChannel(Previous+Lift,Next+Lift,
               FQuat::Identity,ECC_Pawn,FCollisionShape::MakeCapsule(25,78),Query))continue;
            Officer.Feet=Next;break;
        }
    }
    const bool Moving=!Previous.Equals(Officer.Feet);
    if(Moving&&(Officer.Backtrack.IsEmpty()||FVector::DistSquared(Officer.Backtrack.Last(),Previous)>32.*32.))
        Officer.Backtrack.Add(Previous);
    Officer.Heading=(Moving?Officer.Feet-Previous:Here-Previous).Rotation().Yaw;
    const int Clip=Moving?ResidentPose::Run:ResidentPose::Idle;
    P.Island->StreetPose(Officer.Figure,TEXT("Q17"),Officer.Feet,Officer.Heading,Moves.GetData(),
        StrideFrame(P,10010,17,Officer.Feet,Clip,ClipStart[Clip]+int(World.Time*1.25)%ClipCount[Clip]),true,-36.f);
}

void FLanwan::Reinforce(ARidgePawn& P,float Dt)
{
    Standby(P);
    if(Units.IsEmpty()&&Pursuit.Route<0)return;
    static const FRidgeBallistics USP=FRidgeBallistics::For(TEXT("usp"),0);
    auto* Map=P.Island.Get();auto* Scene=P.GetWorld();
    const FVector Here=P.GetActorLocation(),Lift(0,0,90);
    FCollisionQueryParams Q(NAME_None,false,&P);
    for(const auto& It:PersonalSpace)if(It.Value.IsValid())Q.AddIgnoredComponent(It.Value.Get());
    const double Now=World.Time;
    bool Resend=false;
    for(int PatrolIndex=Pursuit.Route>=0?-1:0;PatrolIndex<Units.Num();++PatrolIndex)
    {
        const bool IsChase=PatrolIndex<0;
        auto& U=IsChase?Pursuit:Units[PatrolIndex];
        auto& A=U.Car;
        const auto& PathToSite=PoliceRoads[U.Route];
        if(PathToSite.Points.Num()<2||PathToSite.Points.Num()!=PathToSite.Arc.Num())continue;
        auto Hide=[&]()
        {
            if(A.Vehicle.IsValid())HideCar(P,A);
            for(auto& O:U.Officers)if(O.Figure)Map->StreetPose(O.Figure,FString(),O.Feet,0,nullptr,0,false);
        };
        if(U.Released||Now<U.Depart-24.*IslandActions::Seconds)continue;
        int Target=INDEX_NONE;
        double Best=DBL_MAX;
        if(!IsChase)for(int I=0;I<World.Wild.Num();++I)
        {
            const auto& Z=World.Wild[I];
            if(!Z.HP||Z.DispatchRoute!=U.Route)continue;
            const double Dist=FVector::DistSquared2D(Z.Position,PathToSite.Points.Last());
            if(Dist<Best){Best=Dist;Target=I;}
        }
        const double Lead=U.Exit.Arc.Num()?U.Exit.Arc.Last():0.;
        const bool Seen=A.Vehicle.IsValid()&&A.Vehicle->WasRecentlyRendered(.6f);
        auto Release=[&]()
        {
            Hide();
            U.Released=true;U.Bay=INDEX_NONE;U.Obstructed=false;
            Resend|=Target>=0;
        };
        if(IsChase&&World.Injuries.FindRef(U.FirstKey)>=100)
        {
            auto& Officer=U.Officers[0];
            Lay(P,U.FirstKey,Officer.Figure,Officer.Feet,Officer.Heading,TEXT("Q17"),17);
            if(!Seen&&FVector::Dist2D(A.Feet,Here)>18000.){Release();World.CallAt=0.;}
            continue;
        }
        if((IsChase?World.WantedUntil<=Now||P.Health<=0:Target<0)||U.Returning)
        {
            if((!IsChase||!U.Officers[0].Figure||FVector::Dist2D(U.Officers[0].Feet,Here)>18000.)&&
               U.CanRetire(A.Vehicle.IsValid(),Seen,FVector::Dist2D(A.Feet,Here)))
            {Release();continue;}
            if(A.Beacon.IsValid())A.Beacon->SetVisibility(false);
            if(U.Arrived&&!U.Returning)
            {
                bool Ready=true;
                int DriverSeat=INDEX_NONE;
                for(int J=0;J<U.Crew;++J)
                {
                    auto& O=U.Officers[J];
                    const int Key=U.FirstKey+J;
                    if(World.Injuries.FindRef(Key)>=100)
                    {
                        Lay(P,Key,O.Figure,O.Feet,O.Heading,TEXT("Q17"),17);
                        continue;
                    }
                    if(DriverSeat==INDEX_NONE)DriverSeat=J;
                    if(O.Feet.IsZero())continue;
                    // Follow the same corners back, rather than cutting through
                    // the vehicle or a building on a direct line to the door.
                    while(O.Backtrack.Num()&&FVector::DistSquared(O.Feet,O.Backtrack.Last())<4.)
                        O.Backtrack.Pop();
                    if(O.Backtrack.Num())
                    {
                        Ready=false;
                        const FVector To=O.Backtrack.Last()-O.Feet;
                        const FVector Next=O.Feet+To.GetClampedToMaxSize(360.*FMath::Min(Dt,.08f));
                        if(!Scene->SweepTestByChannel(O.Feet+Lift,Next+Lift,FQuat::Identity,ECC_Pawn,
                            FCollisionShape::MakeCapsule(25,78),Q))O.Feet=Next;
                        O.Heading=To.Rotation().Yaw;
                    }
                    const int Clip=O.Backtrack.Num()?ResidentPose::Run:ResidentPose::Idle;
                    Map->StreetPose(O.Figure,TEXT("Q17"),O.Feet,O.Heading,Moves.GetData(),
                        StrideFrame(P,Key,17,O.Feet,Clip,ClipStart[Clip]+int(Now*1.25+J*7)%ClipCount[Clip]),true,-36.f);
                }
                if(!Ready||DriverSeat==INDEX_NONE)continue;
                U.BoardTime+=Dt;
                for(int J=0;J<U.Crew;++J)if(World.Injuries.FindRef(U.FirstKey+J)<100)
                {
                    auto& O=U.Officers[J];
                    if(!O.Feet.IsZero())Rider(P,A,O.Figure,TEXT("Q17"),A.Feet,A.Facing,
                        U.BoardTime/IslandActions::Seconds,J?1:-1,O.Feet);
                }
                if(U.BoardTime<IslandActions::Seconds)continue;
                Swap(A.Driver,U.Officers[DriverSeat].Figure);
                U.Arrived=false;
            }
            if(!U.Returning){A.Drift=-A.Drift;A.DriftTo=A.Drift;A.DriftLeft=500.;}
            U.Returning=true;
            if(U.Along<=0.)
            {
                if(U.Bay!=INDEX_NONE)
                {
                    if(A.Driver)Leave(P,U.FirstKey,A.Driver,A.Feet+FRotator(0,A.Facing,0).RotateVector(FVector(10,-158,0)),A.Facing,TEXT("Q17"),17);
                    if(U.Officers[1].Figure)Leave(P,U.FirstKey+1,U.Officers[1].Figure,A.Feet+FRotator(0,A.Facing,0).RotateVector(FVector(10,158,0)),A.Facing,TEXT("Q17"),17);
                    A.Parked=true;
                    MotorPool[U.Bay]=MoveTemp(A);A=FIslandTraveller();
                    Release();
                }
                else if(!Seen&&FVector::Dist2D(A.Feet,Here)>1600.)Release();
                continue;
            }
        }
        if(IsChase&&!U.Arrived&&!U.Returning&&Now>=U.NextShot)
        {
            // Re-evaluate only the road ahead. Never jump backwards to a
            // new route origin when the suspect turns or changes vehicles.
            U.NextShot=Now+12.;
            const double RoadProgress=FMath::Max(0.,U.Along-Lead);
            double Shortest=DBL_MAX;
            for(int J=1;J<PathToSite.Arc.Num();++J)
            {
                if(PathToSite.Arc[J]<RoadProgress)continue;
                const double Gap=FVector::DistSquared2D(Here,PathToSite.Points[J]);
                if(Gap>=Shortest)continue;
                Shortest=Gap;
                U.ReportStop=FMath::Max(RoadProgress,FMath::Max(150.,PathToSite.Arc[J]-520.));
            }
            if(U.Obstructed&&A.Blocked>2.&&FVector::Dist2D(A.Feet,Here)<800.)
                U.ReportStop=RoadProgress;
        }
        const double Stop=Lead+FMath::Max(0.,U.ReportStop-U.Order*740.);
        const double Elapsed=(Now-U.Depart)/24.;
        const double Speed=1450.;
        const double Roll=Lead>0?Lead/520.+.5:0.;
        double Travel=Elapsed*Speed;
        if(Lead>0)
        {
            // Ease out of the compound at 5.2 m/s, then accelerate on the road.
            const double T=Elapsed-Roll;
            Travel=T<0?(Elapsed<1?260.*Elapsed*Elapsed:520.*(Elapsed-.5)):
                Lead+(T<2?T*(520.+T*(Speed-520.)*.25):T*Speed-(Speed-520.));
        }
        if(Elapsed<0)Travel=0;
        const double Brake=FMath::Min(350.,Stop*.25);
        if(Brake>0&&Travel>Stop-Brake)
            Travel=Stop-FMath::Square(FMath::Max(0.,Stop+Brake-Travel))/(4.*Brake);
        const double Along=U.Returning?U.ReturnStep(Dt,Lead):FMath::Clamp(Travel,0.,Stop);
        const bool Leaving=Along<Lead;
        const auto& Lane=Leaving?U.Exit:PathToSite;
        const double Offset=Leaving?Along:Along-Lead;
        int Lo=0,Hi=Lane.Points.Num()-1;
        while(Hi-Lo>1)
        {
            const int Mid=(Lo+Hi)/2;
            if(Lane.Arc[Mid]<Offset)Lo=Mid;else Hi=Mid;
        }
        const FVector Segment=Lane.Points[Hi]-Lane.Points[Lo];
        // Reverse into the station stall, keeping its original outward heading.
        const FVector V=U.Returning?-Segment:Segment;
        FVector At=Lane.Points[Lo]+Segment*((Offset-Lane.Arc[Lo])/FMath::Max(.1f,Lane.Arc[Hi]-Lane.Arc[Lo]));
        const bool WasAtScene=U.Arrived;
        U.Arrived=!U.Returning&&Along>=Stop;
        U.Obstructed=false;
        if(!IsChase&&!U.Returning&&!Seen&&FVector::Dist2D(At,Here)>10000&&
           (!U.Arrived||FVector::Dist2D(World.Wild[Target].Position,Here)>8400))
        {
            auto& Z=World.Wild[Target];
            Hide();
            // Resolve distant engagements only after a full drive and search. Do not kill a visible target remotely.
            if(U.Arrived&&Elapsed>Roll+(Stop-Lead)/Speed+22&&Now>=U.NextShot)
            {
                U.NextShot=Now+24.*.52;
                for(int J=0;J<U.Crew;++J)
                {
                    if(World.Injuries.FindRef(U.FirstKey+J)>=100)continue;
                    Z.HP=FMath::Max(0,Z.HP-USP.Loss(1400,1,1));
                }
                if(!Z.HP&&Bodies[Target].Hit.IsValid())Bodies[Target].Hit->SetCollisionEnabled(ECollisionEnabled::NoCollision);
            }
            continue;
        }
        if(!CarModel.IsValid())continue;
        const FRotator Heading=(Leaving?Segment:V).Rotation();
        if(A.Vehicle.IsValid()&&!U.Arrived&&(U.Returning||Elapsed>0))
        {
            const FVector Forward=V.GetSafeNormal2D(),Side(-Forward.Y,Forward.X,0);
            const FVector LanePoint=At;
            At+=Side*A.Drift;
            FRoadBlock Obstacle;
            double Nearest=DBL_MAX;
            auto CheckFront=[&](const FVector& Point,double Range,double Half){
                const FVector Gap=Point-At;
                const double Ahead=Gap|Forward;
                if(FMath::Abs(Gap.Z)<175.&&Ahead>0.&&Ahead<Range&&Ahead<Nearest&&FMath::Abs(Gap|Side)<Half+100.)
                {
                    Obstacle={FRoadBlock::Fixed,Point,Half};
                    Nearest=Ahead;
                }
            };
            CheckFront(Here,395.,52.);
            CheckFront(World.CarPos,550.,108.);
            for(int K:LocalTraffic)if(Travellers[K].Vehicle.IsValid())
                CheckFront(Travellers[K].VehiclePoint(),535.,105.);
            for(const auto& Other:Units)if(&Other!=&U&&Other.Car.Vehicle.IsValid())
                CheckFront(Other.Car.Feet,535.,105.);
            U.Obstructed=Nearest<DBL_MAX;
            const bool Turning=U.Returning&&FMath::Abs(FMath::FindDeltaAngleDegrees(double(A.Facing),Heading.Yaw))>40.;
            if(U.Obstructed||Turning)
            {
                At=A.Feet;
                if(!U.Returning)
                {
                    U.Depart+=24.*Dt;
                    if(!IsChase)World.Calls[(U.FirstKey-11000)/2].Depart=U.Depart;
                }
                A.Blocked+=Dt;
                if(!Turning&&A.Blocked>StreetYield::Patience&&Now>=A.Replan)
                {
                    A.Replan=Now+6.;
                    double Room=0.;
                    if(RoadBypass(*this,P,-U.FirstKey,LanePoint,Forward,Obstacle,Room))
                    {A.DriftTo=Room;A.DriftLeft=1100.;}
                }
            }
            else
            {
                A.Blocked=0.;
                A.DriftLeft=FMath::Max(0.,A.DriftLeft-FMath::Abs(U.Along-Along));
                if(A.DriftLeft<=0.)A.DriftTo=0.;
                U.Along=Along;
            }
            const double Shift=FMath::FInterpConstantTo(A.Drift,A.DriftTo,double(Dt),115.);
            At+=Side*(Shift-A.Drift);
            A.Drift=Shift;
        }
        else U.Along=Along;
        // Changing lane tangents must not snap a bypass offset across a bend.
        // Base the ground probe on route height, never the last chassis lift.
        if(A.Vehicle.IsValid()&&!WasAtScene)
        {
            const FVector Gap=At-A.Feet;
            const double Limit=1550.*FMath::Min(.08f,Dt);
            if(Gap.SizeSquared2D()>Limit*Limit)
            {
                At=A.Feet+Gap.GetClampedToMaxSize2D(Limit);
                if(U.Arrived)U.Arrived=false;
            }
        }
        const bool PullingIn=!WasAtScene&&A.Vehicle.IsValid()&&U.Arrived;
        At.Z=Lane.Points[Lo].Z+Segment.Z*((Offset-Lane.Arc[Lo])/FMath::Max(.1f,Lane.Arc[Hi]-Lane.Arc[Lo]));
        FCollisionQueryParams GroundQ=Q;
        if(A.Hull.IsValid())GroundQ.AddIgnoredComponent(A.Hull.Get());
        A.Facing=A.Vehicle.IsValid()?FMath::FixedTurn(A.Facing,Heading.Yaw,Dt*185.):Heading.Yaw;
        // Fit both axles to the rendered terrain, including the cross-slope at the kerb.
        const FRotator Flat(0,A.Facing,0);
        auto Tyre=[&](double X,double Y){
            FVector Spot=At+Flat.RotateVector(FVector(X,Y,0));
            FHitResult Floor;
            if(Scene->LineTraceSingleByChannel(Floor,Spot+FVector(0,0,128),Spot-FVector(0,0,210),ECC_WorldStatic,GroundQ)
                &&Floor.ImpactNormal.Z>.68)return Floor.ImpactPoint.Z;
            return Spot.Z;
        };
        const double FL=Tyre(144,-78),FR=Tyre(144,78),RL=Tyre(-144,-78),RR=Tyre(-144,78);
        At.Z=(FL+FR+RL+RR)*.25+1;
        const FRotator Turn(FMath::RadiansToDegrees(FMath::Atan2(FL+FR-RL-RR,576.)),A.Facing,
                             FMath::RadiansToDegrees(FMath::Atan2(FL+RL-FR-RR,312.)));
        A.Feet=At;
        if(!A.Vehicle.IsValid())ShowCar(P,A,(U.Bay==INDEX_NONE?U.Crew==2:U.Bay==1)&&DeliveryVan.IsValid());
        A.Vehicle->SetWorldLocationAndRotation(At,Turn);
        if(PullingIn)CueAt(P,TEXT("Brake"),At+Lift,.46f,U.Crew==2?.88f:1.f);
        if(A.Beacon.IsValid())
        {
            A.Beacon->SetVisibility(!U.Returning);
            A.Beacon->SetLightColor(int(Now*.17)%2?FLinearColor(.02,.14,1):FLinearColor(1,.04,.02));
        }
        if(!U.Arrived)
        {
            U.DismountAt=-1.;
            const double Progress=FMath::Clamp(1.+Elapsed/IslandActions::Seconds,0.,1.);
            Rider(P,A,A.Driver,TEXT("Q17"),At,A.Facing,Progress,-1,At+Turn.RotateVector(FVector(10,-158,0)));
            if(U.Crew>1&&(!U.Returning||U.Officers[1].Figure))Rider(P,A,U.Officers[1].Figure,TEXT("Q17"),At,A.Facing,Progress,1,At+Turn.RotateVector(FVector(10,158,0)));
            continue;
        }
        if(U.DismountAt<0.)U.DismountAt=PullingIn?Now:Now-24.*IslandActions::Seconds;
        if(A.Driver)Swap(A.Driver,U.Officers[0].Figure);
        if(A.Driver)Map->StreetPose(A.Driver,FString(),At,0,nullptr,0,false);
        for(int J=0;J<U.Crew;++J)
        {
            auto& O=U.Officers[J];
            const int Key=U.FirstKey+J;
            if(World.Injuries.FindRef(Key)>=100)
            {
                Lay(P,Key,O.Figure,O.Feet,O.Heading,TEXT("Q17"),17);
                continue;
            }
            auto Walkable=[&](FVector& Point){
                FHitResult H;
                if(!Scene->LineTraceSingleByChannel(H,Point+Lift,Point-FVector(0,0,175),ECC_Pawn,Q)||H.ImpactNormal.Z<.72)return false;
                Point.Z=H.ImpactPoint.Z+1;
                return FVector::DistSquared2D(Point,Here)>80.*80.&&
                    !Scene->OverlapBlockingTestByChannel(Point+Lift,FQuat::Identity,ECC_Pawn,FCollisionShape::MakeCapsule(25,78),Q);
            };
            if(O.Feet.IsZero())
            {
                for(double X:{45.,-60.,185.,-185.,290.,-290.,340.,-340.})
                {
                    FVector Exit=At+Turn.RotateVector(FVector(X,J?167:-167,0));
                    if(Walkable(Exit))
                    {
                        O.Feet=Exit;
                        if(PullingIn)CueAt(P,TEXT("CruiserDoor"),Exit+Lift,.51f,J?1.09f:.93f);
                        break;
                    }
                }
                if(O.Feet.IsZero())continue;
            }
            const double Out=(Now-U.DismountAt)/(24.*IslandActions::Seconds);
            const int Side=J?1:-1;
            if(Out<1.)
            {
                Rider(P,A,O.Figure,TEXT("Q17"),At,A.Facing,1.-Out,Side,O.Feet);
                continue;
            }
            if(A.Leaves[J].Last>0)Swing(P,A.Vehicle.Get(),A.Leaves[J],Side,0.);
            if(IsChase){Apprehend(P,O,Dt);continue;}
            auto& Z=World.Wild[Target];
            // When the threat closes in, aim high on alternate shots.
            const bool High=FVector::DistSquared2D(Z.Position,O.Feet)<1150.*1150.&&O.Ammo%2==1;
            FVector Aim=Z.Position+FVector(0,0,High?152:128);
            FVector Muzzle=O.Feet+FVector(0,0,146);
            const FRotator Facing=(Aim-Muzzle).Rotation();
            O.Heading=Facing.Yaw;
            FCollisionQueryParams SightQ=Q;
            if(Bodies[Target].Hit.IsValid())SightQ.AddIgnoredComponent(Bodies[Target].Hit.Get());
            const bool Clear=!Scene->LineTraceTestByChannel(Muzzle,Aim,ECC_Visibility,SightQ);
            const double D=FVector::Dist(Muzzle,Aim);
            const FVector BeforeStep=O.Feet;
            bool Run=false,Backpedal=false;
            if(Clear&&D<610)
            {
                for(double Angle:{180.,132.,-132.,90.,-90.})
                {
                    FVector Next=O.Feet+FRotator(0,Facing.Yaw+Angle,0).Vector()*FMath::Min(.08f,Dt)*187.;
                    if(!Walkable(Next)||FMath::Abs(Next.Z-O.Feet.Z)>34||
                       Scene->SweepTestByChannel(O.Feet+Lift,Next+Lift,FQuat::Identity,ECC_Pawn,FCollisionShape::MakeCapsule(25,78),Q))continue;
                    if(U.Crew==2&&FVector::DistSquared2D(Next,U.Officers[1-J].Feet)<90.*90.)continue;
                    O.Feet=Next;Backpedal=true;break;
                }
            }
            if(!Clear||D>1950)
            {
                for(double Angle:{0.,35.,-35.,75.,-75.,105.,-105.})
                {
                    FVector Next=O.Feet+FRotator(0,Facing.Yaw+Angle,0).Vector()*FMath::Min(.08f,Dt)*415.;
                    if(!Walkable(Next)||FMath::Abs(Next.Z-O.Feet.Z)>36||
                       Scene->SweepTestByChannel(O.Feet+Lift,Next+Lift,FQuat::Identity,ECC_Pawn,FCollisionShape::MakeCapsule(25,78),Q))continue;
                    if(J&&FVector::DistSquared2D(Next,U.Officers[0].Feet)<90.*90.)continue;
                    O.Feet=Next;Run=true;break;
                }
            }
            if(!O.Feet.Equals(BeforeStep)&&
               (O.Backtrack.IsEmpty()||FVector::DistSquared(O.Backtrack.Last(),BeforeStep)>32.*32.))
                O.Backtrack.Add(BeforeStep);
            if(Clear&&D<=4100&&Z.HP&&Now>=Z.RiseAt&&Now>=O.Strike&&Now>=O.ReloadUntil)
            {
                if(!O.Ammo)O.Ammo=12;
                O.Strike=Now+24.*USP.Interval;
                CueAt(P,TEXT("UspReport"),Muzzle,.72f,1.f,7200);
                if(--O.Ammo==0)
                {
                    O.ReloadUntil=Now+24.*USP.ReloadSeconds;
                    CueAt(P,TEXT("UspMagazine"),Muzzle,.48f);
                }
                HitInfected(P,Target,Aim-Muzzle,USP,USP.Loss(D,FRidgeBallistics::HeightZone(Aim.Z-Z.Position.Z),1),Key);
            }
            const int Clip=Run?ResidentPose::Run:Backpedal?ResidentPose::Walk:ResidentPose::Idle;
            int Frame=StrideFrame(P,Key,17,O.Feet,Clip,ClipStart[Clip]+int(Now*1.25+J*7)%ClipCount[Clip]);
            if(Backpedal)Frame=ClipStart[Clip]+ClipCount[Clip]-1-(Frame-ClipStart[Clip]);
            const float Pitch=Now<O.ReloadUntil?-26.f:Facing.Pitch+(O.Strike>Now+2?4.f:0.f);
            Map->StreetPose(O.Figure,TEXT("Q17"),HitPose(Key,O.Feet,O.Heading,Scene->GetTimeSeconds()),O.Heading,Moves.GetData(),Frame,true,Pitch);
        }
    }
    if(Resend)Dispatch(&P);
}
