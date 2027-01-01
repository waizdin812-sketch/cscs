// Included after District and VillageLife. Keep save keys and pedestrian
// admission rules common to the old network, the new stops and indoor actors.
void FLanwan::StartServices(ARidgePawn& P)
{
    using namespace IslandTransit;
    if(!P.Island.IsValid()||!HomeParts||Trips.IsEmpty()||Drivers.IsEmpty())return;
    const FString Root=FPaths::ProjectContentDir()/TEXT("RidgeData");
    if(!IslandLayout::Expanded())return;
    auto Fleet=MakeShared<FStreetFleet>();
    FServices New;
    if(!New.Load(Root,Doors.Num(),P.Island->VillagePorches.Num())||!Fleet->Load(Root/TEXT("Union/Fleet.rdg")))
    {
        UE_LOG(LogTemp,Warning,TEXT("TRANSIT rejected incomplete vehicle or route layer"));
        return;
    }
    TMap<int32,int32> Desk,Apartment;
    TSet<int32> CinemaDoors;
    for(int J=0;J<Rooms.Num();++J)
    {
        if(Rooms[J].WorkOrder>=0)Desk.Add(Rooms[J].WorkOrder,J);
        if(Rooms[J].FlatOrder>=0)Apartment.Add(Rooms[J].FlatOrder,J);
        if(Rooms[J].ActivitySound==TEXT("Projector"))CinemaDoors.Add(Rooms[J].Door);
    }
    for(auto& Stop:New.Stops)
        Stop.Auditorium=CinemaDoors.Contains(Stop.Door)&&Stop.Line.IsValidIndex(Stop.Entrance);
    for(auto& S:New.Plans)
    {
        if(S.Order>=0)
        {
            const int32* J=Desk.Find(S.Order);
            if(!J||Rooms[*J].Door!=New.Stops[S.Work].Door)return;
            S.Role=*J;
        }
        if(S.Flat>=0)
        {
            const int32* J=Apartment.Find(S.Flat);
            if(!J||Rooms[*J].Door!=New.Stops[S.Start].Door)return;
            S.Apartment=*J;
        }
    }
    // Resolve the current actor from the actual hinge. Stock doors can be
    // mirrored, so the normal alone is insufficient for matching a doorway.
    TMap<int32,const IslandTransit::FStop*> Thresholds;
    for(const auto& S:New.Stops)
        if(S.Door<Rural&&S.Line.Num()>=3&&(S.Door<=238||S.Door>2306))
            Thresholds.Add(S.Door,&S);
    for(TActorIterator<ARidgeDoor> It(P.GetWorld());It;++It)
    {
        if(It->GetOwner()!=P.Island.Get()||It->ActorHasTag(TEXT("Flat")))continue;
        const FVector C=It->GetActorLocation()+It->ClosedRotation().RotateVector(FVector(0,74,0));
        for(const auto& K:Thresholds)
        {
            const FVector Foot=K.Value->Threshold();
            // Surveyed paths keep the walkable surface beneath a raised
            // sill. Allow one step only when centred on the same opening.
            const bool AtStep=K.Value->Surveyed&&C.Z>Foot.Z&&C.Z-Foot.Z<=18.&&
                FVector::DistSquared2D(C,Foot)<=1.;
            if(!Foot.Equals(C,4.)&&!AtStep)continue;
            New.Gates.Add(K.Key,*It);break;
        }
    }
    if(New.Deck.Num()>0)
    {
        // An async route may still hold the previous grid. Swap the shared
        // pointer only after validating the entire roster and fleet.
        if(!Cost.IsValid()||Cost->Num()!=Lan::N*Lan::N||Roof.Num()!=Cost->Num())return;
        auto Road=MakeShared<TArray<uint8>,ESPMode::ThreadSafe>(*Cost);
        int32 Marked=0;
        for(int32 Cell:New.Deck)
        {
            const int32 X=Cell%Lan::N-1024,Y=Cell/Lan::N-1024;
            if(Roof[Cell]&&!(X>=982&&X<1166&&Y>=-73&&Y< -65))continue;
            // Roof covers the overhead tie beam on the two towers.
            Roof[Cell]=0;
            (*Road)[Cell]=1;
            ++Marked;
        }
        Cost=MoveTemp(Road);
        UE_LOG(LogTemp,Display,TEXT("TRANSIT drivable deck cells=%d/%d"),Marked,New.Deck.Num());
    }
    TArray<FLink> HighwayLanes;
    if(P.Island->Shores.Active()&&!IslandLayout::Survey()&&
        FPaths::FileExists(Isles::Root()/TEXT("Highways.bin"))&&
        !New.Extend(Root,P.Island->Shores.Directory,HighwayLanes))
        UE_LOG(LogTemp,Warning,TEXT("TRANSIT incompatible island roads, retaining original services"));
    Transit=MoveTemp(New);
    Rides.Reset();RideNow=INDEX_NONE;
    {
        const double Began=FPlatformTime::Seconds();
        auto Net=MakeShared<RideRoads::FNetwork,ESPMode::ThreadSafe>();
        Net->Build(Transit.Links,HighwayLanes);
        RideNet=Net;
        UE_LOG(LogTemp,Display,TEXT("RIDE192 roads nodes=%d edges=%d ms=%.0f"),Net->Nodes.Num(),Net->Edges.Num(),1000.*(FPlatformTime::Seconds()-Began));
    }
    StreetCars=MoveTemp(Fleet);
    TArray<int32> Pool;
    for(int I:Drivers)if(!Travellers[I].Police&&!Travellers[I].Parked)Pool.Add(I);
    Algo::Reverse(Pool);
    const int32 Template=Travellers[Drivers[0]].Trip;
    Travellers.Reserve(Travellers.Num()+Transit.Plans.Num());
    for(int32 I=0;I<Transit.Plans.Num();++I)
    {
        auto& S=Transit.Plans[I];
        // An employee keeps the identity of the office record. Extra
        // street passengers are appended after the last patrol bay.
        if(S.Role<0&&!Pool.IsEmpty())
        {
            S.Car=Pool.Pop(EAllowShrinking::No);
            ++Transit.Regular;
        }
        else
        {
            S.Car=Travellers.Num();
            auto& T=Travellers.AddDefaulted_GetRef();
            T.Index=S.Car;T.Trip=Template;
            T.Art=(I*13+S.Start*7+1)%39;
            if(T.Art>=17&&T.Art<=19)T.Art+=11;
            T.Phase=FMath::Frac(.418815*(I+3));
        }
        auto& A=Travellers[S.Car];
        S.Key=S.Role>=0?S.Role+20000:World.TravelKey(S.Car);
        A.Identity=S.Key;
        if(S.Role>=0){Rooms[S.Role].Service=I;++Transit.Linked;}
        A.Service=I;
        Transit.ByKey.Add(S.Key,I);
        const int H=Transit.Stops[S.Start].Door,W=Transit.Stops[S.Work].Door;
        A.Home=H<Rural?H:0;A.Work=W<Rural?W:0;
        A.WalkSpeed=S.Pace*100.;
        A.Task=S.Job==5?0:S.Job==0||S.Job==7?2:S.Job==6?3:5;
        // Recover only the delay for this resident and day. Routes and
        // appointments are deterministic, so a car needs no saved actor.
        const int32 DelayedOn=World.Memories.FindRef(-460000-S.Key)-1;
        const int32 Today=FMath::FloorToInt(World.Time/Day);
        if(DelayedOn>=0&&(DelayedOn==Today||DelayedOn==Today-1))
        {
            S.Date=DelayedOn;S.Stamp=World.Time;
            S.Delay=FMath::Clamp(World.Memories.FindRef(-510000-S.Key)*.001,0.,3600.);
        }
        ServiceAt(I);
    }
    Drivers.RemoveAll([this](int J){return Travellers[J].Service>=0;});
    UE_LOG(LogTemp,Display,TEXT("TRANSIT programs=%d stops=%d links=%d office=%d oldDrivers=%d gates=%d/%d originalRemaining=%d"),
        Transit.Plans.Num(),Transit.Stops.Num(),Transit.Links.Num(),Transit.Linked,Transit.Regular,
        Transit.Gates.Num(),Thresholds.Num(),Drivers.Num());
}

