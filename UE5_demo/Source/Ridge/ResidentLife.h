#pragma once

#include "CoreMinimal.h"

// Time in this module is integral island minutes, including the date. Slots in
// People are lifelong handles. Pawn keys and streamed meshes may be reassigned.
namespace Neighbours
{
constexpr int Day = 1440;
constexpr int Fare = 14;
constexpr int CoverMinutes = 12;
constexpr int Player = -2;

enum class ETrade : uint8
{
    Household, Office, Kitchen, Clinic, Security, Merchant, Driver, Artist,
    Student, Courier, Mechanic, Farmer, Fishmonger, Baker, Care, Count
};
enum class EWish : uint8 { Stall, Licence, Tools, Lease, Family, Club, Count };
enum class EInterest : uint8 { Sketch, Film, Cooking, Trail, Music, Craft, Games, Count };
enum class EKin : uint8 { Family, Friend, Colleague, Neighbour, OldFriend, Count };
enum class EActivity : uint8
{
    Home, Duty, Recover, ExtraShift, Trial, Lesson, Repair, Move, Visit,
    Outing, MakePeace, Supper, Viewing, Lunch, Internet,
    Exercise, Stroll, Shopping, Study, Count
};
// Everyday life behind a front door. Never saved, see DailyLife.inl.
enum class EHomeLife : uint8 { Sleep, Wash, Eat, Drink, Chores, Read, Stretch, Relax, Count };
enum class EReason : uint8
{
    Routine, Savings, Project, KeepWord, Loyalty, Owes, Rest, ShortCash,
    WorkLoad, NoCar, PriorSnub, AnotherPlan, LateShift, Fallback, Health,
    Requested, SharedInterest, FollowUp, Safety, Count
};
enum class EMemory : uint8
{
    Invite, Accepted, Declined, Rebuffed, Kept, Missed, LeftWaiting, Late,
    Dispute, Forgiven, Postponed, Replacement, Hired, CouldNotPay, Ride,
    Covered, Helped, TurnedDown, PlayerMissed, Injury, Witness, Thanks,
    Shared, TookShift, Milestone, Told, ChangedPlace, MealOut, GameNight, Alarm, Count
};
enum class ENeed : uint8 { None, FareMoney, ShiftCover, ExtraHands, Count };
enum class EReply : uint8 { Unasked, Offered, Yes, No, Done, Missed, Count };
enum class EOutcome : uint8
{
    Pending, Kept, Late, Reconciled, Alone, Postponed, Failed, Avoided, Count
};
enum class ESpot : uint8 { Street, Housing, Food, Work, Culture, Shop, Clinic, Park, Count };
enum class EPlaceState : uint8 { Routine, Outward, Waiting, Together, Returning, Working };

struct FComputer
{
    FVector Feet=FVector::ZeroVector;
    float Heading=0;
    FVector Panel=FVector::ZeroVector;
    float View=0,Width=0,Height=0;
    int Way=INDEX_NONE;
};

struct FVenue
{
    int Id=0, Door=0, District=0;
    ESpot Type=ESpot::Street;
    FVector Point=FVector::ZeroVector;
    FString Name, DistrictName;
    // Unobstructed outdoor sites within walking distance of the entrance.
    TArray<FVector> Bays;
    TArray<FVector> Relief;
    // A furnished computer or a tested food counter can handle customers
    // independently of the public meeting points outside.
    TArray<FComputer> Computers;
    TArray<FComputer> Takeaway;
    // Short walking options from this door. Rebuilt with the map, never saved.
    static constexpr int NearbyWalk=42,LongestWalk=66;
    struct FStop {int Place,Minutes;};
    TArray<FStop> MealsOnFoot,GamesOnFoot;
    // Shared access times in centimetres. A trip never depends on an actor.
    TMap<int,int> Roads;
    // The shared door belongs to the address, even after a move or loading an older save.
    int EntranceWay=INDEX_NONE,EntranceCm=0;
    // Extent of measured beds and work positions in entrance coordinates.
    // Reconstructed with the address, including positions on higher floors.
    FVector2D InteriorSpan=FVector2D::ZeroVector;
    bool StreetGrid=false;
    int LunchCm=0,ArcadeCm=0,FoyerCm=0;
    bool LobbyBakery=false;
    bool Workshop=false;
    bool Serves()const {return !Takeaway.IsEmpty()||Type==ESpot::Food;}
    int Seats(bool Game)const {return Game?Computers.Num():!Takeaway.IsEmpty()?Takeaway.Num():FMath::Min(2,Bays.Num());}
};

// Built from the current population, never from visibility or spawn order.
struct FReceipt
{
    int Owner=-1,Place=0,When=0,Amount=0,Calendar=0;
    bool Meal=false,Clinic=false;
    bool Due(int Date)const {return (Calendar&(1<<((Date%7+7)%7)))!=0;}
};
struct FOrigin
{
    int Persistent=-1, Key=-1, Home=0, Work=0;
    int Begin=480, Duration=540, Weekend=5, Art=0;
    int Journey=0,Flat=-1;
    int HomeWay=-1,WorkWay=-1,FormerDoor=0;
    int FormerRemoteHome=0;
    int HomeCm=0,WorkCm=0,FlexStart=-1;
    bool OfficeEntrance=false; // Schedule by the public door when no individual desk path exists.
    ETrade Trade=ETrade::Household;
    bool OwnCar=false, FixedPost=false, HomePost=false, Transit=false;
    FString Name, Job, Skin;
    int InitialCash=-1;
    TArray<FReceipt> Services;
    // Transient room coordinates belong to this map, never a save index.
    FVector Station=FVector::ZeroVector;
    bool HasStation()const {return FixedPost&&!HomePost&&!Transit&&!Station.IsZero();}
};

struct FBond
{
    int Other=-1;
    EKin Kind=EKin::Friend;
    uint8 Story=0;
    int16 Affinity=0, Faith=0, Owed=0;
    int16 Met=0, Broken=0, Repairs=0;
    int LastMet=-10, CoolUntil=-1, LastAsked=-10;
    bool Grudge=false;
    friend FArchive& operator<<(FArchive&,FBond&);
};

struct FMemory
{
    int When=0, Other=-1, Place=0;
    EMemory Event=EMemory::Invite;
    EActivity Activity=EActivity::Home;
    EReason Why=EReason::Routine;
    friend FArchive& operator<<(FArchive&,FMemory&);
};

struct FBreak
{
    int Place=0,Seat=0,Out=0,Arrive=0,Leave=0,End=0;
    bool Paid=false,Cancelled=false;
    bool Active(int T)const {return Place&&!Cancelled&&T>=Out&&T<End;}
    friend FArchive& operator<<(FArchive&,FBreak&);
};

// Free time belongs to one date and is derived again after a reload.
struct FFreeTime
{
    EActivity What=EActivity::Home;
    int Place=0,Out=0,Arrive=0,Leave=0,End=0;
};

struct FCitizen
{
    int Persistent=-1;
    int Home=0, Work=0, NextHome=0, MovedDay=-1;
    uint8 Loyal=0, Drive=0, Sociable=0, Patient=0;
    EInterest Interest=EInterest::Sketch;
    EWish Wish=EWish::Stall;
    // Deposit and milestones are personal. Cash is the spendable balance.
    int Cash=0, Deposit=0, Target=0, Practice=0, Achieved=0;
    int Tired=0, Pay=0, Living=0, Arrears=0;
    int Week=0, WeeklyTarget=0, LastSuccess=-1, LastExtra=-5;
    int LastPlayer=-1, Confidence=0, Talks=0, LastTalk=-1, AvoidPlayerUntil=-1;
    int NextSupper=-1, SupperGuest=-1, SupperSite=0;
    int RetryDay=-1, RetryFriend=-1, Attempts=0;
    EActivity RetryWhat=EActivity::Home;
    int Plan=-1, ExtraFrom=-1, ExtraTo=-1;
    bool OnShift=false;
    EActivity Aim=EActivity::Home;
    EReason Motive=EReason::Routine;
    TArray<FBond> Ties;
    TArray<FMemory> Past;
    // Last personal interaction survives turnover of the short event history.
    FMemory PlayerMemory;
    int Lead=-1, LeadUntil=-1, LastNotice=-1;

