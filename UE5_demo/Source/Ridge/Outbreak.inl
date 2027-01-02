namespace
{
struct FIslandStrain {const TCHAR* Name;int Health;double Speed,Gravity,Knock;};
constexpr FIslandStrain Strains[]={
    {TEXT("恶魔之子"),2500,280,1,2.5},{TEXT("暗影芭比"),800,295,.7,6},
    {TEXT("极速噬魂"),2000,280,.925,2.5},{TEXT("憎恶屠夫"),3000,270,1.2,1},
    {TEXT("迷雾鬼影"),2000,280,.925,2.5},{TEXT("巫蛊术尸"),1500,280,.925,2.5}
};
}
void FLanwan::Type(FLanInfected& Z,int Index)
{
    FRandomStream Rng(HashCombineFast(World.Edition+World.Wave,Index));
    Z.Kind=Rng.RandRange(0,5);
    Z.Carrier=Rng.FRand()<.2f;
    Z.HP=FMath::RoundToInt(Strains[Z.Kind].Health*FMath::Clamp(Z.HP/90.,0.,1.));
    Z.Decide=World.Time+Rng.FRandRange(68,192);
}
void FLanwan::Populate(ARidgePawn& P)
{
    auto* Map=P.Island.Get();
    const FVector Here=P.GetActorLocation();
    FRandomStream Rand(HashCombineFast(World.Seed,World.Wave));
    AssignInfestedYard(P);
    TArray<int> Order;
    for(int I=0;I<PoliceRoads.Num();++I)Order.Add(I);
    for(int I=Order.Num()-1;I>0;--I)Order.Swap(I,Rand.RandRange(0,I));
    // Pick sites island-wide, then small groups within walking distance of the response road.
    int Sites=0;
    for(double Separation:{34000.,21000.,10000.})
    for(int Road:Order)
    {
        if(World.Wild.Num()>=FLanWorld::WaveSize)return;
        const FVector Stop=PoliceRoads[Road].Points.Last();
        if(FVector::Dist2D(Stop,Here)<FLanWorld::SpawnClearance)continue;
        if(World.Wild.ContainsByPredicate([&](const auto& Z){
            return Z.DispatchRoute==Road||FVector::DistSquared2D(Stop,Z.Position)<Separation*Separation;
        }))continue;
        const int Count=Sites==2?3:(Sites==5||Sites==9)?2:1;
        int Added=0;
        for(int Try=0;Try<72&&Added<Count&&World.Wild.Num()<FLanWorld::WaveSize;++Try)
        {
            FVector V=Stop+FRotator(0,Rand.FRandRange(-180,180),0).Vector()*Rand.FRandRange(1250,3400);
            const double X=V.X*.01,Y=V.Y*.01;
            const int Col=FMath::FloorToInt(X)+1024,Row=FMath::FloorToInt(Y)+1024;
            if(Col<1||Row<1||Col>=Lan::N-1||Row>=Lan::N-1||!Cost||!(*Cost)[Col+Row*Lan::N])continue;
            V.Z=Map->Elevation(X,Y)*100+3;
            if(V.Z<160||FMath::Abs(V.Z-Stop.Z)>650||FVector::Dist2D(V,Here)<FLanWorld::SpawnClearance||
               FMath::Abs(Map->Elevation(X+2,Y)*100-V.Z)>85||FMath::Abs(Map->Elevation(X,Y+2)*100-V.Z)>85)continue;
            if(Doors.ContainsByPredicate([&](const FVector& D){return FVector::DistSquared2D(V,D)<1200.*1200.;})||
               World.Town.ContainsByPredicate([&](const auto& C){return FVector::DistSquared2D(V,C.Feet)<1600.*1600.;})||
               World.Wild.ContainsByPredicate([&](const auto& Z){return FVector::DistSquared2D(V,Z.Position)<2000.*2000.;}))continue;
            auto& Z=World.Wild.AddDefaulted_GetRef();
            Z.Position=V;Z.DispatchRoute=Road;Type(Z,World.Wild.Num()-1);
            Z.Goal=V+FRotator(0,Rand.FRandRange(-180,180),0).Vector()*1600.;
            ++Added;
        }
        // A cramped site cannot host the requested group. Try the next road instead.
        if(Added==Count)++Sites;
        else if(Added)World.Wild.SetNum(World.Wild.Num()-Added);
    }
}
void FLanwan::HitInfected(ARidgePawn& P,int I,const FVector& Direction,const FRidgeBallistics& Weapon,int Loss,int Shooter)
{
    auto& Z=World.Wild[I];auto& B=Bodies[I];
    Z.HP=FMath::Max(0,Z.HP-Loss);
    CueAt(P,FString::Printf(TEXT("Z%02d%s"),Z.Kind,Z.HP?TEXT("sound_hurt1"):TEXT("sound_death1")),Z.Position,.72f);
    if(!Z.HP)
    {
        B.SwingTarget=-2;B.RecoverAt=0;
        if(B.Hit.IsValid())B.Hit->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        return;
    }
    Z.Resting=false;
    Z.Alert=FMath::Max(Z.Alert,World.Time+144.);
    B.Attacker=Shooter;B.RetaliateUntil=World.Time+24.*2.5;
    if(World.Time>=B.RecoverAt)Z.Goal=Z.Position-Direction.GetSafeNormal2D()*1200.;
    const float Speed=Weapon.ImpactSpeed(Strains[Z.Kind].Knock);
    if(Speed<=0)return;
    const float Now=P.GetWorld()->GetTimeSeconds();
    // One stagger per burst. Light hits cannot cancel a committed claw swing.
    if(Now<B.BraceUntil||(World.Time<B.RecoverAt&&Weapon.InfectedForce<5.f))return;
    B.StaggerUntil=Now+FRidgeBallistics::ImpactTime(Speed);
    B.BraceUntil=B.StaggerUntil+.32f;
    ReactionUntil.Add(100000+I,Now+.15f);
    B.Push=Direction.GetSafeNormal2D()*Speed;
}

