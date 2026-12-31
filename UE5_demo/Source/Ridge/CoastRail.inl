// Called only for a matching geography file. Reject cross-version tracks or
// broken seam data before publishing any of the associated collision pages.
bool ARidgeIsland::ReadRail(const FString& Root,uint32 Check,CoastRail::FLine& RouteData)
{
    TArray<uint8> File;
    const bool Busway=RouteData.Busway;
    if(!FFileHelper::LoadFileToArray(File,*(Root/(Busway?TEXT("Weathered/Buses.rdg"):TEXT("Weathered/Metro.rdg"))))||File.Num()<32)return false;
    IslandSurfaces::FScan Scan{File};
    const int32 Format=Scan.Next();
    if((Format!=16003&&(Format!=16004||Busway))||uint32(Scan.Next())!=Check||
       uint32(Scan.Next())!=FCrc::MemCrc32(File.GetData()+12,File.Num()-12))return false;
    const int32 N=Scan.Next(),Points=Scan.Next();
    if(N<3||N>128||Points<N||Points>100000||32+68*N+12*Points>File.Num())return false;
    auto Scalar=[&]()
    {
        const int32 Bits=Scan.Next();
        float Value;
        FMemory::Memcpy(&Value,&Bits,4);
        return double(Value);
    };
    RouteData.Level=Scalar();
    RouteData.Offset=Scalar();
    RouteData.Coupling=Scalar();
    if(Busway)
    {
        if(N!=8||!(RouteData.Level>19.&&RouteData.Level<23.)||RouteData.Offset!=0.||RouteData.Coupling!=0.)return false;
    }
    else if(!(RouteData.Level<-46.&&RouteData.Level>-110.&&RouteData.Offset>=4.9&&RouteData.Offset<=5.6&&
        RouteData.Coupling>14.5&&RouteData.Coupling<15.5))return false;
    TArray<int32> Starts;
    for(int32 I=0;I<N;++I)
    {
        const int32 StartIndex=Scan.Next();
        if(StartIndex<0||StartIndex>=Points-1||(I?StartIndex<=Starts.Last():StartIndex!=0))return false;
        Starts.Add(StartIndex);
        auto& Stop=RouteData.Stops.AddDefaulted_GetRef();
        const double X=Scalar(),Y=Scalar(),Z=Scalar(),Angle=Scalar();
        if(!(X>-1024&&Y>-1024&&X<3072&&Y<3072&&Z>0&&Z<240&&FMath::Abs(Angle)<=3.15))return false;
        Stop.Lift.At=FVector(X,Y,Z);
        Stop.Lift.Along=FVector(FMath::Cos(Angle),FMath::Sin(Angle),0.);
        const auto* Text=reinterpret_cast<const ANSICHAR*>(File.GetData()+Scan.At);
        if(!Text[0]||Text[47]||!Scan.Take(48))return false;
        Stop.Title=UTF8_TO_TCHAR(Text);
    }
    for(int32 J=0;J<Points;++J)
    {
        const double X=Scalar(),Y=Scalar(),D=Scalar();
        if(!(X>-1024&&Y>-1024&&X<3072&&Y<3072&&D>=0&&D<100000))return false;
        if(J)
        {
            const auto& Previous=RouteData.Rail.Last();
            const double Span=FVector2D(X-Previous.X,Y-Previous.Y).Size();
            if(Span<.1||Span>12.||FMath::Abs(Span-(D-Previous.Z))>.025)return false;
        }
        else if(D!=0.)return false;
        RouteData.Rail.Emplace(X,Y,D);
    }
    if(Format==16004)
    {
        const int32 Halls=Scan.Next();
        if(Halls<1||Halls>N||Scan.At+Halls*68!=File.Num())return false;
        for(int32 K=0;K<Halls;++K)
        {
            const int32 Number=Scan.Next();
            if(!RouteData.Stops.IsValidIndex(Number))return false;
            auto& Hub=RouteData.Stops[Number];
            const double X=Scalar(),Y=Scalar(),Z=Scalar(),Angle=Scalar();
            if(Hub.Interchange()||!(X>-1024&&Y>-1024&&X<3072&&Y<3072&&Z>0&&Z<240&&FMath::Abs(Angle)<=3.15))return false;
            Hub.SecondLift.At=FVector(X,Y,Z);
            Hub.SecondLift.Along=FVector(FMath::Cos(Angle),FMath::Sin(Angle),0.);
            const double Walk=FVector::Dist2D(Hub.SecondLift.At,Hub.Lift.At);
            if(Walk<12.||Walk>140.)return false;
            const auto* Caption=reinterpret_cast<const ANSICHAR*>(File.GetData()+Scan.At);
            if(!Caption[0]||Caption[47]||!Scan.Take(48))return false;
            Hub.SecondExit=UTF8_TO_TCHAR(Caption);
        }
        UE_LOG(LogTemp,Display,TEXT("M1 interchange halls=%d"),Halls);
    }
    if(Scan.At!=File.Num()||FVector::DistSquared2D(RouteData.Rail[0],RouteData.Rail.Last())>.0001)return false;
    RouteData.Length=RouteData.Rail.Last().Z;
    for(int32 I=0;I<N;++I)
    {
        auto& Stop=RouteData.Stops[I];
        Stop.Distance=RouteData.Rail[Starts[I]].Z;
        const double To=I+1<N?RouteData.Rail[Starts[I+1]].Z:RouteData.Length;
        if(To-Stop.Distance<(Busway?65.:115.))return false;
        Stop.Platform=RouteData.Track(Stop.Distance,0.);
        if(Busway)
        {
            if(FVector::DistSquared2D(Stop.Lift.At*100.,Stop.Platform.World(4.727,5.284))>1.||
                (Stop.Platform.Along|Stop.Lift.Along)<.9999||!FMath::IsWithin(Stop.Platform.At.Z-Stop.Lift.At.Z,11.,16.))return false;
        }
        else if(FVector::DistSquared2D(Stop.Lift.At,Stop.Platform.At)>.001)return false;
    }
    RouteData.Prepare();
    UE_LOG(LogTemp,Display,TEXT("%s stations=%d rail=%.2fm cycle=%.2fs interval=%.2fs services=%d per direction"),
        Busway?TEXT("B1"):TEXT("M1"),N,RouteData.Length,RouteData.Period,RouteData.Spacing,RouteData.Count);
    return true;
}

