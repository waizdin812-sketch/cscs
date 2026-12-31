// Use a separate stream: changing the roster must not reshuffle the geography.
void FLanwan::PlacePeers(ARidgePawn& P)
{
    if(!World.PeerHomes.IsEmpty()||!Cost||Roof.Num()!=Lan::N*Lan::N)return;
    FRandomStream Draw(World.Edition^0x1753A1);
    TArray<FVector> Pool;
    // One jittered sample per 32 m square, requiring a clear 3 by 3 m patch.
    for(int Row=0;Row<Lan::N;Row+=32)for(int Col=0;Col<Lan::N;Col+=32)
    {
        const int X=Col+Draw.RandRange(2,29),Y=Row+Draw.RandRange(2,29);
        const int Cell=Y*Lan::N+X;
        if(!(*Cost)[Cell]||Roof[Cell])continue;
        bool Free=true;
        for(int J=-1;J<=1;++J)for(int K=-1;K<=1;++K)
        {
            int Offset=Cell+J*Lan::N+K;
            if(!(*Cost)[Offset]||Roof[Offset])Free=false;
        }
        if(!Free)continue;
        const FVector2D XY=Lan::Point(Cell);
        const double Height=P.Island->Elevation(XY.X*.01,XY.Y*.01);
        if(Height<1.2)continue;
        FVector At(XY,Height*100+2);
        if(FVector::DistSquared2D(P.GetActorLocation(),At)<4000.*4000.)continue;
        Pool.Add(At);
    }
    if(Pool.Num()<Street.Num()-Quay::Count){Blocked=true;return;}
    TArray<double> Dist;Dist.Init(MAX_dbl,Pool.Num());
    TArray<FVector> Used;
    for(int I=Quay::Count;I<Street.Num();++I)
    {
        double Best=-1;FVector Pick=Pool[0];
        for(int J=0;J<Pool.Num();++J)
        {
            if(Used.Num())Dist[J]=FMath::Min(Dist[J],FVector::DistSquared2D(Pool[J],Used.Last()));
            double Score=FMath::Min(Dist[J],65000.*65000.)*Draw.FRandRange(.68f,1.f);
            if(Score>Best){Best=Score;Pick=Pool[J];}
        }
        Used.Add(Pick);
        auto& C=World.Town[I];
        C.Feet=Pick;
        C.Stop=C.Target=0;
        C.Facing=Draw.FRandRange(-180.f,180.f);
        World.PeerHomes.Add(FIntPoint(C.Stop,C.Stop));
    }
}

bool FLanwan::ScanPeers(const FString& Observer,const FVector& ScanOrigin,const FVector* PlayerFeet,double Seconds)
{
    auto& Signal=PeerSignals.FindOrAdd(Observer);
    if(Seconds<Signal.Ready)return false;
    Signal.Ready=Seconds+60.;
    Signal.Skin.Reset();
    Signal.Point=FVector::ZeroVector;
    Signal.VisitUntil=0;
    double Best=MAX_dbl;
    auto OfferSignal=[&](const FString& Skin,const FVector& Feet)
    {
        if(Skin==Observer||Skin.IsEmpty()||Feet.IsNearlyZero())return;
        const double Gap=FVector::DistSquared2D(ScanOrigin,Feet);
        if(Gap<Best){Best=Gap;Signal.Skin=Skin;Signal.Point=Feet;}
    };
    if(PlayerFeet&&World.InRaid())OfferSignal(Id,*PlayerFeet);
    for(int J=Quay::Count;J<World.Town.Num();++J)
    {
        const auto& Other=World.Town[J];
        if(Other.Skin==Id||Other.Skin==Observer||World.Injuries.FindRef(J)>=100||
           World.Fallen.Contains(Other.Skin))continue;
        const auto* Active=World.ActiveRun(Other.Skin);
        if(Active&&!Active->Dead&&!Active->Exited)
            OfferSignal(Other.Skin,World.Driver==Other.Skin?World.CarPos:Other.Feet);
    }
    return true;
}