void FLanwan::WildTick(ARidgePawn& P,float Dt)
{
    WildClock+=Dt;if(WildClock<.016f)return;
    double Step=FMath::Min(.12f,WildClock);WildClock=0;
    const FVector Here=P.GetActorLocation(),Lift(0,0,96);
    auto* Scene=P.GetWorld();auto* Map=P.Island.Get();
    const double Now=World.Time;
    // A breach leads into a blind recess. Wake its occupant just once per
    // wave, including across a save/reload. A negative route below INDEX_NONE
    // identifies that recess without borrowing an above-ground patrol road.
    if(Map&&!Map->Breaches.IsEmpty()&&Here.Z<2550.&&Here.Z>1200.&&P.Health>0&&!Panel&&
       !InCar()&&World.Wild.Num()<FLanWorld::WildLimit&&IslandMoods::Infirmary(Here)>.9f)
    {
        const FVector Sole=Here-FVector(0,0,P.GetSimpleCollisionHalfHeight());
        for(int32 AlcoveIndex=0;AlcoveIndex<Map->Breaches.Num();++AlcoveIndex)
        {
            const auto& Crack=Map->Breaches[AlcoveIndex];
            if(FVector::DistSquared(Sole,Crack.Lip)>FMath::Square(138.)||
               FMath::Abs(Sole.Z-Crack.Lip.Z)>51.)continue;
            const int32 SiteRoute=-2-AlcoveIndex;
            if(World.Wild.ContainsByPredicate([SiteRoute](const FLanInfected& Other)
                { return Other.DispatchRoute==SiteRoute; }))continue;
            FCollisionQueryParams Probe(NAME_None,false,&P);
            FHitResult BaseHit;
            const FVector Span(0.,0.,39.);
            if(!Scene->LineTraceSingleByChannel(BaseHit,Crack.Recess+Span,Crack.Recess-Span,ECC_Pawn,Probe))continue;
            if(Scene->OverlapBlockingTestByChannel(BaseHit.ImpactPoint+Lift,FQuat::Identity,ECC_Pawn,
                FCollisionShape::MakeCapsule(31.f,84.f),Probe))continue;
            auto& Lurker=World.Wild.AddDefaulted_GetRef();
            Lurker.Position=BaseHit.ImpactPoint+FVector(0.,0.,3.);
            Lurker.Goal=Here;
            Lurker.Heading=float((Here-Lurker.Position).Rotation().Yaw);
            Lurker.DispatchRoute=SiteRoute;
            Lurker.HP=19;
            Type(Lurker,World.Wild.Num()-1);
            Lurker.Carrier=false;
            Lurker.Alert=Now+163.;
            Lurker.RiseAt=Now+6.;
            Lurker.NextHit=Now+25.;
            InitWild(P);
            CueAt(P,TEXT("Estuary/Trestle"),Crack.Recess,.43f,.67f,1800.f);
            break;
        }
    }
    int Load=2,Routes=1;
    TArray<FLanInfected> Turned;
    for(int I=0;I<Bodies.Num();++I)
    {
        auto& Z=World.Wild[I];auto& B=Bodies[I];
        if(!B.Hit.IsValid()||!ZombieMoves[Z.Kind].Num())continue;
        if(Now<Z.RiseAt)continue;
        if(Z.RiseAt>0)
        {
            Z.RiseAt=0;
            // The infected gets up exactly where the victim was lying.
            for(auto It=World.Remains.CreateIterator();It;++It)
                if(It.Value().Rise>0.&&FVector::DistSquared(It.Value().Feet,Z.Position)<130.*130.)
                {
                    if(It.Value().Figure)Map->StreetPose(It.Value().Figure,FString(),It.Value().Feet,0,nullptr,0,false);
                    It.RemoveCurrent();break;
                }
            if(Z.HP)
            {
                B.Hit->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
                CueAt(P,FString::Printf(TEXT("Growl%d"),Z.Kind),Z.Position+FVector(0,0,106),.54f);
            }
        }
        const auto& Stats=Strains[Z.Kind];
        double D=FVector::Dist2D(Here,Z.Position);
        auto Pose=[&](int A)
        {
            if(!B.Figure&&(!Load||D>CharacterRange::Infected.Cm(false)))return;
            if(!B.Figure)--Load;
            const int Period=ZombieLength[Z.Kind][A]-1;
            if(B.Pose!=A){B.Pose=A;B.Start=Now;}
            int N=FMath::Max(0,int((Now-B.Start)*1.25));
            int Frame=ZombieStart[Z.Kind][A]+(A>=3?FMath::Min(Period,N):N%Period);
            Map->StreetPose(B.Figure,FString::Printf(TEXT("Z%02d"),Z.Kind),HitPose(100000+I,Z.Position,Z.Heading,Scene->GetTimeSeconds()),Z.Heading,ZombieMoves[Z.Kind].GetData(),Frame,true);
        };
        if(B.Figure&&D>CharacterRange::Infected.Cm(true,Map->RecentlyVisible(B.Figure)))
            Map->StreetPose(B.Figure,FString(),Z.Position,0,nullptr,0,false);
        if(!Z.HP){Pose(4);continue;}
        if(Now>=Z.Decide)
        {
            Z.Decide=Now+FMath::RandRange(105,240);
            if(Now>=Z.Alert)
            {
                // Unaware infected roam locally. Streaming a street must not reveal its residents.
                Z.Resting=FMath::FRand()<.30f;
                Z.Goal=Z.Position+FRotator(0,FMath::FRandRange(-180.f,180.f),0).Vector()*1600.;
                if(Isles::IsYardInfected(Z.DispatchRoute))
                {
                    // Keep the ambient patrol inside the aisle. Chases still
                    // use line of sight, doors and the same physical sweeps.
                    if(const auto* Berth=Map->Shores.Directory.Find(-Z.DispatchRoute))
                        Z.Goal=Berth->At(FMath::FRandRange(-1.15f,1.6f),FMath::FRandRange(-.43f,.43f),.01)*100.;
                }
                else if(PoliceRoads.IsValidIndex(Z.DispatchRoute))
                {
                    const FVector Site=PoliceRoads[Z.DispatchRoute].Points.Last();
                    if(FVector::DistSquared2D(Site,Z.Goal)>4400.*4400.)Z.Goal=FMath::Lerp(Z.Position,Site,.35);
                }
                B.Path.Reset();
            }
        }
        if(Now<Z.Alert)Z.Resting=false;
        if(D>8400)
        {
            // Keep the distant simulation independent from close combat and perception.
            const bool ShowFar=B.Figure||D<=CharacterRange::Infected.Cm(false);
            if(ShowFar)
            {
                const bool Travelling=!Z.Resting&&Z.DispatchRoute>=INDEX_NONE&&FVector::DistSquared2D(Z.Position,Z.Goal)>=134.*134.;
                if(Travelling)Z.Heading=float((Z.Goal-Z.Position).Rotation().Yaw);
                Pose(Travelling?1:0);
            }
            if(Z.DispatchRoute<INDEX_NONE)continue;
            if(Z.Resting||Now<B.NextMove||FVector::DistSquared2D(Z.Position,Z.Goal)<134.*134.)continue;
            B.NextMove=Now+(ShowFar?1.2:9.6);
            for(int Angle:{0,36,-36,77,-77})
            {
                FVector V=Z.Position+(Z.Goal-Z.Position).GetSafeNormal2D().RotateAngleAxis(Angle,FVector::UpVector)*(ShowFar?16.75:134.);
                V.Z=Map->Elevation(V.X*.01,V.Y*.01)*100+3;
                const int X=FMath::FloorToInt(V.X*.01)+1024,Y=FMath::FloorToInt(V.Y*.01)+1024;
                if(V.Z<110||FMath::Abs(V.Z-Z.Position.Z)>105||X<0||Y<0||X>=Lan::N||Y>=Lan::N||
                   !Cost||!(*Cost)[X+Y*Lan::N])continue;
                Z.Position=V;B.Hit->SetWorldLocation(V+FVector(0,0,86));break;
            }
            continue;
        }
        FVector Eye=Z.Position+FVector(0,0,133);
        FCollisionQueryParams Q(NAME_None,false,&P);Q.AddIgnoredComponent(B.Hit.Get());
        for(auto& Pair:PersonalSpace)if(Pair.Value.IsValid())Q.AddIgnoredComponent(Pair.Value.Get());
        double Best=4100;int Victim=-2;bool Clear=false;
        auto Consider=[&](int Key,FVector Aim,bool Guard)
        {
            double Dist=FVector::Dist(Eye,Aim);
            if(Dist>4100||!Z.HP)return;
            if(Scene->LineTraceTestByChannel(Eye,Aim,ECC_Visibility,Q))return;
            // Dispatched officers fire in Reinforce, with their own magazines and sight lines.
            if(Guard&&(Key<11000||Key>=12000)&&Now>=GuardFire.FindRef(Key))
            {
                GuardFire.Add(Key,Now+32);Cover.Add(Key,Now+41);
                CueAt(P,TEXT("UspReport"),Aim,.65f,1.f,7200);
                if(Key>=20000)Rooms[Key-20000].Heading=(Eye-Aim).Rotation().Yaw;
                if(Street.IsValidIndex(Key))World.Town[Key].Facing=(Eye-Aim).Rotation().Yaw;
                static const auto USP=FRidgeBallistics::For(TEXT("usp"),0);
                HitInfected(P,I,Eye-Aim,USP,USP.Loss(Dist,1.f,1.f),Key);
                if(!Z.HP)return;
            }
            if(Key==-1&&Dist<1600&&(Dist<400||FVector::DotProduct(P.GetActorForwardVector(),(Eye-Aim).GetSafeNormal())>.25))
                Fright(P,10);
            if(Dist<1100)Z.Resting=false;
            if(Key>=0&&!Guard&&Dist<2450)
            {
                if(Fear.FindRef(Key)<Now+162||Dist<FVector::Dist(Aim,Threat.FindRef(Key)))
                    Threat.Add(Key,Eye);
                Fear.Add(Key,Now+162);
            }
            // Only a visible assailant draws a countercharge. Finish a swing
            // against its original target before changing targets.
            const int Priority=Now<B.RecoverAt?B.SwingTarget:Now<B.RetaliateUntil?B.Attacker:-2;
            const bool Preferred=Key==Priority&&Dist<=2600;
            if(Z.Resting||(Clear&&Victim==Priority&&Best<=2600)||(!Preferred&&Dist>=Best))return;
            Best=Dist;Victim=Key;Clear=true;Z.Goal=Aim;Z.Alert=Now+180;
        };
        if(!InCar()&&P.Health>0)Consider(-1,Here+FVector(0,0,38),false);
        for(const auto& L:Locals)if(World.Injuries.FindRef(L.Key)<100)Consider(L.Key,L.Feet+FVector(0,0,133),L.Guard);
        if(!Z.HP){Pose(4);continue;}
        const float PushLeft=B.StaggerUntil-Scene->GetTimeSeconds();
        const bool Stun=PushLeft>0;
        if(Z.Resting&&!Stun){Pose(0);continue;}
        if(Stun){B.SwingTarget=-2;B.RecoverAt=0;}
        if(!Stun&&Clear&&Victim!=-2&&Best<148&&Now>=Z.NextHit)
        {
            // First contact in the CSCS ref_shoot_knife clip for each class.
            constexpr double Contact[]={.16,.25,.20,.25,.36,.35};
            B.SwingTarget=Victim;B.ContactAt=Now+24.*Contact[Z.Kind];
            B.RecoverAt=B.ContactAt+7.2;Z.NextHit=Now+26.4;
            B.Start=Now;
            CueAt(P,FString::Printf(TEXT("Z%02dshoot"),Z.Kind),Eye,.63f);
        }
        if(!Stun&&Now<B.RecoverAt)
        {
            Z.Heading=FMath::FixedTurn(Z.Heading,(Z.Goal-Eye).Rotation().Yaw,Step*458.366);
            Pose(3);
            if(B.SwingTarget!=-2&&Now>=B.ContactAt)
            {
                const int Intended=B.SwingTarget;
                B.SwingTarget=-2;
                if(!Clear||Victim!=Intended||Best>=148)continue;
                if(Victim<0)Hurt(P,18);
                else if(Z.Carrier&&World.Wild.Num()+Turned.Num()<FLanWorld::WildLimit&&!(Victim>=24&&World.Town.IsValidIndex(Victim)))
                {
                    auto& New=Turned.AddDefaulted_GetRef();New.Position=Z.Goal-FVector(0,0,133);
                    New.Goal=New.Position;Type(New,Bodies.Num()+Turned.Num());New.Kind=Z.Kind;New.HP=Stats.Health;
                    New.Decide=Now;New.DispatchRoute=Z.DispatchRoute;
                    World.Converted.Add(Victim);Wound(P,Victim,100);
                    New.RiseAt=Now+BodyDuration(Victim);
                }
                else Wound(P,Victim,34);
                if(Victim>=0&&World.Injuries.FindRef(Victim)>=100)
                {
                    // Leave the body and search ahead unless a new target is in sight.
                    Z.Goal=Z.Position+FRotator(0,Z.Heading,0).Vector()*1700.;
                    Z.Resting=false;Z.Decide=Now+72.;Z.Alert=Now+72.;
                    B.Path.Reset();B.Repath=0;
                }
                CueAt(P,FString::Printf(TEXT("Z%02dhit"),Z.Kind),Z.Goal,.64f);
            }
            continue;
        }
        FVector Target=Z.Goal;
        // Pursue the last sighting or sound, without tracking a person through a wall.
        if(!Clear&&Now<Z.Alert)
        {
            FHitResult Obstruction;
            if(Scene->LineTraceSingleByChannel(Obstruction,Eye,Target,ECC_Visibility,Q))
            {
                if(auto* Gate=Cast<ARidgeDoor>(Obstruction.GetActor()))
                {
                    if(!Gate->Opening&&Obstruction.Distance<172&&Gate->Leaf==Obstruction.GetComponent())
                    {
                        Gate->Toggle();B.Path.Reset();B.Repath=Now+20;
                    }
                }
            }
            if(Routes&&Now>B.Repath&&Z.DispatchRoute>=INDEX_NONE)
            {
                --Routes;B.Repath=Now+29;B.Path=Outing(P,Z.Position,Target);
                if(B.Path.IsEmpty())
                {
                    ARidgeDoor* Gate=nullptr;double Score=Best+2100;
                    for(TActorIterator<ARidgeDoor> It(Scene);It;++It)
                    {
                        FVector At=It->Leaf->GetComponentLocation();
                        if(FMath::Abs(At.Z-Eye.Z)>175)continue;
                        double CostAt=FVector::Dist(Eye,At)+FVector::Dist(At,Target);
                        if(CostAt<Score){Gate=*It;Score=CostAt;}
                    }
                    if(Gate)
                    {
                        FVector At=Gate->Leaf->GetComponentLocation();
                        if(FVector::Dist(At,Eye)<235&&!Gate->Opening)Gate->Toggle();
                        if(!Gate->Opening)
                        {
                            const FVector Approach=At+(Eye-At).GetSafeNormal2D()*128;
                            B.Path=Outing(P,Z.Position,Approach);
                            if(!B.Path.Num())B.Path.Add(FVector2D(At));
                        }
                    }
                }
            }
            while(B.Path.Num()&&FVector2D::Distance(B.Path[0],FVector2D(Eye))<43)B.Path.RemoveAt(0);
            if(B.Path.Num())Target=FVector(B.Path[0],Eye.Z);
        }
        bool Run=Now<Z.Alert;
        const FVector Previous=Z.Position;
        // Do not walk through a visible victim between melee strikes. Keep
        // pursuing retreating targets and let a shot push the attacker away.
        if(!Stun&&((Clear&&Best<120.)||FVector::DistSquared2D(Target,Z.Position)<38.*38.)){Pose(0);continue;}
        if(!Stun)B.Push=FVector::ZeroVector;
        const double RouteYaw=(Target-Eye).Rotation().Yaw;
        for(int Angle:{0,42,-42,82,-82})
        {
            FVector Velocity=Stun?B.Push:FRotator(0,RouteYaw+Angle,0).Vector()*(Run?Stats.Speed*2.54:149.);
            if(Stun&&Angle!=0)break;
            const double MoveTime=Stun?FMath::Min(Step,double(PushLeft)):Step;
            FVector Next=Z.Position+Velocity*FMath::Min(MoveTime,32./FMath::Max(1.,Velocity.Size()));
            FHitResult Floor;
            if(!Scene->LineTraceSingleByChannel(Floor,Next+Lift,Next-Lift,ECC_Pawn,Q)||Floor.ImpactNormal.Z<.7)continue;
            Next.Z=Floor.ImpactPoint.Z+3;
            if(Next.Z<95||FMath::Abs(Next.Z-Z.Position.Z)>34./FMath::Sqrt(Stats.Gravity))continue;
            if(Scene->SweepTestByChannel(Z.Position+Lift,Next+Lift,FQuat::Identity,ECC_Pawn,FCollisionShape::MakeCapsule(25,72),Q))continue;
            if(World.Wild.ContainsByPredicate([&](const auto& O){return &O!=&Z&&O.HP&&FVector::DistSquared(O.Position,Next)<61.*61.&&FVector::DistSquared(O.Position,Next)<FVector::DistSquared(O.Position,Z.Position);}))continue;
            Z.Position=Next;B.Hit->SetWorldLocation(Next+FVector(0,0,86));break;
        }
        if(!Stun&&!Previous.Equals(Z.Position,.01))
            Z.Heading=FMath::FixedTurn(Z.Heading,(Z.Position-Previous).Rotation().Yaw,Step*458.366);
        Pose(Stun||Previous.Equals(Z.Position,.01)?0:Run?2:1);
    }
    if(Turned.Num()){World.Wild.Append(Turned);InitWild(P);Dispatch(&P);}
}


