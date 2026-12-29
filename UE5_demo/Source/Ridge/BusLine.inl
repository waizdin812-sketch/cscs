// B1 has a single continuous lane pair with a turning deck at each end.
// Visible bodies, tyres, doors and passengers are positioned from one sample.
void ARidgeIsland::ShowBus(FCoach& Group,int32 Number,const CoastRail::FService* Trip)
{
    auto Release=[this](TSharedPtr<FPineClerk>& Part)
    {
        if(Part)StreetPose(Part,FString(),FVector::ZeroVector,0,nullptr,0,false);
    };
    if(!Trip)
    {
        if(Group.Visible)
        {
            for(auto& Weak:Group.Panels)if(auto* Part=Weak.Get())Part->SetVisibility(false);
            for(auto& Crew:Group.Crew)Release(Crew);
        }
        Group.Visible=false;
        return;
    }
    if(Group.Panels.IsEmpty())
    {
        for(int32 J=0;J<7;++J)
        {
            const auto& Template=RollingStock.FindChecked(6+FMath::Min(J,3));
            FTile Module;
            Module.Kind=Template.Kind;
            Module.Offset=Template.Offset;
            Module.Count=Template.Count;
            Load(Module,false);
            Group.Panels.Add(Module.Parts.Num()?Module.Parts[0]:TWeakObjectPtr<UPrimitiveComponent>());
        }
    }
    const auto Body=BusLine.Car(Trip->Metres,0);
    const FRotator Facing(0.,Body.Yaw(),0.);
    const double Rotation=FMath::Fmod(-FMath::RadiansToDegrees(Trip->Metres/.462),360.);
    const auto Header=BusLine.Track(Trip->Metres+2.004,0.);
    const double Steering=FMath::FindDeltaAngleDegrees(Body.Yaw(),Header.Yaw())*2.;
    for(int32 J=0;J<7;++J)
    {
        auto* Part=Group.Panels[J].Get();
        if(!Part)continue;
        const bool Tyre=J>=3;
        const int32 Side=(J%2)?1:-1;
        const double Slide=J==1?-.702*Trip->Doors:J==2?.702*Trip->Doors:0.;
        const FVector At=Tyre?Body.World(J<5?2.004:-3.831,1.097*Side,.462):
            Body.World(Slide,J?FMath::Min(.131,Trip->Doors*.86):0.);
        const auto Yaw=Tyre?FRotator(Rotation*Side,Facing.Yaw+(Side>0?0.:180.)+(J<5?Steering:0.),0.):Facing;
        Part->SetWorldLocationAndRotation(At,Yaw,false,nullptr,ETeleportType::TeleportPhysics);
        if(!Group.Visible)Part->SetVisibility(true);
    }
    Group.Visible=true;
    auto& Life=Walker->Lan;
    const double Range=FVector::DistSquared(Walker->GetActorLocation(),Body.At*100.);
    constexpr double Seats[][2]={{4.661,-.684},{-2.103,.92},{-.461,-.92},{-4.443,-.931}};
    constexpr int32 Primitives[]={4,18,20,3,19,2,16};
    for(int32 J=0;J<4;++J)
    {
        auto& Crew=Group.Crew[J];
        const int32 Clip=J==2?ResidentPose::SeatChat:ResidentPose::Seated;
        if(Range>FMath::Square(J?2860.:4390.)||Life.Moves.IsEmpty()||Life.ClipCount[Clip]<1)
        {
            Release(Crew);
            continue;
        }
        const int32 BodyType=Primitives[(Number+J*2)%UE_ARRAY_COUNT(Primitives)];
        const auto Skin=ResidentPose::WithMesh(TEXT("Q02"),ResidentExtras.Contains(BodyType)?BodyType:0);
        const int32 Pose=Life.ClipStart[Clip]+(int32(Age*28.f)+J*33+Number*5)%Life.ClipCount[Clip];
        StreetPose(Crew,Skin,Body.World(Seats[J][0],Seats[J][1],.414),float(Facing.Yaw),Life.Moves.GetData(),Pose,true);
    }
}

