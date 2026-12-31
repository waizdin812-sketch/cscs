namespace Isles
{
    inline int32 RetailChoice(int32 Choice)
    {
        if(Choice<0||Choice>=GunCount)return 0;
        static const TArray<int32> Codes=[]()
        {
            TArray<int32> Result;
            for(const TCHAR* Identity:RangeKeys)
            {
                const int32 Number=RidgeArmory().IndexOfByPredicate(
                    [&](const auto& Piece){return Piece.Key==FName(Identity);});
                Result.Add(-1-Number);
            }
            return Result;
        }();
        return Codes[Choice];
    }
    inline int32 StockNumber(int32 Site,int32 Product)
    {
        // Keep the daily retail allocation separate from civic freight.
        return 20000000+(Site-9000)*10000+Product+4096;
    }
    inline int32 CountOnHand(const FChronicle& Events,int32 Site,int32 Product,double Clock)
    {
        const int32 Column=StockNumber(Site,Product);
        return Events.Restock.FindRef(Column)>Clock?Events.Stock.FindRef(Column):Product<0?3:18;
    }
}

bool FLanwan::CounterTrade(FLanRunner& Runner,int32 StoreId,int32 ItemCode,bool Exchange)
{
    if(!ItemCode||ItemCode< -RidgeArmory().Num()||ItemCode>=Lan::Products||StoreId<9001||StoreId>9005)return false;
    bool Stocked=false;
    for(int32 Choice=0;Choice<Isles::GunCount;++Choice)
    {
        const int32 Model=Isles::RetailChoice(Choice);
        if(Model!=0&&(Model==ItemCode||(!Exchange&&Lan::PackFor(Model)==ItemCode)))Stocked=true;
    }
    if(!Stocked)return false;
    auto& Events=World.Chronicle;
    const int32 Column=Isles::StockNumber(StoreId,ItemCode);
    const int32 Available=Isles::CountOnHand(Events,StoreId,ItemCode,World.Time);
    if(Available<=0||Events.Closed.FindRef(StoreId)>World.Time)return false;
    // Work on the backpack copy until all individual ingredients, weight,
    // fitted slots and budget pass. Rejection never consumes a serial.
    auto Proposed=Runner;
    if(Exchange)
    {
        if(!Lan::PayParts(Proposed.Bag,ItemCode))return false;
    }
    else
    {
        const int32 Amount=Lan::Price(ItemCode);
        if(Amount<1||Proposed.Cash<Amount)return false;
        Proposed.Cash-=Amount;
    }
    FLanItem Line{World.Serial+1,Lan::Kind(ItemCode)};
    if(ItemCode<0)
    {
        Line.Loaded=RidgeArmory()[-1-ItemCode].Rounds;
        Line.Spare=2*Line.Loaded;
    }
    if(!Proposed.Put(Line))return false;
    Runner=MoveTemp(Proposed);
    ++World.Serial;
    if(ItemCode<0)World.Models.Add(Line.Id,RidgeArmory()[-1-ItemCode].Key.ToString());
    Events.Stock.Add(Column,Available-1);
    Events.Restock.Add(Column,(FMath::FloorToDouble(World.Time/86400.)+1.)*86400.);
    return true;
}

