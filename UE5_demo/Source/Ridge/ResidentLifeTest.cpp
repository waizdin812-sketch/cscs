#include "ResidentLife.h"
#if WITH_DEV_AUTOMATION_TESTS
#include "Lanwan.h"
#include "StreetYield.h"
#include "Algo/Reverse.h"
#include "Misc/AutomationTest.h"
#include "Serialization/MemoryReader.h"
#include "Serialization/MemoryWriter.h"

namespace Neighbours
{
namespace Tests
{
void Streets(FCommunity& Life,bool Reversed=false,int Districts=3)
{
    TArray<FOrigin> People;
    TArray<FVenue> Places;
    for(int Id=1;Id<=Districts*12;++Id)
    {
        auto& Site=Places.AddDefaulted_GetRef();
        Site.Id=Site.Door=Id;Site.District=(Id-1)/12;
        Site.Type=ESpot(1+(Id-1)%7);
        Site.Name=FString::FromInt(Id);
        Site.Point=FVector(10900.*(Id%12),50000.*Site.District,750.);
        for(int K=0;K<4;++K)Site.Bays.Add(Site.Point+FVector(0,660*(K+1),0));
        if(Id%12>=4&&Id%12<=10)
        {
            Site.Computers.Add({Site.Point+FVector(90,400,0),90.f});
            Site.Takeaway.Add({Site.Point-FVector(180,500,0),40.f});
        }
    }
    for(int I=0;I<Districts*105;++I)
    {
        FOrigin O;O.Key=500+I;O.Persistent=O.Key;
        O.Home=1+I%(Districts*12);O.Work=((I%(Districts*12))/12)*12+4+(I/3)%7;
        O.Begin=420+(I%4)*30;O.Duration=530;
        O.Trade=ETrade(I%int(ETrade::Count));O.OwnCar=I%11==5;
        O.FixedPost=(I%3==0);O.Name=FString::FromInt(O.Persistent);
        if(I%19==4)
        {
            O.Transit=true;
            O.Services.Add({-1,O.Work,720*60,7,1,true,false});
            O.Services.Add({-1,O.Home,1020*60,-8,2,false,false});
        }
        People.Add(MoveTemp(O));
    }
    if(Reversed)Algo::Reverse(People);
    Life.Bind(44273,MoveTemp(People),MoveTemp(Places),{},{});
}
TArray<uint8> Data(FCommunity& Life)
{
    TArray<uint8> Buffer;
    FMemoryWriter Out(Buffer);Life.Archive(Out);
    return Buffer;
}
TArray<uint8> PeriodicData(FCommunity& Life)
{
    TArray<uint8> Buffer;
    TArray<TArray<uint8>> Parts;
    FMemoryWriter A(Buffer);
    Life.Archive(A,&Parts);
    if(A.IsError()||Parts.Num()<3)return {};
    for(const auto& Part:Parts)Buffer.Append(Part);
    return Buffer;
}
TArray<uint8> ReferenceData(FCommunity& Life)
{
    TArray<uint8> Buffer;
    FMemoryWriter A(Buffer);
    int Tag=13805;
    A<<Tag<<Life.Seed<<Life.Minute<<Life.Taken<<Life.PlayerMeet;
    A<<Life.People<<Life.Plans<<Life.Mail;
    return Buffer;
}
bool Reload(FCommunity& Life)
{
    TArray<uint8> Buffer=Data(Life);
    FMemoryReader In(Buffer);
    FCommunity Loaded;Loaded.Archive(In);
    if(In.IsError()||!In.AtEnd())return false;
    Streets(Loaded,true);
    Life=MoveTemp(Loaded);
    return true;
}
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FRidgePhoneContacts,"Ridge.Neighbours.PhoneContacts",
    EAutomationTestFlags::EditorContext|EAutomationTestFlags::EngineFilter)
bool FRidgePhoneContacts::RunTest(const FString&)
{
    TestEqual(TEXT("No dial tone digits before reaching the screen"),IslandPhone::Digits(0.),0);
    for(int N=0;N<7;++N)
    {
        const double Hit=IslandPhone::Lead+(N+.50)*IslandPhone::Step;
        TestEqual(TEXT("One new digit per contact"),IslandPhone::Digits(Hit),N+1);
        TestEqual(TEXT("Between taps the number stays still"),IslandPhone::Digits(Hit+.08),N+1);
    }
    TestEqual(TEXT("The call button is not an eighth digit"),IslandPhone::Digits(IslandPhone::End),7);
    auto State=MakeUnique<FLanwan>();
    auto& Life=State->World.Community;
    Tests::Streets(Life);
    Life.Advance(0);
    const int Resident=Life.Index(500);
    if(!TestTrue(TEXT("Contact exists"),Life.Alive(Resident)))return false;
    State->Id=TEXT("OperatorA");
    State->GiveCard(-1);
    TestTrue(TEXT("An unknown source cannot issue a card"),State->World.AddressBooks.IsEmpty());
    State->GiveCard(500);State->GiveCard(501);State->GiveCard(500);
    auto& Books=State->World.AddressBooks;
    TestEqual(TEXT("Progress is per resident"),Books.FindChecked(State->Id).Completed.FindRef(Resident),2);
    State->GiveCard(500);
    TestTrue(TEXT("The third payout gives the card"),State->Notice.Contains(TEXT("名片")));
    TestTrue(TEXT("The third payout plays receipt once"),State->Motion.Hands.Cue==IslandActions::EHands::Card);
    TestEqual(TEXT("The printed card belongs to the actual issuer"),State->Motion.Hands.Item,Resident);
    FIslandRoom Apartment;
    TestTrue(TEXT("Unnumbered addresses omit the floor"),Apartment.UnitLabel().IsEmpty());
    Apartment.UnitNumber=1202;
    TestEqual(TEXT("High floor addresses keep all digits"),Apartment.UnitLabel(),FString(TEXT("12层 1202室")));
    State->Motion.Hands.Clear();
    State->Notice.Reset();
    State->GiveCard(500);
    TestTrue(TEXT("Further payouts do not duplicate the card"),!State->Motion.Hands.Active()&&State->Notice.IsEmpty()&&
        Books.FindChecked(State->Id).Completed.FindRef(Resident)==3);
    State->Id=TEXT("OperatorB");
    State->GiveCard(500);
    TestEqual(TEXT("Each adventurer earns their own card"),Books.FindChecked(State->Id).Completed.FindRef(Resident),1);
    auto& Trip=Life.PhoneVisits.FindOrAdd(TEXT("OperatorA"));
    Trip.Person=Resident;Trip.From=Life.People[Resident].Home;
    Trip.Depart=1;Trip.Arrive=10;Trip.Until=100;Trip.Feet=FVector(187,211,91);
    TestTrue(TEXT("Only the caller manages a visit"),Life.CallFor(TEXT("OperatorA"))&&
        !Life.CallFor(TEXT("OperatorB"))&&Life.CallWith(Resident,120));
    FVisit Visit;
    TestTrue(TEXT("Travels instead of appearing immediately"),Life.VisitAt(Resident,120,Visit)&&
        Visit.State==EPlaceState::Outward&&Life.Away(500,120));
    TestTrue(TEXT("Meets at the call location"),Life.VisitAt(Resident,601,Visit)&&
        Visit.State==EPlaceState::Waiting&&Visit.Seat.Equals(Trip.Feet)&&!Visit.Indoor);
    Trip.Inside=Trip.AtHouse=true;
    TestTrue(TEXT("Waits inside an invited home"),Life.VisitAt(Resident,601,Visit)&&
        Visit.Indoor&&Visit.Place==Life.People[Resident].Home);
    TestFalse(TEXT("Wait expires"),Life.VisitAt(Resident,6000,Visit)&&Visit.Seat.Equals(Trip.Feet));
    TArray<uint8> Bytes;
    FMemoryWriter Out(Bytes);Out<<Books<<Life.PhoneVisits;
    Books.Reset();Life.PhoneVisits.Reset();
    FMemoryReader In(Bytes);In<<Books<<Life.PhoneVisits;
    const auto* SavedVisit=Life.CallFor(TEXT("OperatorA"));
    TestTrue(TEXT("Contacts and appointment survive saving"),!In.IsError()&&In.AtEnd()&&
        Books.Num()==2&&SavedVisit&&SavedVisit->Inside&&SavedVisit->Person==Resident&&
        Books.FindChecked(State->Id).Completed.FindRef(Resident)==1&&!Life.CallFor(State->Id));
    TestEqual(TEXT("First digit at contact, not on lift"),IslandPhone::Digits(IslandPhone::Lead),0);
    TestEqual(TEXT("All digits before the call"),IslandPhone::Digits(IslandPhone::Connect),7);
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FRidgeResidentMeshes,"Ridge.Neighbours.ResidentMeshes",
    EAutomationTestFlags::EditorContext|EAutomationTestFlags::EngineFilter)
bool FRidgeResidentMeshes::RunTest(const FString&)
{
    TestEqual(TEXT("Existing dye code"),ResidentPose::MeshId(TEXT("W12h")),0);
    TestEqual(TEXT("Existing officer"),ResidentPose::MeshId(TEXT("Q17")),0);
    TestEqual(TEXT("Invalid extension"),ResidentPose::MeshId(TEXT("W12U")),0);
    TestEqual(TEXT("No installed mesh"),ResidentPose::WithMesh(TEXT("W12d"),0),FString(TEXT("W12d")));
    for(int32 Number=1;Number<=ResidentPose::ExtraCount;++Number)
    {
        for(const TCHAR* Original:{TEXT("W12d"),TEXT("H10"),TEXT("Q13")})
        {
            const FString Visual=ResidentPose::WithMesh(Original,Number);
            TestEqual(TEXT("Original motion code"),Visual.Left(3),FString(Original).Left(3));
            TestEqual(TEXT("Mesh survives activity changes"),ResidentPose::MeshId(Visual),Number);
        }
    }
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FRidgeIslandContinuity,"Ridge.Neighbours.Continuity",
    EAutomationTestFlags::EditorContext|EAutomationTestFlags::EngineFilter)
bool FRidgeIslandContinuity::RunTest(const FString&)
{
    FCommunity Life;
    Tests::Streets(Life);
    Life.Advance(0);
    TestEqual(TEXT("Entire roster"),Life.Active.Num(),315);
    TestTrue(TEXT("Can validate new world"),Life.Validate());
    FCommunity Jump=Life,Restored=Life;
    bool Directed=false,Family=false,Colleague=false;
    int Errors=0;
    for(int I:Life.Active)
    {
        const auto& C=Life.People[I];
        Errors+=C.Ties.Num()<3||C.Ties.Num()>10;
        for(const auto& T:C.Ties)
        {
            const auto* B=Life.People[T.Other].Tie(I);
            if(!B||B->Story!=T.Story||B->Kind!=T.Kind)++Errors;
            if(B&&B->Faith!=T.Faith)Directed=true;
            if(T.Kind==EKin::Family)Family=true;
            if(T.Kind==EKin::Colleague)Colleague=true;
        }
    }
    TestEqual(TEXT("Reciprocal shared history"),Errors,0);
    TestTrue(TEXT("Distinct attitudes and ties"),Directed&&Family&&Colleague);
    TSet<EOutcome> Outcomes;
    TSet<EMemory> Memories;
    int Decisions=0,HeardBoth=0,ExtraCases=0;
    for(int D=0;D<14;++D)
    {
        const int Last=(D+1)*Day-1;
        for(int When=D*Day+1;When<Last;When+=7)
        {
            Life.Advance(When*60.);
            Restored.Advance(When*60.);
            if((When-D*Day)%217==1&&!Tests::Reload(Restored))
            {AddError(TEXT("Mid-event reload failed"));return false;}
        }
        for(auto* L:{&Jump,&Life,&Restored})L->Advance(Last*60.);
        if(!TestTrue(TEXT("Same state after continuous ticks, skips and rebind"),Tests::Data(Life)==Tests::Data(Jump)&&
           Tests::Data(Life)==Tests::Data(Restored)))return false;
        if(!TestTrue(TEXT("Packed pages match standard UE archive bytes"),
            Tests::Data(Life)==Tests::ReferenceData(Life)))return false;
        if(!TestTrue(TEXT("Periodic save equals single-stream archive"),
            Tests::PeriodicData(Life)==Tests::ReferenceData(Life)))return false;
        if(!TestTrue(TEXT("Valid at day boundary"),Life.Validate()))return false;
        for(const auto& P:Life.Plans)
        {
            Outcomes.Add(P.Result);
            if(P.Overtime>0)++Decisions;
            if(P.Guest>=0&&Life.People[P.Host].Recall(P.Guest)&&Life.People[P.Guest].Recall(P.Host))++HeardBoth;
        }
        for(int I:Life.Active)
        {
            const auto& C=Life.People[I];
            for(const auto& M:C.Past)Memories.Add(M.Event);
            if(C.LastExtra!=D)continue;
            ++ExtraCases;
            const int Closing=D*Day+C.Origin.Begin+C.Origin.Duration;
            if(C.ExtraFrom<Closing||C.ExtraTo<=C.ExtraFrom||C.ExtraPay()<1||C.ExtraPay()>26)
            {AddError(TEXT("Overtime overlaps ordinary pay"));return false;}
        }
    }
    TestTrue(TEXT("Extra pay was exercised"),ExtraCases>0);
    TestTrue(TEXT("Ordinary, late, deferred and repaired appointments"),
        Outcomes.Contains(EOutcome::Late)&&Outcomes.Contains(EOutcome::Kept)&&
        Outcomes.Contains(EOutcome::Postponed)&&Outcomes.Contains(EOutcome::Reconciled));
    TestTrue(TEXT("Consequences and longer goals"),Memories.Contains(EMemory::Dispute)&&
        Memories.Contains(EMemory::Milestone)&&Memories.Contains(EMemory::Replacement));
    TestTrue(TEXT("Real priority conflicts"),Decisions>20&&HeardBoth>100);
    FCommunity Legacy;
    Tests::Streets(Legacy);int Before=Legacy.People[0].Cash;
    Legacy.Advance(Day*60.*180);
    TestEqual(TEXT("Old island does not get retroactive rent"),Legacy.People[0].Cash,Before);
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FRidgeIslandWorkingTogether,"Ridge.Neighbours.HelpWindow",
    EAutomationTestFlags::EditorContext|EAutomationTestFlags::EngineFilter)
bool FRidgeIslandWorkingTogether::RunTest(const FString&)
{
    FPlan P;
    P.Begin=665;
    for(ENeed Need:{ENeed::ExtraHands,ENeed::ShiftCover})
    {
        P.Need=Need;
        TestTrue(TEXT("Time for twelve more game ticks"),P.EnoughTime(P.Due()-CoverMinutes-1));
        TestFalse(TEXT("The deadline cannot supply a final work tick"),P.EnoughTime(P.Due()-CoverMinutes));
    }
    P.Need=ENeed::FareMoney;
    TestTrue(TEXT("Cash can still be handed over"),P.EnoughTime(P.Due()-1));
    P.Need=ENeed::ExtraHands;P.What=EActivity::Repair;P.Reply=EReply::Yes;
    TestFalse(TEXT("A remote promise does not perform the repair"),P.WorkingTogether(P.Begin));
    P.LastHelp=P.Begin+1;P.Effort=1;
    TestTrue(TEXT("A shared work minute shows the task"),P.WorkingTogether(P.LastHelp));
    TestFalse(TEXT("Time away stops the animation"),P.WorkingTogether(P.LastHelp+2));
    P.Reply=EReply::Done;
    TestFalse(TEXT("The worker packs up on completion"),P.WorkingTogether(P.LastHelp));
    for(float Step : {1.f/144.f,1.f/30.f,1.f/18.f})
    {
        FNeighbourHands Hands;
        TestEqual(TEXT("No animation away from the task"),Hands.Tick(false,Step,156),-1);
        bool DidWork=false;
        for(int F=0;F<int(20.f/Step);++F)
        {
            const int K=Hands.Tick(true,Step,156);
            if(K<0||K>=156||((F*Step)>1.f&&(K<27||K>115)))
            { AddError(TEXT("Discontinuous working pose"));return false; }
            DidWork|=K>66;
        }
        TestTrue(TEXT("Reached the working pose"),DidWork);
        for(int F=0;F<int(4.f/Step);++F)Hands.Tick(false,Step,156);
        TestEqual(TEXT("Gets up and stows the kit"),Hands.Tick(false,Step,156),-1);
    }
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FRidgeIslandPromise,"Ridge.Neighbours.Promises",
    EAutomationTestFlags::EditorContext|EAutomationTestFlags::EngineFilter)
bool FRidgeIslandPromise::RunTest(const FString&)
{
    FCommunity L;
    Tests::Streets(L);L.Advance(0.);
    int I=5;
    auto& C=L.People[I];
    auto& T=C.Ties[0];
    C.LastExtra=-4;C.Tired=15;C.Drive=76;C.Cash=130;C.Arrears=0;C.Living=29;
    const int Secure=L.Pressure(I,19);
    C.Cash=7;C.Arrears=17;
    TestTrue(TEXT("A bill changes the decision"),L.Pressure(I,19)>Secure+35);
    T.Broken=0;
    int Old=L.PromiseValue(I,T.Other,EActivity::Visit);
    T.Broken=2;
    TestTrue(TEXT("Twice broken word carries more weight"),L.PromiseValue(I,T.Other,EActivity::Visit)>Old+20);
    const int Stranger=L.People[4].Confidence;
    L.Witness(L.Key(I),L.Key(T.Other));
    TestTrue(TEXT("Only the actual witness reacts"),C.Confidence<0&&L.People[4].Confidence==Stranger&&L.People[4].LastPlayer<0);
    int Verified=0;
    for(int At=120;At<7*Day&&Verified<3;At+=5)
    {
        L.Advance(At*60.);
        for(const auto& Appointment:L.Plans)
        {
            int Who=Appointment.Requester;
            if(Who<0||!Appointment.Open(At)||!L.CanAsk(Who)||Appointment.Due()<At+CoverMinutes+2||
               At<Appointment.StartHelp()||Appointment.Need==ENeed::FareMoney)continue;
            FCommunity Help=L;
            Help.Know(Who);
            FCommunity Missing=Help,Decline=Help;
            int Money=42;
            if(!TestTrue(TEXT("Accept and refuse the same offer"),
                Help.Answer(Who,true,Money)&&Missing.Answer(Who,true,Money)&&Decline.Answer(Who,false,Money)))return false;
            int Last=Appointment.Due()+1;
            Missing.Advance(Last*60.);
            Decline.Advance(Last*60.);
            TestTrue(TEXT("Skipping the window does not supply labour"),
                Missing.Booking(Who)->Reply==EReply::Missed&&Missing.People[Who].AvoidPlayerUntil>Last);
            TestTrue(TEXT("Declining is different from promising and vanishing"),
                Decline.Booking(Who)->Reply==EReply::No&&Decline.People[Who].Confidence>Missing.People[Who].Confidence);
            for(int N=1;N<=CoverMinutes;++N)
            {
                Help.Advance((At+N)*60.);
                if(N==6&&!Tests::Reload(Help)){AddError(TEXT("Lost commitment"));return false;}
                Help.WorkWithPlayer(false,1);
                if(!TestTrue(TEXT("Only physical participation progresses"),Help.Booking(Who)->Effort==N-1))return false;
                Help.WorkWithPlayer(true,1);
                Help.WorkWithPlayer(true,1);
                if(N==9)
                {
                    const auto& Pending=*Help.Booking(Who);
                    TestTrue(TEXT("Three minutes is the remaining time"),
                        Help.HelpText(Pending).Contains(TEXT("还需3分钟")));
                    if(Pending.Need==ENeed::ShiftCover)
                        TestEqual(TEXT("Closing help takes place at work"),Help.HelpPlace(Pending),Help.People[Who].Work);
                }
                if(!TestTrue(TEXT("Duplicate ticks do not count as a second minute"),Help.Booking(Who)->Effort==N))return false;
            }
            if(!TestTrue(TEXT("Real assistance earned an invitation"),
               Help.Booking(Who)->Reply==EReply::Done&&Help.People[Who].NextSupper>=At/Day+2&&
               Help.People[Who].NextSupper<=At/Day+8&&Help.Site(Help.People[Who].SupperSite)&&
               Help.Site(Help.People[Who].SupperSite)->Serves()))return false;
            const int Dinner=Help.People[Who].NextSupper*Day+1172;
            if(!TestFalse(TEXT("Dinner avoids the host's regular shift"),Help.People[Who].AtWork(Dinner)))return false;
            Help.Advance(Dinner*60.);
            auto* Meal=Help.Booking(Who);
            if(!TestTrue(TEXT("Later change is spatial"),Meal&&Meal->What==EActivity::Supper&&Meal->Host==Who&&
                Help.Away(Help.Key(Who),Dinner*60.)&&Help.Attend(Who)))return false;
            Help.Advance((Dinner+75)*60.);
            if(!TestTrue(TEXT("Meal survives save"),Tests::Reload(Help)&&
               Help.People[Who].PlayerMemory.Event==EMemory::Shared))return false;
            ++Verified;break;
        }
    }
    TestTrue(TEXT("At least one naturally created offer"),Verified>0);
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FRidgeResidentStream,"Ridge.Neighbours.Timeline",
    EAutomationTestFlags::EditorContext|EAutomationTestFlags::EngineFilter)
bool FRidgeResidentStream::RunTest(const FString&)
{
    FCommunity L;
    Tests::Streets(L);L.Advance(0.);
    FCommunity Quick=L;
    FRestPeriod Window;
    int Walks=0,Sleepers=0,Missed=0,Duplicates=0;
    int Lunches=0,Online=0,TransitMeals=0,Clashes=0,BadInvoices=0;
    TSet<int64> Receipts;
    TArray<int> Nearby;
    TBitArray<> Found(false,L.People.Num());
    for(int At=0;At<Day*3;++At)
    {
        L.Advance(At*60.);
        TSet<int64> Occupied;
        for(const auto& B:L.Payments)
        {
            int64 Unique=int64(At/Day)*4000+4*B.Owner+(B.Amount==6?1:B.Amount==9?2:3);
            BadInvoices+=Receipts.Contains(Unique);
            Receipts.Add(Unique);
            if(B.Amount==7){++TransitMeals;BadInvoices+=L.People[B.Owner].Lunch.Place!=0;}
            else if(B.Amount==6)++Lunches;
            else if(B.Amount==9)++Online;
        }
        if(At==24||At==Day+17||At==Day+36||At==Day+51||At==Day+742||At==Day+1009)
        {
            if(!Tests::Reload(L)){AddError(TEXT("Lost planning cursor"));return false;}
        }
        L.FindTravellers(Nearby);
        Found.Init(false,L.People.Num());
        for(int I:Nearby){Duplicates+=Found[I];Found[I]=true;}
        for(int I:L.Active)
        {
            FVisit Here;
            const bool Present=L.VisitAt(I,At*60.,Here);
            if(Present&&Here.Indoor)
            {
                int64 Seat=(int64(Here.Place)<<12)+int(Here.What);
                Clashes+=Occupied.Contains(Seat);Occupied.Add(Seat);
                const auto& C=L.People[I];
                const auto& Visit=Here.What==EActivity::Internet?C.Games:C.Lunch;
                BadInvoices+=!Visit.Paid||C.Cash<0||L.CanServe(C.Origin.Key);
            }
            Walks+=Present;
            Missed+=Present&&!Found[I];
            if(At%71==0&&L.RestAt(I,At*60.,Window))
            {
                ++Sleepers;
                Missed+=Present||L.People[I].AtWork(At);
            }
        }
    }
    Quick.Advance((Day*3-1)*60.);
    TestTrue(TEXT("Planned and fast-forwarded records are identical"),Tests::Data(Quick)==Tests::Data(L));
    TestEqual(TEXT("Bucket and exact timeline agree"),Missed,0);
    TestEqual(TEXT("One person at each computer and counter"),Clashes,0);
    TestEqual(TEXT("No phantom bills, free visits or open till at lunch"),BadInvoices,0);
    TestTrue(TEXT("Work, food, ordinary travel and evenings represented"),Lunches>6&&Online>1&&TransitMeals>2);
    TestEqual(TEXT("A person has one streamed body"),Duplicates,0);
    TestTrue(TEXT("Activity and rest both covered"),Walks>200&&Sleepers>200);
    FCommunity Home;
    Tests::Streets(Home);Home.Advance(0.);
    auto& Tenant=Home.People[1];
    Tenant.Origin.Begin=8*60;
    Tenant.Origin.Duration=8*60;
    const int At=120;
    Home.Advance(At*60.);
    TestTrue(TEXT("Morning worker is resting at night"),Home.RestAt(1,At*60.,Window));
    TestFalse(TEXT("The first night has no phantom knock"),Window.Interrupted);
    Tenant.Roused=At*60.+.25;Tenant.KnockMinute=At;
    TestTrue(TEXT("Woken by the door"),Home.RestAt(1,At*60.+1,Window)&&Window.Interrupted);
    TestTrue(TEXT("Interruption persists"),Tests::Reload(Home)&&Home.People[1].Roused==At*60.+.25);
    TestFalse(TEXT("Released after standing"),Home.RestAt(1,(At+15)*60.,Window));
    auto& Late=Home.People[2];
    Late.Origin.Begin=21*60;Late.Origin.Duration=9*60;Late.Origin.Weekend=5;
    Late.Plan=-1;Late.ExtraFrom=-1;Late.ExtraTo=-1;
    TestTrue(TEXT("Night shift has daytime sleep"),Home.RestAt(2,16*3600.,Window));
    TestFalse(TEXT("Night worker is awake during shift"),Home.RestAt(2,22*3600.,Window));

    auto& Short=Home.People[3];
    Short.Plan=-1;Short.ExtraFrom=-1;Short.ExtraTo=-1;
    Short.Origin.Begin=8*60;Short.Origin.Duration=8*60;Short.Origin.Journey=15;
    Short.Origin.Weekend=5;Short.HomeAfter=-1;Short.Roused=-1;
    Short.Tired=30;Short.Patient=60;
    const auto First=Short.SleepWindow(Day+6*60);
    Short.ReturnAt(First.X-10);
    TestEqual(TEXT("Returning before bedtime costs nothing"),Short.Tired,30);
    Short.ReturnAt(First.X+84);
    TestEqual(TEXT("A late trip cuts into sleep"),Short.LostRest(),84);
    TestEqual(TEXT("Late return increases fatigue"),Short.Tired,40);
    Short.ReturnAt(First.X+84);
    Short.ReturnAt(First.X+96);
    TestEqual(TEXT("Late return only charged once"),Short.Tired,42);
    TestFalse(TEXT("Not in bed while returning"),Home.RestAt(3,60.*(First.X+59),Window));
    TestTrue(TEXT("Falls asleep after getting home"),Home.RestAt(3,60.*(First.X+97),Window));
    TestTrue(TEXT("Turns in early on the next free evening"),Home.RestAt(3,60.*(First.X+Day-25),Window));
    TestEqual(TEXT("Recovery is limited to 45 minutes"),Window.Start,60.*(First.X+Day-45));
    return true;
}

// Keep timings descriptive. Scheduler correctness is a testable invariant,
// the frame time of an arbitrary build host is not. No world or renderer.
IMPLEMENT_SIMPLE_AUTOMATION_TEST(FRidgeResidentScale,"Ridge.Neighbours.Scale",
    EAutomationTestFlags::EditorContext|EAutomationTestFlags::EngineFilter)
bool FRidgeResidentScale::RunTest(const FString&)
{
    constexpr int Districts=96,Residents=Districts*105;
    FCommunity Life;
    Tests::Streets(Life,false,Districts);
    Life.Advance(0.);
    if(!TestEqual(TEXT("Crowded island"),Life.Active.Num(),Residents))return false;
    FCommunity Jump=Life;
    TArray<double> Timing;
    Timing.Reserve(7*Day);
    TArray<int> AtLarge;
    int PeakCandidates=0,Missing=0,NoChanges=0;
    TBitArray<> Listed;
    int MaxPast=0,MaxTies=0;
    int Count=0,Kept=0,Short=0,Work=0;
    for(int At=1;At<=7*Day;++At)
    {
        const double Start=FPlatformTime::Seconds();
        Life.Advance(60.*At);
        Timing.Add((FPlatformTime::Seconds()-Start)*1000.);
        if(At%30==16)
        {
            Life.FindTravellers(AtLarge);
            PeakCandidates=FMath::Max(PeakCandidates,AtLarge.Num());
            Listed.Init(false,Residents);
            for(int I:AtLarge)
            {
                if(!Life.People.IsValidIndex(I)||Listed[I])
                {
                    AddError(TEXT("Invalid or duplicate traveller"));
                    return false;
                }
                Listed[I]=true;
            }
            // Full reference scan is confined to this development test.
            for(int I:Life.Active)
            {
                FVisit V;
                Missing+=!Listed[I]&&Life.VisitAt(I,At*60.,V);
            }
        }
        if(At%Day==Day-1)
        {
            if(!Life.Validate()){AddError(TEXT("Invalid resident state"));return false;}
            for(const auto& B:Life.Plans)
            {
                if(B.Overtime<=0)continue;
                ++Count;
                if(!B.WantsShift)++Kept;
                else if(B.ShortShift)++Short;
                else ++Work;
            }
            for(int I:Life.Active)
            {
                const auto& C=Life.People[I];
                MaxPast=FMath::Max(MaxPast,C.Past.Num());
                MaxTies=FMath::Max(MaxTies,C.Ties.Num());
            }
        }
        if(At==Day+24||At==3*Day+49||At==5*Day+1152)
        {
            TArray<uint8> Buffer=Tests::PeriodicData(Life);
            if(!TestTrue(TEXT("Periodic and manual archives agree"),Buffer==Tests::Data(Life)))return false;
            FMemoryReader Reader(Buffer);
            FCommunity Restored;
            Restored.Archive(Reader);
            if(Reader.IsError()||!Reader.AtEnd()){AddError(TEXT("Unreadable save"));return false;}
            Tests::Streets(Restored,true,Districts);
            Life=MoveTemp(Restored);
        }
    }
    for(int I:Life.Active)NoChanges+=Life.People[I].Past.IsEmpty();
    Jump.Advance(7.*Day*60.);
    auto Bytes=Tests::Data(Life);
    TestTrue(TEXT("Fast forward matches seven daily schedules and three reloads"),Tests::Data(Jump)==Bytes);
    TestEqual(TEXT("Every active visit is indexed"),Missing,0);
    TestTrue(TEXT("Time index filters the roster"),PeakCandidates<Residents);
    TestTrue(TEXT("All three overtime decisions occur"),Kept&&Short&&Work);
    TestTrue(TEXT("Bounded personal histories, contacts and mail"),MaxPast<=12&&MaxTies<=10&&Life.Mail.Num()<=24);
    Timing.Sort();
    AddInfo(FString::Printf(TEXT("SCALE people=%d days=7 conflicts=%d keep=%d shorten=%d full=%d travellers=%d memory=%d ties=%d quiet=%d bytes=%d steps=%d P95_ms=%.6f P99_ms=%.6f peak_ms=%.6f"),
        Residents,Count,Kept,Short,Work,PeakCandidates,MaxPast,MaxTies,NoChanges,Bytes.Num(),Timing.Num(),
        Timing[Timing.Num()*95/100],Timing[Timing.Num()*99/100],Timing.Last()));
    return true;
}
// Sharing the appointment does not make the schedule or the outcome
// common knowledge. In particular, the original guest can be absent.
IMPLEMENT_SIMPLE_AUTOMATION_TEST(FRidgePersonalAccount,"Ridge.Neighbours.PersonalAccount",
    EAutomationTestFlags::EditorContext|EAutomationTestFlags::EngineFilter)
bool FRidgePersonalAccount::RunTest(const FString&)
{
    FCommunity Life;
    Tests::Streets(Life);
    Life.Advance(0);
    const int Host=Life.Active[0],Guest=Life.Active[1],Helper=Life.Active[2];
    const int Id=Life.Plans.AddDefaulted();
    auto& P=Life.Plans[Id];
    auto& G=Life.People[Guest];
    Life.People[Host].Plan=G.Plan=Id;
    P.Host=Host;P.Guest=P.Invited=Guest;P.Place=Life.People[Host].Home;
    P.Begin=1130;P.What=EActivity::Repair;P.Prepared=P.Resolved=true;
    P.Joined=true;P.GuestComes=false;P.Result=EOutcome::Kept;
    P.Overtime=70;P.Loyalty=38;P.WantsShift=true;
    G.ExtraFrom=P.Begin-80;G.ExtraTo=G.ExtraFrom+145;
    Life.Minute=P.Finish()+10;
    TestTrue(TEXT("The host can explain the cost"),Life.AimText(Host).Contains(TEXT("雇了人")));
    const FString Absent=Life.AimText(Guest);
    TestTrue(TEXT("Absent earner only knows they missed it"),Absent.Contains(TEXT("没赶上"))&&!Absent.Contains(TEXT("办妥")));
    G.ExtraFrom+=31;
    TestEqual(TEXT("Wrapping up a regular shift can shorten the paid segment"),Life.AimText(Guest),Absent);
    P.Reply=EReply::Done;
    TestTrue(TEXT("Host thanks the player"),Life.AimText(Host).Contains(TEXT("幸好有你")));
    TestEqual(TEXT("Absent earner never saw the help"),Life.AimText(Guest),Absent);
    P.Joined=false;P.Reply=EReply::Unasked;
    P.Guest=P.Alternative=Helper;P.GuestComes=true;P.Choice=EReason::Fallback;
    Life.People[Helper].Plan=Id;
    TestEqual(TEXT("Absent earner never met the replacement"),Life.AimText(Guest),Absent);
    TestTrue(TEXT("The original earner recalls their extra shift"),Life.Explain(Guest).Contains(TEXT("加班")));
    TestTrue(TEXT("Stand-in came to help"),Life.Explain(Helper).Contains(TEXT("来帮个忙")));
    TestFalse(TEXT("Stand-in never accepted extra pay"),Life.Explain(Helper).Contains(TEXT("加班")));
    P.Guest=Guest;P.GuestComes=true;P.Delay=25;P.ShortShift=P.WantsShift=false;
    TestTrue(TEXT("An uncovered closing shift can cause lateness"),Life.Explain(Guest).Contains(TEXT("收尾")));
    P.ShortShift=P.WantsShift=true;
    TestTrue(TEXT("A voluntary short shift is a different decision"),Life.Explain(Guest).Contains(TEXT("想挣")));
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FRidgeLifeParticipants,"Ridge.Neighbours.Participants",
    EAutomationTestFlags::EditorContext|EAutomationTestFlags::EngineFilter)
bool FRidgeLifeParticipants::RunTest(const FString&)
{
    constexpr int Districts=12;
    FCommunity Life;
    Tests::Streets(Life,false,Districts);
    bool Loan=false,Shift=false;
    for(int D=0;D<21&&(!Loan||!Shift);++D)
    {
        Life.Advance((D*Day+60)*60.);
        TArray<int> Times;
        for(const auto& B:Life.Plans)Times.AddUnique(B.Begin+30);
        Times.Sort();
        for(int T:Times)
        {
            Life.Advance(T*60.);
            for(const auto& B:Life.Plans)
            {
                if(B.Begin+30!=T)continue;
                if(!Loan&&B.Driver>=0)
                {
                    int Owner=B.Driver;
                    FVisit V;
                    TestEqual(TEXT("Lender remembers the borrower"),B.Partner(Owner),B.Guest);
                    TestTrue(TEXT("Lender tells own story"),Life.Explain(Owner).Contains(Life.Name(B.Guest)));
                    TestFalse(TEXT("Loan does not place owner at the meeting"),
                        Life.VisitAt(Owner,T*60.,V)&&V.State==EPlaceState::Together);
                    const auto* M=Life.People[Owner].Recall(B.Guest);
                    TestTrue(TEXT("Lender remembers direction of loan"),
                        M&&M->Event==EMemory::Ride&&M->Why==EReason::Loyalty&&
                        Life.RecallText(Owner,*M).Contains(TEXT("我把车借给了")));
                    Loan=true;
                }
                if(Shift||!B.WantsShift||B.ShortShift||!B.GuestComes||B.Choice!=EReason::Fallback)continue;
                for(int I:Life.Active)
                {
                    const auto& C=Life.People[I];
                    if(I==B.Host||I==B.Guest||Life.Booking(I)!=&B||!C.OnCall(T)||C.Origin.FixedPost)continue;
                    // A first invitee declined. The next guest took overtime
                    // and the host made a third arrangement before saving.
                    FCommunity Before=Life;
                    if(B.Invited==I)Before.Plans[C.Plan].Invited=-1;
                    auto Data=Tests::Data(Before);
                    FMemoryReader Reader(Data);
                    FCommunity Loaded;
                    Loaded.Archive(Reader);
                    if(!TestTrue(TEXT("Reload after substitution"),!Reader.IsError()&&Reader.AtEnd()))return false;
                    Tests::Streets(Loaded,true,Districts);
                    const int Earner=Loaded.Index(C.Origin.Key);
                    TArray<int> Nearby;
                    Loaded.FindTravellers(Nearby);
                    TestTrue(TEXT("Overtime survives spatial reindex"),Nearby.Contains(Earner));
                    FVisit V;
                    TestTrue(TEXT("The old guest works while the new one attends"),
                        Loaded.VisitAt(Earner,T*60.,V)&&V.State==EPlaceState::Working&&
                        V.What==EActivity::ExtraShift&&V.Place==C.Work&&V.Partner<0);
                    Shift=true;
                    break;
                }
            }
            if(Loan&&Shift)break;
        }
    }
    TestTrue(TEXT("Found a loan and an actual replacement"),Loan&&Shift);
    return true;
}

// Two exits from the same job. A longer walk only makes sense with
// free time, money after expenses and a strong enough interest in games.
IMPLEMENT_SIMPLE_AUTOMATION_TEST(FRidgeAfterHours,"Ridge.Neighbours.AfterHours",
    EAutomationTestFlags::EditorContext|EAutomationTestFlags::EngineFilter)
bool FRidgeAfterHours::RunTest(const FString&)
{
    auto Village=[](bool HasNear=false)
    {
        TArray<FVenue> Stops;
        // The cafe is in another search cell. The bakery is too far from
        // the office for lunch even though the cafe is an evening option.
        for(int Id=1;Id<=(HasNear?4:3);++Id)
        {
            auto& V=Stops.AddDefaulted_GetRef();
            V.Id=V.Door=Id;V.District=Id==3?1:0;
            V.Point=FVector(Id==1?-6150.:Id==2?-650.:Id==3?20650.:1960.,0,750);
            V.Type=Id==1?ESpot::Housing:Id==2?ESpot::Work:ESpot::Shop;
            V.Bays.Add(V.Point+FVector(0,100,0));
            if(Id>=3)V.Computers.Add({V.Point+FVector(55,0,0),90.f});
            if(Id==3)V.Takeaway.Add({V.Point+FVector(0,360,0),90.f});
        }
        FOrigin Worker;
        Worker.Key=Worker.Persistent=902;
        Worker.Trade=ETrade::Office;
        Worker.Home=1;Worker.Work=2;Worker.FixedPost=true;
        Worker.Begin=510;Worker.Duration=510;
        FCommunity Life;
        Life.Bind(1743,{Worker},MoveTemp(Stops),{},{});
        Life.Advance(0.);
        auto& C=Life.People[0];
        C.Tired=10;C.Interest=EInterest::Games;C.LastArcade=-20;
        C.Patient=60;C.Sociable=92;C.Drive=46;
        C.Cash=120;C.Living=25;C.WeeklyTarget=C.Deposit;
        return Life;
    };
    FCommunity DayOut=Village();
    const auto* Work=DayOut.Site(2);
    if(!TestTrue(TEXT("Shared transport search still limits meals to the lunch window"),
         Work&&Work->MealsOnFoot.IsEmpty()&&Work->GamesOnFoot.Num()==1))return false;
    FCommunity Free=DayOut,Busy=DayOut,Poor=DayOut,Rest=DayOut,Near=Village(true);
    Free.People[0].Interest=EInterest::Trail;
    Busy.People[0].Origin.Duration=740;
    Poor.People[0].Cash=33;
    Rest.People[0].Tired=92;
    for(auto* Group:{&DayOut,&Free,&Busy,&Poor,&Rest,&Near})Group->Advance(99*60.);
    const auto& C=DayOut.People[0];
    const auto& B=C.Games;
    if(!TestTrue(TEXT("A rested enthusiast with spare time takes the longer route"),
       B.Place==3&&B.Out==1020&&B.Arrive-B.Out>42&&B.End<1390))return false;
    TestEqual(TEXT("Closer vacant computer wins"),Near.People[0].Games.Place,4);
    for(const auto* Other:{&Free,&Busy,&Poor,&Rest})
        TestEqual(TEXT("Hobby, late closing, budget and fatigue each constrain the choice"),
            Other->People[0].Games.Place,0);
    const int Before=C.Cash;
    DayOut.Advance(B.Arrive*60.);
    FVisit V;
    TestTrue(TEXT("The reserved computer and its bill agree"),
        C.Games.Paid&&C.Cash==Before-9&&DayOut.VisitAt(0,B.Arrive*60.,V)&&V.Place==3&&V.Indoor);
    DayOut.Advance(B.Leave*60.);
    TestTrue(TEXT("The return leg goes home, without a second charge"),
        DayOut.VisitAt(0,B.Leave*60.,V)&&V.State==EPlaceState::Returning&&V.From==1&&C.Cash==Before-9);
    return true;
}

// A narrow lunch counter can serve the next customer shortly after
// turnover. A worker who cannot wait should not be charged for a meal.
IMPLEMENT_SIMPLE_AUTOMATION_TEST(FRidgeCafeQueue,"Ridge.Neighbours.CafeQueue",
    EAutomationTestFlags::EditorContext|EAutomationTestFlags::EngineFilter)
bool FRidgeCafeQueue::RunTest(const FString&)
{
    auto Bind=[](FCommunity& Life)
    {
        TArray<FOrigin> Staff;
        for(int I=0;I<3;++I)
        {
            auto& O=Staff.AddDefaulted_GetRef();
            O.Key=O.Persistent=12000+I;
            O.Trade=ETrade::Office;O.Home=1;O.Work=1;
            O.Begin=650;O.Duration=540;O.InitialCash=110;
        }
        FVenue Shop,Office;
        Office.Id=1;Office.Type=ESpot::Work;Office.Point=FVector(300.,300.,0.);
        Shop.Id=2;Shop.Type=ESpot::Food;Shop.Point=FVector(1430.,300.,0.);
        Shop.Takeaway.Add({Shop.Point,90.f});
        Life.Bind(44273,MoveTemp(Staff),{Office,Shop},{},{});
    };
    FCommunity World;
    Bind(World);
    World.Advance(0.);
    for(int I:World.Active)
    {
        auto& C=World.People[I];
        C.Ties.Reset();C.Tired=12;C.Sociable=83;C.Patient=I==2?18:80;
        C.Interest=EInterest::Cooking;C.Cash=110;
    }
    World.Advance(49*60.);
    if(!TestTrue(TEXT("The first reservation exists during day planning"),
        World.People[0].Lunch.Place==2&&!World.People[1].Lunch.Place))return false;
    auto Buffer=Tests::Data(World);
    FMemoryReader Reader(Buffer);
    FCommunity Loaded;Loaded.Archive(Reader);
    if(!TestTrue(TEXT("Load partial table bookings"),!Reader.IsError()&&Reader.AtEnd()))return false;
    Bind(Loaded);
    World.Advance(880*60.);
    Loaded.Advance(880*60.);
    const auto& A=Loaded.People[0];
    const auto& B=Loaded.People[1];
    const auto& C=Loaded.People[2];
    if(!TestTrue(TEXT("Both customers attend and the impatient customer opts out"),
       A.Lunch.Paid&&B.Lunch.Paid&&!C.Lunch.Place))return false;
    TestTrue(TEXT("Only the necessary gap, including cleanup"),
        B.Lunch.Seat==A.Lunch.Seat&&B.Lunch.Arrive==A.Lunch.Leave+3&&
        B.Lunch.Out-A.Lunch.Out==A.Lunch.Leave-A.Lunch.Arrive+3);
    TestTrue(TEXT("Charge a single meal on actual arrival"),A.Cash==104&&B.Cash==104&&C.Cash==110);
    TestTrue(TEXT("Restore the exact same seat and settlement after loading"),
        Tests::Data(World)==Tests::Data(Loaded));
    return true;
}

// Indoor culling must agree with a full distance check at cell boundaries,
// including negative coordinates and vertically stacked floors.
IMPLEMENT_SIMPLE_AUTOMATION_TEST(FRidgeResidentInteriors,"Ridge.Neighbours.Interiors",
    EAutomationTestFlags::EditorContext|EAutomationTestFlags::EngineFilter)
bool FRidgeResidentInteriors::RunTest(const FString&)
{
    FRoomIndex Grid;
    TArray<FVector> Anchors;
    for(int Floor=-2;Floor<=9;++Floor)
    for(int X=-3;X<=4;++X)
    for(int Y=-1;Y<=2;++Y)
    for(double Delta:{-.01,.01})
    {
        const FVector Point(X*4400.+Delta,Y*4400.-Delta,Floor*500.+Delta);
        Grid.Add(Point,Anchors.Add(Point));
    }
    TArray<int> Expected,Actual;
    int Mismatches=0;
    for(const FVector& At:Anchors)
    for(bool Bed:{false,true})
    {
        const FVector Eye=At+FVector(Bed?2479.75:-4149.75,0,Bed?287.75:-449.75);
        const double Radius=Bed?2480.:4150.;
        const double Vertical=Bed?288.:450.;
        auto Inside=[&](int I)
        {
            const FVector& P=Anchors[I];
            return FVector::DistSquared2D(Eye,P)<Radius*Radius&&FMath::Abs(Eye.Z-P.Z)<Vertical;
        };
        Expected.Reset();Actual.Reset();
        for(int I=0;I<Anchors.Num();++I)if(Inside(I))Expected.Add(I);
        Grid.Nearby(Eye,[&](int I){if(Inside(I))Actual.Add(I);});
        Actual.Sort();
        Mismatches+=Expected.IsEmpty()||Actual!=Expected;
    }
    TestEqual(TEXT("No duplicate or missing room across floors"),Mismatches,0);
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FRidgeIslandSafetyWalk,"Ridge.Neighbours.RouteAfterDanger",
    EAutomationTestFlags::EditorContext|EAutomationTestFlags::EngineFilter)
bool FRidgeIslandSafetyWalk::RunTest(const FString&)
{
    FCommunity Life;
    Tests::Streets(Life);
    Life.Advance(0);
    const int Now=1338;
    Life.Advance(Now*60.);
    int I=Life.Index(502);
    if(!TestTrue(TEXT("Known owner"),Life.Alive(I)))return false;
    auto& C=Life.People[I];
    const int Key=Life.Key(I);
    C.Games=FBreak{4,0,1175,1210,1300,1360,true,false};
    C.Plan=-1;
    C.Cash=43;
    FVector Street=Life.Site(C.Home)->Point+FVector(3280,1850,0);
    FVisit V;
    TestTrue(TEXT("Paid visit on the way back"),Life.VisitAt(I,Now*60.,V)&&V.State==EPlaceState::Returning&&V.What==EActivity::Internet);
    Life.Damage(Key,56,false);
    Life.LeaveDanger(Key,Street,Now*60.+220.);
    Life.Disturb(Key);
    TestTrue(TEXT("Payment retained and trip interrupted"),C.Games.Paid&&C.Games.Cancelled&&C.Cash==43);
    const int Count=C.Past.FilterByPredicate([](const FMemory& M){return M.Event==EMemory::Alarm;}).Num();
    TestEqual(TEXT("One alarm, no extra memories per frame"),Count,1);
    TestTrue(TEXT("A bystander is not blamed"),C.LastPlayer<0);
    TestTrue(TEXT("Names the place when asked in ordinary conversation"),Life.Speak(I,1).Contains(Life.PlaceName(4)));
    if(!TestTrue(TEXT("Safety supersedes shift and leisure"),Life.VisitAt(I,Now*60.,V)&&
        V.What==EActivity::Recover&&V.From==C.Home&&V.Seat.Equals(Street,.1)&&V.Depart==Now+4))return false;
    const int Arrival=V.Arrive;
    TestTrue(TEXT("Arrive before sleep"),C.HomeAfter>=Arrival&&Arrival>Now+4);
    TestTrue(TEXT("Validate active exception"),Life.Validate());
    TestTrue(TEXT("Isolated save streams carry the same interrupted trip"),Tests::Data(Life)==Tests::PeriodicData(Life));
    TArray<int> Visible;
    Life.FindTravellers(Visible);
    TestEqual(TEXT("Only one walking identity"),Visible.FilterByPredicate([I](int J){return I==J;}).Num(),1);
    if(!TestTrue(TEXT("Reload of the exceptional route"),Tests::Reload(Life)))return false;
    TestTrue(TEXT("Physical departure survives reordered roster"),Life.VisitAt(Life.Index(Key),(Now+6)*60.,V)&&
        V.Seat.Equals(Street,.1)&&V.Arrive==Arrival&&V.What==EActivity::Recover);
    FCommunity Failed=Life;
    Failed.Damage(Key,100,false);
    TestTrue(TEXT("A dead person cannot continue the trip"),Failed.Retreats.IsEmpty()&&!Failed.VisitAt(Failed.Index(Key),(Now+6)*60.,V));
    Life.Advance((Arrival+1)*60.);
    TestTrue(TEXT("Expired routes cost nothing after a skip"),Life.Retreats.IsEmpty()&&!Life.Away(Key,(Arrival+1)*60.));
    TestEqual(TEXT("Never charge twice"),Life.People[Life.Index(Key)].Cash,43);
    TestTrue(TEXT("Return to ordinary save layout"),Tests::Data(Life)==Tests::ReferenceData(Life));
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FRidgeResidentApproaches,"Ridge.Neighbours.MeasuredTrip",
    EAutomationTestFlags::EditorContext|EAutomationTestFlags::EngineFilter)
bool FRidgeResidentApproaches::RunTest(const FString&)
{
    FCommunity Life;
    Tests::Streets(Life);
    Life.Advance(0);
    const int I=Life.Index(500);
    if(!TestTrue(TEXT("Commuter exists"),Life.Alive(I)))return false;
    auto& C=Life.People[I];
    auto& O=C.Origin;
    O.Begin=541;O.Duration=450;O.Weekend=4;
    O.FixedPost=true;O.HomePost=true;O.Transit=false;O.HomeWay=5;O.WorkWay=6;O.Skin=TEXT("W12");
    O.HomeCm=5500;O.WorkCm=4580;
    auto& A=Life.Places.FindChecked(C.Home);
    auto& B=Life.Places.FindChecked(C.Work);
    B.Point=A.Point+FVector(4300.,0.,0.);
    A.Roads.Add(C.Work,10350);
    Life.RebuildTravel();
    FVisit V;
    const int Prep=O.Begin-O.Journey-C.Preparing();
    TestEqual(TEXT("Stair and street time both count"),O.Journey,47);
    TestTrue(TEXT("Still home before preparing"),!Life.VisitAt(I,(Prep-1)*60.,V));
    TestTrue(TEXT("Two minutes to check the pass"),C.Preparing()==2&&Life.VisitAt(I,Prep*60.,V)&&
        V.Depart==Prep&&V.Arrive==O.Begin&&V.What==EActivity::Duty);
    TestTrue(TEXT("No home preparation on the return leg"),Life.VisitAt(I,(O.Begin+O.Duration)*60.,V)&&
        V.State==EPlaceState::Returning&&V.Arrive-V.Depart==O.Journey);
    C.Home=3;
    TestEqual(TEXT("Do not depart from an old bedroom"),C.Preparing(),0);
    return true;
}

// Both lunch and the desk occupy one address but different floors. The
// trip, hold and return must survive absence and reloading halfway through.
IMPLEMENT_SIMPLE_AUTOMATION_TEST(FRidgeLobbyLunch,"Ridge.Neighbours.LobbyLunch",
    EAutomationTestFlags::EditorContext|EAutomationTestFlags::EngineFilter)
bool FRidgeLobbyLunch::RunTest(const FString&)
{
    FOrigin O;
    O.Key=O.Persistent=12000;O.InitialCash=110;O.Trade=ETrade::Office;
    O.Home=2;O.Work=1;O.Begin=650;O.Duration=515;O.WorkCm=4350;
    FVenue Shop,House;
    Shop.Id=1;Shop.Type=ESpot::Work;Shop.Point=FVector(530.,140.,11.);
    Shop.LobbyBakery=true;Shop.FoyerCm=280;Shop.LunchCm=1530;
    const FVector Position=Shop.Point+FVector(101.,1075.,1.);
    Shop.Takeaway.Add({Position,30.f});
    House.Id=2;House.Type=ESpot::Housing;House.Point=FVector(1023.,622.,11.);
    auto Bind=[&](FCommunity& State)
    {
        State.Bind(44273,{O},{Shop,House},{},{});
    };
    FCommunity Life;
    Bind(Life);
    Life.Advance(0.);
    auto& C=Life.People[0];
    C.Ties.Reset();C.OnShift=true;C.Tired=19;C.Patient=68;C.Sociable=89;
    C.Interest=EInterest::Cooking;C.Cash=110;
    Life.Advance(81*60.);
    const FBreak B=C.Lunch;
    if(!TestTrue(TEXT("An eligible worker books a bakery at the same address"),
        B.Place==C.Work&&B.Seat==0&&!B.Paid))return false;
    TestEqual(TEXT("Time does not include going outside and back through the door"),B.Arrive-B.Out,13);
    FVisit V;
    Life.Advance((B.Out+4)*60.);
    TestTrue(TEXT("Downstairs, not at the counter yet"),
        Life.VisitAt(0,(B.Out+4)*60.,V)&&V.State==EPlaceState::Outward&&!V.Indoor&&
        C.Cash==110&&V.From==V.Place&&V.What==EActivity::Lunch);
    auto Bytes=Tests::Data(Life);
    FMemoryReader Reader(Bytes);
    FCommunity Restored;Restored.Archive(Reader);
    if(!TestTrue(TEXT("Resume while on the stairs"),!Reader.IsError()&&Reader.AtEnd()))return false;
    Bind(Restored);
    Restored.Advance(B.Arrive*60.);
    TestTrue(TEXT("The same serving position and only one charge"),
        Restored.People[0].Lunch.Paid&&Restored.People[0].Cash==104&&
        Restored.VisitAt(0,B.Arrive*60.,V)&&V.Indoor&&V.Seat.Equals(Position,.1));
    Restored.Advance((B.Leave+1)*60.);
    TestTrue(TEXT("Back upstairs after the meal"),
        Restored.VisitAt(0,(B.Leave+1)*60.,V)&&V.State==EPlaceState::Returning&&!V.Indoor);
    Restored.Advance(B.End*60.);
    Life.Advance(B.End*60.);
    TestTrue(TEXT("Skipping lunch and following it give the same person at work"),
        Restored.People[0].AtWork(B.End)&&!Restored.VisitAt(0,B.End*60.,V)&&
        Tests::Data(Restored)==Tests::Data(Life));
    return true;
}

// A long trip after overtime can run past the appointment it displaced.
// Restore at three points, including after the normal commute has ended.
IMPLEMENT_SIMPLE_AUTOMATION_TEST(FRidgeLateCommute,"Ridge.Neighbours.LateCommute",
    EAutomationTestFlags::EditorContext|EAutomationTestFlags::EngineFilter)
bool FRidgeLateCommute::RunTest(const FString&)
{
    FOrigin O;
    O.Key=O.Persistent=601;O.Home=11;O.Work=12;O.Begin=480;O.Duration=540;
    O.Trade=ETrade::Office;O.FixedPost=true;O.WorkCm=7000;O.HomeCm=8000;
    FVenue A,B;
    A.Id=11;A.Type=ESpot::Housing;A.Point=FVector(1100.,1100.,70.);
    B.Id=12;B.Type=ESpot::Work;B.Point=FVector(41700.,1100.,70.);
    auto Bind=[&](FCommunity& L){L.Bind(2800,{O},{A,B},{},{});};
    FCommunity Seed;
    Bind(Seed);
    Seed.Advance(955.*60.);
    auto& C=Seed.People[0];
    C.ExtraFrom=1020;C.ExtraTo=1133;C.LastExtra=0;
    const int Arrival=1133+C.Origin.Journey;
    if(!TestTrue(TEXT("Long route includes upstairs travel"),Arrival>1240))return false;
    for(int Snapshot:{1000,1140,1239})
    {
        Seed.Advance(Snapshot*60.);
        auto Buffer=Tests::Data(Seed);
        FCommunity L;
        FMemoryReader Load(Buffer);
        L.Archive(Load);
        if(!TestTrue(TEXT("Read overnight roster"),Load.AtEnd()&&!Load.IsError()))return false;
        Bind(L);
        TArray<int> Near;
        FVisit V;
        for(int N=FMath::Max(Snapshot,1133);N<Arrival;++N)
        {
            L.Advance(N*60.);
            L.FindTravellers(Near);
            if(!TestTrue(TEXT("Returned from late shift exactly once"),
                 Near.Num()==1&&Near[0]==0&&L.VisitAt(0,N*60.,V)&&V.Depart==1133&&
                 V.Arrive==Arrival&&V.State==EPlaceState::Returning&&V.What==EActivity::Duty))return false;
        }
        L.Advance(Arrival*60.);
        TestFalse(TEXT("Trip ends when the person gets home"),L.VisitAt(0,Arrival*60.,V));
    }
    return true;
}

// Workplaces agree on windows once, before play. The order used to load
// the flats and the day on which the player returns must not re-time them.
IMPLEMENT_SIMPLE_AUTOMATION_TEST(FRidgeLanding,"Ridge.Neighbours.Landing",
    EAutomationTestFlags::EditorContext|EAutomationTestFlags::EngineFilter)
bool FRidgeLanding::RunTest(const FString&)
{
    TArray<FOrigin> Team;
    for(int I=0;I<11;++I)
    {
        auto& O=Team.AddDefaulted_GetRef();
        O.Persistent=O.Key=610+31*I;
        O.Home=1;O.Work=2;O.Trade=ETrade::Office;O.FixedPost=true;
        O.Begin=480;O.Duration=540;O.WorkCm=4380;
        O.FlexStart=I==10?-1:480;
    }
    FVenue A,B;
    A.Id=1;A.Point=FVector(2230.,2200.,180.);
    B.Id=2;B.Point=FVector(7630.,5200.,220.);
    FCommunity Base,Reversed;
    Base.Bind(517,Team,{A,B},{},{});
    Base.RebuildTravel();
    Base.Advance(1440.*60.);
    TSet<int> Turns;
    for(int I=0;I<10;++I)
    {
        const auto& O=Base.People[I].Origin;
        Turns.Add(O.Begin);
        TestTrue(TEXT("Bounded flex-time with a full working day"),
            O.Begin>=465&&O.Begin<=495&&O.Duration==540);
    }
    TestEqual(TEXT("Separate starts from the same landing"),Turns.Num(),10);
    TestEqual(TEXT("Fixed shifts keep their opening time"),Base.People[10].Origin.Begin,480);
    auto Data=Tests::Data(Base);
    FMemoryReader Load(Data);
    Reversed.Archive(Load);
    if(!TestTrue(TEXT("Read flex-time snapshot"),Load.AtEnd()&&!Load.IsError()))return false;
    Algo::Reverse(Team);
    Reversed.Bind(517,Team,{B,A},{},{});
    Reversed.RebuildTravel();
    Reversed.RebuildTravel();
    for(int I=0;I<Team.Num();++I)
        TestEqual(TEXT("Repeatable roster on reload"),Reversed.People[I].Origin.Begin,Base.People[I].Origin.Begin);
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FRidgeStreetCommute,"Ridge.Neighbours.StreetCommute",
    EAutomationTestFlags::EditorContext|EAutomationTestFlags::EngineFilter)
bool FRidgeStreetCommute::RunTest(const FString&)
{
    FVenue Home,Office,Other;
    Home.Id=10002;Home.Type=ESpot::Housing;Home.Point=FVector(100.,100.,0.);
    Office.Id=12;Office.Type=ESpot::Work;Office.Point=FVector(8100.,100.,0.);
    Other.Id=34;Other.Type=ESpot::Housing;Other.Point=FVector(9900.,100.,0.);
    Home.StreetGrid=Office.StreetGrid=Other.StreetGrid=true;
    Home.Roads.Add(Office.Id,15728);
    Office.Roads.Add(Home.Id,15728);
    Office.Roads.Add(Other.Id,5200);
    Other.Roads.Add(Office.Id,5200);
    Other.EntranceWay=3;Other.EntranceCm=800;
    Office.EntranceWay=4;Office.EntranceCm=1200;
    FOrigin Worker;
    Worker.Persistent=Worker.Key=20056;Worker.Home=Home.Id;Worker.Work=Office.Id;
    Worker.Begin=480;Worker.Duration=540;Worker.Trade=ETrade::Office;
    Worker.FixedPost=true;Worker.OfficeEntrance=true;Worker.WorkWay=4;Worker.WorkCm=1200;
    Worker.FormerDoor=Office.Id;
    Worker.FormerRemoteHome=Other.Id;
    FCommunity Life;
    Life.Bind(517,{Worker},{Home,Office,Other},{},{});
    Life.RebuildTravel();
    const auto& Employee=Life.People[0];
    TestEqual(TEXT("Time includes the street detour and office lobby"),Employee.Origin.Journey,44);
    FVisit Trip;
    TestTrue(TEXT("Depart from the actual village address"),
        Life.VisitAt(0,436.*60.,Trip)&&Trip.What==EActivity::Duty&&Trip.From==Home.Id&&Trip.Place==Office.Id&&
        Trip.State==EPlaceState::Outward&&Trip.Depart==436&&Trip.Arrive==480);
    TestTrue(TEXT("Return over the same road after work"),
        Life.VisitAt(0,1020.*60.,Trip)&&Trip.State==EPlaceState::Returning&&Trip.Depart==1020&&Trip.Arrive==1064);
    for(int Moved:{-2,-1,2})
    {
        Life.People[0].Home=Moved==-1?Office.Id:Other.Id;
        Life.People[0].MovedDay=FMath::Max(-1,Moved);
        auto Data=Tests::Data(Life);
        FMemoryReader In(Data);
        FCommunity Reloaded;
        Reloaded.Archive(In);
        if(!TestTrue(TEXT("Read previous home"),In.AtEnd()&&!In.IsError()))return false;
        Reloaded.Bind(517,{Worker},{Other,Office,Home},{},{});
        Reloaded.RebuildTravel();
        TestEqual(TEXT("Replace placeholder address, keep a real move"),Reloaded.People[0].Home,Moved<0?Home.Id:Other.Id);
        TestEqual(TEXT("Use the entrance at the current home"),Reloaded.People[0].Origin.Journey,Moved<0?44:19);
    }
    // The move can happen during a live session, before the new street
    // and its measured length are available. Only this traveller is reindexed.
    Life.RefreshJourney(0);
    TestEqual(TEXT("Shorter route after a move"),Employee.Origin.Journey,19);
    TestFalse(TEXT("Retire the old departure"),Life.Trips[436/30].Contains(0));
    Life.Places.FindChecked(Other.Id).Roads.Add(Office.Id,17600);
    Life.RefreshJourney(0);
    Life.RefreshJourney(0);
    TestEqual(TEXT("Rebudget after connecting the new street"),Employee.Origin.Journey,50);
    TestTrue(TEXT("No duplicate commuter after indexing again"),
        Life.Trips[430/30].Num()==1&&Life.Trips[430/30][0]==0);
    TestTrue(TEXT("Start from the new address before reloading"),
        Life.VisitAt(0,430.*60.,Trip)&&Trip.From==Other.Id&&Trip.Depart==430&&Trip.Arrive==480);
    TArray<FOrigin> Tenants;
    for(int Tenant=0;Tenant<14;++Tenant)
    {
        FOrigin& Local=Tenants.Add_GetRef(Worker);
        Local.Key=Local.Persistent=24000+Tenant;
        Local.HomePost=true;Local.OfficeEntrance=false;Local.Trade=ETrade::Student;
        Local.Home=Other.Id;Local.HomeCm=Other.EntranceCm;
        Local.WorkWay=INDEX_NONE;Local.FlexStart=480;
    }
    FCommunity Block;
    Block.Bind(517,Tenants,{Other,Office},{},{});
    Block.RebuildTravel();
    TSet<int> Departures;
    for(const auto& Local:Block.People)
    {
        TestEqual(TEXT("Apartment and office share the same street distance"),Local.Origin.Journey,19);
        TestEqual(TEXT("No indoor preparation at a public crossing"),Local.Preparing(),0);
        TestTrue(TEXT("Keep the school timetable within a quarter hour"),FMath::Abs(Local.Origin.Begin-480)<=15);
        Departures.Add(Local.Origin.Begin-Local.Origin.Journey);
    }
    TestEqual(TEXT("No simultaneous exits with enough open minutes"),Departures.Num(),Tenants.Num());
    return true;
}

// Office doors without measured stair paths still have morning and evening traffic.
IMPLEMENT_SIMPLE_AUTOMATION_TEST(FRidgeOfficeDoor,"Ridge.Neighbours.OfficeDoor",
    EAutomationTestFlags::EditorContext|EAutomationTestFlags::EngineFilter)
bool FRidgeOfficeDoor::RunTest(const FString&)
{
    TArray<FOrigin> Staff;
    for(int N=0;N<26;++N)
    {
        auto& O=Staff.AddDefaulted_GetRef();
        O.Key=O.Persistent=20000+N*31;
        O.Trade=ETrade::Office;O.FixedPost=true;O.Home=11;O.Work=12;
        O.Begin=480;O.FlexStart=N==24?-1:480;O.Duration=540;O.Transit=N==25;
        O.OfficeEntrance=true;
    }
    FVenue A,B;
    A.Id=11;A.Type=ESpot::Housing;A.Point=FVector(100.,100.,0.);
    B.Id=12;B.Type=ESpot::Work;B.Point=FVector(8100.,100.,0.);
    FCommunity Life;
    Life.Bind(517,Staff,{A,B},{},{});
    Life.RebuildTravel();
    TSet<int> Arrivals,Departures;
    for(int N=0;N<24;++N)
    {
        const auto& O=Life.People[N].Origin;
        Arrivals.Add(O.Begin);Departures.Add(O.Begin+O.Duration);
        TestTrue(TEXT("Individual shift with unchanged hours"),O.Duration==540&&O.Journey>0&&FMath::Abs(O.Begin-480)<=60);
    }
    TestEqual(TEXT("Separate arrivals"),Arrivals.Num(),24);
    TestEqual(TEXT("Separate returns"),Departures.Num(),24);
    TestEqual(TEXT("Fixed service unchanged"),Life.People[24].Origin.Begin,480);
    TestEqual(TEXT("Driver follows car timetable"),Life.People[25].Origin.Begin,480);
    Staff.Reset();
    for(int N=0;N<251;++N)
    {
        auto& O=Staff.AddDefaulted_GetRef();
        O.Key=O.Persistent=21000+N;
        O.Trade=ETrade::Office;O.FixedPost=true;O.Home=11;O.Work=12;
        O.Begin=O.FlexStart=420+60*(N%3);
        O.Duration=1080+60*(N%4)-O.Begin;
        O.OfficeEntrance=true;O.WorkCm=350;
    }
    FCommunity Tower;
    Tower.Bind(517,Staff,{A,B},{},{});
    Tower.RebuildTravel();
    TMap<int,int> Morning,Evening;
    int Peak=0;
    TArray<int> Times;
    for(const auto& Person:Tower.People)
    {
        const auto& O=Person.Origin;
        Times.Add(O.Begin);
        Peak=FMath::Max(Peak,++Morning.FindOrAdd(O.Begin));
        Peak=FMath::Max(Peak,++Evening.FindOrAdd(O.Begin+O.Duration));
    }
    TestTrue(TEXT("Tower spreads arrivals and departures"),Peak<=2);
    auto Bytes=Tests::Data(Tower);
    FMemoryReader Reader(Bytes);
    FCommunity Loaded;
    Loaded.Archive(Reader);
    if(!TestTrue(TEXT("Read tower roster"),Reader.AtEnd()&&!Reader.IsError()))return false;
    Algo::Reverse(Staff);
    Loaded.Bind(517,Staff,{B,A},{},{});
    Loaded.RebuildTravel();
    for(int N=0;N<Times.Num();++N)
        TestEqual(TEXT("Same door appointment after reload"),Loaded.People[N].Origin.Begin,Times[N]);
    return true;
}

// An apology, a borrowed favour and a home visit have different rules
// from hiring a second pair of hands. Exercise both missed and kept plans.
IMPLEMENT_SIMPLE_AUTOMATION_TEST(FRidgePersonalCommitment,"Ridge.Neighbours.PersonalCommitment",
    EAutomationTestFlags::EditorContext|EAutomationTestFlags::EngineFilter)
bool FRidgePersonalCommitment::RunTest(const FString&)
{
    FCommunity Fixture;
    Tests::Streets(Fixture);
    Fixture.Advance(0);
    const int Host=Fixture.Active[0];
    auto& H=Fixture.People[Host];
    H.Origin.Weekend=0;
    H.Loyal=98;H.Patient=86;H.OnShift=false;
    for(auto& T:H.Ties)
    {
        T.LastAsked=-10;T.CoolUntil=-1;
        T.Owed=0;T.Broken=0;T.Grudge=false;
        auto& G=Fixture.People[T.Other];
        G.Sociable=90;G.Loyal=90;G.Tired=0;G.OnShift=false;
        G.Origin.Weekend=0;
        auto& R=*G.Tie(Host);
        R.Affinity=90;R.Faith=90;R.Broken=0;R.Owed=0;
        R.CoolUntil=-1;R.Grudge=false;
    }
    const int Guest=H.Ties[0].Other;
    H.Tie(Guest)->Broken=1;
    FCommunity Refusal=Fixture;
    Refusal.People[Guest].Hurt=67;
    Refusal.Advance(6.*60.);
    const auto& Wait=Refusal.People[Host];
    TestTrue(TEXT("Keep an apology addressed to the injured friend"),
        Wait.RetryFriend==Guest&&Wait.RetryWhat==EActivity::MakePeace&&Wait.RetryDay==1);
    TestFalse(TEXT("Nobody can accept an apology on their behalf"),
        Refusal.Plans.ContainsByPredicate([&](const FPlan& P)
           {return P.Host==Host&&P.What==EActivity::MakePeace&&P.Guest!=Guest;}));
    FCommunity Visit=Fixture;
    auto& A=*Visit.People[Host].Tie(Guest);
    auto& B=*Visit.People[Guest].Tie(Host);
    A.Broken=0;A.Owed=1;B.Owed=-1;
    Visit.Advance(50.*60.);
    const auto* Plan=Visit.Booking(Host);
    if(!TestTrue(TEXT("Plan to repay at the friend's home"),
        Plan&&Plan->Host==Host&&Plan->Guest==Guest&&Plan->Place==Visit.People[Guest].Home&&
        Plan->What==EActivity::Visit&&Plan->Why==EReason::Owes))return false;
    const int Done=Plan->Finish();
    Visit.Advance(double(Done-1)*60.);
    TestTrue(TEXT("Calling ahead does not settle a favour"),A.Owed==1&&B.Owed==-1);
    Visit.Advance(double(Done)*60.);
    TestTrue(TEXT("A kept visit settles one favour in both memories"),
        A.Owed==0&&B.Owed==0&&Visit.Booking(Host)->Result==EOutcome::Kept);
    Fixture.People[Guest].RetryWhat=EActivity::MakePeace;
    Fixture.People[Guest].RetryFriend=Host;
    Fixture.People[Guest].RetryDay=2;
    Fixture.Advance(1439.*60.);
    TestTrue(TEXT("Calling first cancels the same apology in the other direction"),
        Fixture.People[Guest].RetryDay<0&&Fixture.People[Guest].RetryFriend<0);
    const auto* Heard=Fixture.Booking(Host);
    TestTrue(TEXT("The apology reached the correct person"),
        Heard&&Heard->Host==Host&&Heard->Guest==Guest&&Heard->Result==EOutcome::Reconciled&&
        Fixture.People[Host].Tie(Guest)->Repairs==1&&Fixture.People[Host].Tie(Guest)->Broken==0);
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FRidgeVisits,"Ridge.Neighbours.VisitAddress",
    EAutomationTestFlags::EditorContext|EAutomationTestFlags::EngineFilter)
bool FRidgeVisits::RunTest(const FString&)
{
    FCommunity Local;
    Tests::Streets(Local,false,6);
    Local.Advance(0);
    int Changed=0,Visits=0,Resolved=0,Errors=0,Offers=0;
    for(int D=0;D<14;++D)
    {
        Local.Advance((D*Day+1439)*60.);
        for(const auto& P:Local.Plans)
        {
            if(P.Guest<0)continue;
            if(P.What==EActivity::MakePeace)
            {
                Errors+=P.Guest!=P.Invited;
                Resolved+=P.Result==EOutcome::Reconciled;
            }
            if(P.What==EActivity::Visit)
            {
                ++Visits;
                Changed+=P.Guest!=P.Invited;
                if(P.Need!=ENeed::FareMoney)
                    Errors+=P.Place!=Local.People[P.Guest].Home;
                else Errors+=P.Place!=Local.People[P.Host].Home;
            }
            Offers+=P.What!=EActivity::Visit&&P.Guest!=P.Invited;
        }
    }
    AddInfo(FString::Printf(TEXT("Visits %d, new addresses %d, apologies %d, other replacements %d"),
        Visits,Changed,Resolved,Offers));
    TestTrue(TEXT("Exercise visits, personal apologies and ordinary replacements"),
        Visits>0&&Resolved>0&&Offers>0);
    TestEqual(TEXT("No redirected reconciliation or stale visitor address"),Errors,0);
    return true;
}

}
// Everybody has a plan for the day which fits around work and sleep, and gives
// the same answer after a reload.
IMPLEMENT_SIMPLE_AUTOMATION_TEST(FRidgeDailyPlan,"Ridge.Neighbours.DailyPlan",
    EAutomationTestFlags::EditorContext|EAutomationTestFlags::EngineFilter)
