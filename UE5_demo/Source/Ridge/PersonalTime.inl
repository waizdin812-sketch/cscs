// Included in Neighbours. Buying food and using a computer are decisions
// about a real workplace, budget, shift and seat. The same bill is charged
// with or without a viewer. Only planning touches the booking calendars.
namespace
{
constexpr int BreakUntil=PlanUntil+32;
constexpr int FirstBill=-1000001;
inline int64 TableKey(int Place,int Seat,bool Game)
{
    // UE hashes integer map keys using the low bits for the bucket.
    // Most restaurants have a seat zero. Put the venue there so unrelated
    // doors do not share one bucket as the population grows.
    return (int64(2*Seat+int(Game))<<32)|uint32(Place);
}
}

// Exact times prevent a short visit across the hour from occupying an
// entire hour. Advance to the end of each conflict just once. Three minutes
// between customers leave room for getting up and walking away.
int FCommunity::SeatDelay(int Place,int Seat,bool Game,int Start,int Duration)const
{
    constexpr int Clear=3;
    const auto* Queue=Tables.Find(TableKey(Place,Seat,Game));
    const auto* Counter=Game?nullptr:Site(Place);
    // Two service positions share the last stretch of the same aisle.
    // Leave a minute between simultaneous arrivals and departures. A
    // delay at the second position must also respect the first one.
    const auto* Other=Counter&&Counter->Takeaway.Num()==2&&Counter->Takeaway[0].Way>=0?
        Tables.Find(TableKey(Place,1-Seat,false)):nullptr;
    int Free=Start;
    for(;;)
    {
        if(Queue)for(const auto& Booking:*Queue)
        {
            if(Free+Duration+Clear<=Booking.X)break;
            Free=FMath::Max(Free,Booking.Y+Clear);
        }
        if(!Other||Free-Start>55)break;
        const int Prior=Free;
        for(const auto& Booking:*Other)
        {
            if(Booking.X>Free+Duration)break;
            if(Free==Booking.X||Free+Duration==Booking.Y||Free==Booking.Y||Free+Duration==Booking.X)
            {
                ++Free;
                break;
            }
        }
        if(Prior==Free)break;
    }
    return Free-Start;
}
void FCommunity::BookSeat(const FBreak& B,bool Game)
{
    if(!B.Place)return;
    auto& Queue=Tables.FindOrAdd(TableKey(B.Place,B.Seat,Game));
    int At=Queue.Num();
    while(At>0&&Queue[At-1].X>B.Arrive)--At;
    Queue.Insert(FIntPoint(B.Arrive,B.Leave),At);
}

