// Count pedestrians across both schedules, including people waiting at a shop.
// Only admission uses the density limits. Never hide a visible quest contact.
static bool PedestrianSpace(const FLanwan& L,int Self,FVector At,const FVector* Previous=nullptr,
                            double TraceGap=110.)
{
    int Close=0,Nearby=0;
    auto Fits=[&](FVector Other,double Gap=110.)
    {
        if(FMath::Abs(At.Z-Other.Z)>145)return true;
        const double D=FVector::DistSquared2D(At,Other);
        if(Previous)return D>=Gap*Gap||D>=FVector::DistSquared2D(*Previous,Other);
        if(D<185.*185.)return false;
        if(D<360.*360.&&++Close>=2)return false;
        return D>=800.*800.||++Nearby<5;
    };
    for(const auto& Guest:L.MeetingFeet)if(!Fits(Guest))return false;
    for(int I=0;I<L.Street.Num();++I)
        if(I!=Self&&L.Street[I].Performer&&!Fits(L.World.Town[I].Feet))return false;
    for(int I:L.CloseWalkers)
        if(L.Travellers[I].PersonKey()!=Self&&L.Travellers[I].Figure&&!Fits(L.Travellers[I].Feet))return false;
    for(const auto& Walker:L.Traces)
        if(Walker.Key!=Self&&Walker.Value.Figure&&!Fits(Walker.Value.Feet,TraceGap))return false;
    return true;
}

// MeetingFeet only contains stationary guests. A door or a parking path
// also has to make room for those still walking through it.
template<class TWalkers>
static bool ClearOfWalkers(const TWalkers& Walkers,int Self,const FVector& To,const FVector* Previous=nullptr,
                           bool IncludeReserved=false)
{
    for(const auto& Row:Walkers)
    {
        if(Row.Key==Self||(!IncludeReserved&&!Row.Value.Figure))continue;
        const FVector& Other=Row.Value.Feet;
        const double Gap=FVector::DistSquared(Other,To);
        if(Gap<77.*77.&&(!Previous||Gap<=FVector::DistSquared(Other,*Previous)))return false;
    }
    return true;
}

static bool ClearOfDrivers(const FLanwan& L,int Self,const FVector& To,const FVector* Previous=nullptr)
{
    for(int Index:L.CloseWalkers)
    {
        const auto& Owner=L.Travellers[Index];
        if(!Owner.Figure||Owner.PersonKey()==Self)continue;
        const double Gap=FVector::DistSquared(Owner.Feet,To);
        if(Gap<77.*77.&&(!Previous||Gap<=FVector::DistSquared(Owner.Feet,*Previous)))return false;
    }
    return true;
}

// Start passing only when closing on someone in the same narrow corridor.
static int LanePressure(const FLanwan& L,FVector Feet,FVector Forward,int Self)
{
    int Count=0;
    const FVector Side(-Forward.Y,Forward.X,0);
    auto Other=[&](FVector Pos,float Heading)
    {
        const FVector Gap=Pos-Feet;
        const double Along=Forward|Gap;
        if(Along<0||Along>740||FMath::Abs(Gap.Z)>145||FMath::Abs(Side|Gap)>110)return;
        // A blind corner or entrance is occupied even while its users turn.
        if(FMath::Abs(Side|Gap)>88&&(FRotator(0,Heading,0).Vector()|Forward)<.48)return;
        Count+=Along<335?2:1;
    };
    // Guests chatting at a doorway are stationary. Route arrivals around
    // their working space before either participant has to step aside.
    for(const auto& Guest:L.MeetingFeet)
    {
        const FVector Gap=Guest-Feet;
        const double Along=Forward|Gap;
        if(Along>=0&&Along<590.&&FMath::Abs(Gap.Z)<=145.&&FMath::Abs(Side|Gap)<120.)
            Count+=Along<335.?2:1;
        if(Count>=2)return Count;
    }
    for(int I=0;I<L.World.Town.Num();++I)
        if(I!=Self&&L.Street.IsValidIndex(I)&&L.Street[I].Performer)
        {
            Other(L.World.Town[I].Feet,L.World.Town[I].Facing);
            if(Count>=2)return Count;
        }
    for(int I:L.CloseWalkers)
    {
        const auto& B=L.Travellers[I];
        if(B.PersonKey()!=Self&&B.Figure)Other(B.Feet,B.Facing);
        if(Count>=2)return Count;
    }
    return Count;
}

// One identity per resident. Day and overnight shifts use island time.
namespace Quay
{
enum class EJob { Local, Counter, Medic, Driver, Police, Thief, Courier };
struct FPost
{
    const TCHAR *Name,*Title,*Greeting;
    EJob Job;
    int Home,Work,Errand,Start,Hours;
};
static const FPost Posts[]={
    {TEXT("陈路"),TEXT("录音师"),TEXT("中庭的回声很漂亮，想去听听吗？"),EJob::Local,6,3,1,20,8},
    {TEXT("芙蕾"),TEXT("美术教师"),TEXT("今天在艺术馆上写生课。"),EJob::Local,6,7,9,8,8},
    {TEXT("迈尔"),TEXT("修车工"),TEXT("没油了就找穿反光工装的师傅。"),EJob::Local,5,2,3,22,9},
    {TEXT("乔安"),TEXT("夜校学生"),TEXT("我在等末班车，别走到车道里。"),EJob::Local,4,1,68,19,7},
    {TEXT("朱利安"),TEXT("档案员"),TEXT("我要把档案交到市民大厦。"),EJob::Local,6,9,4,9,8},
    {TEXT("小艾"),TEXT("园艺师"),TEXT("明早商场门口有花市。"),EJob::Local,5,140,7,5,10},
    {TEXT("罗恒"),TEXT("码头工"),TEXT("海港的早班船快到了。"),EJob::Local,4,8,2,3,9},
    {TEXT("小寒"),TEXT("夜班旅客"),TEXT("医院的夜间入口在济安路。"),EJob::Local,6,39,68,21,9},
    {TEXT("茉莉"),TEXT("面包师"),TEXT("凌晨出炉的面包最香。"),EJob::Counter,6,68,3,22,10},
    {TEXT("可欣"),TEXT("咖啡师"),TEXT("今天值通宵，刚好还有热食。"),EJob::Counter,5,1,2,20,10},
    {TEXT("莫兰"),TEXT("商场店长"),TEXT("下班前还得清点一遍。"),EJob::Counter,6,140,5,8,12},
    {TEXT("安晴"),TEXT("站务员"),TEXT("请保管好随身行李。"),EJob::Counter,5,2,8,5,12},
    {TEXT("诺拉"),TEXT("急诊医师"),TEXT("先止血，别急着跑。"),EJob::Medic,4,39,68,19,12},
    {TEXT("白芷"),TEXT("巡诊医师"),TEXT("我这里有急救用品。"),EJob::Medic,6,1,3,21,10},
    {TEXT("宁医生"),TEXT("门诊医师"),TEXT("注意保暖，别淋太久的雨。"),EJob::Medic,5,39,9,7,12},
    {TEXT("蓝师傅"),TEXT("夜班司机"),TEXT("车停稳了我才好加油。"),EJob::Driver,6,1,2,18,12},
    {TEXT("秦师傅"),TEXT("货车司机"),TEXT("货场在海港中心那头。"),EJob::Driver,5,8,140,6,12},
    {TEXT("周巡"),TEXT("巡警"),TEXT("有情况请告诉我。"),EJob::Police,9,1,3,18,12},
    {TEXT("林卫"),TEXT("驻岛军人"),TEXT("给救护车留出通道。"),EJob::Police,9,39,68,21,10},
    {TEXT("顾队"),TEXT("警长"),TEXT("遇到危险先找掩护。"),EJob::Police,9,140,2,6,15},
    {TEXT("阿凯"),TEXT("街头客"),TEXT("有人在跟着我吗？"),EJob::Thief,8,2,1,21,7},
    {TEXT("老李"),TEXT("掮客"),TEXT("我只是在等人。"),EJob::Thief,4,68,8,15,10},
    {TEXT("阿杰"),TEXT("游民"),TEXT("别盯着我的手。"),EJob::Thief,6,140,4,9,9},
    {TEXT("戴维"),TEXT("陌生人"),TEXT("这条街晚上不太平。"),EJob::Thief,8,39,68,18,10}
};
static constexpr int Hubs[]={1,2,3,4,5,6,7,8,9,39,68,140};
static constexpr int Count=UE_ARRAY_COUNT(Posts),Size=800*600;
static int Hub(int Door){for(int I=0;I<12;++I)if(Hubs[I]==Door)return I;return -1;}
static FVector2D Point(int K){return FVector2D(176050+(K%800)*100,45050+(K/800)*100);}
static int Cell(FVector X){return FMath::FloorToInt(X.X/100)-1760+800*(FMath::FloorToInt(X.Y/100)-450);}
// Depart early enough to walk from the home hub. One service trip per shift.
struct FAgenda
{
    int Goal;
    int Cycle;
    bool Duty;
    bool Away;
};
static FAgenda Agenda(int I,double Now,const TArray<FVector>& Doors)
{
    const auto& A=Posts[I];
    const double Commute=FVector::Dist2D(Doors[A.Home],Doors[A.Work])*24./172.;
    const double Lead=FMath::Clamp(Commute*1.45+300+I*31,450.,8000.);
    int Day=FMath::FloorToInt((Now-A.Start*3600.+Lead)/86400.);
    double Elapsed=Now-(Day*86400.+A.Start*3600.);
    bool Weekend=(Day%7+7)%7>=5;
    if(Weekend&&(I==1||I==4||I==11))
    {
        const double Hour=FMath::Fmod(Now,86400.)/3600.;
        return {Hour>=11&&Hour<14?A.Errand:A.Home,Day,false,Hour>=11&&Hour<14};
    }
    if(Elapsed>=A.Hours*3600.)return {A.Home,Day,false,false};
    const double Out=3600.*A.Hours*(.28+.055*(I%6));
    const double Visit=FMath::Clamp(FVector::Dist2D(Doors[A.Work],Doors[A.Errand])*.25+720,1800.,A.Hours*1450.);
    return {Elapsed>=Out&&Elapsed<Out+Visit?A.Errand:A.Work,Day,Elapsed>=0,true};
}
static const TCHAR* Assignment(int I)
{
    static const TCHAR* Tasks[]={
        TEXT("采集中庭环境声"),TEXT("给学生上美术课"),TEXT("检修通勤车辆"),TEXT("赶夜校晚课"),
        TEXT("核对市民档案"),TEXT("给花市补苗"),TEXT("清点进港货箱"),TEXT("送夜班换洗衣物"),
        TEXT("准备早班面包"),TEXT("给夜班送热食"),TEXT("盘点货架"),TEXT("核对班车时刻"),
        TEXT("夜间急诊值班"),TEXT("巡诊补充绷带"),TEXT("门诊换班"),TEXT("给车队补油"),
        TEXT("运送商场补货"),TEXT("巡查黄莺大道"),TEXT("守卫医院通道"),TEXT("检查商场出入口"),
        TEXT("寻访旧票卖家"),TEXT("在面包店等买家"),TEXT("去商场收旧票"),TEXT("寻找末班船票")};
    static_assert(UE_ARRAY_COUNT(Tasks)==Count);
    return Tasks[I];
}

static FString Label(const FLanwan& L,int I)
{
    if(I>=Count)return TEXT("同行   /   ")+L.Resident(I);
    return FString(Posts[I].Name)+TEXT("   /   ")+Posts[I].Title;
}
}

void FLanwan::OpenStreet()
{
    using namespace Quay;
    const FString Root=FPaths::ProjectContentDir()/TEXT("RidgeData/Lanwan");
    if(!FFileHelper::LoadFileToArray(StreetGrid,*(Root/TEXT("Street.bin")))||StreetGrid.Num()!=12*(Size+8)||
       !ResidentPose::Load(Moves,ClipStart,ClipCount)){Blocked=true;return;}
    TArray<uint8> CabinBytes;
    if(!FFileHelper::LoadFileToArray(CabinBytes,*(FPaths::ProjectContentDir()/TEXT("RidgeData/Citizens/Cabin.bin")))||
       CabinBytes.Num()!=12+2*IslandActions::Samples*ResidentPose::Width*4)
    {Blocked=true;UE_LOG(LogTemp,Error,TEXT("Missing or invalid Cabin.bin"));return;}
    int32 Header[3];
    FMemory::Memcpy(Header,CabinBytes.GetData(),12);
    if(Header[0]!=14001||Header[1]!=IslandActions::Samples||Header[2]!=ResidentPose::Models){Blocked=true;return;}
    Cabin.SetNumUninitialized(2*IslandActions::Samples*ResidentPose::Width);
    FMemory::Memcpy(Cabin.GetData(),CabinBytes.GetData()+12,Cabin.Num()*4);
    // Prepare once before any actor holds a pointer to Moves. Keep the
    // original frame numbers for footfalls, stride lengths and other clips.
    for(int Clip:{int(ResidentPose::Walk),int(ResidentPose::Run)})
    {
        constexpr int Width=ResidentPose::Width;
        const int N=ClipCount[Clip];
        GaitStart[Clip-ResidentPose::Walk]=Moves.Num()/Width;
        const int Offset=Moves.AddUninitialized(N*(GaitSlices-1)*Width);
        for(int I=0;I<N;++I)
        {
            const float* A=Moves.GetData()+(ClipStart[Clip]+I)*Width;
            const float* B=Moves.GetData()+(ClipStart[Clip]+(I+1)%N)*Width;
            for(int Slice=1;Slice<GaitSlices;++Slice)
            {
                const float Alpha=float(Slice)/GaitSlices;
                float* Out=Moves.GetData()+Offset+(I*(GaitSlices-1)+Slice-1)*Width;
                for(int J=0;J<Width;++J)Out[J]=A[J]+(B[J]-A[J])*Alpha;
            }
        }
    }
    if(!ResidentPose::AppendStyles(Moves,StyleStart,StyleLength))
    {
        FMemory::Memzero(StyleLength,sizeof(StyleLength));
        UE_LOG(LogTemp,Warning,TEXT("Missing resident movement styles, using base clips"));
    }
    for(int I=0;I<12;++I)
    {
        int Door=0,SeedCell=0;
        const uint8* Block=StreetGrid.GetData()+I*(Size+8);
        FMemory::Memcpy(&Door,Block,4);
        FMemory::Memcpy(&SeedCell,Block+4,4);
        if(Door!=Hubs[I]||!Doors.IsValidIndex(Door)||SeedCell<0||SeedCell>=Size||Block[8+SeedCell]!=5)
        {Blocked=true;return;}
    }
    if(World.Town.Num()<Count+World.Agents)
    {
        auto Add=[&](const FString& Skin,int Door)
        {
            auto& C=World.Town.AddDefaulted_GetRef();
            C.Skin=Skin;C.Stop=Door;C.Target=Door;C.Wallet=45;
            C.Until=World.Time+((World.Town.Num()*137)%600);
        };
        for(int I=World.Town.Num();I<Count;++I)
        {
            Add(FString::Printf(TEXT("Q%02d"),I),Agenda(I,World.Time,Doors).Goal);
        }
        TArray<FString> Pool;
        for(const auto& Candidate:World.Peers)
            if(Candidate.Id!=Id&&Names.Contains(Candidate.Id)&&!World.Fallen.Contains(Candidate.Id)&&
                !World.Town.ContainsByPredicate([&](const auto& Existing){return Existing.Skin==Candidate.Id;}))Pool.AddUnique(Candidate.Id);
        FRandomStream Select(World.Edition);
        for(int J=World.Town.Num()-Count;J<World.Agents&&!Pool.IsEmpty();++J)
        {
            int Chosen=Select.RandRange(0,Pool.Num()-1);
            Add(Pool[Chosen],Hubs[J%12]);
            Pool.RemoveAtSwap(Chosen);
        }
    }
    if(World.Town.Num()!=Count+World.Agents){Blocked=true;return;}
    Street.Reset();FocusTown=-1;
    Street.SetNum(World.Town.Num());
    TSet<FString> Used;
    for(int I=0;I<Street.Num();++I)
    {
        auto& C=World.Town[I];auto& S=Street[I];
        if(I<Count)C.Skin=FString::Printf(TEXT("Q%02d"),I);
        const bool LocalPeer=World.PeerHomes.IsValidIndex(I-Count);
        if(C.Feet.ContainsNaN()||(!LocalPeer&&(Hub(C.Stop)<0||Hub(C.Target)<0))||(I>=Count&&!Names.Contains(C.Skin))||Used.Contains(C.Skin)){Blocked=true;return;}
        Used.Add(C.Skin);
        if(I>=Count)
        {
            S.Peer=World.Peers.IndexOfByPredicate([&](const auto& Peer){return Peer.Id==C.Skin;});
            if(S.Peer<0){Blocked=true;return;}
            auto& Peer=World.Peers[S.Peer];Peer.From=C.Stop;Peer.To=C.Target==C.Stop?0:C.Target;
        }
        S.Phase=I*.371f;
        if(!C.Feet.IsZero())continue;
        const int Base=Hub(C.Stop)*(Size+8);
        int K;FMemory::Memcpy(&K,StreetGrid.GetData()+Base+4,4);
        for(int N=0;N<128;++N)
        {
            int Try=K+((N*7+I*3)%19-9)+800*((N/5+I*7)%19-9);
            if(Try<0||Try>=Size||!StreetGrid[Base+8+Try])continue;
            FVector At(Point(Try),Doors[C.Stop].Z);
            if(World.Town.ContainsByPredicate([&](auto& Other){return FVector::Dist2D(At,Other.Feet)<235;}))continue;
            C.Feet=At;break;
        }
        if(C.Feet.IsZero())C.Feet=FVector(Point(K),Doors[C.Stop].Z);
    }
    UE_LOG(LogTemp,Display,TEXT("CITY_READY residents=%d peers=%d"),Count,Street.Num()-Count);
}
static FString ResidentFallCue(int Key,int Art)
{
    return FString::Printf(TEXT("ResidentFall%s%d"),ResidentPose::Model(Art)==3?TEXT("M"):TEXT("F"),1+Key%3);
}
int FLanwan::FallFrame(ARidgePawn& P,int Key,int Art,FVector Feet)
{
    const double Stamp=World.FatalAt.FindRef(Key);
    const double Age=FMath::Max(0.,(World.Time-Stamp)/24.);
    const double* Played=LastDeathSound.Find(Key);
    // Adventurers share the fall animation but already have OperatorVoice.
    const bool Adventurer=Key>=Quay::Count&&World.Town.IsValidIndex(Key);
    if(!Adventurer&&Age<.35&&(!Played||*Played!=Stamp))
    {
        LastDeathSound.Add(Key,Stamp);
        CueAt(P,ResidentFallCue(Key,Art),Feet+FVector(0,0,119),.74f);
    }
    return ClipStart[ResidentPose::Dead]+FMath::Min(ClipCount[ResidentPose::Dead]-1,int(Age*30));
}
static FAdventurerPose OperatorPose(const FLanWorld& WorldState,const FIslandRun& Run,
    FLanStreet& Body,double Distance,bool Talking,bool Resting,bool Aiming)
{
    int32 Equipped=INDEX_NONE;
    if(Run.Kit.Equipped)for(const auto& Item:Run.Kit.Bag)
    {
        if(Item.Id!=Run.Kit.Equipped)continue;
        const int32 Code=Lan::Code(WorldState,Item);
        if(Code<0&&RidgeArmory().IsValidIndex(-(Code+1)))Equipped=-(Code+1);
        else if(Item.Kind==4)Equipped=1;
        else if(Item.Kind==6)Equipped=0;
        break;
    }
    const auto* Gun=Equipped>=0?&RidgeArmory()[Equipped]:nullptr;
    return Body.Playback.Sample(WorldState.Time,Body.Phase,Equipped,Gun?Gun->Group:-1,
        Gun?FRidgeHeritage::GripKey(Gun->Key):NAME_None,Distance,Body.Running,Talking,Resting,Aiming);
}