void FLanwan::ServiceAt(int32 Index)
{
    // On hold while its driver has a passenger.
    if(const auto* Ride=Rides.Find(Index);Ride&&Ride->Phase!=FRide::Hailed)return;
    auto& S=Transit.Plans[Index];
    if(!Travellers.IsValidIndex(S.Car))return;
    auto& A=Travellers[S.Car];
    if(A.Service!=Index||!Transit.Assigned(Index,A.Index,A.PersonKey()))return;
    const int32 ResidentSlot=World.Community.Index(S.Key);
    const bool LostOwner=World.Injuries.FindRef(S.Key)>=100||(World.Community.Bound&&
        (ResidentSlot<0||!World.Community.People[ResidentSlot].Origin.OwnCar||!World.Community.Alive(ResidentSlot)));
    S.OwnerAbsent=LostOwner||Guests.Contains(S.Key)||World.Community.Away(S.Key,World.Time);
    // Stop the trip, not the entire day's timetable. A visit during a long
    // shift only delays departure if it actually overlaps the next journey.
    if(S.OwnerAbsent&&S.Where>=0&&World.Time>=S.Stamp&&
       (LostOwner||S.Active()||S.Boarding()||S.Stage==IslandTransit::EStage::Approach))
    {
        if(!LostOwner&&World.Time>S.Stamp)
        {
            S.Delay+=(World.Time-S.Stamp)/IslandTransit::Rate;
            World.Memories.FindOrAdd(-460000-S.Key)=S.Date+1;
            World.Memories.FindOrAdd(-510000-S.Key)=FMath::RoundToInt(1000.*FMath::Min(S.Delay,3600.));
        }
        S.Stamp=World.Time;
        A.Driving=false;A.Parked=true;
        return;
    }
    Transit.Seek(S,World.Time,World.Seed);
    A.Driving=S.Active()&&!S.OwnerAbsent;A.Parked=!A.Driving;A.Leg=S.Leg+1;
    if(!A.Vehicle.IsValid())A.CarFeet=S.Now.At;
    const auto& Stop=Transit.Stops[S.Goal];
    A.Destination=Stop.Door<IslandTransit::Rural?Stop.Door:0;
    A.Purpose=S.Activity;
    if(S.Leg<0||World.Injuries.FindRef(S.Key)>=100)return;
    if(World.Community.Index(S.Key)>=0)return;
    // Receipts use a disjoint key, so moving between blocks or reloading
    // near a counter never grants a second wage or repeats a purchase.
    const int32 Kind=(S.Date+S.Rota)%7<5?1:2;
    int32& Receipt=World.Memories.FindOrAdd(-170000-S.Key);
    for(int32 J=0;J<=S.Leg;++J)
    {
        auto& Visit=S.Legs[J];
        if(!(Visit.Days&Kind)||(J==S.Leg&&S.Offset<Visit.Total))continue;
        const int32 Stamp=(S.Date+1)*32+J+1;
        if(Receipt>=Stamp)continue;
        Receipt=Stamp;
        auto& Target=Transit.Stops[Transit.Links[Visit.Drive].End];
        const int32 Counter=Target.Door>=IslandTransit::Rural?-60000-Target.Lot():-Target.Door;
        const int Reason=Visit.Reason;
        int& Wallet=World.Purses.FindOrAdd(S.Key,55);
        if(Reason==1||Reason==12)
        {
            bool Paid=false;
            for(int Previous=0;Previous<J;++Previous)
            {
                const auto& Prior=S.Legs[Previous];
                if((Prior.Days&Kind)&&(Prior.Reason==1||Prior.Reason==12))Paid=true;
            }
            if(!Paid)Wallet=FMath::Min(280,Wallet+22);
        }
        else if(Reason==3||Reason==9||Reason==10||Reason==13)
        {
            Wallet=FMath::Min(280,Wallet+(Reason==9?15:8));
        }
        else if((Reason>=4&&Reason<=6)||Reason==11||Reason==14||Reason==23)
        {
            const bool Food=Reason==4||Reason==23;
            const bool Health=Reason==5||Reason==14;
            const int Bill=Food?7:Health?11:Reason==6?14:9;
            if(Wallet>=Bill)
            {
                Wallet-=Bill;
                World.Purses.FindOrAdd(Counter)+=Bill;
                if(Food)World.Meals.Add(S.Key,World.Time);
                if(Health)World.Injuries.Add(S.Key,FMath::Max(0,World.Injuries.FindRef(S.Key)-15));
            }
        }
    }
}

