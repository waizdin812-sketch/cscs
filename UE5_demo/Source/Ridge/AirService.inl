// One scheduled twin in the island world. A timetable belongs to one
// survey, including the surveyed runway elevations and both gate pads.
bool CoastAir::FSchedule::Load(const FString& Root,uint32 RegionCRC)
{
    TArray<uint8> Data;
    if(!FFileHelper::LoadFileToArray(Data,*(Root/TEXT("Weathered/Flights.rdg")))||
       Data.Num()!=24+48+Frames*44)return false;
    FMemoryReader In(Data);
    uint32 Parent=0,Check=0;
    int32 Version=0,LegTime=0,Hz=0,Count=0;
    In<<Version<<Parent<<Check<<LegTime<<Hz<<Count;
    if(Version!=16001||Parent!=RegionCRC||Check!=FCrc::MemCrc32(Data.GetData()+24,Data.Num()-24)||
       LegTime!=Period||Hz!=Frequency||Count!=Frames)return false;
    auto Scalar=[&In](){float Value=0.f;In<<Value;return double(Value);};
    auto Point=[&Scalar]()
    {
        const double X=Scalar();
        const double Y=Scalar();
        const double Z=Scalar();
        return FVector(X,Y,Z)*100.;
    };
    const FBox Bounds(FVector(-102400.,-102400.,100.),FVector(307200.,307200.,65000.));
    for(auto& Stop:Gates)
    {
        Stop.Feet=Point();
        Stop.Yaw=Scalar();Stop.Dwell=Scalar();Stop.Touchdown=Scalar();
        if(!Bounds.IsInside(Stop.Feet)||!(Stop.Dwell>14.&&Stop.Dwell<Period*.5&&
           Stop.Touchdown>Stop.Dwell+50.&&Stop.Touchdown<Period-16.&&FMath::Abs(Stop.Yaw)<=360.))return false;
    }
    TArray<FTrip> Buffer;
    Buffer.Reserve(Frames);
    const int32 Stride=Period*Frequency;
    for(int32 I=0;I<Count;++I)
    {
        FTrip& Trip=Buffer.AddDefaulted_GetRef();
        Trip.At=Point();
        const double YawDeg=Scalar(),Climb=Scalar(),Bank=Scalar();
        Trip.Speed=Scalar();Trip.Throttle=Scalar();Trip.Flaps=Scalar();Trip.Door=Scalar();
        const double Step=Scalar();
        if(!Bounds.IsInside(Trip.At)||!(FMath::Abs(YawDeg)<=360.&&FMath::Abs(Climb)<24.&&FMath::Abs(Bank)<35.&&
            Trip.Speed>=0.&&Trip.Speed<68.&&Trip.Throttle>=0.&&Trip.Throttle<=1.&&
            Trip.Flaps>=0.&&Trip.Flaps<=1.&&Trip.Door>=0.&&Trip.Door<=1.&&Step>=0.&&Step<=7.)||
            Step!=double(int32(Step)))return false;
        Trip.Attitude=FRotator(Climb,YawDeg,Bank);
        Trip.Leg=I/Stride;
        Trip.Seconds=double(I%Stride)/Frequency;
        Trip.Stage=int32(Step);
        if(Trip.Door>.001&&(Trip.Stage!=0||Trip.Speed>.01))return false;
        if(Trip.Stage==0&&(FVector::Dist(Trip.At,Gates[Trip.Leg].Feet)>6000.||
            FMath::Abs(Trip.At.Z-Gates[Trip.Leg].Feet.Z)>20.))return false;
        if(I>0)
        {
            const auto& Last=Buffer[I-1];
            // Integrate blade speed and ground speed, not the frame
            // count. Time jumps, low fps and cockpit changes stay in sync.
            const double Rpm=FMath::Sqrt(Trip.Throttle)*1307.;
            Trip.Spin=Last.Spin+6.*Rpm/Frequency;
            const double Coasting=Trip.Stage==3?FMath::Max(.0,1.-(Trip.At.Z-Gates[Trip.Leg].Feet.Z)/3600.):.0;
            const double TyreSpeed=(Trip.Stage>=3&&Trip.Stage<=5)?Coasting*Trip.Speed:Trip.Speed;
            Trip.Wheel=Last.Wheel+FMath::RadiansToDegrees(TyreSpeed/.4)/Frequency;
        }
    }
    if(In.IsError()||In.Tell()!=Data.Num())return false;
    for(int32 I=0;I<Count;++I)
    {
        const auto& Prev=Buffer[I];
        const auto& Next=Buffer[(I+1)%Count];
        if(FVector::DistSquared(Prev.At,Next.At)>FMath::Square(700.)||
           FMath::Abs(FMath::FindDeltaAngleDegrees(Prev.Attitude.Yaw,Next.Attitude.Yaw))>3.||
           FMath::Abs(Prev.Speed-Next.Speed)>1.)return false;
    }
    for(int32 I=0;I<2;++I)
    {
        if(Buffer[I*Stride].Stage!=0||Buffer[I*Stride+4*Frequency].Door<.99||
           Buffer[(I+1)*Stride-1].Stage!=7)return false;
    }
    Samples=MoveTemp(Buffer);
    UE_LOG(LogTemp,Display,TEXT("LC160 timetable %d frames, gate %.2f / %.2f, touchdown %.2f / %.2f"),
        Frames,Gates[0].Dwell,Gates[1].Dwell,Gates[0].Touchdown,Gates[1].Touchdown);
    return true;
}