void FLanwan::TownTick(ARidgePawn& P,float Dt)
{
    using namespace Quay;
    auto* Island=P.Island.Get();if(!Island||Street.IsEmpty())return;
    OperatorTick(P);
    const FVector Here=P.GetActorLocation(),Look=P.GetControlRotation().Vector();
    const double Now=World.Time;
    const FVector Lift(0,0,90);
    FCollisionQueryParams Query(NAME_None,false,&P);
    for(auto& Space:PersonalSpace)if(Space.Value.IsValid())Query.AddIgnoredComponent(Space.Value.Get());
    UWorld* Scene=P.GetWorld();
    FocusTown=-1;
    int SearchBudget=AdvancePeerSearches();
    double Best=.92;
    bool Loaded=false,LoadedOperator=false;
    auto Floor=[&](FVector& At)
    {
        FHitResult H;
        if(!Scene->LineTraceSingleByChannel(H,At+Lift,At-Lift,ECC_Pawn,Query)||H.ImpactNormal.Z<.72||
           ARidgeIsland::VehicleRoof(H))return false;
        At.Z=H.ImpactPoint.Z+1.5;return true;
    };
    for(int I=0;I<Street.Num();++I)
    {
        auto& C=World.Town[I];auto& S=Street[I];
        const bool Regional=I>=Count;
        if(Regional&&World.Driver==C.Skin&&World.Driver!=Id&&
           FVector::DistSquared2D(Here,World.CarPos)<FMath::Square(11000.))
        {
            const FVector Seat=World.CarPos+FRotator(0,World.Yaw,0).RotateVector(FVector(10,-38,1));
            S.Phase+=Dt;
            Island->ShowOperator(S.Performer,C.Skin,Seat,World.Yaw,FAdventurerPose::Driver(S.Phase),true);
            continue;
        }
        if(Regional&&(World.Sortie(C.Skin).Exited||World.Sortie(C.Skin).Dead||World.Driver==C.Skin))
        {
            if(S.Performer)Island->StreetPose(S.Performer,FString(),C.Feet,0,nullptr,0,false);
            continue;
        }
        float StepSeconds=Dt;
        if(Regional&&FVector::DistSquared2D(Here,C.Feet)>FMath::Square(CharacterRange::Adventurer.Cm(false))&&!S.Performer)
        {
            S.AwayAge+=Dt;
            if(S.AwayAge<.34f+.013f*(I%13))continue;
            StepSeconds=FMath::Min(.6f,S.AwayAge);
        }
        S.AwayAge=0;
        const auto Job=I<Count?Posts[I].Job:EJob::Courier;
        // Adventurers keep their own rules. Residents never blink out.
        auto Drop=[&]()
        {
            if(!S.Performer)return;
            if(Regional)Island->StreetPose(S.Performer,FString(),C.Feet,0,nullptr,0,false);
            else Leave(P,I,S.Performer,C.Feet,C.Facing,World.Community.Outfit(I,I),I);
        };
        if(!Regional&&(Guests.Contains(I)||World.Community.Away(I,Now))){Drop();continue;}
        auto Plan=I<Count?Agenda(I,Now,Doors):FAgenda{0,0,true,true};
        if(I<Count&&World.Community.Bound)
        {
            int Who=World.Community.Index(I);
            if(Who>=0)
            {
                auto& Person=World.Community.People[Who];
                C.Wallet=Person.Cash;
                if(!Person.OnShift&&!Person.AtWork(World.Community.Minute))
                    Plan={Hub(Person.Home)>=0?Person.Home:Posts[I].Home,Plan.Cycle,false,false};
            }
        }
        const bool Duty=Plan.Duty;
        const double D=FVector::Dist2D(Here,C.Feet);
        if(World.Injuries.FindRef(I)>=100)
        {
            if(!Regional){Lay(P,I,S.Performer,C.Feet,C.Facing,World.Community.Outfit(I,I),I);continue;}
            if(D<CharacterRange::Fallen.Cm(S.Performer.IsValid())&&Now-World.FatalAt.FindRef(I)<BodyDuration(I))
                Island->ShowOperator(S.Performer,C.Skin,C.Feet,C.Facing,
                    FAdventurerPose::Fallen(FMath::Max(0.,(Now-World.FatalAt.FindRef(I))/24.)),true);
            else if(S.Performer)Island->StreetPose(S.Performer,FString(),C.Feet,0,nullptr,0,false);
            continue;
        }
        const bool Flee=Fear.FindRef(I)>Now;
        const bool Talking=S.ChatUntil>Now&&!Flee;
        auto* Peer=S.Peer>=0?&World.Peers[S.Peer]:nullptr;
        if(C.Day!=int(Now/86400)){C.Day=int(Now/86400);C.Stock=Job==EJob::Medic?6:12;}
        bool Danger=(World.Site&&FVector::Dist2D(World.Suspect,C.Feet)<1900)||(World.WantedUntil>Now&&FVector::Dist2D(World.LastCrime,C.Feet)<2600);
        Danger|=Fear.FindRef(I)>Now;
        if(Danger&&Job!=EJob::Police&&Job!=EJob::Thief)C.Alarm=Now+200;
        S.Running=C.Alarm>Now||Flee;
        if(!Talking&&!Regional)
        {
            if(Flee)
            {
                if(C.Target==C.Stop)
                {
                    const FVector Away=(C.Feet-Threat.FindRef(I)).GetSafeNormal2D();
                    double Score=-2;
                    for(int HubId:Hubs)if(HubId!=C.Stop)
                    {
                        const double Alignment=Away|(Doors[HubId]-C.Feet).GetSafeNormal2D();
                        if(Alignment>Score){Score=Alignment;C.Target=HubId;}
                    }
                }
            }
            else if(Job==EJob::Police&&Duty&&World.Site&&Hub(World.Site)>=0)
            {
                C.Target=World.Site;S.Running=true;
                if(FVector::Dist2D(C.Feet,World.Suspect)<450&&!Scene->LineTraceTestByChannel(C.Feet+Lift,World.Suspect+Lift,ECC_Visibility,Query))
                    World.Dispatch=FMath::Min(World.Dispatch,Now+90);
            }
            else if(S.Running&&!Peer)C.Target=C.Stop==Posts[I].Home?Posts[I].Errand:Posts[I].Home;
            else if(!Peer)
            {
                if(C.Target!=Plan.Goal)
                {
                    if(C.Target!=C.Stop&&C.Stop==Plan.Goal)C.Stop=C.Target;
                    C.Target=Plan.Goal;S.PlanAt=0;
                }
                if(Duty&&C.Stop==Posts[I].Work&&C.Target==C.Stop&&C.Paid<Plan.Cycle)
                {
                    if(!World.Community.Bound)C.Wallet+=35;
                    C.Paid=Plan.Cycle;C.Served=0;
                    if(Job==EJob::Medic||Job==EJob::Counter)C.Stock=Job==EJob::Medic?6:12;
                }
            }
            else if(Now>=C.Until&&C.Target==C.Stop)
            {
                if(Peer)
                {
                    AskResident(P,I);
                }
            }
        }
        const bool OnSite=!Peer&&Duty&&C.Stop==C.Target&&C.Stop==Posts[I].Errand&&!S.Running;
        if(OnSite&&!Talking&&C.Finished<Plan.Cycle)
        {
            C.Served+=Dt*24.;
            if(C.Served>=240+I*7)
            {
                C.Finished=Plan.Cycle;
                if(!World.Community.Bound)C.Wallet+=8;
                if(Job==EJob::Counter||Job==EJob::Medic)C.Stock=FMath::Min(16,C.Stock+3);
                if(Job==EJob::Driver)World.Orders=FMath::Min(8,World.Orders+1);
                if(I==6||I==10)World.Stock=FMath::Min(16,World.Stock+2);
            }
        }
        S.Walking=false;
        if(!Regional&&S.WalkingTo!=C.Target)
        {
            S.WalkingTo=C.Target;S.ProgressAt=C.Feet;S.Jam=0.;S.PlanAt=0.;
            S.Beat=FVector::ZeroVector;S.BeatAt=0.;
            PassUntil.Remove(I);Passing.Remove(I);StreetDetours.Remove(I);
        }
        if(Peer&&VisitUntil.FindRef(I)>Now&&!Danger)
        {
            if(S.Performer)Island->StreetPose(S.Performer,FString(),C.Feet,0,nullptr,0,false);
            continue;
        }
        if(!Peer&&!Plan.Away&&!S.Running&&!Talking&&C.Stop==Posts[I].Home&&C.Stop==C.Target){Drop();continue;}
        const auto& ViewBand=Regional?CharacterRange::Adventurer:CharacterRange::Street;
        const bool RetainBody=S.Performer&&D>ViewBand.Cm(true)&&Island->RecentlyVisible(S.Performer);
        bool Near=D<=ViewBand.Cm(S.Performer.IsValid(),RetainBody);
        const bool OnBridge=Regional&&!S.Performer&&PeerBridgeFloor(C.Feet);
        if(!OnBridge&&(!Near||(Regional&&!S.Performer)))
        {
            const double Terrain=Island->Elevation(C.Feet.X*.01,C.Feet.Y*.01)*100.+2.;
            // The height field is the river bed under small footbridges
            // and piers. Hold the last bank height off screen. Resolve
            // the deck against the loaded collision before showing anyone.
            if(!Regional||Terrain>=0.||C.Feet.Z<0.)C.Feet.Z=Terrain;
            if(Regional&&Near&&Terrain<120.)
            {
                const int X=FMath::FloorToInt(C.Feet.X*.01)+1024,Y=FMath::FloorToInt(C.Feet.Y*.01)+1024;
                const int Cell=Y*Lan::N+X;
                if(X>=0&&X<Lan::N&&Cost&&Cost->IsValidIndex(Cell)&&Roof.IsValidIndex(Cell)&&!Roof[Cell]&&
                    ((*Cost)[Cell]==1||(*Cost)[Cell]==2))
                {
                    FHitResult Deck;
                    if(OnTheWay::Footing(Scene,FVector(C.Feet.X,C.Feet.Y,0.),1150.,6.,Query,Deck,false))
                        C.Feet.Z=Deck.ImpactPoint.Z+1.5;
                }
            }
        }
        if(Near&&!S.Performer&&!Floor(C.Feet))
        {
            if(!OnBridge)C.Feet.Z=Island->Elevation(C.Feet.X*.01,C.Feet.Y*.01)*100+2;
            if(!Floor(C.Feet))
            {
                if(!Regional)continue;
                // A bridge deck can be above the terrain and an unloaded
                // tile can have no collision yet. Keep the grid simulation
                // alive, and wait for a valid foot contact before drawing.
                FHitResult Surface;
                if(OnTheWay::Footing(Scene,C.Feet,245.,125.,Query,Surface,true)&&Surface.ImpactPoint.Z>= -6.)
                    C.Feet.Z=Surface.ImpactPoint.Z+1.5;
                else Near=false;
            }
        }
        const FVector StartFeet=C.Feet;
        if(Regional)
        {
            if(!S.Performer&&C.Feet.Z< -6.)Near=false;
            if(!Talking&&ChooseAction(P,I,StepSeconds,Near&&D<5500.,Flee,Query))StepPeer(P,I,StepSeconds,Near,Flee,SearchBudget,Query);
            const auto& CurrentRun=World.Sortie(C.Skin);
            if(CurrentRun.Dead||CurrentRun.Exited){Drop();continue;}
            if(!Near&&!S.Performer)continue;
        }
        else if(!Talking&&C.Target!=C.Stop&&Now>=S.PlanAt)
        {
            int K=Cell(C.Feet);
            if(K<0||K>=Size||Hub(C.Target)<0)continue;
            const int Dir=StreetGrid[Hub(C.Target)*(Size+8)+8+K];
            if(Dir<=0)
            {
                // Pushed off the street grid. Step back onto the nearest open cell.
                int Open=-1,Range=26*26;
                for(int Y=-25;Y<=25;++Y)for(int X=-25;X<=25;++X)
                {
                    const int At=K+X+Y*800;
                    if(At<0||At>=Size||K%800+X<0||K%800+X>=800||X*X+Y*Y>=Range)continue;
                    if(StreetGrid[Hub(C.Target)*(Size+8)+8+At]>0){Range=X*X+Y*Y;Open=At;}
                }
                if(Open>=0)
                {
                    FVector Next=C.Feet+(FVector(Point(Open),C.Feet.Z)-C.Feet).GetClampedToMaxSize2D(150.*FMath::Min(Dt,.05f));
                    if(!Near||(Floor(Next)&&FMath::Abs(Next.Z-C.Feet.Z)<38.&&
                       PedestrianSpace(*this,I,Next,&C.Feet)&&
                       !Scene->SweepTestByChannel(C.Feet+Lift,Next+Lift,FQuat::Identity,ECC_Pawn,FCollisionShape::MakeCapsule(24,78),Query)))
                    {
                        C.Facing=FMath::FixedTurn(C.Facing,(Next-C.Feet).Rotation().Yaw,Dt*330);
                        C.Feet=Next;S.Walking=true;
                    }
                }
            }
            if(Dir==5||FVector2D::Distance(Point(K),FVector2D(Doors[C.Target]))<250)
            {
                C.Stop=C.Target;C.Until=Now+(Peer?480:900+I*65);
                if(Peer)
                {
                    Peer->From=C.Stop;Peer->To=0;Peer->Arrive=Now;
                    C.Until=Now+48;
                }

            }
            else if(Dir>0&&Dir<=9)
            {
                FVector2D NextPoint=Point(K+(Dir-1)%3-1+800*((Dir-1)/3-1));
                if(Near&&S.Jam>2.4&&!StreetDetours.Contains(I))
                {
                    // Look some way down the old route and plan there on the current grid.
                    int Ahead=K;
                    for(int Step=0;Step<64;++Step)
                    {
                        const int D8=StreetGrid[Hub(C.Target)*(Size+8)+8+Ahead];
                        if(D8<=0||D8==5||D8>9)break;
                        Ahead+=(D8-1)%3-1+800*((D8-1)/3-1);
                    }
                    S.Jam=0.;
                    auto& Alternative=StreetDetours.Add(I);
                    Alternative.To=Ahead;
                    OnTheWay::Route(*this,Alternative,FVector2D(C.Feet),Point(Ahead),SearchBudget);
                }
                if(auto* Bypass=StreetDetours.Find(I))
                {
                    if(Bypass->Search.IsValid())
                    {
                        OnTheWay::Route(*this,*Bypass,FVector2D(C.Feet),Point(Bypass->To),SearchBudget);
                        if(Bypass->Search.IsValid())continue;
                    }
                    while(Bypass->Laps<Bypass->Walk.Num()&&(Bypass->Walk[Bypass->Laps]-FVector2D(C.Feet)).Size()<70.)++Bypass->Laps;
                    if(Bypass->Walk.IsValidIndex(Bypass->Laps)&&S.Jam<2.4)NextPoint=Bypass->Walk[Bypass->Laps];
                    else StreetDetours.Remove(I);
                }
                // Each resident aims at an individual point inside the next open square.
                const double Bias=(FMath::Frac(.61803398875*(I+1))-.5)*68.;
                NextPoint+=FVector2D(Bias,(I%2?1.:-1.)*Bias*.72);
                FVector Delta=Escape(I,C.Feet,FVector(NextPoint,C.Feet.Z))-C.Feet;
                const double Speed=(S.Running?335.:172.)*(.89+.007*((I*67+World.Seed%19)%33));
                const FVector Forward=Delta.GetSafeNormal2D();
                const bool PassingNow=Near&&PassUntil.FindRef(I)>Now;
                const bool Split=PassingNow||(Near&&LanePressure(*this,C.Feet,Forward,I)>=2);
                FVector Next=C.Feet+Delta.GetClampedToMaxSize(Speed*FMath::Min(Dt,.05f));
                bool Can=true;
                if(Near)
                {
                    Can=Floor(Next)&&FMath::Abs(Next.Z-C.Feet.Z)<38&&
                        (!Scene->SweepTestByChannel(C.Feet+Lift,Next+Lift,FQuat::Identity,ECC_Pawn,FCollisionShape::MakeCapsule(24,78),Query));
                    if(FVector::Dist2D(Next,Here)<65&&FVector::Dist2D(Next,Here)<D&&FMath::Abs(Here.Z-Next.Z)<180)Can=false;
                }
                if(Can||(Near&&S.Jam>.24))
                {
                    auto Clear=[&](const FVector& PointToTry)
                    {
                        for(const auto& Other:World.Town)
                        {
                            if(&Other==&C||FMath::Abs(Other.Feet.Z-PointToTry.Z)>160)continue;
                            double Gap=FVector::DistSquared2D(Other.Feet,PointToTry);
                            if(Gap<110.*110.&&Gap<FVector::DistSquared2D(Other.Feet,C.Feet))return false;
                        }
                        return !Near||PedestrianSpace(*this,I,PointToTry,&C.Feet);
                    };
                    if(!Can||Split||!Clear(Next))
                    {
                        Can=false;
                        FVector Side=PassingNow?Passing.FindRef(I):FVector(-Delta.Y,Delta.X,0).GetSafeNormal();
                        for(int Sign:{(I%2?1:-1),(I%2?-1:1)})
                        {
                            if(PassingNow&&Sign<0)continue;
                            FVector StepAside=C.Feet+(Side*Sign+Forward*.92).GetSafeNormal2D()*Speed*FMath::Min(Dt,.05f);
                            int At=Cell(StepAside);
                            if(At<0||At>=Size||!StreetGrid[Hub(C.Target)*(Size+8)+8+At]||!Clear(StepAside))continue;
                            if(Near&&(!Floor(StepAside)||FMath::Abs(StepAside.Z-C.Feet.Z)>38||FVector::Dist2D(StepAside,Here)<65||
                                Scene->SweepTestByChannel(C.Feet+Lift,StepAside+Lift,FQuat::Identity,ECC_Pawn,FCollisionShape::MakeCapsule(24,78),Query)))continue;
                            if(!PassingNow)
                            {
                                Passing.Add(I,Side*Sign);
                                PassUntil.Add(I,Now+11+I%7);
                            }
                            Next=StepAside;Can=true;break;
                        }
                    }
                }
                if(Can)
                {
                    // At a cell boundary the preferred passing side can
                    // reverse. Turn before taking a step back across it.
                    const double WalkHeading=(Next-C.Feet).Rotation().Yaw;
                    C.Facing=FMath::FixedTurn(C.Facing,WalkHeading,Dt*330);
                    if(!Near||FMath::Abs(FMath::FindDeltaAngleDegrees(double(C.Facing),WalkHeading))<75.)
                    {
                        S.Walking=FVector::DistSquared2D(C.Feet,Next)>.04;
                        C.Feet=Next;
                    }
                }
                if(!Can||FVector::DistSquared2D(S.ProgressAt,C.Feet)<90.*90.)S.Jam+=Dt;
                else {S.Jam=0.;S.ProgressAt=C.Feet;}
                if(!Can&&S.Jam<=.4)S.PlanAt=Now+1.5;
            }
        }
        // At a post outside, work the area: a few steps, a few tasks, back again.
        // Nobody stands on one spot for a twelve hour shift.
        else if(!Regional&&Near&&!Talking&&!Flee&&!Danger&&Hail.FindRef(I)<=Now&&C.Stop==C.Target&&Hub(C.Stop)>=0&&
            FVector::DistSquared2D(C.Feet,Here)>210.*210.)
        {
            if(Now>=S.BeatAt)
            {
                const uint32 Mix=HashCombineFast(uint32(Now/60.),uint32(I*7919+World.Seed));
                S.BeatAt=Now+190.+double(Mix%330u);
                S.Beat=FVector::ZeroVector;
                for(int Try=0;Try<12;++Try)
                {
                    const FVector Spot=Doors[C.Stop]+FRotator(0,double((Mix>>5)%360u)+Try*77.,0).Vector()*(330.+double((Mix+Try*131u)%620u));
                    const int At=Cell(Spot);
                    if(At<0||At>=Size||!StreetGrid[Hub(C.Stop)*(Size+8)+8+At])continue;
                    S.Beat=FVector(Spot.X,Spot.Y,C.Feet.Z);break;
                }
            }
            if(!S.Beat.IsZero()&&FVector::DistSquared2D(S.Beat,C.Feet)>30.*30.)
            {
                const FVector Dir=(S.Beat-C.Feet).GetSafeNormal2D();
                for(double Angle:{0.,40.,-40.,80.,-80.})
                {
                    FVector Next=C.Feet+Dir.RotateAngleAxis(I%2?Angle:-Angle,FVector::UpVector)*(128.+I%5*7.)*FMath::Min(Dt,.05f);
                    if(!Floor(Next)||FMath::Abs(Next.Z-C.Feet.Z)>36.||!PedestrianSpace(*this,I,Next,&C.Feet)||
                       Scene->SweepTestByChannel(C.Feet+Lift,Next+Lift,FQuat::Identity,ECC_Pawn,FCollisionShape::MakeCapsule(24,78),Query))continue;
                    C.Facing=FMath::FixedTurn(C.Facing,(Next-C.Feet).Rotation().Yaw,Dt*260);
                    C.Feet=Next;S.Walking=true;break;
                }
                if(!S.Walking)S.Beat=FVector::ZeroVector;
            }
        }
        if(!Near||C.Skin==Id){Drop();continue;}
        const FString Art=Regional?C.Skin:World.Community.Outfit(I,I);
        bool Visible=D<1950||((C.Feet-Here).GetSafeNormal2D()|Look)>-.12||Island->RecentlyVisible(S.Performer);
        if(!S.Performer)
        {
            if(Regional)
            {
                // The waist can be behind a bank even when the head is
                // visible. Prepare a nearby body before the player rounds
                // the corner, separately from the resident loading budget.
                if(LoadedOperator)continue;
                LoadedOperator=true;
            }
            else
            {
                if(Loaded||!Enter(P,I,S.Performer,C.Feet,C.Facing,C.Feet,Art,I))continue;
                Loaded=true;
            }
        }
        if(D<320&&FMath::Abs(Here.Z-C.Feet.Z)<180)
        {
            const FVector Eye=P.Eye->GetComponentLocation();
            const FVector Aim=C.Feet+FVector(0,0,135);
            double Dot=(Aim-Eye).GetSafeNormal()|Look;
            if(Dot>Best&&!Scene->LineTraceTestByChannel(Eye,Aim,ECC_Visibility,Query))
            {Best=Dot;FocusTown=I;}
        }
        if(Talking)C.Facing=FMath::FixedTurn(C.Facing,(Here-C.Feet).Rotation().Yaw,Dt*320);
        S.Phase+=Dt;S.DisplayAt-=Dt;
        bool Refresh=S.DisplayAt<=0&&Visible;
        if(Refresh)S.DisplayAt=D>7600?.125f:D>4500?.085f:S.Running||D<1500?.023f:D<2500?.04f:.07f;
        if(Regional)
        {
            const auto& Trip=World.Sortie(C.Skin);
            const double Walked=FVector::Dist2D(StartFeet,C.Feet);
            const auto Pose=OperatorPose(World,Trip,S,Walked,Talking,Trip.Pause>Now&&!Flee,Cover.FindRef(I)>Now);
            // Only the footstep sound uses the shared event clock.
            const int Gait=Walked>.01?(S.Running?ResidentPose::Run:ResidentPose::Walk):ResidentPose::Idle;
            StepSound(P,I,C.Feet,Gait,ClipStart[Gait]+int(FMath::Frac(S.Playback.Stride)*ClipCount[Gait]));
            Island->ShowOperator(S.Performer,C.Skin,HitPose(I,C.Feet,C.Facing,Scene->GetTimeSeconds()),C.Facing,Pose,Refresh);
            continue;
        }
        int A=Talking?ResidentPose::Idle:S.Walking?(S.Running?2:1):OnSite&&C.Finished<Plan.Cycle?3:0;
        if(!Talking&&!S.Walking&&Duty)
        {
            int Beat=(int(S.Phase*30)+I*137)%540;
            if(I==2&&Beat<ClipCount[ResidentPose::Repair])A=ResidentPose::Repair;
            else if((I==5||I==6)&&Beat<ClipCount[ResidentPose::SquatCycle])A=ResidentPose::SquatCycle;
            else if(Job==EJob::Counter||Job==EJob::Medic)A=Beat<60?ResidentPose::Reach:Beat<85?ResidentPose::Pickup:ResidentPose::Idle;
        }
        if(Cover.FindRef(I)>Now)A=9;
        else if(!Flee&&Hail.FindRef(I)>Now&&!S.Walking)A=ResidentPose::Talk;
        int Tick=int(S.Phase*30);
        if(A==ResidentPose::Repair||A==ResidentPose::SquatCycle||A==ResidentPose::Reach)
            Tick=(Tick+I*137)%540;
        int Frame=ClipStart[A]+Tick%ClipCount[A];
        Frame=StrideFrame(P,I,World.Community.Index(I)>=0?World.Community.People[World.Community.Index(I)].Origin.Art:
            I,C.Feet,A,Frame);
        Island->StreetPose(S.Performer,Art,HitPose(I,C.Feet,C.Facing,Scene->GetTimeSeconds()),C.Facing,Moves.GetData(),Frame,Refresh);
    }
}
void FLanwan::Converse(ARidgePawn& P,FLanRunner& R,int I)
{
    using namespace Quay;
    if(!Street.IsValidIndex(I)||!World.Town.IsValidIndex(I))return;
    auto& C=World.Town[I];auto& S=Street[I];
    if(!S.Performer||FVector::Dist(P.GetActorLocation(),C.Feet)>360||
        P.GetWorld()->LineTraceTestByChannel(P.Eye->GetComponentLocation(),C.Feet+FVector(0,0,135),
            ECC_Visibility,FCollisionQueryParams(NAME_None,false,&P)))return;
    double Now=World.Time;
    bool Second=Now<S.ChatUntil;
    S.ChatUntil=Now+144;
    if(I>=Count)
    {
        const auto& Profile=World.Sortie(C.Skin);
        if(!Profile.Bonds.Contains(TEXT("@player"))&&GetTypeHash(C.Skin)%5==0&&World.Peers[S.Peer].Trust<1)
        {Say(TEXT("我现在还不想交换名片。"));return;}
        if(!Second){Say(TEXT("一起跑单吗？  再交谈一次交换名片"));return;}
        if(!Befriend(R,S.Peer))Say(TEXT("我们已经认识了。请保管好名片。"));
        return;
    }
    auto& A=Posts[I];
    if(C.Alarm>Now){Say(TEXT("快找掩护！"));return;}
    const auto Plan=Agenda(I,Now,Doors);
    if(!Plan.Duty||!World.Community.CanServe(I)){Say(Plan.Away?TEXT("还没到上班时间。"):TEXT("我下班了，明天再聊。"));return;}
    if(!Second)
    {
        Say(FString(A.Greeting)+TEXT("    /    ")+Assignment(I));return;
    }
    if(C.NextTrade>Now){Say(TEXT("稍等一下，我还在忙。"));return;}
    S.ChatUntil=Now+36;
    if(A.Job==EJob::Counter||A.Job==EJob::Medic||A.Job==EJob::Driver)
    {
        bool Fuel=A.Job==EJob::Driver;
        int Price=Fuel?20:Lan::Price(A.Job==EJob::Medic?5:1);
        if(C.Stock<=0){Say(TEXT("今天的货已售完"));return;}
        if(R.Cash<Price){Say(TEXT("现金不足"));return;}
        if(Fuel)
        {
            if(World.Fuel>=100||FVector::Dist(World.CarPos,C.Feet)>900||!World.Driver.IsEmpty()){Say(TEXT("请把车停在我旁边，油箱要有空位"));return;}
            World.Fuel=FMath::Min(100.f,World.Fuel+25);
            Motion.Hands.Play(IslandActions::EHands::Sign,1.27);
            Say(TEXT("已补充燃油"));
        }
        else
        {
            int K=A.Job==EJob::Medic?5:1;
            if(!R.Put({World.Serial+1,K})){Say(TEXT("背包空间不足"));return;}
            Motion.Hands.Play(IslandActions::EHands::Take,1.24,K);
            ++World.Serial;Say(TEXT("已收到   ")+Lan::Label(K));
        }
        R.Cash-=Price;C.Wallet+=Price;--C.Stock;
        World.Community.Trade(I,Price);
    }
    else if(A.Job==EJob::Police)Action(R,7);
    else if(A.Job==EJob::Thief)
    {
        if(R.Find(3)>=0&&C.Wallet>=35)
        {
            World.Community.Trade(I,-35);
            Motion.Hands.Play(IslandActions::EHands::Give,1.17,3);
            R.Bag.RemoveAt(R.Find(3));C.Wallet-=35;R.Cash+=35;Say(TEXT("旧渡票已转让   +35"));
        }
        else {Say(TEXT("我在收旧渡票。"));return;}
    }
    else
    {
        Navigate(FVector2D(Doors[A.Errand]),A.Errand);Mark=A.Errand;
        Say(TEXT("已标记   ")+Addresses[A.Errand]);
    }
    ++C.Trust;C.NextTrade=Now+600;
}
// The rifle trace already limits MaxRange to the first blocking surface.
bool FLanwan::CitizenHit(ARidgePawn& P,FVector Origin,FVector Forward,double MaxRange,float Travel,float Power,bool Melee)
{
    int Victim=INDEX_NONE;
    float Zone=1;
    bool ShoreTarget=false;
    auto Pick=[&](int Key,const FVector& Feet,bool CoastBody=false)
    {
        if(!CoastBody&&World.Injuries.FindRef(Key)>=100)return;
        double Along=(Feet+FVector(0,0,86)-Origin)|Forward;
        if(Along<-100||Along>MaxRange+100)return;
        for(int Part=0;Part<8;++Part)
        {
            FVector To=Feet+FVector(0,0,15+Part*21)-Origin;
            double T=Forward|To;
            double Radius=Part==7?12.:Part>=4?21.:16.;
            double Disc=Radius*Radius-(To.SizeSquared()-T*T);
            if(Disc<0||T<0)continue;
            double Edge=T-FMath::Sqrt(Disc);
            if(Edge<MaxRange)
            {
                MaxRange=FMath::Max(0.,Edge);
                Victim=Key;
                ShoreTarget=CoastBody;
                Zone=Part==7?4.f:Part>=5?1.f:Part==4?1.25f:.75f;
            }
        }
    };
    for(int J=0;J<Street.Num();++J)if(Street[J].Performer)Pick(J,World.Town[J].Feet);
    for(auto& Rider:Travellers)if(Rider.Figure)Pick(Rider.PersonKey(),Rider.Feet);
    for(int J=0;J<6;++J)if(!CabinFeet[J].IsZero())Pick(10000+J,CabinFeet[J]);
    if(Pursuit.OnFoot()&&Pursuit.Officers[0].Figure)Pick(10010,Pursuit.Officers[0].Feet);
    for(const auto& Unit:Units)for(int J=0;J<Unit.Crew;++J)
        if(Unit.OnFoot()&&Unit.Officers[J].Figure)Pick(Unit.FirstKey+J,Unit.Officers[J].Feet);
    for(int J:NearbyRooms)if(Rooms[J].Figure)Pick(20000+J,Rooms[J].Feet);
    for(int B:Bedrooms.Nearby)
    {
        const auto& Bed=Bedrooms.Beds[B];
        if(Bed.Figure)Pick(World.Community.Key(Bed.Index),Bed.Feet);
    }
    for(const auto& Person:Guests)if(Person.Value.Figure)Pick(Person.Key,Person.Value.Feet);
    for(const auto& Person:Traces)if(Person.Value.Figure)Pick(Person.Key,Person.Value.Feet);
    if(Bandit)Pick(10020,World.Suspect);
    // Keep the closest hit across both populations. The player trace
    // has already clipped MaxRange to the nearest solid surface.
    if(P.Island.IsValid()&&P.Island->Shores.Active()&&CoastLife.Conflict.VisitorName==Id)
    {
        for(const auto& Candidate:CoastLife.Conflict.Contacts)
        {
            const auto* CitizenRecord=World.Chronicle.Locals.Find(Candidate.Key);
            if(CitizenRecord&&CitizenRecord->HP>0&&CitizenRecord->ReturnAt<=World.Time)
                Pick(Candidate.Key,Candidate.Value.Feet,true);
        }
    }
    if(ShoreTarget)
        return ShoreImpact(P,Victim,Origin+Forward*MaxRange,Forward,
            Melee?55:P.Ballistics.Loss(Travel+MaxRange,Zone,Power),!Melee&&Zone==4);
    if(Victim==10020)
    {
        World.SuspectHP=FMath::Max(0,World.SuspectHP-(Melee?55:P.Ballistics.Loss(Travel+MaxRange,Zone,Power)));
        P.Confirm(Origin+Forward*MaxRange,Forward,!Melee&&Zone==4,!World.SuspectHP,true);
        ReactionUntil.Add(Victim,P.GetWorld()->GetTimeSeconds()+.24f);
        if(!World.SuspectHP){World.FatalAt.Add(10020,World.Time);ResolveFight(1);++World.Closed;World.Site=0;Say(TEXT("制止了街头袭击"));}
        return true;
    }
    if(Victim<0)return false;
    auto& W=World;
    int& Loss=W.Injuries.FindOrAdd(Victim);
    int ImpactLoss=Melee?55:P.Ballistics.Loss(Travel+MaxRange,Zone,Power);
    if(Victim>=Quay::Count&&Street.IsValidIndex(Victim))
    {
        auto& Run=W.Sortie(W.Town[Victim].Skin);
        if(Run.Exited)return false;
        Run.Bonds.Remove(TEXT("@player"));
        Threat.Add(Victim,P.GetActorLocation());Fear.Add(Victim,W.Time+160);
        Run.Rival=-1;
        ImpactLoss=Run.Absorb(ImpactLoss,Zone==4);
    }
    Loss=FMath::Min(100,Loss+ImpactLoss);
    if(ImpactLoss>0&&Victim>=Quay::Count&&Street.IsValidIndex(Victim))OperatorVoice(P,Victim,Loss>=100);
    P.Confirm(Origin+Forward*MaxRange,Forward,!Melee&&Zone==4,Loss>=100,true);
    ReactionUntil.Add(Victim,P.GetWorld()->GetTimeSeconds()+.24f);
    if(Loss>=100)
    {
        if(Victim==21)ResolveFight(3);
        W.FatalAt.Add(Victim,W.Time);
        ++W.Fatalities;
        if(Victim<Street.Num())Street[Victim].ChatUntil=0;
        if(Victim>=Quay::Count&&Street.IsValidIndex(Victim))
        {
            auto& Fallen=W.Town[Victim];
            W.Sortie(Fallen.Skin).Settle(W.Peers[Street[Victim].Peer],W.Drops,Fallen.Feet,false,W.Serial);
            ReportOperator(Victim,true);
            W.Contracts.Remove(Victim);
            if(W.Driver==Fallen.Skin)W.Driver.Reset();
        }
    }
    if(Victim>=Quay::Count&&Street.IsValidIndex(Victim))return true;
    W.Community.Damage(Victim,Loss,true);
    if(Loss<100)if(const auto* B=Guests.Find(Victim);B&&B->Figure)
    {
        Fear.Add(Victim,W.Time+192.);
        Threat.Add(Victim,Origin);
        W.Community.LeaveDanger(Victim,B->Feet,W.Time+192.);
    }
    if(!CityResident(Victim)||ImpactLoss<=0)return true;
    const FVector Impact=Origin+Forward*MaxRange;
    FCollisionQueryParams Query(NAME_None,false,&P);
    for(const auto& Space:PersonalSpace)if(Space.Value.IsValid())Query.AddIgnoredComponent(Space.Value.Get());
    bool Reported=false;
    for(const auto& Other:Locals)
    {
        if(Victim==Other.Key||!CityResident(Other.Key)||W.Injuries.FindRef(Other.Key)>=100)continue;
        if(InBed(Other.Key))continue;
        const FVector Eyes=Other.Feet+FVector(0,0,148);
        const bool Officer=Sworn(Other.Key);
        if(FVector::DistSquared(Eyes,Impact)>FMath::Square(Officer?2200.:1550.))continue;
        if(P.GetWorld()->LineTraceTestByChannel(Eyes,Impact,ECC_Visibility,Query)||
           (!Officer&&P.GetWorld()->LineTraceTestByChannel(Eyes,Origin,ECC_Visibility,Query)))continue;
        W.Community.Witness(Other.Key,Victim);
        Reported=true;
    }
    if(Reported)
    {
        W.ReportCrime(Id,Impact,Loss>=100);
        Say(TEXT("有人目击    警方已接警"));
    }
    else if(Loss>=100)W.Unreported.Add(FResidentCase{Id,Victim,W.Time});
    W.People.FindChecked(Id).Trust=FMath::Max(0,W.People.FindChecked(Id).Trust-(Loss>=100?10:1));
    return true;
}