FString FLanwan::JourneyName(int32 Key)const
{
    const auto* Route=Transit.For(Key);
    if(!Route||Route->Goal<0)return {};
    const auto& Stop=Transit.Stops[Route->Goal];
    static const TCHAR* Purpose[]={TEXT("回家"),TEXT("上班"),TEXT("交图"),TEXT("送客"),
        TEXT("用餐"),TEXT("买药"),TEXT("采购"),TEXT("探亲"),TEXT("巡查"),TEXT("农货交割"),
        TEXT("商铺补货"),TEXT("修理取件"),TEXT("换班"),TEXT("接客"),TEXT("到诊"),
        TEXT("装货"),TEXT("回车站"),TEXT("入库"),TEXT("接人"),TEXT("市场出摊"),
        TEXT("回店"),TEXT("送站"),TEXT("交班"),TEXT("买早餐")};
    FString Target;
    if(Stop.Shore)Target=Stop.Caption;
    else if(Addresses.IsValidIndex(Stop.Door))Target=Addresses[Stop.Door];
    else for(const auto& R:Rooms)if(R.Village&&R.FarmLot==Stop.Lot()&&R.RuralTrade!=8&&R.RuralTrade!=9)
    {
        Target=VillageLife::Places[R.Village-1].Title;
        Target+=R.RuralTrade==10?TEXT("农场"):R.RuralTrade==11?TEXT("住宅"):TEXT("集市");
        break;
    }
    return FString(Purpose[Route->Activity])+TEXT("   /   ")+Target;
}

// Project nearby cars on the actual travel tangent, not the body orientation
// (a driver backing out has them reversed). Retain lost time at a crossing.
static double StreetPace(const FLanwan& L,const ARidgePawn& P,const FIslandTraveller& Self,
                         const IslandTransit::FSchedule& Plan,FRoadBlock& Block)
{
    const auto& M=Plan.Now;
    const FVector U=M.Step, V(-U.Y,U.X,0.);
    const double Speed=M.Speed, Reaction=FMath::Clamp(.91*Speed,185.,1240.);
    double Pace=1.;
    auto Yield=[&](FVector Centre,double Ahead,double Side,double Reserve,int Who=FRoadBlock::Fixed,double Half=108.)
    {
        const FVector R=Centre-M.At;
        if(FMath::Abs(R.Z)>173.||FMath::Abs(R|V)>Side)return;
        const double Distance=R|U;
        if(Distance<0||Distance>Ahead+Reserve)return;
        const double Free=FMath::Clamp((Distance-Reserve)/Ahead,0.,1.);
        if(Free<Pace){Pace=Free;Block={Who,Centre,Half};}
    };
    const bool First=Plan.GoUntil>P.GetWorld()->GetTimeSeconds();
    // The passenger is not standing in the road.
    // A person in the lane steps aside; they cannot hold a car for good.
    if((!L.Riding()||L.Riding()->Plan!=Self.Service))Yield(P.GetActorLocation(),Plan.Stuck<1.8?Reaction:60.,Plan.Stuck<1.8?166.:128.,Plan.Stuck<1.8?375.:292.,FRoadBlock::Person,52.);
    Yield(L.World.CarPos,Reaction,223.,601.);
    for(const auto& Unit:L.Units)if(Unit.Car.Vehicle.IsValid())
        Yield(Unit.Car.Feet,Reaction,223.,572.);
    // After a wait only somebody right in front of the bumper still counts.
    const bool Waited=Plan.Stuck>1.8;
    for(const auto& Body:L.Locals)if(Body.Key!=Plan.Key)
        Yield(Body.Feet,Waited?60.:Reaction*.78,Waited?112.:140.,Waited?284.:350.,FRoadBlock::Person,28.);
    for(int32 I:L.LocalTraffic)
    {
        const auto& Other=L.Travellers[I];
        if(&Self==&Other)continue;
        if(Other.Figure)Yield(Other.Feet,Waited?60.:Reaction*.76,Waited?112.:140.,Waited?284.:350.,FRoadBlock::Person,28.);
        if(!Other.Vehicle.IsValid())continue;
        const FVector At=Other.Vehicle->GetComponentLocation();
        const FVector Delta=At-M.At;
        if(FMath::Abs(Delta.Z)>172.||Delta.SizeSquared2D()>FMath::Square(2250.))continue;
        const double Forward=U|Delta,Lateral=FMath::Abs(V|Delta);
        const auto* Peer=L.Transit.Plans.IsValidIndex(Other.Service)?&L.Transit.Plans[Other.Service]:nullptr;
        const FVector Direction=Peer&&Peer->Active()?Peer->Now.Step:Other.Vehicle->GetForwardVector();
        const double Align=Direction|U,Skew=Direction|V;
        const double Depth=235.*FMath::Abs(Align)+99.*FMath::Abs(Skew);
        const double Width=99.*FMath::Abs(Align)+235.*FMath::Abs(Skew);
        if(Other.Parked)
        {
            // A parked vehicle is not in the queue on the adjacent lane.
            Yield(At,FMath::Min(Reaction,390.),Width+106.,Depth+282.,I,Width);
            continue;
        }
        if(First&&L.RoadWaits.Contains(I))
        {
            // The rest of this loop has stopped for us. Only bodywork counts.
            Yield(At,200.,Width+94.,Depth+252.,I,Width);
            continue;
        }
        if(Align>.74)
        {
            const double Ahead=Peer?Peer->Now.Speed*Peer->Progress:0.;
            Yield(At,FMath::Max(114.,Reaction-Ahead*.67),Width+105.,Depth+324.,I,Width);
            continue;
        }
        if(Align<-.79)
        {
            // Short sections without room for two cars are reserved by the
            // driver already in the throat, then by stable journey ID.
            if(Peer&&((M.Lamps|Peer->Now.Lamps)&32)&&Lateral<224.)
            {
                const bool Within=(M.Lamps&32)!=0,OtherWithin=(Peer->Now.Lamps&32)!=0;
                if((Within==OtherWithin&&Plan.Key>Peer->Key)||(!Within&&OtherWithin))
                    Yield(At,Reaction,253.,735.,I,Width);
            }
            Yield(At,Reaction,183.,Depth+281.,I,Width);
            continue;
        }
        if(Forward< -20.)continue;
        if(L.RoadWaits.Contains(I))
        {
            // Somebody who has stopped is an obstacle, not cross traffic.
            Yield(At,Reaction,Width+106.,Depth+282.,I,Width);
            continue;
        }
        if(Lateral<Width+108.&&Forward<Depth+288.){Pace=0.;Block={I,At,Width};continue;}
        if(FMath::Abs(Skew)<.001)continue;
        const double OtherToCross=-(Delta|V)/Skew;
        const double ToCross=Forward+OtherToCross*Align;
        if(OtherToCross< -278.||ToCross<0.||ToCross>1890.||OtherToCross>1790.)continue;
        const double Eta=ToCross/FMath::Max(Speed,98.);
        const double OtherEta=OtherToCross/FMath::Max(98.,Peer?double(Peer->Now.Speed):568.);
        // Drivers manoeuvring at a driveway yield to through traffic. For
        // the same approach time a stable tie-break avoids mutual yielding.
        const bool Reverse=(M.Lamps&1)!=0;
        const bool GiveWay=Other.Police||!Peer||(Reverse&&!(Peer->Now.Lamps&1))||
            (Peer&&((Peer->Now.Lamps&1)!=1||Reverse)&&
                (OtherEta<Eta-.35||(FMath::Abs(OtherEta-Eta)<=.35&&Peer->Key<Plan.Key)));
        if(GiveWay&&OtherEta<Eta+1.27)
        {
            const double Free=FMath::Clamp((ToCross-461.)/Reaction,0.,1.);
            if(Free<Pace){Pace=Free;Block={I,At,Width};}
        }
        // A side street can be occupied even when the other car has
        // already passed the exact crossing point.
        if(Lateral<Width+111.)Yield(At,Reaction,Width+116.,Depth+295.,I,Width);
    }
    return Pace;
}