void ARidgeIsland::BusLanding(int32 Stop,bool Upstairs,bool RideExit)
{
    const auto& Place=BusLine.Stops[Stop];
    auto& Rider=*Walker.Get();
    auto* Move=Rider.GetCharacterMovement();
    Rider.SetBase(nullptr);
    Rider.StopJumping();
    Move->StopMovementImmediately();
    Rider.ConsumeMovementInputVector();
    const double HeadRoom=Rider.GetSimpleCollisionHalfHeight()*.01+.044;
    const auto& Deck=Place.Platform;
    Passenger={};
    const auto Spot=Upstairs?Deck.World(RideExit?3.91:4.727,RideExit?2.639:4.656,.319+HeadRoom):
        Place.Lift.World(0.,-.41,HeadRoom);
    Rider.SetActorLocation(Spot,false,nullptr,ETeleportType::TeleportPhysics);
    Rider.GetController()->SetControlRotation(FRotator(-4.,Deck.Yaw()+(RideExit?91.:-94.),0.));
    RailSound(0.,0.);
    Stream(true);
    Move->SetMovementMode(MOVE_Walking);
    LandingSpeed=0;
    PreviousStep=Spot;
    UE_LOG(LogTemp,Display,TEXT("B1 landing stop=%d upstairs=%d alight=%d"),Stop+1,int(Upstairs),int(RideExit));
}

