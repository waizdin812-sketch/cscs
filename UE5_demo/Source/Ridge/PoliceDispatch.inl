// The road bake labels every destination with the nearest reachable precinct.
// The clock, report and car route exist even outside the player's streaming radius.
void FLanwan::LoadPoliceRoads()
{
    if(PoliceRoads.Num())return;
    TArray<uint8> Bytes;
    const FString Path=FPaths::ProjectContentDir()/TEXT("RidgeData/Lanwan/PoliceRoads.bin");
    if(!FFileHelper::LoadFileToArray(Bytes,*Path)||Bytes.Num()<8)
    {
        UE_LOG(LogTemp,Error,TEXT("Missing PoliceRoads.bin"));Blocked=true;return;
    }
    FMemoryReader In(Bytes);
    int Magic=0,Count=0;In<<Magic<<Count;
    if(Magic!=13501||Count<20||Count>512){Blocked=true;return;}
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
    if(!In.AtEnd())Blocked=true;
}
void FLanwan::ClearUnits(ARidgePawn& P)
{
    for(auto& U:Units)
    {
        HideCar(P,U.Car);
        for(int J=0;J<U.Crew;++J)
        {
            auto& Officer=U.Officers[J];
            if(Officer.Figure)P.Island->StreetPose(Officer.Figure,FString(),Officer.Feet,0,nullptr,0,false);
            int Key=U.FirstKey+J;
            World.Injuries.Remove(Key);World.FatalAt.Remove(Key);World.Converted.Remove(Key);
            GuardFire.Remove(Key);Cover.Remove(Key);ReactionUntil.Remove(Key);
        }
    }
    Units.Reset();
}
void FLanwan::Dispatch()
{
    TMap<int,int> Groups;
    for(auto& Z:World.Wild)
    {
        if(!Z.HP)continue;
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
    for(const auto& Call:Groups)
    {
        for(int Car=0;Car<CarsFor(Call.Value);++Car)
        {
            if(Units.ContainsByPredicate([&](const FPoliceUnit& U){return U.Route==Call.Key&&U.Order==Car;}))continue;
            auto& U=Units.AddDefaulted_GetRef();
            U.Route=Call.Key;U.Order=Car;U.Crew=Call.Value-2*Car>=2?2:1;
            U.FirstKey=11000+2*(Units.Num()-1);
            U.Depart=World.OutbreakStart+24.*(2+1.4*(Units.Num()-1));
            U.Car.Index=U.FirstKey;U.Car.Police=true;
            UE_LOG(LogTemp,Display,TEXT("POLICE_REPORT station=%d route=%d threats=%d car=%d/%d crew=%d"),
                PoliceRoads[U.Route].Start,U.Route,Call.Value,Car+1,CarsFor(Call.Value),U.Crew);
        }
    }
}
void FLanwan::Reinforce(ARidgePawn& P,float Dt)
{
    if(Units.IsEmpty())return;
    static const FRidgeBallistics USP=FRidgeBallistics::For(TEXT("usp"),0);
    auto* Map=P.Island.Get();auto* Scene=P.GetWorld();
    const FVector Here=P.GetActorLocation(),Lift(0,0,90);
    FCollisionQueryParams Q(NAME_None,false,&P);
    for(const auto& It:PersonalSpace)if(It.Value.IsValid())Q.AddIgnoredComponent(It.Value.Get());
    const double Now=World.Time;
    for(auto& U:Units)
    {
        auto& A=U.Car;
        const auto& PathToSite=PoliceRoads[U.Route];
        auto Hide=[&]()
        {
            if(A.Vehicle.IsValid())HideCar(P,A);
            for(auto& O:U.Officers)if(O.Figure)Map->StreetPose(O.Figure,FString(),O.Feet,0,nullptr,0,false);
        };
        if(Now<U.Depart)continue;
        int Target=INDEX_NONE;
        double Best=DBL_MAX;
        for(int I=0;I<World.Wild.Num();++I)
        {
            const auto& Z=World.Wild[I];
            if(!Z.HP||Z.DispatchRoute!=U.Route)continue;
            const double Dist=FVector::DistSquared2D(Z.Position,PathToSite.Points.Last());
            if(Dist<Best){Best=Dist;Target=I;}
        }
        if(Target<0)
        {
            if(!U.Arrived||FVector::Dist2D(A.Feet,Here)>8500)Hide();
            else if(A.Beacon.IsValid())A.Beacon->SetVisibility(false);
            continue;
        }
        const double Stop=FMath::Max(0.,PathToSite.Arc.Last()-U.Order*740.);
        const double Elapsed=(Now-U.Depart)/24.-U.Delay;
        const double Speed=1450.;
        const double Along=FMath::Clamp(Elapsed*Speed,0.,Stop);
        int Lo=0,Hi=PathToSite.Points.Num()-1;
        while(Hi-Lo>1)
        {
            const int Mid=(Lo+Hi)/2;
            if(PathToSite.Arc[Mid]<Along)Lo=Mid;else Hi=Mid;
        }
        const FVector V=PathToSite.Points[Hi]-PathToSite.Points[Lo];
        FVector At=PathToSite.Points[Lo]+V*((Along-PathToSite.Arc[Lo])/FMath::Max(.1f,PathToSite.Arc[Hi]-PathToSite.Arc[Lo]));
        U.Arrived=Along>=Stop;
        auto& Z=World.Wild[Target];
        if(FVector::Dist2D(At,Here)>10000&&FVector::Dist2D(Z.Position,Here)>8400)
        {
            Hide();
            // Resolve distant engagements only after a full drive and search. Do not kill a visible target remotely.
            if(U.Arrived&&Elapsed>Stop/Speed+22&&Now>=U.NextShot)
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
        if(A.Vehicle.IsValid()&&!U.Arrived)
        {
            auto BlockedBy=[&](FVector Obstacle,double Range){
                const FVector Gap=Obstacle-At;
                return FMath::Abs(Gap.Z)<175&&Gap.SizeSquared2D()<Range*Range&&(Gap|V)>0&&
                    FMath::Abs(Gap.X*V.Y-Gap.Y*V.X)<145*V.Size2D();
            };
            if(BlockedBy(Here,395)||BlockedBy(World.CarPos,550)||
                LocalTraffic.ContainsByPredicate([&](int K){return Travellers[K].Vehicle.IsValid()&&BlockedBy(Travellers[K].Feet,520);})||
                Units.ContainsByPredicate([&](const auto& Other){return &Other!=&U&&Other.Car.Vehicle.IsValid()&&BlockedBy(Other.Car.Feet,535);}))
            {
                U.Delay+=Dt;At=A.Feet;
            }
        }
        FCollisionQueryParams GroundQ=Q;
        if(A.Hull.IsValid())GroundQ.AddIgnoredComponent(A.Hull.Get());
        FHitResult Floor;
        if(Scene->LineTraceSingleByChannel(Floor,At+FVector(0,0,140),At-FVector(0,0,230),ECC_Pawn,GroundQ))At.Z=Floor.ImpactPoint.Z+2;
        const FRotator Heading=V.Rotation();
        A.Facing=A.Vehicle.IsValid()?FMath::FixedTurn(A.Facing,Heading.Yaw,Dt*185.):Heading.Yaw;
        A.Feet=At;
        if(!A.Vehicle.IsValid())ShowCar(P,A,U.Crew==2&&DeliveryVan.IsValid());
        const FRotator Turn(Heading.Pitch,A.Facing,0);
        A.Vehicle->SetWorldLocationAndRotation(At,Turn);
        if(A.Beacon.IsValid())
        {
            A.Beacon->SetVisibility(true);
            A.Beacon->SetLightColor(int(Now*.17)%2?FLinearColor(.02,.14,1):FLinearColor(1,.04,.02));
        }
        if(!U.Arrived)
        {
            if(FVector::Dist2D(Here,At)<3500)
                Map->StreetPose(A.Driver,TEXT("Q17"),At+Turn.RotateVector(FVector(10,-35,1)),A.Facing,Moves.GetData(),
                    ClipStart[ResidentPose::Seated]+int(Now*1.25)%ClipCount[ResidentPose::Seated],true);
            continue;
        }
        if(A.Driver)Map->StreetPose(A.Driver,FString(),At,0,nullptr,0,false);
        for(int J=0;J<U.Crew;++J)
        {
            auto& O=U.Officers[J];
            const int Key=U.FirstKey+J;
            if(World.Injuries.FindRef(Key)>=100)
            {
                if(O.Figure&&Now-World.FatalAt.FindRef(Key)<BodyDuration(Key))
                    Map->StreetPose(O.Figure,TEXT("Q17"),O.Feet,O.Heading,Moves.GetData(),FallFrame(P,Key,17,O.Feet),true);
                else if(O.Figure)Map->StreetPose(O.Figure,FString(),At,0,nullptr,0,false);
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
                for(double X:{45.,-60.,185.,-185.,290.,-290.})
                {
                    FVector Exit=At+Turn.RotateVector(FVector(X,J?167:-167,0));
                    if(Walkable(Exit)){O.Feet=Exit;break;}
                }
                if(O.Feet.IsZero())continue;
            }
            FVector Aim=Z.Position+FVector(0,0,128);
            FVector Muzzle=O.Feet+FVector(0,0,146);
            const FRotator Facing=(Aim-Muzzle).Rotation();
            O.Heading=Facing.Yaw;
            FCollisionQueryParams SightQ=Q;
            if(Bodies[Target].Hit.IsValid())SightQ.AddIgnoredComponent(Bodies[Target].Hit.Get());
            const bool Clear=!Scene->LineTraceTestByChannel(Muzzle,Aim,ECC_Visibility,SightQ);
            const double D=FVector::Dist(Muzzle,Aim);
            bool Run=false;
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
            if(Clear&&D<=4100&&Z.HP&&Now>=Z.RiseAt&&Now>=O.Strike&&Now>=O.ReloadUntil)
            {
                if(!O.Ammo)O.Ammo=12;
                O.Strike=Now+24.*USP.Interval;
                if(--O.Ammo==0)O.ReloadUntil=Now+24.*USP.ReloadSeconds;
                CueAt(P,TEXT("Guard"),Muzzle,.72f);
                HitInfected(P,Target,Aim-Muzzle,USP,USP.Loss(D,1,1));
            }
            const int Clip=Run?ResidentPose::Run:ResidentPose::Idle;
            const int Frame=StrideFrame(P,Key,17,O.Feet,Clip,ClipStart[Clip]+int(Now*1.25+J*7)%ClipCount[Clip]);
            const float Pitch=Now<O.ReloadUntil?-26.f:Facing.Pitch+(O.Strike>Now+2?4.f:0.f);
            Map->StreetPose(O.Figure,TEXT("Q17"),HitPose(Key,O.Feet,O.Heading,Scene->GetTimeSeconds()),O.Heading,Moves.GetData(),Frame,true,Pitch);
        }
    }
}