void ARidgeIsland::ShowTrain(int32 Side,const CoastRail::FService* Service)
{
    auto& Group=Trains[Side];
    if(!Service)
    {
        if(Group.Visible)
            for(auto& Weak:Group.Panels)if(auto* Part=Weak.Get())Part->SetVisibility(false);
        Group.Visible=false;
        return;
    }
    // Cab and middle shells each carry four groups of sliding leaves.
    if(!Group.Panels.Num())
    {
        for(int32 CarNo=-1;CarNo<=1;++CarNo)
        for(int32 J=0;J<5;++J)
        {
            const auto& Template=RollingStock.FindChecked(J?J+1:(CarNo?1:0));
            FTile Module;
            Module.Kind=Template.Kind;
            Module.Offset=Template.Offset;
            Module.Count=Template.Count;
            Load(Module,false);
            Group.Panels.Add(Module.Parts.Num()?Module.Parts[0]:TWeakObjectPtr<UPrimitiveComponent>());
        }
    }
    int32 Index=0;
    for(int32 CarNo=-1;CarNo<=1;++CarNo)
    {
        const auto Body=Metro.Car(Service->Metres+CarNo*Metro.Coupling,Side);
        const bool ReverseCab=CarNo<0;
        const FRotator Facing(0,Body.Yaw()+(ReverseCab?180.:0.),0);
        const int32 PlatformDoor=1+(Side^int32(ReverseCab))*2;
        for(int32 J=0;J<5;++J)
        {
            auto* Part=Group.Panels[Index++].Get();
            if(!Part)continue;
            double Slide=0.;
            if(J==PlatformDoor||J==PlatformDoor+1)
                Slide=(J==PlatformDoor?-1.:1.)*Service->Doors*.825*(ReverseCab?-1.:1.);
            Part->SetWorldLocationAndRotation(Body.World(Slide,0),Facing,false,nullptr,ETeleportType::TeleportPhysics);
            if(!Group.Visible)Part->SetVisibility(true);
        }
    }
    Group.Visible=true;
}

