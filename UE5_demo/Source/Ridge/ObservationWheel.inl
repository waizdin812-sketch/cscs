// The only boarding position is the gated ramp on the south side.
// Independently streamed machinery and first person view share Sample().
FVector ARidgeIsland::WheelEntrance() const
{
    const double Headroom=Walker.IsValid()?Walker->GetSimpleCollisionHalfHeight()+4.:96.;
    return WheelBase.TransformPosition(FVector(0.,-297.,CoastWheel::BoardHeight+Headroom));
}

void ARidgeIsland::LeaveWheel()
{
    WheelSeat=INDEX_NONE;
    WheelFinish=0.;
    Passenger={};
    if(!Walker.IsValid())return;
    auto& Guest=*Walker.Get();
    auto* Move=Guest.GetCharacterMovement();
    Guest.StopJumping();
    Guest.ConsumeMovementInputVector();
    Guest.SetBase(nullptr);
    Move->StopMovementImmediately();
    const FVector Spot=WheelEntrance();
    Guest.SetActorLocation(Spot,false,nullptr,ETeleportType::TeleportPhysics);
    if(auto* Control=Guest.GetController())
        Control->SetControlRotation(FRotator(-5.,WheelBase.Rotator().Yaw-90.,0.));
    Stream(true);
    Move->SetMovementMode(MOVE_Walking);
    PreviousStep=Spot;
    LandingSpeed=0.f;
    UE_LOG(LogTemp,Display,TEXT("Songyuan wheel: back on platform"));
}

bool ARidgeIsland::WheelView(FMinimalViewInfo& Out) const
{
    if(!OnWheel()||!Walker.IsValid())return false;
    const auto Frame=CoastWheel::Sample(Walker->Lan.World.Time/24.);
    const auto Car=Frame.Car(WheelSeat);
    const auto Look=Walker->GetControlRotation();
    // Keep the eye inside the cage while allowing the visitor to turn
    // around freely. The car sill is 87 cm above the floor.
    const auto Seat=Car.TransformPosition(FVector(28.,.0,CoastWheel::Floor+147.));
    Out.Location=WheelBase.TransformPosition(Seat);
    Out.Rotation=FRotator(FMath::Clamp(FRotator::NormalizeAxis(Look.Pitch),-76.,54.),Look.Yaw,0.);
    Out.FOV=84.f;
    return true;
}

bool ARidgeIsland::WheelInput(bool Use,bool Skip)
{
    if(!HasWheel||!Walker.IsValid()||OnTrain()||BelowStreet()||OnFlight())return false;
    auto& Guest=*Walker.Get();
    auto& Game=Guest.Lan;
    const FVector Feet=WheelBase.InverseTransformPosition(Guest.GetActorLocation())-
        FVector(0.,0.,Guest.GetSimpleCollisionHalfHeight());
    if(!OnWheel()&&(Game.World.Driver==Game.Id||Game.Motion.Busy()||Game.Inspect||
        FMath::Abs(Feet.X)>144.||Feet.Y< -492.||Feet.Y> -103.||
        FMath::Abs(Feet.Z-CoastWheel::BoardHeight)>48.))return false;
    double Now=Game.World.Time/24.;
    auto Frame=CoastWheel::Sample(Now);
    auto Advance=[&](double Span)
    {
        if(Span<=0.)return;
        Game.World.Advance(Span*24.);
        Guest.Atmosphere.Simulate(float(Span),float(Guest.GetActorLocation().Z*.01),true);
        Now=Game.World.Time/24.;
        Frame=CoastWheel::Sample(Now);
    };
    Passenger.Banner=TEXT("童梦大道    /    云顶摩天轮");
    if(!OnWheel())
    {
        if(Skip)Advance(Frame.Wait());
        if(!Frame.Ready())
        {
            Passenger.Hint=FString::Printf(TEXT("%d 秒后登乘    /    F7  快进等待"),
                FMath::Max(1,FMath::CeilToInt32(Frame.Wait())));
            return true;
        }
        Passenger.Hint=TEXT("F   登乘    /    单圈 3 分钟");
        if(!Use)return true;
        WheelSeat=Frame.Bottom();
        WheelFinish=Now-Frame.Phase+CoastWheel::Period+.16;
        Guest.StopJumping();
        Guest.ConsumeMovementInputVector();
        Guest.SetBase(nullptr);
        Guest.GetCharacterMovement()->StopMovementImmediately();
        Guest.GetCharacterMovement()->DisableMovement();
        if(auto* Control=Guest.GetController())
            Control->SetControlRotation(FRotator(-8.,WheelBase.Rotator().Yaw-90.,0.));
        UE_LOG(LogTemp,Display,TEXT("Songyuan wheel: boarded cabin %d"),WheelSeat);
    }
    else
    {
        if(Skip)Advance(WheelFinish-Now);
        if(Now>=WheelFinish-.00001||Now<WheelFinish-CoastWheel::Period-.5||
            (Use&&Frame.Bottom()==WheelSeat&&Frame.Ready()))
        {
            LeaveWheel();
            return true;
        }
    }
    if(Guest.GetCharacterMovement()->MovementMode!=MOVE_None)
        Guest.GetCharacterMovement()->DisableMovement();
    const FVector Seat=Frame.Car(WheelSeat).TransformPosition(FVector(0.,0.,CoastWheel::Floor+92.));
    Guest.SetActorLocation(WheelBase.TransformPosition(Seat),false,nullptr,ETeleportType::TeleportPhysics);
    Passenger.Banner=FString::Printf(TEXT("云顶摩天轮    /    %02d 号舱    /    离地 %.1f 米"),
        WheelSeat+1,(Seat.Z-92.-CoastWheel::BoardHeight)*.01);
    Passenger.Hint=FString::Printf(TEXT("%d 秒返回登乘台    /    F7  快进一圈%s"),
        FMath::Max(1,FMath::CeilToInt32(WheelFinish-Now)),
        Frame.Ready()&&Frame.Bottom()==WheelSeat?TEXT("    /    F  离舱"):TEXT(""));
    return true;
}
