// Included in Neighbours. Every resident has a plan for every day: when they
// get up, eat, work or study, what they do with their free time, and when they
// turn in. It is derived from the lifelong ID and the date, so it needs no save
// data and gives the same answer at any frame rate or after a reload.
namespace
{
enum EFreeTime {Sports,Garden,Market,Library,FreeKinds};
int FreeKind(EActivity What)
{
    return What==EActivity::Exercise?Sports:What==EActivity::Stroll?Garden:
        What==EActivity::Shopping?Market:Library;
}
bool Suits(const FVenue& V,int Kind)
{
    auto Has=[&](std::initializer_list<const TCHAR*> Words)
    {
        for(const auto* Word:Words)if(V.Name.Contains(Word))return true;
        return false;
    };
    switch(Kind)
    {
    case Sports:return Has({TEXT("体育"),TEXT("球场"),TEXT("泳"),TEXT("健身"),TEXT("公园")})&&V.Type!=ESpot::Housing;
    case Garden:return V.Type==ESpot::Park;
    case Market:return V.Type==ESpot::Shop;
    default:return V.Type==ESpot::Culture;
    }
}
}

void FCommunity::IndexFreeTime()
{
    FreePlaces.Reset();
    for(const auto& Row:Places)
    {
        const auto& V=Row.Value;
        if(V.Bays.IsEmpty())continue;
        for(int Kind=0;Kind<FreeKinds;++Kind)if(Suits(V,Kind))FreePlaces.FindOrAdd(Kind).Add(V.Id);
    }
    for(auto& Row:FreePlaces)Row.Value.Sort();
}

// The three closest suitable places are the regular haunts of a household.
int FCommunity::FreePlace(int I,EActivity What,uint32 Roll)const
{
    const auto* List=FreePlaces.Find(FreeKind(What));
    const auto* From=Site(People[I].Home);
    if(!List||!From)return 0;
    int Best[3]={};
    double Range[3]={MAX_dbl,MAX_dbl,MAX_dbl};
    for(int Id:*List)
    {
        if(Id==People[I].Home)continue;
        double D=FVector::DistSquared2D(Places.FindChecked(Id).Point,From->Point);
        if(D>=Range[2]||D>17000.*17000.)continue;
        int Slot=2;
        while(Slot>0&&D<Range[Slot-1]){Range[Slot]=Range[Slot-1];Best[Slot]=Best[Slot-1];--Slot;}
        Range[Slot]=D;Best[Slot]=Id;
    }
    const int Count=(Best[0]!=0)+(Best[1]!=0)+(Best[2]!=0);
    return Count?Best[Roll%Count]:0;
}

void FCommunity::PlanFreeTime(int I)
{
    auto& C=People[I];
    C.Free[0]={};C.Free[1]={};
    const auto& O=C.Origin;
    if(!C.Alive()||C.Hurt>=55||O.Transit||O.Trade==ETrade::Security)return;
    const int Base=Minute/Day*Day;
    const bool Works=C.AtWork(Base+O.Begin);
    auto Choose=[&](uint32 Roll)
    {
        if(O.Trade==ETrade::Student&&Roll%5<2)return EActivity::Study;
        const int Taste=int((Roll>>8)%100u);
        switch(C.Interest)
        {
        case EInterest::Trail:return Taste<68?EActivity::Exercise:EActivity::Stroll;
        case EInterest::Cooking: case EInterest::Craft:return Taste<55?EActivity::Shopping:Taste<80?EActivity::Stroll:EActivity::Exercise;
        case EInterest::Film: case EInterest::Music: case EInterest::Sketch:return Taste<45?EActivity::Study:Taste<75?EActivity::Stroll:EActivity::Exercise;
        default:return Taste<40?EActivity::Exercise:Taste<70?EActivity::Shopping:EActivity::Stroll;
        }
    };
    auto Add=[&](int Slot,int From,int Until)
    {
        const uint32 Roll=Noise(C.Persistent,Base/Day,71+Slot);
        if(int(Roll%100u)>=(Works?58:84))return;
        const auto What=Choose(Roll);
        const int Place=FreePlace(I,What,Roll>>16);
        const auto* V=Site(Place);
        const auto* Home=Site(C.Home);
        if(!V||!Home)return;
        const int Walk=FMath::CeilToInt(FVector::Dist2D(V->Point,Home->Point)/386.)+4;
        const int Out=From+int((Roll>>20)%47u);
        const int Stay=What==EActivity::Shopping?22+int((Roll>>5)%24u):35+int((Roll>>5)%50u);
        FFreeTime Next{What,Place,Out,Out+Walk,Out+Walk+Stay,Out+2*Walk+Stay};
        if(Next.End>Until||Next.End>=Base+Day-6||Next.Out<Base+BreakUntil+2)return;
        for(const auto* B:{&C.Lunch,&C.Games})if(B->Place&&Next.Out<B->End+20&&Next.End+10>B->Out)return;
        // Leave a full night (or a night worker's day) in bed.
        for(int At:{Next.Out,Next.End})
        {
            const auto Bed=C.SleepWindow(At);
            if(Next.End>Bed.X-25&&Next.Out<Bed.Y+38)return;
        }
        C.Free[Slot]=Next;
        for(int K=Next.Out/30;K<=(Next.End-1)/30;++K)Meetings[K%Meetings.Num()].Add(I);
    };
    if(Works)
    {
        const int Lead=O.Journey+C.Preparing();
        const int Home=Base+O.Begin+O.Duration+O.Journey+28;
        if(O.Begin>=13*60)Add(0,Base+9*60+20,Base+O.Begin-Lead-20);
        else Add(0,Home,Base+22*60+20);
    }
    else
    {
        Add(0,Base+8*60+45,Base+12*60);
        Add(1,Base+14*60+20,Base+19*60+40);
    }
}