bool FLanwan::Borrow(ARidgePawn& Pawn,const Isles::FSite& Centre)
{
    auto& Session=Training;
    if(Session.Active()||Session.Reel>=0.||Pawn.Health<1||InCar()||Panel||Inspect||Motion.Busy()||
       Pawn.Action>0||Pawn.Reload>0||Pawn.SwitchTime>0||Pawn.Fuse>0||!Centre.Open(World.Time)||
       Centre.Use!=TEXT("range")||World.Chronicle.Closed.FindRef(Centre.Code)>World.Time)return false;
    const FVector FootAt=(Pawn.GetActorLocation()-FVector(0,0,Pawn.GetSimpleCollisionHalfHeight()))*.01;
    if(!Isles::FPractice::Inside(Centre,FootAt))return false;
    const int32 Selected=Isles::RetailChoice(Session.Choice);
    if(!Selected)return false;
    const auto& Model=RidgeArmory()[-1-Selected];
    SyncGun(Pawn);
    Session.PriorSlot=Pawn.Slot;
    Session.LoanSlot=Model.Slot;
    Session.StoredModel=Pawn.Names[Model.Slot];
    Session.StoredInterval=Pawn.Interval[Model.Slot];
    Session.StoredRounds=Pawn.Ammo[Model.Slot];
    Session.StoredReserve=Pawn.Reserve[Model.Slot];
    Session.StoredCap=Pawn.Capacity[Model.Slot];
    Session.Place=Centre.Code;Session.Loan=Centre.Code;
    Session.Shots=0;Session.Score=0;Session.Last=0;Session.NewRecord=false;
    Session.Time=0.;Session.Remaining=Session.Mode==2?18.:90.;Session.Marks.Reset();
    for(auto& HoleMarker:Session.Holes)if(HoleMarker.IsValid())HoleMarker->DestroyComponent();
    Session.Holes.Reset();
    ActiveGun=0;
    Armed=true;
    Pawn.Zoom=false;Pawn.Firing=false;
    Pawn.Pending=Model.Slot;
    Pawn.Names[Model.Slot]=Model.Key;
    Pawn.Interval[Model.Slot]=Model.Interval;
    Pawn.Capacity[Model.Slot]=Model.Rounds;
    Pawn.Ammo[Model.Slot]=FMath::Min(10,Model.Rounds);
    Pawn.Reserve[Model.Slot]=10-Pawn.Ammo[Model.Slot];
    Pawn.Equip();Pawn.SwitchTime=.33f;
    return true;
}

void FLanwan::ReturnLoan(ARidgePawn& Pawn,bool Scored)
{
    auto& Session=Training;
    if(!Session.Active())return;
    const int32 Prior=Session.PriorSlot;
    const int32 TempSlot=Session.LoanSlot;
    Session.Loan=0;
    Pawn.Firing=false;Pawn.Action=0;Pawn.Reload=0;Pawn.Zoom=false;
    Pawn.SwitchTime=0;Pawn.Aim=0;
    Pawn.Names[TempSlot]=Session.StoredModel;
    Pawn.Interval[TempSlot]=Session.StoredInterval;
    Pawn.Capacity[TempSlot]=Session.StoredCap;
    Pawn.Ammo[TempSlot]=Session.StoredRounds;
    Pawn.Reserve[TempSlot]=Session.StoredReserve;
    Pawn.Pending=Prior;Pawn.Slot=Prior;
    // Force removal of the borrowed viewmodel even for empty hands.
    ActiveGun=MIN_int64;
    SyncGun(Pawn);
    if(Scored)
    {
        auto& BestScores=World.Chronicle.Books.FindOrAdd(Id).Best;
        int32& Record=BestScores.FindOrAdd(Session.Card());
        Session.NewRecord=Record<Session.Score;
        Record=FMath::Max(Record,Session.Score);
        Session.Reel=0.;
        Say(Session.NewRecord?TEXT("个人新纪录   靶纸回收中"):TEXT("本轮结束   靶纸回收中"));
        Interval=11.f;
    }
    else
    {
        Session.Reel=-1.;
        Session.Marks.Reset();
        Say(TEXT("试用结束   已归还并恢复随身装备"));
    }
}

