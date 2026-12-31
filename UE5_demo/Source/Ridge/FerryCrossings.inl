// An independent hull at each line. The ship, vehicle deck, wake and
// passenger eyes all use the same arc-length curve in world metres.
namespace Isles
{
    static double Gangway(int32 Line){return Line==0?3.61:Line==1?2.44:Line==2?2.82:3.15;}
    static FVector2D Berth(int32 Line,int32 Port)
    {
        const auto& Stop=Ports[Port];
        const double Forward=Line==0?54.41:Line==1&&Port==2?29.2:Line==1?35.64:Line==2?36.81:38.81;
        const double Starboard=Line==1&&Port==2?14.48:0.;
        return FVector2D(Stop.Deck)+FVector2D(Forward,Starboard).GetRotated(Stop.Yaw);
    }
    static FTransform Hull(int32 Line,int32 Start,double T,double WorldSeconds)
    {
        const auto& FerryRoute=Boats[Line];
        using FPair=FVector2D;
        TArray<FPair,TInlineAllocator<10>> Bend;
        Bend.Add(Berth(Line,FerryRoute.From));
        for(const auto& Control:FerryRoute.Channel)Bend.Add(Control);
        Bend.Add(Berth(Line,FerryRoute.To));
        if(Start==FerryRoute.To)Algo::Reverse(Bend);
        double Length=0.;
        for(int32 J=1;J<Bend.Num();++J)Length+=(Bend[J]-Bend[J-1]).Size();
        // Dwell at the berth and ease through the first and last 9%.
        const double U=FMath::Clamp(T,0.,1.),Ramp=.09;
        const double Arc=Length*(U<Ramp?U*U/(2.*Ramp):U>1.-Ramp?
            (1.-Ramp)-(1.-U)*(1.-U)/(2.*Ramp):U-Ramp*.5)/(1.-Ramp);
        auto OnLine=[&](double S)
        {
            S=FMath::Clamp(S,0.,Length);
            for(int32 J=1;J<Bend.Num();++J)
            {
                const double Span=(Bend[J]-Bend[J-1]).Size();
                if(S<=Span)return FMath::Lerp(Bend[J-1],Bend[J],S/FMath::Max(Span,.01));
                S-=Span;
            }
            return Bend.Last();
        };
        const double Span=FMath::Min(36.,FMath::Min(Length-Arc,Arc));
        const FPair Location=(OnLine(Arc-Span)+2.*OnLine(Arc-Span*.5)+4.*OnLine(Arc)+
            2.*OnLine(Arc+Span*.5)+OnLine(Arc+Span))*.10;
        const FPair Front=OnLine(Arc+32.)-OnLine(Arc-32.);
        const double Heading=FMath::RadiansToDegrees(FMath::Atan2(Front.Y,Front.X));
        const double Phase=WorldSeconds/24.+double(Line)*.91;
        const double Heave=FMath::Cos(Phase*1.044)*3.4;
        const double Roll=FMath::Sin(Phase*1.145)*.47;
        const double Bow=FMath::Sin(Phase*.787)*.243;
        return FTransform(FRotator(Bow,Heading,Roll),FVector(Location*100.,Heave));
    }
    static void NowAt(int32 Line,double Seconds,int32& Start,double& Fraction)
    {
        const auto& Entry=Boats[Line];
        double Now=FMath::Fmod(Seconds/60.,1440.);
        const double Final=Entry.Last+Entry.Every*.5;
        Start=Entry.From;Fraction=0.;
        if(Entry.Cars())
        {
            // After the public outward service closes the ship makes
            // empty positioning trips for the island's guaranteed return.
            // Its overnight berth must agree with the ticket desk.
            if(Now<Entry.First)Now+=1440.;
        }
        else if(Now<Entry.First||Now>Final+Entry.Minutes)return;
        const int32 ServiceNumber=FMath::FloorToInt32((Now-Entry.First)/(Entry.Every*.5));
        Start=ServiceNumber%2?Entry.To:Entry.From;
        Fraction=(Now-Entry.First-ServiceNumber*(Entry.Every*.5))/Entry.Minutes;
        if(Fraction>=1.){Fraction=0.;Start=Entry.Other(Start);}
    }
}