bool FLanwan::CityResident(int Key)const
{
    if(Key<0||Key==10020)return false;
    if(Key<Quay::Count)return true;
    if(Street.IsValidIndex(Key)||World.Town.IsValidIndex(Key))return false;
    if(Key>=20000)return Rooms.IsValidIndex(Key-20000)&&!Rooms[Key-20000].Village;
    if(Key==10010||(Key>=11000&&Key<20000))return true;
    if(Key>=10000&&Key<=10005)return false;
    const int Slot=World.TravelSlot(Key);
    if(Travellers.IsValidIndex(Slot)&&Travellers[Slot].PersonKey()==Key)return Travellers[Slot].Home!=243;
    return World.Community.Index(Key)>=0;
}

bool FLanwan::Sworn(int Key)const
{
    if(Key==17||Key==19||Key==10010||(Key>=11000&&Key<20000))return true;
    if(Key>=20000)return Rooms.IsValidIndex(Key-20000)&&Rooms[Key-20000].Role==6;
    const int Slot=World.TravelSlot(Key);
    return Travellers.IsValidIndex(Slot)&&Travellers[Slot].PersonKey()==Key&&Travellers[Slot].Police;
}

void FLanwan::Investigate(ARidgePawn& P)
{
    if(World.Unreported.IsEmpty()||World.Time<NextDiscovery)return;
    NextDiscovery=World.Time+6.;
    FCollisionQueryParams Query(NAME_None,false,&P);
    for(const auto& Space:PersonalSpace)if(Space.Value.IsValid())Query.AddIgnoredComponent(Space.Value.Get());
    for(auto It=World.Unreported.CreateIterator();It;++It)
    {
        const auto& Entry=*It;
        for(const auto& Pair:World.Remains)
        {
            const auto& Body=Pair.Value;
            if(!Entry.Discoverable(Body,World.Time))continue;
            auto Sees=[&](int Key,const FVector& At){
                if(Key==Body.Slot||World.Injuries.FindRef(Key)>=100||FVector::DistSquared(At,Body.Feet)>1500.*1500.)return false;
                return !P.GetWorld()->LineTraceTestByChannel(At+FVector(0,0,148),Body.Feet+FVector(0,0,32),ECC_Visibility,Query);
            };
            bool Found=Locals.ContainsByPredicate([&](const FIslandLocal& Other){
                return Sworn(Other.Key)&&CityResident(Other.Key)&&!InBed(Other.Key)&&Sees(Other.Key,Other.Feet);
            });
            // Off-screen patrols follow the same clock, road and stops as Commute.
            if(!Found)for(int I:Drivers)
            {
                const auto& Car=Travellers[I];
                if(!Car.Police||Car.Home==243||Car.Vehicle.IsValid()||(!Car.Driving&&!Car.PatrolStop())||
                   !Trips.IsValidIndex(Car.Trip)||Car.Reserved||World.Community.Away(Car.PersonKey(),World.Time))continue;
                const auto& Road=Trips[Car.Trip];
                if(Road.Arc.Num()<2||!Road.Bounds.ExpandBy(1600.).IsInside(Body.Feet))continue;
                const double Distance=Car.PatrolStop()?Road.Arc.Last():FMath::Clamp(
                    ((World.Time-Car.Departure)/24.-Car.Pause-IslandActions::Seconds)*645.,0.,double(Road.Arc.Last()));
                int Lo=0,Hi=Road.Arc.Num()-1;
                while(Hi-Lo>1){const int Mid=(Lo+Hi)/2;if(Road.Arc[Mid]<Distance)Lo=Mid;else Hi=Mid;}
                if(Sees(Car.PersonKey(),FMath::Lerp(Road.Points[Lo],Road.Points[Hi],
                    (Distance-Road.Arc[Lo])/FMath::Max(.01f,Road.Arc[Hi]-Road.Arc[Lo])))){Found=true;break;}
            }
            if(Found)
            {
                World.ReportCrime(Entry.Offender,Body.Feet,true);
                if(Id==Entry.Offender)Say(TEXT("巡警发现遗体    警方已立案"));
                It.RemoveCurrent();
            }
            break;
        }
    }
}