void FCommunity::PlanBreaks()
{
    const int Today=Minute/Day,Base=Today*Day,Pass=Minute-Base-PlanUntil-1;
    const int N=Active.Num(),Parts=BreakUntil-PlanUntil;
    for(int J=N*Pass/Parts;J<N*(Pass+1)/Parts;++J)
    {
        int I=Active[(J+(uint32(Today)*631u)%N)%N];
        auto& C=People[I];
        const auto& O=C.Origin;
        if(!C.OnShift||!C.Alive()||C.Hurt>=55||O.Trade==ETrade::Security||
           O.Trade==ETrade::Driver||O.Duration<345)continue;
        // Registration at the flat says where to find the resident at home.
        // An apprentice or artist still takes a break at their workplace.
        if(O.HomePost&&(O.Trade==ETrade::Household||O.Trade==ETrade::Care))continue;
        const auto* Job=Site(C.Work);
        const auto* House=Site(C.Home);
        if(!Job||!House)continue;
        int Open=Base+O.Begin,Close=Open+O.Duration;
        auto Conflict=[&](int A,int B)
        {
            const auto* P=Booking(I);
            if(!P)return false;
            // Reserve the promised meeting and its travel first. A favour
            // or a last-minute extra shift can override a personal outing.
            return A<P->Finish()+78&&B>P->DecisionAt();
        };
        const int Spare=C.Cash-C.Arrears-C.Living;
        auto Select=[&](bool Game,int Start,int Preferred,int Enthusiasm)
        {
            const auto& List=Game?Job->GamesOnFoot:Job->MealsOnFoot;
            if(List.IsEmpty())return;
            FBreak Candidate;
            int Score=MIN_int32;
            const FMemory* Trouble=nullptr;
            for(int K=C.Past.Num()-1;K>=0;--K)
            {
                const auto& M=C.Past[K];
                if(M.Event==EMemory::Alarm&&M.Activity==(Game?EActivity::Internet:EActivity::Lunch)&&
                   Today-M.When/Day<3+int(C.Patient<45)){Trouble=&M;break;}
            }
            for(const auto& Stop:List)
            {
                const int Id=Stop.Place;
                if(Trouble&&Trouble->Place==Id)continue;
                const auto& V=Places.FindChecked(Id);
                const int Inside=Game?V.ArcadeCm:V.LunchCm;
                const int Walk=WalkingTime(*Job,V,O.WorkCm,Inside,Stop.Minutes);
                const int HomeWalk=Game?FMath::CeilToInt(FVector::Dist2D(V.Point,House->Point)/386.)+4:Walk;
                const int Back=Game?WalkingTime(V,*House,Inside,C.Home==O.Home?O.HomeCm:0,FMath::Clamp(HomeWalk,5,72)):Walk;
                const int Arrive=Start+Walk;
                // A shorter session can be worthwhile. Protect the journey
                // home and the next night's sleep before accepting a machine.
                const int Latest=Game?FMath::Min(Base+1390,C.SleepWindow(Base+Day+O.Begin).X+10):0;
                const int Length=Game?FMath::Min(Preferred,Latest-Arrive-Back):Preferred;
                if(Game&&Length<FMath::Max(35,Preferred/2))continue;
                const int Leave=Arrive+Length,End=Leave+Back;
                // When all the nearby machines are taken, a keen player can
                // walk further. Count the detour relative to going straight
                // home. Keep enough time for sleep and the next shift.
                if(Game&&Stop.Minutes>FVenue::NearbyWalk)
                {
                    const int Extra=FMath::Max(0,Walk+FMath::Max(Back,HomeWalk)-O.Journey-45);
                    if(Candidate.Place)break;
                    if(HomeWalk>76||Stop.Minutes-FVenue::NearbyWalk+Extra/3>Enthusiasm)continue;
                }
                if(Start<Base+120||End>=Base+Day-8||(!Game&&End>=Close-15)||Conflict(Start,End))continue;
                const int Count=V.Seats(Game);
                for(int Trial=0;Trial<Count;++Trial)
                {
                    int Seat=(Trial+C.Persistent+Today)%Count;
                    // A customer moves their own lunch after the rush.
                    // No free time is created by shortening work or a visit.
                    const int Delay=SeatDelay(Id,Seat,Game,Arrive,Length);
                    if(Delay)
                    {
                        const int Flex=FMath::Clamp((C.Patient*3-C.Tired)/4,0,55);
                        if(Game||Delay>Flex||End+Delay>=Base+Day-8||
                           End+Delay>=Close-15||Conflict(Start+Delay,End+Delay))continue;
                    }
                    if(!Game&&V.Takeaway.IsEmpty())
                    {
                        // Outdoor lunch uses the last bay, appointments the
                        // first. Check the adjacent hours for overlap as well.
                        bool OccupiedByFriends=false;
                        for(int K=-1;K<=1;++K)
                            if(Reservations.FindRef(Group(Id,Arrive+Delay)+K)>V.Bays.Num()-1-Seat)OccupiedByFriends=true;
                        if(OccupiedByFriends)continue;
                    }
                    int Value=100-Walk*4-Back-Delay*3+(Id==C.Work?24:0)-(Preferred-Length);
                    if(!Game&&(V.LobbyBakery||V.Name.Contains(TEXT("面包"))))Value+=C.Tired>45?11:4;
                    if(Value>Score)
                    {
                        Score=Value;
                        Candidate={Id,Seat,Start+Delay,Arrive+Delay,Leave+Delay,End+Delay};
                    }
                    if(!Delay)break;
                }
            }
            if(!Candidate.Place)return;
            (Game?C.Games:C.Lunch)=Candidate;
            BookSeat(Candidate,Game);
        };
        const bool LunchOnRoute=O.Services.ContainsByPredicate([](const FReceipt& Bill)
        {return Bill.Meal&&(Bill.Days&1)&&Bill.When>10*3600&&Bill.When<15*3600;});
        if(!LunchOnRoute&&Spare>=6&&C.Arrears==0&&(C.Tired>22||C.Sociable>=50||C.Interest==EInterest::Cooking))
        {
            int Lunch=O.Begin<660&&Close>=Base+795?Base+702:Open+O.Duration/2-24;
            int Offset=int(Noise(C.Persistent,Today,15)%58);
            Select(false,FMath::Max(Open+130,Lunch+Offset),18+C.Patient/7,0);
        }
        int Budget=Spare-(C.Lunch.Place?6:0);
        if(O.Transit||Budget<9||C.LastArcade>=Today-1||C.Tired>79||C.Arrears>0||C.ExtraFrom>=0)continue;
        if(C.HomeAfter>=0&&Open>C.HomeAfter&&Open-C.HomeAfter<Day&&C.LostRest()>=60)continue;
        const int Interest=C.Interest==EInterest::Games?72:C.Interest==EInterest::Music?31:
            C.Interest==EInterest::Film?25:0;
        const int Fun=Interest+C.Sociable/4+FMath::Min(20,(Today-C.LastArcade)*3);
        const int Cost=48+FMath::Clamp((C.WeeklyTarget-C.Deposit)/3,0,23)+C.Tired/6+FMath::Max(0,19-Budget);
        if(Fun>=Cost&&Close>=Base+14*60&&Close<=Base+21*60)
            Select(true,Close,52+C.Patient/2,Fun-Cost);
    }
}