UPrimitiveComponent* ARidgeIsland::MovingPart(int32 ModelType,bool Physical)
{
    const auto* Bank=MovingTypes.Find(ModelType);
    if(!Bank)return nullptr;
    FTile Copy=*Bank;
    Load(Copy,Physical);
    if(Copy.Parts.Num()!=1||!Copy.Parts[0].IsValid())return nullptr;
    auto* Prop=Copy.Parts[0].Get();
    Prop->SetCollisionObjectType(ECC_WorldDynamic);
    Prop->ComponentTags.Remove(TEXT("Interior"));
    return Prop;
}

void ARidgeIsland::MerchantFleet(double When)
{
    if(MovingTypes.IsEmpty()||!Walker.IsValid())return;
    const FVector Camera=Walker->GetActorLocation();
    for(int32 Index=0;Index<int32(UE_ARRAY_COUNT(Isles::Boats));++Index)
    {
        double Fraction=0.;int32 Port=INDEX_NONE;
        if(Index==Passage)
        {
            Port=Boarding;
            Fraction=(When-LeavesAt)/FMath::Max(1.,MoorAt-LeavesAt);
        }
        else Isles::NowAt(Index,When,Port,Fraction);
        const FTransform Frame=Isles::Hull(Index,Port,Fraction,When);
        const bool InSight=Passage==Index||(!BelowStreet()&&
            FVector::DistSquared2D(Camera,Frame.GetLocation())<FMath::Square(153000.));
        auto& Unit=Vessels[Index];
        if(InSight&&!Unit.IsValid())Unit=MovingPart(1+Index);
        if(!Unit.IsValid())continue;
        if(Unit->IsVisible()!=InSight)Unit->SetVisibility(InSight);
        if(InSight)Unit->SetWorldTransform(Frame);
        if(Passage==Index)
        {
            Cabin=Frame;
            if(WithCar&&Walker->Lan.CarModel.IsValid())
            {
                auto* Car=Walker->Lan.CarModel.Get();
                Car->SetVisibility(true,true);
                Car->SetWorldTransform(FTransform(FVector(412.,225.,361.))*Cabin);
            }
        }
    }
}

bool ARidgeIsland::BoatView(FMinimalViewInfo& Out) const
{
    if(!OnBoat()||!Walker.IsValid())return false;
    const double Level=Isles::Gangway(Passage)*100.;
    if(ShipView==1)
    {
        const FVector Focus=Cabin.TransformPosition(FVector(260.,0.,Level+235.));
        Out.Location=Cabin.TransformPosition(FVector(-2670.,1920.,Level+1310.));
        Out.Rotation=(Focus-Out.Location).Rotation();Out.FOV=73.f;
    }
    else
    {
        const FVector Foot=Passage==0?FVector(910.,609.,Level):FVector(418.,-236.,Level);
        Out.Location=Cabin.TransformPosition(Foot+FVector(0.,0.,155.));
        const auto Look=Walker->GetControlRotation();
        Out.Rotation=FRotator(FMath::Clamp(FRotator::NormalizeAxis(Look.Pitch),-77.,68.),Look.Yaw,Cabin.Rotator().Roll);
        Out.FOV=88.f;
    }
    return true;
}

FVector ARidgeIsland::TerminalPosition(int32 Port,bool Driving) const
{
    const auto& Stop=Isles::Ports[Port];
    // Stay clear of rail posts, hut supports and both ramp lanes.
    const FVector Local=Driving?FVector(1290.,-212.,10.):
        Port==0?FVector(1290.,184.,13.):FVector(853.,Stop.Vehicle?-606.:-107.,Port==3?21.:8.);
    return Stop.Deck*100.+FRotator(0.,Stop.Yaw,0.).RotateVector(Local)
        +FVector(0.,0.,Walker.IsValid()?Walker->GetSimpleCollisionHalfHeight():90.);
}
void ARidgeIsland::Disembark(int32 Which)
{
    if(!OnBoat()||!Walker.IsValid())return;
    auto& Rider=*Walker.Get();
    auto& Game=Rider.Lan;
    const double Yaw=Isles::Ports[Which].Yaw+180.;
    const FVector Exit=TerminalPosition(Which,WithCar);
    if(WithCar)
    {
        Game.World.CarPos=Exit-FVector(0.,0.,Rider.GetSimpleCollisionHalfHeight()+8.);
        Game.World.Yaw=float(Yaw);
        Game.CarSpeed=0.f;Game.WheelAngle=0.f;
        if(Game.CarModel.IsValid())Game.CarModel->SetWorldLocationAndRotation(Game.World.CarPos,FRotator(0.,Yaw,0.));
    }
    Passage=INDEX_NONE;Boarding=INDEX_NONE;ShipView=0;LeavesAt=0.;MoorAt=0.;
    Passenger={};
    Rider.GetCharacterMovement()->StopMovementImmediately();
    Rider.SetActorLocationAndRotation(Exit,FRotator(0.,Yaw,0.),false,nullptr,ETeleportType::TeleportPhysics);
    if(auto* PC=Rider.GetController())PC->SetControlRotation(FRotator(-4.,Yaw,0.));
    if(auto* View=Rider.FindComponentByClass<UCameraComponent>())
    {
        View->bUsePawnControlRotation=!WithCar;
        if(!WithCar)View->SetRelativeLocation(FVector(0.,0.,73.));
    }
    Stream(true);
    Rider.GetCharacterMovement()->SetMovementMode(WithCar?MOVE_None:MOVE_Walking);
    LandingSpeed=0.f;PreviousStep=Exit;WithCar=false;
    Game.RetryAt=0.;Game.EmbarkLine=INDEX_NONE;Game.Path.Reset();++Game.Generation;
    MerchantFleet(Game.World.Time);
    Game.Store(Rider,true);
    UE_LOG(LogTemp,Display,TEXT("ISLES passenger landed port=%d vehicle=%d"),Which,int32(Game.InCar()));
}