void FLanwan::Patrol(ARidgePawn& P,float Dt)
{
    if(!P.Island.IsValid())return;
    Investigate(P);
    World.WantedUntil=World.Warrants.FindRef(Id);
    if(World.WantedUntil<=World.Time){World.CallAt=World.WantedUntil=0.;World.Warrants.Remove(Id);}
    else if(P.Health>0&&(Pursuit.Route==INDEX_NONE||Pursuit.Released))
    {
        if(!World.CallAt)World.CallAt=World.Time+100.;
        if(World.Time>=World.CallAt-24.*IslandActions::Seconds)SendPatrol(P.GetActorLocation());
    }
    Reinforce(P,Dt);
}

void FLanwan::ShowCar(ARidgePawn& P,FIslandTraveller& A,bool Van)
{
    auto* Map=P.Island.Get();
    auto* Body=NewObject<UProceduralMeshComponent>(Map);
    Body->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    Body->RegisterComponent();
    const auto Source=Van?DeliveryVan:(Tourer.IsValid() && A.Index%5<2)?Tourer:(SaloonTemplate.IsValid()?SaloonTemplate:CarModel);
    for(int K=0;K<Source->GetNumSections();++K)
        if(auto* Section=Source->GetProcMeshSection(K))
        {
            FProcMeshSection Part=*Section;
            if(K==9)
            {
                const FColor Enamel[]={FColor(143,155,161),FColor(24,36,65),FColor(82,31,22),
                    FColor(201,190,151),FColor(20,55,47),FColor(50,51,57),FColor(87,69,51)};
                for(auto& V:Part.ProcVertexBuffer)
                {
                    FColor& C=V.Color;
                    if(C.B>C.R+20&&C.G>C.R+15&&C.G>35&&C.B<110)
                    {
                        C=A.Police?(V.Position.Z>62&&V.Position.Z<94?FColor(15,54,133):FColor(231,236,244)):
                            Enamel[A.Index%UE_ARRAY_COUNT(Enamel)];
                        // Road dust builds up at the sills and immediately behind each wheel arch.
                        const auto& Pos=V.Position;
                        const float Height=FMath::Clamp(float((72.-Pos.Z)*.022),0.f,1.f);
                        const float Grime=Height*(.17f+.09f*FMath::Sin(Pos.X*.075+A.Index*.63));
                        C=FMath::Lerp(FLinearColor(C.ReinterpretAsLinear()),FLinearColor(.24f,.19f,.144f),Grime).ToFColor(false);
                    }
                }
            }
            Body->SetProcMeshSection(K,Part);
            Body->SetMaterial(K,Source->GetMaterial(K));
        }
    A.Vehicle=Body;
    auto* Shell=NewObject<UBoxComponent>(Map);
    Shell->SetupAttachment(Body);Shell->InitBoxExtent(FVector(240,92,Van?89:71));
    Shell->SetRelativeLocation(FVector(0,0,Van?91:73));
    Shell->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
    Shell->SetCollisionResponseToAllChannels(ECR_Ignore);
    Shell->SetCollisionResponseToChannel(ECC_Pawn,ECR_Block);
    Shell->SetCollisionResponseToChannel(ECC_Visibility,ECR_Block);
    Shell->RegisterComponent();A.Hull=Shell;
    if(A.Police)
    {
        for(int Side:{-1,1})
        {
            auto* Sign=NewObject<UTextRenderComponent>(Map);
            Sign->SetupAttachment(Body);
            Sign->SetHorizontalAlignment(EHTA_Center);Sign->SetVerticalAlignment(EVRTA_TextCenter);
            Sign->SetText(FText::FromString(TEXT("POLICE")));
            Sign->SetTextRenderColor(FColor(235,244,255));Sign->SetWorldSize(22);
            Sign->SetRelativeLocationAndRotation(FVector(5,Side*102,77),FRotator(0,Side*90,0));
            Sign->RegisterComponent();A.Markings[(Side+1)/2]=Sign;
        }
        auto* Signal=NewObject<UPointLightComponent>(Map);
        Signal->SetupAttachment(Body);Signal->SetCastShadows(false);
        Signal->SetRelativeLocation(FVector(0,0,Van?210:168));
        Signal->SetAttenuationRadius(310);Signal->SetVolumetricScatteringIntensity(.19f);Signal->SetIntensityUnits(ELightUnits::Candelas);
        Signal->SetIntensity(85);Signal->RegisterComponent();A.Beacon=Signal;
    }
}

void FLanwan::HideCar(ARidgePawn& P,FIslandTraveller& A)
{
    for(auto& D:A.Leaves)
    {
        if(D.Leaf.IsValid())D.Leaf->DestroyComponent();
        D=IslandActions::FDoor();
    }
    if(A.Gear){A.Gear->Disassemble();A.Gear.Reset();A.DoorPhase=0.;}
    for(auto& Label:A.Markings)if(Label.IsValid())Label->DestroyComponent();
    if(A.Hull.IsValid())A.Hull->DestroyComponent();
    if(A.Beacon.IsValid())A.Beacon->DestroyComponent();
    if(A.Driver)P.Island->StreetPose(A.Driver,FString(),A.Feet,0,nullptr,0,false);
    if(A.Vehicle.IsValid()){A.Vehicle->DestroyComponent();A.Vehicle.Reset();}
}

void FLanwan::LoadCommuters(ARidgePawn& P)
{
    auto* Map=P.Island.Get();
    if(!Map||Moves.IsEmpty())return;
    if(!TrafficLoaded)
    {
        TrafficLoaded=true;
        TArray<uint8> Raw;
        if(!FFileHelper::LoadFileToArray(Raw,*(FPaths::ProjectContentDir()/TEXT("RidgeData/Union/Life.bin"))))return;
        if(Map->RegionCheck)
        {
            TArray<uint8> Footways;
            const FString File160=FPaths::ProjectContentDir()/TEXT("RidgeData/Weathered/Footways.rdg");
            if(FFileHelper::LoadFileToArray(Footways,*File160)&&Footways.Num()>20&&Raw.Num()>=4)
            {
                FMemoryReader Check160(Footways);
                int32 Format160=0;
                uint32 Region160=0,Old160=0,New160=0;
                Check160<<Format160<<Region160<<Old160<<New160;
                if(Format160==16001&&Region160==Map->RegionCheck&&Old160==FCrc::MemCrc32(Raw.GetData(),Raw.Num())
                    &&New160==FCrc::MemCrc32(Footways.GetData()+16,Footways.Num()-16)
                    &&FMemory::Memcmp(Raw.GetData(),Footways.GetData()+16,4)==0)
                {
                    Raw.Reset();
                    Raw.Append(Footways.GetData()+16,Footways.Num()-16);
                    UE_LOG(LogTemp,Display,TEXT("ISLAND loaded revised footways"));
                }
            }
        }
        FMemoryReader In(Raw);
        int Total=0;In<<Total;
        if(Total<=0||Total>5000)return;
        for(int K=0;K<Total;++K)
        {
            int N=0,Motor=0;
            auto& Route=Trips.AddDefaulted_GetRef();
            In<<N<<Motor<<Route.Start<<Route.End;
            if(In.IsError()||N<2||N>5000||In.TotalSize()-In.Tell()<N*12)return;
            Route.Motor=Motor!=0;
            for(int J=0;J<N;++J)
            {
                FVector3f V;In.Serialize(&V,12);
                Route.Points.Add(FVector(V));Route.Bounds+=FVector(V);
                float Dist=J?Route.Arc.Last()+FVector::Dist2D(Route.Points[J],Route.Points[J-1]):0;
                Route.Arc.Add(Dist);
            }
            if(Route.Arc.Last()<100)return;
        }
        FRandomStream Rng(World.Seed);
        for(int K=0;K<Trips.Num();++K)
        {
            const auto& Route=Trips[K];
            int Count=Route.Motor?int(Route.Arc.Last()/1960.f):9;
            for(int J=0;J<Count;++J)
            {
                auto& A=Travellers.AddDefaulted_GetRef();
                A.Trip=K;A.Index=Travellers.Num()-1;A.Task=Rng.RandRange(0,5);
                A.Police=Route.Motor&&(J%9==3);
                A.Art=Rng.RandRange(0,39);
                // Keep police uniforms exclusive to the duty roster.
                if(A.Art>=17&&A.Art<=19)A.Art+=12;
                A.Phase=(J+Rng.FRandRange(.1f,.9f))/Count;
            }
        }
        // Precinct lay-by, two clear spaces outside the entrance.
        for(int J=0;J<2;++J)
        {
            auto& Route=Trips.AddDefaulted_GetRef();Route.Motor=true;
            FVector V=Doors[44]+FVector(420,530+J*645,0);
            Route.Points={V,V+FVector(4,100,0)};Route.Bounds+=V;
            Route.Arc={0,100};
            auto& A=Travellers.AddDefaulted_GetRef();
            A.Trip=Trips.Num()-1;A.Index=Travellers.Num()-1;A.Police=A.Parked=true;
        }
        LoadRoutes();
        // Append after regular journeys so every prior traveller keeps its ID.
        // The first station already has two parked units just above.
        for(const auto& Bay:Map->DistrictDuty)if(Bay.Kind==0)
        {
            auto& Route=Trips.AddDefaulted_GetRef();
            Route.Motor=true;
            Route.Points={Bay.A,Bay.A+FRotator(0,Bay.Heading,0).Vector()*100};
            Route.Bounds+=Bay.A;
            Route.Arc={0,100};
            auto& Car=Travellers.AddDefaulted_GetRef();
            Car.Trip=Trips.Num()-1;Car.Index=Travellers.Num()-1;
            Car.Parked=Car.Police=true;
            Car.Reserved=Bay.Door==2311; // retain the traveller ID when the motor pool owns the bay
        }
        for(auto& Rider:Travellers)Rider.Identity=World.TravelKey(Rider.Index);
        StartServices(P);
        if(Travellers.Num()>9800){Blocked=true;return;}
        UE_LOG(LogTemp,Display,TEXT("ISLAND_TRIPS routes=%d agents=%d"),Trips.Num(),Travellers.Num());
    }
}