    FOrigin Origin;
    FBreak Lunch,Games;
    FFreeTime Free[2];
    int LastArcade=-5;
    int HomeAfter=-1,KnockMinute=-1;
    double Roused=-1;
    int Hurt=0;
    bool Alive()const { return Origin.Key>=0 && Hurt<100; }
    FBond* Tie(int I);
    const FBond* Tie(int I)const;
    const FMemory* Recall(int Other=-1)const;
    bool AtWork(int Minute)const;
    FIntPoint SleepWindow(int When)const;
    void ReturnAt(int Arrival);
    int Preparing()const
    {
        return Home==Origin.Home&&Origin.HomePost&&Origin.HomeWay>=0&&Origin.Skin.StartsWith(TEXT("W"))?2:0;
    }
    int LostRest()const;
    bool OnCall(int Minute)const {return Minute>=ExtraFrom && Minute<ExtraTo;}
    int ExtraPay()const
    {
        const int Minutes=FMath::Clamp(ExtraTo-ExtraFrom,0,145);
        return (Minutes*26+72)/145;
    }
    friend FArchive& operator<<(FArchive&,FCitizen&);
};

// One record for both sides. A third party can supply a ride or replace a
// missing guest, but cannot simultaneously attend their own appointment.
struct FPlan
{
    int Host=-1, Guest=-1, Invited=-1, Alternative=-1, Driver=-1;
    int Place=0, Bay=0, Begin=0;
    EActivity What=EActivity::Visit;
    EReason Why=EReason::Project, Choice=EReason::KeepWord;
    ENeed Need=ENeed::None;
    EReply Reply=EReply::Unasked;
    EOutcome Result=EOutcome::Pending;
    int Requester=-1, Delay=0, Effort=0;
    int HostFrom=0, GuestFrom=0, HeardAt=-1, LastHelp=-1;
    int Overtime=0, Loyalty=0;
    bool Prepared=false, Resolved=false, GuestComes=false, HostComes=true;
    bool Announced=false, Joined=false, PaidRide=false, ToldPlayer=false;
    bool WantsShift=false, ShortShift=false, PlayerArrived=false;
    int IssueAt()const {return Begin-270;}
    int DecisionAt()const {return Begin-105;}
    int Due()const {return Need==ENeed::ExtraHands?Begin+35:DecisionAt();}
    int StartHelp()const {return Need==ENeed::ExtraHands?Begin:IssueAt();}
    int Finish()const {return Begin+70;}
    int Partner(int I)const {return I==Host||(I>=0&&I==Driver)?Guest:Host;}
    bool Open(int At)const;
    // Help is counted at minute boundaries. The decision itself closes the
    // window, so arriving there with only eleven ticks left is too late.
    bool EnoughTime(int At)const
    {
        return Need==ENeed::FareMoney||FMath::Max(At+1,StartHelp())+CoverMinutes<=Due();
    }
    bool WorkingTogether(int At)const
    {
        return Need==ENeed::ExtraHands&&Reply==EReply::Yes&&Effort>0&&LastHelp>=At-1&&
            LastHelp<=At&&At>=Begin&&At<Due()&&Result==EOutcome::Pending;
    }
    friend FArchive& operator<<(FArchive&,FPlan&);
};

// A trip already interrupted in the physical world has an actual point of
// departure. Save only those exceptions. Steady-state commuters need none.
struct FRetreat
{
    int Begin=0,End=0,Destination=0;
    FVector Start=FVector::ZeroVector;
};

struct FVisit
{
    int Person=-1, Partner=-1, Place=0, Plan=-1, From=0;
    EPlaceState State=EPlaceState::Routine;
    EActivity What=EActivity::Home;
    int Arrive=0, Depart=0;
    bool Indoor=false;
    // Inside a building without a fitted seat. There is no body to show.
    bool Enclosed=false;
    FVector Seat=FVector::ZeroVector;
    FVector Facing=FVector::ForwardVector;
    bool Away()const {return State!=EPlaceState::Routine;}
};

struct FNotice
{
    int Person=-1, Until=0, Place=0, Sent=0, Begin=0, Other=-1;
    EMemory What=EMemory::Helped;
    EActivity Activity=EActivity::Home;
    ENeed Need=ENeed::None;
    friend FArchive& operator<<(FArchive&,FNotice&);
};

struct FRestPeriod
{
    double Start=0,Wake=0;
    bool Interrupted=false;
};

// Use the lifelong resident slot, never the streaming actor key.
struct FPhoneVisit
{
    int Person=-1,From=0,Depart=0,Arrive=0,Until=0;
    bool AtHouse=false,Inside=false;
    FVector Feet=FVector::ZeroVector;
    friend FArchive& operator<<(FArchive& A,FPhoneVisit& V)
    {return A<<V.Person<<V.From<<V.Depart<<V.Arrive<<V.Until<<V.AtHouse<<V.Inside<<V.Feet;}
};

struct FCommunity
{
    // One appointment per adventurer. The resident can only attend one
    // meeting at a time, even if several people have obtained their card.
    TMap<FString,FPhoneVisit> PhoneVisits;
    const FPhoneVisit* CallFor(const FString& Adventurer)const
    {
        const auto* Call=PhoneVisits.Find(Adventurer);
        return Call&&Minute<Call->Until&&Alive(Call->Person)?Call:nullptr;
    }
    const FPhoneVisit* CallWith(int Citizen,double Seconds)const
    {
        for(const auto& Pair:PhoneVisits)
        {
            const auto& Trip=Pair.Value;
            if(Trip.Person==Citizen&&Citizen>=0&&Seconds>=60.*Trip.Depart&&Seconds<60.*Trip.Until&&Alive(Citizen))
                return &Trip;
        }
        return nullptr;
    }
    // The complete authoritative state. Nothing here depends on frame rate.
    int Seed=0, Minute=-1;
    TArray<FCitizen> People;
    TArray<FPlan> Plans;
    TArray<FNotice> Mail;
    int Taken=-1;
    int PlayerMeet=-1;