bool FLanwan::PracticeAim(ARidgePawn& Pawn) const
{
    if(!Training.Active()||Training.Shots>=10||Training.Remaining<=0.||!Pawn.Island.IsValid()||
       !Pawn.GetController()||!Training.Paper.IsValid())return false;
    const auto* Site=Pawn.Island->Shores.Directory.Find(Training.Loan);
    const FVector Feet=(Pawn.GetActorLocation()-FVector(0,0,Pawn.GetSimpleCollisionHalfHeight()))*.01;
    if(!Site||!Isles::FPractice::Inside(*Site,Feet))return false;
    FVector OriginAt;FRotator LookAt;
    Pawn.GetController()->GetPlayerViewPoint(OriginAt,LookAt);
    FVector2D Offset;
    if(!Isles::FPractice::Plane(OriginAt,LookAt.Vector(),Training.Surface,Offset))return false;
    const FVector Spot=Training.Surface+FVector(Offset.X,0,Offset.Y);
    // An intervening character, a divider or the desk disables rental fire.
    FHitResult Contact;
    const bool BlockedSight=Pawn.GetWorld()->LineTraceSingleByChannel(Contact,OriginAt,Spot,
        ECC_Visibility,FCollisionQueryParams(NAME_None,true,&Pawn));
    return !BlockedSight;
}

void FLanwan::MarkTarget(ARidgePawn& Pawn,FVector Origin,FVector Direction)
{
    auto& Run=Training;
    if(!Run.Active()||Run.Shots>=10)return;
    ++Run.Shots;
    FVector2D Point;
    if(!Isles::FPractice::Plane(Origin,Direction,Run.Surface,Point))Point=FVector2D(900.);
    const FVector Contact=Run.Surface+FVector(Point.X,0,Point.Y);
    if(Pawn.GetWorld()->LineTraceTestByChannel(Origin,Contact,ECC_Visibility,FCollisionQueryParams(NAME_None,true,&Pawn)))
        Point=FVector2D(900.);
    Point*=.01;
    Run.Last=Isles::FPractice::Points(Point);
    Run.Score+=Run.Last;
    if(FMath::Abs(Point.X)<.462&&FMath::Abs(Point.Y)<.456)
    {
        Run.Marks.Add(Point);
        if(Run.Last)Pawn.Confirm(Contact,Direction,false,false,false);
    }
}

