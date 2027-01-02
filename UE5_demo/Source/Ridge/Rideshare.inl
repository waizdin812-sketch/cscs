// Getting a lift with F. The driver is the resident who owns the car: their own
// trip is put on hold, they drive where the passenger asks along real lanes, and
// afterwards merge back into their own trip toward the original stop.
static FString StreetDress(const FLanwan& L,const IslandTransit::FSchedule& S,const FIslandTraveller& A)
{
    const FString Skin=L.World.Community.Outfit(S.Key,A.Art);
    return S.Role>=0?ResidentPose::WithMesh(L.Rooms[S.Role].WorkSkin(),ResidentPose::MeshId(Skin)):Skin;
}
namespace Rideshare
{
constexpr double Reach=430.,HailRange=1500.;
constexpr double EnterTime=2.1,LeaveTime=1.7,WalkSpeed=235.;
static const FVector SeatEye(12.,38.,122.),DoorEye(14.,162.,163.);
// Closest point of the bodywork, at window height.
static FVector Body(const FVector& Car,double Yaw,const FVector& From)
{
    FVector D=FRotator(0,Yaw,0).UnrotateVector(From-Car);
    D.X=FMath::Clamp(D.X,-190.,190.);D.Y=FMath::Clamp(D.Y,-80.,80.);D.Z=105.;
    return Car+FRotator(0,Yaw,0).RotateVector(D);
}
}

void FLanwan::OfferRides(ARidgePawn& P,IslandActions::FUseTarget& Result)const
{
    const FVector Eye=P.Eye->GetComponentLocation(),Look=P.GetControlRotation().Vector();
    FCollisionQueryParams Query(NAME_None,false,&P);
    for(int I:LocalTraffic)
    {
        const auto& A=Travellers[I];
        if(A.Service<0||!A.Vehicle.IsValid()||!Transit.Plans.IsValidIndex(A.Service))continue;
        const FVector Car=A.Vehicle->GetComponentLocation();
        if(FVector::DistSquared2D(Car,Eye)>FMath::Square(Rideshare::HailRange)||FMath::Abs(Car.Z+90.-Eye.Z)>260.)continue;
        const FVector At=Rideshare::Body(Car,A.Vehicle->GetComponentRotation().Yaw,Eye);
        const double Range=FVector::Dist(Eye,At),Dot=Look|(At-Eye).GetSafeNormal();
        const bool Manned=Transit.Plans[A.Service].Active();
        if((!Manned&&Range>230.)||Dot<(Range<300.?.55:.9))continue;
        FHitResult Hit;
        if(P.GetWorld()->LineTraceSingleByChannel(Hit,Eye,At,ECC_Visibility,Query)&&Hit.GetComponent()!=A.Hull.Get())continue;
        // An empty car must not take the key away from anything useful.
        Result.Consider(IslandActions::EUse::Ride,I,Manned?Dot:Dot-.35,Range);
    }
}

void FLanwan::RideRelease(int Plan)
{
    auto* Ride=Rides.Find(Plan);
    if(!Ride||!Transit.Plans.IsValidIndex(Plan))return;
    auto& S=Transit.Plans[Plan];
    if(Ride->Since>0.)
    {
        // Charge only time actually lost. A driver who travelled toward
        // work with a passenger need not drive the same road a second time.
        const double Elapsed=FMath::Max(0.,World.Time-Ride->Since)/IslandTransit::Rate;
        const double Credit=Ride->Joined?Ride->Resume:0.;
        S.Delay+=Elapsed-Credit;
        S.EarlyLeg=S.Delay<0.?S.Leg:INDEX_NONE;
        World.Memories.FindOrAdd(-460000-S.Key)=S.Date+1;
        World.Memories.FindOrAdd(-510000-S.Key)=S.SaveDelay();
        S.Shift=S.ShiftTo=S.ShiftLeft=S.Stuck=0.;
        S.PassLength=S.PassYaw=0.;S.Passing=INDEX_NONE;
        RoadWaits.Remove(S.Car);
        if(auto* Body=Travellers[S.Car].Vehicle.Get())Body->SetVisibility(true,true);
    }
    const double JoinSpeed=Ride->Joined?Ride->Speed:-1.;
    if(RideNow==Plan)RideNow=INDEX_NONE;
    Rides.Remove(Plan);
    Transit.Seek(S,World.Time,World.Seed);
    if(JoinSpeed>=0.&&S.Active())S.Progress=FMath::Clamp(JoinSpeed/FMath::Max(1.,double(S.Now.Speed)),0.,1.);
}