    // Runtime lookups rebuilt from the map. No UObject or pawn pointers in saves.
    TMap<int,FVenue> Places;
    TMap<int,int> ByKey;
    TArray<int> Active;
    TMap<int,TArray<int>> LocalPlaces;
    TMap<int,TArray<int>> Cafes,Food;
    TMap<int,TArray<int>> FreePlaces;
    TArray<int> TodayOut;
    TArray<FReceipt> Bills,Payments;
    TArray<int> Upcoming;
    // Sparse half-hour buckets are only candidate filters. VisitAt is still
    // authoritative (appointments can change right up until a decision).
    TArray<TArray<int>> Trips,Meetings;
    // Transient. A new lease may introduce a street not used at map load.
    TArray<int> NewCommutes;
    void RefreshJourney(int I);
    TMap<int,FRetreat> Retreats;
    void LeaveDanger(int KeyValue,const FVector& SafePoint,double ClearAt);
    bool RetreatAt(int I,int At,FVisit& V)const;
    int AddressVersion=0;
    TMap<int,TArray<int>> Households;
    TMap<int,int> HomeChanged;
    void MarkHousehold(int Id){HomeChanged.Add(Id,++AddressVersion);}
    void FindTravellers(TArray<int>& Out)const;
    int Step=0;
    bool Bound=false;