void ARidgeIsland::RailLights()
{
    if(TaskPendant)TaskPendant->SetIntensity(0.f);
    const auto& Stop=Metro.Stops[Passenger.Station];
    CoastRail::FFrame Seat;
    if(OnTrain())
    {
        const auto Ride=Metro.Sample(Passenger.Side,Passenger.Train,Walker->Lan.World.Time/24.);
        Seat=Metro.Car(Ride.Metres,Passenger.Side);
    }
    for(int32 J=0;J<LocalLights.Num();++J)
    {
        auto* Emitter=LocalLights[J].Get();
        if(J<14)
        {
            const FVector LampPos=Stop.Platform.World((J/2-3)*8.75,J%2?2.42:-2.42,3.024);
            if(FVector::DistSquared(LampPos,Walker->GetActorLocation())>4550.*4550.)
            {
                Emitter->SetIntensity(0);
                continue;
            }
            Emitter->SetWorldLocation(LampPos);
            Emitter->SetLightColor(FLinearColor(.821f,.91f,1.f));
            Emitter->SetAttenuationRadius(950.f);
            Emitter->SetIntensity(2410.f);
        }
        else if(OnTrain()&&J<17)
        {
            Emitter->SetWorldLocation(Seat.World((J-15)*4.34,0,1.961));
            Emitter->SetLightColor(FLinearColor(1.f,.932f,.832f));
            Emitter->SetAttenuationRadius(470.f);
            Emitter->SetIntensity(673.f);
        }
        else Emitter->SetIntensity(0);
    }
}


FVector ARidgeIsland::SafeEntrance()const
{
    if(OnBus())return BusLine.Stops[Passenger.Station].Lift.World(0.,-.31,.94);
    const auto& Stop=Metro.Stops[Passenger.Station];
    const auto& Lift=Passenger.FromHall&&Stop.Interchange()?Stop.SecondLift:Stop.Lift;
    return Lift.World(0.,-3.22,.94);
}

void ARidgeIsland::Concourse(int32 Stop,bool Entering,bool ViaHall)
{
    const auto& Place=Metro.Stops[Stop];
    const bool Hall=ViaHall&&Place.Interchange();
    const auto& Lift=Hall?Place.SecondLift:Place.Lift;
    const bool FarEnd=Place.Interchange()&&!Hall;
    auto& Rider=*Walker.Get();
    auto* Movement=Rider.GetCharacterMovement();
    Rider.SetBase(nullptr);
    Rider.StopJumping();
    Movement->StopMovementImmediately();
    Rider.ConsumeMovementInputVector();
    const double HeadRoom=Rider.GetSimpleCollisionHalfHeight()*.01+.043;
    if(Entering)
    {
        Passenger.Station=Stop;
        Passenger.FromHall=Hall;
        Rider.SetActorLocation(Place.Platform.World(FarEnd?23.24:-23.24,1.34,HeadRoom),false,nullptr,ETeleportType::TeleportPhysics);
    }
    else
    {
        Rider.SetActorLocation(Lift.World(0.,-3.22,HeadRoom),false,nullptr,ETeleportType::TeleportPhysics);
        ShowTrain(0,nullptr);
        ShowTrain(1,nullptr);
        Passenger={};
        for(int32 J=0;J<3;++J)RailPeople(J,nullptr,0);
        RailSound(0.,0.);
    }
    const double Azimuth=Entering?Place.Platform.Yaw()+(FarEnd?180.:0.):Lift.Yaw()-90.;
    Rider.GetController()->SetControlRotation(FRotator(-4.,Azimuth,0.));
    Stream(true);
    Movement->SetMovementMode(MOVE_Walking);
    LandingSpeed=0.f;
    PreviousStep=Rider.GetActorLocation();
    Climate(0);
    Surroundings();
    UE_LOG(LogTemp,Display,TEXT("M1 %s %d %s"),Entering?TEXT("enter"):TEXT("exit"),Stop+1,*Place.Title);
}