CoastAir::FTrip CoastAir::FSchedule::Sample(double Time) const
{
    if(!Operational())return {};
    const double Second=CoastRail::Wrap(Time,Period*2.);
    const double Frame=Second*Frequency;
    const int32 I=FMath::Min(Frames-1,FMath::FloorToInt32(Frame));
    const auto& A=Samples[I];
    const auto& B=Samples[(I+1)%Frames];
    const double T=FMath::Clamp(Frame-double(I),0.,1.);
    FTrip Result=A;
    Result.Seconds=Second-A.Leg*Period;
    Result.At=FMath::Lerp(A.At,B.At,T);
    Result.Attitude.Yaw+=T*FMath::FindDeltaAngleDegrees(A.Attitude.Yaw,B.Attitude.Yaw);
    Result.Attitude.Pitch=FMath::Lerp(A.Attitude.Pitch,B.Attitude.Pitch,T);
    Result.Attitude.Roll=FMath::Lerp(A.Attitude.Roll,B.Attitude.Roll,T);
    Result.Speed=FMath::Lerp(A.Speed,B.Speed,T);
    Result.Throttle=FMath::Lerp(A.Throttle,B.Throttle,T);
    Result.Flaps=FMath::Lerp(A.Flaps,B.Flaps,T);
    Result.Door=FMath::Lerp(A.Door,B.Door,T);
    if(I+1<Frames)
    {
        Result.Spin=FMath::Lerp(A.Spin,B.Spin,T);
        Result.Wheel=FMath::Lerp(A.Wheel,B.Wheel,T);
    }
    return Result;
}