    int Index(int Key)const {const auto* I=ByKey.Find(Key);return I?*I:-1;}
    int Key(int I)const {return People.IsValidIndex(I)?People[I].Origin.Key:-1;}
    bool Alive(int I)const {return People.IsValidIndex(I)&&People[I].Alive();}
    FPlan* Booking(int I);
    const FPlan* Booking(int I)const;
    const FVenue* Site(int Id)const {return Places.Find(Id);}
    FVector Spot(const FPlan& P)const;
    int Area(int At)const;
    FString Outfit(int KeyValue,int Fallback)const
    {
        const int I=Index(KeyValue);
        return I>=0?People[I].Origin.Skin:FString::Printf(TEXT("Q%02d"),Fallback);
    }
    FString Name(int I)const;
    FString PlaceName(int Id)const;
    FString Want(int I)const;
    FString AimText(int I)const;
    FString RecallText(int I,const FMemory& M)const;
    FString Explain(int I)const;
    FString BondText(int I,int J)const;
    FString Speak(int I,int Page)const;
    FString Request(const FPlan& P)const;
    FString Exchange(const FPlan& P,bool Second)const;
    FString HelpText(const FPlan& P)const;
    FString Report(int I)const;
    static FString DayTime(int When);
    static FString ActivityText(EActivity What);
    static FString WhyText(EReason Why);
    static FString ResultText(EOutcome Result);
    static FString MemoryText(EMemory Event);