// Decide whether to scan before learning anything about nearby operators.
// A detour only remembers the fix, never a live target or a combat order.
bool FLanwan::ConsiderSignal(int I,const FVector* PlayerFeet,bool Panic,double Seconds)
{
    const auto& C=World.Town[I];
    const auto& Run=World.Sortie(C.Skin);
    const auto& Kit=Run.Kit;
    auto& Signal=PeerSignals.FindOrAdd(C.Skin);
    if(Panic||Run.Leaving||Run.Dead||Run.Exited||Run.Seen||Run.Pause>World.Time||
       Street[I].ChatUntil>World.Time||World.Contracts.Contains(I)||RoomSearches.Contains(I)||
       Kit.Hp<55||Kit.Food<30||Kit.Rest<35||Kit.Energy<15)
    {
        Signal.VisitUntil=0;
        return false;
    }
    if(Seconds<Signal.VisitUntil)return true;
    if(Seconds<Signal.Ready||Seconds<Signal.Consider)return false;
    const uint32 Traits=GetTypeHash(C.Skin);
    const int Nerve=int(Traits%100),Curiosity=int((Traits/100)%100);
    if(!Signal.Consider)
    {
        Signal.Consider=Seconds+1.+(Traits%170)*.1;
        return false;
    }
    FRandomStream Choice(int32(HashCombineFast(Traits,GetTypeHash(Seconds))));
    Signal.Consider=Seconds+Choice.RandRange(18,40);
    if(Choice.RandRange(0,99)>=20+Curiosity/2+Nerve/4)return false;
    ScanPeers(C.Skin,C.Feet,PlayerFeet,Seconds);
    if(Signal.Skin.IsEmpty())return false;
    const double Metres=FVector::Dist2D(C.Feet,Signal.Point)*.01;
    const int Familiar=Run.Bonds.FindRef(World.OperatorCodes.FindRef(Signal.Skin));
    const int Interest=Nerve/2+Curiosity/3+(Familiar>0?25:0)+(Kit.Equipped?8:0)
        -(Run.Goal?12:0)-(Kit.Hp<80?18:0);
    if(Metres<4.||Metres>80.||Choice.RandRange(0,99)+Metres*.4>=Interest)return false;
    Signal.VisitUntil=Seconds+FMath::Min(55.,8.+Metres*.65);
    return true;
}