void FLanwan::Commute(ARidgePawn& P,float Dt)
{
    auto* Map=P.Island.Get();
    if(!Map||Moves.IsEmpty())return;
    if(!TrafficLoaded)LoadCommuters(P);
    const FVector Here=P.GetActorLocation(),View=P.GetControlRotation().Vector();
    const FVector Lift(0,0,90);
    FCollisionQueryParams Query(NAME_None,false,&P);
    for(auto& Space:PersonalSpace)if(Space.Value.IsValid())Query.AddIgnoredComponent(Space.Value.Get());
    const bool RefreshWalks=World.Time>=NextRoster||World.Time<NextRoster-30;
    AdvanceTrips();
    int Load=3,Visible=0;
    if(RefreshWalks||FVector::DistSquared2D(LastStreet,Here)>1600.*1600.)
    {
        LastStreet=Here;LocalTraffic.Reset();
        for(auto& A:Travellers)
        {
            if(A.Service>=0)
            {
                const auto& Schedule=Transit.Plans[A.Service];
                const auto& Stop=Transit.Stops[Schedule.Where];
                if(A.Figure||A.Driver||A.Vehicle.IsValid()||Rides.Contains(A.Service)||
                   FVector::DistSquared2D(Schedule.Now.At,Here)<FMath::Square(FMath::Max(12900.,Transit.ViewRange(Schedule,false)+1900.))||
                   (!Schedule.Active()&&!Schedule.AtWork()&&
                      (FVector::DistSquared2D(FVector(Stop.Line.Last()),Here)<FMath::Square(CharacterRange::Street.Cm(true)+1600.)||
                       (Schedule.Outside()&&FVector::DistSquared2D(Stop.At,Here)<24100.*24100.))))
                    LocalTraffic.Add(A.Index);
                continue;
            }
            const auto& R=Trips[A.Trip];
            const double RoutePadding=R.Motor?12000.:CharacterRange::Street.Cm(true)+1600.;
            if(A.Home||R.Bounds.ExpandBy(FVector(RoutePadding,RoutePadding,1.e6)).IsInside(Here)
                ||A.Vehicle.IsValid()||A.Figure)LocalTraffic.Add(A.Index);
        }
    }
    CloseWalkers.Reset();
    for(int I:LocalTraffic)if(Travellers[I].Figure)CloseWalkers.Add(I);
    // Ground queries must never take another car roof for the road surface.
    FCollisionQueryParams RoadQuery=Query;
    StreetScenery(P,Dt,RoadQuery);
    for(int Local:LocalTraffic)
        if(auto* Hull=Travellers[Local].Hull.Get())RoadQuery.AddIgnoredComponent(Hull);
    for(const auto& Unit:Units)
        if(auto* Hull=Unit.Car.Hull.Get())RoadQuery.AddIgnoredComponent(Hull);
    for(int Local:LocalTraffic)
    {
        auto& A=Travellers[Local];
        if(A.Reserved)continue;
        auto& R=Trips[A.Trip];
        const double Length=R.Arc.Last();
        const int Key=A.PersonKey();
        const bool Dead=World.Injuries.FindRef(Key)>=100;
        // A car nobody drives stays at the kerb for as long as it is in view.
        auto Hide=[&](){
            if(A.Vehicle.IsValid())
            {
                const FVector At=A.Vehicle->GetComponentLocation();
                if(!Observed(P,At,9500.)&&!((A.Police||A.Service>=0)&&A.Vehicle->WasRecentlyRendered(.5f)))HideCar(P,A);
                else
                {
                    if(A.Driver)Leave(P,Key,A.Driver,At+A.Vehicle->GetComponentRotation().RotateVector(FVector(10,-158,0)),
                        A.Facing,A.Police?FString(TEXT("Q17")):World.Community.Outfit(Key,A.Art),A.Police?17:A.Art);
                    if(A.Gear)A.Gear->SetMovement(*A.Vehicle.Get(),Dt,0,0.,false);
                }
            }
            else HideCar(P,A);
            Leave(P,Key,A.Figure,A.Feet,A.Facing,A.Police?FString(TEXT("Q17")):World.Community.Outfit(Key,A.Art),A.Art);
        };
        if(A.Service>=0&&!Transit.Assigned(A.Service,A.Index,Key)){Hide();continue;}
        // Somebody giving a lift finishes it before any other appointment.
        if(const auto* Ride=A.Service>=0?Rides.Find(A.Service):nullptr;Ride&&Ride->Phase!=FRide::Hailed)
        {
            if(!Dead){RideCar(P,A,Dt,RoadQuery);continue;}
            const int32 Plan=A.Service;
            if(RideNow==Plan)RideOut(P,true);
            RideRelease(Plan);
        }
        if(A.Service>=0)
        {
            if(Dead)Lay(P,Key,A.Figure,A.Feet,A.Facing,World.Community.Outfit(Key,A.Art),A.Art);
            StreetService(P,A,Dt,Load,Visible,RoadQuery,Query);
            continue;
        }
        if(Guests.Contains(Key)||World.Community.Away(Key,World.Time)){Hide();continue;}
        if(Dead)
        {
            Lay(P,Key,A.Figure,A.Feet,A.Facing,A.Police?FString(TEXT("Q17")):World.Community.Outfit(Key,A.Art),A.Art);
            Hide();
            continue;
        }
        if(A.Home)
        {
            // A patrol pauses at the kerb. Keep the actual hull and hand the
            // last dismount pose to the same officer until the next boarding.
            if(A.PatrolStop()&&A.Vehicle.IsValid()&&
               (FVector::DistSquared2D(Here,A.Vehicle->GetComponentLocation())<=FMath::Square(9900.)||
                A.Vehicle->WasRecentlyRendered(.5f)))
            {
                A.Parked=true;
                A.CarFeet=A.Vehicle->GetComponentLocation();
                if(A.Leaves[0].Last>0.)Swing(P,A.Vehicle.Get(),A.Leaves[0],-1,0.);
                if(A.Beacon.IsValid())A.Beacon->SetVisibility(World.Site!=0||World.WantedUntil>World.Time);
                if(A.Driver)Swap(A.Driver,A.Figure);
                A.Feet=A.Vehicle->GetComponentTransform().TransformPosition(FVector(10,-158,0));
                A.Cadence-=Dt;
                Map->StreetPose(A.Figure,TEXT("Q17"),A.Feet,A.Facing+89.f,Moves.GetData(),
                    ClipStart[0]+int(World.Time*1.25+A.Index)%ClipCount[0],A.Cadence<=0,-36.f);
                if(A.Cadence<=0)A.Cadence=.066f;
                continue;
            }
            if(!A.Police&&World.Community.Bound)
            {
                // Older routes use their own endpoints as parking places.
                // Never create a parked car at an unrelated template road.
                if(!A.Driving&&(A.Day<0||(!A.Leg&&R.Start!=A.Home&&R.End!=A.Home)))
                {Hide();continue;}
                A.Parked=!A.Driving;
            }
            if(A.Police&&A.Parked)
            {
                A.Parked=false;
                A.Feet=A.CarFeet;
                if(A.Driving&&A.Figure)Swap(A.Figure,A.Driver);
            }
            // Stream an ongoing stop back in at the end of the incoming leg.
            if(!A.Parked&&!A.Driving&&!A.PatrolStop())
            {
                if(A.Police&&A.Vehicle.IsValid())
                {
                    A.Parked=true;
                    A.CarFeet=A.Vehicle->GetComponentLocation();
                    if(A.Beacon.IsValid())A.Beacon->SetVisibility(false);
                    if(A.Leaves[0].Last>0.)Swing(P,A.Vehicle.Get(),A.Leaves[0],-1,0.);
                }
                // Having arrived, go in. Shops, classes and visits are indoors.
                if(A.Vehicle.IsValid()||A.Driver)Hide();
                if(World.Community.Bound||A.Police||!A.Leg||A.Purpose==0||FVector::DistSquared(Doors[A.Destination],Here)>3800.*3800.)
                {if(A.Figure)Hide();continue;}
                if(!A.Figure&&Load<=0)continue;
                if(!A.Figure)
                {
                    const FVector Door=Doors[A.Destination];
                    bool Clear=false;
                    for(int Pick=0;Pick<14;++Pick)
                    {
                        const float Angle=(Pick+A.Index)*2.4f;
                        FVector V=Door+FVector(FMath::Cos(Angle),FMath::Sin(Angle),0)*(185+Pick*42);
                        FHitResult Floor;
                        if(!P.GetWorld()->LineTraceSingleByChannel(Floor,V+FVector(0,0,155),V-FVector(0,0,295),ECC_Pawn,RoadQuery)||
                           Floor.ImpactNormal.Z<.85||ARidgeIsland::VehicleRoof(Floor))continue;
                        V=Floor.ImpactPoint+FVector(0,0,2);
                        if(FVector::DistSquared2D(V,Here)<90.*90.||
                           P.GetWorld()->OverlapBlockingTestByChannel(V+Lift,FQuat::Identity,ECC_Pawn,FCollisionShape::MakeCapsule(25,76),Query)||
                           P.GetWorld()->LineTraceTestByChannel(Door+Lift,V+Lift,ECC_Visibility,Query))continue;
                        if(!PedestrianSpace(*this,Key,V))continue;
                        A.Feet=V;A.Facing=(Door-V).Rotation().Yaw;Clear=true;break;
                    }
                    if(!Clear)continue;
                    CloseWalkers.AddUnique(A.Index);
                    --Load;
                }
                A.Cadence-=Dt;
                int Clip=A.Purpose==7||A.Purpose==3?3:A.Purpose==5||A.Purpose==6?5:0;
                if(Fear.FindRef(Key)>World.Time&&!A.Police)
                {
                    const FVector Away=(A.Feet-Threat.FindRef(Key)).GetSafeNormal2D();
                    FVector Step=A.Feet+Away*(334.*FMath::Min(.05f,Dt));
                    FHitResult Ground;
                    if(P.GetWorld()->LineTraceSingleByChannel(Ground,Step+Lift,Step-Lift,ECC_Pawn,RoadQuery)&&
                       Ground.ImpactNormal.Z>.75&&FMath::Abs(Ground.ImpactPoint.Z-Step.Z)<34&&
                       !P.GetWorld()->SweepTestByChannel(A.Feet+Lift,Step+Lift,FQuat::Identity,ECC_Pawn,FCollisionShape::MakeCapsule(24,76),Query))
                    {
                        A.Feet=Ground.ImpactPoint+FVector(0,0,2);
                        A.Facing=Away.Rotation().Yaw;Clip=ResidentPose::Run;
                    }
                }
                Map->StreetPose(A.Figure,A.Police?FString(TEXT("Q17")):World.Community.Outfit(Key,A.Art),A.Feet,A.Facing,Moves.GetData(),
                    StrideFrame(P,Key,A.Art,A.Feet,Clip,ClipStart[Clip]+int(World.Time*1.25+A.Index)%ClipCount[Clip]),A.Cadence<=0);
                if(A.Cadence<=0)A.Cadence=.066f;
                continue;
            }
            if(A.Figure)Hide();
        }
        if(!R.Motor&&!A.OnDuty){Hide();continue;}
        const bool Panic=Fear.FindRef(Key)>World.Time;
        const bool Jog=A.WalkSpeed>=200;
        const double Speed=R.Motor?645.:FMath::Max(1.,A.WalkSpeed);
        if(!R.Motor)
        {
            if(Panic)A.Pause-=Dt*(334./Speed-1);
            else if(Hail.FindRef(Key)>World.Time)A.Pause+=Dt;
        }
        const double Travel=Length/Speed;
        const double Clock=FMath::Max(0.,(World.Time-A.Departure)/24.-A.Pause);
        const bool Back=!R.Motor&&Clock>=Travel+A.Wait;
        // The stay at the far end is a shift, a lesson or a visit in the
        // building. It used to be spent standing in front of the door.
        if(!R.Motor&&World.Community.Bound&&Clock>=Travel&&!Back){Hide();continue;}
        const double RoadClock=R.Motor&&A.Home?FMath::Max(0.,Clock-IslandActions::Seconds):Clock;
        const bool AtEnd=A.PatrolStop()||(A.Parked&&A.Home&&!A.Police&&(A.Leg>0||R.End==A.Home));
        double Along=AtEnd?Length:A.Parked?0.:FMath::Clamp((Back?2*Travel+A.Wait-Clock:RoadClock)*Speed,0.,Length);
        int Lo=0,Hi=R.Arc.Num()-1;
        while(Hi-Lo>1){int Mid=(Hi+Lo)/2;if(R.Arc[Mid]<Along)Lo=Mid;else Hi=Mid;}
        FVector At=FMath::Lerp(R.Points[Lo],R.Points[Hi],(Along-R.Arc[Lo])/FMath::Max(.01f,R.Arc[Hi]-R.Arc[Lo]));
        double D=FVector::Dist2D(At,Here);
        if(D>(R.Motor?9900.:CharacterRange::Street.Cm(A.Figure.IsValid()))&&(!A.Figure||FVector::Dist2D(A.Feet,Here)>CharacterRange::Street.Cm(true))&&
           !(R.Motor&&A.Vehicle.IsValid()&&A.Vehicle->WasRecentlyRendered(.5f))){Hide();continue;}
        FVector Direction=(R.Points[Hi]-R.Points[Lo]).GetSafeNormal2D()*(Back?-1:1);
        const FVector Across(-Direction.Y,Direction.X,0);
        const double Lane=165.*(A.Phase-.5)+23.*FMath::Sin(Along*.0015+A.Index*1.61);
        // A visible walker catching up to a new schedule still needs its
        // destination each frame, even when the street is closed to arrivals.
        const FResidentTrace* IncomingBody=!R.Motor&&!A.Figure?Traces.Find(Key):nullptr;
        const bool HandingOff=IncomingBody&&IncomingBody->Figure.IsValid();
        // Reject only new admissions before doing any crowd or ground work.
        if(!R.Motor&&!A.Figure&&!HandingOff&&(Load<=0||Visible>=64))continue;
        if(!R.Motor)
        {
            At+=Across*Lane;
            const bool BlockedAtFeet=A.Figure&&LanePressure(*this,A.Feet,Direction,Key)>=2;
            const bool Split=BlockedAtFeet||LanePressure(*this,At,Direction,Key)>=2;
            if(!A.Figure&&!HandingOff)
            {
                // Do not admit another pedestrian from either end of a saturated corridor.
                if(Split||LanePressure(*this,At,-Direction,Key)>=2)continue;
            }
            double Desired=Split?(A.Drift!=0?FMath::Sign(A.Drift)*155.:(Lane>=0?155.:-155.)):0.;
            if(Split&&LanePressure(*this,At+Across*Desired,Direction,Key)>=2)Desired=-Desired;
            double Drift=FMath::FInterpConstantTo(A.Drift,Desired,double(Dt),Split?156.:22.);
            if(Split&&A.Figure&&(FMath::Abs(A.Drift)<154.||BlockedAtFeet))
            {
                // Keep moving forward while taking a diagonal passing step.
                const double Lead=FMath::Clamp((At-A.Feet)|Direction,0.,Speed*Dt*.32);
                At-=Direction*Lead;A.Pause+=Lead/Speed;
            }
            FVector Candidate=At+Across*Drift;
            // A schedule update, path reversal or delayed frame cannot move a
            // visible walker farther than one physical step through free space.
            if(A.Figure)
            {
                const double Limit=(Panic?334.:Speed)*FMath::Min(.05f,Dt);
                if(Panic)Candidate=Escape(Key,A.Feet,Candidate);
                Candidate=A.Feet+(Candidate-A.Feet).GetClampedToMaxSize2D(Limit);
                Candidate.Z=A.Feet.Z;
                D=FVector::Dist2D(Candidate,Here);
            }
            if(A.Figure&&(!PedestrianSpace(*this,Key,Candidate,&A.Feet)||
                P.GetWorld()->SweepTestByChannel(A.Feet+Lift,Candidate+Lift,FQuat::Identity,ECC_Pawn,FCollisionShape::MakeCapsule(24,76),Query)))
            {
                if(!Split)A.Pause+=Dt;
                At=A.Feet;
                A.Blocked+=Dt;
                // A detour must make forward progress. A blocked route
                // cannot be opened by walking through the obstacle.
                if(A.Blocked>.45)for(double Angle:{52.,-52.,79.,-79.})
                {
                    const FVector Way=(Candidate-A.Feet).GetSafeNormal2D().RotateAngleAxis(Key%2?Angle:-Angle,FVector::UpVector);
                    const FVector Try=A.Feet+Way*FMath::Min(FVector::Dist2D(Candidate,A.Feet),Speed*FMath::Min(.05f,Dt));
                    if(!PedestrianSpace(*this,Key,Try,&A.Feet)||
                       P.GetWorld()->SweepTestByChannel(A.Feet+Lift,Try+Lift,FQuat::Identity,ECC_Pawn,FCollisionShape::MakeCapsule(24,76),Query))continue;
                    At=Try;break;
                }
            }
            else {At=Candidate;A.Drift=Drift;A.Blocked=FMath::Max(0.,A.Blocked-Dt*.5);}
        }
        bool InView=D<2000||((At-Here).GetSafeNormal2D()|View)>.15;
        auto* Scene=P.GetWorld();
        FHitResult Floor;
        if(!Scene->LineTraceSingleByChannel(Floor,At+FVector(0,0,210),At-FVector(0,0,350),ECC_Pawn,RoadQuery)||Floor.ImpactNormal.Z<.76)
        {Hide();continue;}
        if(ARidgeIsland::VehicleRoof(Floor))
        {
            // A parked bonnet inside the ground probe is not a new walkable
            // level. Try either side of the bay before admitting a new body.
            bool Beside=false;
            if(!R.Motor&&!A.Figure)for(double Offset:{124.,-124.,188.,-188.,253.,-253.})
            {
                const FVector BesideCar=At+Across*Offset;
                FHitResult StreetFloor;
                if(!Scene->LineTraceSingleByChannel(StreetFloor,BesideCar+FVector(0,0,210),BesideCar-FVector(0,0,350),ECC_Pawn,RoadQuery)
                    ||StreetFloor.ImpactNormal.Z<.76||ARidgeIsland::VehicleRoof(StreetFloor)||
                    FMath::Abs(StreetFloor.ImpactPoint.Z-At.Z)>47.)continue;
                const FVector Feet160=StreetFloor.ImpactPoint+FVector(0,0,1.5);
                if(Scene->OverlapBlockingTestByChannel(Feet160+Lift,FQuat::Identity,ECC_Pawn,FCollisionShape::MakeCapsule(27,77),Query)
                    ||!PedestrianSpace(*this,Key,Feet160))continue;
                At=BesideCar;Floor=StreetFloor;
                A.Drift=Offset;
                Beside=true;
                break;
            }
            if(!Beside){Hide();continue;}
        }
        At.Z=Floor.ImpactPoint.Z+1.5;
        bool Halt=false;
        FRoadBlock Block;
        const FVector RoadLine=At;
        if(R.Motor)At+=Across*A.Drift;
        auto Obstructed=[&](FVector Other,double Ahead,double Width)
        {
            const FVector To=Other-At;
            double S=To|Direction;
            return FMath::Abs(To.Z)<185&&S>0&&S<Ahead&&FMath::Abs(To.X*Direction.Y-To.Y*Direction.X)<Width;
        };
        if(R.Motor)
        {
            auto Stop=[&](int Who,const FVector& Other,double Half){Halt=true;Block={Who,Other,Half};};
            const double Real=Scene->GetTimeSeconds();
            const bool First=A.GoUntil>Real;
            if(Obstructed(Here,525,155))Stop(FRoadBlock::Person,Here,52.);
            if(Obstructed(World.CarPos,615,200))Stop(FRoadBlock::Fixed,World.CarPos,108.);
            for(const auto& Unit:Units)if(Unit.Car.Vehicle.IsValid()&&Obstructed(Unit.Car.Feet,570,204))
                Stop(FRoadBlock::Fixed,Unit.Car.Feet,108.);
            if(World.Site&&World.SuspectHP&&Bandit&&Obstructed(World.Suspect,470,162))Stop(FRoadBlock::Person,World.Suspect,52.);
            for(int Other:LocalTraffic)
            {
                auto& B=Travellers[Other];
                if(&A==&B)continue;
                if(B.Figure&&Obstructed(B.Feet,415,A.Blocked>2.?112:147)){Stop(FRoadBlock::Person,B.Feet,36.);break;}
                if(!B.Vehicle.IsValid())continue;
                const FVector Car=B.Vehicle->GetComponentLocation();
                if(Obstructed(Car,First&&RoadWaits.Contains(Other)?490.:568.,188)){Stop(Other,Car,99.);break;}
            }
            // The same queueing rules as the timetabled cars.
            const bool Running=!A.Parked&&RoadClock>0.&&RoadClock<Travel;
            if(Halt&&Running)
            {
                A.Blocked+=Dt;
                if(Block.Who>=0)RoadWaits.Add(A.Index,Block.Who);else RoadWaits.Remove(A.Index);
            }
            else {A.Blocked=FMath::Max(0.,A.Blocked-Dt*2.);RoadWaits.Remove(A.Index);}
            if(Halt&&Running&&A.Blocked>StreetYield::Patience)
            {
                const bool Lead=StreetYield::Leader(A.Index,RoadWaits,int(Real/StreetYield::Turn))==A.Index;
                if(Lead)A.GoUntil=Real+StreetYield::Turn*.5;
                const bool Still=Block.Who<0||!RoadWaits.Contains(Block.Who);
                double Room=0.;
                if((Lead||(Still&&A.Blocked>2.2))&&RoadBypass(*this,P,A.Index,RoadLine,Direction,Block,Room))
                {A.DriftTo=Room;A.DriftLeft=1150.;}
                else if(Block.Who>=0&&(Lead||Still||A.Blocked>18.)&&A.Blocked>9.)
                {
                    if(A.Blocked-Dt<=9.)UE_LOG(LogTemp,Display,TEXT("ROAD squeeze car=%d block=%d"),A.Index,Block.Who);
                    Halt=false;
                }
            }
            if(!Halt)A.DriftLeft=FMath::Max(0.,A.DriftLeft-Speed*Dt);
            if(A.DriftLeft<=0.||!Running)A.DriftTo=0.;
            const double Swing=FMath::FInterpConstantTo(A.Drift,A.DriftTo*FMath::Clamp((Length-Along)/900.,0.,1.),double(Dt),80.);
            At+=Across*(Swing-A.Drift);
            if(Halt&&!A.Feet.IsZero())A.Feet+=Across*(Swing-A.Drift);
            A.Drift=Swing;
        }
        else
        {
            Halt=Obstructed(Here,102,53);
        }
        if(Halt&&!(R.Motor&&A.Home&&(RoadClock<=0.||RoadClock>=Travel))&&!A.Feet.IsZero()&&FVector::Dist2D(A.Feet,At)<150){A.Pause+=Dt;At=A.Feet;
            if(A.Home){A.Arrival+=Dt*24.;A.NextEvent=A.Arrival;}}
        if(!R.Motor&&A.Figure)
        {
            if(A.Blocked>=6.)
                At.Z=A.Feet.Z+FMath::Clamp(At.Z-A.Feet.Z,-230.*FMath::Min(.05f,Dt),230.*FMath::Min(.05f,Dt));
            else if(FMath::Abs(At.Z-A.Feet.Z)>31.){At=A.Feet;Halt=true;A.Blocked+=Dt*1.5;}
            At=A.Feet+(At-A.Feet).GetClampedToMaxSize((Panic?334.:Speed)*FMath::Min(.05f,Dt));
        }
        const FVector Advance=At-A.Feet;
        if(!R.Motor&&A.Figure&&Advance.SizeSquared2D()<.0001)Halt=true;
        if(A.Police&&A.Home&&A.Vehicle.IsValid()&&A.Driving)
        {
            // Board from the same side of the stationary car before turning onto the new leg.
            if(RoadClock>0.)A.Facing=FMath::FixedTurn(A.Facing,Direction.Rotation().Yaw,Dt*185.);
        }
        else A.Facing=(!R.Motor&&A.Figure&&!Halt)?FMath::FixedTurn(A.Facing,Advance.Rotation().Yaw,Dt*270):Direction.Rotation().Yaw;
        A.Feet=At;
        if(!R.Motor&&(Along<1||Along>Length-1)&&World.Time>=A.LastShop)
        {
            const int Door=Back?R.Start:R.End;
            if(Addresses.IsValidIndex(Door)&&FVector::Dist2D(At,Doors[Door])<1600)
            {
                if(World.Community.Bound){A.LastShop=World.Time+1600;}
                else
                {
                int& Cash=World.Purses.FindOrAdd(Key,55);
                if(Back)Cash=FMath::Min(160,Cash+12);
                else if(Cash>=7)
                {
                    Cash-=7;World.Purses.FindOrAdd(-Door)+=7;
                    Hail.Add(Key,World.Time+52);
                }
                A.LastShop=World.Time+1600;
                }
            }
        }
        if(R.Motor)
        {
            if(!CarModel.IsValid())continue;
            if(!A.Vehicle.IsValid())
            {
                if(!A.Police&&Observed(P,At,9900.))continue;
                if(FVector::DistSquared2D(At,World.CarPos)<FMath::Square(355.))continue;
                bool Occupied=false;
                for(int Other:LocalTraffic)
                {
                    const auto& B=Travellers[Other];
                    if(B.Vehicle.IsValid() && FVector::DistSquared2D(At,B.VehiclePoint())<FMath::Square(234.))
                    { Occupied=true;break; }
                }
                if(Occupied)continue;
                ShowCar(P,A,DeliveryVan.IsValid()&&!A.Police&&A.Index%7==2);
                RoadQuery.AddIgnoredComponent(A.Hull.Get());
            }
            A.Vehicle->SetWorldLocationAndRotation(At,FRotator(0,A.Facing,0));
            if(A.Beacon.IsValid())
            {
                A.Beacon->SetLightColor(int(World.Time*.17)%2?FLinearColor(.02,.14,1):FLinearColor(1,.04,.02));
                A.Beacon->SetVisibility(!A.Parked||World.Site!=0||World.WantedUntil>World.Time);
            }
            if(!A.Parked)
            {
                const double Phase=A.Home?FMath::Clamp(FMath::Min(Clock,Travel+2*IslandActions::Seconds-Clock)/IslandActions::Seconds,0.,1.):1.;
                Rider(P,A,A.Driver,A.Police?FString(TEXT("Q17")):World.Community.Outfit(Key,A.Art),
                    At,A.Facing,Phase,-1,At+FRotator(0,A.Facing,0).RotateVector(FVector(10,-158,0)));
            }
            else if(A.Driver)Map->StreetPose(A.Driver,FString(),At,0,nullptr,0,false);
            continue;
        }
        if(!A.Figure)
        {
            if(!HandingOff&&(!PedestrianSpace(*this,Key,At)||
               Scene->OverlapBlockingTestByChannel(At+Lift,FQuat::Identity,ECC_Pawn,FCollisionShape::MakeCapsule(23,78),Query)))continue;
            // Never borrow a nearby office as a pedestrian's point of origin.
            if(!Enter(P,Key,A.Figure,At,A.Facing,At,World.Community.Outfit(Key,A.Art),A.Art,15200.,Back?R.End:R.Start))continue;
            A.Feet=At;
            if(!HandingOff)--Load;
            CloseWalkers.AddUnique(A.Index);
        }
        ++Visible;
        bool Walking=!Halt&&Advance.SizeSquared2D()>=.0001;
        int Clip=Hail.FindRef(Key)>World.Time&&!Panic?ResidentPose::Talk:Walking?(Panic||Jog?2:1):ResidentPose::Idle;
        int Frame=ClipStart[Clip]+int(World.Time*1.25+A.Index*7)%ClipCount[Clip];
        A.Cadence-=Dt;
        bool Refresh=A.Cadence<=0&&InView;
        if(Refresh)A.Cadence=Panic||D<1500?.023f:D<2500?.04f:.075f;
        Frame=StrideFrame(P,Key,A.Art,At,Clip,Frame);
        Map->StreetPose(A.Figure,World.Community.Outfit(Key,A.Art),HitPose(Key,At,A.Facing,Scene->GetTimeSeconds()),A.Facing,Moves.GetData(),Frame,Refresh);
    }
}