void FLanwan::RideRoute(FRide& Ride,const FVector2D& To)
{
    Ride.Goal=To;
    if(!RideNet.IsValid()||Ride.Pending.IsValid())return;
    Ride.Asked=To;Ride.Marked=Ride.Driven;
    Ride.Pending=Async(EAsyncExecution::ThreadPool,[Net=RideNet,At=Ride.At,Yaw=Ride.Yaw,To](){return Net->Plan(At,Yaw,To);});
}

// Chosen on the chart. The door is kept so that it can be named on arrival.
void FLanwan::RideTo(FVector2D To,int Door)
{
    auto* Ride=Rides.Find(RideNow);
    if(!Ride||!Ride->Seated())return;
    Ride->Door=Door;
    RideRoute(*Ride,To);
}

void FLanwan::RideOut(ARidgePawn& P,bool Place)
{
    auto* Ride=Rides.Find(RideNow);
    RideNow=INDEX_NONE;
    if(!Ride)return;
    if(auto* Body=Travellers[Transit.Plans[Ride->Plan].Car].Vehicle.Get())Body->SetVisibility(true,true);
    if(Place)
    {
        if(Ride->Phase!=FRide::Alighting)Ride->Exit=RideExit(P,*Ride);
        P.SetActorLocation(Ride->Exit,false,nullptr,ETeleportType::TeleportPhysics);
    }
    P.Eye->SetRelativeLocation(FVector(0,0,73));
    P.GetCharacterMovement()->SetMovementMode(MOVE_Walking);
    Ride->Phase=FRide::Leaving;Ride->Time=0.;Ride->Speed=0.;Ride->Driven=0.;
    Ride->Pull=Ride->PullTo=0.;
    // The new route starts at the actual position beside the passenger.
    // Discard any remaining lane change on the previous road.
    auto& Schedule=Transit.Plans[Ride->Plan];
    Schedule.Shift=Schedule.ShiftTo=Schedule.ShiftLeft=0.;
    Schedule.PassLength=Schedule.PassYaw=0.;Schedule.Passing=INDEX_NONE;
    Ride->Track=RideRoads::FTrack();Ride->Along=0.;
    Ride->Pending=TFuture<RideRoads::FRoute>();
    Ride->Resume=0.;
    Ride->Joined=false;
    if(RideNet.IsValid()&&!Transit.Highway.IsEmpty())
    {
        auto Remaining=RideRoads::RemainingLanes(Transit,Schedule);
        const double Spent=FMath::Max(0.,World.Time-Ride->Since)/IslandTransit::Rate;
        Ride->Pending=Async(EAsyncExecution::ThreadPool,[Net=RideNet,At=Ride->At,Yaw=Ride->Yaw,
            Original=FVector2D(Ride->Home),Choices=MoveTemp(Remaining),Spent]()
        {
            return Net->Plan(At,Yaw,Original,Choices,Spent);
        });
    }
    else RideRoute(*Ride,FVector2D(Ride->Home));
}

FVector FLanwan::RideExit(ARidgePawn& P,const FRide& Ride)const
{
    FCollisionQueryParams Query(NAME_None,false,&P);
    const FRotator Turn(0,Ride.Yaw,0);
    FVector Best=Ride.At+Turn.RotateVector(FVector(10,190,93));
    // Kerb side first, then the road side, then behind and in front.
    for(const FVector2D& Spot:{FVector2D(12,188),FVector2D(-120,196),FVector2D(120,200),FVector2D(12,250),
        FVector2D(12,-196),FVector2D(-120,-200),FVector2D(-345,0),FVector2D(345,0)})
    {
        const FVector At=Ride.At+Turn.RotateVector(FVector(Spot.X,Spot.Y,0));
        FHitResult Hit;
        if(!P.GetWorld()->LineTraceSingleByChannel(Hit,At+FVector(0,0,95),At-FVector(0,0,150),ECC_Pawn,Query)||
           Hit.ImpactNormal.Z<.8||ARidgeIsland::VehicleRoof(Hit))continue;
        const FVector Feet=Hit.ImpactPoint+FVector(0,0,93);
        if(P.GetWorld()->OverlapBlockingTestByChannel(Feet,FQuat::Identity,ECC_Pawn,FCollisionShape::MakeCapsule(34,88),Query))continue;
        return Feet;
    }
    return Best;
}