// Give way, queue, and swing round obstacles. Shared by the timetable and by a
// driver with a passenger. Ahead is the time left on this road in seconds.
double FLanwan::RoadQueue(ARidgePawn& P,FIslandTraveller& A,IslandTransit::FSchedule& S,float Dt,double Ahead)
{
    const double Real=P.GetWorld()->GetTimeSeconds();
    FRoadBlock Block;
    double Rate=StreetPace(*this,P,A,S,Block);
    S.Blocker=Block.Who;
    if(Rate<.06)
    {
        S.Stuck+=Dt;
        if(Block.Who>=0)RoadWaits.Add(A.Index,Block.Who);
        else RoadWaits.Remove(A.Index);
    }
    else
    {
        S.Stuck=FMath::Max(0.,S.Stuck-Dt*2.);
        if(Rate>.2)RoadWaits.Remove(A.Index);
    }
    if(S.Stuck>StreetYield::Patience)
    {
        const bool Lead=StreetYield::Leader(A.Index,RoadWaits,int(Real/StreetYield::Turn))==A.Index;
        if(Lead)S.GoUntil=Real+StreetYield::Turn*.5;
        // Whoever heads the queue deals with the obstacle. Those behind a
        // moving queue wait their turn instead of overtaking all of it.
        const bool Still=Block.Who<0||(Travellers.IsValidIndex(Block.Who)&&!RoadWaits.Contains(Block.Who)&&
            (Travellers[Block.Who].Parked||!Travellers[Block.Who].Driving||S.Stuck>9.));
        const FVector Lane=S.Now.At-FVector(-S.Now.Step.Y,S.Now.Step.X,0.)*S.Now.Side;
        double Room=0.;
        if((Lead||(Still&&S.Stuck>2.2))&&RoadBypass(*this,P,A.Index,Lane,S.Now.Step,Block,Room))
        {S.ShiftTo=Room;S.ShiftLeft=1150.;}
        else if(Block.Who>=0&&(Lead||Still||S.Stuck>12.)&&S.Stuck>9.)
        {
            // No room on either side. Edge past rather than close the road.
            if(S.Stuck-Dt<=9.)UE_LOG(LogTemp,Display,TEXT("ROAD squeeze car=%d block=%d"),A.Index,Block.Who);
            Rate=.35;
        }
    }
    S.ShiftLeft=FMath::Max(0.,S.ShiftLeft-S.Now.Speed*S.Progress*Dt);
    if(S.ShiftLeft<=0.)S.ShiftTo=0.;
    // Be back on the line before the bay.
    const double Wish=S.ShiftTo*FMath::Clamp((Ahead-1.2)/2.5,0.,1.);
    S.Shift=FMath::FInterpConstantTo(S.Shift,Wish,double(Dt),FMath::Abs(Wish)<FMath::Abs(S.Shift)?95.:78.);
    return Rate;
}

