// The map exposes doors and exits. Items enter memory only after a local sight check.
bool FLanwan::ChooseAction(ARidgePawn& P,int I,float Dt,bool Near,bool Panic,const FCollisionQueryParams& Query)
{
    auto& C=World.Town[I];auto& S=Street[I];auto& Peer=World.Peers[S.Peer];
    auto& Run=World.Sortie(C.Skin);auto& R=Run.Kit;
    const auto& Sky=P.Atmosphere;
    const double Now=World.Time;
    const int Nerve=GetTypeHash(C.Skin)%100;
    R.Position=C.Feet;R.Cash=Peer.Cash;
    const bool Rest=Run.Pause>Now&&!Panic;
    if(Rest)IslandVitals::Sleep(R,Dt/150.f,4.f); // Preserve AI adventurer rest costs.
    else
    {
        int Loss=IslandVitals::Tick(R,Dt,S.Running,Sky.Temperature,Sky.Precip,Sky.Speed,1.f,Run.Debt);
        if(Loss)Wound(P,I,Loss);
    }
    if(Run.Dead)return false;
    R.Hp=100-World.Injuries.FindRef(I);
    R.Energy=FMath::Clamp(R.Energy+Dt*(S.Running&&R.Energy>0?-13.f:Rest?6.f:1.f),0.f,100.f);
    S.Running=S.Running&&R.Energy>3;
    auto Sound=[&](const TCHAR* Key){if(Near)CueAt(P,Key,C.Feet,.48f);};
    if(Now>=Run.Think)
    {
        Run.Think=Now+12+I%9;
        if(!Panic&&!Run.Leaving&&R.Rest<25&&!Rest){Run.Pause=Now+5400;Sound(TEXT("SleepAir"));}
        auto UseSupply=[&](const TCHAR* Cue)
        {
            Sound(Cue);
            if(!Panic&&!Rest&&!S.Playback.UsingHands(Now))
                S.Playback.Begin(FAdventurerPlayback::EEvent::Use,Now,18.);
        };
        if(Run.Eat())UseSupply(TEXT("Bite"));
        for(int J=R.Bag.Num()-1;J>=0;--J)
        {
            auto& Item=R.Bag[J];int K=Item.Kind;
            if((K==6||K==4)&&!R.Equipped)R.Equipped=Item.Id;
            if(IslandGear::Aid(K)&&R.Hp<70)
            {
                Lan::ApplyAid(R,R.Hp,K);
                World.Injuries.Add(I,100-R.Hp);UseSupply(TEXT("ZipBag"));
            }
            else if((K==2||K==30)&&R.Hp<70)
            {
                R.Hp=FMath::Min(100,R.Hp+(K==2?45:30));World.Injuries.Add(I,100-R.Hp);
                R.Illness=0;UseSupply(TEXT("ZipBag"));
            }
            else if(IslandGear::Ammo(K))
            {
                int Gun=INDEX_NONE;
                if(!Lan::Supply(World,R,K,Gun,true))continue;
            }
            else if(K>=19&&K<=24&&K>18+R.Size){R.SwapPack(J);break;}
            else continue;
            if(--Item.Count<=0)R.Bag.RemoveAt(J);
            break;
        }
        if(!Panic&&Now>=Run.Social)
        {
            Run.Social=Now+240;
            for(int J=0;J<World.Town.Num();++J)
            {
                const auto& Other=World.Town[J];
                if(J==I||World.Injuries.FindRef(J)>=100||FVector::Dist(C.Feet,Other.Feet)>360||
                   P.GetWorld()->LineTraceTestByChannel(C.Feet+FVector(0,0,120),Other.Feet+FVector(0,0,120),ECC_Visibility,Query))continue;
                auto* Friend=World.ActiveRun(Other.Skin);
                if(Friend&&(Friend->Exited||Friend->Dead))continue;
                if(Friend&&Nerve>90&&R.Equipped&&Run.Seen&&Run.Seen==Friend->Seen&&!Run.Bonds.Contains(World.OperatorCode(Other.Skin)))
                {
                    Run.Rival=J;Fear.Add(I,Now+96);Threat.Add(I,Other.Feet);break;
                }
                if(GetTypeHash(C.Skin+Other.Skin)%5&&GetTypeHash(Other.Skin+C.Skin)%5)
                {
                    ++Run.Bonds.FindOrAdd(Friend?World.OperatorCode(Other.Skin):TEXT("NPC:")+Other.Skin);
                    if(Friend)++Friend->Bonds.FindOrAdd(World.OperatorCode(C.Skin));
                    if(Friend&&Friend->Kit.Food<40&&R.Food>65)
                    {
                        int Food=R.Bag.IndexOfByPredicate([](const FLanItem& Item){return FIslandRun::IsFood(Item.Kind);});
                        if(Food>=0&&Friend->Kit.Put(R.Bag[Food])){R.Bag.RemoveAt(Food);Sound(TEXT("ZipBag"));}
                    }
                    S.ChatUntil=Now+32;
                }
                break;
            }
        }
        if(auto* Task=World.Contracts.Find(I))if(Now>=Task->Deadline){World.Contracts.Remove(I);Run.Goal=0;}
        if(R.Hp<35||R.Food<12||R.Mass()>25000||Run.Completed||Now-Run.Since>18000+Nerve*90||
           Run.HasProfit(Nerve))Run.Leaving=true;
        if(Run.Leaving)
        {
            if(Run.Seen)PeerWalks.Remove(I);
            Run.Seen=0;Run.Pause=0;
            const int32 Ground=PeerRegion(C.Feet);
            // Keep a reachable exit when a route bends away from it.
            // ChooseExits resets the goal at the daily changeover.
            if(!World.Exits.Contains(Run.Goal)||!PeerAccess(Ground,Marker(Run.Goal),6.))
            {
                Run.Goal=0;
                double Best=MAX_dbl;
                for(int Door:World.Exits)
                {
                    const double D=FVector::DistSquared2D(C.Feet,Marker(Door));
                    if(D<Best&&PeerAccess(Ground,Marker(Door),6.)){Best=D;Run.Goal=Door;}
                }
            }
        }
        else if(!World.Contracts.Contains(I)&&(!Run.Goal||Now-Run.Since>300+Run.Search*600||Now>=C.Until))
        {
            if(Now>=C.Until)AskResident(P,I);
            if(!World.Contracts.Contains(I)&&(!Run.Goal||Now-Run.Since>300+Run.Search*600))
            {
                // Pick a public building without consulting its contents.
                double Best=MAX_dbl;
                const int32 Ground=PeerRegion(C.Feet);
                for(int J=1;J<Doors.Num();++J)
                {
                    double D=FVector::DistSquared2D(C.Feet,Doors[J]);
                    if(D<900.*900.||J==Run.Goal||Doors[J].IsZero())continue;
                    D*=1.+(HashCombineFast(J+I,Run.Search)%300)*.01;
                    if(D<Best&&PeerAccess(Ground,Doors[J])){Best=D;Run.Goal=J;}
                }
                ++Run.Search;
            }
        }
        if(!Panic&&!Run.Leaving)
        {
            const int64 OldSeen=Run.Seen;
            int BestScore=0,Choice=INDEX_NONE;
            int64 ChosenContentId=0;
            const FVector Eye=C.Feet+FVector(0,0,147);
            const FVector Look=FRotator(0,C.Facing,0).Vector();
            for(int J=0;J<World.Drops.Num();++J)
            {
                const auto& D=World.Drops[J];
                const FVector To=D.Pos-C.Feet;
                if(To.SizeSquared()>800.*800.||FMath::Abs(To.Z)>140||(To.GetSafeNormal2D()|Look)<.35)continue;
                if(Panel==LootPanel&&D.Item.Id==LootDropId)continue;
                if(P.GetWorld()->LineTraceTestByChannel(Eye,D.Pos+FVector(0,0,15),ECC_Visibility,Query))continue;
                auto EvaluateFind=[&](const FLanItem& CandidateItem)
                {
                    const int Score=Run.LootScore(CandidateItem,To.Size(),&World);
                    if(Score<=BestScore)return;
                    FLanRunner Trial=R;
                    if(!Trial.Put(CandidateItem))return;
                    BestScore=Score;Choice=J;
                    ChosenContentId=D.Contents.IsEmpty()?0:CandidateItem.Id;
                };
                if(D.Contents.IsEmpty())EvaluateFind(D.Item);
                else for(const auto& Inside:D.Contents)EvaluateFind(Inside);
            }
            Run.Seen=0;
            if(Choice!=INDEX_NONE)
            {
                const auto& D=World.Drops[Choice];
                if(FVector::Dist(D.Pos,C.Feet)<175)
                {
                    if(Recover(R,Choice,ChosenContentId))
                    {
                        Sound(TEXT("ZipBag"));
                        S.Playback.Begin(FAdventurerPlayback::EEvent::Pickup,Now,22.);
                    }
                }
                else {Run.Seen=D.Item.Id;Run.Last=D.Pos;}
            }
            if(OldSeen!=Run.Seen)PeerWalks.Remove(I);
        }
    }
    if(!Panic)Run.Rival=-2;
    if(Panic&&Near&&Nerve>=35&&R.Hp>30&&R.Equipped)
    {
        for(auto& Gun:R.Bag)if(Gun.Id==R.Equipped&&(Gun.Kind==4||Gun.Kind==6)&&(Gun.Loaded||Gun.Spare))
        {
            for(int J=-1;J<FMath::Min(World.Wild.Num(),Bodies.Num());++J)
            {
                FVector A=C.Feet+FVector(0,0,140),B;
                FCollisionQueryParams Sight=Query;
                if(J>=0)
                {
                    if(!World.Wild[J].HP)continue;
                    B=World.Wild[J].Position+FVector(0,0,120);
                    if(Bodies[J].Hit.IsValid())Sight.AddIgnoredComponent(Bodies[J].Hit.Get());
                }
                else if(Run.Rival==-1&&P.Health>0)B=P.GetActorLocation()+FVector(0,0,36);
                else if(Street.IsValidIndex(Run.Rival)&&Run.Rival>=Quay::Count&&World.Injuries.FindRef(Run.Rival)<100
                     &&!World.Sortie(World.Town[Run.Rival].Skin).Exited)
                    B=World.Town[Run.Rival].Feet+FVector(0,0,120);
                else continue;
                if(FVector::Dist(A,B)>2400||P.GetWorld()->LineTraceTestByChannel(A,B,ECC_Visibility,Sight))continue;
                C.Facing=(B-A).Rotation().Yaw;Cover.Add(I,Now+12);
                if(Now<Run.Fire)return false;
                const int Code=Lan::Code(World,Gun);
                if(!Gun.Loaded)
                {
                    Gun.Loaded=FMath::Min(Gun.Spare,Lan::MagazineRounds(Code));
                    Gun.Spare-=Gun.Loaded;Run.Fire=Now+48;
                    S.Playback.Begin(FAdventurerPlayback::EEvent::Reload,Now,48.);
                    PeerGunSound(P,A,Code,Gun.Kind==4,true);return false;
                }
                const auto Profile=Code<0?FRidgeBallistics::For(RidgeArmory()[-1-Code].Key,RidgeArmory()[-1-Code].Group):
                    FRidgeBallistics::For(Gun.Kind==4?TEXT("usp"):TEXT("ak47"),0);
                --Gun.Loaded;Run.Fire=Now+(Gun.Kind==4?9:5);
                S.Playback.Begin(FAdventurerPlayback::EEvent::Shoot,Now,Run.Fire-Now);
                PeerGunSound(P,A,Code,Gun.Kind==4,false);
                const int Damage=Profile.Loss(FVector::Dist(A,B),1.f,1.f);
                if(J>=0)HitInfected(P,J,B-A,Profile,Damage,I);
                else if(Run.Rival==-1)Hurt(P,Damage);
                else
                {
                    auto& Target=World.Sortie(World.Town[Run.Rival].Skin);
                    Target.Rival=I;Fear.Add(Run.Rival,Now+120);Threat.Add(Run.Rival,C.Feet);
                    Wound(P,Run.Rival,Damage);
                }
                return false;
            }
        }
    }
    // Let short, stationary interactions finish before the next stride.
    // Danger takes priority, including a new shot or an escape.
    return Panic||(!Rest&&S.ChatUntil<=Now&&!S.Playback.UsingHands(Now));
}