bool ARidgeIsland::BusInput(bool Use,bool Skip)
{
    using namespace CoastRail;
    auto& Rider=*Walker.Get();
    auto& Game=Rider.Lan;
    const auto Here=Rider.GetActorLocation();
    Shuttles.SetNum(BusLine.Count);
    if(BelowStreet()||(!OnBus()&&(FMath::Abs(Here.Y-35540.)>19900.||FMath::Abs(Here.X-215100.)>45800.)))
    {
        for(auto& Group:Shuttles)if(Group.Visible)ShowBus(Group,0,nullptr);
        return false;
    }
    bool Handled=OnBus(),Boarded=false;
    double Now=Game.World.Time/24.;
    auto Wait=[&](double Span)
    {
        Game.World.Advance(Span*24.);
        Rider.Atmosphere.Simulate(float(Span),float(BusLine.Level),true);
        Now=Game.World.Time/24.;
    };
    const int32 StopsCount=BusLine.Stops.Num();
    if(!Handled&&Game.World.Driver!=Game.Id&&!Game.Inspect&&!Game.Motion.Busy())
    for(int32 J=0;J<StopsCount;++J)
    {
        const auto& Stop=BusLine.Stops[J];
        const auto Ground=Stop.Lift.Relative(Here);
        const auto Local=Stop.Platform.Relative(Here);
        if(FMath::Abs(Local.X)>8.)continue;
        const bool Downstairs=FMath::Abs(Here.Z-Stop.Lift.At.Z*100.-87.)<92.;
        const bool Upstairs=FMath::Abs(Here.Z-BusLine.Level*100.-117.)<102.;
        const bool AtLift=FMath::Abs(Ground.X)<1.37&&Ground.Y> -1.267&&Ground.Y<1.08;
        if(!(Downstairs&&AtLift)&&!(Upstairs&&Local.Y>1.154&&Local.Y<6.48))continue;
        Handled=true;
        int32 Next=(J+1)%StopsCount;
        if(Stop.Title==BusLine.Stops[Next].Title)Next=(Next+1)%StopsCount;
        Passenger.Banner=TEXT("B1   ")+Stop.Title+TEXT("    /    开往   ")+BusLine.Stops[Next].Title;
        if(AtLift)
        {
            Passenger.Hint=Downstairs?TEXT("F    乘电梯进入站台"):TEXT("F    乘电梯回到地面");
            if(Use)BusLanding(J,Downstairs,false);
            break;
        }
        if(Local.Y<1.765)
            Rider.SetActorLocation(Stop.Platform.World(Local.X,1.794,Here.Z*.01-BusLine.Level),false,nullptr,ETeleportType::TeleportPhysics);
        if(Local.Y>3.847)
        {
            Passenger.Hint=TEXT("走向候车线    /    电梯回到地面");
            break;
        }
        double Remaining=0.;
        const int32 Which=BusLine.Closest(J,0,Now,Remaining);
        if(Skip&&Remaining> -DoorTime)Wait(Remaining+1.82);
        const auto Bus=BusLine.Sample(0,Which,Now);
        if(Bus.Station==J&&Bus.Open())
        {
            Passenger.Hint=FString::Printf(TEXT("F    上车    /    %d 秒后关门"),FMath::Max(1,FMath::CeilToInt32(Dwell-Bus.Seconds-DoorTime)));
            if(Use)
            {
                Boarded=true;
                Passenger.Bus=true;
                Passenger.Station=J;
                Passenger.Train=Which;
                Passenger.Side=0;
                Passenger.Heading=Stop.Platform.Yaw();
                Rider.SetBase(nullptr);
                Rider.StopJumping();
                Rider.ConsumeMovementInputVector();
                Rider.GetCharacterMovement()->StopMovementImmediately();
                Rider.GetCharacterMovement()->DisableMovement();
                Rider.GetController()->SetControlRotation(FRotator(-4.,Passenger.Heading+2.,0.));
                UE_LOG(LogTemp,Display,TEXT("B1 board stop=%d service=%d"),J+1,Which);
            }
        }
        else Passenger.Hint=Remaining>0.?FString::Printf(TEXT("公交还有 %d 秒到站    /    F7   快进等待"),
            FMath::CeilToInt32(Remaining)):TEXT("请等车门打开");
        break;
    }
    if(OnBus())
    {
        auto Bus=BusLine.Sample(0,Passenger.Train,Now);
        if(Skip&&!Boarded)
        {
            Wait(Bus.TimeLeft+1.82);
            Bus=BusLine.Sample(0,Passenger.Train,Now);
        }
        Passenger.Station=Bus.Station;
        if(Bus.Open()&&((Use&&!Boarded)||Passenger.Alight))
        {
            BusLanding(Bus.Station,true,true);
            return true;
        }
        if(Use&&!Boarded)Passenger.Alight=!Passenger.Alight;
        const auto Body=BusLine.Car(Bus.Metres,0);
        const double SeatHeight=Rider.GetSimpleCollisionHalfHeight()*.01+.4;
        Rider.SetActorLocation(Body.World(-1.125,.022,SeatHeight),false,nullptr,ETeleportType::TeleportPhysics);
        auto* Control=Rider.GetController();
        auto View=Control->GetControlRotation();
        View.Yaw+=FMath::FindDeltaAngleDegrees(Passenger.Heading,Body.Yaw());
        Control->SetControlRotation(View);
        Passenger.Heading=Body.Yaw();
        Passenger.Banner=FString::Printf(TEXT("B1     %s     %s    /    %d 秒"),Bus.Halt()?TEXT("本站"):TEXT("下一站"),
            *BusLine.Stops[Bus.Halt()?Bus.Station:Bus.Next].Title,FMath::CeilToInt32(Bus.Halt()?Dwell-Bus.Seconds:Bus.TimeLeft));
        Passenger.Hint=Bus.Open()?TEXT("F    下车    /    F7    快进到下一站"):
            Passenger.Alight?TEXT("下一站自动下车    /    F   取消    /    F7   快进"):TEXT("F   下一站下车    /    F7   快进到下一站");
        RailSound(Bus.Speed*.81,Bus.Doors*(1.-Bus.Doors)*3.77);
    }
    const FVector NowHere=Rider.GetActorLocation();
    for(int32 J=0;J<Shuttles.Num();++J)
    {
        const auto Bus=BusLine.Sample(0,J,Now);
        const auto Cabin=BusLine.Track(Bus.Metres,0.);
        const bool Visible=FVector::DistSquared(NowHere,Cabin.At*100.)<FMath::Square(17900.);
        ShowBus(Shuttles[J],J,Visible?&Bus:nullptr);
    }
    return Handled;
}
