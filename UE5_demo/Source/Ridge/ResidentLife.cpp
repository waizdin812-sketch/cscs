#include "ResidentLife.h"
#include <type_traits>
#include "Async/ParallelFor.h"
#include "Serialization/MemoryWriter.h"

namespace Neighbours
{
namespace
{
// The world checksum is verified before decoding. Bound nested lengths too,
// since a mismatched version must never become an unbounded allocation.
template<typename Stream,typename T>
void Rows(Stream& Ar,TArray<T>& Items,int Max)
{
    int N=Items.Num();
    Ar<<N;
    if(Ar.IsError()||N<0||N>Max){Ar.SetError();return;}
    if(Ar.IsLoading())Items.SetNum(N);
    for(auto& Item:Items)
    {
        Ar<<Item;
        if(Ar.IsError())break;
    }
}

template<class Stream,class T>
void Code(Stream& Ar,T& Value)
{
    uint8 Raw=uint8(Value);
    Ar<<Raw;
    if(Raw>=uint8(T::Count)){Ar.SetError();return;}
    Value=T(Raw);
}

int ClampBond(int X) { return FMath::Clamp(X,0,100); }
bool SameDay(int A,int B) { return A>=0 && B>=0 && A/Day==B/Day; }
uint32 Noise(int Origin,int Date,int Channel)
{
    // Stable personal offsets and external conditions. No calls to the global
    // RNG: declining a request in one neighbourhood cannot reroll the island.
    uint32 V=uint32(Origin)*2654435761u+uint32(Date)*2246822519u+uint32(Channel)*3266489917u;
    V^=V>>16; V*=0x7feb352du; V^=V>>15; V*=0x846ca68bu;
    return V^(V>>16);
}
int Group(int Site,int Start)
{
    return Site*24+(Start%Day)/60;
}
EActivity Project(EWish Wish)
{
    constexpr EActivity Actions[]={EActivity::Trial,EActivity::Lesson,EActivity::Repair,
        EActivity::Move,EActivity::Visit,EActivity::Outing};
    return Actions[int(Wish)];
}
int NeedPractice(EWish Wish)
{
    constexpr int Required[]={3,4,3,1,3,3};
    return Required[int(Wish)];
}
}

namespace
{
// Writing thousands of tiny archive fields via virtual calls is expensive.
// Form contiguous pages in native order. No raw object representations,
// padding, pointers, or transient map fields go into the save. Loading and
// saving (including byte swapping archives) share the field definitions.
struct FResidentPage
{
    FArchive& Target;
    uint8 Page[16384];
    int Used=0;
    bool Failed;
    explicit FResidentPage(FArchive& Sink):Target(Sink),Failed(Sink.IsError()){}
    static constexpr bool IsLoading(){return false;}
    bool IsError()const{return Failed;}
    void SetError(){Failed=true;Target.SetError();}
    void Flush()
    {
        if(Used>0&&!Failed)
        {
            Target.Serialize(Page,Used);
            Failed=Target.IsError();
        }
        Used=0;
    }
    // A single capacity check covers the entire run of primitive fields.
    // FArchive stores bool as a 32-bit value, and all our enums as a byte.
    template<class T>
    static constexpr int Width()
    {
        static_assert(std::is_same_v<T,bool>||std::is_same_v<T,int>||std::is_same_v<T,int16>||
            std::is_same_v<T,uint8>||std::is_same_v<T,double>||(std::is_enum_v<T>&&sizeof(T)==1));
        return std::is_same_v<T,bool> ? sizeof(uint32) : sizeof(T);
    }
    template<class T>
    FORCEINLINE void Put(uint8*& Dest,T Value)
    {
        if constexpr(std::is_same_v<T,bool>)
        {
            const uint32 Raw=Value;
            ::FMemory::Memcpy(Dest,&Raw,sizeof(Raw));
        }
        else
        {
            if constexpr(std::is_enum_v<T>)
            {
                if(uint8(Value)>=uint8(T::Count)){SetError();return;}
            }
            ::FMemory::Memcpy(Dest,&Value,sizeof(T));
        }
        Dest+=Width<T>();
    }
    template<class... T>
    FORCEINLINE void Run(const T&... Values)
    {
        constexpr int Size=(Width<T>()+...);
        static_assert(Size<=int(sizeof(Page)));
        if(Used+Size>int(sizeof(Page)))Flush();
        uint8* Dest=Page+Used;
        (Put(Dest,Values),...);
        Used+=Size;
    }
    FResidentPage& operator<<(int V){Run(V);return *this;}
    FResidentPage& operator<<(FBond& Item);
    FResidentPage& operator<<(FMemory& Item);
    FResidentPage& operator<<(FNotice& Item);
    FResidentPage& operator<<(FCitizen& Item);
    FResidentPage& operator<<(FBreak& Item);
    FResidentPage& operator<<(FPlan& Item);
};
template<class T>
FORCEINLINE void OneField(FArchive& A,T& V)
{
    if constexpr(std::is_enum_v<T>)Code(A,V);
    else A<<V;
}
template<class Stream,class... T>
FORCEINLINE Stream& Block(Stream& A,T&... Values)
{
    if constexpr(std::is_same_v<Stream,FResidentPage>)A.Run(Values...);
    else (OneField(A,Values),...);
    return A;
}
template<class Stream>
Stream& Fields(Stream& A,FBond& B)
{
    return Block(A,B.Other,B.Kind,B.Story,B.Affinity,B.Faith,B.Owed,B.Met,
        B.Broken,B.Repairs,B.LastMet,B.CoolUntil,B.LastAsked,B.Grudge);
}
template<class Stream>
Stream& Fields(Stream& A,FMemory& M)
{
    return Block(A,M.When,M.Other,M.Place,M.Event,M.Activity,M.Why);
}
template<class Stream>
Stream& Fields(Stream& A,FNotice& M)
{
    return Block(A,M.Person,M.Until,M.Place,M.Sent,M.Begin,M.Other,M.What,M.Activity,M.Need);
}
template<class Stream>
Stream& Fields(Stream& A,FBreak& B)
{
    A<<B.Place;
    if(!B.Place)
    {
        if(A.IsLoading())B=FBreak{};
        return A;
    }
    return Block(A,B.Seat,B.Out,B.Arrive,B.Leave,B.End,B.Paid,B.Cancelled);
}
template<class Stream>
Stream& Fields(Stream& A,FCitizen& C)
{
    Block(A,C.Persistent,C.Home,C.Work,C.NextHome,C.MovedDay,C.Loyal,C.Drive,C.Sociable,
        C.Patient,C.Interest,C.Wish,C.Cash,C.Deposit,C.Target,C.Practice,C.Achieved,C.Tired,
        C.Pay,C.Living,C.Arrears,C.Week,C.WeeklyTarget,C.LastSuccess,C.LastExtra,
        C.LastPlayer,C.Confidence,C.Talks,C.LastTalk,C.AvoidPlayerUntil,C.NextSupper,
        C.SupperGuest,C.SupperSite,C.RetryDay,C.RetryFriend,C.Attempts,C.RetryWhat,
        C.Plan,C.ExtraFrom,C.ExtraTo,C.OnShift,C.Aim,C.Motive);
    Rows(A,C.Ties,10);Rows(A,C.Past,12);
    A<<C.Lunch<<C.Games<<C.LastArcade<<C.PlayerMemory;
    return Block(A,C.Lead,C.LeadUntil,C.LastNotice,C.HomeAfter,C.KnockMinute,C.Roused);
}
template<class Stream>
Stream& Fields(Stream& A,FPlan& P)
{
    return Block(A,P.Host,P.Guest,P.Invited,P.Alternative,P.Driver,P.Place,P.Bay,P.Begin,
        P.What,P.Why,P.Choice,P.Need,P.Reply,P.Result,P.Requester,P.Delay,P.Effort,
        P.HostFrom,P.GuestFrom,P.HeardAt,P.LastHelp,P.Overtime,P.Loyalty,
        P.Prepared,P.Resolved,P.GuestComes,P.HostComes,P.Announced,P.Joined,
        P.PaidRide,P.ToldPlayer,P.WantsShift,P.ShortShift,P.PlayerArrived);
}

FResidentPage& FResidentPage::operator<<(FBond& Item){return Fields(*this,Item);}
FResidentPage& FResidentPage::operator<<(FMemory& Item){return Fields(*this,Item);}
FResidentPage& FResidentPage::operator<<(FNotice& Item){return Fields(*this,Item);}
FResidentPage& FResidentPage::operator<<(FBreak& Item){return Fields(*this,Item);}
FResidentPage& FResidentPage::operator<<(FCitizen& Item){return Fields(*this,Item);}
FResidentPage& FResidentPage::operator<<(FPlan& Item){return Fields(*this,Item);}
}
FArchive& operator<<(FArchive& A,FBond& Item){return Fields(A,Item);}
FArchive& operator<<(FArchive& A,FMemory& Item){return Fields(A,Item);}
FArchive& operator<<(FArchive& A,FNotice& Item){return Fields(A,Item);}
FArchive& operator<<(FArchive& A,FBreak& Item){return Fields(A,Item);}
FArchive& operator<<(FArchive& A,FCitizen& Item){return Fields(A,Item);}
FArchive& operator<<(FArchive& A,FPlan& Item){return Fields(A,Item);}
void FCommunity::Archive(FArchive& A,TArray<TArray<uint8>>* Tail)
{
    if(Tail)Tail->Reset();
    int Tag=Retreats.IsEmpty()?13805:13824;
    A<<Tag;
    if(Tag!=13805&&Tag!=13824){A.SetError();return;}
    A<<Seed<<Minute<<Taken<<PlayerMeet;
    if(A.IsLoading())Retreats.Reset();
    if(Tag==13824)
    {
        TArray<int> Keys;
        if(A.IsSaving()){Retreats.GetKeys(Keys);Keys.Sort();}
        int N=Keys.Num();A<<N;
        if(A.IsError()||N<0||N>50000){A.SetError();return;}
        for(int J=0;J<N;++J)
        {
            int I=A.IsSaving()?Keys[J]:-1;
            A<<I;
            if(A.IsError()||I<0||(A.IsLoading()&&Retreats.Contains(I))){A.SetError();return;}
            auto& R=Retreats.FindOrAdd(I);
            A<<R.Begin<<R.End<<R.Destination<<R.Start;
        }
    }
    auto Roster=[&](auto& Stream)
    {
        Rows(Stream,People,50000);Rows(Stream,Plans,50000);Rows(Stream,Mail,24);
    };
    if(Tail&&A.IsSaving()&&!A.IsByteSwapping()&&People.Num()>=256)
    {
        // There are no UObjects in the roster. Read disjoint ranges only
        // during this call. Nothing that accesses live residents can outlive
        // the game-thread save. Cap parallelism and let the caller help.
        int N=People.Num();
        if(N>50000){A.SetError();return;}
        A<<N;
        const int Workers=FMath::Clamp(N/1024,2,6);
        Tail->SetNum(Workers+1);
        auto& Parts=*Tail;
        ParallelFor(Workers+1,[this,N,Workers,&Parts](int Index)
        {
            auto& Part=Parts[Index];
            if(Index==Workers)Part.Reserve(128*Plans.Num()+2048);
            else Part.Reserve(720*(1+N/Workers));
            FMemoryWriter Writer(Part);
            FResidentPage Page(Writer);
            if(Index<Workers)
            {
                const int End=N*(Index+1)/Workers;
                for(int I=N*Index/Workers;I<End&&!Page.IsError();++I)Page<<People[I];
            }
            else
            {
                Rows(Page,Plans,50000);
                Rows(Page,Mail,24);
            }
            Page.Flush();
            if(Page.IsError())Part.Reset();
        });
        for(const auto& Part:Parts)if(Part.IsEmpty()){A.SetError();return;}
        return;
    }
    if(A.IsSaving()&&!A.IsByteSwapping())
    {
        FResidentPage Page(A);
        Roster(Page);
        Page.Flush();
    }
    else Roster(A);
    if(A.IsLoading())
    {
        Bound=false;
        if(!A.IsError()&&!Validate())A.SetError();
    }
}

bool FCommunity::Validate()const
{
    if(Minute< -1||Minute>MAX_int32-Day*32)return false;
    auto Optional=[this](int I){return I==-1||People.IsValidIndex(I);};
    auto PlanId=[this](int K){return K==-1||Plans.IsValidIndex(K);};
    if(!PlanId(Taken)||!PlanId(PlayerMeet))return false;
    for(const auto& Row:Retreats)
    {
        const auto& R=Row.Value;
        if(!People.IsValidIndex(Row.Key)||R.Begin<0||R.Begin>Minute+20||
           R.End<=R.Begin||R.End-R.Begin>134||R.Destination<=0||R.Start.ContainsNaN()||
           R.Start.GetAbsMax()>=500000.)return false;
    }
    TSet<int> Ids;
    for(int I=0;I<People.Num();++I)
    {
        const auto& C=People[I];
        if(C.Persistent<0||Ids.Contains(C.Persistent)||!PlanId(C.Plan)||
           !Optional(C.RetryFriend)||!Optional(C.SupperGuest)||!Optional(C.Lead)||
           !FMath::IsFinite(C.Roused)||C.Target<1||C.Cash<0||C.Cash>10000000||C.Pay<1||C.Pay>10000||
           C.Deposit<0||C.Deposit>10000000||C.Living<1||C.Living>10000)return false;
        for(const auto* B:{&C.Lunch,&C.Games})if(B->Place&&
            (B->Out<0||B->Arrive<B->Out||B->Leave<B->Arrive||B->End<B->Leave||
             B->End-B->Out>Day||B->Seat<0||B->Seat>4096))return false;
        Ids.Add(C.Persistent);
        for(const auto& T:C.Ties)if(!People.IsValidIndex(T.Other)||T.Other==I||
           T.Affinity<0||T.Affinity>100||T.Faith<0||T.Faith>100||T.Story>5)return false;
        for(const auto& M:C.Past)if(M.Other!=Player&&!Optional(M.Other))return false;
    }
    for(const auto& P:Plans)
        if(!People.IsValidIndex(P.Host)||!Optional(P.Guest)||!Optional(P.Invited)||
           !Optional(P.Alternative)||!Optional(P.Driver)||!Optional(P.Requester)||
           P.Begin<0||P.Begin>MAX_int32-Day||P.Guest==P.Host||P.Bay<0||P.Bay>128)return false;
    for(const auto& N:Mail)if(!People.IsValidIndex(N.Person)||!Optional(N.Other))return false;
    return true;
}

FBond* FCitizen::Tie(int I)
{
    return Ties.FindByPredicate([I](const FBond& T){return T.Other==I;});
}
const FBond* FCitizen::Tie(int I)const
{
    return Ties.FindByPredicate([I](const FBond& T){return T.Other==I;});
}
const FMemory* FCitizen::Recall(int Other)const
{
    for(int I=Past.Num()-1;I>=0;--I)
        if(Other<0||Past[I].Other==Other)return &Past[I];
    return nullptr;
}
bool FCitizen::AtWork(int At)const
{
    if(OnCall(At))return true;
    const int Start=At-Origin.Begin;
    const int WorkDay=FMath::FloorToInt(Start/double(Day));
    return (WorkDay-Origin.Weekend+700)%7>=2 && Start-WorkDay*Day<Origin.Duration;
}
FIntPoint FCitizen::SleepWindow(int When)const
{
    const auto& O=Origin;
    const int Early=31+O.Journey+int(Drive)/5;
    const int Starts=O.Begin-Early;
    // Keep both sides of midnight in the same sleep interval. Use stable
    // traits for the normal wake time even as the previous day's pay settles.
    const int Cycle=FMath::FloorToInt((When-Starts+Day/2)/double(Day))*Day;
    const bool bWorkDay=AtWork(Cycle+O.Begin);
    const int Rest=FMath::Clamp(7*60+int(Patient)/2,240,FMath::Max(240,Day-O.Duration-2*O.Journey-65));
    int Wake=Cycle+Starts+(bWorkDay?0:38+int(Sociable)/3);
    int Start=Cycle+Starts-Rest;
    return FIntPoint(Start,Wake);
}

int FCitizen::LostRest()const
{
    if(HomeAfter<0)return 0;
    const auto Regular=SleepWindow(HomeAfter);
    // A daytime return belongs to a different part of the day. Extra time
    // in bed on a day off absorbs a small delay.
    if(HomeAfter>=Regular.Y+90||HomeAfter<=Regular.X)return 0;
    const int Usual=FMath::Clamp(7*60+Patient/2,240,FMath::Max(240,Day-Origin.Duration-2*Origin.Journey-65));
    return FMath::Clamp(Usual-(Regular.Y-HomeAfter),0,Usual);
}

void FCitizen::ReturnAt(int Arrival)
{
    if(Arrival<=HomeAfter)return;
    const int Previous=HomeAfter>=0&&SleepWindow(HomeAfter).X==SleepWindow(Arrival).X?LostRest():0;
    HomeAfter=Arrival;
    // A later journey supersedes an earlier estimate. The same hour of
    // lost sleep must not be charged twice on a combined trip.
    Tired=FMath::Clamp(Tired+FMath::Min(26,LostRest()/8)-FMath::Min(26,Previous/8),0,100);
}

bool FPlan::Open(int At)const
{
    return Need!=ENeed::None&&Prepared&&At<Due()&&Result==EOutcome::Pending&&
           (Reply==EReply::Unasked||Reply==EReply::Offered);
}

FPlan* FCommunity::Booking(int I)
{
    return People.IsValidIndex(I)&&Plans.IsValidIndex(People[I].Plan)?&Plans[People[I].Plan]:nullptr;
}
const FPlan* FCommunity::Booking(int I)const
{
    return People.IsValidIndex(I)&&Plans.IsValidIndex(People[I].Plan)?&Plans[People[I].Plan]:nullptr;
}
int FCommunity::Area(int At)const
{
    const auto* V=Site(At);
    return V?V->District:-1;
}
FVector FCommunity::Spot(const FPlan& P)const
{
    const auto* V=Site(P.Place);
    if(!V)return FVector::ZeroVector;
    return V->Bays.IsValidIndex(P.Bay)?V->Bays[P.Bay]:V->Point;
}

// A lease is a real cost. After moving once, revisit the idea only when
// the current lease can end, rent can still fall, and there is a shorter
// commute. This also prevents switching back and forth between two flats.
static bool BetterFlat(const FCommunity& Community,const FCitizen& C,int Id,int Today)
{
    if(Id==C.Home||Id==C.Work)return false;
    const auto* V=Community.Site(Id);
    if(!V||V->Type!=ESpot::Housing||V->Bays.IsEmpty())return false;
    if(C.MovedDay<0)return true;
    if(Today-C.MovedDay<42||C.Living<=17||Id==C.Origin.Home)return false;
    const auto* Home=Community.Site(C.Home);
    const auto* Work=Community.Site(C.Work);
    return Home&&Work&&FVector::Dist2D(V->Point,Work->Point)+6000.<FVector::Dist2D(Home->Point,Work->Point);
}

void FCommunity::StartGoal(FCitizen& C,int Today)
{
    const uint32 V=Noise(Seed,C.Persistent,C.Achieved);
    const EWish DefaultGoals[]={EWish::Family,EWish::Licence,EWish::Stall,EWish::Family,
        EWish::Lease,EWish::Stall,EWish::Tools,EWish::Club,EWish::Licence,
        EWish::Lease,EWish::Tools,EWish::Tools,EWish::Stall,EWish::Stall,EWish::Family};
    EWish WantNow=DefaultGoals[int(C.Origin.Trade)];
    if(C.Achieved||V%5==0)
    {
        if(C.Tired>76)WantNow=EWish::Family;
        else if(C.Arrears>0||C.Drive>79)WantNow=EWish::Licence;
        else if(C.Sociable>74)WantNow=EWish::Club;
        else if(C.Interest==EInterest::Cooking)WantNow=EWish::Stall;
        else if(C.Interest==EInterest::Craft)WantNow=EWish::Tools;
        else WantNow=EWish((V/7)%int(EWish::Count));
        if(C.Achieved&&WantNow==C.Wish)WantNow=EWish((int(WantNow)+1+V%5)%6);
    }
    // A staffed desk can be reached from another address. A fixed household,
    // school dormitory or vehicle route cannot be reassigned to an arbitrary flat.
    if(WantNow==EWish::Lease)
    {
        const auto* Options=LocalPlaces.Find(Area(C.Home));
        const bool HasFlat=Options&&Options->ContainsByPredicate([&](int Id)
            {return BetterFlat(*this,C,Id,Today);});
        if(!C.Origin.FixedPost||C.Origin.HomePost||C.Origin.Transit||!HasFlat)
            WantNow=C.Sociable>55?EWish::Club:EWish::Tools;
        if(C.Achieved&&WantNow==C.Wish)WantNow=EWish::Family;
    }
    C.Wish=WantNow;
    C.NextHome=0;
    const int Prices[]={205,145,175,210,85,105};
    C.Target=Prices[int(C.Wish)]+int(V%6)*10;
    C.Practice=0;
    C.Week=Today/7;
    C.WeeklyTarget=FMath::Min(C.Target,C.Deposit+45+C.Drive/2);
}

void FCommunity::Bind(int WorldSeed,TArray<FOrigin> Origins,TArray<FVenue> Sites,
                      const TMap<int,int>& Injuries,const TSet<int>& Converted)
{
    Bound=false;
    Seed=WorldSeed;
    Places.Reset();ByKey.Reset();Active.Reset();LocalPlaces.Reset();Food.Reset();Cafes.Reset();
    for(auto& V:Sites)
    {
        if(!V.Bays.IsEmpty())LocalPlaces.FindOrAdd(V.District).Add(V.Id);
        if(V.Serves()&&V.Seats(false)>0)Food.FindOrAdd(V.District).Add(V.Id);
        if(!V.Computers.IsEmpty())Cafes.FindOrAdd(V.District).Add(V.Id);
        Places.Add(V.Id,MoveTemp(V));
    }
    if(Places.IsEmpty()||Origins.IsEmpty())return;
    IndexFreeTime();
    // A district boundary does not make the bakery across the street too far.
    // Check nearby blocks once at bind time and share the result across shifts.
    {
        auto Cell=[](const FVector& P)
        {
            // One cell must cover the furthest optional after-work stop.
            constexpr double Span=FVenue::LongestWalk*388.;
            return FIntPoint(FMath::FloorToInt(P.X/Span),FMath::FloorToInt(P.Y/Span));
        };
        TMap<FIntPoint,TArray<int>> Shops;
        for(const auto& Row:Places)
        {
            const auto& V=Row.Value;
            if((V.Serves()&&V.Seats(false)>0)||!V.Computers.IsEmpty())
                Shops.FindOrAdd(Cell(V.Point)).Add(V.Id);
        }
        for(auto& Row:Places)
        {
            auto& From=Row.Value;
            From.MealsOnFoot.Reset();
            From.GamesOnFoot.Reset();
            FIntPoint Center=Cell(From.Point);
            for(int X=-1;X<=1;++X)for(int Y=-1;Y<=1;++Y)
            {
                const auto* Around=Shops.Find(Center+FIntPoint(X,Y));
                if(!Around)continue;
                for(int Id:*Around)
                {
                    const auto& To=Places.FindChecked(Id);
                    const int Walk=FMath::CeilToInt(FVector::Dist2D(From.Point,To.Point)/388.)+2;
                    if(Walk<=24&&To.Serves()&&To.Seats(false)>0)From.MealsOnFoot.Add({Id,Walk});
                    if(Walk<=FVenue::LongestWalk&&!To.Computers.IsEmpty())From.GamesOnFoot.Add({Id,Walk});
                }
            }
            auto Nearer=[](const FVenue::FStop& A,const FVenue::FStop& B)
            {
                return A.Minutes!=B.Minutes?A.Minutes<B.Minutes:A.Place<B.Place;
            };
            From.MealsOnFoot.Sort(Nearer);From.GamesOnFoot.Sort(Nearer);
        }
    }
    TMap<int,int> Slots;
    for(int I=0;I<People.Num();++I){Slots.Add(People[I].Persistent,I);People[I].Origin.Key=-1;}
    TArray<int> Added;
    Origins.Sort([](const FOrigin& A,const FOrigin& B){return A.Persistent<B.Persistent;});
    for(auto& O:Origins)
    {
        if(!Places.Contains(O.Home)||!Places.Contains(O.Work)||ByKey.Contains(O.Key))continue;
        int* Old=Slots.Find(O.Persistent);
        const int I=Old?*Old:People.AddDefaulted();
        auto& C=People[I];
        ByKey.Add(O.Key,I);Active.Add(I);
        C.Hurt=Converted.Contains(O.Key)?100:Injuries.FindRef(O.Key);
        C.Origin=MoveTemp(O);
        if(Old)
        {
            if(!Places.Contains(C.Home)||(C.Origin.FormerDoor>0&&C.Home==C.Origin.FormerDoor&&C.Origin.HomePost)||
               (C.MovedDay<0&&!C.Origin.HomePost&&!C.Origin.Transit&&C.Origin.FixedPost&&C.Origin.Home!=C.Work&&
                ((C.Home==C.Work&&Places.FindChecked(C.Home).Type!=ESpot::Housing)||
                 (C.Home==C.Origin.FormerDoor&&C.Origin.FormerDoor>0)||
                 (C.Home==C.Origin.FormerRemoteHome&&C.Origin.FormerRemoteHome>0))))
                C.Home=C.Origin.Home;
            if(!Places.Contains(C.Work))C.Work=C.Origin.Work;
            if(!Places.Contains(C.NextHome))C.NextHome=0;
            auto Valid=[&](const FBreak& B,bool Game)
            {
                const auto* V=Site(B.Place);
                return V&&B.Seat>=0&&B.Seat<V->Seats(Game);
            };
            if(!Valid(C.Lunch,false))C.Lunch={};
            if(!Valid(C.Games,true))C.Games={};
            continue;
        }
        C.Persistent=C.Origin.Persistent;
        C.Home=C.Origin.Home;C.Work=C.Origin.Work;
        FRandomStream Draw(int32(Noise(Seed,C.Persistent,139)));
        C.Loyal=Draw.RandRange(12,98);C.Drive=Draw.RandRange(12,98);
        C.Sociable=Draw.RandRange(12,98);C.Patient=Draw.RandRange(12,98);
        C.Interest=EInterest(Draw.RandRange(0,int(EInterest::Count)-1));
        C.Pay=Draw.RandRange(36,60)+(C.Origin.Trade==ETrade::Clinic?9:0);
        C.Living=Draw.RandRange(19,34);
        C.Cash=C.Origin.InitialCash>=0?C.Origin.InitialCash:Draw.RandRange(9,125);
        C.Deposit=Draw.RandRange(0,75);
        C.Tired=Draw.RandRange(12,65);
        StartGoal(C,FMath::Max(0,Minute/Day));
        if(C.Wish==EWish::Lease)
        {
            C.Deposit=Draw.RandRange(45,C.Target);
            C.WeeklyTarget=FMath::Min(C.Target,C.Deposit+45+C.Drive/2);
        }
        Added.Add(I);
        Slots.Add(C.Persistent,I);
    }
    AllocateContacts(Added);
    for(auto& P:Plans)
    {
        if(!Site(P.Place))P.Place=People[P.Host].Home;
        if(!Site(P.HostFrom))P.HostFrom=People[P.Host].Work;
        if(!Site(P.GuestFrom)&&P.Guest>=0)P.GuestFrom=People[P.Guest].Home;
    }
    Trips.SetNum(Day/30);
    for(auto& Slice:Trips)Slice.Reset();
    Households.Reset();HomeChanged.Reset();NewCommutes.Reset();
    for(int I:Active)
    {
        Households.FindOrAdd(People[I].Home).Add(I);
        CacheTravel(I);
    }
    ++AddressVersion;
    Bound=true;
    Schedule();
}

void FCommunity::AllocateContacts(const TArray<int>& Newcomers)
{
    if(Newcomers.IsEmpty())return;
    // Build a small, overlapping network around homes and shared work places.
    // A pair has one common history but two independent interpretations of it.
    TMap<int,TArray<int>> Homes,Teams,Areas;
    for(int I:Active)
    {
        Homes.FindOrAdd(People[I].Home).Add(I);
        Teams.FindOrAdd(People[I].Work).Add(I);
        Areas.FindOrAdd(Area(People[I].Home)).Add(I);
    }
    auto Link=[&](int I,int J,EKin Kind)
    {
        const auto A=Noise(Seed,People[I].Persistent,People[J].Persistent);
        const auto B=Noise(Seed,People[J].Persistent,People[I].Persistent);
        // A shared move, loan, shift, dispute, missed train or school project.
        const uint8 Story=uint8((A^B)%6);
        auto Side=[&](int Owner,int FriendIndex,uint32 Personal)
        {
            FCitizen& C=People[Owner];
            FBond& T=C.Ties.AddDefaulted_GetRef();
            T.Other=FriendIndex;T.Story=Story;T.Kind=Kind;
            T.Affinity=ClampBond(26+int(Personal%54)+C.Sociable/9+(Kind==EKin::Family?12:0));
            T.Faith=ClampBond(32+int((Personal/37)%42)+C.Patient/7);
            if(Story==1||Story==2)T.Owed=(Owner==I)==(A>B)?1:-1;
            if(Story==3)
            {
                T.Grudge=T.Faith<59;
                T.Faith-=18;T.Affinity-=12;
                if(T.Grudge)T.CoolUntil=1;
            }
            if(Story==4&&((A+B)%4==0)&&((Owner==I)==(A<B)))T.Broken=1;
        };
        Side(I,J,A);Side(J,I,B);
    };
    auto Pick=[&](int I,EKin Kind,const TArray<int>& Pool,bool Distant)
    {
        FCitizen& C=People[I];
        if(Pool.Num()==0||C.Ties.Num()>=7)return false;
        int Best=-1,Score=MIN_int32;
        int Start=int(Noise(Seed,C.Persistent,int(Kind))%Pool.Num());
        for(int N=0;N<FMath::Min(48,Pool.Num());++N)
        {
            int J=Pool[(Start+N)%Pool.Num()];
            auto& D=People[J];
            if(J==I||D.Ties.Num()>=8||C.Tie(J))continue;
            const int Distance=int(FVector::Dist2D(Site(C.Home)->Point,Site(D.Home)->Point)/100.);
            const int Match=int(Noise(C.Persistent,D.Persistent,Seed)%16)-6*D.Ties.Num()+
                (C.Interest==D.Interest?29:0)+(C.Origin.Trade==D.Origin.Trade?6:0)-
                FMath::Min(Distance/(Distant?14:3),500);
            if(Match>Score){Score=Match;Best=J;}
        }
        if(Best>=0)Link(I,Best,Kind);
        return Best>=0;
    };
    for(EKin Kind:{EKin::Family,EKin::Colleague,EKin::Neighbour,EKin::Friend,EKin::OldFriend})
    for(int I:Newcomers)
    {
        const FCitizen& C=People[I];
        if(C.Ties.Num()>=6||C.Ties.ContainsByPredicate([&](const auto& T){return T.Kind==Kind;}))continue;
        if(Kind==EKin::Colleague)
        {
            Pick(I,Kind,Teams.FindChecked(C.Work),false);
            continue;
        }
        if(Kind==EKin::Family&&Pick(I,Kind,Homes.FindChecked(C.Home),false))continue;
        if(Kind==EKin::OldFriend&&C.Persistent%4==0&&Pick(I,Kind,Active,true))continue;
        if(!Pick(I,Kind,Areas.FindChecked(Area(C.Home)),false)&&Kind!=EKin::Neighbour)
            Pick(I,Kind,Active,true);
    }
    for(int I:Newcomers)
        while(People[I].Ties.Num()<3&&Pick(I,EKin::OldFriend,Active,true)){}
}

void FCommunity::Remember(int I,int Other,EMemory Event,EActivity What,int Where,EReason Why)
{
    if(!Alive(I))return;
    auto& C=People[I];
    if(C.Past.Num()>=12)C.Past.RemoveAt(0,1,EAllowShrinking::No);
    const FMemory M{Minute,Other,Where,Event,What,Why};
    C.Past.Add(M);
    if(Other==Player)
    {
        C.PlayerMemory=M;
        C.LastPlayer=Minute;
    }
}

void FCommunity::Adjust(int I,int J,int Warmth,int Trust)
{
    if(!Alive(I))return;
    if(auto* T=People[I].Tie(J))
    {
        T->Affinity=ClampBond(T->Affinity+Warmth);
        T->Faith=ClampBond(T->Faith+Trust);
    }
}

void FCommunity::Notify(int I,EMemory Entry,const FPlan& P)
{
    if(Mail.Num()>=24)Mail.RemoveAt(0,1,EAllowShrinking::No);
    const bool Thank=Entry==EMemory::Helped;
    const int At=Thank?People[I].SupperSite:Entry==EMemory::Told?
        (People[I].AtWork(Minute)?People[I].Work:People[I].Home):HelpPlace(P);
    const int When=Thank?People[I].NextSupper*Day+1170:P.Begin;
    const int Other=Thank?People[I].SupperGuest:Entry==EMemory::Told?P.HeardAt:P.Partner(I);
    Mail.Add({I,Minute+Day*8,At,Minute,When,Other,Entry,P.What,P.Need});
}

int FCommunity::Pressure(int I,int Extra)const
{
    const auto& C=People[I];
    const int Days=7-Minute/Day%7;
    const int Gap=FMath::Max(0,C.WeeklyTarget-C.Deposit);
    return C.Drive/3+FMath::Clamp(C.Living*2-C.Cash,0,45)+FMath::Min(C.Arrears,35)
        +FMath::Min(Gap/Days,33)+Extra-C.Tired/3-(C.LastExtra>=Minute/Day-1?14:0);
}

int FCommunity::PromiseValue(int I,int Other,EActivity Activity)const
{
    const auto& C=People[I];
    const auto* T=C.Tie(Other);
    if(!T)return 0;
    return C.Loyal/3+T->Affinity/3+T->Faith/5+12*T->Owed+
        FMath::Min(35,14*T->Broken)+(Activity==EActivity::Move||Activity==EActivity::MakePeace?15:0)
        +(T->Kind==EKin::Family?10:0)-(T->Grudge?24:0);
}

int FCommunity::Rank(int I,const FBond& T,EActivity What)const
{
    const auto& C=People[I];
    const auto& D=People[T.Other];
    const int Today=Minute/Day;
    const int Distance=int(FVector::Dist2D(Site(C.Home)->Point,Site(D.Home)->Point)/100);
    const bool Far=Distance>450;
    int Score=T.Affinity/2+T.Faith+T.Owed*7+FMath::Clamp(Today-T.LastMet,0,8)*3
        -FMath::Clamp(3+T.LastAsked-Today,0,3)*15-(Far?36:Distance/14);
    if(C.Interest==D.Interest)Score+=23;
    if(What==EActivity::Visit&&T.Kind==EKin::Family)Score+=55;
    if(What==EActivity::Repair||What==EActivity::Trial||What==EActivity::Lesson)
    {
        if(T.Kind==EKin::Colleague)Score+=29;
        if(D.Origin.Trade==ETrade::Mechanic&&What==EActivity::Repair)Score+=30;
        if((D.Origin.Trade==ETrade::Kitchen||D.Origin.Trade==ETrade::Baker)&&What==EActivity::Trial)Score+=30;
    }
    if(What==EActivity::Move&&D.Origin.OwnCar)Score+=35;
    if(T.Grudge||T.CoolUntil>Today)Score-=135;
    if(What==EActivity::MakePeace)Score+=T.Broken*38+(T.Grudge?90:0);
    return Score;
}

bool FCommunity::Invite(int I,int J,EActivity What,int Begin,int Venue,bool Backup)
{
    if(!Alive(I)||!Alive(J))return false;
    FCitizen& H=People[I];
    FCitizen& G=People[J];
    FBond* A=H.Tie(J);
    FBond* B=G.Tie(I);
    if(!A||!B)return false;
    A->LastAsked=Minute/Day;
    const bool Busy=G.Plan>=0||G.NextSupper==Begin/Day||G.AtWork(Begin)||G.AtWork(Begin+60)||G.AtWork(Begin-20);
    const bool Same=H.Interest==G.Interest;
    const bool Tense=B->CoolUntil>Minute/Day||B->Grudge;
    const int Will=PromiseValue(J,I,What)+G.Sociable/4+(Same?16:0)
        +(What==Project(G.Wish)?12:0)+(What==EActivity::MakePeace?G.Patient/3:0);
    EReason Reason=EReason::Loyalty;
    if(Busy)Reason=EReason::AnotherPlan;
    else if(G.Hurt>=55)Reason=EReason::Health;
    else if(Tense&&Will<82)Reason=EReason::PriorSnub;
    else if(Will<28+G.Tired/2)Reason=EReason::Rest;
    else if(B->Owed>0)Reason=EReason::Owes;
    else if(B->Broken>0)Reason=EReason::KeepWord;
    else if(Same)Reason=EReason::SharedInterest;
    if(Reason==EReason::AnotherPlan||Reason==EReason::Health||
       Reason==EReason::PriorSnub||Reason==EReason::Rest)
    {
        // The host hears a refusal. A private motive isn't telepathically shared.
        Remember(J,I,EMemory::Declined,What,Venue,Reason);
        Remember(I,J,EMemory::Rebuffed,What,Venue,Busy?EReason::AnotherPlan:EReason::Requested);
        if(Reason==EReason::PriorSnub)
        {
            A->CoolUntil=Minute/Day+2;
            Adjust(I,J,-2,0);
        }
        return false;
    }
    G.Aim=What;G.Motive=Reason;
    Remember(J,I,EMemory::Accepted,What,Venue,Reason);
    Remember(I,J,Backup?EMemory::Replacement:EMemory::Invite,What,Venue,
             Backup?EReason::Fallback:H.Motive);
    return true;
}

int FCommunity::Alternative(int I,int Exclude,bool NeedCar,EActivity What,int Begin)
{
    const auto& C=People[I];
    int Best=MIN_int32,Other=-1;
    for(const auto& T:C.Ties)
    {
        int J=T.Other;
        if(J==Exclude||!Alive(J)||T.CoolUntil>Minute/Day||T.LastAsked==Minute/Day)continue;
        if(NeedCar&&!People[J].Origin.OwnCar)continue;
        const int Score=Rank(I,T,What)-(People[J].AtWork(Begin)?26:0);
        if(Score>Best&&Score>0){Other=J;Best=Score;}
    }
    return Other;
}

int FCommunity::ChooseSite(int I,int J,EActivity What,int Begin)const
{
    const auto& C=People[I];
    const auto& D=Alive(J)?People[J]:C;
    const auto* List=LocalPlaces.Find(Area(C.Home));
    if(What==EActivity::Visit)
    {
        // Visiting a friend starts at that friend's address even if the
        // two people live on opposite sides of a district boundary.
        const auto* Home=Site(D.Home);
        return Home&&Reservations.FindRef(Group(D.Home,Begin))<Home->Bays.Num()?D.Home:0;
    }
    const FVector A=Site(C.AtWork(Begin-90)?C.Work:C.Home)->Point;
    const FVector B=Site(D.AtWork(Begin-90)?D.Work:D.Home)->Point;
    int Best=MIN_int32,Place=0;
    if(What==EActivity::Supper)
    {
        // A personal invitation is rare. Include the next district when
        // a village has no restaurant. Never choose a random empty doorway.
        for(const auto& It:Places)
        {
            const auto& V=It.Value;
            if(!V.Serves()||V.Bays.IsEmpty())continue;
            const int Used=Begin/Day==Minute/Day?Reservations.FindRef(Group(It.Key,Begin)):0;
            if(Used>=V.Bays.Num())continue;
            int Cost=int((FVector::Dist2D(V.Point,A)+FVector::Dist2D(V.Point,B))/100.);
            Cost+=Used*38+(V.Takeaway.IsEmpty()?50:0)+(V.District==Area(C.Home)?0:110);
            if(-Cost>Best||(-Cost==Best&&It.Key<Place)){Place=It.Key;Best=-Cost;}
        }
        if(Place)return Place;
        return Reservations.FindRef(Group(C.Home,Begin))<Site(C.Home)->Bays.Num()?C.Home:0;
    }
    if(!List)return 0;
    for(int Id:*List)
    {
        const FVenue& V=Places.FindChecked(Id);
        const bool Familiar=Id==C.Home||Id==D.Home;
        const bool Job=Id==C.Work||Id==D.Work;
        const int Used=Reservations.FindRef(Group(Id,Begin));
        if(Used>=V.Bays.Num())continue;
        const int Travel=int((FVector::Dist2D(V.Point,A)+FVector::Dist2D(V.Point,B))/100);
        int Score=-Travel/5-Used*24;
        switch(What)
        {
        case EActivity::Trial:
            if(V.Serves())Score+=168;
            else if(!Familiar)continue;
            if(Id==C.Work)Score+=65;
            break;
        case EActivity::Lesson:
            if(!Familiar&&!Job&&V.Type!=ESpot::Culture&&V.Type!=ESpot::Park)continue;
            if(Job||V.Type==ESpot::Culture)Score+=90;
            if(Id==D.Work)Score+=44;
            break;
        case EActivity::Repair:
            if(V.Workshop)Score+=220;
            else if(!Familiar&&V.Type!=ESpot::Shop&&!(Job&&V.Type==ESpot::Work))continue;
            if(Id==C.Work||Id==C.Home)Score+=66;
            break;
        case EActivity::Move:
        case EActivity::Viewing:
            if((C.NextHome&&C.NextHome!=Id)||!BetterFlat(*this,C,Id,Begin/Day))continue;
            Score-=int(FVector::Dist2D(Site(C.Work)->Point,V.Point)/490.);
            break;
        case EActivity::Outing:
            if(V.Type==ESpot::Park||V.Type==ESpot::Culture)Score+=120;
            else if(!V.Serves()&&V.Type!=ESpot::Street&&V.Type!=ESpot::Shop)continue;
            if(C.Interest==EInterest::Cooking&&V.Type==ESpot::Food)Score+=101;
            if(C.Interest==EInterest::Trail&&Travel>450)Score+=80;
            break;
        default:
            if(!Familiar&&!V.Serves()&&V.Type!=ESpot::Park&&V.Type!=ESpot::Culture)continue;
            if(V.Type==ESpot::Food)Score+=110;
            if(Id==C.Home)Score+=36;
            break;
        }
        if(Score>Best){Best=Score;Place=Id;}
    }
    return Place;
}

void FCommunity::NewDay(bool SettleYesterday)
{
    const int Today=Minute/Day;
    for(int I:Active)
    {
        FCitizen& C=People[I];
        if(SettleYesterday&&Alive(I))
        {
            // A missed shift costs income. Living expenses still fall due.
            const bool Sick=C.Aim==EActivity::Recover;
            const int Wage=Sick?0:(C.OnShift?C.Pay:0)+(C.LastExtra==Today-1?C.ExtraPay():0);
            if(C.Hurt>0)C.Hurt=FMath::Max(0,C.Hurt-(Sick?23:12));
            C.Cash+=Wage;
            C.Tired=FMath::Clamp(C.Tired+(Wage?3:-22)+(C.LastExtra==Today-1?C.ExtraPay()/2:0),0,100);
            const int Bill=C.Living+C.Arrears;
            C.Arrears=FMath::Clamp(Bill-C.Cash,0,500);
            C.Cash=FMath::Max(0,C.Cash-Bill);
            const int Saving=FMath::Clamp(C.Cash-C.Living,0,FMath::Clamp(C.Target-C.Deposit,0,8+C.Drive/5));
            C.Cash-=Saving;C.Deposit+=Saving;
            if(C.Deposit>=C.Target&&C.Practice>=NeedPractice(C.Wish))
            {
                const EWish Previous=C.Wish;
                int Place=C.Work;
                if(Previous==EWish::Lease)Place=C.Home;
                else if(Previous==EWish::Family||Previous==EWish::Club)
                {
                    C.Sociable=FMath::Min(99,int(C.Sociable)+5);
                    C.Tired=FMath::Max(0,C.Tired-18);
                }
                else C.Pay=FMath::Min(125,C.Pay+(Previous==EWish::Stall?6:3));
                C.Deposit-=C.Target;
                ++C.Achieved;
                Remember(I,-1,EMemory::Milestone,Project(Previous),Place,EReason::Project);
                StartGoal(C,Today);
            }
            C.Cash=FMath::Min(1000000,C.Cash);
        }
        if(C.Week!=Today/7)
        {
            C.Week=Today/7;
            C.WeeklyTarget=FMath::Min(C.Target,C.Deposit+45+C.Drive/2);
        }
        C.Plan=-1;C.ExtraFrom=-1;C.ExtraTo=-1;
        C.Lunch={};C.Games={};
        C.OnShift=Alive(I)&&C.Hurt<55&&C.AtWork(Minute+C.Origin.Begin);
        C.Aim=C.OnShift?EActivity::Duty:EActivity::Home;
        C.Motive=C.OnShift&&C.Deposit<C.WeeklyTarget?EReason::Savings:EReason::Routine;
        if(!Alive(I)||C.Hurt>=55){C.Aim=EActivity::Recover;C.Motive=EReason::Health;}
        if(C.LeadUntil<=Minute)C.Lead=-1;
        if(C.NextSupper>=0&&C.NextSupper<Today){C.NextSupper=-1;C.SupperGuest=-1;C.SupperSite=0;}
    }
    Plans.Reset();Reservations.Reset();Demand.Reset();Tables.Reset();TodayOut.Reset();
    for(auto& Slice:Meetings)Slice.Reset();
    Mail.RemoveAll([&](const FNotice& N){return N.Until<=Minute;});
    Taken=-1;PlayerMeet=-1;
    Step=0;
    Upcoming.Reset();
}

// In island minutes, not frames. The cursor can be reconstructed from Minute
// after a save. Promised dinners take precedence over deferred invitations,
// then the rest of the population gets a turn in a rotating order.
static constexpr int PlanUntil=36;

void FCommunity::PlanDay()
{
    const int Today=Minute/Day;
    const int Start=Today*Day;
    const int Part=Minute-Start-1;
    const int Pass=Part<1?0:Part<5?1:2;
    const int Piece=Pass==0?0:Pass==1?Part-1:Part-5;
    const int Pieces=Pass==0?1:Pass==1?4:PlanUntil-5;
    // Time offers are 120 minutes apart, leaving each meeting place time to clear.
    static constexpr int Hours[]={19,17,21,15,13,11,9};
    const int N=Active.Num();
    const int First=N?(uint32(Today)*173u)%N:0;
    for(int Ord=N*Piece/Pieces;Ord<N*(Piece+1)/Pieces;++Ord)
    {
        int I=Active[(Ord+First)%N];
        FCitizen& H=People[I];
        if(!H.Alive()||H.Plan>=0||H.Hurt>=55)continue;
        const bool Supper=H.NextSupper==Today;
        const bool Retry=H.RetryDay>=0&&H.RetryDay<=Today;
        if(Pass!=(Supper?0:Retry?1:2))continue;
        EActivity What=Project(H.Wish);
        int J=-1;
        EReason Why=EReason::Project;
        if(Supper)
        {
            What=EActivity::Supper;Why=EReason::FollowUp;
            J=H.SupperGuest;
        }
        else if(Retry)
        {
            J=H.RetryFriend;What=H.RetryWhat;Why=EReason::KeepWord;
            H.RetryDay=-1;H.RetryFriend=-1;
            // The friend may have reached out first during the postponement.
            // Only the host's own recollection is needed, even on old saves.
            if(What==EActivity::MakePeace)
            {
                const auto* Unsettled=H.Tie(J);
                if(!Unsettled||(!Unsettled->Grudge&&!Unsettled->Broken))
                {
                    H.Attempts=0;
                    continue;
                }
            }
        }
        else
        {
            // Someone with an outstanding debt or broken promise may make the
            // first call even on a work day usually spent saving or resting.
            int Best=0;
            for(const auto& T:H.Ties)
            {
                if(!Alive(T.Other)||T.CoolUntil>Today||T.LastAsked>=Today-1)continue;
                int Duty=T.Broken*17+T.Owed*14+H.Loyal/3+(T.Grudge?H.Patient/4:0);
                if((T.Broken>0||T.Owed>0||T.Grudge)&&Duty>44&&Duty>Best&&
                   (T.LastMet<Today-1||T.Broken>0))
                {
                    J=T.Other;Best=Duty;
                    What=(T.Broken>0||T.Grudge)?EActivity::MakePeace:EActivity::Visit;
                    Why=T.Broken>0?EReason::KeepWord:T.Grudge?EReason::Loyalty:EReason::Owes;
                }
            }
            if(J<0)
            {
                int Appetite=H.Sociable/3+H.Drive/6+FMath::Clamp(Today-H.LastSuccess,0,5)*9
                    +(H.OnShift?0:34)+(H.Practice<NeedPractice(H.Wish)?10:-18)-H.Tired/3;
                if(Appetite<51||(H.OnShift&&H.LastSuccess==Today-1&&H.Sociable<83))
                {
                    if(!H.OnShift)H.Motive=EReason::Rest;
                    continue;
                }
                if(H.Practice>=NeedPractice(H.Wish)||(!H.OnShift&&H.Sociable>60&&Today-H.LastSuccess<=2))
                {
                    What=H.Interest==EInterest::Cooking?EActivity::Trial:EActivity::Outing;
                    Why=EReason::SharedInterest;
                }
            }
        }
        if(What==EActivity::Move&&(!H.NextHome||H.Deposit<H.Target))
        {
            if(H.NextHome)
            {
                H.Motive=EReason::Savings;
                continue;
            }
            What=EActivity::Viewing;
        }
        // An apology or a promise to visit has an addressee. Only a
        // fresh, open-ended visit can start with a different relative.
        const bool Personal=What==EActivity::MakePeace||
            (What==EActivity::Visit&&(Retry||Why==EReason::Owes));
        if(Personal&&!Alive(J)){H.Attempts=0;continue;}
        if(!Alive(J))J=Alternative(I,-1,false,What,Start+1170);
        if(J<0&&!Supper)continue;
        const int FirstOffer=J;
        int Begin=0,Place=0;
        // A preferred interval depends on the activity and the working day.
        // Stagger start times while leaving at least ten minutes between uses.
        int Preferred=0;
        if(!H.OnShift)Preferred=3+(H.Persistent+int(H.Interest))%4;
        if(What==EActivity::Outing&&!H.OnShift)Preferred=5+H.Persistent%2;
        if(What==EActivity::Visit&&H.OnShift)Preferred=H.Patient%2;
        if(What==EActivity::Move||What==EActivity::Viewing)Preferred=3+H.Persistent%3;
        if(Supper)Preferred=0;
        for(int Slot=0;Slot<7;++Slot)
        {
            const int Hour=Hours[(Slot+Preferred)%7];
            if(Supper&&Hour!=19)continue;
            const int Offset=Supper?0:int((uint32(H.Persistent)*23u+H.Patient+Today*13u)%37u)-18;
            const int Time=Start+Hour*60+30+Offset;
            if(!Supper&&(H.AtWork(Time-20)||H.AtWork(Time+65)||H.AtWork(Time)))continue;
            if(!Supper&&Begin&&J>=0&&(People[J].AtWork(Time-20)||People[J].AtWork(Time+65)))continue;
            int SiteId=0;
            if(Supper&&Site(H.SupperSite)&&Reservations.FindRef(Group(H.SupperSite,Time))<Site(H.SupperSite)->Bays.Num())
                SiteId=H.SupperSite;
            if(!SiteId)SiteId=ChooseSite(I,J,What,Time);
            if(!SiteId)continue;
            Place=SiteId;Begin=Time;
            if(J<0||(!People[J].AtWork(Time-20)&&!People[J].AtWork(Time+65)))break;
        }
        if(!Place)
        {
            if(Retry||Supper){H.RetryDay=Today+1;H.RetryFriend=J;H.RetryWhat=What;}
            if(Supper)H.NextSupper=Today+1;
            continue;
        }
        H.Motive=Why;
        if(J>=0&&!Invite(I,J,What,Begin,Place,false))
        {
            const int Next=Personal?-1:Alternative(I,J,false,What,Begin);
            J=-1;
            if(Next>=0)
            {
                // A different relative lives at a different address. If
                // their door is full, keep the original invitation pending.
                const int There=What==EActivity::Visit?ChooseSite(I,Next,What,Begin):Place;
                if(There&&Invite(I,Next,What,Begin,There,true)){J=Next;Place=There;}
            }
        }
        if(J<0&&!Supper&&What!=EActivity::Move&&What!=EActivity::Repair)
        {
            if(H.Attempts<2&&FirstOffer>=0)
            {
                ++H.Attempts;H.RetryDay=Today+1;H.RetryFriend=FirstOffer;H.RetryWhat=What;
                if(const auto* Tie=H.Tie(FirstOffer))H.RetryDay=FMath::Max(H.RetryDay,Tie->CoolUntil);
                Remember(I,FirstOffer,EMemory::Postponed,What,Place,EReason::Fallback);
            }
            else H.Attempts=0;
            H.Motive=EReason::Fallback;
            continue;
        }
        H.Plan=Plans.AddDefaulted();
        FPlan& P=Plans[H.Plan];
        P.Host=I;P.Guest=J;P.Invited=FirstOffer;
        if(J!=FirstOffer)P.Alternative=J;
        P.Begin=Begin;P.Place=Place;P.Bay=Reservations.FindOrAdd(Group(Place,Begin))++;
        P.What=What;P.Why=Why;P.GuestComes=J>=0;
        P.HostFrom=H.AtWork(Begin-90)?H.Work:H.Home;
        H.Aim=What;
        if(Supper)
        {
            H.SupperSite=Place;
            P.ToldPlayer=true;
            Notify(I,EMemory::Invite,P);
        }
        if(J>=0)
        {
            FCitizen& G=People[J];
            G.Plan=H.Plan;
            P.GuestFrom=G.AtWork(Begin-90)?G.Work:G.Home;
            P.Choice=G.Motive;
        }
    }
}

namespace
{
int EventAt(const FPlan& P,int StepNumber)
{
    switch(StepNumber%4)
    {
    case 0:return P.IssueAt();
    case 1:return P.DecisionAt();
    case 2:return P.Begin+35;
    default:return P.Finish();
    }
}
}

// Climbing, crossing the lobby and getting in/out of a chair cost time
// whether or not the player is at this door. One minute on the island is
// 2.5 seconds on foot. A route may require an earlier departure. Never
// change already booked times when the level streams or a save is loaded.
int FCommunity::WalkingTime(const FVenue& A,const FVenue& B,int BeginCm,int EndCm,int Usual)
{
    // A surveyed commute around a block can be several times the straight
    // distance. Budget the actual pavement and both lobbies at 1.6 m/s.
    if(A.StreetGrid&&B.StreetGrid&&A.Id!=B.Id)
        if(const int* Measured=A.Roads.Find(B.Id))
            return FMath::Min(210,FMath::Max(Usual,1+(*Measured+BeginCm+EndCm+399)/400));
    if(BeginCm<=0&&EndCm<=0)return Usual;
    int Road=A.Id==B.Id?0:A.Roads.FindRef(B.Id);
    if(!Road&&A.Id!=B.Id)
        Road=FMath::CeilToInt(FVector::Dist2D(A.Point,B.Point)*1.16);
    // Retain the local access legs for a long motorised transfer.
    if(Road>49000)Road=FMath::Min(Road,Usual*385);
    if(A.Id==B.Id&&A.FoyerCm>0&&BeginCm>=A.FoyerCm&&EndCm>=A.FoyerCm)
        Road=-2*A.FoyerCm;
    return FMath::Min(142,FMath::Max(Usual,1+(Road+BeginCm+EndCm+449)/450));
}

// Book normal flex-time starts once when fitting the map. This is a
// property of a room and its original roster. Moving home, taking overtime,
// loading in a different order or missing a shift cannot re-time the team.
// Use a tiny local calendar per landing. The game never runs a pairwise
// search over the population or adjusts an arrival while it is in progress.
static void StaggerShifts(FCommunity& L)
{
    struct FPass { double Door,Mid; };
    struct FPair { FPass In,Out; };
    TMap<int,TArray<FPair>> Crossings;
    TMap<FIntPoint,int> OfficeTraffic;
    for(int I:L.Active)
    {
        const auto& Person=L.People[I];
        auto& O=L.People[I].Origin;
        if(O.FlexStart<0||O.Transit||!O.FixedPost||O.Home==O.Work)continue;
        const auto* A=L.Site(O.Home);
        const auto* B=L.Site(O.Work);
        if(!A||!B||(!O.OfficeEntrance&&!O.HomeCm&&!O.WorkCm))continue;
        const double Direct=FVector::Dist2D(A->Point,B->Point);
        const int Nominal=FMath::Clamp(FMath::CeilToInt(Direct/385.)+4,7,76);
        const int Trip=FCommunity::WalkingTime(*A,*B,O.HomeCm,O.WorkCm,Nominal);
        const int Link=(A->StreetGrid&&B->StreetGrid)||(O.HomeCm>0&&O.WorkCm>0)?A->Roads.FindRef(B->Id):0;
        const int Interior=O.HomeCm+O.WorkCm;
        const double Street=Link?double(Link):FMath::Clamp(Direct*1.16,0.,FMath::Max(0.,Trip*425.-.7*Interior));
        const double Scale=Trip/FMath::Max(1.,Street+Interior);
        const int Early=O.FlexStart,Late=Early+O.Duration;
        const double House=FMath::Min(1710.,O.HomeCm*.66)*Scale;
        const double Office=FMath::Min(1710.,O.WorkCm*.66)*Scale;
        // On a shared approach the threshold is about two metres from
        // the interior end. The rest of the leg is outside on the pavement.
        const bool PublicDoor=O.OfficeEntrance||(O.HomePost&&(A->EntranceWay>=0||B->EntranceWay>=0));
        const double HomePart=Trip-(PublicDoor?FMath::Min(206,O.HomeCm):O.HomeCm)*Scale;
        const double WorkPart=(PublicDoor?FMath::Min(206,O.WorkCm):O.WorkCm)*Scale;
        const FPair Home={{Late+HomePart,Late+HomePart+House},{Early-HomePart,Early-HomePart-House}};
        const FPair Work={{Early-WorkPart,Early-WorkPart+Office},{Late+WorkPart,Late+WorkPart-Office}};
        // Large towers have more than 250 staff. Book both directions
        // together, with a constant-time lookup for each candidate minute.
        if(PublicDoor)
        {
            const int Window=O.HomePost?15:120;
            const int WantOffice=O.HomePost?int((uint32(O.Persistent)*2654435761u>>8)%31u)-15:
                O.Duration==720&&(Early==0||Early==720)?
                int((uint32(O.Persistent)*2654435761u>>8)%30u):
                int((uint32(O.Persistent)*2654435761u>>8)%121u)-60;
            auto Slot=[](int Id,double MinuteAt){return FIntPoint(Id,(FMath::RoundToInt(MinuteAt)+Day)%Day);};
            int BestCost=MAX_int32,Selected=0;
            for(int Trial=0;Trial<=2*(Window+FMath::Abs(WantOffice));++Trial)
            {
                const int Delta=(Trial+1)/2;
                if(Delta>=BestCost)break;
                const int Shift=WantOffice+(Trial%2?-Delta:Delta);
                if(FMath::Abs(Shift)>Window||Early+Shift<0||Early+Shift>=Day)continue;
                const int Cost=Delta+
                    10000*(OfficeTraffic.FindRef(Slot(O.Work,Work.In.Door+Shift))+
                           OfficeTraffic.FindRef(Slot(O.Work,Work.Out.Door+Shift)))+
                    12*(OfficeTraffic.FindRef(Slot(O.Home,Home.Out.Door+Shift))+
                        OfficeTraffic.FindRef(Slot(O.Home,Home.In.Door+Shift)));
                if(Cost<BestCost){BestCost=Cost;Selected=Shift;}
            }
            O.Begin=Early+Selected;
            ++OfficeTraffic.FindOrAdd(Slot(O.Work,Work.In.Door+Selected));
            ++OfficeTraffic.FindOrAdd(Slot(O.Work,Work.Out.Door+Selected));
            ++OfficeTraffic.FindOrAdd(Slot(O.Home,Home.In.Door+Selected));
            ++OfficeTraffic.FindOrAdd(Slot(O.Home,Home.Out.Door+Selected));
            continue;
        }
        // Add entries before borrowing pointers. A map growth can move them.
        if(O.HomeCm)Crossings.FindOrAdd(O.Home);
        if(O.WorkCm)Crossings.FindOrAdd(O.Work);
        auto* Lobby=O.HomeCm?Crossings.Find(O.Home):nullptr;
        auto* Studio=O.WorkCm?Crossings.Find(O.Work):nullptr;
        const int Want=FMath::Clamp((O.Persistent%31*7+(O.HomePost?O.Home:O.Work)%31*5)%31-15+
                                   (55-int(Person.Drive))/14,-15,15);
        auto Risk=[](FPass First,FPass Other,int Offset,bool Same)
        {
            double Gap=FMath::Abs(First.Door+Offset-Other.Door);
            if(Gap>720.)Gap=FMath::Abs(Gap-1440.);
            if(Gap>17.)return 0.;
            if(!Same)
            {
                const double From=First.Door+Offset-Other.Door;
                const double To=First.Mid+Offset-Other.Mid;
                return From*To<=0.?9.:FMath::Max(0.,1.-Gap)*12.;
            }
            Gap=FMath::Min(Gap,FMath::Abs(First.Mid+Offset-Other.Mid));
            return Gap>=1.4?0.:Gap>=.65?(1.4-Gap)*12.:(.65-Gap)*100.+10.;
        };
        auto Conflicts=[&](const FPair& Arrival,const TArray<FPair>* Queue,int Offset)
        {
            if(!Queue)return 0.;
            double Cost=0;
            for(const auto& Seen:*Queue)
                Cost+=Risk(Arrival.In,Seen.In,Offset,true)+Risk(Arrival.Out,Seen.Out,Offset,true)+
                      Risk(Arrival.In,Seen.Out,Offset,false)+Risk(Arrival.Out,Seen.In,Offset,false);
            return Cost;
        };
        int Pick=Want;
        double Best=MAX_dbl;
        for(int Trial=0;Trial<=60;++Trial)
        {
            const int Diff=(Trial+1)/2;
            if(Diff>=Best)break;
            const int Offset=Want+(Trial%2?-Diff:Diff);
            if(Offset<-15||Offset>15)continue;
            const double Cost=Diff+Conflicts(Home,Lobby,Offset)+Conflicts(Work,Studio,Offset);
            if(Cost<Best){Best=Cost;Pick=Offset;}
        }
        auto Reserve=[Pick](FPair Row,TArray<FPair>* Queue)
        {
            if(!Queue)return;
            Row.In.Door+=Pick;Row.In.Mid+=Pick;
            Row.Out.Door+=Pick;Row.Out.Mid+=Pick;
            Queue->Add(Row);
        };
        O.Begin=Early+Pick;
        Reserve(Home,Lobby);
        Reserve(Work,Studio);
    }
}

void FCommunity::RebuildTravel()
{
    StaggerShifts(*this);
    for(auto& Slice:Trips)Slice.Reset();
    for(int I:Active)
    {
        const int Before=People[I].Origin.Journey;
        CacheTravel(I);
        if(People[I].Origin.Journey>Before)CacheLateTrip(I);
    }
}

void FCommunity::RefreshJourney(int I)
{
    if(!People.IsValidIndex(I))return;
    const auto& O=People[I].Origin;
    if(O.FixedPost&&!O.Transit)
        for(auto& Slice:Trips)Slice.RemoveSwap(I,EAllowShrinking::No);
    const int Before=O.Journey;
    CacheTravel(I);
    if(O.Journey>Before)CacheLateTrip(I);
}

void FCommunity::CacheTravel(int I)
{
    auto& C=People[I];
    auto& O=C.Origin;
    const auto* A=Site(C.Home);const auto* B=Site(C.Work);
    O.Journey=A&&B&&A!=B?FMath::Clamp(FMath::CeilToInt(FVector::Dist2D(A->Point,B->Point)/385.)+4,7,76):0;
    if(!O.Journey||!O.FixedPost||O.Transit)return;
    O.Journey=WalkingTime(*A,*B,C.Home==O.Home?O.HomeCm:A->EntranceCm,C.Work==O.Work?O.WorkCm:B->EntranceCm,O.Journey);
    const int Ready=C.Preparing();
    for(int J=(Day+O.Begin-O.Journey-Ready)/30;J<=(Day+O.Begin)/30;++J)Trips[J%Trips.Num()].Add(I);
    const int T=Day+O.Begin+O.Duration;
    for(int J=T/30;J<=(T+O.Journey)/30;++J)Trips[J%Trips.Num()].Add(I);
}
// An overtime trip can outlast the meeting it replaced. Include its
// actual end in the daily index even if another guest has since joined.
void FCommunity::CacheLateTrip(int I)
{
    const auto& C=People[I];
    if(C.ExtraFrom<0||C.ExtraTo<=C.ExtraFrom||Meetings.Num()!=Day/30)return;
    const int End=C.ExtraTo+(C.Origin.FixedPost&&!C.Origin.Transit?C.Origin.Journey:0);
    if(End<=Minute)return;
    for(int J=FMath::Max(Minute,C.ExtraFrom)/30;J<=(End-1)/30;++J)
        Meetings[J%Meetings.Num()].Add(I);
}

void FCommunity::CacheMeeting(int I,int Begin)
{
    if(I<0)return;
    for(int J=(Begin%Day-105)/30;J<=(Begin%Day+148)/30;++J)
        if(Meetings.IsValidIndex(J))Meetings[J].Add(I);
}
void FCommunity::FindTravellers(TArray<int>& Out)const
{
    Out.Reset();
    int Block=(Minute%Day)/30;
    if(!Trips.IsValidIndex(Block)||!Meetings.IsValidIndex(Block))return;
    TBitArray<> Seen(false,People.Num());
    for(const auto* Slice:{&Trips[Block],&Meetings[Block]})
        for(int I:*Slice)if(!Seen[I]){Out.Add(I);Seen[I]=true;}
    for(const auto& Pair:Retreats)if(!Seen[Pair.Key]&&Pair.Value.End>Minute)Out.Add(Pair.Key);
}

#include "PersonalTime.inl"
#include "DailyLife.inl"

int FCommunity::EventTime(int Code)const
{
    if(Code>=0)return EventAt(Plans[Code/4],Code);
    if(Code<=FirstBill)return Bills[FirstBill-Code].When;
    const auto& C=People[(~Code)/2];
    return ((~Code)&1)?C.Games.Arrive:C.Lunch.Arrive;
}

void FCommunity::Schedule()
{
    TodayOut.Reset();Tables.Reset();Bills.Reset();
    Meetings.SetNum(Day/30);
    for(auto& Slice:Meetings)Slice.Reset();
    Step=0;Upcoming.Reset();Demand.Reset();Reservations.Reset();
    for(const auto& P:Plans)
    {
        CacheMeeting(P.Host,P.Begin);
        CacheMeeting(P.Guest,P.Begin);
        int& Used=Reservations.FindOrAdd(Group(P.Place,P.Begin));
        Used=FMath::Max(Used,P.Bay+1);
    }
    for(int I:Active)
    {
        const auto& C=People[I];
        if(C.ExtraFrom>=0)CacheLateTrip(I);
        if(C.OnShift)++Demand.FindOrAdd(C.Work);
        auto IndexBreak=[&](const FBreak& B,bool Game)
        {
            if(!B.Place||B.Cancelled)return;
            BookSeat(B,Game);
            for(int K=B.Out/30;K<=(B.End-1)/30;++K)Meetings[K%Meetings.Num()].Add(I);
            if(!B.Paid&&B.Arrive>Minute)TodayOut.Add(~(I*2+int(Game)));
        };
        IndexBreak(C.Lunch,false);
        IndexBreak(C.Games,true);
        PlanBills(I);
        PlanFreeTime(I);
    }
    // Stable counting sort. Equal-minute choices use the same tie break on
    // every platform and on every frame rate, including after a reload.
    int Cursor[Day]={};
    const int End=(Minute/Day+1)*Day;
    for(const auto& P:Plans)for(int Phase=0;Phase<4;++Phase)
    {
        int T=EventAt(P,Phase);
        if(T>Minute&&T<End)++Cursor[T%Day];
    }
    for(int Code:TodayOut)++Cursor[EventTime(Code)%Day];
    int Total=0;
    for(int& K:Cursor){int Count=K;K=Total;Total+=Count;}
    Upcoming.SetNumUninitialized(Total);
    for(int IndexPlan=0;IndexPlan<Plans.Num();++IndexPlan)
    for(int Phase=0;Phase<4;++Phase)
    {
        int T=EventAt(Plans[IndexPlan],Phase);
        if(T>Minute&&T<End)Upcoming[Cursor[T%Day]++]=IndexPlan*4+Phase;
    }
    for(int Code:TodayOut)Upcoming[Cursor[EventTime(Code)%Day]++]=Code;
}

void FCommunity::Advance(double Clock)
{
    Payments.Reset();
    if(!Bound||!FMath::IsFinite(Clock))return;
    const int End=FMath::FloorToInt(FMath::Clamp(Clock/60.,0.,double(MAX_int32-Day*32)));
    if(End<=Minute)return;
    // When migrating an old island, establish today's plans once. Do not bill
    // a lifetime's worth of rent for days before the simulation was installed.
    if(Minute<0){Minute=(End/Day)*Day;NewDay(false);}
    for(;;)
    {
        if(Minute%Day<BreakUntil)
        {
            if(Minute==End)break;
            ++Minute;
            if(Minute%Day<=PlanUntil)PlanDay();
            else PlanBreaks();
            if(Minute%Day==BreakUntil)Schedule();
            continue;
        }
        int Midnight=(Minute/Day+1)*Day;
        int When=Step<Upcoming.Num()?EventTime(Upcoming[Step]):Midnight;
        if(When>End)break;
        Minute=When;
        if(When==Midnight){NewDay();continue;}
        const int Code=Upcoming[Step++];
        if(Code<=FirstBill)SettleBill(FirstBill-Code);
        else if(Code<0)SettleBreak(~Code);
        else StepPlan(Plans[Code/4]);
    }
    Minute=End;
    if(!Retreats.IsEmpty())for(auto It=Retreats.CreateIterator();It;++It)
        if(It.Value().End<=End||!Alive(It.Key()))It.RemoveCurrent();
}

void FCommunity::StepPlan(FPlan& P)
{
    if(P.Result!=EOutcome::Pending)return;
    if(!Alive(P.Host)||People[P.Host].Hurt>=55)
    {
        if(P.Reply==EReply::Yes)FailHelp(P);
        P.HostComes=false;P.GuestComes=false;P.Result=EOutcome::Failed;
        return;
    }
    if(Minute==P.IssueAt())Prepare(P);
    else if(Minute==P.DecisionAt())Decide(P);
    else if(Minute==P.Begin+35)Resolve(P);
    else Settle(P);
}

int FCommunity::ShiftDemand(int I,int When)const
{
    const auto& C=People[I];
    if(!C.OnShift||C.Origin.Trade==ETrade::Household||C.Origin.Trade==ETrade::Student||
       C.Origin.Trade==ETrade::Care||C.Hurt>=55)return 0;
    const int Since=(When-C.Origin.Begin-C.Origin.Duration+Day*2)%Day;
    if(Since>215||Since<20)return 0;
    // Closing rushes, stocktaking and reduced staffing are shared by a venue.
    const int Weekday=When/Day%7;
    const int OnDuty=Demand.FindRef(C.Work);
    const bool Peak=(When%Day>=1020&&When%Day<=1200&&
        (C.Origin.Trade==ETrade::Kitchen||C.Origin.Trade==ETrade::Merchant||C.Origin.Trade==ETrade::Driver));
    const bool Delivery=(C.Work+Weekday)%3==0;
    if(!Peak&&!Delivery&&(OnDuty>2||(Weekday+C.Work)%2!=0))return 0;
    return 14+(Peak?7:0)+(Delivery?6:0)+(OnDuty<3?4:0);
}

void FCommunity::Prepare(FPlan& P)
{
    P.Prepared=true;
    auto& H=People[P.Host];
    if(H.Hurt>=55){P.HostComes=false;P.Choice=EReason::Health;return;}
    if(!Alive(P.Guest)||People[P.Guest].Hurt>=55)P.GuestComes=false;
    if(P.What==EActivity::Supper)return;
    if(P.GuestComes)
    {
        auto& G=People[P.Guest];
        int Pay=ShiftDemand(P.Guest,P.Begin);
        if(Pay>0)
        {
            P.Overtime=Pressure(P.Guest,Pay);
            P.Loyalty=PromiseValue(P.Guest,P.Host,P.What);
            P.WantsShift=P.Overtime>P.Loyalty;
            P.ShortShift=P.WantsShift&&P.Overtime-P.Loyalty<=14&&G.Patient>36;
            // The extra pay is only needed by the earner. A colleague covering
            // closing duties can help when the time conflict is the real obstacle.
            if(!P.WantsShift&&G.Loyal>=52&&G.AtWork(P.IssueAt())&&P.Loyalty-P.Overtime<=35)
            {
                P.Need=ENeed::ShiftCover;P.Requester=P.Guest;
            }
        }
        if(P.WantsShift&&!P.ShortShift)
        {
            P.Announced=G.Loyal+G.Patient>=96||P.What==EActivity::Move||P.What==EActivity::Repair;
            if(P.Announced)
            {
                Remember(P.Host,P.Guest,EMemory::Told,P.What,P.Place,EReason::WorkLoad);
                if(P.What==EActivity::Move||P.What==EActivity::Repair)
                {
                    P.Alternative=Alternative(P.Host,P.Guest,false,P.What,P.Begin);
                    if(P.Alternative<0){P.Need=ENeed::ExtraHands;P.Requester=P.Host;}
                }
            }
        }
        if(!P.WantsShift&&P.Need==ENeed::None&&P.What==EActivity::Outing)
        {
            const double Distance=FVector::Dist2D(Site(P.GuestFrom)->Point,Spot(P));
            const bool Gear=G.Interest==EInterest::Trail||H.Interest==EInterest::Trail;
            if(!H.Origin.OwnCar&&!G.Origin.OwnCar&&(Distance>22500||Gear))
            {
                const int Owner=Alternative(P.Guest,P.Host,true,P.What,P.Begin);
                if(Owner>=0)
                {
                    auto& D=People[Owner];
                    G.Tie(Owner)->LastAsked=Minute/Day;
                    const bool Lends=D.Plan<0&&!D.AtWork(P.Begin)&&PromiseValue(Owner,P.Guest,P.What)>47;
                    if(Lends)
                    {
                        P.Driver=Owner;
                        D.Plan=G.Plan;
                        Remember(Owner,P.Guest,EMemory::Ride,P.What,P.Place,EReason::Loyalty);
                        Remember(P.Guest,Owner,EMemory::Ride,P.What,P.Place,EReason::NoCar);
                        Adjust(P.Guest,Owner,4,5);
                        ++G.Tie(Owner)->Owed;
                        --D.Tie(P.Guest)->Owed;
                    }
                    else
                    {
                        Remember(Owner,P.Guest,EMemory::Declined,P.What,P.Place,EReason::AnotherPlan);
                        Remember(P.Guest,Owner,EMemory::Rebuffed,P.What,P.Place,EReason::NoCar);
                    }
                }
                if(P.Driver<0)
                {
                    if(G.Cash>=Fare+G.Living){G.Cash-=Fare;P.PaidRide=true;}
                    else
                    {
                        P.Need=ENeed::FareMoney;P.Requester=P.Guest;
                        Remember(P.Guest,P.Host,EMemory::CouldNotPay,P.What,P.Place,EReason::NoCar);
                    }
                }
            }
        }
    }
    else if(P.What==EActivity::Move||P.What==EActivity::Repair)
    {
        P.Need=ENeed::ExtraHands;P.Requester=P.Host;
    }
    // Only one confidant, explicitly called by the person asking for help,
    // can introduce the player. No reputation broadcast to the whole map.
    if(P.Requester>=0)
    {
        int Best=55;
        const auto& R=People[P.Requester];
        for(const auto& T:R.Ties)
        {
            if(!Alive(T.Other)||T.Grudge||T.Faith<=Best||People[T.Other].LeadUntil>Minute)continue;
            P.HeardAt=T.Other;Best=T.Faith;
        }
        if(P.HeardAt>=0)
        {
            auto& Friend=People[P.HeardAt];
            Friend.Lead=P.Requester;Friend.LeadUntil=P.Due();
            Remember(P.HeardAt,P.Requester,EMemory::Told,P.What,HelpPlace(P),EReason::Requested);
        }
    }
}

void FCommunity::StartExtra(int I,int From,int Duration)
{
    if(!Alive(I))return;
    auto& C=People[I];
    // Closing an order can overlap the end of the regular shift. Pay
    // only for the extra minutes and keep the promised closing time,
    // including when the shift began on the previous calendar day.
    const int Normal=C.Origin.Begin+C.Origin.Duration;
    const int Until=From+Duration;
    const int End=Normal+Day*FMath::FloorToInt((Until-Normal)/double(Day));
    C.ExtraFrom=FMath::Max(End,From);C.ExtraTo=Until;
    CacheLateTrip(I);
    C.LastExtra=Minute/Day;
    C.Motive=Duration<100?EReason::LateShift:EReason::ShortCash;
    C.Aim=EActivity::ExtraShift;
    Remember(I,-1,EMemory::TookShift,C.Aim,C.Work,C.Motive);
}

void FCommunity::Defer(FPlan& P,int Other,EReason Reason)
{
    auto& H=People[P.Host];
    P.Result=H.Attempts<2?EOutcome::Postponed:EOutcome::Failed;
    P.Choice=Reason;P.HostComes=false;P.GuestComes=false;
    if(H.Attempts<2)
    {
        ++H.Attempts;H.RetryDay=Minute/Day+1+(H.Tired>73?1:0);
        H.RetryWhat=P.What;H.RetryFriend=Other;
    }
    else H.Attempts=0;
    H.Aim=H.OnShift?EActivity::Duty:EActivity::Home;
    H.Motive=Reason;
    Remember(P.Host,Other,EMemory::Postponed,P.What,P.Place,Reason);
    if(Alive(Other))
    {
        auto& G=People[Other];
        if(G.Plan==H.Plan&&!SameDay(G.ExtraFrom,Minute))
        {
            G.Aim=G.OnShift?EActivity::Duty:EActivity::Home;
            G.Motive=Reason;
        }
        Remember(Other,P.Host,EMemory::Postponed,P.What,P.Place,Reason);
    }
    if(P.ToldPlayer)Notify(P.Host,EMemory::Postponed,P);
    if(P.Reply==EReply::Yes)
    {
        // A host calling it off cannot count as the player's broken promise.
        P.Reply=EReply::No;Taken=-1;
    }
}

void FCommunity::Decide(FPlan& P)
{
    P.Resolved=true;
    auto& H=People[P.Host];
    if(!P.HostComes||H.Hurt>=55)
    {
        Defer(P,P.Guest,EReason::Health);return;
    }
    if(P.Reply==EReply::Yes&&P.Need!=ENeed::ExtraHands)FailHelp(P);
    if(P.What==EActivity::Supper)return;
    if(P.GuestComes&&(!Alive(P.Guest)||People[P.Guest].Hurt>=55))
    {
        P.GuestComes=false;
        if(P.What!=EActivity::Repair&&P.What!=EActivity::Move)
        {Defer(P,P.Guest,EReason::Health);return;}
    }
    if(P.GuestComes&&P.Need==ENeed::FareMoney&&P.Reply!=EReply::Done)
    {
        // Try walking to the host's neighbourhood instead. This affects both
        // people's actual destination and is communicated to both of them.
        const int Near=H.Home;
        const auto* V=Site(Near);
        if(V&&H.Patient>=55&&FVector::Dist2D(V->Point,Site(P.GuestFrom)->Point)<21000&&
           Reservations.FindRef(Group(Near,P.Begin))<V->Bays.Num())
        {
            const int Old=P.Place;
            P.Place=Near;P.Bay=Reservations.FindOrAdd(Group(Near,P.Begin))++;
            int& Former=Reservations.FindOrAdd(Group(Old,P.Begin));Former=0;
            for(const auto& Other:Plans)if(Other.Place==Old&&Group(Old,Other.Begin)==Group(Old,P.Begin))
                Former=FMath::Max(Former,Other.Bay+1);
            P.Choice=EReason::Fallback;P.What=EActivity::Visit;
            H.Aim=P.What;People[P.Guest].Aim=P.What;
            Remember(P.Host,P.Guest,EMemory::ChangedPlace,P.What,Near,EReason::NoCar);
            Remember(P.Guest,P.Host,EMemory::ChangedPlace,P.What,Near,EReason::NoCar);
        }
        else {Defer(P,P.Guest,EReason::NoCar);return;}
    }
    const bool Close=P.Need==ENeed::ShiftCover&&P.Reply!=EReply::Done;
    if((P.WantsShift||Close)&&P.GuestComes)
    {
        const int Original=P.Guest;
        auto& G=People[Original];
        const bool Late=P.ShortShift||Close;
        P.Choice=Late?EReason::LateShift:EReason::ShortCash;
        StartExtra(Original,P.Begin-80,Late?85:145);
        if(!Late)G.ReturnAt(G.ExtraTo+G.Origin.Journey+4);
        if(Late)
        {
            P.Delay=25;P.GuestFrom=G.Work;
            P.Announced=G.Loyal>44||Close;
            if(P.Announced)Remember(P.Host,Original,EMemory::Told,P.What,P.Place,EReason::LateShift);
        }
        else
        {
            P.GuestComes=false;
            if(P.Announced)
            {
                const int StandIn=P.Alternative;
                // The day planner also records a replacement who already
                // accepted. Do not call the same guest again for their own shift.
                if(StandIn!=Original&&Alive(StandIn)&&Invite(P.Host,StandIn,P.What,P.Begin,P.Place,true))
                {
                    auto& S=People[StandIn];
                    S.Plan=H.Plan;P.Guest=StandIn;P.GuestComes=true;
                    CacheMeeting(StandIn,P.Begin);
                    P.GuestFrom=S.AtWork(P.Begin-90)?S.Work:S.Home;
                    P.Choice=EReason::Fallback;
                    H.Tie(Original)->CoolUntil=Minute/Day+2;
                    Adjust(P.Host,Original,0,-4);
                    if(auto* T=G.Tie(P.Host))T->Broken=FMath::Min(99,1+T->Broken);
                    Remember(Original,P.Host,EMemory::Missed,P.What,P.Place,EReason::ShortCash);
                }
                else if(P.What==EActivity::Move||P.What==EActivity::Repair)
                {
                    P.Need=ENeed::ExtraHands;P.Requester=P.Host;
                }
                else
                {
                    Adjust(P.Host,Original,0,-3);
                    if(auto* T=G.Tie(P.Host))T->Broken=FMath::Min(99,1+T->Broken);
                    Defer(P,Original,EReason::WorkLoad);return;
                }
            }
        }
    }
    if(!P.GuestComes&&(P.What==EActivity::Move||P.What==EActivity::Repair)&&P.Announced)
    {
        P.Need=ENeed::ExtraHands;P.Requester=P.Host;
    }
    if(P.GuestComes&&!P.WantsShift&&!Close&&P.Overtime>0)
    {
        P.Choice=P.Reply==EReply::Done?EReason::FollowUp:EReason::KeepWord;
        People[P.Guest].Motive=P.Choice;
    }
}

void FCommunity::Resolve(FPlan& P)
{
    if(P.Reply==EReply::Yes)FailHelp(P);
    if(!P.HostComes||!Alive(P.Host))return;
    if(!Alive(P.Guest))P.GuestComes=false;
    if(P.What==EActivity::Supper)return;
    auto& H=People[P.Host];
    if(!P.GuestComes&&P.Guest>=0&&Alive(P.Guest))
    {
        auto& G=People[P.Guest];
        FBond* A=H.Tie(P.Guest);
        FBond* B=G.Tie(P.Host);
        if(A&&B)
        {
            const bool Angry=!P.Announced&&(H.Patient<65||A->Faith<42);
            A->Grudge=Angry;
            A->CoolUntil=Minute/Day+(Angry?4:2);
            B->Broken=FMath::Min(99,B->Broken+1);
            Adjust(P.Host,P.Guest,Angry?-15:-3,P.Announced?-5:-23);
            Adjust(P.Guest,P.Host,G.Loyal>55?1:-2,0);
            Remember(P.Host,P.Guest,EMemory::LeftWaiting,P.What,P.Place,
                     P.Announced?EReason::WorkLoad:EReason::PriorSnub);
            Remember(P.Guest,P.Host,EMemory::Missed,P.What,P.Place,G.Motive);
            if(Angry)
            {
                // An exchange of angry calls, not shared knowledge of the cause.
                Remember(P.Host,P.Guest,EMemory::Dispute,P.What,P.Place,EReason::PriorSnub);
                Remember(P.Guest,P.Host,EMemory::Dispute,P.What,P.Place,EReason::PriorSnub);
            }
        }
    }
    if(P.GuestComes||P.Joined)return;
    if(P.What==EActivity::Move||P.What==EActivity::Repair)
    {
        const int Price=P.What==EActivity::Move?42:31;
        if(H.Cash>=Price+H.Living&&(H.Drive>=55||H.Attempts))
        {
            H.Cash-=Price;P.Choice=EReason::Fallback;P.Joined=true;
            Remember(P.Host,-1,EMemory::Hired,P.What,P.Place,EReason::Fallback);
        }
        else
        {
            Remember(P.Host,-1,EMemory::CouldNotPay,P.What,P.Place,EReason::ShortCash);
        }
    }
}

void FCommunity::Settle(FPlan& P)
{
    if(P.Result!=EOutcome::Pending)return;
    auto& H=People[P.Host];
    if(!P.HostComes||!Alive(P.Host)){P.Result=EOutcome::Failed;return;}
    bool Both=P.GuestComes&&Alive(P.Guest);
    auto ReturnHome=[&](FCitizen& C)
    {
        if(const auto* House=Site(C.Home))
            C.ReturnAt(Minute+FMath::Clamp(FMath::CeilToInt(FVector::Dist2D(House->Point,Spot(P))/386.)+9,12,82));
    };
    ReturnHome(H);
    if(Both)ReturnHome(People[P.Guest]);
    const int Today=Minute/Day;
    if(!Both&&!P.Joined&&P.What!=EActivity::Supper)
    {
        if(P.What==EActivity::Move||P.What==EActivity::Repair)
        {
            Defer(P,-1,EReason::ShortCash);
            return;
        }
        P.Result=EOutcome::Alone;
        H.Tired=FMath::Min(100,H.Tired+7);
        return;
    }
    const bool Peace=P.What==EActivity::MakePeace;
    P.Result=Both?(Peace?EOutcome::Reconciled:P.Delay?EOutcome::Late:EOutcome::Kept):
        P.Joined?EOutcome::Kept:EOutcome::Alone;
    H.Attempts=0;H.LastSuccess=Today;
    H.Tired=FMath::Clamp(H.Tired+(P.What==EActivity::Move?9:-9),0,100);
    if(P.What==EActivity::Viewing)H.NextHome=P.Place;
    if(P.What==EActivity::Move&&H.Wish==EWish::Lease)SettleMove(P.Host,P.Place);
    if(P.What==Project(H.Wish))++H.Practice;
    if(Both)
    {
        auto& G=People[P.Guest];
        FBond* A=H.Tie(P.Guest);
        FBond* B=G.Tie(P.Host);
        G.LastSuccess=Today;
        // Mutual invitations may have been deferred independently. Only
        // one side managed to host, but both heard the same apology.
        if(Peace&&G.RetryWhat==EActivity::MakePeace&&G.RetryFriend==P.Host)
        {
            G.RetryDay=-1;G.RetryFriend=-1;
        }
        // Accepting an unrelated meeting does not reset the number of
        // attempts on a pending promise.
        if(G.RetryDay<0)G.Attempts=0;
        G.Tired=FMath::Clamp(G.Tired+(P.What==EActivity::Move?12:-6),0,100);
        if(P.What==Project(G.Wish)&&P.What!=EActivity::Move)++G.Practice;
        if(A&&B)
        {
            for(auto* T:{A,B})
            {
                T->LastMet=Today;
                T->Met=FMath::Min(30000,T->Met+1);
                if(Peace)
                {
                    T->Grudge=false;T->CoolUntil=-1;
                    T->Repairs=FMath::Min(30000,T->Repairs+1);
                }
                T->Broken=FMath::Max(0,T->Broken-1);
            }
            const bool Help=P.What==EActivity::Repair||P.What==EActivity::Move||P.What==EActivity::Lesson;
            if(P.What==EActivity::Visit&&P.Place==G.Home&&A->Owed>0&&
               (P.Why==EReason::Owes||P.Why==EReason::KeepWord))
            {
                // Repay a visit only once the two really met. A promise or
                // a wait at an empty front door does not settle a favour.
                --A->Owed;
                B->Owed=FMath::Min(3,B->Owed+1);
            }
            else if(Help||B->Owed>0)
            {
                A->Owed=FMath::Min(3,A->Owed+1);
                B->Owed=FMath::Max(-3,B->Owed-1);
            }
            Adjust(P.Host,P.Guest,Peace?15:Help?8:4,
                   Peace?21:P.Delay?(P.Announced?0:-8):7);
            Adjust(P.Guest,P.Host,Peace?8:4,Peace?9:4);
        }
        const EMemory Event=Peace?EMemory::Forgiven:P.Delay?EMemory::Late:EMemory::Kept;
        Remember(P.Host,P.Guest,Event,P.What,P.Place,P.Why);
        Remember(P.Guest,P.Host,Event,P.What,P.Place,P.Choice);
    }
    if(P.What==EActivity::Supper)
    {
        // Honouring a promise can push the host's own goal back. Use
        // pocket money first, then savings, then the household account.
        const int Cost=6*(1+int(Both)+int(P.PlayerArrived));
        const int Shortfall=FMath::Max(0,Cost-H.Cash);
        const int FromSavings=FMath::Min(Shortfall,H.Deposit);
        H.Deposit-=FromSavings;
        H.Arrears=FMath::Min(500,H.Arrears+Shortfall-FromSavings);
        H.Cash=FMath::Max(0,H.Cash-Cost);
        if(P.PlayerArrived)
        {
            Remember(P.Host,Player,EMemory::Shared,P.What,P.Place,
                     FromSavings?EReason::Savings:Shortfall?EReason::ShortCash:EReason::FollowUp);
            if(Both)Remember(P.Guest,Player,EMemory::Shared,P.What,P.Place,EReason::FollowUp);
            H.Confidence=FMath::Min(100,H.Confidence+10);
            Notify(P.Host,EMemory::Shared,P);
        }
        H.NextSupper=-1;
        if(PlayerMeet==H.Plan)PlayerMeet=-1;
    }
}


bool FCommunity::CanAsk(int I)const
{
    if(!Alive(I)||Taken>=0)return false;
    const auto& C=People[I];
    const auto* P=Booking(I);
    if(!P||!P->Open(Minute)||P->Requester!=I||C.AvoidPlayerUntil>Minute||C.Confidence<0||C.NextSupper>=Minute/Day)return false;
    if(!P->EnoughTime(Minute))return false;
    // Only offer closing help if the requester can still be found at work
    // for the required number of ticks. A regular shift can end before Due().
    if(P->Need==ENeed::ShiftCover)
    {
        if(!CanServe(C.Origin.Key))return false;
        for(int N=1;N<=CoverMinutes;++N)if(!C.AtWork(Minute+N))return false;
    }
    if(P->ToldPlayer||C.Confidence>=10||C.Talks>=2)return true;
    // A stranded mover will ask a passerby on the spot. Borrowing money is
    // more personal and requires an introduction, prior help or conversation.
    if(P->Need==ENeed::ExtraHands&&Minute>=P->Begin-5)return true;
    return P->Need==ENeed::ShiftCover&&C.Sociable>=51&&C.AtWork(Minute);
}

void FCommunity::Know(int I)
{
    if(!Alive(I))return;
    auto& C=People[I];
    if(C.AvoidPlayerUntil>Minute)return;
    if(C.LastTalk<0||Minute-C.LastTalk>=60)
    {
        C.LastTalk=Minute;C.Talks=FMath::Min(100,C.Talks+1);
        C.Confidence=FMath::Min(100,C.Confidence+3);
    }
    if(C.LeadUntil>Minute&&Alive(C.Lead))
    {
        auto* FriendPlan=Booking(C.Lead);
        if(FriendPlan&&FriendPlan->HeardAt==I&&FriendPlan->Open(Minute)&&!FriendPlan->ToldPlayer)
        {
            FriendPlan->ToldPlayer=true;
            Notify(C.Lead,EMemory::Told,*FriendPlan);
        }
    }
    if(CanAsk(I))
    {
        auto& P=*Booking(I);
        if(P.Reply==EReply::Unasked)Notify(I,EMemory::Invite,P);
        P.Reply=EReply::Offered;
        P.ToldPlayer=true;
    }
}

bool FCommunity::Answer(int I,bool Yes,int& Cash)
{
    auto* P=Booking(I);
    if(!P||P->Reply!=EReply::Offered||!CanAsk(I))return false;
    if(!Yes)
    {
        P->Reply=EReply::No;
        Remember(I,Player,EMemory::TurnedDown,P->What,P->Place,EReason::Requested);
        Notify(I,EMemory::TurnedDown,*P);
        return true;
    }
    if(P->Need==ENeed::FareMoney)
    {
        if(Cash<Fare)return false;
        Cash-=Fare;P->PaidRide=true;
        CompleteHelp(*P);
        return true;
    }
    if(!P->EnoughTime(Minute))return false;
    P->Reply=EReply::Yes;Taken=People[I].Plan;
    Remember(I,Player,EMemory::Accepted,P->What,P->Place,EReason::Requested);
    Notify(I,EMemory::Accepted,*P);
    return true;
}

bool FCommunity::WorkWithPlayer(bool Near,int Elapsed)
{
    if(!Plans.IsValidIndex(Taken))return false;
    auto& P=Plans[Taken];
    if(!Near||!NeedsHands(P)||Elapsed<=0||Minute>=P.Due()||P.LastHelp>=Minute)return false;
    // Called only for normal, unpaused game ticks with the player and the
    // requester together. A clock jump never pays for time spent elsewhere.
    const int Count=FMath::Min(Elapsed,Minute-P.StartHelp()+1);
    if(Count<=0)return false;
    P.LastHelp=Minute;
    P.Effort+=FMath::Min(1,Count);
    if(P.Effort<CoverMinutes)return false;
    CompleteHelp(P);
    return true;
}

int FCommunity::HelpPlace(const FPlan& P)const
{
    return P.Need==ENeed::ShiftCover&&Alive(P.Requester)?People[P.Requester].Work:P.Place;
}
FVector FCommunity::HelpPoint(const FPlan& P)const
{
    if(P.Need==ENeed::ShiftCover)
    {
        const auto* V=Site(HelpPlace(P));
        if(V)return V->Point;
    }
    return Spot(P);
}
bool FCommunity::NeedsHands(const FPlan& P)const
{
    return Alive(P.Requester)&&P.Reply==EReply::Yes&&P.StartHelp()<=Minute&&Minute<P.Due();
}
void FCommunity::CompleteHelp(FPlan& P)
{
    if(!Alive(P.Requester))return;
    int I=P.Requester;
    auto& C=People[I];
    P.Reply=EReply::Done;Taken=-1;
    if(P.Need==ENeed::ExtraHands)P.Joined=true;
    C.Confidence=FMath::Min(100,C.Confidence+24);
    C.AvoidPlayerUntil=-1;
    int Guest=P.Partner(I);
    if(!Alive(Guest)||!C.Tie(Guest)||!P.GuestComes)
    {
        int Best=-1;
        Guest=-1;
        for(const auto& T:C.Ties)if(Alive(T.Other)&&!T.Grudge&&T.Faith>Best)
        {Guest=T.Other;Best=T.Faith;}
    }
    // Keep the invitation on an evening off. The thank-you must not
    // silently cancel a night shift, or double-book another promised meal.
    const int Soon=Minute/Day+2;
    auto FreeEvening=[](const FCitizen& Person,int Date)
    {
        const int Dinner=Date*Day+1170;
        return !Person.AtWork(Dinner-40)&&!Person.AtWork(Dinner)&&!Person.AtWork(Dinner+95);
    };
    int When=-1;
    for(int Date=Soon;Date<Soon+7;++Date)
    {
        if(!FreeEvening(C,Date))continue;
        if(When<0)When=Date;
        if(!Alive(Guest)||(People[Guest].NextSupper!=Date&&FreeEvening(People[Guest],Date)))
        {When=Date;break;}
    }
    C.NextSupper=When>=0?When:Soon;
    C.SupperGuest=Guest;
    C.SupperSite=ChooseSite(I,Guest,EActivity::Supper,C.NextSupper*Day+1170);
    if(!C.SupperSite)C.SupperSite=C.Home;
    Remember(I,Player,P.Need==ENeed::ShiftCover?EMemory::Covered:EMemory::Helped,
             P.What,HelpPlace(P),EReason::FollowUp);
    Notify(I,EMemory::Helped,P);
}
void FCommunity::FailHelp(FPlan& P)
{
    P.Reply=EReply::Missed;Taken=-1;
    if(!Alive(P.Requester))return;
    auto& C=People[P.Requester];
    C.Confidence=FMath::Max(-70,C.Confidence-24);
    C.AvoidPlayerUntil=Minute+3*Day;
    C.NextSupper=-1;
    Remember(P.Requester,Player,EMemory::PlayerMissed,P.What,P.Place,EReason::PriorSnub);
    Notify(P.Requester,EMemory::PlayerMissed,P);
}
void FCommunity::StopHelping()
{
    if(Plans.IsValidIndex(Taken))FailHelp(Plans[Taken]);
}
bool FCommunity::Attend(int Host)
{
    auto* P=Booking(Host);
    if(!P||P->Host!=Host||P->What!=EActivity::Supper||P->PlayerArrived||
       !P->HostComes||Minute<P->Begin||Minute>=P->Finish()||!Alive(Host))return false;
    P->PlayerArrived=true;PlayerMeet=People[Host].Plan;
    Remember(Host,Player,EMemory::Thanks,P->What,P->Place,EReason::FollowUp);
    return true;
}

void FCommunity::LeaveDanger(int KeyValue,const FVector& SafePoint,double ClearAt)
{
    if(!Bound||Minute<0||SafePoint.ContainsNaN()||SafePoint.GetAbsMax()>=500000.||
       !FMath::IsFinite(ClearAt)||ClearAt<Minute*60.-5.)return;
    const int I=Index(KeyValue);
    if(!Alive(I))return;
    auto& C=People[I];
    const int At=FMath::Clamp(FMath::CeilToInt(ClearAt/60.),Minute,Minute+20);
    // A minor scare on the lunch trip still leaves a shift to finish.
    // An injured person heads for home. Never dispatch a second commuter.
    const bool BackToWork=C.Hurt<55&&C.AtWork(At)&&C.AtWork(At+25);
    const int EndPoint=BackToWork?C.Work:C.Home;
    const auto* Door=Site(EndPoint);
    if(!Door)return;
    const double Meters=FVector::Dist2D(SafePoint,Door->Point);
    const int Inside=BackToWork?C.Origin.WorkCm:C.Home==C.Origin.Home?C.Origin.HomeCm:0;
    const int Rate=C.Hurt>=55?325:413;
    const int Lead=FMath::Clamp(FMath::CeilToInt((Meters*1.2+Inside)/Rate)+1,3,134);
    auto& Back=Retreats.FindOrAdd(I);
    Back.Begin=At;Back.End=At+Lead;Back.Destination=EndPoint;Back.Start=SafePoint;
    if(!BackToWork)C.ReturnAt(Back.End+2);
}

bool FCommunity::RetreatAt(int I,int At,FVisit& V)const
{
    if(Retreats.IsEmpty())return false;
    const auto* Back=Retreats.Find(I);
    if(!Back||At>=Back->End||At<Back->Begin-20||!Alive(I)||!Site(Back->Destination))return false;
    V=FVisit{};
    V.Person=I;
    V.From=Back->Destination;
    V.What=EActivity::Recover;
    V.State=EPlaceState::Returning;
    V.Seat=Back->Start;
    V.Depart=Back->Begin;V.Arrive=Back->End;
    return true;
}

void FCommunity::Disturb(int KeyValue)
{
    int I=Index(KeyValue);
    if(People.IsValidIndex(I))
    {
        auto& C=People[I];
        for(FBreak* B:{&C.Lunch,&C.Games})if(B->Active(Minute))
        {
            B->Cancelled=true;
            Remember(I,-1,EMemory::Alarm,B==&C.Games?EActivity::Internet:EActivity::Lunch,B->Place,EReason::Safety);
            C.Tired=FMath::Min(100,C.Tired+7);
        }
    }
    auto* P=Booking(I);
    if(!P||P->Result!=EOutcome::Pending||P->Finish()<=Minute||P->Begin-100>Minute||
       (I!=P->Host&&I!=P->Guest))return;
    Defer(*P,P->Guest,EReason::Safety);
}
void FCommunity::Trade(int KeyValue,int Amount)
{
    int I=Index(KeyValue);
    if(!Alive(I))return;
    auto& C=People[I];
    C.Cash=FMath::Clamp(C.Cash+Amount,0,1000000);
    if(Amount>0&&C.AvoidPlayerUntil<=Minute)C.Confidence=FMath::Min(100,C.Confidence+2);
}
void FCommunity::Damage(int KeyValue,int Total,bool PlayerHit)
{
    int I=Index(KeyValue);
    if(!People.IsValidIndex(I))return;
    auto& C=People[I];
    if(Total>C.Hurt&&C.Alive())
    {
        Remember(I,PlayerHit?Player:-1,EMemory::Injury,C.Aim,C.AtWork(Minute)?C.Work:C.Home,EReason::Health);
        if(PlayerHit)
        {
            C.AvoidPlayerUntil=Minute+Day*6;C.Confidence=-45;C.NextSupper=-1;
        }
        Disturb(KeyValue);
    }
    if(Total>=100)Retreats.Remove(I);
    if((Total>=100)!=(C.Hurt>=100))MarkHousehold(C.Home);
    C.Hurt=FMath::Clamp(Total,0,100);
    if(Total>=55)
    {
        C.OnShift=false;C.Aim=EActivity::Recover;C.Motive=EReason::Health;
        if(Taken>=0&&C.Plan==Taken)Defer(Plans[Taken],Plans[Taken].Guest,EReason::Safety);
    }
}
void FCommunity::Witness(int KeyValue,int Victim)
{
    int I=Index(KeyValue),J=Index(Victim);
    if(!Alive(I)||I==J)return;
    auto& C=People[I];
    C.AvoidPlayerUntil=Minute+Day*2;
    C.Confidence=FMath::Max(-70,C.Confidence-20);
    C.NextSupper=-1;
    Remember(I,Player,EMemory::Witness,C.Aim,C.AtWork(Minute)?C.Work:C.Home,EReason::Safety);
    if(const FBond* T=C.Tie(J);T&&T->Faith>40)
    {
        C.RetryFriend=J;C.RetryWhat=EActivity::Visit;C.RetryDay=Minute/Day+1;
    }
}


bool FCommunity::Appointment(int I,double At,FVisit& Out)const
{
    Out=FVisit{};
    if(!Alive(I))return false;
    const auto& C=People[I];
    const int Now=FMath::FloorToInt(At/60.);
    const auto* P=Booking(I);
    if(!P||!P->Resolved||Now<P->DecisionAt())return false;
    Out.Person=I;Out.Plan=C.Plan;
    if(C.OnCall(Now))
    {
        auto* V=Site(C.Work);
        if(!V)return false;
        Out.State=EPlaceState::Working;
        Out.What=EActivity::ExtraShift;Out.Place=C.Work;Out.From=C.Work;
        Out.Arrive=C.ExtraFrom;Out.Depart=C.ExtraTo;
        Out.Seat=C.Origin.HasStation()?C.Origin.Station:
            V->Relief.Num()?V->Relief[C.Persistent%V->Relief.Num()]:
            V->Bays.Num()?V->Bays[I%V->Bays.Num()]:V->Point;
        Out.Facing=(V->Point-Out.Seat).GetSafeNormal2D();
        if(Out.Facing.IsNearlyZero())Out.Facing=FVector::ForwardVector;
        return true;
    }
    if(I!=P->Host&&I!=P->Guest)return false;
    const bool IsHost=I==P->Host;
    if(IsHost?!P->HostComes:!P->GuestComes)return false;
    const int Other=P->Partner(I);
    const bool Attends=Alive(Other)&&(IsHost?P->GuestComes:P->HostComes);
    const FVector Center=Spot(*P);
    Out.Partner=Attends?Other:-1;Out.Place=P->Place;Out.What=P->What;
    Out.From=IsHost?P->HostFrom:P->GuestFrom;
    Out.Arrive=P->Begin+(IsHost?0:P->Delay);Out.Depart=P->Finish();
    const FVenue* From=Site(Out.From);
    const FVenue* Home=Site(C.Home);
    if(!From||!Home)return false;
    const FVector Axis=FRotator(0,(P->Place*73+P->Bay*37)%180,0).Vector();
    Out.Seat=Center+Axis*(IsHost?-79.:79.);
    Out.Facing=IsHost?Axis:-Axis;
    if(Now<Out.Arrive)
    {
        const int Lead=FMath::Clamp(FMath::CeilToInt(FVector::Dist2D(From->Point,Out.Seat)/386.)+6,8,94);
        const int Start=FMath::Max(Out.Arrive-Lead,IsHost?0:C.ExtraTo);
        if(Now<Start||C.AtWork(Now))return false;
        Out.Depart=Start;
        Out.State=EPlaceState::Outward;
    }
    else if(Now>=Out.Depart)
    {
        const int Back=FMath::Clamp(FMath::CeilToInt(FVector::Dist2D(Home->Point,Out.Seat)/386.)+6,8,78);
        if(Now>=Out.Depart+Back)return false;
        Out.From=C.Home;
        Out.Arrive=Out.Depart+Back;
        Out.State=EPlaceState::Returning;
    }
    else Out.State=Attends&&Now>=P->Begin+P->Delay?EPlaceState::Together:EPlaceState::Waiting;
    // Say hello at the door, then go in. Anything the player has been asked
    // to attend stays outside where it can be found.
    const auto* Venue=Site(P->Place);
    const bool Inside=P->What==EActivity::Visit||P->What==EActivity::Trial||P->What==EActivity::Lesson||P->What==EActivity::Viewing;
    Out.Enclosed=Out.State==EPlaceState::Together&&Inside&&!P->ToldPlayer&&P->Need==ENeed::None&&
        Venue&&Venue->Type!=ESpot::Park&&Venue->Type!=ESpot::Street&&
        Now>=P->Begin+P->Delay+7&&Now<P->Finish()-1;
    return true;
}
void FCommunity::SettleMove(int I,int Destination)
{
    auto& C=People[I];
    auto* Flat=Site(Destination);
    if(!Flat||Flat->Type!=ESpot::Housing||Destination==C.Home||Destination==C.Work||C.Deposit<C.Target)return;
    // Only the old and new households need beds reassigned. Retire the
    // old commute before indexing the new one, even after repeated moves.
    const int Former=C.Home;
    Households.FindChecked(Former).RemoveSingle(I);
    auto& MovedTo=Households.FindOrAdd(Destination);
    MovedTo.Add(I);
    MovedTo.Sort([&](int A,int B){return People[A].Persistent<People[B].Persistent;});
    C.Home=Destination;C.MovedDay=Minute/Day;
    MarkHousehold(Former);MarkHousehold(Destination);
    RefreshJourney(I);
    if(C.Origin.FixedPost&&!C.Origin.Transit&&!C.Origin.HomePost&&!Flat->Roads.Contains(C.Work))
        NewCommutes.AddUnique(I);
    C.Living=FMath::Max(15,C.Living-3);
    // Keep old neighbours in the address book. A shared hallway can introduce
    // one new contact, with a separate first impression in each direction.
    if(C.Ties.Num()>=9)return;
    for(int J:MovedTo)
    {
        auto& Neighbour=People[J];
        if(J==I||!Neighbour.Alive()||Neighbour.Home!=Destination||C.Tie(J)||Neighbour.Ties.Num()>=9)continue;
        FBond& A=C.Ties.AddDefaulted_GetRef();
        FBond& B=Neighbour.Ties.AddDefaulted_GetRef();
        A.Other=J;B.Other=I;A.Kind=B.Kind=EKin::Neighbour;
        A.Story=B.Story=0;
        A.Affinity=25+C.Sociable/3;B.Affinity=25+Neighbour.Sociable/3;
        A.Faith=39;B.Faith=32;
        break;
    }
}

bool FCommunity::VisitAt(int I,double At,FVisit& Out)const
{
    if(!Retreats.IsEmpty()&&RetreatAt(I,FMath::FloorToInt(At/60.),Out))return true;
    if(const auto* BookingByPhone=CallWith(I,At))
    {
        const auto& Call=*BookingByPhone;
        Out=FVisit{};
        Out.Person=I;Out.What=EActivity::Visit;Out.Partner=Player;
        Out.From=Call.From;Out.Seat=Call.Feet;
        Out.Place=Call.AtHouse?People[I].Home:0;
        Out.Depart=Call.Depart;Out.Arrive=Call.Arrive;
        Out.State=At<Call.Arrive*60.?EPlaceState::Outward:EPlaceState::Waiting;
        Out.Indoor=Call.Inside&&Out.State==EPlaceState::Waiting;
        return true;
    }
    if(Appointment(I,At,Out))return true;
    if(!Alive(I))return false;
    const auto& C=People[I];
    const int Time=FMath::FloorToInt(At/60.);
    if(PersonalVisit(I,Time,Out)||FreeVisit(I,Time,Out))return true;
    if(!C.Origin.FixedPost||C.Origin.Transit||C.Home==C.Work||C.Hurt>=55)return false;
    const int Lead=C.Origin.Journey;
    if(!Lead)return false;
    const int Ready=C.Preparing();
    const int Start=FMath::FloorToInt((Time-C.Origin.Begin+Lead+Ready)/double(Day))*Day+C.Origin.Begin;
    int End=Start+C.Origin.Duration;
    // A worker closing up later than usual takes the same trip home,
    // unless a shorter shift leads directly to a meeting.
    if(C.ExtraFrom>=Start&&C.ExtraFrom<=End+145&&C.ExtraTo>End)End=C.ExtraTo;
    if(Time>=End+Lead||!C.AtWork(Start))return false;
    if(Time>=Start&&Time<End)return false;
    if(const auto* P=Booking(I);P&&P->Resolved&&(P->Host==I||P->Guest==I))
    {
        // Going straight from work to an appointment replaces the trip home.
        if(Time>=End&&P->Begin>=End&&P->Begin<=End+105&&
           (P->Host==I?P->HostComes:P->GuestComes))return false;
    }
    const auto* Job=Site(C.Work);
    if(!Job)return false;
    Out=FVisit{};Out.Person=I;Out.From=C.Home;Out.Place=C.Work;
    Out.What=EActivity::Duty;
    Out.Seat=Job->Bays.Num()?Job->Bays[I%Job->Bays.Num()]:Job->Point;
    if(Time<Start)
    {
        Out.State=EPlaceState::Outward;Out.Depart=Start-Lead-Ready;Out.Arrive=Start;
    }
    else
    {
        Out.State=EPlaceState::Returning;Out.Depart=End;Out.Arrive=End+Lead;
    }
    return true;
}

bool FCommunity::Away(int KeyValue,double At)const
{
    if(!Bound)return false;
    FVisit V;
    const int I=Index(KeyValue);
    if(!VisitAt(I,At,V))return false;
    return V.State!=EPlaceState::Working||!People[I].Origin.HasStation();
}
// Rest is reconstructed at an absolute time. Day and night shifts use the
// same calculation. A late return shortens tonight's sleep, while a day off
// gives tired people more time. Travel and commitments have higher priority.
bool FCommunity::RestAt(int I,double Seconds,FRestPeriod& Period)const
{
    if(!Alive(I)||!FMath::IsFinite(Seconds))return false;
    const auto& C=People[I];
    const int When=FMath::FloorToInt(Seconds/60.);
    const auto Window=C.SleepWindow(When);
    int Start=Window.X,Wake=Window.Y;
    // After a short night, try to turn in earlier on the following sleep
    // cycle. Work and appointments still take precedence. Base this on
    // the last actual arrival so the interval stays stable across midnight.
    if(C.HomeAfter>=0&&C.HomeAfter<Start&&C.SleepWindow(C.HomeAfter).X==Start-Day)
        Start-=FMath::Min(45,C.LostRest()/2);
    // A new island can start in a sleep period which began before minute
    // zero. The sentinel for "never came home late" is not an actual visit.
    if(C.HomeAfter>=0&&C.HomeAfter>Start&&C.HomeAfter<Wake+90)Start=C.HomeAfter;
    if(Start+12>=Wake||When<Start||When>=Wake+12)return false;
    if(C.Hurt<55&&C.AtWork(When))return false;
    FVisit Trip;
    if(VisitAt(I,Seconds,Trip))return false;
    // Accepting a morning invitation can bring an alarm forward even if
    // working nights. Leave enough time to stand up and reach the exit.
    if(const auto* P=Booking(I);P&&P->Resolved&&
       ((P->Host==I&&P->HostComes)||(P->Guest==I&&P->GuestComes)))
    {
        const auto* From=Site(C.Home);
        if(From&&P->Begin>=When)
        {
            int Travel=FMath::Clamp(FMath::CeilToInt(FVector::Dist2D(From->Point,Spot(*P))/386.)+7,8,95);
            Wake=FMath::Min(Wake,P->Begin-Travel-9);
        }
    }
    Period.Start=Start*60.;
    Period.Wake=Wake*60.;
    Period.Interrupted=C.Roused>=0.&&C.Roused>=Period.Start&&C.Roused<Period.Wake;
    if(Period.Interrupted)Period.Wake=C.Roused;
    return Seconds>=Period.Start&&Seconds<Period.Wake+12.*60.;
}

bool FCommunity::CanServe(int KeyValue)const
{
    int I=Index(KeyValue);
    if(!People.IsValidIndex(I))return true;
    const auto& C=People[I];
    if(!C.Alive()||C.Hurt>=55||!C.AtWork(Minute))return false;
    FVisit V;
    return !VisitAt(I,Minute*60.,V)||V.State==EPlaceState::Working;
}
}