void ARidgeIsland::ShowFlight(const CoastAir::FTrip& Trip)
{
    Airframe=Trip;
    auto& Rider=*Walker.Get();
    auto& Life=Rider.Lan;
    const double Dist2=FVector::DistSquared(Trip.At,Rider.GetActorLocation());
    const bool Near=OnFlight()||(!BelowStreet()&&Dist2<FMath::Square(179000.));
    if(!Near&&!Commuter.Visible)return;
    // Templates: main shell, two engine discs, stair-door, three wheels,
    // paired flaps. Their origins are the physical hinges in the model.
    constexpr int32 Sections[]={10,11,11,12,13,13,13,14,15,15,15,15,16,16};
    if(Near&&Commuter.Panels.IsEmpty())
    {
        for(int32 Number:Sections)
        {
            if(Number>=15&&!RollingStock.Contains(Number))break;
            const auto& Template=RollingStock.FindChecked(Number);
            FTile Module;
            Module.Kind=Template.Kind;
            Module.Offset=Template.Offset;
            Module.Count=Template.Count;
            Load(Module,false);
            Commuter.Panels.Add(Module.Parts.Num()?Module.Parts[0]:TWeakObjectPtr<UPrimitiveComponent>());
        }
    }
    const FQuat Pose=Trip.Attitude.Quaternion();
    const auto Around=[](const FVector& Axis,double Degrees)
    {
        return FQuat(Axis,FMath::DegreesToRadians(FMath::Fmod(Degrees,360.)));
    };
    for(int32 J=0;J<Commuter.Panels.Num();++J)
    {
        auto* Part=Commuter.Panels[J].Get();
        if(!Part)continue;
        if(!Near){Part->SetVisibility(false);continue;}
        FVector Pivot=Trip.At;
        FQuat Turn=FQuat::Identity;
        if(J==1||J==2)
        {
            Pivot=Trip.Local(3.133,J==1?-3.43:3.43,3.229);
            Turn=Around(FVector::ForwardVector,J==1?Trip.Spin:29.-Trip.Spin);
        }
        else if(J==3)
        {
            Pivot=Trip.Local(-4.41,-1.175,1.082);
            Turn=Around(FVector::ForwardVector,124.8*Trip.Door);
        }
        else if(J==4||J==5)
        {
            Pivot=Trip.Local(-.158,J==4?-1.811:1.811,.4);
            Turn=Around(FVector::RightVector,Trip.Wheel);
        }
        else if(J==6)
        {
            Pivot=Trip.Local(4.789,0.,.313);
            Turn=Around(FVector::RightVector,Trip.Wheel/.7825);
            Part->SetWorldScale3D(FVector(.7825));
        }
        else if(J==7)
        {
            Pivot=Trip.Local(-.693,.0,3.42);
            Turn=Around(FVector::RightVector,-31.*Trip.Flaps);
        }
        else if(J<12&&J>=8)
        {
            const bool Altimeter=(J&1)!=0;
            const double Dial=(J<10?-.525:.525)+.21+(Altimeter?.079:-.079);
            const double Reading=Altimeter?Trip.At.Z/30000.:Trip.Speed*3.6/200.;
            Pivot=Trip.Local(4.505,Dial,1.891);
            Turn=Around(FVector::ForwardVector,135.-270.*FMath::Clamp(Reading,0.,1.));
        }
        else if(J>=12)
        {
            const double Rise=FMath::Clamp(Trip.Attitude.Pitch,-16.,16.)*.00094;
            // Counter-rotate the horizon card under the fixed reference.
            Pivot=Trip.Local(4.513,(J==12?-.525:.525)-.21,1.858-Rise);
            Turn=Around(FVector::ForwardVector,Trip.Attitude.Roll);
        }
        Part->SetWorldLocationAndRotation(Pivot,Pose*Turn,false,nullptr,ETeleportType::TeleportPhysics);
        if(!Commuter.Visible)Part->SetVisibility(true);
    }
    Commuter.Visible=Near;
    // Each row is located by the cushion. Seated clips are rooted below
    // the shoes, forward of the hips. These offsets are measured across
    // both loops with the same near rigs used inside the cabin.
    constexpr double Seats[][2]={{4.034,-.552},{4.034,.552},{2.421,.572},{1.391,-.572},
                                   {-.669,.572},{-2.729,-.572},{-1.699,.572}};
    constexpr int32 Types[]={4,3,20,4,19,3,18};
    constexpr double FootAdvance[]={.294,.325,.301,.294,.316,.325,.308};
    static_assert(UE_ARRAY_COUNT(Seats)==UE_ARRAY_COUNT(AirCrew));
    static_assert(UE_ARRAY_COUNT(FootAdvance)==UE_ARRAY_COUNT(AirCrew));
    for(int32 J=0;J<UE_ARRAY_COUNT(AirCrew);++J)
    {
        auto& Person=AirCrew[J];
        const int32 Clip=J==4?ResidentPose::SeatChat:ResidentPose::Seated;
        if(!Near||(!OnFlight()&&Dist2>FMath::Square(5400.))||Life.Moves.IsEmpty()||Life.ClipCount[Clip]<1)
        {
            if(Person)StreetPose(Person,FString(),FVector::ZeroVector,0.f,nullptr,0,false);
            continue;
        }
        const int32 Model=Types[J];
        const auto Skin=ResidentPose::WithMesh(TEXT("Q02"),ResidentExtras.Contains(Model)?Model:0);
        const double Ahead=ResidentExtras.Contains(Model)?FootAdvance[J]:.324;
        const FVector Feet=Trip.Local(Seats[J][0]+Ahead,Seats[J][1],1.087);
        const int32 Frame=Life.ClipStart[Clip]+(int32(Age*27.f)+J*31)%Life.ClipCount[Clip];
        StreetPose(Person,Skin,Feet,float(Trip.Attitude.Yaw),Life.Moves.GetData(),Frame,true);
        if(Person&&Person->Body.IsValid())
        {
            const auto Offset=Pose.RotateVector(FVector(0.,0.,-Person->Grounding));
            Person->Body->SetWorldLocationAndRotation(Feet+Offset,Pose*FRotator(0.,-90.,0.).Quaternion(),
                false,nullptr,ETeleportType::TeleportPhysics);
        }
    }
}

FVector ARidgeIsland::AirEntrance(int32 Gate) const
{
    const double Headroom=Walker.IsValid()?Walker->GetSimpleCollisionHalfHeight()+4.:96.;
    return Flight.Gates[Gate].Feet+FVector(0.,0.,Headroom);
}