void FLanwan::SetTorchVisible(bool bEnabled)
{
    if(Torch.IsValid())Torch->SetVisibility(bEnabled);
    if(TorchFill.IsValid())TorchFill->SetVisibility(bEnabled);
}

void FLanwan::BeamMode(ARidgePawn& P)
{
    if(!Torch.IsValid())
    {
        auto* Light=NewObject<USpotLightComponent>(&P);
        Light->SetupAttachment(P.Eye);
        Light->SetMobility(EComponentMobility::Movable);
        Light->SetVisibility(false);Light->SetCastShadows(true);
        Light->SetIntensityUnits(ELightUnits::Candelas);
        Light->SetLightColor(FLinearColor(1,.958,.865));
        Light->SetSourceRadius(1.6f);
        Light->RegisterComponent();Torch=Light;
        // Soft bounce near the wrists, independent of the high-intensity spot.
        auto* Fill=NewObject<UPointLightComponent>(&P);
        Fill->SetupAttachment(P.Eye);
        Fill->SetMobility(EComponentMobility::Movable);
        Fill->SetRelativeLocation(FVector(8.,0.,4.));
        Fill->SetVisibility(false);
        Fill->SetCastShadows(false);
        Fill->SetIntensityUnits(ELightUnits::Candelas);
        Fill->SetIntensity(.012f);
        Fill->SetAttenuationRadius(75.f);
        Fill->SetLightColor(FLinearColor(1.f,.958f,.865f));
        Fill->SetSpecularScale(0.f);
        Fill->SetVolumetricScatteringIntensity(0.f);
        Fill->RegisterComponent();TorchFill=Fill;
    }
    // C always starts at low beam after a shutdown.
    const auto Beam=IslandActions::NextBeam(Torch->IsVisible(),FarBeam);
    FarBeam=Beam==IslandActions::EBeam::Far;
    // Scale tan(half-angle) by 0.9 to narrow both near-beam diameters.
    Torch->SetInnerConeAngle(FarBeam?5.f:19.98f);
    Torch->SetOuterConeAngle(FarBeam?12.f:44.99f);
    Torch->SetVolumetricScatteringIntensity(FarBeam?0.f:.025f);
    Torch->SetSpecularScale(FarBeam?0.f:1.f);
    Torch->SetRelativeRotation(FRotator(FarBeam?2.:0.,0.,0.));
    Torch->SetAttenuationRadius(FarBeam?8800.f:2250.f);
    SetTorchVisible(Beam!=IslandActions::EBeam::Off);
    Say(!Torch->IsVisible()?TEXT("手电已关闭"):FarBeam?TEXT("手电   /   远光"):TEXT("手电   /   近光"));
    AimTorch(P);
}

// Keep the far lens below the viewport and converge on the sight line at about 16 m.
// Probe along the beam as the lower lens may be blocked even when the eye is clear.
void FLanwan::AimTorch(ARidgePawn& P)
{
    if(!Torch.IsValid()||!Torch->IsVisible())return;
    constexpr double LensAhead=60.,LensMin=15.,WallGap=8.,FullGap=100.;
    const double LensDrop=FarBeam?55.:24.;
    const FVector LensOffset(LensAhead,0.,-LensDrop);
    const FVector BeamAxis=Torch->GetRelativeRotation().Vector();
    const FVector TraceStart=P.Eye->GetComponentTransform().TransformPosition(LensOffset-BeamAxis*LensAhead);
    const FVector Reach=TraceStart+Torch->GetForwardVector()*(LensAhead+FullGap);
    FCollisionQueryParams Query(TEXT("Torch"),false,&P);
    FHitResult Wall;
    double Front=LensAhead+FullGap;
    // Invisible blockers such as door triggers must not dim the beam.
    for(int Pass=0;Pass<4&&P.GetWorld()->LineTraceSingleByChannel(Wall,TraceStart,Reach,ECC_Visibility,Query);++Pass)
    {
        const auto* Surface=Wall.GetComponent();
        if(!Surface||Surface->IsVisible()){Front=Wall.Distance;break;}
        Query.AddIgnoredComponent(Surface);
    }
    const double Lens=FMath::Clamp(Front-WallGap,LensMin,LensAhead);
    Torch->SetRelativeLocation(LensOffset+BeamAxis*(Lens-LensAhead));
    Torch->SetIntensity((FarBeam?7800.f:495.f)*float(FMath::Square(FMath::Clamp((Front-Lens)/FullGap,.05,1.))));
}

#include "OfficeDirectory.inl"
void FLanwan::OpenLife()
{
    const auto Root=FPaths::ProjectContentDir()/TEXT("RidgeData/Lanwan");
    TArray<uint8> Raw;
    if(!FFileHelper::LoadFileToArray(Raw,*(Root/TEXT("Interior.bin")))||Raw.Num()%32||
        !FFileHelper::LoadFileToStringArray(Tales,*(Root/TEXT("Stories.txt")))||Tales.Num()<4096)
    {Blocked=true;return;}
    for(int J=0;J<Raw.Num();J+=32)
    {
        float F[8];FMemory::Memcpy(F,Raw.GetData()+J,32);
        auto& Room=Rooms.AddDefaulted_GetRef();
        Room.A=FVector(F[0],F[1],F[2]);Room.B=FVector(F[3],F[4],F[5]);
        Room.Door=int(F[6]);Room.Role=int(F[7]);
        if(Room.Role<0||Room.Role>6||!Doors.IsValidIndex(Room.Door)){Blocked=true;return;}
    }
    for(int Kind=1;Kind<Lan::Pass;++Kind)
    {
        if(Kind==7||Kind==8||Lan::Type(Kind)<14)continue;
        const FString Label=Lan::Label(Kind);
        bool Skip=false;
        for(auto* Word:{TEXT("刀"),TEXT("斧"),TEXT("枪"),TEXT("鞋"),TEXT("衣"),TEXT("盔"),TEXT("帽"),TEXT("背心"),TEXT("裤"),TEXT("外套"),TEXT("球服"),TEXT("头巾"),TEXT("面罩"),TEXT("护具"),TEXT("手套"),TEXT("弹药")})
            if(Label.Contains(Word)){Skip=true;break;}
        if(!Skip&&FPaths::FileExists(Root/FString::Printf(TEXT("Objects/%d.mesh"),Kind)))Finds.Add(Kind);
    }
    UE_LOG(LogTemp,Display,TEXT("CITY_LIFE rooms=%d stories=%d loot=%d"),Rooms.Num(),Tales.Num(),Finds.Num());
}

// One stable item per island cell and height band. Manual drops retain their own limit and lifetime.
void FLanwan::Scatter(ARidgePawn& P)
{
    if(Finds.IsEmpty())return;
    const FVector Here=P.GetActorLocation();
    TSet<int64> Known;
    World.Drops.RemoveAll([&](FLanDrop& D){
        if(D.Item.Id>=0)return false;
        if(FVector::DistSquared(Here,D.Pos)>1750.*1750.||FMath::Abs(Here.Z-D.Pos.Z)>380)
        {
            if(D.Mesh.IsValid())D.Mesh->DestroyComponent();
            return true;
        }
        Known.Add(D.Item.Id);return false;
    });
    if(Known.Num()>=FindLimit)return;
    FCollisionQueryParams Query(NAME_None,false,&P);
    for(auto& Space:PersonalSpace)if(Space.Value.IsValid())Query.AddIgnoredComponent(Space.Value.Get());
    for(int Radius=0;Radius<=4;++Radius)for(int DX=-Radius;DX<=Radius;++DX)for(int DY=-Radius;DY<=Radius;++DY)
    {
        if(FMath::Max(FMath::Abs(DX),FMath::Abs(DY))!=Radius)continue;
        int X=FMath::FloorToInt(Here.X/340.)+DX,Y=FMath::FloorToInt(Here.Y/340.)+DY;
        uint32 Hash=HashCombineFast(uint32(X+5000),HashCombineFast(uint32(Y+5000),World.Edition));
        FRandomStream Pick(Hash);
        FVector Site((X+Pick.FRandRange(.08f,.92f))*340,(Y+Pick.FRandRange(.08f,.92f))*340,Here.Z);
        FHitResult Ground;
        if(!P.GetWorld()->LineTraceSingleByChannel(Ground,Site+FVector(0,0,37),Site-FVector(0,0,245),ECC_WorldStatic,Query)||
           Ground.ImpactNormal.Z<.78||Ground.ImpactPoint.Z<98)continue;
        Site=Ground.ImpactPoint+FVector(0,0,1.7);
        int Z=FMath::RoundToInt(Site.Z/245.);
        int64 Cell=-1-((int64(X+8192)<<32)|(int64(Y+8192)<<16)|(Z&65535));
        if(Known.Contains(Cell)||World.Taken.Contains(Cell)||FVector::DistSquared(Here,Site)>1750.*1750.)continue;
        Pick.Initialize(HashCombineFast(Hash,uint32(Z)));
        const float Roll=Pick.FRand();
        if(Roll>=FindChance(true))continue;
        // Classify the candidate itself. The player's Indoors flag depends on navigation.
        if(Roll>=FindChance(false))
        {
            const int Col=FMath::FloorToInt(Site.X*.01)+1024,Row=FMath::FloorToInt(Site.Y*.01)+1024;
            const int Index=Col+Row*Lan::N;
            if(Col<0||Col>=Lan::N||!Roof.IsValidIndex(Index)||!Roof[Index]||
               !P.GetWorld()->LineTraceTestByChannel(Site+FVector(0,0,100),Site+FVector(0,0,1200),ECC_WorldStatic,Query))continue;
        }
        if(World.Drops.ContainsByPredicate([&](const FLanDrop& D){
            return D.Item.Id<0&&FVector::DistSquared(Site,D.Pos)<600.*600.;
        }))continue;
        if(P.GetWorld()->OverlapBlockingTestByChannel(Site+FVector(0,0,23),FQuat::Identity,ECC_Pawn,
            FCollisionShape::MakeBox(FVector(18,18,20)),Query))continue;
        int Kind=Finds[Pick.RandRange(0,Finds.Num()-1)];
        if(Pick.FRand()<.46f)Kind=Pick.RandRange(13,15);
        FLanDrop& Drop=World.Drops.AddDefaulted_GetRef();
        Drop.Item.Id=Cell;Drop.Item.Kind=Kind;Drop.Pos=Site;Drop.Yaw=Pick.FRandRange(0,360);
        Known.Add(Cell);
        if(Known.Num()>=FindLimit)return;
    }
}

