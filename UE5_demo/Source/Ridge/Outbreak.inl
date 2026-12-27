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
    if(Doors.Num()<2)return;
    FRandomStream Rand(World.Seed+World.Wave*193);
    const FVector Here=P.GetActorLocation();
    for(int Attempt=0,Added=0;Attempt<1400&&Added<24&&World.Wild.Num()<104;++Attempt)
    {
        const FVector At=Attempt%3?Here:Doors[Rand.RandRange(1,Doors.Num()-1)];
        FVector V=At+FRotator(0,Rand.FRandRange(-180,180),0).Vector()*Rand.FRandRange(18500,69000);
        double X=V.X*.01,Y=V.Y*.01;
        V.Z=Map->Elevation(X,Y)*100+3;
        if(V.Z<350||FVector::Dist2D(V,Here)<18000||FMath::Abs(Map->Elevation(X+2,Y)*100-V.Z)>93||
            FMath::Abs(Map->Elevation(X,Y+2)*100-V.Z)>93)continue;
        int Cell=FMath::FloorToInt(X+1024)+4096*FMath::FloorToInt(Y+1024);
        if(X< -1023||X>=3071||Y< -1023||Y>=3071||!Cost||(*Cost)[Cell]!=4)continue;
        if(Doors.ContainsByPredicate([&](FVector D){return FVector::DistSquared2D(V,D)<13000.*13000.;})||
           World.Town.ContainsByPredicate([&](const auto& C){return FVector::DistSquared2D(V,C.Feet)<8000.*8000.;})||
           World.Wild.ContainsByPredicate([&](const auto& Z){return FVector::DistSquared2D(V,Z.Position)<900.*900.;}))continue;
        auto& Z=World.Wild.AddDefaulted_GetRef();Z.Position=V;Z.Goal=At;Type(Z,World.Wild.Num()-1);
        ++Added;
    }
}
void FLanwan::WildTick(ARidgePawn& P,float Dt)
{
    WildClock+=Dt;if(WildClock<.016f)return;
    double Step=FMath::Min(.12f,WildClock);WildClock=0;
    const FVector Here=P.GetActorLocation(),Lift(0,0,96);
    auto* Scene=P.GetWorld();auto* Map=P.Island.Get();
    const double Now=World.Time;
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
            if(Z.HP)B.Hit->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
        }
        const auto& Stats=Strains[Z.Kind];
        double D=FVector::Dist2D(Here,Z.Position);
        auto Pose=[&](int A)
        {
            if(!B.Figure&&(!Load||D>7200))return;
            if(!B.Figure)--Load;
            constexpr int Start[]={0,60,90,111,138},Length[]={60,30,21,27,48};
            if(B.Pose!=A){B.Pose=A;B.Start=Now;}
            int N=FMath::Max(0,int((Now-B.Start)*1.25));
            int Frame=Start[A]+(A==4?FMath::Min(47,N):N%Length[A]);
            Map->StreetPose(B.Figure,FString::Printf(TEXT("Z%02d"),Z.Kind),HitPose(100000+I,Z.Position,Z.Heading,Scene->GetTimeSeconds()),Z.Heading,ZombieMoves[Z.Kind].GetData(),Frame,true);
        };
        if(D>8400&&B.Figure)Map->StreetPose(B.Figure,FString(),Z.Position,0,nullptr,0,false);
        if(!Z.HP){if(D<=8400)Pose(4);continue;}
        if(Now>=Z.Decide)
        {
            Z.Resting=FMath::FRand()<.30f;Z.Decide=Now+FMath::RandRange(105,240);
            if(Now>Z.Alert)
            {
                Z.Goal=Here;
                for(const auto& L:Locals)if(FVector::DistSquared2D(L.Feet,Z.Position)<FVector::DistSquared2D(Z.Goal,Z.Position))Z.Goal=L.Feet;
                Z.Goal+=FRotator(0,FMath::FRandRange(-180.f,180.f),0).Vector()*460.;
            }
        }
        if(D>8400)
        {
            if((Z.Resting&&Now>=Z.Alert)||Now<B.NextMove)continue;
            B.NextMove=Now+9.6;
            for(int Angle:{0,36,-36,77,-77})
            {
                FVector V=Z.Position+(Z.Goal-Z.Position).GetSafeNormal2D().RotateAngleAxis(Angle,FVector::UpVector)*134;
                V.Z=Map->Elevation(V.X*.01,V.Y*.01)*100+3;
                if(V.Z<110||FMath::Abs(V.Z-Z.Position.Z)>105)continue;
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
            bool Sight=!Scene->LineTraceTestByChannel(Eye,Aim,ECC_Visibility,Q);
            if(Sight&&Guard&&Now>=GuardFire.FindRef(Key))
            {
                GuardFire.Add(Key,Now+32);Cover.Add(Key,Now+41);
                CueAt(P,TEXT("Guard"),Aim,.65f);
                if(Key>=20000)Rooms[Key-20000].Heading=(Eye-Aim).Rotation().Yaw;
                if(Street.IsValidIndex(Key))World.Town[Key].Facing=(Eye-Aim).Rotation().Yaw;
                Z.HP=FMath::Max(0,Z.HP-38);
                if(!Z.HP)B.Hit->SetCollisionEnabled(ECollisionEnabled::NoCollision);
            }
            if(Dist<1100)Z.Resting=false;
            if(!Sight)Dist+=1050;
            if(Sight&&Key>=0&&!Guard&&Dist<1600)
            {
                if(Fear.FindRef(Key)<Now+162||Dist<FVector::Dist(Aim,Threat.FindRef(Key)))
                    Threat.Add(Key,Eye);
                Fear.Add(Key,Now+162);
            }
            if(Dist>=Best||Z.Resting)return;
            Best=Dist;Victim=Key;Clear=Sight;Z.Goal=Aim;Z.Alert=Now+180;
        };
        if(World.Driver!=Id&&P.Health>0)Consider(-1,Here+FVector(0,0,38),false);
        for(const auto& L:Locals)if(World.Injuries.FindRef(L.Key)<100)Consider(L.Key,L.Feet+FVector(0,0,133),L.Guard);
        if(!Z.HP){Pose(4);continue;}
        bool Stun=ReactionUntil.FindRef(100000+I)>Scene->GetTimeSeconds();
        if(Z.Resting&&!Stun){Pose(0);continue;}
        if(!Stun&&Clear&&Victim!=-2&&Best<148)
        {
            Z.Heading=(Z.Goal-Eye).Rotation().Yaw;Pose(3);
            if(Now>=Z.NextHit)
            {
                Z.NextHit=Now+21.6;
                CueAt(P,FString::Printf(TEXT("Z%02dshoot"),Z.Kind),Eye,.63f);
                if(Victim<0)Hurt(P,18);
                else if(Z.Carrier&&!(Victim>=24&&World.Town.IsValidIndex(Victim)))
                {
                    auto& New=Turned.AddDefaulted_GetRef();New.Position=Z.Goal-FVector(0,0,133);
                    New.Goal=Here;Type(New,Bodies.Num()+Turned.Num());New.Kind=Z.Kind;New.HP=Stats.Health;
                    World.Converted.Add(Victim);Wound(Victim,100);
                    New.RiseAt=Now+BodyDuration(Victim);
                }
                else Wound(Victim,34);
                CueAt(P,FString::Printf(TEXT("Z%02dhit"),Z.Kind),Z.Goal,.64f);
            }
            continue;
        }
        FVector Target=Z.Goal;
        if(!Clear&&Victim!=-2)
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
            if(Routes&&Now>B.Repath)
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
        if(!Stun)Z.Heading=(Target-Eye).Rotation().Yaw;
        for(int Angle:{0,42,-42,82,-82})
        {
            FVector Velocity=Stun?B.Push:FRotator(0,Z.Heading+Angle,0).Vector()*(Run?Stats.Speed*2.54:149.);
            FVector Next=Z.Position+Velocity*FMath::Min(Step,32./FMath::Max(1.,Velocity.Size()));
            FHitResult Floor;
            if(!Scene->LineTraceSingleByChannel(Floor,Next+Lift,Next-Lift,ECC_Pawn,Q)||Floor.ImpactNormal.Z<.7)continue;
            Next.Z=Floor.ImpactPoint.Z+3;
            if(Next.Z<95||FMath::Abs(Next.Z-Z.Position.Z)>34./FMath::Sqrt(Stats.Gravity))continue;
            if(Scene->SweepTestByChannel(Z.Position+Lift,Next+Lift,FQuat::Identity,ECC_Pawn,FCollisionShape::MakeCapsule(25,72),Q))continue;
            if(World.Wild.ContainsByPredicate([&](const auto& O){return &O!=&Z&&O.HP&&FVector::DistSquared(O.Position,Next)<61.*61.&&FVector::DistSquared(O.Position,Next)<FVector::DistSquared(O.Position,Z.Position);}))continue;
            Z.Position=Next;B.Hit->SetWorldLocation(Next+FVector(0,0,86));break;
        }
        Pose(Stun||Previous.Equals(Z.Position,.01)?0:Run?2:1);
        B.Push*=FMath::Pow(.76,Step*30.);
    }
    if(Turned.Num()){World.Wild.Append(Turned);InitWild(P);}
}