void FLanwan::StreetService(ARidgePawn& P,FIslandTraveller& A,float Dt,int& Load,int& Visible,
                            FCollisionQueryParams& RoadQuery,const FCollisionQueryParams& Query)
{
    using IslandTransit::EStage;
    auto* Scene=P.GetWorld();
    auto* Map=P.Island.Get();
    auto& S=Transit.Plans[A.Service];
    const int32 Key=S.Key;
    const FVector Here=P.GetActorLocation(),Lift(0,0,88);
    const double Seconds=Scene->GetTimeSeconds();
    const bool WasRoad=A.Driving;
    auto DelayClock=[&](double Lost)
    {
        if(Lost<=.00001)return;
        S.Delay+=Lost;
        World.Memories.FindOrAdd(-460000-S.Key)=S.Date+1;
        World.Memories.FindOrAdd(-510000-S.Key)=FMath::RoundToInt(1000.*FMath::Min(S.Delay,3600.));
    };
    // Distant owners are evaluated once per roster update. Use a continuous
    // clock near the player, including the wait behind a stopped bus or car.
    if(!S.OwnerAbsent&&S.Stamp!=World.Time)Transit.Seek(S,World.Time,World.Seed);
    if(!S.OwnerAbsent&&A.Figure&&S.Stage==EStage::BoardCar&&
       FVector::DistSquared(A.Feet,FVector(Transit.Stops[S.Where].Line[0]))>62.*62.)
    {
        // The driver's feet, not the timetable, must reach the car door.
        DelayClock(S.Offset-S.Legs[S.Leg].Walk+.01);
        Transit.Seek(S,World.Time,World.Seed);
    }
    // Apply the current swing exactly once to each fresh sample of the route.
    auto Swerve=[&]()
    {
        if(!S.Active())return;
        const FVector Side(-S.Now.Step.Y,S.Now.Step.X,0.);
        S.Now.At+=Side*(S.Shift-S.Now.Side);
        S.Now.Side=S.Shift;
    };
    Swerve();
    if(!S.OwnerAbsent&&S.Active()&&A.Vehicle.IsValid()&&FVector::DistSquared2D(S.Now.At,Here)<FMath::Square(10600.))
    {
        double Rate=RoadQueue(P,A,S,Dt,Transit.Links[S.Legs[S.Leg].Drive].Duration()-S.Travel);
        // Somebody at the kerb is waving. Slow down and wait for them.
        if(const auto* Ride=Rides.Find(A.Service))Rate=FMath::Min(Rate,FMath::Clamp(1.-Ride->Time/1.3,0.,1.));
        const double Response=FMath::Max(150.,double(S.Now.Speed));
        S.Progress=FMath::Min(Rate,FMath::Min(1.,S.Progress+Dt*231./Response));
        if(S.Progress<.999&&WasRoad)
        {
            DelayClock(FMath::Min(S.Travel,(1.-S.Progress)*Dt));
            Transit.Seek(S,World.Time,World.Seed);
            if(S.Progress<.81)S.Now.Lamps|=2;
        }
        Swerve();
    }
    else
    {
        S.Progress=1.;S.Stuck=0.;RoadWaits.Remove(A.Index);
        if(!S.Active()||!A.Vehicle.IsValid())S.Shift=S.ShiftTo=S.ShiftLeft=0.;
    }
    A.Driving=S.Active()&&!S.OwnerAbsent;A.Parked=!A.Driving;
    const auto& Bay=Transit.Stops[S.Where];
    const auto& Frame=S.Now;
    const bool Entering=!S.OwnerAbsent&&S.Stage==EStage::BoardCar;
    const bool Transfer=!S.OwnerAbsent&&S.Boarding();
    double TransferProgress=0.,Open=0.;
    if(Transfer)
    {
        const auto& Visit=S.Legs[S.Leg];
        const double Unit=FMath::Clamp((S.Offset-(Entering?Visit.Walk:Visit.EndDrive))/IslandTransit::Board,0.,1.);
        const double Through=Entering?Unit:1.-Unit;
        TransferProgress=Through;
        Open=IslandActions::FTransfer(Through,-1).Open;
    }
    auto Dress=[&]()
    {
        const FString TravelSkin=World.Community.Outfit(S.Key,A.Art);
        return S.Role>=0?ResidentPose::WithMesh(Rooms[S.Role].WorkSkin(),ResidentPose::MeshId(TravelSkin)):TravelSkin;
    };
    auto Release=[&]()
    {
        A.AsideLeft=0.;
        if(A.Figure)Leave(P,Key,A.Figure,A.Feet,A.Facing,Dress(),A.Art);
    };
    const double Range=FVector::Dist(Here,Frame.At);
    const bool Detailed=Range<(A.Gear&&A.Gear->Detailed?3540.:2840.);
    const bool Wanted=Range<Transit.ViewRange(S,A.Vehicle.IsValid());
    if(!Wanted&&(!A.Vehicle.IsValid()||(!A.Vehicle->WasRecentlyRendered(.5f)&&
       !Observed(P,A.Vehicle->GetComponentLocation(),12500.))))
    {
        if(A.Vehicle.IsValid()||A.Driver)HideCar(P,A);
        A.CarFeet=Frame.At;
    }
    else
    {
        // Keep a physical car at the same bay while shopping or working.
        // Parked cars require no mesh upload or ground query until a move.
        const bool Rebuild=A.Gear&&A.Gear->Detailed!=Detailed;
        const bool Move=S.Active()||WasRoad||A.CarFeet.IsZero()||
                        FVector::DistSquared2D(A.CarFeet,Frame.At)>.32;
        if(Move||!A.Vehicle.IsValid()||Rebuild)
        {
            FVector At=Frame.At;
            FRotator Orientation=Frame.Yaw;
            FHitResult Hit;
            const FVector Up(0,0,103);
            if(Scene->LineTraceSingleByChannel(Hit,At+Up,At-Up*1.44,ECC_Pawn,RoadQuery)&&
                Hit.ImpactNormal.Z>.82&&FMath::Abs(Hit.ImpactPoint.Z-At.Z)<53.)
            {
                At.Z=Hit.ImpactPoint.Z+.81;
                if(!S.Active())
                {
                    const FVector F=FRotator(0,Frame.Yaw.Yaw,0).Vector();
                    const FVector R(-F.Y,F.X,0);
                    Orientation.Pitch=FMath::RadiansToDegrees(FMath::Atan2(-(F|Hit.ImpactNormal),Hit.ImpactNormal.Z));
                    Orientation.Roll=FMath::RadiansToDegrees(FMath::Atan2(R|Hit.ImpactNormal,Hit.ImpactNormal.Z));
                }
            }
            if(!A.Vehicle.IsValid()||Rebuild)
            {
                bool Free=true;
                if(!A.Vehicle.IsValid())
                {
                    // Cars drive in from out of sight as well.
                    if(Observed(P,At,11000.))Free=false;
                    for(const FVector& Other:{Here,World.CarPos})
                    {
                        const FVector Gap=Orientation.UnrotateVector(Other-At);
                        if(FMath::Abs(Gap.Z)<178.&&FMath::Abs(Gap.X)<327.&&FMath::Abs(Gap.Y)<147.)Free=false;
                    }
                    for(int32 Peer:LocalTraffic)
                    {
                        const auto& B=Travellers[Peer];
                        if(&B==&A||!B.Vehicle.IsValid())continue;
                        const FVector Gap=Orientation.UnrotateVector(B.Vehicle->GetComponentLocation()-At);
                        if(FMath::Abs(Gap.Z)<155.&&FMath::Abs(Gap.X)<468.&&FMath::Abs(Gap.Y)<188.){Free=false;break;}
                    }
                }
                if(!Free)
                {
                    if(Entering)
                    {
                        // Wait at the kerb until the assigned car can be shown.
                        DelayClock(S.Offset-S.Legs[S.Leg].Walk+.001);
                        Transit.Seek(S,World.Time,World.Seed);
                    }
                    else if(S.Stage!=EStage::Approach)Release();
                    return;
                }
                if(A.Gear)A.Gear->Disassemble();
                A.Gear=MakeShared<FRidgeVehicle>();
                StreetCars->Assemble(Map,Map->Surfaces,A,*A.Gear,S.Vehicle,S.Key,Detailed);
                if(!A.Vehicle.IsValid()){Release();return;}
                RoadQuery.AddIgnoredComponent(A.Hull.Get());
            }
            A.CarFeet=At;
            A.Vehicle->SetWorldLocationAndRotation(At,Orientation);
        }
        if(Detailed&&(Move||Transfer||A.DoorPhase>0.))
        {
            const int Hour=int(World.Time/3600)%24;
            const int32 Signals=(int(Seconds*2.47+A.Index*.31)%2)?Frame.Lamps:(Frame.Lamps&~12);
            A.Gear->SetMovement(*A.Vehicle.Get(),Dt,Signals,Open,S.Active()&&(Hour<6||Hour>=18));
            if(A.DoorPhase<=.035&&Open>.035)CueAt(P,TEXT("Latch"),A.CarFeet,.35f);
            if(A.DoorPhase>.035&&Open<=.035)CueAt(P,TEXT("Shut"),A.CarFeet,.51f);
            A.DoorPhase=Open;
        }
    }
    if(S.OwnerAbsent)
    {
        if(A.Driver)Leave(P,Key,A.Driver,A.CarFeet,A.Facing,Dress(),A.Art);
        Release();
        return;
    }
    // Driver and pedestrian share one identity, outfit, wallet and injury
    // history. Reuse the pose object when moving through the driver's door.
    const bool Seated=(S.Active()||Transfer)&&A.Vehicle.IsValid();
    if(Seated)
    {
        A.AsideLeft=0.;S.Hold=0.;
        if(A.Figure&&!A.Driver)Swap(A.Figure,A.Driver);
        else Release();
        const auto Turn=A.Vehicle->GetComponentRotation();
        const double Phase=Transfer?TransferProgress:1.;
        Rider(P,A,A.Driver,Dress(),A.CarFeet,Turn.Yaw,Phase,-1,FVector(Bay.Line[0]));
        return;
    }
    if(A.Driver&&S.Outside()&&!A.Figure)
    {
        Swap(A.Driver,A.Figure);A.Feet=FVector(Bay.Line[0]);A.Facing=Bay.Heading+90;
    }
    if(A.Driver)Leave(P,Key,A.Driver,FVector(Bay.Line[0]),Bay.Heading+90,Dress(),A.Art);
    if(S.Active()||S.AtWork()){Release();return;}

    // The pedestrian and the parked car can be more than a block apart.
    // They have different floor probes and separate streaming distances.
    FVector Ground(Bay.Line.Last());
    double Heading=Bay.Heading;
    const bool Walking=S.Outside();
    const bool Home=S.Stage==EStage::Home;
    if(InBed(S.Key)||Watching(S.Key)){Release();return;}
    // Calling at an address means going in. Without a surveyed interior there
    // is nothing to show, and the pavement is not a place to spend a visit.
    if(!Walking&&!Transfer&&(Home||!Bay.Interior)){Release();return;}
    const bool InFlat=Home&&S.Apartment>=0;
    float Flight=0;
    if(Walking||Transfer)Ground=Transit.OnFoot(S,Heading,&Flight);
    else if(InFlat)
    {
        const auto& Room=Rooms[S.Apartment];
        Ground=Room.B;
        Heading=(Room.A-Room.B).Rotation().Yaw;
    }
    else
    {
        const FVector Forward=(Ground-FVector(Bay.Line[Bay.Line.Num()-2])).GetSafeNormal2D();
        // The cinema's ordinary shop offset falls on the back row. Wait
        // beside the door, in the cross aisle behind the seated audience.
        const FVector Across=FVector(-Forward.Y,Forward.X,0.)*(Key%2==0?1.:-1.);
        if(Bay.Auditorium)Ground=Bay.Threshold()+Forward*98.+Across*246.;
        else if(!Bay.Shore)Ground+=Forward*52.+Across*92.;
        Heading=Forward.Rotation().Yaw;
    }
    const double D=FVector::DistSquared(Ground,Here);
    const FResidentTrace* IncomingBody=!A.Figure?Traces.Find(Key):nullptr;
    const bool HandingOff=IncomingBody&&IncomingBody->Figure.IsValid();
    const auto& TransitBand=Walking?CharacterRange::Street:CharacterRange::Guest;
    if(D>FMath::Square(TransitBand.Cm(A.Figure.IsValid()))||FMath::Abs(Here.Z-Ground.Z)>(Walking?1300.:646.)||
       (!A.Figure&&!HandingOff&&(Load<=0||Visible>=64))){Release();return;}
    if(!Walking&&!Transfer)
    {
        // At a rented room the desk belongs to a housemate. Use the host's
        // second standing position, never move their invitation anchor.
        if(Home&&(int(World.Time/3600)%24<5||S.Job==5||S.Job==6)){Release();return;}
        if(InFlat)
        {
            const auto& Room=Rooms[S.Apartment];
            if(Room.Figure&&FVector::DistSquared(Room.Feet,Ground)<FMath::Square(105.)){Release();return;}
        }
    }
    if(Walking)
    {
        auto OpenNear=[&](const FVector& Threshold,int32 Slot,ARidgeDoor* Door)
        {
            if(Door&&FVector::DistSquared(Ground,Threshold)<FMath::Square(241.))
            {
                if(!Door->Opening)
                {
                    Door->Toggle();
                    Transit.AutoClose.Add(Slot,World.Time+89.);
                }
                else if(auto* Deadline=Transit.AutoClose.Find(Slot))*Deadline=World.Time+89.;
            }
        };
        if(Bay.Shore&&FVector::DistSquared(Ground,Bay.Threshold())<FMath::Square(313.)&&
           !Transit.Gates.FindRef(Bay.Door).IsValid())
        {
            // Shore doors stream with the block, including when a remote
            // driver arrives long after this district was last visible.
            const auto* Frontage=Map->Shores.Directory.Find(Bay.Shore);
            const FVector HingePoint=Frontage?Frontage->At(-.912)*100.:Bay.Threshold();
            double NearestHinge=FMath::Square(111.);
            for(TActorIterator<ARidgeDoor> It(Scene);It;++It)
            {
                if(It->GetOwner()!=Map)continue;
                const double Gap=FVector::DistSquared(It->GetActorLocation(),HingePoint);
                if(Gap>=NearestHinge)continue;
                NearestHinge=Gap;
                Transit.Gates.Add(Bay.Door,*It);
            }
        }
        OpenNear(Bay.Threshold(),Bay.Door,Transit.Gates.FindRef(Bay.Door).Get());
        if(S.Where==S.Start&&S.Apartment>=0&&Bay.Landing>=0)
            OpenNear(FVector(Bay.Line[Bay.Landing]),-1-S.Apartment,Flats.FindRef(S.Apartment).Get());
    }
    // The capsule leaves room for stair risers. Check the walkable tread
    // independently, with the same step height as in the collision survey.
    const FVector BodyLift(0,0,96);
    const FCollisionShape Body=FCollisionShape::MakeCapsule(23,75);
    auto Footing=[&](FVector& Point)
    {
        FHitResult Floor;
        // A surveyed parking path can cross the short bevel of a kerb.
        // Require support on both sides before stepping across its face.
        if(!OnTheWay::Footing(Scene,Point,66.,Lift.Z*1.38,RoadQuery,Floor,Walking,ECC_Pawn,.73)||
           FMath::Abs(Floor.ImpactPoint.Z-Point.Z)>68.)return false;
        Point.Z=Floor.ImpactPoint.Z+1.5;
        return !Scene->OverlapBlockingTestByChannel(Point+BodyLift,FQuat::Identity,ECC_Pawn,Body,Query);
    };
    const bool Panic=Fear.FindRef(Key)>World.Time;
    const bool Paused=Hail.FindRef(Key)>World.Time&&!Panic;
    const bool Following=A.Figure&&FVector::DistSquared(A.Feet,Ground)<FMath::Square(323.);
    bool bStanding=Paused||!Walking;
    // The timetable moved on without this body. Walk after it, do not jump.
    if(A.Figure&&!Following){Release();return;}
    if(!Following)
    {
        if(Walking&&!HandingOff&&!ClearOfWalkers(Guests,Key,Ground))
        {
            DelayClock(FMath::Min(double(Dt),S.Offset));
            return;
        }
        if(!Footing(Ground)||(!HandingOff&&!PedestrianSpace(*this,Key,Ground))||FVector::DistSquared(Ground,Here)<FMath::Square(97.))
        {Release();return;}
        A.Facing=Heading;
        // On arrival the surveyed car is the origin. Never substitute
        // a nearby doorway for it or for the driver's actual home.
        const int DepartureDoor=S.Stage==EStage::Approach&&Bay.Door>0&&Doors.IsValidIndex(Bay.Door)?Bay.Door:0;
        if(!Enter(P,Key,A.Figure,Ground,A.Facing,Ground,Dress(),A.Art,TransitBand.Protected()*100.,DepartureDoor))return;
        if(!HandingOff)--Load;
        CloseWalkers.AddUnique(A.Index);
    }
    else if(Walking)
    {
        const double Limit=(Panic?334.:S.Pace*123.)*FMath::Min(double(Dt),.091);
        const FVector Intended=Panic?Escape(Key,A.Feet,Ground):Ground;
        auto Step=[&](FVector Target)
        {
            FVector Near=A.Feet+(Target-A.Feet).GetClampedToMaxSize2D(Limit);
            Near.Z=A.Feet.Z;
            if(!Footing(Near))return false;
            if(FMath::Abs(Near.Z-A.Feet.Z)>34.||
                (FVector::DistSquared2D(Near,Here)<FMath::Square(84.)&&FMath::Abs(Near.Z-Here.Z)<165.&&
                 FVector::DistSquared2D(Near,Here)<FVector::DistSquared2D(A.Feet,Here))||
                !PedestrianSpace(*this,Key,Near,&A.Feet)||!ClearOfWalkers(Guests,Key,Near,&A.Feet))return false;
            if(Scene->SweepTestByChannel(A.Feet+BodyLift,Near+BodyLift,FQuat::Identity,ECC_Pawn,Body,Query))
            {
                if(FMath::Abs(A.Feet.Z-Near.Z)<3.)return false;
                const double Z=FMath::Max(A.Feet.Z,Near.Z)+BodyLift.Z+1.;
                const FVector Start(A.Feet.X,A.Feet.Y,Z),End(Near.X,Near.Y,Z);
                if(Scene->SweepTestByChannel(A.Feet+BodyLift,Start,FQuat::Identity,ECC_Pawn,Body,Query)||
                   Scene->SweepTestByChannel(Start,End,FQuat::Identity,ECC_Pawn,Body,Query)||
                   Scene->SweepTestByChannel(End,Near+BodyLift,FQuat::Identity,ECC_Pawn,Body,Query))return false;
            }
            Ground=Near;
            return true;
        };
        const FVector Ahead=FRotator(0,Heading,0).Vector(),Side(-Ahead.Y,Ahead.X,0);
        // Near a corner, the route tangent may already point down the
        // next street. A sideways correction must not lose the route.
        const FVector CatchUp=Intended-A.Feet;
        const bool Behind=CatchUp.SizeSquared2D()>190.*190.;
        if(Panic||Paused||(A.WalkAside|Ahead)<-.1||(Behind&&(A.WalkAside|CatchUp)<-35.))A.AsideLeft=0.;
        bool Sidestepping=A.AsideLeft>0.&&Step(A.Feet+A.WalkAside*A.AsideLeft);
        if(Sidestepping||Paused||!Step(Intended))
        {
            // Commit to a clear side of the obstacle. A backward step and
            // an immediate retry used to send the owner round in circles.
            if(!Sidestepping&&!Paused&&S.Hold>.18)
            {
                const double CrossTrack=Side|CatchUp;
                const double Bias=FMath::Abs(CrossTrack)>70.?FMath::Sign(CrossTrack):(Key%2?1.:-1.);
                // A diagonal step still closes on someone standing just
                // ahead. Also try a tangent and keep that side until clear.
                // Let a door start opening before taking a full side step.
                for(int Pass=0;Pass<(S.Hold>.65?4:2);++Pass)
                {
                    const double Sign=Pass%2?-Bias:Bias;
                    const FVector Course=(Ahead*(Pass<2?.44:0.)+Side*Sign).GetSafeNormal2D();
                    if(Behind&&(Course|CatchUp)<-35.)continue;
                    const FVector Look=A.Feet+Course*63.;
                    if(!PedestrianSpace(*this,Key,Look,&A.Feet)||!ClearOfWalkers(Guests,Key,Look,&A.Feet)||
                       Scene->SweepTestByChannel(A.Feet+BodyLift,Look+BodyLift,FQuat::Identity,ECC_Pawn,Body,Query)||
                       !Step(Look))continue;
                    A.WalkAside=Course;A.AsideLeft=Pass<2?88.:123.;
                    Sidestepping=true;break;
                }
            }
            if(Sidestepping)
            {
                A.AsideLeft=FMath::Max(0.,A.AsideLeft-FVector::Dist2D(A.Feet,Ground));
                S.Hold=0.;
                DelayClock(FMath::Min(double(Dt)*.49,S.Offset));
            }
            else
            {
                Ground=A.Feet;A.AsideLeft=0.;bStanding=true;
                S.Hold=Paused?0.:S.Hold+Dt;
                DelayClock(FMath::Min(double(Dt),S.Offset));
            }
        }
        else
        {
            S.Hold=0.;A.AsideLeft=0.;
            if(FVector::DistSquared2D(Ground,Intended)>FMath::Square(31.)&&!Panic)
                DelayClock(FMath::Min(double(Dt)*.57,S.Offset));
        }
        if(!bStanding&&FVector::DistSquared2D(Ground,A.Feet)>.25)Heading=(Ground-A.Feet).Rotation().Yaw;
    }
    else if(!Footing(Ground))Ground=A.Feet;
    if(Paused)Heading=(Here-Ground).Rotation().Yaw;
    A.Facing=FMath::FixedTurn(A.Facing,Heading,Dt*280.);
    A.Feet=Ground;
    const int Pose=Paused?ResidentPose::Talk:!bStanding?(Panic?ResidentPose::Run:ResidentPose::Walk):
        Transfer?ResidentPose::Reach:Home?ResidentPose::Idle:S.Job==5?ResidentPose::Reach:ResidentPose::Talk;
    const int Sample=ClipStart[Pose]+int(Seconds*30.+7*Key)%ClipCount[Pose];
    A.Cadence-=Dt;
    const FString Outfit=Dress();
    if(Flight!=0&&Pose==ResidentPose::Walk&&!EntryWays.Motion.IsEmpty()&&
       Outfit.StartsWith(TEXT("W"))&&ResidentPose::Model(A.Art)<3)
    {
        const float Phase=FMath::Clamp(FMath::Abs(Flight)-1.f,0.f,1.f);
        const int Gait=ClipCount[ResidentPose::Walk];
        StepSound(P,Key,A.Feet,ResidentPose::Walk,ClipStart[ResidentPose::Walk]+int(Phase*5.5f*Gait)%Gait);
        Map->StreetPose(A.Figure,Outfit,HitPose(Key,A.Feet,A.Facing,Seconds),A.Facing,EntryWays.Motion.GetData(),
            EntryWays.Start[Flight>0?0:1]+FMath::RoundToInt(Phase*132.f),A.Cadence<=0);
    }
    else Map->StreetPose(A.Figure,Outfit,HitPose(Key,A.Feet,A.Facing,Seconds),A.Facing,Moves.GetData(),
        StrideFrame(P,Key,A.Art,A.Feet,Pose,Sample),A.Cadence<=0);
    if(A.Cadence<=0)A.Cadence=D<1600.*1600.?.031f:D>7600.*7600.?.125f:.061f;
    ++Visible;
}