bool ARidgeIsland::Sail(bool Use,bool Skip)
{
    if(!Walker.IsValid()||OnWheel()||OnFlight()||OnTrain()||BelowStreet()||MovingTypes.IsEmpty())return false;
    auto& Rider=*Walker.Get();
    auto& Game=Rider.Lan;
    auto& State=Game.World;
    APlayerController* Controller=Cast<APlayerController>(Rider.GetController());
    const bool Change=Controller&&!Game.Panel&&Controller->WasInputKeyJustPressed(EKeys::F8);
    auto Advance=[&](double Until)
    {
        if(Until<=State.Time)return;
        State.Advance(Until-State.Time);
        if(Rider.Atmosphere.Auto)Rider.Atmosphere.Regional(Rider.GetActorLocation()*.01,State.Time,State.Seed,0.f);
    };
    if(!OnBoat())
    {
        MerchantFleet(State.Time);
        if(Game.RideNow>=0||Game.Motion.Busy()||Game.Inspect||Rider.Health<=0)return false;
        const bool Vehicle=Game.InCar();
        const FVector Here=Vehicle?State.CarPos:Rider.GetActorLocation();
        const int32 At=Isles::Pier(Here,40.);
        if(At<0){PreferredFerry=INDEX_NONE;return false;}
        const auto& Stop=Isles::Ports[At];
        const FVector Local=FRotator(0.,Stop.Yaw,0.).UnrotateVector(Here*.01-Stop.Deck);
        if(Local.X< -3.||Local.X>(Stop.Vehicle?37.:24.)||FMath::Abs(Local.Y)>(Stop.Vehicle?9.57:5.12))return false;
        if(Vehicle&&!Stop.Vehicle)
        {
            Passenger.Banner=FString(Stop.Title)+TEXT("    /    仅限步行旅客");
            Passenger.Hint=TEXT("带车过海请前往西南港车渡或椰渡码头");
            return false;
        }
        int32 LineId=INDEX_NONE;
        for(int32 J=0;J<int32(UE_ARRAY_COUNT(Isles::Boats));++J)
        {
            const auto& Entry=Isles::Boats[J];
            if(Entry.From==At||Entry.To==At){LineId=J;break;}
        }
        if(At==2&&!Vehicle)
        {
            if(Change)PreferredFerry=1-(PreferredFerry>=0?PreferredFerry:Game.EmbarkLine==1?1:0);
            LineId=PreferredFerry>=0?PreferredFerry:Game.EmbarkLine==1?1:0;
        }
        if(LineId<0)return false;
        const auto& Line=Isles::Boats[LineId];
        const bool Shuttle=Line.Cars()&&At==Line.To;
        const auto Target=Line.Other(At);
        const int32 Minute=FMath::CeilToInt32(State.Time/60.);
        const int32 DepartureMin=Minute+Line.Wait(At,Minute,Shuttle);
        const int32 HourMinute=DepartureMin%1440;
        const double CastOff=double(DepartureMin)*60.;
        const bool Reserve=Shuttle&&(HourMinute<Line.First+Line.Every/2||HourMinute>Line.Last+Line.Every/2);
        const bool Parked=!Vehicle||(FMath::Abs(Local.Y)<4.22&&FMath::Abs(Game.CarSpeed)<74.f);
        const int32 Bays=Line.VehicleSpaces(DepartureMin,State.Seed);
        const bool Place=!Vehicle||Bays>0;
        const FString To=Isles::Ports[Target].Title;
        Passenger.Banner=FString::Printf(TEXT("%s  %s  /  %02d:%02d  %s  %d 分钟"),
            Line.Name,Reserve?TEXT("返程加班船"):TEXT(""),HourMinute/60,HourMinute%60,*To,Line.Minutes);
        const FString Suffix=At==2&&!Vehicle?TEXT("   /   F8 换线"):Line.Cars()?
            FString::Printf(TEXT("   /   余 %d 车位"),Bays):FString();
        if(!Parked)
        {
            Passenger.Hint=TEXT("驶入双黄线内，在停车线前停稳");
            return false;
        }
        if(!Place){Passenger.Hint=TEXT("车辆已满，请等候下一班");return false;}
        if(Skip)Advance(CastOff-100.);
        const double Wait=CastOff-State.Time;
        const bool Open=Wait<=155.;
        if(!Open)
        {
            Passenger.Hint=FString::Printf(TEXT("%d 分钟后开船   /   F7 快进候船%s"),
                FMath::CeilToInt32(Wait/60.),*Suffix);
            if(Use)Game.Say(TEXT("按 F7 可直接等到登船时间"));
            return !Vehicle;
        }
        if(Skip)MerchantFleet(State.Time);
        Passenger.Hint=FString::Printf(TEXT("F  %s     /     %d 秒后开船%s"),
            Vehicle?TEXT("带车上船"):TEXT("上船"),FMath::Max(1,FMath::CeilToInt32(Wait/24.)),*Suffix);
        if(!Use)return true;
        Passage=LineId;Boarding=At;WithCar=Vehicle;ShipView=0;
        LeavesAt=CastOff;MoorAt=LeavesAt+Line.Minutes*60.;
        Game.CarSpeed=0.f;
        Rider.StopJumping();Rider.ConsumeMovementInputVector();Rider.SetBase(nullptr);
        Rider.GetCharacterMovement()->StopMovementImmediately();
        Rider.GetCharacterMovement()->DisableMovement();
        if(Vehicle)
        {
            State.CarPos=TerminalPosition(At,true)-FVector(0.,0.,Rider.GetSimpleCollisionHalfHeight()+8.);
            State.Yaw=float(Stop.Yaw);
        }
        if(Controller)Controller->SetControlRotation(FRotator(-6.,Stop.Yaw,0.));
        UE_LOG(LogTemp,Display,TEXT("ISLES sail line=%d port=%d space=%d vehicle=%d leave=%.1f finish=%.1f"),
            Passage,Boarding,Bays,int32(Vehicle),LeavesAt,MoorAt);
    }
    else
    {
        if(Skip)Advance(MoorAt);
        if(Change)ShipView=1-ShipView;
    }
    const auto& Line=Isles::Boats[Passage];
    const int32 Destination=Line.Other(Boarding);
    if(State.Time>=MoorAt||State.Time<LeavesAt-170.||Rider.Health<=0)
    {
        Disembark(State.Time>=MoorAt?Destination:Boarding);
        return true;
    }
    MerchantFleet(State.Time);
    auto* Movement=Rider.GetCharacterMovement();
    if(Movement->MovementMode!=MOVE_None)Movement->DisableMovement();
    const FVector Foot=Passage==0?FVector(910.,609.,361.):FVector(418.,-236.,Isles::Gangway(Passage)*100.);
    const FVector Seat=Cabin.TransformPosition(Foot+FVector(0.,0.,Rider.GetSimpleCollisionHalfHeight()+2.));
    Rider.SetActorLocation(Seat,false,nullptr,ETeleportType::TeleportPhysics);
    Passenger.Banner=FString::Printf(TEXT("%s    /    开往 %s    /    %s"),Line.Name,Isles::Ports[Destination].Title,
        WithCar?TEXT("车辆已固定"):TEXT("观景甲板"));
    Passenger.Hint=FString::Printf(TEXT("F8 切换视角    /    F7 快进靠岸    /    剩余 %d 秒"),
        FMath::Max(1,FMath::CeilToInt32((MoorAt-State.Time)/24.)));
    return true;
}