bool FCommunity::FreeVisit(int I,int T,FVisit& Out)const
{
    const auto& C=People[I];
    if(C.Hurt>=55||C.OnCall(T)||C.AtWork(T))return false;
    for(const auto& F:C.Free)
    {
        if(!F.Place||T<F.Out||T>=F.End||C.ExtraTo>F.Out)continue;
        // A promise to somebody replaces the whole outing, not half of it.
        if(const auto* P=Booking(I);P&&(P->Host==I||P->Guest==I)&&P->DecisionAt()-10<F.End&&P->Finish()+82>F.Out)continue;
        const auto* V=Site(F.Place);
        if(!V||V->Bays.IsEmpty())return false;
        Out=FVisit{};
        Out.Person=I;Out.What=F.What;Out.Place=F.Place;Out.From=C.Home;
        Out.Arrive=F.Arrive;Out.Depart=F.Leave;
        if(T<F.Arrive){Out.State=EPlaceState::Outward;Out.Depart=F.Out;}
        else if(T>=F.Leave){Out.State=EPlaceState::Returning;Out.Arrive=F.End;}
        else Out.State=EPlaceState::Waiting;
        // Shops and libraries are inside. Sport and walks use the open ground.
        Out.Enclosed=F.What==EActivity::Shopping||F.What==EActivity::Study;
        Out.Seat=Out.Enclosed?V->Point:V->Bays[C.Persistent%V->Bays.Num()];
        Out.Facing=(V->Point-Out.Seat).GetSafeNormal2D();
        if(Out.Facing.IsNearlyZero())Out.Facing=FVector::ForwardVector;
        return true;
    }
    return false;
}

// What somebody is doing in their own rooms at this minute.
EHomeLife FCommunity::HomeLife(int I,double Seconds)const
{
    if(!Alive(I))return EHomeLife::Relax;
    const auto& C=People[I];
    FRestPeriod Rest;
    if(RestAt(I,Seconds,Rest))return EHomeLife::Sleep;
    const int T=FMath::FloorToInt(Seconds/60.),Clock=T%Day;
    const auto Bed=C.SleepWindow(T);
    if(T>=Bed.Y&&T<Bed.Y+13)return EHomeLife::Wash;
    if(T>=Bed.Y+13&&T<Bed.Y+36)return EHomeLife::Eat;
    if(T<Bed.X&&T>=Bed.X-16)return EHomeLife::Wash;
    const int Noon=12*60+C.Persistent%43,Evening=18*60+15+C.Persistent%71;
    if((Clock>=Noon&&Clock<Noon+26)||(Clock>=Evening&&Clock<Evening+34))return EHomeLife::Eat;
    const uint32 Roll=Noise(C.Persistent,T/22,93)%100u;
    if(Roll<16)return EHomeLife::Drink;
    if(Roll<40)return EHomeLife::Chores;
    if(Roll<62)return EHomeLife::Read;
    if(Roll<74)return EHomeLife::Stretch;
    return EHomeLife::Relax;
}

// The next few things on today's list, in the order they will happen.
FString FCommunity::DayPlan(int I)const
{
    if(!Alive(I)||Minute<0)return {};
    const auto& C=People[I];
    const int Base=Minute/Day*Day;
    TArray<TPair<int,FString>> Steps;
    auto Add=[&](int At,const FString& Text){if(At>=Base&&At<Base+Day)Steps.Emplace(At,Text);};
    const auto Bed=C.SleepWindow(Base+12*60);
    for(int Shift:{-Day,0,Day}){Add(Bed.Y+Shift,TEXT("起床"));Add(Bed.X+Shift,TEXT("睡觉"));}
    if(C.AtWork(Base+C.Origin.Begin))
    {
        Add(Base+C.Origin.Begin,C.Origin.Trade==ETrade::Student?TEXT("上学"):TEXT("上班"));
        Add(Base+C.Origin.Begin+C.Origin.Duration,C.Origin.Trade==ETrade::Student?TEXT("放学"):TEXT("下班"));
    }
    if(C.Lunch.Place&&!C.Lunch.Cancelled)Add(C.Lunch.Arrive,TEXT("外出吃饭"));
    if(C.Games.Place&&!C.Games.Cancelled)Add(C.Games.Arrive,TEXT("去网吧"));
    for(const auto& F:C.Free)if(F.Place)Add(F.Out,ActivityText(F.What));
    Steps.StableSort([](const auto& A,const auto& B){return A.Key<B.Key;});
    FString Text;
    int Shown=0;
    for(const auto& ScheduleEntry:Steps)
    {
        if(ScheduleEntry.Key<Minute||Shown>=4)continue;
        ++Shown;
        if(!Text.IsEmpty())Text+=TEXT("，");
        Text+=FString::Printf(TEXT("%02d:%02d "),ScheduleEntry.Key%Day/60,ScheduleEntry.Key%60)+ScheduleEntry.Value;
    }
    return Text;
}