    void Bind(int WorldSeed,TArray<FOrigin> Origins,TArray<FVenue> Sites,
              const TMap<int,int>& Injuries,const TSet<int>& Converted);
    void Advance(double Clock);
    void RebuildTravel();
    static int WalkingTime(const FVenue& A,const FVenue& B,int BeginCm,int EndCm,int Usual);
    // For periodic saves the last bytes of the archive can be returned as
    // ordered chunks. The I/O task joins them before writing the file.
    void Archive(FArchive& Ar,TArray<TArray<uint8>>* Tail=nullptr);
    bool Validate()const;
    bool VisitAt(int I,double At,FVisit& Out)const;
    bool RestAt(int I,double Seconds,FRestPeriod& Period)const;
    EHomeLife HomeLife(int I,double Seconds)const;
    FString DayPlan(int I)const;
    bool Away(int Key,double At)const;
    bool CanServe(int Key)const;
    void Damage(int Key,int Total,bool PlayerHit=false);
    void Witness(int Key,int Victim);
    void Know(int I);
    bool CanAsk(int I)const;
    bool Answer(int I,bool Yes,int& Cash);
    bool WorkWithPlayer(bool Near,int Elapsed);
    int HelpPlace(const FPlan& P)const;
    FVector HelpPoint(const FPlan& P)const;
    bool NeedsHands(const FPlan& P)const;
    bool Attend(int Host);
    void Trade(int Key,int Amount);
    void StopHelping();
    void Disturb(int Key);
    int Pressure(int I,int Extra)const;
    int PromiseValue(int I,int Other,EActivity Activity)const;

private:
    void StartGoal(FCitizen& Person,int Today);
    bool Appointment(int I,double At,FVisit& Out)const;
    void SettleMove(int I,int Destination);
    void AllocateContacts(const TArray<int>& Newcomers);
    void Remember(int I,int Other,EMemory Event,EActivity What,int Where,EReason Why);
    void Adjust(int I,int J,int Warmth,int Trust);
    void Notify(int I,EMemory Entry,const FPlan& P);
    void NewDay(bool SettleYesterday=true);
    void PlanDay();
    void PlanBreaks();
    bool PersonalVisit(int I,int At,FVisit& Out)const;
    void IndexFreeTime();
    int FreePlace(int I,EActivity What,uint32 Roll)const;
    void PlanFreeTime(int I);
    bool FreeVisit(int I,int T,FVisit& Out)const;
    void SettleBreak(int Code);
    void SettleBill(int Index);
    void PlanBills(int I);
    void BookSeat(const FBreak& B,bool Game);
    int SeatDelay(int Venue,int Seat,bool Game,int Start,int Duration)const;
    int EventTime(int Code)const;
    void Schedule();
    void CacheTravel(int I);
    void CacheMeeting(int I,int Begin);
    void CacheLateTrip(int I);
    void StepPlan(FPlan& P);
    void Prepare(FPlan& P);
    void Decide(FPlan& P);
    void Resolve(FPlan& P);
    void Settle(FPlan& P);
    void Defer(FPlan& P,int Other,EReason Why);
    void StartExtra(int I,int From,int Duration);
    void CompleteHelp(FPlan& P);
    void FailHelp(FPlan& P);
    int ChooseSite(int I,int J,EActivity What,int Begin)const;
    int Rank(int I,const FBond& Tie,EActivity What)const;
    int Alternative(int I,int Exclude,bool NeedCar,EActivity What,int Begin);
    bool Invite(int I,int J,EActivity What,int Begin,int Venue,bool Backup);
    int ShiftDemand(int I,int When)const;

    // Only used during planning.
    TMap<int,int> Demand;
    TMap<int,int> Reservations;
    // Ordered visits with exact island-minute arrival and departure.
    TMap<int64,TArray<FIntPoint,TInlineAllocator<4>>> Tables;
};
}