bool FLanwan::RoomOpen(int J)const
{
    const auto& R=Rooms[J];
    const int Key=20000+J,Hour=int(World.Time/3600)%24,Role=R.Role;
    const bool Continuous=Role==4||Role==3||Role==6;
    const bool Dead=World.Injuries.FindRef(Key)>=100;
    // Preparation follows the three meal periods. Stagger opening,
    // visitors and the final wash-up within a walking neighbourhood.
    const int VillageHour=(Hour+24-R.WorkOffset%3)%24;
    const bool Meal=VillageHour==6||(VillageHour>=10&&VillageHour<=12)||
        (VillageHour>=16&&VillageHour<19);
    bool Open=R.Service>=0?Transit.Plans[R.Service].AtWork():
        R.Village&&R.Rota==4?Meal:R.Appearance>=0?(R.Rota==2||(R.Rota==1?(Hour>=6&&Hour<22):
        R.Rota==3?(Hour>=8&&Hour<23):(Hour>=7+R.WorkOffset%3&&Hour<18+R.WorkOffset%4))):
        Role==0?AtHome(J):Continuous?true:
        Role==2?(Hour>=5||J%4==0):((Hour>=7&&Hour<21)||J%7==1);
    const int Who=World.Community.Index(Key);
    if(Who>=0&&Role!=0&&!Dead&&R.Service<0)
    {
        const auto& Life=World.Community;
        const auto& Person=Life.People[Who];
        const bool House=R.Village&&(R.RuralTrade>=10||R.RuralTrade==8);
        Open=House?(!Person.AtWork(Life.Minute)&&Person.Home==10000+R.FarmLot):
            (Life.CanServe(Key)&&(!R.Village||R.Rota!=4||Meal));
    }
    return Open;
}
void FLanwan::Businesses(ARidgePawn& P,float Dt)
{
    auto* Map=P.Island.Get();auto* Scene=P.GetWorld();
    const FVector Here=P.GetActorLocation(),Lift(0,0,89);
    const double Now=World.Time;
    if(FVector::DistSquared2D(Here,LastHouse)>650.*650.||FMath::Abs(Here.Z-LastHouse.Z)>147)
    {
        LastHouse=Here;
        auto Close=[&](int J)
        {
            const auto& At=Rooms[J].A;
            return FVector::DistSquared2D(Here,At)<FMath::Square(CharacterRange::Interior.Cm(true)+700.)&&FMath::Abs(Here.Z-At.Z)<450;
        };
        // Keep figures from the previous neighbourhood alive for one final
        // check so that the exit, death and cover controllers can release them.
        NearbyRooms.RemoveAllSwap([&](int J){return !Rooms.IsValidIndex(J)||!Rooms[J].Figure||Close(J);},
                                  EAllowShrinking::No);
        RoomIndex.Nearby(Here,[&](int J){if(Close(J))NearbyRooms.Add(J);},3);
        NearbyRooms.Sort([&](int A,int B)
        {
            const double L=FVector::DistSquared(Here,Rooms[A].A),R=FVector::DistSquared(Here,Rooms[B].A);
            return L==R?A<B:L<R;
        });
    }
    FlatsTick(P);
    int Loading=4,Visible=0;
    FCollisionQueryParams Q(NAME_None,false,&P);
    for(auto& Space:PersonalSpace)if(Space.Value.IsValid())Q.AddIgnoredComponent(Space.Value.Get());
    for(int J:NearbyRooms)
    {
        auto& R=Rooms[J];int Key=20000+J;
        const bool Dead=World.Injuries.FindRef(Key)>=100;
        const int Hour=int(Now/3600)%24;
        const int Role=R.Role;
        const bool Continuous=Role==4||Role==3||Role==6;
        const int Who=World.Community.Index(Key);
        const bool Open=RoomOpen(J);
        double Dist=FVector::Dist2D(Here,R.A);
        auto Hide=[&]()
        {
            if(!R.Figure)return;
            const int Look=Who>=0?World.Community.People[Who].Origin.Art:12+J%3;
            Leave(P,Key,R.Figure,R.Feet,R.Heading,World.Community.Outfit(Key,Look),Look);
        };
        if(Dead)
        {
            const int Look=Who>=0?World.Community.People[Who].Origin.Art:12+J%3;
            // Fall clear of the chair, not through it.
            if(R.Figure&&R.AtDesk&&R.Activity<8)R.Feet=R.A-FRotator(0,R.StationYaw,0).Vector()*96.;
            Lay(P,Key,R.Figure,R.Feet,R.Heading,World.Community.Outfit(Key,Look),Look);
            continue;
        }
        if(InBed(Key)||Watching(Key)||Guests.Contains(Key)||World.Community.Away(Key,World.Time)){Hide();R.Way.Reset();continue;}
        if(!Open||Dist>CharacterRange::Interior.Cm(R.Figure.IsValid())||FMath::Abs(Here.Z-R.A.Z)>222||(Visible>=44&&!R.Figure))
        {Hide();continue;}
        const double T=FMath::Fmod(Now/24.+J*7.5,23.);
        bool Fright=Fear.FindRef(Key)>Now;
        const bool Answer=J==Guest&&AnswerBy>Now;
        const bool Serve=!Fright&&Hail.FindRef(Key)>Now&&(!Answer||FVector::Dist2D(R.Feet,R.B)<25);
        const bool Hold=Cover.FindRef(Key)>Now;
#include "OfficeShift.inl"
        FVector MoveTarget=Answer||T<11?R.B:R.A;
        const FVector Entry=R.Village?R.Landing:Doors[R.Door];
        const int Window=int((Now+J*613)/2400);
        const bool Out=Fright||(!World.Community.Bound&&!R.Village&&!Continuous&&Role!=0&&((Window+J)%5==0));
        if(Out&&R.Figure&&NextTrip<=Now&&R.Shift!=Window&&R.Way.IsEmpty()&&
           FMath::Abs(Entry.Z-R.Feet.Z)<120&&FVector::DistSquared2D(Entry,R.Feet)<1900.*1900.)
        {
            NextTrip=Now+18;R.Shift=Window;
            R.Way=Outing(P,R.Feet,Entry);R.Leg=0;R.GoingHome=false;
        }
        if(!R.Way.IsEmpty())
        {
            if(!R.Way.IsValidIndex(R.Leg))R.Way.Reset();
            else
            {
                MoveTarget=FVector(R.Way[R.Leg],R.Feet.Z);
                if(FVector::Dist2D(MoveTarget,R.Feet)<14)
                {
                    if(R.GoingHome)--R.Leg;
                    else if(R.Leg<R.Way.Num()-1)++R.Leg;
                    else if(!Fright)
                    {
                        int& Balance=World.Purses.FindOrAdd(Key,48);
                        if(Balance>=6){Balance-=6;World.Purses.FindOrAdd(R.TillKey())+=6;Hail.Add(Key,Now+57);}
                        R.GoingHome=true;--R.Leg;
                    }
                }
            }
        }
        else if(Fright)MoveTarget=Entry;
        if(!R.Figure)
        {
            if(Dead||!Loading)continue;
            bool Found=false;
            if(!Enter(P,Key,R.Figure,R.Feet,R.Heading,R.A,World.Community.Outfit(Key,12+J%3),12+J%3,6800.,
                Who>=0&&World.Community.People[Who].Origin.HasStation()?0:INDEX_NONE))continue;
            Found=R.Figure.IsValid();
            const FVector Right=(R.B-R.A).GetSafeNormal2D().RotateAngleAxis(90,FVector::UpVector);
            for(int Try=0;Try<25&&!Found;++Try)
            {
                const double Along[]={0.,1.,.5,-.22,1.22};
                const double Side[]={0.,45.,-45.,156.,-156.};
                FVector Site=FMath::Lerp(R.A,R.B,Along[Try%5])+Right*Side[Try/5];
                if(FVector::Dist2D(Site,Here)<82)continue;
                FHitResult Ground;
                if(!Scene->LineTraceSingleByChannel(Ground,Site+Lift,Site-Lift,ECC_Pawn,Q)||
                    Ground.ImpactNormal.Z<.75||FMath::Abs(Ground.ImpactPoint.Z-R.A.Z)>25)continue;
                Site.Z=Ground.ImpactPoint.Z+1;
                if(Scene->OverlapBlockingTestByChannel(Site+Lift,FQuat::Identity,ECC_Pawn,FCollisionShape::MakeCapsule(25,78),Q))continue;
                if(NearbyRooms.ContainsByPredicate([&](int K){return Rooms[K].Figure&&FVector::DistSquared(Rooms[K].Feet,Site)<76.*76.;}))continue;
                R.Feet=Site;Found=true;break;
            }
            if(!Found||(!R.Figure&&Observed(P,R.Feet,6800.)))continue;
            --Loading;
        }
        FVector Offset=Escape(Key,R.Feet,MoveTarget)-R.Feet;
        const bool Walk=!Dead&&!Serve&&!Hold&&Offset.Size2D()>9&&(!R.Way.IsEmpty()||Fright||Answer||T<4||(T>=11&&T<15));
        FVector Next=R.Feet;
        if(Walk)Next+=Offset.GetSafeNormal2D()*FMath::Min(Offset.Size2D(),FMath::Min(.05f,Dt)*(Fright?299.:109.));
        FHitResult Floor;
        bool Clear=Scene->LineTraceSingleByChannel(Floor,Next+Lift,Next-Lift,ECC_Pawn,Q)&&Floor.ImpactNormal.Z>.74;
        if(Clear)
        {
            Next.Z=Floor.ImpactPoint.Z+1;
            Clear=FMath::Abs(Next.Z-R.Feet.Z)<31&&!Scene->SweepTestByChannel(R.Feet+Lift,Next+Lift,FQuat::Identity,ECC_Pawn,FCollisionShape::MakeCapsule(24,76),Q);
        }
        if(!Clear&&!R.Figure)continue;
        if(!Clear&&!R.Way.IsEmpty())R.Way.Reset();
        bool Moving=Walk&&Clear&&FVector::Dist2D(Next,Here)>67;
        if(Moving||!R.Figure)R.Feet=Next;
        const int Uniform[]={J%8,12+(R.Appearance>=0?R.Appearance:J%3),8+J%4,12+J%4,17,8+J%4,20+J%3};
        const int Work[]={0,5,8,5,5,11,0};
        int Clip=Dead?7:Hold?9:Serve?3:Moving?(Fright?2:1):Work[Role];
        int Tick=int(Now*1.25+J*37);
        if(!Dead&&!Hold&&!Serve&&!Moving&&!Answer&&!Fright)
        {
            // Time the transitions from a stopped part of the existing room route.
            const int Still=T>=15?int((T-15)*30):T>=4&&T<11?int((T-4)*30):-1;
            Clip=ResidentPose::Idle;
            if(Still>=0)
            {
                Tick=Still;
                if(Role==5)Clip=ResidentPose::Repair;
                else if(Role==0)
                {
                    using Neighbours::EHomeLife;
                    const auto Doing=Who>=0?World.Community.HomeLife(Who,Now):EHomeLife::Relax;
                    Clip=Doing==EHomeLife::Stretch?ResidentPose::SquatCycle:Doing==EHomeLife::Chores?
                        (T>=15?ResidentPose::Repair:ResidentPose::Pickup):Doing==EHomeLife::Read||Doing==EHomeLife::Relax?
                        ResidentPose::Idle:ResidentPose::Reach;
                }
                else if(Role==4||Role==6)Clip=ResidentPose::Idle;
                else Clip=J%2?ResidentPose::Pickup:ResidentPose::Reach;
                if(Role==0&&T>=15)
                {
                    const int WindowId=int((Now/24.+J*7.5)/23.);
                    if(R.RestWindow!=WindowId)
                    {
                        // Test the support behind the hips. Do not sit in mid-air or lie through a wall.
                        R.RestWindow=WindowId;
                        R.RestClip=-1;
                        const FVector Back=-FRotator(0,R.Heading,0).Vector();
                        const FVector Support=R.Feet+Back*34;
                        FHitResult Seat;
                        if(Scene->LineTraceSingleByChannel(Seat,Support+Lift,Support-FVector(0,0,7),ECC_Pawn,Q)
                           &&Seat.ImpactNormal.Z>.94)
                        {
                            const double Height=Seat.ImpactPoint.Z-R.Feet.Z;
                            if(Height>=39&&Height<=46)
                                R.RestClip=J%2?ResidentPose::SeatConversation:ResidentPose::SeatRest;
                            else if(Height<3&&(Hour>=22||Hour<6)&&J%4==0&&
                                !Scene->OverlapBlockingTestByChannel(R.Feet+FVector(0,0,39),FQuat::Identity,ECC_Pawn,
                                    FCollisionShape::MakeBox(FVector(125,125,34)),Q))
                                R.RestClip=ResidentPose::RestCycle;
                        }
                    }
                    if(R.RestClip>=0)Clip=R.RestClip;
                }
                if(Still>=ClipCount[Clip])Clip=ResidentPose::Idle;
            }
        }
        const int Frame=ClipStart[Clip]+Tick%ClipCount[Clip];
        const double IdleFace=R.Village?(R.B-R.A).Rotation().Yaw+(R.RuralTrade==9?-90:90):
            (R.B-R.A).Rotation().Yaw+(J%2?90:-90);
        double Face=Serve?(Here-R.Feet).Rotation().Yaw:Moving?Offset.Rotation().Yaw:IdleFace;
        if(!Dead&&!Hold)R.Heading=FMath::FixedTurn(R.Heading,Face,Dt*300);
        R.Timer-=Dt;
        // An apron, jumper or shirt must not make a cashier follow an
        // office shift. Keep the household/clinic/shop schedule above and
        // retain the original security roles and witness identifiers.
        int Art=Uniform[Role];
        FString Dress;
        if(R.Appearance>=0)Dress=R.WorkSkin();
        else if(Role!=4&&Role!=6&&!OfficeMoves.IsEmpty()&&(Map->FabricVersion==8133||Map->ClassicFittings))
        {
            int Model=ResidentPose::Model(Art);
            if(Model==3)Model=(J+R.Door)%3;
            Art=12+Model;
            const int Cut=Role==3?1:Role==5?2:Role==1?J%2:1+(J+R.Door)%2;
            Dress=FString::Printf(TEXT("W%d%d"),Model,Cut);
        }
        else Dress=FString::Printf(TEXT("Q%02d"),Art);
        if(Who>=0)Dress=ResidentPose::WithMesh(Dress,ResidentPose::MeshId(World.Community.People[Who].Origin.Skin));
        const int Pose=Dead?FallFrame(P,Key,Art,R.Feet):StrideFrame(P,Key,Art,R.Feet,Clip,Frame);
        Map->StreetPose(R.Figure,Dress,R.Feet,R.Heading,Moves.GetData(),
            Pose,R.Timer<=0);
        if(R.Timer<=0)R.Timer=Dead||Fright||Dist<1550?.023f:Dist>3400?.125f:.05f;
        ++Visible;
    }
}

void FLanwan::Daily(ARidgePawn& P,float Dt)
{
    RestTick(P);
    Businesses(P,Dt);
    AnswerAfterWaking(P);
    if(World.Time<SceneAt)return;
    SceneAt=World.Time+2.4;
    Locals.Reset();Listener=-1;
    const FVector Eye=P.Eye->GetComponentLocation(),Look=P.GetControlRotation().Vector();
    FCollisionQueryParams Query(NAME_None,false,&P);
    for(auto& Space:PersonalSpace)if(Space.Value.IsValid())Query.AddIgnoredComponent(Space.Value.Get());
    double Best=.69;
    auto Add=[&](int Key,FVector Feet,bool Guard,bool Ask)
    {
        if(World.Injuries.FindRef(Key)>=100)return;
        Locals.Add({Feet,Key,Guard});
        FVector To=Feet+FVector(0,0,134)-Eye;
        if(!Ask||To.SizeSquared()>390.*390.)return;
        // Prefer the face the player points at. A nearer shoulder at the
        // edge of a group should not steal a reply from across the table.
        const double Range=To.Size();
        const double Alignment=(To|Look)/FMath::Max(1.,Range);
        if(Alignment<=.69+Range*.00022)return;
        const double Offset2=FMath::Max(0.,1.-Alignment*Alignment)*Range*Range;
        double Dot=Alignment-Range*.000054;
        if(Offset2<24.*24.)Dot+=.060;
        if(World.Time<ChatEnd&&World.Community.Index(Key)==TalkingTo&&
           TalkingTo>=0&&Offset2<32.*32.)Dot+=.023;
        if(Dot>Best&&!P.GetWorld()->LineTraceTestByChannel(Eye,Eye+To,ECC_Visibility,Query))
        {Best=Dot;Listener=Key;}
    };
    for(int I=0;I<Street.Num();++I)if(Street[I].Performer)
        Add(I,World.Town[I].Feet,I>=17&&I<=19,true);
    for(const auto& Person:Guests)if(Person.Value.Figure)
        Add(Person.Key,Person.Value.Feet,false,true);
    for(const auto& Person:Traces)if(Person.Value.Figure)
        Add(Person.Key,Person.Value.Feet,false,Person.Key<10010||Person.Key>=20000);
    for(int J:LocalTraffic)
    {
        auto& A=Travellers[J];
        if(Guests.Contains(A.PersonKey())||World.Community.Away(A.PersonKey(),World.Time))continue;
        if(A.Figure)Add(A.PersonKey(),A.Feet,A.Police,true);
        if(A.Vehicle.IsValid()&&A.Police&&!A.Parked)Add(A.PersonKey(),A.VehiclePoint(),true,false);
    }
    for(int J:NearbyRooms)if(Rooms[J].Figure)Add(20000+J,Rooms[J].Feet,Rooms[J].Role==4||Rooms[J].Role==6,true);
    for(int B:Bedrooms.Nearby)
    {
        const auto& Bed=Bedrooms.Beds[B];
        if(Bed.Figure)Add(World.Community.Key(Bed.Index),Bed.Feet,false,false);
    }
    for(int I=0;I<6;++I)if(!CabinFeet[I].IsZero()&&!Guests.Contains(10000+I))
        Add(10000+I,CabinFeet[I],I==5,true);
    if(Pursuit.OnFoot()&&Pursuit.Officers[0].Figure)Add(10010,Pursuit.Officers[0].Feet,true,false);
    for(const auto& Unit:Units)for(int J=0;J<Unit.Crew;++J)
        if(Unit.OnFoot()&&Unit.Officers[J].Figure)Add(Unit.FirstKey+J,Unit.Officers[J].Feet,true,false);
    if(Bandit)Add(10020,World.Suspect,false,false);
    Separate(P);
    if(Listener!=OfferFrom)OfferEnd=0;
    ExpirePersonal(P.GetActorLocation());
}