bool FRidgeDailyPlan::RunTest(const FString&)
{
    using namespace Neighbours;
    FCommunity Life;
    Tests::Streets(Life);
    Life.Advance(0.);
    int Conflicts=0,Jumps=0,Trips=0,Moved=0;
    TSet<EActivity> Kinds;
    TSet<EHomeLife> Homes;
    TSet<int> Ids;
    for(int I:Life.Active){Conflicts+=Ids.Contains(Life.People[I].Persistent);Ids.Add(Life.People[I].Persistent);}
    const int Population=Life.Active.Num();
    TArray<FVisit> Before;Before.SetNum(Life.People.Num());
    for(int At=1;At<Day*7;++At)
    {
        Life.Advance(At*60.);
        for(int I:Life.Active)
        {
            const auto& C=Life.People[I];
            FVisit Now;
            const bool Out=Life.VisitAt(I,At*60.,Now);
            const bool Free=Out&&int(Now.What)>=int(EActivity::Exercise);
            if(Free)
            {
                FRestPeriod Rest;
                Kinds.Add(Now.What);++Trips;
                Conflicts+=C.AtWork(At)||Life.RestAt(I,At*60.,Rest)||!Life.Site(Now.Place);
                // A stay follows the walk there, and is followed by the walk home.
                const auto& Old=Before[I];
                const bool Same=Old.What==Now.What&&Old.Place==Now.Place;
                if(Now.State==EPlaceState::Waiting)Jumps+=!Same;
                if(Now.State==EPlaceState::Returning)Jumps+=!Same;
            }
            else if(!Out&&At%13==0&&!C.AtWork(At))Homes.Add(Life.HomeLife(I,At*60.));
            Before[I]=Out?Now:FVisit{};
        }
        if(At==Day+611||At==4*Day+1105)
        {
            TArray<FFreeTime> Plans;
            for(int I:Life.Active)for(const auto& F:Life.People[I].Free)Plans.Add(F);
            if(!Tests::Reload(Life)){AddError(TEXT("Reload failed"));return false;}
            int K=0;
            for(int I:Life.Active)for(const auto& F:Life.People[I].Free)
            {Moved+=Plans[K].Place!=F.Place||Plans[K].Out!=F.Out||Plans[K].End!=F.End;++K;}
        }
    }
    AddInfo(FString::Printf(TEXT("DAILY people=%d minutes=%d kinds=%d home=%d jumps=%d moved=%d"),
        Population,Trips,Kinds.Num(),Homes.Num(),Jumps,Moved));
    TestEqual(TEXT("Fixed population"),Life.Active.Num(),Population);
    TestEqual(TEXT("No overlap with work or sleep, unique IDs"),Conflicts,0);
    TestEqual(TEXT("Nobody arrives or leaves without the walk"),Jumps,0);
    TestTrue(TEXT("Free time is used"),Trips>Population*20&&Kinds.Num()>=3);
    TestTrue(TEXT("Home life varies"),Homes.Num()>=7);
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FRidgeStreetYield,"Ridge.Neighbours.StreetYield",
    EAutomationTestFlags::EditorContext|EAutomationTestFlags::EngineFilter)