void FCommunity::SettleBreak(int Code)
{
    int I=Code/2;
    const bool Game=Code%2!=0;
    auto& C=People[I];
    auto& B=Game?C.Games:C.Lunch;
    const int Price=Game?9:6;
    if(B.Cancelled||B.Paid)return;
    if(!C.Alive()||C.Hurt>=55||C.Cash<C.Living+C.Arrears+Price||C.OnCall(Minute)||
       !Site(B.Place)||!Site(C.Home))
    {
        B.Cancelled=true;
        return;
    }
    if(const FPlan* P=Booking(I);P&&P->Resolved&&P->Finish()>B.Out&&P->DecisionAt()<B.End)
    {
        B.Cancelled=true;return;
    }
    B.Paid=true;
    C.Cash-=Price;
    Payments.Add({I,B.Place,Minute,Price,0,!Game,false});
    C.Tired=FMath::Max(0,C.Tired-(Game?11:4));
    if(Game)
    {
        C.LastArcade=Minute/Day;
        C.ReturnAt(B.End+5);
        Remember(I,-1,EMemory::GameNight,EActivity::Internet,B.Place,EReason::Rest);
    }
    else if(C.Interest==EInterest::Cooking||C.Tired>=45)
        Remember(I,-1,EMemory::MealOut,EActivity::Lunch,B.Place,EReason::Rest);
}

bool FCommunity::PersonalVisit(int I,int T,FVisit& Out)const
{
    const auto& C=People[I];
    if(C.Hurt>=55||C.OnCall(T))return false;
    const bool Game=C.Games.Active(T);
    const auto& B=Game?C.Games:C.Lunch;
    if(!B.Active(T))return false;
    const auto* Venue=Site(B.Place);
    if(!Venue||B.Seat<0||B.Seat>=Venue->Seats(Game))return false;
    Out=FVisit{};
    Out.Person=I;
    Out.What=Game?EActivity::Internet:EActivity::Lunch;Out.Place=B.Place;
    Out.From=Game&&T>=B.Leave?C.Home:C.Work;
    Out.Arrive=B.Arrive;Out.Depart=B.Leave;
    if(T<B.Arrive){Out.State=EPlaceState::Outward;Out.Depart=B.Out;}
    else if(T>=B.Leave){Out.State=EPlaceState::Returning;Out.Arrive=B.End;}
    else Out.State=EPlaceState::Waiting;
    if(Game||!Venue->Takeaway.IsEmpty())
    {
        const auto& Seat=(Game?Venue->Computers:Venue->Takeaway)[B.Seat];
        Out.Indoor=Out.State==EPlaceState::Waiting;
        Out.Seat=Out.Indoor?Seat.Feet:Venue->Point;
        Out.Facing=FRotator(0,Seat.Heading,0).Vector();
    }
    else
    {
        Out.Seat=Venue->Bays[Venue->Bays.Num()-1-B.Seat];
        Out.Facing=(Venue->Point-Out.Seat).GetSafeNormal2D();
    }
    return true;
}

// Cash for a regular job is settled once at day change. Here only extra
// paid runs and actual expenses enter the same account. Booking times follow
// the service calendar, including its stable, resident-specific departure skew.
void FCommunity::PlanBills(int I)
{
    const auto& C=People[I];
    if(C.Origin.Services.IsEmpty())return;
    int Date=Minute/Day;
    uint32 Mix=uint32(C.Origin.Key)*2654435761u ^ uint32(Seed) ^ uint32(Date)*732487u;
    int Skew=int((Mix^(Mix>>13))%257u)-128;
    int Mask=C.AtWork(Date*Day+C.Origin.Begin)?1:2;
    for(auto B:C.Origin.Services)
    {
        if(!(B.Days&Mask))continue;
        B.When=Date*Day+FMath::Clamp((B.When+Skew+59)/60,BreakUntil+1,Day-1);
        if(B.When<=Minute)continue;
        B.Owner=I;
        TodayOut.Add(FirstBill-Bills.Add(B));
    }
}

void FCommunity::SettleBill(int IndexBill)
{
    const auto& B=Bills[IndexBill];
    if(!Alive(B.Owner))return;
    auto& C=People[B.Owner];
    if(C.Cash<B.Amount||(!B.Clinic&&C.Hurt>=55))return;
    FVisit Trip;
    if(Appointment(B.Owner,Minute*60.,Trip)||C.Lunch.Active(Minute))return;
    C.Cash=FMath::Clamp(C.Cash-B.Amount,0,1000000);
    if(B.Clinic)C.Hurt=FMath::Max(0,C.Hurt-15);
    if(B.Meal)C.Tired=FMath::Max(0,C.Tired-4);
    if(B.Amount>0)Payments.Add(B);
}