int FLanwan::Book(int Key)const
{
    // A permutation keeps two residents from drawing the same first assignment.
    int Offset=Key>=20000?4400+Key-20000:Key>=10000?4300+Key-10000:Key;
    int Pick=int((int64(Offset)*3781+int64(World.Memories.FindRef(Key))*2731+17)%Tales.Num());
    for(int Trial=0;Trial<64;++Trial)
    {
        bool Clash=RecentOffers.ContainsByPredicate([&](const FIntPoint& Entry){
            return Entry.Y/128==Pick/128;
        });
        for(const auto& Pair:World.Contracts)
        {
            const int Other=Pair.Value.Story;
            if(Other/128==Pick/128){Clash=true;break;}
        }
        if(!Clash)return Pick;
        Pick=(Pick+128*13)%Tales.Num();
    }
    return Pick;
}
void FLanwan::StartRequest(int Who,int FromPerson,int Story)
{
    auto& Job=World.Contracts.FindOrAdd(Who);
    Job=FIslandRequest();Job.Source=FromPerson;Job.Story=Story;
    FRandomStream Rng(Story*4891+41);
    Job.First=Rng.RandRange(1,238);Job.Last=Rng.RandRange(1,238);
    if(Who>=0)
    {
        // Public jobs are offered near the applicant, not always downtown.
        const int32 Region=PeerRegion(World.Town[Who].Feet);
        auto NearbyDoor=[&](FVector QueryStart,int Skip)
        {
            double Best=MAX_dbl;int Pick=INDEX_NONE;
            for(int K=1;K<Doors.Num();++K)
            {
                if(K==Skip||Doors[K].IsZero())continue;
                double D=FVector::Dist2D(QueryStart,Doors[K]);
                if(D<1200)continue;
                D*=Rng.FRandRange(.5f,1.f);
                if(D<Best&&PeerAccess(Region,Doors[K])){Best=D;Pick=K;}
            }
            return Pick;
        };
        Job.First=NearbyDoor(World.Town[Who].Feet,World.Town[Who].Stop);
        if(Job.First>0)Job.Last=NearbyDoor(Doors[Job.First],Job.First);
        if(Job.First<=0||Job.Last<=0){World.Contracts.Remove(Who);return;}
    }
    else
    {
        const FVector Here=World.People.FindChecked(Id).Position;
        for(int I=0;I<96;++I)
        {
            double Dist=FVector::Dist2D(Here,Doors[Job.First]);
            if(Dist>2600&&Dist<43000)break;
            Job.First=Rng.RandRange(1,238);
        }
        for(int I=0;I<96;++I)
        {
            double Dist=FVector::Dist2D(Doors[Job.First],Doors[Job.Last]);
            if(Dist>2600&&Dist<57000)break;
            Job.Last=Rng.RandRange(1,238);
        }
        if(Job.Last==Job.First)Job.Last=1+Job.First%238;
    }
    if(Who<0&&FromPerson>=0&&FromPerson<24&&Job.First!=Quay::Posts[FromPerson].Work)
        Job.Last=Quay::Posts[FromPerson].Work;
    if(Who<0&&Travellers.IsValidIndex(World.TravelSlot(FromPerson)))
    {
        const auto& Host=Travellers[World.TravelSlot(FromPerson)];
        if(Host.Home>0&&Doors.IsValidIndex(Host.Home)&&Host.Destination>0&&Doors.IsValidIndex(Host.Destination))
        {
            Job.Last=Host.Destination;
            if(Job.First==Job.Last)Job.First=Host.Home;
        }
    }
    Job.Deadline=World.Time+21600+Story%4*3600;
    Hail.Add(FromPerson,World.Time+81);
}
void FLanwan::Finish(int Who)
{
    auto& Job=World.Contracts.FindChecked(Who);
    int Fee=85+Job.Story%8*11;
    if(Who<0)
    {
        auto& Account=World.People.FindChecked(Id);
        Account.Cash+=Fee;++Account.Trust;
        const int Prize=Lan::TaskItem(Job.Story);
        Lan::AddStack(Account.Vault,FLanItem{++World.Serial,Prize});
        Say(Lan::Label(Prize)+TEXT(" x1 已入仓库   ")+FString::Printf(TEXT("+%d 岛元   "),Fee)+Aftermath(Job.Source,true));MessageTime=9;
        GiveCard(Job.Source);
    }
    else
    {
        auto& Peer=World.Peers[Street[Who].Peer];
        Peer.Cash+=Fee;++Peer.Jobs;++Peer.Trust;
        Peer.Collection.Add(FLanItem{++World.Serial,Lan::TaskItem(Job.Story)});
        auto& Run=World.Sortie(Peer.Id);
        ++Run.Completed;Run.Goal=0;
    }
    ++World.Memories.FindOrAdd(Job.Source);
    if(Who<0)EndPersonal(Who);else World.Contracts.Remove(Who);
}

void FLanwan::AskResident(ARidgePawn& P,int I)
{
    auto& C=World.Town[I];
    auto& Agent=World.Peers[Street[I].Peer];
    C.Until=World.Time+95;
    auto* Task=World.Contracts.Find(I);
    if(Task&&World.Time>=Task->Deadline){World.Contracts.Remove(I);Task=nullptr;}
    if(!Task)
    {
        int Contact=-1;double Distance=580;
        for(int J=0;J<24;++J)
        {
            const auto& Voice=World.Town[J];
            double D=FVector::Dist(Voice.Feet,C.Feet);
            bool Taken=false;
            for(const auto& Other:World.Contracts)if(Other.Value.Source==J){Taken=true;break;}
            if(Taken||D>=Distance||World.Injuries.FindRef(J)>=100||Fear.FindRef(J)>World.Time)continue;
            if(FVector::Dist2D(P.GetActorLocation(),C.Feet)<5000&&P.GetWorld()->LineTraceTestByChannel(
                C.Feet+FVector(0,0,119),Voice.Feet+FVector(0,0,119),ECC_Visibility,FCollisionQueryParams(NAME_None,false,&P)))continue;
            Contact=J;Distance=D;
        }
        if(Contact<0)
        {
            for(int J=0;J<24;++J)
            {
                int Slot=(I*53+Agent.Jobs*29+int(World.Time/60)+J*17)%384;
                if(!Take(I,Slot,Issue(Slot)))continue;
                Agent.Leave=World.Time;Agent.To=C.Target=World.Contracts.FindChecked(I).First;
                return;
            }
            for(int J=0;J<24;++J)
            {
                int Pick=(I*17+J*11+Agent.Jobs*7+int(World.Time/300))%24;
                if(World.Injuries.FindRef(Pick)>=100||World.Town[Pick].Stop==C.Stop)continue;
                C.Target=World.Town[Pick].Stop;break;
            }
            return;
        }
        const int Story=Book(Contact);
        StartRequest(I,Contact,Story/8*8+Method(Contact,Story%8));
        if(!World.Contracts.Contains(I))return;
        Street[Contact].ChatUntil=Hail.FindRef(Contact);
        Street[I].ChatUntil=World.Time+49;
        Task=World.Contracts.Find(I);Agent.Leave=World.Time;
    }
    int TaskStop=Task->Stage==1?Task->Last:Task->First;
    if(C.Stop==TaskStop)
    {
        if(!Task->Since){Task->Since=World.Time;Hail.Add(I,World.Time+58);return;}
        if(World.Time-Task->Since<((Task->Story%8==7)?240:95))return;
        Task->Since=0;
        if(++Task->Stage>=(Task->Story%8==5?3:2)){Finish(I);return;}
        TaskStop=Task->Stage==1?Task->Last:Task->First;
    }
    Agent.To=C.Target=TaskStop;
}

FString FLanwan::Instruction(const FIslandRequest& R)const
{
    if(R.Fight==3)return TEXT("阿凯的复仇   /   击杀老李   警方会追查");
    if(R.Fight==1)return TEXT("击杀袭击者   /   ")+Resident(10020);
    if(R.Fight==2)return TEXT("击杀一名活尸   /   保护居民");
    TArray<FString> Words;Tales[R.Story].ParseIntoArray(Words,TEXT("|"));
    FString Task=R.Stage==2?FString(TEXT("返回首处复核")):Words[2+R.Stage];
    int Target=R.Stage==1?R.Last:R.First;
    return Task+TEXT("   /   ")+Addresses[Target];
}
int FLanwan::NewOffer(int Resident)
{
    const int BaseStory=Book(Resident);
    const int Story=BaseStory/8*8+Method(Resident,BaseStory%8);
    if(RecentOffers.Num()>=24)RecentOffers.RemoveAt(0);
    RecentOffers.Emplace(Resident,Story);
    return Story;
}
void FLanwan::Inquiry(ARidgePawn& P,int WitnessKey)
{
    auto* Task=World.Contracts.Find(-1);
    if(!Task||Task->Fight)return;
    auto& Account=World.People.FindChecked(Id);
    int Door=Task->Stage==1?Task->Last:Task->First;
    auto Route=[&](){Mark=Door;Navigate(FVector2D(Doors[Door]),Door);JobRoute=Generation;};
    const int Mode=Task->Story%8;
    if((Mode==1&&!Task->Stage)||(Mode==7&&Task->Stage))
    {
        if(!Task->Since)Task->Since=World.Time;
        if(World.Time-Task->Since<(Mode==1?144:240)){Say(TEXT("保持在场，信号稳定后再次确认"));return;}
    }
    if(Mode==2&&bool(Torch.IsValid()&&Torch->IsVisible())!=(!Task->Stage)){Say(TEXT("请检查手电状态"));return;}
    if(Mode==3&&!Task->Stage)
    {
        if(WitnessKey<0||WitnessKey!=Listener||WitnessKey==Task->Source){Say(TEXT("请面向附近另一位居民按 F 请其作证"));return;}
        Hail.Add(WitnessKey,World.Time+68);
    }
    if(Mode==4)
    {
        int Sample=Account.Bag.IndexOfByPredicate([](const FLanItem& I){return I.Cell>=0&&I.Kind>0&&I.Kind<Lan::Pass&&Lan::Type(I.Kind)==16&&I.Kind!=7&&I.Kind!=8;});
        if(Sample<0){Say(TEXT("需要携带一件普通物品"));return;}
        if(Task->Stage&&--Account.Bag[Sample].Count<=0)Account.Bag.RemoveAt(Sample);
    }
    if(Mode==6&&World.WantedUntil>World.Time){Say(TEXT("先解除通缉"));return;}
    Task->Since=0;
    if(++Task->Stage>=(Mode==5?3:2)){Finish(-1);return;}
    Door=Task->Stage==1?Task->Last:Task->First;Route();
    Say(Task->Stage==1?Aftermath(Task->Source,false):FString(TEXT("回到最初的地点确认")));MessageTime=8;
}


void FLanwan::Wound(ARidgePawn& P,int Key,int Damage)
{
    int& HealthLost=World.Injuries.FindOrAdd(Key);
    if(HealthLost>=100)return;
    FIslandRun* Run=World.Town.IsValidIndex(Key)?World.ActiveRun(World.Town[Key].Skin):nullptr;
    if(Run&&Run->Exited)return;
    if(Run)Damage=Run->Absorb(Damage,false);
    HealthLost=FMath::Min(100,HealthLost+Damage);
    if(Run)Run->Kit.Hp=100-HealthLost;
    if(Run&&Damage>0)OperatorVoice(P,Key,HealthLost>=100);
    if(Run&&HealthLost>=100&&Street.IsValidIndex(Key)&&Street[Key].Peer>=0)
    {
        Run->Settle(World.Peers[Street[Key].Peer],World.Drops,World.Town[Key].Feet,false,World.Serial);
        ReportOperator(Key,true);
    }
    World.Community.Damage(Key,HealthLost);
    if(HealthLost<100&&Fear.FindRef(Key)>World.Time)
        if(const auto* B=Guests.Find(Key);B&&B->Figure)World.Community.LeaveDanger(Key,B->Feet,Fear.FindRef(Key));
    if(HealthLost>=100)
    {
        ++World.Fatalities;World.FatalAt.Add(Key,World.Time);
        if(Key==10020){World.Site=0;World.SuspectHP=0;}
        World.Contracts.Remove(Key);
    }
}
void FLanwan::Wave(ARidgePawn& P)
{
    auto* Map=P.Island.Get();
    ++World.Wave;
    World.OutbreakStart=World.Time;
    World.ScheduleOutbreak();
    ClearUnits(P);
    for(int J=0;J<Bodies.Num();++J)
    {
        auto& B=Bodies[J];auto& Z=World.Wild[J];
        if(B.Hit.IsValid())B.Hit->DestroyComponent();
        if(B.Figure)Map->StreetPose(B.Figure,FString(),Z.Position,0,nullptr,0,false);
        ReactionUntil.Remove(100000+J);
    }
    Bodies.Reset();World.Wild.Reset();
    Populate(P);
    InitWild(P);
    CueAt(P,TEXT("Outbreak"),P.Eye->GetComponentLocation(),.36f);
    Dispatch(&P);
    const auto* ThreatSite=Map?Map->Shores.Directory.Find(World.Chronicle.Emergency):nullptr;
    if(ThreatSite)Say(FString::Printf(TEXT("感染警报   /   第 %d 波    避开%s附近"),World.Wave,*ThreatSite->Title));
    else Say(FString::Printf(TEXT("感染警报   /   第 %d 波    请寻找掩护"),World.Wave));
}


int FLanwan::ServiceKind(int Key)const
{
    if(Key<20000||!Rooms.IsValidIndex(Key-20000)||!World.Community.CanServe(Key))return -1;
    auto& Room=Rooms[Key-20000];
    int Index=((Room.Village?Room.FarmLot:Room.Door)+int(World.Time/21600))%6;
    const int Meals[]={41,49,35,38,47,65};
    const int Goods[]={14,13,15,141,142,219};
    if(Room.Role==2)return Meals[Index];
    if(Room.Role==5)return Goods[Index];
    if(Room.Role==3)return Index%2?2:5;
    return -1;
}
void FLanwan::CounterService(FLanRunner& R,int Key)
{
    const int Kind=ServiceKind(Key);
    if(Kind<0||World.Injuries.FindRef(Key)>=100||Fear.FindRef(Key)>World.Time)return;
    int Price=Lan::Price(Kind);
    if(Hail.FindRef(Key)<World.Time)
    {
        Hail.Add(Key,World.Time+175);
        Motion.Hands.Play(IslandActions::EHands::Speak,1.16);
        Say(FString::Printf(TEXT("%s   %d 岛元    再次交谈购买"),*Lan::Label(Kind),Price));return;
    }
    if(R.Cash<Price){Say(TEXT("现金不足"));return;}
    if(!R.Put({World.Serial+1,Kind})){Say(TEXT("背包空间不足"));return;}
    Motion.Hands.Play(IslandActions::EHands::Take,1.24,Kind);
    R.Cash-=Price;++World.Serial;
    World.Purses.FindOrAdd(Rooms[Key-20000].TillKey())+=Price;
    World.Community.Trade(Key,FMath::Max(1,Price/5));
    Hail.Remove(Key);Say(TEXT("已购买   ")+Lan::Label(Kind));
}


// Only the immediate neighbourhood needs physical pawn blockers. Firearms retain their detailed hit zones.
void FLanwan::Separate(ARidgePawn& P)
{
    TSet<int> Active;
    for(const auto& Local:Locals)
    {
        if(FVector::DistSquared(P.GetActorLocation(),Local.Feet)>740.*740.)continue;
        if(Local.Key>=100&&Local.Key<10000&&Travellers.IsValidIndex(World.TravelSlot(Local.Key))&&
           Travellers[World.TravelSlot(Local.Key)].Vehicle.IsValid()&&!Travellers[World.TravelSlot(Local.Key)].Figure)continue;
        FVector At=Local.Feet+FVector(0,0,85);
        auto& Barrier=PersonalSpace.FindOrAdd(Local.Key);
        if(!Barrier.IsValid())
        {
            if(FVector::Dist2D(P.GetActorLocation(),At)<66)continue;
            auto* Shape=NewObject<UCapsuleComponent>(P.Island.Get());
            Shape->InitCapsuleSize(25,82);Shape->SetCollisionObjectType(ECC_Pawn);
            Shape->SetCollisionResponseToAllChannels(ECR_Ignore);Shape->SetCollisionResponseToChannel(ECC_Pawn,ECR_Block);
            Shape->SetCollisionEnabled(ECollisionEnabled::QueryOnly);Shape->SetGenerateOverlapEvents(false);
            Shape->CanCharacterStepUpOn=ECB_No;Shape->SetWorldLocation(At);Shape->RegisterComponent();
            Barrier=Shape;
        }
        Barrier->SetWorldLocation(At);Active.Add(Local.Key);
    }
    for(auto It=PersonalSpace.CreateIterator();It;++It)
    {
        if(Active.Contains(It.Key()))continue;
        if(It.Value().IsValid())It.Value()->DestroyComponent();
        It.RemoveCurrent();
    }
}