// Newly distributed peers are outside the 800 x 600 city flow field.
// Share the island pedestrian solver and bound aggregate search work per frame.
void FLanwan::StepPeer(ARidgePawn& P,int I,float Dt,bool Near,bool Panic,int& Budget,const FCollisionQueryParams& Query)
{
    auto& S=Street[I];auto& C=World.Town[I];auto& Peer=World.Peers[S.Peer];
    auto& Walk=PeerWalks.FindOrAdd(I);
    const double Now=World.Time;
    auto& Run=World.Sortie(C.Skin);
    if(Run.Leaving&&ExitAtPosition(C.Feet))
    {
        World.Contracts.Remove(I);Run.Settle(Peer,World.Drops,C.Feet,true);
        ReportOperator(I,false);
        World.ShopAI(Peer);Peer.To=0;Peer.From=0;
        if(Near)CueAt(P,TEXT("ZipBag"),C.Feet,.4f);
        return;
    }
    const FVector PlayerFeet=P.GetActorLocation();
    const bool Detour=ConsiderSignal(I,P.Health>0?&PlayerFeet:nullptr,Panic,FPlatformTime::Seconds());
    int TargetAddress=Run.Goal;
    if(!Run.Leaving)if(auto* Job=World.Contracts.Find(I))TargetAddress=Job->Stage==1?Job->Last:Job->First;
    if(!Detour&&(!TargetAddress||(!Doors.IsValidIndex(TargetAddress)&&!(Run.Leaving&&World.Exits.Contains(TargetAddress))))){Run.Goal=0;return;}
    const bool EscapeNow=Panic&&Threat.Contains(I);
    const int RouteKey=Detour?MIN_int32:TargetAddress;
    if(Walk.To!=RouteKey||Walk.Fleeing!=EscapeNow)
    {
        Walk=FNeighbourBody{};Walk.To=RouteKey;Walk.Fleeing=EscapeNow;S.PlanAt=0;
    }
    if(Now<S.PlanAt)return;
    FVector2D Here(C.Feet),Destination(Detour?PeerSignals.FindChecked(C.Skin).Point:Marker(TargetAddress));
    if(auto* Sweep=RoomSearches.Find(I))
    {
        if(!Near||Panic||Run.Leaving||World.Contracts.Contains(I)||Now>=Sweep->Until)
        {
            RoomSearches.Remove(I);Run.Goal=0;Walk=FNeighbourBody{};return;
        }
        if(!Run.Seen)
        {
            // Sweep reachable floor inside the entrance. The route doesn't
            // consult Drops; actual discovery still goes through sight.
            const FVector Lift(0,0,90);
            if(Now>=Sweep->LookAt)
            {
                Sweep->LookAt=Now+28;
                Sweep->Aim=C.Feet;
                for(int N=0;N<10;++N)
                {
                    FVector V=C.Feet+FRotator(0,C.Facing+N*137,0).Vector()*230;
                    FHitResult H;
                    auto* Scene=P.GetWorld();
                    if(!Scene->LineTraceSingleByChannel(H,V+Lift,V-Lift,ECC_Pawn,Query)||
                       H.ImpactNormal.Z<.8||FMath::Abs(H.ImpactPoint.Z-C.Feet.Z)>28||
                       !Scene->LineTraceTestByChannel(V+Lift,V+Lift*6,ECC_WorldStatic,Query)||
                       Scene->SweepTestByChannel(C.Feet+Lift,V+Lift,FQuat::Identity,ECC_Pawn,FCollisionShape::MakeCapsule(25,78),Query))continue;
                    Sweep->Aim=H.ImpactPoint+FVector(0,0,2);break;
                }
            }
            FVector Direction=Sweep->Aim-C.Feet;
            if(Direction.Size()<5){C.Facing+=80*Dt;return;}
            FVector Next=C.Feet+Direction.GetClampedToMaxSize(135*Dt);
            if(PedestrianSpace(*this,I,Next,&C.Feet)&&FVector::Dist2D(Next,P.GetActorLocation())>65&&
               !P.GetWorld()->SweepTestByChannel(C.Feet+Lift,Next+Lift,FQuat::Identity,ECC_Pawn,FCollisionShape::MakeCapsule(25,78),Query))
            {
                C.Facing=FMath::FixedTurn(C.Facing,Direction.Rotation().Yaw,Dt*330);
                C.Feet=Next;S.Walking=true;
            }
            return;
        }
    }
    if(!Detour&&Near&&!Panic&&!Run.Seen&&World.Driver.IsEmpty()&&World.Fuel>0&&Peer.Cash>=20&&
       CarModel.IsValid()&&FVector::Dist(World.CarPos,C.Feet)<365&&
       FVector::Dist2D(P.GetActorLocation(),World.CarPos)>600&&(Destination-Here).Size()>6000&&
       (FRotator(0,World.Yaw,0).Vector()|(Marker(TargetAddress)-World.CarPos).GetSafeNormal2D())>.8)
    {
        FVector Local=FRotator(0,World.Yaw,0).UnrotateVector(C.Feet-World.CarPos);
        if(FMath::Abs(Local.X-10)<125&&FMath::Abs(Local.Y)>104&&FMath::Abs(Local.Y)<247)
        {
            World.Driver=C.Skin;Peer.Cash-=20;CarSpeed=0;
            CueAt(P,TEXT("Latch"),C.Feet,.48f);
            return;
        }
    }
    if(EscapeNow)Destination=Here+(Here-FVector2D(Threat.FindRef(I))).GetSafeNormal()*2800.;
    else if(Run.Seen&&!Run.Leaving)Destination=FVector2D(Run.Last);
    if(Detour)
    {
        if((Destination-Here).Size()<250||Walk.Date>=3)
        {
            PeerSignals.FindChecked(C.Skin).VisitUntil=0;
            Walk=FNeighbourBody{};
            return;
        }
    }
    else if(!EscapeNow&&(Destination-Here).Size()<(Run.Seen&&!Run.Leaving?95:Run.Leaving?120:450))
    {
        if(Run.Seen&&!Run.Leaving)return;
        C.Stop=C.Target=TargetAddress;Peer.From=TargetAddress;Peer.To=0;
        if(Near&&!Run.Leaving&&!World.Contracts.Contains(I))
        {
            if(auto* Leaf=Flats.FindRef(TargetAddress).Get())
                if(!Leaf->Opening)Leaf->Toggle();
            RoomSearches.FindOrAdd(I).Until=Now+156;
            C.Until=Now+156;return;
        }
        if(!Run.Leaving&&Now>=C.Until)
        {
            AskResident(P,I);
            if(!World.Contracts.Contains(I))Run.Goal=0;
        }
        return;
    }
    if(!Detour){C.Target=TargetAddress;Peer.To=TargetAddress;}
    if(Walk.Leg<0||Walk.Leg>=Walk.Walk.Num()||
        (Here-Walk.Walk[Walk.Leg]).SizeSquared()>240.*240.)
    {
        if(Budget<=0)return;
        if(!Walk.Search)
        {
            FVector2D Aim=(Destination-Here).GetClampedToMaxSize(6500.);
            if(Walk.Date>0)Aim=Aim.GetRotated((Walk.Date%2?1:-1)*FMath::Min(115,30+Walk.Date*11))*.55;
            Walk.Feet=FVector(Here+Aim,0);
        }
        OnTheWay::Route(*this,Walk,Here,FVector2D(Walk.Feet),Budget);
        if(Walk.Search)return;
        if(Walk.Walk.Num()<2)
        {
            ++Walk.Date;Walk.Leg=-1;S.PlanAt=Now+24;return;
        }
        Walk.Leg=1;
    }
    double Left=(S.Running?335.:172.)*IslandVitals::Pace(Run.Kit.Rest)*Dt;
    while(Left>0&&Walk.Leg<Walk.Walk.Num())
    {
        const FVector2D Delta=Walk.Walk[Walk.Leg]-FVector2D(C.Feet);
        const double Dist=Delta.Size();
        if(Dist<1){++Walk.Leg;continue;}
        const FVector2D XY=FVector2D(C.Feet)+Delta*(FMath::Min(Left,Dist)/Dist);
        FVector Next(XY,C.Feet.Z);
        if(Near)
        {
            const FVector Lift(0,0,90);
            FHitResult Hit;
            UWorld* Scene=P.GetWorld();
            if(!Scene->LineTraceSingleByChannel(Hit,Next+Lift,Next-Lift,ECC_Pawn,Query)||
                Hit.ImpactNormal.Z<.72||FMath::Abs(Hit.ImpactPoint.Z-C.Feet.Z)>38||
                Scene->SweepTestByChannel(C.Feet+Lift,Next+Lift,FQuat::Identity,ECC_Pawn,FCollisionShape::MakeCapsule(24,78),Query))
            {Walk.Leg=-1;++Walk.Date;S.PlanAt=Now+9;return;}
            Next.Z=Hit.ImpactPoint.Z+1.5;
            if(!PedestrianSpace(*this,I,Next,&C.Feet)||FVector::Dist2D(Next,P.GetActorLocation())<65)return;
        }
        C.Facing=FMath::FixedTurn(C.Facing,(Next-C.Feet).Rotation().Yaw,Dt*330);
        C.Feet=Next;S.Walking=true;
        if(Dist<=Left)++Walk.Leg;
        Left-=Dist;
    }
    if(Walk.Leg>=Walk.Walk.Num())Walk.Date=0;
}