void ARidgeIsland::AirLanding(int32 Gate)
{
    auto& Rider=*Walker.Get();
    auto* Move=Rider.GetCharacterMovement();
    Rider.StopJumping();
    Rider.SetBase(nullptr);
    Rider.ConsumeMovementInputVector();
    Move->StopMovementImmediately();
    const auto Spot=AirEntrance(Gate);
    Departure=INDEX_NONE;
    FlightEnd=0.;
    AirCamera=0;
    Passenger={};
    Rider.SetActorLocation(Spot,false,nullptr,ETeleportType::TeleportPhysics);
    if(auto* Control=Rider.GetController())Control->SetControlRotation(FRotator(-4.,Flight.Gates[Gate].Yaw+180.,0.));
    Stream(true);
    Move->SetMovementMode(MOVE_Walking);
    LandingSpeed=0.f;
    PreviousStep=Spot;
    UE_LOG(LogTemp,Display,TEXT("LC160 landed %s"),CoastAir::FSchedule::Name(Gate));
}

void ARidgeIsland::SeatView(int32 View)
{
    AirCamera=View;
    if(auto* Control=Walker->GetController())
    {
        const double Relative=View==1?-77.:View==2?0.:21.;
        Control->SetControlRotation(FRotator(View==1?-10.:View==2?-11.:-13.,AirHeading+Relative,.0));
    }
}

bool ARidgeIsland::AirView(FMinimalViewInfo& Out) const
{
    if(!OnFlight()||!Walker.IsValid())return false;
    const auto Look=Walker->GetControlRotation();
    const double Tilt=FRotator::NormalizeAxis(Look.Pitch);
    if(AirCamera==0)
    {
        // Keep the trailing camera above the apron, even on touchdown.
        // Orbit around the actual centre of lift without inheriting roll.
        Out.Rotation=FRotator(FMath::Clamp(Tilt,-71.,-5.),Look.Yaw,.0);
        const auto Target=Airframe.Local(-.79,0.,2.692);
        Out.Location=Target-Out.Rotation.Vector()*2840.;
        Out.FOV=63.f;
    }
    else
    {
        const bool Window=AirCamera==1;
        const FRotator LocalLook(FMath::Clamp(Tilt,-58.,53.),
            FMath::FindDeltaAngleDegrees(Airframe.Attitude.Yaw,Look.Yaw),.0);
        if(Window)
        {
            // Lean towards the aisle when looking along the rows. The
            // outward view stays level with the centre of the window.
            const double YawOffset=FMath::Abs(LocalLook.Yaw);
            const double Lean=1.-FMath::SmoothStep(8.,61.,FMath::Min(YawOffset,180.-YawOffset));
            Out.Location=Airframe.Local(-.627,-.683+.536*Lean,2.361+.235*Lean);
        }
        else Out.Location=Airframe.Local(3.518,.0,2.407);
        Out.Rotation=(Airframe.Attitude.Quaternion()*LocalLook.Quaternion()).Rotator();
        Out.FOV=Window?79.f:96.f;
    }
    return true;
}