void ARidgeIsland::Platform(int32 SideIndex)
{
    auto& Rider=*Walker.Get();
    Passenger.Train=INDEX_NONE;
    Passenger.Alight=false;
    const auto& Deck=Metro.Stops[Passenger.Station].Platform;
    const double HeadRoom=Rider.GetSimpleCollisionHalfHeight()*.01+.044;
    const double Sign=SideIndex?-1.:1.;
    Rider.SetActorLocation(Deck.World(3.66*Sign,1.8*Sign,HeadRoom),false,nullptr,ETeleportType::TeleportPhysics);
    Rider.GetCharacterMovement()->SetMovementMode(MOVE_Walking);
    Rider.GetController()->SetControlRotation(FRotator(-3.,Deck.Yaw()-Sign*90.,0));
    Stream(true);
    UE_LOG(LogTemp,Display,TEXT("M1 alight %d %s"),Passenger.Station+1,*Metro.Stops[Passenger.Station].Title);
}

bool ARidgeIsland::AdvanceMetro(bool Use,bool Skip)
{
    using namespace CoastRail;
    if(!Metro.Operational()||!Walker.IsValid())return false;
    auto& Rider=*Walker.Get();
    auto& Game=Rider.Lan;
    Passenger.Banner.Reset();
    Passenger.Hint.Reset();
    const FVector Where=Rider.GetActorLocation();
    if(Shores.Active()&&Sail(Use,Skip))return true;
    if(Flight.Operational()&&AdvanceFlight(Use,Skip))return true;
    if(HasWheel&&WheelInput(Use,Skip))return true;
    if(BusLine.Operational()&&BusInput(Use,Skip))return true;
    if(!BelowStreet())
    {
        if(Game.InCar()||Game.Motion.Busy()||Game.Inspect)return false;
        for(int32 J=0;J<Metro.Stops.Num();++J)
        {
            const auto& Stop=Metro.Stops[J];
            const bool Hall=Stop.Interchange()&&FVector::DistSquared2D(Where,Stop.SecondLift.At*100.)<
                FVector::DistSquared2D(Where,Stop.Lift.At*100.);
            const auto& Access=Hall?Stop.SecondLift:Stop.Lift;
            if(FMath::Abs(Where.Z-Access.At.Z*100.-83.)>120.)continue;
            const auto Local=Access.Relative(Where);
            if(FMath::Abs(Local.X)>4.45||Local.Y>1.||Local.Y<-10.5)continue;
            const bool AtLift=FMath::Abs(Local.X)<1.58&&Local.Y> -1.09;
            Passenger.Banner=TEXT("M1   环岛线     /     ")+Stop.Title;
            if(Stop.Interchange())Passenger.Banner+=Hall?TEXT("   B 口   ")+Stop.SecondExit:TEXT("   A 口");
            Passenger.Hint=AtLift?TEXT("F    乘电梯进入站台"):TEXT("穿过闸机，走到电梯前");
            if(Use&&AtLift)
            {
                Concourse(J,true,Hall);
                return true;
            }
            return false;
        }
        return false;
    }
    bool Boarded=false;
    double Now=Game.World.Time/24.;
    auto WaitUntil=[&](double Span)
    {
        Game.World.Advance(Span*24.);
        Rider.Atmosphere.Simulate(float(Span),float(Metro.Level),true);
        Now=Game.World.Time/24.;
    };
    const auto Direction=[](int32 Index){return Index?TEXT("外环"):TEXT("内环");};
    if(!OnTrain())
    {
        const auto& Stop=Metro.Stops[Passenger.Station];
        const auto Local=Stop.Platform.Relative(Where);
        if(FMath::Abs(Local.X)>28.53||FMath::Abs(Where.Z*.01-Metro.Level-1.)>2.4)
        {
            Platform(Passenger.Side);
            return true;
        }
        // Platform edges have gaps only for the paired train leaves.
        if(FMath::Abs(Local.Y)>3.112)
            Rider.SetActorLocation(Stop.Platform.World(Local.X,FMath::Clamp(Local.Y,-3.1,3.1),
                Where.Z*.01-Metro.Level),false,nullptr,ETeleportType::TeleportPhysics);
        const int32 Side=Local.Y<0.?1:0;
        Passenger.Side=Side;
        const int32 N=Metro.Stops.Num();
        const int32 Next=(Passenger.Station+(Side?-1:1)+N)%N;
        Passenger.Banner=FString::Printf(TEXT("M1   %s     /     %s    下一站   %s"),
            *Stop.Title,Direction(Side),*Metro.Stops[Next].Title);
        if(FMath::Abs(Local.X)>23.79&&FMath::Abs(Local.Y)<1.87)
        {
            Passenger.Hint=TEXT("F    乘电梯回到地面");
            if(Stop.Interchange())Passenger.Hint+=Local.X<0.?TEXT("   /   B 口   ")+Stop.SecondExit:TEXT("   /   A 口   ")+Stop.Title;
            if(Use){Concourse(Passenger.Station,false,Local.X<0.);return true;}
        }
        else if(FMath::Abs(Local.Y)<1.16||FMath::Abs(Local.X)>21.65)
        {
            Passenger.Hint=TEXT("走向候车线选择内环或外环    /    两端电梯出站");
        }
        else
        {
            double Remaining=0.;
            const int32 Choice=Metro.Closest(Passenger.Station,Side,Now,Remaining);
            auto Trip=Metro.Sample(Side,Choice,Now);
            if(Skip&&Remaining> -DoorTime)
            {
                WaitUntil(Remaining+1.85);
                Trip=Metro.Sample(Side,Choice,Now);
                Remaining=0.;
            }
            if(Trip.Station==Passenger.Station&&Trip.Open())
            {
                Passenger.Hint=FString::Printf(TEXT("F    上车      /      %d 秒后关门"),FMath::Max(1,FMath::CeilToInt32(Dwell-Trip.Seconds-DoorTime)));
                if(Use)
                {
                    Boarded=true;
                    Passenger.FromHall=false;
                    Passenger.Side=Side;
                    Passenger.Train=Choice;
                    Passenger.Heading=Stop.Platform.Yaw();
                    Rider.StopJumping();
                    Rider.SetBase(nullptr);
                    Rider.GetCharacterMovement()->StopMovementImmediately();
                    Rider.GetCharacterMovement()->DisableMovement();
                    Rider.ConsumeMovementInputVector();
                    Rider.GetController()->SetControlRotation(FRotator(-4.,Passenger.Heading+(Side?177.:3.),0.));
                    UE_LOG(LogTemp,Display,TEXT("M1 board stop=%d side=%d service=%d"),Passenger.Station+1,Side,Choice);
                }
            }
            else Passenger.Hint=Remaining>0.?FString::Printf(TEXT("列车还有 %d 秒到站    /    F7   快进等待"),
                FMath::CeilToInt32(Remaining)):TEXT("列车进站，请等车门打开");
        }
    }
    double LocationOnLine=Metro.Stops[Passenger.Station].Distance;
    if(OnTrain())
    {
        const int32 Side=Passenger.Side;
        auto Trip=Metro.Sample(Side,Passenger.Train,Now);
        if(Skip)
        {
            WaitUntil(Trip.TimeLeft+1.82);
            Trip=Metro.Sample(Side,Passenger.Train,Now);
        }
        Passenger.Station=Trip.Station;
        LocationOnLine=Trip.Metres;
        const auto& Stop=Metro.Stops[Trip.Station];
        const auto& NextStop=Metro.Stops[Trip.Next];
        Passenger.Banner=FString::Printf(TEXT("M1   %s    /    %s    %s   ·   %d 秒"),
            Direction(Side),Trip.Halt()?TEXT("本站"):TEXT("下一站"),
            Trip.Halt()?*Stop.Title:*NextStop.Title,FMath::CeilToInt32(Trip.Halt()?Dwell-Trip.Seconds:Trip.TimeLeft));
        // The same E press that boards a train must never also alight.
        if(Trip.Open()&&((Use&&!Boarded)||Passenger.Alight))
        {
            Platform(Side);
            return true;
        }
        if(Use&&!Boarded)Passenger.Alight=!Passenger.Alight;
        Passenger.Hint=Trip.Open()?TEXT("F    下车    /    F7    快进到下一站"):
            Passenger.Alight?TEXT("下一站自动下车    /    F   取消    /    F7   快进"):
            TEXT("F   下一站下车    /    F7   快进到下一站    /    留在车上可环岛");
        const auto Body=Metro.Car(LocationOnLine,Side);
        const double HeadRoom=Rider.GetSimpleCollisionHalfHeight()*.01+.026;
        Rider.SetActorLocation(Body.World(Side?1.5:-1.5,0.,HeadRoom),false,nullptr,ETeleportType::TeleportPhysics);
        auto* Driver=Rider.GetController();
        auto View=Driver->GetControlRotation();
        View.Yaw+=FMath::FindDeltaAngleDegrees(Passenger.Heading,Body.Yaw());
        Driver->SetControlRotation(View);
        Passenger.Heading=Body.Yaw();
    }
    double Rolling=0.,Valves=0.;
    int32 NearestPlatform=Passenger.Station;
    if(OnTrain())
    {
        const auto Trip=Metro.Sample(Passenger.Side,Passenger.Train,Now);
        if(Trip.TimeLeft<Trip.Seconds-Dwell)NearestPlatform=Trip.Next;
    }
    const auto& PlatformPose=Metro.Stops[NearestPlatform].Platform;
    RailPeople(2,FVector::DistSquared2D(Where,PlatformPose.World(0.,0.))<FMath::Square(5350.)?&PlatformPose:nullptr,NearestPlatform);
    for(int32 Side=0;Side<2;++Side)
    {
        FService Nearest;
        int32 Working=INDEX_NONE;
        double Best=146.;
        for(int32 J=0;J<Metro.Count;++J)
        {
            const auto Trip=Metro.Sample(Side,J,Now);
            const double Delta=FMath::Abs(LocationOnLine-Trip.Metres);
            const double AlongLine=FMath::Min(Delta,Metro.Length-Delta);
            if(AlongLine<Best){Best=AlongLine;Nearest=Trip;Working=J;}
        }
        ShowTrain(Side,Nearest.Station==INDEX_NONE?nullptr:&Nearest);
        if(Working!=INDEX_NONE)
        {
            const double Proximity=1.-FMath::SmoothStep(17.,112.,Best);
            const double Weight=Proximity*(OnTrain()&&Passenger.Side!=Side?.32:1.);
            Rolling=FMath::Max(Rolling,Weight*Nearest.Speed);
            Valves=FMath::Max(Valves,Weight*4.*Nearest.Doors*(1.-Nearest.Doors));
            const auto Coach=Metro.Car(Nearest.Metres,Side);
            RailPeople(Side,Best<41.?&Coach:nullptr,Working);
        }
        else RailPeople(Side,nullptr,0);
    }
    RailSound(Rolling,Valves);
    return true;
}