// The car itself. Called from Commute in place of the timetable.
void FLanwan::RideCar(ARidgePawn& P,FIslandTraveller& A,float Dt,FCollisionQueryParams& RoadQuery)
{
    auto* Map=P.Island.Get();
    auto* Scene=P.GetWorld();
    const int Plan=A.Service;
    auto& S=Transit.Plans[Plan];
    auto& Ride=Rides.FindChecked(Plan);
    const bool Inside=RideNow==Plan;
    A.Parked=false;A.Driving=true;
    if(Ride.Phase==FRide::Leaving&&Ride.Pending.IsValid()&&Ride.Pending.IsReady())
    {
        const auto Route=Ride.Pending.Get();
        Ride.Pending=TFuture<RideRoads::FRoute>();
        if(Route.Points.Num()>3)
        {
            Ride.Track.Build(Route.Points,Route.Survey,Route.ExitSpeed);
            Ride.Along=0.;
            Ride.Resume=Route.Advance;
        }
    }
    if(Ride.Joined)return;
    const bool Rolling=(Ride.Phase==FRide::Driving||(Ride.Phase==FRide::Leaving&&Ride.Time>1.2))&&Ride.Track.Points.Num()>1;
    const double Length=Ride.Track.Length();
    int LampFlags=0;
    double Want=0.;
    auto Tangent=[&](double Along)
    {
        return (Ride.Track.At(Along+126.)-Ride.Track.At(Along-126.)).GetSafeNormal2D();
    };
    if(Rolling&&Length>50.)
    {
        const FVector U=Tangent(Ride.Along),V(-U.Y,U.X,0.);
        const double Limit=Ride.Track.LimitAt(Ride.Along+Ride.Speed*.1);
        S.Now.At=Ride.Track.At(Ride.Along)+V*S.Shift;
        S.Now.At.Z=Ride.At.Z;
        S.Now.Side=S.Shift;S.Now.Step=U;S.Now.Yaw=FRotator(0,Ride.Yaw,0);
        S.Now.Speed=float(FMath::Max(320.,Limit));
        S.Progress=FMath::Clamp(Ride.Speed/S.Now.Speed,0.,1.);
        S.Now.Lamps=0;
        // Off camera the return still advances on its own lane. Avoid
        // probing those unloaded streets or cutting back to the pickup.
        const bool Distant=!Inside&&Ride.Resume>0.&&!A.Vehicle.IsValid()&&
            FVector::DistSquared2D(P.GetActorLocation(),Ride.At)>13500.*13500.;
        const double Rate=Distant?1.:RoadQueue(P,A,S,Dt,(Length-Ride.Along)/FMath::Max(260.,Ride.Speed),RoadQuery);
        Want=Limit*Rate;
        // The junction prediction already eases off over the free space.
        // A second slow interpolation can put the passenger's car beyond
        // the line where its driver had agreed to wait.
        const bool AtMeeting=!Distant&&Travellers.IsValidIndex(S.Blocker)&&
            Travellers[S.Blocker].Driving&&Travellers[S.Blocker].Service>=0;
        const double Deceleration=AtMeeting?760.:(Rate<.35?640.:330.);
        Ride.Speed=FMath::FInterpConstantTo(Ride.Speed,Want,double(Dt),Want<Ride.Speed?Deceleration:205.);
        if(Rate>.2)Ride.Speed=FMath::Max(Ride.Speed,38.);
        const double Step=FMath::Max(0.,FMath::Min(Ride.Speed*Dt,Length-Ride.Along));
        Ride.Along+=Step;Ride.Driven+=Step;
        if(Distant)
        {
            Ride.At=Ride.Track.At(Ride.Along);
            Ride.Yaw=Tangent(Ride.Along).Rotation().Yaw;
            Ride.Pitch=Ride.Bank=0.;
            S.Shift=S.ShiftTo=S.ShiftLeft=S.PassLength=S.PassYaw=0.;
            S.Passing=INDEX_NONE;
            S.Now.At=Ride.At;
            S.Now.Step=Tangent(Ride.Along);
            S.Now.Yaw=FRotator(0.,Ride.Yaw,0.);
            A.CarFeet=Ride.At;
            Ride.Joined=Ride.Along>=Length;
            return;
        }
        Ride.Pull=FMath::FInterpConstantTo(Ride.Pull,Ride.PullTo,double(Dt),150.);
        const FVector Now=Tangent(Ride.Along),Right(-Now.Y,Now.X,0.);
        const FVector To=Ride.Track.At(Ride.Along)+Right*S.Shift-Now*Ride.Pull;
        const double Turn=FMath::FindDeltaAngleDegrees(Ride.Yaw,Now.Rotation().Yaw+S.PassYaw);
        const double Yaw=Ride.Yaw+FMath::Clamp(Turn,-150.*double(Dt),150.*double(Dt));
        const double Bend=Step>.3?FMath::RadiansToDegrees(FMath::Atan(252.*FMath::DegreesToRadians(Yaw-Ride.Yaw)/Step)):Ride.Steer;
        Ride.Steer=FMath::FInterpTo(Ride.Steer,FMath::Clamp(Bend,-34.,34.),double(Dt),6.);
        Ride.Yaw=Yaw;
        // Both axles stand on the road, so the car follows crests and ramps.
        const FVector Forward=FRotator(0,Yaw,0).Vector();
        const double FrontHub=A.Gear?A.Gear->ForeAxle:126.;
        const double RearHub=A.Gear?FrontHub-A.Gear->Axles:-126.;
        double Height[3];
        for(int K=0;K<3;++K)
        {
            const double Station=K==0?0.:K==1?FrontHub:RearHub;
            const FVector At=To+Forward*Station;
            // Of the surfaces stacked here take the one nearest to the survey.
            // Street furniture and slabs above it are not the road.
            const double Expected=Ride.Track.At(Ride.Along-Ride.Pull+Station).Z;
            double Top=Expected+103.,Best=53.;
            Height[K]=Expected;
            for(int Layer=0;Layer<5;++Layer)
            {
                FHitResult Hit;
                if(!Scene->LineTraceSingleByChannel(Hit,FVector(At.X,At.Y,Top),FVector(At.X,At.Y,Expected-53.),ECC_Pawn,RoadQuery))break;
                const double Gap=FMath::Abs(Hit.ImpactPoint.Z-Expected);
                if(Gap<Best&&Hit.ImpactNormal.Z>.75&&!ARidgeIsland::VehicleRoof(Hit)){Best=Gap;Height[K]=Hit.ImpactPoint.Z+.8;}
                Top=Hit.ImpactPoint.Z-2.;
            }
        }
        // Base pose for distant cars and surfaces with no four-wheel support.
        const double Level=Height[0];
        const double Tilt=FMath::RadiansToDegrees(FMath::Atan2(Height[1]-Height[2],FrontHub-RearHub));
        // No road here is steeper than about twenty degrees.
        const double Climb=FMath::Max(70.,Ride.Speed*.36)*Dt;
        Ride.At=FVector(To.X,To.Y,Ride.At.Z+FMath::Clamp(FMath::FInterpTo(Ride.At.Z,Level,double(Dt),28.)-Ride.At.Z,-Climb,Climb));
        Ride.Pitch=FMath::FInterpTo(Ride.Pitch,FMath::Clamp(Tilt,-16.,16.),double(Dt),8.);
        Ride.Bank=0.;
        const double Later=FMath::FindDeltaAngleDegrees(Yaw,Tangent(FMath::Min(Length,Ride.Along+1100.)).Rotation().Yaw);
        if(FMath::Abs(Later)>28.)LampFlags|=Later>0.?4:8;
        if(Ride.Resume>0.&&Ride.Along>=Length)
        {
            // The final point is an exact forward sample of this owner's
            // appointment. Hand over at speed instead of stopping in traffic.
            Ride.Joined=true;
        }
        else if(Ride.Resume<=0.&&Length-Ride.Along<34.)
        {
            Ride.Speed=0.;
            if(Ride.Phase==FRide::Driving){Ride.Phase=FRide::Arrived;Ride.Time=0.;}
            else Ride.Track=RideRoads::FTrack();
        }
    }
    else {Ride.Speed=0.;Ride.Steer=FMath::FInterpTo(Ride.Steer,0.,double(Dt),3.);S.Stuck=0.;RoadWaits.Remove(A.Index);}
    if(Ride.Speed<25.||Want<Ride.Speed-20.)LampFlags|=2;
    LampFlags=StreetYield::PassSignal(S,LampFlags);
    const double Blink=Scene->GetTimeSeconds();
    if(int(Blink*2.47)%2)LampFlags&=~12;
    S.Now.At=Ride.At;S.Now.Yaw=FRotator(Ride.Pitch,Ride.Yaw,Ride.Bank);
    S.Now.Step=FRotator(0,Ride.Yaw,0).Vector();S.Now.Side=S.Shift;
    S.Now.Speed=float(FMath::Max(200.,Ride.Speed));S.Progress=FMath::Clamp(Ride.Speed/S.Now.Speed,0.,1.);
    S.Now.Lamps=LampFlags;A.CarFeet=Ride.At;
    const double Range=FVector::Dist(P.GetActorLocation(),Ride.At);
    if(!Inside&&Range>11500.&&!(A.Vehicle.IsValid()&&A.Vehicle->WasRecentlyRendered(.5f))){HideCar(P,A);return;}
    if(!Inside&&!A.Vehicle.IsValid()&&Observed(P,Ride.At,11500.))return;
    const bool Detailed=Inside||Range<(A.Gear&&A.Gear->Detailed?3540.:2840.);
    if(!A.Vehicle.IsValid()||!A.Gear||A.Gear->Detailed!=Detailed)
    {
        if(A.Gear)A.Gear->Disassemble();
        A.Gear=MakeShared<FRidgeVehicle>();
        const auto& Motors=(S.Intercity&&TouringCars)?TouringCars:StreetCars;
        Motors->Assemble(Map,Map->Surfaces,A,*A.Gear,S.Vehicle,S.Key,Detailed);
        if(!A.Vehicle.IsValid())return;
        RoadQuery.AddIgnoredComponent(A.Hull.Get());
    }
    if(Rolling&&!Transit.Highway.IsEmpty()&&(Range<5700.||A.Gear->HasSupport))
    {
        A.Gear->FollowRoad(*Scene,RoadQuery,Ride.At,S.Now.Yaw,*A.Vehicle.Get(),Dt,
            1.-FMath::SmoothStep(3600.,5700.,Range));
        Ride.Pitch=S.Now.Yaw.Pitch;Ride.Bank=S.Now.Yaw.Roll;
        A.CarFeet=Ride.At;S.Now.At=Ride.At;
    }
    A.Vehicle->SetWorldLocationAndRotation(Ride.At,S.Now.Yaw);
    const bool Shell=!Inside||!Ride.Cabin;
    if(A.Vehicle->IsVisible()!=Shell)A.Vehicle->SetVisibility(Shell,true);
    const int Hour=int(World.Time/3600)%24;
    A.Gear->SetMovement(*A.Vehicle.Get(),Dt,LampFlags,0.f,Hour<6||Hour>=18,Range);
    Rider(P,A,A.Driver,StreetDress(*this,S,A),Ride.At,Ride.Yaw,1.,-1,Ride.At);
}