void FLanwan::Sports(ARidgePawn& Pawn,APlayerController& PC,float Delta)
{
    auto& Session=Training;
    const auto& Booklet=Pawn.Island->Shores.Directory;
    if(!Booklet.Find(9011))return;
    const FVector Feet=(Pawn.GetActorLocation()-FVector(0,0,Pawn.GetSimpleCollisionHalfHeight()))*.01;
    auto Press=[&](FKey InputButton){return PC.WasInputKeyJustPressed(InputButton);};
    Session.Shop=0;Session.AtLine=false;
    const Isles::FSite* Hall=nullptr;
    const bool Ready=!Panel&&!InCar()&&!Inspect&&Pawn.Health>0&&!Motion.Busy()&&!Pawn.Island->BelowStreet()&&
        !Pawn.Island->OnScenicRide()&&!Pawn.Island->OnBus();
    for(int32 HallId=9011;HallId<=9015;++HallId)
    {
        const auto* Place=Booklet.Find(HallId);
        if(!Place||FVector::DistSquared(Place->Door,Feet)>45.*45.)continue;
        Hall=Place;
        const auto* Counter=Booklet.Find(HallId-10);
        if(!Counter)break;
        const FVector Local=Feet-Counter->Door;
        if(Ready&&Local.Y>2.43&&Local.Y<11.2&&FMath::Abs(Local.X)<3.5&&FMath::Abs(Local.Z)<.79)
            Session.Shop=Counter->Code;
        Session.AtLine=Ready&&Isles::FPractice::Inside(*Hall,Feet);
        break;
    }
    const bool HadLoan=Session.Active();
    if(HadLoan)
    {
        Session.Remaining-=Delta;
        Session.Time+=Delta;
        if(!Session.AtLine||!Hall||Hall->Code!=Session.Loan||Press(EKeys::Y)||Press(EKeys::F2))
            ReturnLoan(Pawn,false);
        else if(Session.Shots>=10||Session.Remaining<=0.)ReturnLoan(Pawn,true);
    }
    if(!Hall||Hall->Code!=Session.Place)
    {
        if(Session.Paper.IsValid())Session.Paper->DestroyComponent();
        for(auto& HoleMarker:Session.Holes)if(HoleMarker.IsValid())HoleMarker->DestroyComponent();
        Session.Paper.Reset();Session.Holes.Reset();Session.Marks.Reset();
        Session.Reel=-1.;Session.Place=Hall?Hall->Code:0;
    }
    if(!Hall)return;
    const auto* Desk=Session.Shop?Booklet.Find(Session.Shop):Hall;
    Session.Open=Desk&&Desk->Open(World.Time)&&World.Chronicle.Closed.FindRef(Desk->Code)<=World.Time;
    if(!Session.Paper.IsValid())Session.Paper=Pawn.Island->MovingPart(610);
    if(Session.Reel>=0.)
    {
        Session.Reel+=Delta;
        if(Session.Reel>=7.25||!Session.AtLine)
        {
            Session.Reel=-1.;
            Session.Marks.Reset();
        }
    }
    const double Shift=Session.Mode==0||!Session.Active()?0.:
        (Session.Mode==1?1.26:.97)*FMath::Sin(Session.Time*(Session.Mode==1?1.47:2.75));
    const double Return=Session.Reel<0.?0.:FMath::SmoothStep(0.,1.72,Session.Reel)-FMath::SmoothStep(5.96,7.25,Session.Reel);
    Session.Surface=(Hall->Door+FVector(Shift,22.761-11.69*Return,1.519))*100.;
    if(Session.Paper.IsValid())Session.Paper->SetWorldLocation(Session.Surface);
    for(int32 J=Session.Holes.Num();J<Session.Marks.Num();++J)Session.Holes.Add(Pawn.Island->MovingPart(611));
    for(int32 J=0;J<Session.Holes.Num();++J)
    {
        auto* Dot=Session.Holes[J].Get();
        if(!Dot)continue;
        Dot->SetVisibility(Session.Marks.IsValidIndex(J));
        if(Session.Marks.IsValidIndex(J))
        {
            const auto& Offset=Session.Marks[J];
            Dot->SetWorldLocation(Session.Surface+FVector(Offset.X,0,Offset.Y)*100.);
        }
    }
    if(HadLoan||!Ready||Session.Active()||Session.Reel>=0.||(!Session.Shop&&!Session.AtLine))return;
    if(Press(EKeys::Left)||Press(EKeys::Right))
        Session.Choice=(Session.Choice+(Press(EKeys::Left)?Isles::GunCount-1:1))%Isles::GunCount;
    if(!Session.Open)return;
    if(Session.Shop)
    {
        const int32 Part=Isles::RetailChoice(Session.Choice);
        if(Part&&(Press(EKeys::Y)||Press(EKeys::U)||Press(EKeys::I)))
        {
            auto& Runner=World.People.FindChecked(Id);
            SyncGun(Pawn);
            const bool Ammo=Press(EKeys::I);
            const bool Barter=!Ammo&&Press(EKeys::U);
            const int32 Ticket=Ammo?Lan::PackFor(Part):Part;
            if(CounterTrade(Runner,Session.Shop,Ticket,Barter))
            {
                Say(Lan::Label(Ticket)+TEXT("   已存入背包"));
                Motion.Hands.Play(IslandActions::EHands::Take,1.06,Lan::Kind(Ticket));
                Store(Pawn);
            }
            else if(Isles::CountOnHand(World.Chronicle,Session.Shop,Ticket,World.Time)==0)Say(TEXT("已售完   明日到货"));
            else if(!Barter&&Runner.Cash<Lan::Price(Ticket))Say(TEXT("随身现金不足"));
            else Say(Barter?TEXT("请检查材料与背包空间"):TEXT("请检查负重与背包空间"));
        }
    }
    else
    {
        if(Press(EKeys::U))Session.Mode=(Session.Mode+1)%3;
        if(Press(EKeys::Y)&&!Borrow(Pawn,*Hall))Say(TEXT("请等手部动作完成，站在二号道内再试"));
    }
}