bool ARidgeIsland::AdvanceFlight(bool Use,bool Skip)
{
    using Service=CoastAir::FSchedule;
    auto& Rider=*Walker.Get();
    auto& Game=Rider.Lan;
    auto* PC=Cast<APlayerController>(Rider.GetController());
    double Now=Game.World.Time/24.;
    auto Trip=Flight.Sample(Now);
    auto Wait=[&](double Span)
    {
        if(Span<=0.)return;
        Game.World.Advance(24.*Span);
        Rider.Atmosphere.Simulate(float(Span),float(Trip.At.Z*.01),true);
        Now=Game.World.Time/24.;
        Trip=Flight.Sample(Now);
    };
    bool Entered=false;
    if(!OnFlight()&&PC&&!BelowStreet()&&!OnBus()&&Game.World.Driver!=Game.Id&&!Game.Motion.Busy()&&!Game.Inspect)
    {
        const FVector Where=Rider.GetActorLocation();
        for(int32 J=0;J<2;++J)
        {
            const auto& Stop=Flight.Gates[J];
            const double Gap=FVector::Dist2D(Stop.Feet,Where);
            if(Gap>1090.||FMath::Abs(Where.Z-Stop.Feet.Z-88.)>109.)continue;
            const auto Offset=FRotator(0.,Stop.Yaw,0.).UnrotateVector(Where-Stop.Feet);
            const bool Queue=FMath::Abs(Offset.X)<383.&&FMath::Abs(Offset.Y)<146.;
            auto IsOpen=[&](){return Trip.Leg==J&&Trip.Stage==0&&Trip.Door>.988&&Trip.Seconds<Stop.Dwell-7.84;};
            auto TimeToBoard=[&]()
            {
                return CoastRail::Wrap(J*Service::Period+3.12-Now,2.*Service::Period);
            };
            if(Queue&&Skip&&!IsOpen())Wait(TimeToBoard());
            Passenger.Banner=FString::Printf(TEXT("LC 16%d     %s    /    飞往 %s"),J+1,
                J?TEXT("W1"):TEXT("A5"),Service::Name(1-J));
            if(!Queue)Passenger.Hint=TEXT("走到候机棚中央的登机通道");
            else if(IsOpen())
            {
                Passenger.Hint=FString::Printf(TEXT("F    登机    /    还有 %d 秒停止登机"),
                    FMath::Max(1,FMath::CeilToInt32(Stop.Dwell-7.84-Trip.Seconds)));
                if(Use)
                {
                    Entered=true;
                    Departure=J;
                    AirHeading=Trip.Attitude.Yaw;
                    FlightEnd=Now+Service::Period-Trip.Seconds+2.91;
                    Rider.SetBase(nullptr);
                    Rider.StopJumping();
                    Rider.ConsumeMovementInputVector();
                    Rider.GetCharacterMovement()->StopMovementImmediately();
                    Rider.GetCharacterMovement()->DisableMovement();
                    SeatView(0);
                    UE_LOG(LogTemp,Display,TEXT("LC160 boarded %s, arrival in %.2fs"),Service::Name(J),FlightEnd-Now);
                }
            }
            else Passenger.Hint=FString::Printf(TEXT("距登机 %d 秒    /    F7    快进等待"),
                FMath::Max(1,FMath::CeilToInt32(TimeToBoard())));
            if(!Entered)
            {
                ShowFlight(Trip);
                return true;
            }
            break;
        }
    }
    if(!OnFlight())
    {
        ShowFlight(Trip);
        return false;
    }
    if(Skip&&!Entered)Wait(FlightEnd-Now);
    if(Now>=FlightEnd-.00001||Now<FlightEnd-Service::Period-4.)
    {
        const int32 Gate=1-Departure;
        AirLanding(Gate);
        ShowFlight(Trip);
        Game.Say(FString(TEXT("航班已抵达  "))+Service::Name(Gate));
        return true;
    }
    if(Use&&!Entered&&Trip.Leg==Departure&&Trip.Stage==0&&Trip.Door>.988)
    {
        AirLanding(Departure);
        ShowFlight(Trip);
        return true;
    }
    AirHeading=Trip.Attitude.Yaw;
    if(PC)
    {
        if(!Entered)
        {
            FRotator View=PC->GetControlRotation();
            View.Yaw+=FMath::FindDeltaAngleDegrees(Airframe.Attitude.Yaw,AirHeading);
            PC->SetControlRotation(View);
        }
        if(!Game.Panel&&PC->WasInputKeyJustPressed(EKeys::F8))SeatView((AirCamera+1)%3);
    }
    if(Rider.GetCharacterMovement()->MovementMode!=MOVE_None)Rider.GetCharacterMovement()->DisableMovement();
    Rider.SetActorLocation(Trip.Local(-.643,-.591,1.743),false,nullptr,ETeleportType::TeleportPhysics);
    ShowFlight(Trip);
    static const TCHAR* const Stages[]={TEXT("登机"),TEXT("滑出"),TEXT("起飞滑跑"),TEXT("爬升"),
            TEXT("巡航"),TEXT("进近"),TEXT("着陆滑跑"),TEXT("滑入")};
    const bool Arrived=Trip.Leg!=Departure;
    Passenger.Banner=FString::Printf(TEXT("LC 16%d    %s    /    %s    %d km/h    %d m"),Departure+1,
        Service::Name(1-Departure),Arrived?TEXT("抵达"):Stages[Trip.Stage],
        FMath::RoundToInt32(Trip.Speed*3.6),FMath::RoundToInt32(Trip.At.Z*.01));
    Passenger.Hint=FString::Printf(TEXT("F8  切换视角   /   F7  快进到站   /   %d 秒%s"),
        FMath::Max(1,FMath::CeilToInt32(FlightEnd-Now)),
        !Arrived&&Trip.Door>.988?TEXT("   /   F  离机"):TEXT(""));
    return true;
}