void FLanwan::RideTick(ARidgePawn& P,APlayerController& PC,FLanRunner& R,float Dt,bool Use,int Index)
{
    const double Real=P.GetWorld()->GetTimeSeconds();
    const FVector Here=P.GetActorLocation();
    TArray<int32> Done;
    for(auto& Row:Rides)
    {
        auto& Ride=Row.Value;
        const auto& S=Transit.Plans[Row.Key];
        const auto& A=Travellers[S.Car];
        Ride.Time+=Dt;
        if(Ride.Phase==FRide::Hailed&&(Ride.Time>16.||!S.Active()||!A.Vehicle.IsValid()||
            FVector::DistSquared2D(S.Now.At,Here)>2600.*2600.||World.WantedUntil>World.Time))Done.Add(Row.Key);
        if(Ride.Phase==FRide::Leaving&&Ride.Joined){Done.Add(Row.Key);continue;}
        if(Ride.Phase==FRide::Leaving&&Ride.Resume<=0.&&!Ride.Pending.IsValid()&&Real>=Ride.Check)
        {
            Ride.Check=Real+.4;
            const bool Back=Ride.Track.Points.IsEmpty()&&!Ride.Pending.IsValid()&&FVector::DistSquared2D(Ride.At,Ride.Home)<260.*260.;
            if(Back||!A.Vehicle.IsValid()||(Ride.Time>3.&&!Observed(P,Ride.At,9500.)&&!Observed(P,Ride.Home,9500.)))Done.Add(Row.Key);
        }
    }
    for(int32 Plan:Done)RideRelease(Plan);
    auto* Ride=Rides.Find(RideNow);
    if(!Ride)
    {
        RideNow=INDEX_NONE;
        if(!Travellers.IsValidIndex(Index)||World.Driver==Id)return;
        auto& A=Travellers[Index];
        if(A.Service<0||!A.Vehicle.IsValid())return;
        auto& S=Transit.Plans[A.Service];
        if(!S.Active()){Say(S.Boarding()?TEXT("司机正在上下车，请稍等"):TEXT("车里没有司机"));return;}
        if(World.Injuries.FindRef(S.Key)>=55||Fear.FindRef(S.Key)>World.Time){Say(TEXT("司机现在不方便载客"));return;}
        if(World.WantedUntil>World.Time){Say(TEXT("警方正在找你，司机不敢停车"));return;}
        if(!RideNet.IsValid()||RideNet->Nodes.IsEmpty()){Say(TEXT("司机现在不方便载客"));return;}
        Ride=Rides.Find(A.Service);
        const FVector Car=A.Vehicle->GetComponentLocation();
        const double Yaw=A.Vehicle->GetComponentRotation().Yaw;
        const double Gap=FVector::Dist2D(Rideshare::Body(Car,Yaw,Here),Here);
        const bool Still=Ride&&Ride->Phase==FRide::Leaving?Ride->Speed<25.:S.Progress<.07;
        if(!Ride)
        {
            Ride=&Rides.Add(A.Service);
            Ride->Plan=A.Service;
            if(Gap>Rideshare::Reach-190.||!Still)
            {
                Motion.Hands.Play(IslandActions::EHands::Hail,1.62);
                Say(TEXT("司机看见你了，等车停稳，到车门旁按 F 上车"));return;
            }
        }
        if(Gap>Rideshare::Reach-190.||!Still){Say(TEXT("等车停稳，到车门旁再按 F"));return;}
        if(!P.GetCharacterMovement()->IsMovingOnGround())return;
        if(Ride->Phase!=FRide::Leaving)
        {
            Ride->Since=World.Time;Ride->At=Car;Ride->Yaw=Yaw;Ride->Pitch=A.Vehicle->GetComponentRotation().Pitch;
            Ride->Bank=A.Vehicle->GetComponentRotation().Roll;
            Ride->Home=S.Now.At;
        }
        S.Shift=S.ShiftTo=S.ShiftLeft=0.;
        S.PassLength=S.PassYaw=0.;S.Passing=INDEX_NONE;
        Ride->Resume=0.;Ride->Joined=false;
        Ride->SeatLift=A.Gear?A.Gear->SeatLift:0.;
        Ride->Pending=TFuture<RideRoads::FRoute>();Ride->Track=RideRoads::FTrack();
        Ride->Phase=FRide::Boarding;Ride->Time=0.;Ride->Driven=0.;Ride->Quote=0;Ride->Speed=0.;Ride->Along=0.;
        Ride->Cabin=false;Ride->Latched=Ride->Closed=false;Ride->View=PC.GetControlRotation();
        // Walk round the bonnet when coming from the driver's side.
        const FVector Local=FRotator(0,Yaw,0).UnrotateVector(Here-Car);
        Ride->Steps.Reset();
        Ride->Steps.Add(FVector2D(Local));
        if(Local.Y<95.)
        {
            if(Local.X<230.&&Local.Y<0.)Ride->Steps.Add(FVector2D(120.,-165.));
            Ride->Steps.Add(FVector2D(300.,FMath::Clamp(Local.Y,-120.,60.)));
            Ride->Steps.Add(FVector2D(285.,140.));
        }
        Ride->Steps.Add(FVector2D(Rideshare::DoorEye));
        RideNow=A.Service;
        OfferEnd=0;ChatEnd=0;
        P.GetCharacterMovement()->StopMovementImmediately();P.StopJumping();
        PlayerFrame(P,nullptr,0,Here,0,false);
        Motion.Hands.Clear();Motion.Hands.Carried=0;
        SetTorchVisible(false);
        R.Equipped=0;SyncGun(P);
        Use=false;
    }
    // Warped, revived or loaded somewhere else: the seat is empty.
    if(Ride->Phase!=FRide::Boarding&&FVector::DistSquared(Here,Ride->At)>2500.*2500.){RideOut(P,false);return;}
    auto& S=Transit.Plans[Ride->Plan];
    P.GetCharacterMovement()->DisableMovement();
    const FRotator Frame(Ride->Pitch,Ride->Yaw,Ride->Bank);
    auto Sit=[&](const FVector& Local,const FRotator& Look)
    {
        Ride->Eye=Ride->At+Frame.RotateVector(Local);
        PC.SetControlRotation(Look);
        P.SetActorLocation(Ride->At+Frame.RotateVector(FVector(Local.X-2.,Local.Y,FMath::Max(90.,Local.Z-32.))),false,nullptr,ETeleportType::TeleportPhysics);
        P.Eye->SetWorldLocation(Ride->Eye);
    };
    const FVector PassengerEye=Rideshare::SeatEye+FVector(0.,0.,Ride->SeatLift);
    auto Seat=[&](double U)
    {
        // From the open door down into the seat, looking where one is going.
        const double Slide=FMath::SmoothStep(.26,.80,U),Turn=FMath::SmoothStep(.42,.95,U);
        FVector Eye=FMath::Lerp(Rideshare::DoorEye,PassengerEye,Slide);
        Eye.Z-=15.*FMath::Sin(PI*Slide);
        Ride->Cabin=Slide>.36;
        const FQuat Toward=FRotator(-24.*(1.-Turn)-3.,Ride->Yaw-90.*(1.-Turn),0).Quaternion();
        Sit(Eye,FQuat::Slerp(Ride->View.Quaternion(),Toward,FMath::SmoothStep(0.,.24,U)).Rotator());
    };
    auto Alight=[&]()
    {
        if(Ride->Driven>1500.)
        {
            const int PaidFare=FMath::Min3(R.Cash,Ride->Quote,RideRoads::Fare(Ride->Driven));
            R.Cash-=PaidFare;
            World.Community.Trade(S.Key,PaidFare);
            Say(FString::Printf(TEXT("已付车费 %d 元，慢走"),PaidFare));
            UE_LOG(LogTemp,Display,TEXT("RIDE192 driver=%d fare=%d metres=%.0f"),S.Key,PaidFare,Ride->Driven*.01);
        }
        Ride->Driven=0.;Ride->Exit=RideExit(P,*Ride);
        Ride->Phase=FRide::Alighting;Ride->Time=0.;Ride->Latched=Ride->Closed=false;
        Ride->View=FRotator(-6,Ride->Yaw+70.,0);
        if(Panel)Menu(P,PC,0);
    };
    if(Ride->Phase==FRide::Boarding)
    {
        double Walk=0.;
        for(int I=1;I<Ride->Steps.Num();++I)Walk+=(Ride->Steps[I]-Ride->Steps[I-1]).Size();
        const double Reached=Ride->Time*Rideshare::WalkSpeed;
        if(Reached<Walk)
        {
            double Left=Reached;
            int I=1;
            while(I+1<Ride->Steps.Num()&&Left>(Ride->Steps[I]-Ride->Steps[I-1]).Size()){Left-=(Ride->Steps[I]-Ride->Steps[I-1]).Size();++I;}
            const FVector2D Way=(Ride->Steps[I]-Ride->Steps[I-1]).GetSafeNormal();
            const FVector2D At=Ride->Steps[I-1]+Way*Left;
            const FRotator Ahead(-9.,Ride->Yaw+FMath::RadiansToDegrees(FMath::Atan2(Way.Y,Way.X)),0);
            Ride->View=FMath::RInterpTo(Ride->View,Ahead,Dt,5.f);
            Sit(FVector(At,163.+1.6*FMath::Sin(Reached*.082)),Ride->View);
            return;
        }
        const double U=(Ride->Time-Walk/Rideshare::WalkSpeed)/Rideshare::EnterTime;
        if(!Ride->Latched){Ride->Latched=true;CueAt(P,TEXT("Latch"),Ride->At+FVector(0,0,90),.5f);}
        if(!Ride->Closed&&U>.86){Ride->Closed=true;CueAt(P,TEXT("Shut"),Ride->At+FVector(0,0,90),.52f);}
        Seat(FMath::Min(1.,U));
        if(U<1.)return;
        Ride->Phase=FRide::Choosing;Ride->Time=0.;Ride->Turned=Ride->Yaw;
        Say(FString::Printf(TEXT("%s   想去哪儿？在地图上点一下"),*World.Community.Name(World.Community.Index(S.Key))));
        Menu(P,PC,2);
        return;
    }
    if(Ride->Phase==FRide::Alighting)
    {
        const double U=1.-Ride->Time/Rideshare::LeaveTime;
        if(!Ride->Latched){Ride->Latched=true;CueAt(P,TEXT("Latch"),Ride->At+FVector(0,0,90),.5f);}
        Seat(FMath::Max(0.,U));
        if(U>0.)return;
        CueAt(P,TEXT("Shut"),Ride->At+FVector(0,0,90),.52f);
        const FRotator Look(0,Ride->Yaw+20.,0);
        RideOut(P,true);
        PC.SetControlRotation(Look);
        R.Position=P.GetActorLocation();Store(P);
        return;
    }
    // Seated. The head turns freely, and turns with the car.
    FRotator Look=PC.GetControlRotation();
    double Side=FMath::FindDeltaAngleDegrees(Ride->Turned,double(Look.Yaw));
    Ride->Turned=Ride->Yaw;
    Side=FMath::Clamp(Side,-128.,118.);
    Look=FRotator(FMath::Clamp(FRotator::NormalizeAxis(Look.Pitch),-52.,34.),Ride->Yaw+Side,0);
    Ride->Cabin=true;
    // Leaning towards the glass opens up the view to either side.
    const double Lean=FMath::Clamp(Side/90.,-1.,1.);
    const double Sway=FMath::Clamp(Ride->Steer*Ride->Speed/14000.,-1.6,1.6);
    Sit(PassengerEye+FVector(-5.*FMath::Abs(Lean),6.*Lean-Sway,.35*FMath::Sin(Ride->Along*.021)*FMath::Min(1.,Ride->Speed/600.)),Look);
    R.Position=P.GetActorLocation();
    if(Ride->Pending.IsValid()&&Ride->Pending.IsReady())
    {
        const auto Route=Ride->Pending.Get();
        Ride->Pending=TFuture<RideRoads::FRoute>();
        if(!(Ride->Asked==Ride->Goal))RideRoute(*Ride,Ride->Goal);
        else
        {
            const double Total=Ride->Driven+Route.Length;
            const int TripFare=RideRoads::Fare(Total);
            const FString Place=Ride->Door?MarkerName(Ride->Door):FString(TEXT("地图标记处"));
            if(Route.Points.Num()<4||Route.Short>32000.)Say(TEXT("那边没有车路，请换个地方"));
            else if(Route.Length<2500.)Say(TEXT("就在附近，走过去更快"));
            else if(R.Cash<TripFare)Say(FString::Printf(TEXT("到那里要 %d 元，现金不足"),TripFare));
            else
            {
                Ride->Track.Build(Route.Points,Route.Survey);
                Ride->Along=FMath::Clamp(Ride->Driven-Ride->Marked,0.,FMath::Max(0.,Ride->Track.Length()-300.));
                Ride->Pull=Ride->PullTo=0.;
                Ride->Quote=TripFare;Ride->Place=Place;Ride->Phase=FRide::Driving;Ride->Time=0.;Ride->Stopping=false;
                FString Text=FString::Printf(TEXT("前往 %s   约 %.1f 公里   车费 %d 元"),*Place,Route.Length/100000.,TripFare);
                if(Route.Short>4500.)Text+=FString::Printf(TEXT("   下车后步行 %d 米"),FMath::RoundToInt(Route.Short*.01));
                Say(Text);
                if(Panel==2)Menu(P,PC,0);
                UE_LOG(LogTemp,Display,TEXT("RIDE192 start driver=%d door=%d metres=%.0f short=%.0f cost=%d"),S.Key,Ride->Door,Route.Length*.01,Route.Short*.01,TripFare);
            }
        }
    }
    if(Ride->Phase==FRide::Arrived&&Ride->Time<Dt*1.5)
    {
        if(Ride->Stopping){Alight();return;}
        CueAt(P,TEXT("Brake"),Ride->At,.12f);
        Say(TEXT("到了，按 F 下车"));
    }
    if(!Use||Panel)return;
    if(Ride->Phase==FRide::Driving)
    {
        Ride->Stopping=true;
        if(Ride->Speed<40.){Ride->Phase=FRide::Arrived;Alight();return;}
        Ride->Track.StopAt(Ride->Along+FMath::Square(Ride->Speed)/(2.*RideRoads::FTrack::Brake)+420.);
        Ride->PullTo=230.;
        Say(TEXT("好，前面停车"));
    }
    else Alight();
}