bool FRidgeStreetYield::RunTest(const FString&)
{
    using namespace StreetYield;
    TMap<int,int> Waits;
    // Four cars round a junction, two more queueing behind one of them.
    Waits.Add(12,7);Waits.Add(7,30);Waits.Add(30,19);Waits.Add(19,12);
    Waits.Add(41,19);Waits.Add(42,41);
    for(int Round=0;Round<8;++Round)
    {
        int Leaders=0;
        for(int Car:{12,7,30,19,41,42})Leaders+=Leader(Car,Waits,Round)==Car;
        TestEqual(TEXT("Exactly one car of a closed loop goes"),Leaders,1);
        for(int Car:{41,42})TestNotEqual(TEXT("The queue behind does not jump in"),Leader(Car,Waits,Round),Car);
    }
    TSet<int> Turns;
    for(int Round=0;Round<4;++Round)Turns.Add(Leader(12,Waits,Round));
    TestEqual(TEXT("Everybody gets a turn"),Turns.Num(),4);
    Waits.Remove(7);
    TestEqual(TEXT("An open queue has no deadlock"),Leader(42,Waits),int(INDEX_NONE));
    // Head-on in a lane, both stopped.
    TMap<int,int> Pair;Pair.Add(3,9);Pair.Add(9,3);
    TestTrue(TEXT("Head-on pair resolved"),Leader(3,Pair)==Leader(9,Pair)&&Leader(3,Pair)>=0);
    double Side[2];
    Sides(40.,99.,Side);
    TestTrue(TEXT("Shorter side first and both clear"),FMath::Abs(Side[0])<FMath::Abs(Side[1])&&
        FMath::Abs(Side[0]-40.)>=99.+117.&&FMath::Abs(Side[1]-40.)>=99.+117.);
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FRidgeRemains,"Ridge.Neighbours.Remains",
    EAutomationTestFlags::EditorContext|EAutomationTestFlags::EngineFilter)
bool FRidgeRemains::RunTest(const FString&)
{
    TMap<int,FResidentRemains> Saved,Loaded;
    auto& Body=Saved.Add(20017);
    Body.Slot=20017;Body.Art=13;Body.Feet=FVector(1200,-430,88);Body.Facing=71.f;Body.Skin=TEXT("W11c");Body.At=5120.;
    TArray<uint8> Bytes;
    FMemoryWriter Out(Bytes);Out<<Saved;
    FMemoryReader In(Bytes);In<<Loaded;
    const auto* Found=Loaded.Find(20017);
    TestTrue(TEXT("A body keeps its place across a save"),Found&&In.AtEnd()&&Found->Feet==Body.Feet&&
        Found->Skin==Body.Skin&&Found->At==Body.At&&Found->Facing==Body.Facing);
    FLanwan Life;
    TestTrue(TEXT("The dead stay for a full island day"),Life.BodyDuration(20017)>=86400.);
    Life.World.Converted.Add(20017);
    TestTrue(TEXT("Somebody infected lies still before rising"),Life.BodyDuration(20017)>=480.);
    return true;
}

#endif
