#include "ShoreLife.h"
#include "CharacterRange.h"

namespace Isles
{
    void FWalkPose::Locate(const FFootway& Way,double Metres,bool Inbound)
    {
        Track=&Way;
        Distance=FMath::Clamp(Metres,0.,Way.Path.Length());
        Way.At(Distance,Inbound,Feet,Heading);
        Inside=Way.Interior()||(Way.Cellar!=0&&Distance+1.76<Way.Hinge);
        const double Reach=Speed>1.5?3.38:2.48;
        Door=Way.Cellar&&!Way.Interior()&&FMath::Abs(Distance-Way.Hinge)<Reach?
            Way.Cellar:Way.NearbyDoor(Distance,Speed>.01?Reach:1.145);
    }

    void FRouteRecovery::Sample(FWalkPose& Pose,double DeltaSeconds,bool Paused,bool Reset)
    {
        // The world clock continues during an alarm. Once it clears, run
        // along the original path, including turns and doors, until the
        // rendered pedestrian has caught up with the scheduled position.
        if(Reset||!Pose.Track||Track!=Pose.Track)
        {
            Track=Pose.Track;
            Distance=Pose.Distance;
            Delayed=false;
        }
        if(!Track)return;
        if(Paused)Delayed=true;
        if(Delayed)
        {
            const double Gap=Pose.Distance-Distance;
            constexpr double Pace=3.26;
            const double Step=Paused?0.:FMath::Max(0.,DeltaSeconds)*Pace;
            if(Paused||FMath::Abs(Gap)>Step)
            {
                Distance+=FMath::Clamp(Gap,-Step,Step);
                Pose.Speed=Paused?0.:Pace;
                Pose.Clip=Paused?ResidentPose::Cover:ResidentPose::Run;
                Pose.Locate(*Track,Distance,Gap<0.);
                return;
            }
            Delayed=false;
        }
        Distance=Pose.Distance;
    }

    namespace Neighbourhood
    {
        // The simulation clock advances 24 seconds per real second. Travel
        // times below are in that clock, including while the visitor sleeps.
        constexpr double DayLength=86400.;
        constexpr double Stroll=1.27/24.;
        constexpr double Hurry=2.73/24.;
        constexpr double Escort=1.31/24.;
        constexpr int32 HomeRoute=3100000;
        constexpr int32 CellKeys=3700000;
        constexpr FSiteRule Files[]={
            {},
            {0,TEXT("片库失窃"),TEXT("资料员发现有人拿走了馆藏胶片"),TEXT("巡警正在核对片盒上的馆藏编号"),TEXT("胶片已交还资料室"),0.},
            {4,TEXT("山下店铺报损"),TEXT("有人砸坏了店门"),TEXT("木匠正在检修受损的门"),TEXT("店门已修好，店员恢复营业"),2700.},
            {0,TEXT("旧货争议"),TEXT("摊前有人认出了自己的失物"),TEXT("民警正在核对旧货来源"),TEXT("失主已领回物品"),0.},
            {1,TEXT("商户遭勒索"),TEXT("有人威胁商户，店员提前打烊"),TEXT("警方正在收集街坊的证词"),TEXT("涉事人员已被带走，商户恢复营业"),3600.},
            {0,TEXT("码头失窃"),TEXT("码头工人正在呼救"),TEXT("巡警正在核对货物清单"),TEXT("物主到警务点领回了货物"),0.}
        };

        uint32 Shuffle(uint32 Key)
        {
            Key=Key*196314165u+907633515u;
            return Key^(Key>>13)^(Key<<7);
        }

        const FFootway* ExitFor(const FDirectory& Atlas,int32 Cell)
        {
            if(const int32* Lane=Atlas.ExitsToShops.Find(Cell))return Atlas.Footways.Find(*Lane);
            return nullptr;
        }

        // Select a route that ends at this shop. If there is no branch,
        // the responding patrol starts at the end of the same approach,
        // on the public side of the basement door.
        bool SameWalk(const FFootway& Way,const FFootway* Approach)
        {
            return !Approach||Approach==&Way;
        }
        double PatrolStart(const FFootway& Way,const FFootway* Approach)
        {
            return SameWalk(Way,Approach)?Way.Threshold:0.;
        }
        double PatrolDistance(const FFootway& Way,const FFootway* Approach)
        {
            const double Total=Approach?Approach->Path.Length():Way.Path.Length();
            return FMath::Max(0.,Total-PatrolStart(Way,Approach)-2.27);
        }

        bool CanMeet(const FDirectory& Atlas,const FChronicle& History,int32 Cell,double Begins,const FFootway& Way)
        {
            if(!Way.Cellar||Way.Path.Length()<Way.Threshold+3.22)return false;
            const FSite* Target=Atlas.Find(Way.To);
            const FSite* Hazard=Atlas.Find(History.Emergency);
            if(!Target||(Hazard&&Hazard->Ward==Way.Ward))return false;
            const double AtDoor=Begins+Way.Path.Length()/Stroll;
            if(!Target->Open(AtDoor)||History.Closed.FindRef(Target->Code)>AtDoor)return false;
            for(const int32 Part:{0,1,2})
            {
                const auto* Local=History.Locals.Find(LocalNumber(Cell,Part));
                if(Local&&(Local->HP<=0||Local->ReturnAt>Begins))return false;
            }
            return true;
        }

        FLocalState& Local(FChronicle& History,int32 Id,int32 Home,int32 Office,int32 Group,int32 Pattern)
        {
            auto& Resident=History.Locals.FindOrAdd(Id);
            if(!Resident.ID)
            {
                Resident.ID=Id;
                Resident.Home=Home;
                Resident.Employment=Office;
                Resident.Crew=Group;
                Resident.Routine=Pattern;
                Resident.Sidearm=-1;
                Resident.GuardArm=-1;
                if(Group==1)
                {
                    Resident.Sidearm=1+Pattern%2;
                    if(Pattern%3==0)Resident.GuardArm=4+(Pattern/2)%2;
                }
                if(Group==4)
                {
                    Resident.Sidearm=Pattern%2;
                    if(Pattern%3==0)Resident.GuardArm=4;
                }
            }
            return Resident;
        }
    }

    const FSiteRule& RuleFor(int32 Cell)
    {
        return Neighbourhood::Files[Cell>=1&&Cell<=5?Cell:0];
    }

    int32 LocalNumber(int32 Cell,int32 Part)
    {
        return Neighbourhood::CellKeys+100*Cell+Part;
    }

    int32 ResidentOutfit(int32 Key,const FLocalState& Person,EStreetRole Role)
    {
        const uint32 Salt=Neighbourhood::Shuffle(uint32(Key));
        if(Role==EStreetRole::Artisan)
        {
            constexpr int32 Tailors[]={4,19,3,18,20,16};
            constexpr int32 Welders[]={3,5,4,6,20};
            return Person.Employment>=613700?Welders[Salt%UE_ARRAY_COUNT(Welders)]:
                Tailors[Salt%UE_ARRAY_COUNT(Tailors)];
        }
        if(Role==EStreetRole::Custodian)return 5+int32(Salt%2u);
        if(Role==EStreetRole::Patrol)return 7+int32(Salt%6u);
        // The witness and the visitor meet face to face at one shop. Keep
        // each identity across the staircase, the report and the escort.
        // Leave the beach rigs out of the mine and the salt workshop.
        if(Role==EStreetRole::Witness)
        {
            constexpr int32 Witnesses[]={18,4,19,20,16};
            return Witnesses[FMath::Clamp((Key-Neighbourhood::CellKeys)/100-1,0,4)];
        }
        if(Role==EStreetRole::Visitor)
        {
            constexpr int32 Callers[]={20,17,5,3,18};
            return Callers[FMath::Clamp((Key-Neighbourhood::CellKeys)/100-1,0,4)];
        }
        if(Person.Crew==1)return 3+int32(Salt%2u);
        if(Person.Crew==4)return (Salt%3u==0)?19:16+int32(Salt%2u);
        constexpr int32 Clothing[]={16,18,4,17,20,19,18,16,3,20,17,19};
        return Clothing[Salt%uint32(UE_ARRAY_COUNT(Clothing))];
    }

    double PlannedTrip(int32 Day,int32 Cell,int32 Seed)
    {
        if(Cell<=0||Cell>5||Day<0)return -1.;
        // Never more than two incidents on one day, at least two full
        // recovery days per site. The salt market meets on Saturdays.
        constexpr uint32 Calendar[]={0x11u,0x02u,0x08u,0x01u,0x12u,0x0cu,0u};
        if((Calendar[Day%7]&(1u<<(Cell-1)))==0u)return -1.;
        const uint32 R=Neighbourhood::Shuffle(uint32(Seed)^uint32(Day)*0xa6daf37u^uint32(Cell)*21590629u);
        if((R%100u)>=79u)return -1.;
        const int32 Minutes=(Cell==5?542:Cell==4?802:619)+int32((R>>7)%142u);
        return Day*Neighbourhood::DayLength+60.*Minutes;
    }

    const FFootway* Relief(const FDirectory& Atlas,const FFootway& Way)
    {
        const FFootway* Best=nullptr;
        double Rank=0.;
        int32 Number=0;
        for(const auto& Pair:Atlas.Footways)
        {
            const FFootway& Test=Pair.Value;
            if(Test.Cellar||Test.SideStreet()||Test.To!=Way.To||Test.Path.Length()<9.)continue;
            const double Gap=FMath::Abs(Test.Path.Length()-55.);
            if(!Best||Gap<Rank||(Gap==Rank&&Pair.Key<Number))
            {
                Rank=Gap;
                Best=&Test;
                Number=Pair.Key;
            }
        }
        return Best?Best:&Way;
    }

    FCaseTime DateCase(const FReport& CaseFile,const FFootway& Way,const FFootway* Approach)
    {
        using namespace Neighbourhood;
        FCaseTime Marks;
        Marks.Trouble=CaseFile.Start+Way.Path.Length()/Stroll;
        Marks.Notice=CaseFile.Called?FMath::Max(Marks.Trouble,CaseFile.Next):Marks.Trouble+258.;
        Marks.Arrival=Marks.Notice+67.;
        const double Metres=PatrolDistance(Way,Approach);
        Marks.Interview=Marks.Arrival+Metres/Hurry;
        Marks.Arrest=Marks.Interview+384.;
        Marks.Return=Marks.Arrest+Metres/Escort;
        Marks.Fixed=Marks.Return+FMath::Max(337.,RuleFor(Way.Cellar).Shut);
        return Marks;
    }
}

namespace Isles
{
    namespace Neighbourhood
    {
        void CloseFor(FChronicle& History,const FFootway& Way,FReport& Enquiry,const FCaseTime& Dates)
        {
            if(RuleFor(Way.Cellar).Shut<=0.)return;
            double& Until=History.Closed.FindOrAdd(Way.To);
            // Rescheduling an early call may shorten our own repair. A
            // longer closure due to a different event is not ours to end.
            if(Until<=Dates.Fixed||FMath::IsNearlyEqual(Until,Enquiry.Recovery,.01))Until=Dates.Fixed;
        }

        void ContinueCase(FChronicle& History,const FFootway& Way,const FFootway* Response,double Now,FReport& File)
        {
            using E=EEnquiry;
            if(File.Stage==int32(E::Cancelled)||File.Stage==int32(E::Resolved))return;
            const FCaseTime Dates=DateCase(File,Way,Response);
            if(Now<Dates.Trouble)
            {
                const FLocalState* Walker=History.Locals.Find(File.Member);
                if((Walker&&(Walker->ReturnAt>Now||Walker->HP<=0))||History.Closed.FindRef(Way.To)>Dates.Trouble)
                {
                    File.Stage=int32(E::Cancelled);
                    return;
                }
                File.Stage=int32(E::OnWay);
                return;
            }
            if(Now>=Dates.Notice&&!File.Called)
            {
                File.Called=true;
                File.Next=Dates.Notice;
            }
            if(Now<Dates.Fixed)CloseFor(History,Way,File,Dates);
            File.Recovery=Dates.Fixed;
            if(Now<Dates.Notice)File.Stage=int32(E::Incident);
            else if(Now<Dates.Arrival)File.Stage=int32(E::Reported);
            else if(Now<Dates.Interview)File.Stage=int32(E::Responding);
            else if(Now<Dates.Arrest)File.Stage=int32(E::Interview);
            else if(Now<Dates.Return)File.Stage=int32(E::Detained);
            else
            {
                File.Stage=int32(Now<Dates.Fixed?E::Clearing:E::Resolved);
                if(auto* Resident=History.Locals.Find(File.Member))
                {
                    Resident->ReturnAt=FMath::Max(Resident->ReturnAt,Dates.Return+1.17*DayLength);
                    if(!FShoreConflict::InCare(*Resident))Resident->State=8;
                }
                if(Now>=Dates.Fixed&&History.Closed.FindRef(Way.To)<=Now)History.Closed.Remove(Way.To);
            }
        }

        void Advance(const FDirectory& Atlas,FChronicle& Journal,double Clock,int32 Seed)
        {
            if(!FMath::IsFinite(Clock)||Clock<0.)return;
            const int32 Day=FMath::FloorToInt(Clock/DayLength);
            // The most recent event and detention fit in this history
            // window. Revisiting the same clock instant is idempotent.
            const int32 First=FMath::Max(FMath::Max(0,Day-2),
                Journal.CheckAt>0.?FMath::FloorToInt(FMath::Min(Journal.CheckAt,Clock)/DayLength):Day);
            for(int32 Cell=1;Cell<=5;++Cell)
            {
                const FFootway* Way=ExitFor(Atlas,Cell);
                if(!Way)continue;
                const FFootway* Response=Relief(Atlas,*Way);
                const int32 Actor=LocalNumber(Cell,0);
                Local(Journal,Actor,Way->From,Way->To,RuleFor(Cell).Group,Cell*7);
                const int32 Other=LocalNumber(Cell,1);
                const int32 Police=LocalNumber(Cell,2);
                Local(Journal,Other,Response->From,Way->To,0,Cell*17);
                Local(Journal,Police,Response->From,Way->To,0,Cell*29);
                auto* Previous=Journal.Reports.Find(Cell);
                if(Previous)ContinueCase(Journal,*Way,Response,Clock,*Previous);
                for(int32 D=First;D<=Day;++D)
                {
                    const double Start=PlannedTrip(D,Cell,Seed);
                    if(Start<0.||Start>Clock||Start<=Journal.CheckAt)continue;
                    if(Previous&&Start-Previous->Start<2.*DayLength)continue;
                    if(!CanMeet(Atlas,Journal,Cell,Start,*Way))continue;
                    FReport Record;
                    Record.Member=Actor;
                    Record.Witness=Other;
                    Record.Responding=Police;
                    Record.Start=Start;
                    Record.Stage=int32(EEnquiry::OnWay);
                    Record.Next=DateCase(Record,*Way,Response).Notice;
                    Journal.Completed.Remove(3800000+Cell);
                    Previous=&Journal.Reports.Add(Cell,Record);
                    ContinueCase(Journal,*Way,Response,Clock,*Previous);
                }
            }
            Journal.CheckAt=Clock;
        }
    }

    bool Telephone(FChronicle& Records,const FDirectory& Atlas,int32 Cell,double When,bool FromVisitor)
    {
        FReport* Report=Records.Reports.Find(Cell);
        const auto* Way=Neighbourhood::ExitFor(Atlas,Cell);
        if(!Report||!Way||Report->Called||Report->Stage!=int32(EEnquiry::Incident))return false;
        const FFootway* Officer=Relief(Atlas,*Way);
        const FCaseTime Dates=DateCase(*Report,*Way,Officer);
        if(!FMath::IsFinite(When)||When<Dates.Trouble||When>=Dates.Notice)return false;
        Report->Called=true;
        Report->Next=When;
        if(FromVisitor)Records.Completed.Add(3800000+Cell);
        Neighbourhood::ContinueCase(Records,*Way,Officer,When,*Report);
        return true;
    }

    bool Assist(FChronicle& Records,const FDirectory& Atlas,int32 Cell,double When)
    {
        FReport* Report=Records.Reports.Find(Cell);
        const FFootway* Way=Neighbourhood::ExitFor(Atlas,Cell);
        if(!Report||!Way||!Report->Called||Report->Compensated||
            Report->Stage<int32(EEnquiry::Interview)||Report->Stage>=int32(EEnquiry::Resolved))return false;
        const FCaseTime Dates=DateCase(*Report,*Way,Relief(Atlas,*Way));
        if(!FMath::IsFinite(When)||When<Dates.Interview||When>=Dates.Fixed)return false;
        Report->Compensated=true;
        return true;
    }
}

namespace Isles::Neighbourhood
{
    struct FWalkContext
    {
        FChronicle& Journal;
        const FVector& Observer;
        TMap<int32,FWalkPose>& Active;
        double Time;

        void Place(int32 Key,EStreetRole Role,const FFootway& Way,double Position,bool Inbound,
                   int32 Activity,double Velocity=0.,bool Drawn=false,double Turn=0.) const
        {
            FLocalState* Person=Journal.Locals.Find(Key);
            if(!Person||Person->HP<=0||Person->ReturnAt>Time)return;
            FWalkPose Pose;
            Pose.Key=Key;
            Pose.Ward=Way.Ward;
            Pose.Speed=Velocity;
            Pose.Locate(Way,Position,Inbound);
            Pose.Heading=FRotator::NormalizeAxis(Pose.Heading+Turn);
            Pose.Role=Role;
            Pose.Clip=Activity;
            Pose.Visible=true;
            Pose.Armed=Drawn&&(Person->Sidearm>=0||Person->GuardArm>=0);
            Person->Feet=Pose.Feet;
            Person->Clock=Time;
            Person->State=Activity==ResidentPose::Walk?1:Activity==ResidentPose::Run?2:Pose.Armed?4:3;
            if(FVector::DistSquared(Observer,Pose.Feet)<FMath::Square(CharacterRange::Shore.Radius(true,true)))
                Active.Add(Key,Pose);
        }
    };

    void WorkAtBench(const FWalkContext& Scene,const FFootway& Way,int32 Number)
    {
        // Occupied workshops, not extra tills or simulated shop accounts.
        // Each craftsperson has one measured commute and a dedicated bench.
        // Appearance, alert state and medical leave use their permanent ID.
        const int32 Key=HomeRoute+Number;
        const uint32 Salt=Shuffle(uint32(Key));
        const double Clock=Scene.Time;
        const double Today=FMath::Fmod(Clock,DayLength);
        const double Velocity=1.09+.043*double(Salt%9u);
        const double Rate=Velocity/24.;
        const double Total=Way.Path.Length();
        const double Cross=Total/Rate;
        const bool Late=(Way.Ward==35||Way.Ward==32||Way.Ward==36)&&(Number%2)==1;
        const double Opening=3600.*(Late?11.85:7.115)+double((Salt>>3)%4513u);
        const double Start=FMath::Max(120.,Opening-Cross);
        const double Finish=FMath::Min(85500.-Cross,Opening+8.1*3600.+double((Salt>>7)%7231u));
        auto& Artisan=Local(Scene.Journal,Key,Way.From,Way.To,0,Number);
        if(Artisan.HP<=0||Artisan.ReturnAt>Clock)return;
        if(Today<Start||Today>Finish+Cross||Artisan.ReturnAt>Clock-Today+Start||
           Scene.Journal.Closed.FindRef(Way.To)>Clock)
        {
            Artisan.State=0;
            Artisan.Feet=Way.Path.Nodes[0].Feet;
            Artisan.Clock=Clock;
            return;
        }
        constexpr EStreetRole Role=EStreetRole::Artisan;
        if(Today<Start+Cross)
        {
            Scene.Place(Key,Role,Way,(Today-Start)*Rate,false,ResidentPose::Walk,Velocity);
            return;
        }
        if(Today>Finish)
        {
            Scene.Place(Key,Role,Way,Total-(Today-Finish)*Rate,true,ResidentPose::Walk,Velocity);
            return;
        }
        // Return to the inner aisle between jobs and face the equipment
        // on the final stride. Do not cross the threshold during a break.
        const double Work=Today-Start-Cross;
        const double Period=1597.+double(Salt%857u);
        const double Cycle=FMath::Fmod(Work,Period);
        const double Back=FMath::Clamp(Total-Way.Inward-2.715,0.,4.651);
        const double Fetch=Back/Rate;
        const double T=Cycle-634.;
        if(Back>.924&&T>=0.&&T<2.*Fetch+181.&&Work-Cycle+815.+2.*Fetch<=Finish-Start-Cross)
        {
            const bool Away=T<Fetch;
            const bool Busy=Away||T>Fetch+181.;
            const double Delta=FMath::Min(Back,FMath::Min(T,2.*Fetch+181.-T)*Rate);
            Scene.Place(Key,Role,Way,Total-Delta,Away,Busy?ResidentPose::Walk:ResidentPose::Talk,
                        Busy?Velocity:0.,false,Busy?.0:17.);
            return;
        }
        const int32 Mode=(int32(Cycle/137.)+int32(Salt%7u))%7;
        const int32 Activity=Mode==0?ResidentPose::Reach:Mode==3?ResidentPose::Repair:
            Mode==5?ResidentPose::Talk:ResidentPose::Idle;
        Scene.Place(Key,Role,Way,Total,false,Activity,0.,false,Mode==5?37.:0.);
    }

    void WalkToMarket(const FWalkContext& Scene,const FFootway& Way,int32 Number,const FSite& Storefront)
    {
        const int32 Key=HomeRoute+Number;
        const uint32 Salt=Shuffle(uint32(Number));
        const double Hour=FMath::Fmod(Scene.Time,DayLength);
        const double First=(5.25+.38*double(Salt%9u))*3600.;
        const double Last=(20.75+.38*double(Salt%8u))*3600.;
        // Everyone starts and ends the day at home. Never cut to a
        // different phase at midnight, even on a long trip across town.
        const double Velocity=.987+.052*double(Salt%11u);
        const double Rate=Velocity/24.;
        const double Total=Way.Path.Length();
        const double Goal=Way.Inward>=0.?Total:Total-FMath::Min(Total*.14,double((Salt>>13)%5u)*.927);
        const double Crossing=Goal/Rate;
        const double Stop=234.+double((Salt>>5)%471u);
        const double Inside=Way.SideStreet()?2160.+double((Salt>>14)%6141u):1670.+double((Salt>>14)%4276u);
        const double Span=2.*Crossing+Stop+Inside;
        const double Part=FMath::Fmod(Hour-First,Span);
        const double Begins=Hour-Part;
        const double Arrival=Scene.Time-Part+Crossing;
        auto& Resident=Local(Scene.Journal,Key,Way.From,Way.To,0,Number);
        if(Hour<First||Begins+2.*Crossing+Stop>Last||Part>2.*Crossing+Stop||
            !Storefront.Open(Arrival)||Resident.ReturnAt>Scene.Time-Part||Resident.HP<=0)
        {
            if(Resident.HP>0&&Resident.ReturnAt<=Scene.Time)
            {
                Resident.State=0;
                Resident.Feet=Way.Path.Nodes[0].Feet;
                Resident.Clock=Scene.Time;
            }
            return;
        }
        const bool Open=Scene.Journal.Closed.FindRef(Storefront.Code)<=Scene.Time;
        if(Part<Crossing)
            Scene.Place(Key,EStreetRole::Neighbour,Way,Part*Rate,false,ResidentPose::Walk,Velocity);
        else if(Part<Crossing+Stop)
            Scene.Place(Key,EStreetRole::Neighbour,Way,Goal,false,
                Open&&Salt%2u?ResidentPose::Talk:ResidentPose::Idle,0.,false,double(int32(Salt%81u)-40));
        else
            Scene.Place(Key,EStreetRole::Neighbour,Way,(2.*Crossing+Stop-Part)*Rate,true,ResidentPose::Walk,Velocity);
    }

    void OnAnErrand(const FWalkContext& Scene,const FFootway& Way,int32 Key,int32 Cell,int32 Day,int32 Seed)
    {
        const auto* Record=Scene.Journal.Locals.Find(Key);
        if(!Record||Record->ReturnAt>Scene.Time||Record->HP<=0)return;
        const double Hour=FMath::Fmod(Scene.Time,DayLength);
        const uint32 Salt=Shuffle(uint32(Day+Cell*773));
        const double Length=Way.Path.Length();
        const double Duration=Length/Stroll;
        const double Stop=517.+double(Salt%321u);
        const double Start=21120.+double(Salt%2711u);
        const double Cycle=FMath::Max(18160.,2.*Duration+Stop+3730.);
        const double Phase=FMath::Fmod(Hour-Start,Cycle);
        const double Departure=Scene.Time-Phase;
        const double Back=Departure+2.*Duration+Stop;
        const double Planned=PlannedTrip(Day,Cell,Seed);
        const bool Visiting=Hour>=Start&&Back<=Day*DayLength+82140.&&Departure>=Record->ReturnAt&&
            !(Planned>=Departure&&Planned<Back+61.);
        const double T=Visiting?Phase:-1.;
        if(T>=0.&&T<Duration)
            Scene.Place(Key,EStreetRole::Visitor,Way,T*Stroll,false,ResidentPose::Walk,Stroll*24.);
        else if(T>=Duration&&T<Duration+Stop)
            Scene.Place(Key,EStreetRole::Visitor,Way,Length,false,ResidentPose::Talk);
        else if(T>=Duration+Stop&&T<2.*Duration+Stop)
            Scene.Place(Key,EStreetRole::Visitor,Way,(2.*Duration+Stop-T)*Stroll,true,ResidentPose::Walk,Stroll*24.);
        else
        {
            constexpr int32 Clips[]={ResidentPose::Idle,ResidentPose::Talk,ResidentPose::Repair,ResidentPose::Idle};
            const int32 Slot=(int32(Hour/619.)+Cell)%4;
            Scene.Place(Key,EStreetRole::Visitor,Way,0.,false,Clips[Slot],0.,false,15.);
        }
    }

    void InTheRooms(const FWalkContext& Scene,const FFootway& Way,int32 Number)
    {
        const int32 Part=Number%1000-397;
        const int32 Key=LocalNumber(Way.Cellar,Part);
        const int32 Routine=Part*31+7*Way.Cellar;
        const uint32 Salt=Shuffle(uint32(Key));
        Local(Scene.Journal,Key,Way.From,Way.To,RuleFor(Way.Cellar).Group,Routine);
        const double Speed=.78+double(Salt%34u)*.01;
        const double Span=Way.Path.Length()/Speed*24.;
        const double Stop=423.+double((Salt>>3)%924u);
        const double T=FMath::Fmod(Scene.Time+double(Salt%9781u),2.*(Span+Stop));
        const bool Back=T>=Span+Stop;
        const double Phase=Back?T-Span-Stop:T;
        const bool Moving=Phase<Span;
        const int32 Job=Part==4?ResidentPose::Repair:Part==5?ResidentPose::Talk:ResidentPose::Crouch;
        const double Along=Moving?Phase*Speed/24.:Way.Path.Length();
        const double Turn=Back?33.:Part==4?-48.:99.;
        Scene.Place(Key,EStreetRole::Companion,Way,Back?Way.Path.Length()-Along:Along,Back,
                    Moving?ResidentPose::Walk:Back?ResidentPose::Idle:Job,Moving?Speed:0.,false,Moving?0.:Turn);
    }

    void FollowCase(const FWalkContext& Scene,const FReport& File,const FFootway& Way,
                    const FFootway& Patrol,double T,const FCaseTime& Dates)
    {
        const double Travel=Way.Path.Length();
        const double RouteStart=PatrolStart(Way,&Patrol);
        const double Arrival=RouteStart+PatrolDistance(Way,&Patrol);
        const int32 Duty=File.Responding;
        const int32 Witness=File.Witness;
        // The witness crosses the danger area only before the event. They
        // step back and call for help even if the player never approaches.
        const double Fright=FMath::Clamp((T-Dates.Trouble)/61.,0.,1.);
        constexpr double Reach=1.58;
        const double Retreat=FMath::Min(5.7,FMath::Max(.0,Arrival-RouteStart-1.317));
        if(T<Dates.Arrest)
        {
            const int32 Mood=Fright>0.&&Fright<1.?ResidentPose::Run:
                T>=Dates.Trouble&&T<Dates.Interview?ResidentPose::Cover:ResidentPose::Talk;
            Scene.Place(Witness,EStreetRole::Witness,Way,Travel-Reach-Retreat*Fright,
                        Fright>0.&&Fright<1.,Mood,Fright>0.&&Fright<1.?2.17:0.);
        }
        if(T<Dates.Trouble)
            Scene.Place(File.Member,EStreetRole::Visitor,Way,(T-File.Start)*Stroll,false,ResidentPose::Walk,Stroll*24.);
        else if(T<Dates.Arrest)
        {
            const bool Violent=(Way.Cellar==4||Way.Cellar==2)&&T<Dates.Notice;
            const int32 Clip=Violent&&Way.Cellar==2?ResidentPose::Strike:
                T<Dates.Notice?ResidentPose::Reach:T<Dates.Interview?ResidentPose::Talk:ResidentPose::Idle;
            Scene.Place(File.Member,EStreetRole::Visitor,Way,Travel,true,Clip,0.,Violent&&Way.Cellar==4);
        }
        if(T>=Dates.Arrival&&T<Dates.Interview)
            Scene.Place(Duty,EStreetRole::Patrol,Patrol,RouteStart+(T-Dates.Arrival)*Hurry,false,ResidentPose::Run,Hurry*24.);
        else if(T>=Dates.Interview&&T<Dates.Arrest)
            Scene.Place(Duty,EStreetRole::Patrol,Patrol,Arrival,false,ResidentPose::Talk);
        else if(T>=Dates.Arrest&&T<Dates.Return)
        {
            const double Back=Arrival-(T-Dates.Arrest)*Escort;
            const double Gap=FMath::Min(1.39,Arrival-RouteStart);
            Scene.Place(Duty,EStreetRole::Patrol,Patrol,Back,true,ResidentPose::Walk,Escort*24.);
            Scene.Place(File.Member,EStreetRole::Visitor,Patrol,Back+Gap,true,ResidentPose::Walk,Escort*24.);
        }
        // Repair is a separate worker with their own route. Arrival and
        // departure never claim the detained member as a second actor.
        if(Way.Cellar==2&&T>=Dates.Return&&T<Dates.Fixed)
        {
            const int32 Joiner=LocalNumber(Way.Cellar,3);
            Local(Scene.Journal,Joiner,Patrol.From,Way.To,0,83);
            const double Range=Patrol.Path.Length()-RouteStart;
            const double Rate=FMath::Max(Stroll,Range/((Dates.Fixed-Dates.Return)*.41));
            const double Step=FMath::Min(T-Dates.Return,Dates.Fixed-T)*Rate;
            const bool Walking=Step<Range;
            Scene.Place(Joiner,EStreetRole::Custodian,Patrol,RouteStart+FMath::Min(Step,Range),
                T>Dates.Fixed-Range/Rate,Walking?ResidentPose::Walk:ResidentPose::Repair,Walking?24.*Rate:0.);
        }
    }
}

void Isles::StreetDay(const FDirectory& Atlas,FChronicle& Records,double Clock,int32 Seed,
                      const FVector& Eye,TMap<int32,FWalkPose>& Visible)
{
    using namespace Neighbourhood;
    Visible.Reset();
    if(Atlas.Footways.IsEmpty()||!FMath::IsFinite(Clock)||Clock<0.||Eye.ContainsNaN())return;
    // An older visual sample may follow the simulation tick. Replaying
    // the approach would mistake this incident's own shop closure for
    // an earlier obstruction. Loading an older save restores CheckAt too.
    Clock=FMath::Max(Clock,Records.CheckAt);
    Advance(Atlas,Records,Clock,Seed);
    const int32 Day=FMath::FloorToInt(Clock/DayLength);
    const FWalkContext Context{Records,Eye,Visible,Clock};
    for(const auto& Entry:Atlas.Footways)
    {
        const FFootway& Way=Entry.Value;
        if(Way.Interior())InTheRooms(Context,Way,Entry.Key);
        else if(Way.Inward>=0.&&Entry.Key%1000>=700&&Entry.Key%1000<800)WorkAtBench(Context,Way,Entry.Key);
        else if(!Way.Cellar)
        {
            if(const FSite* Shop=Atlas.Find(Way.To))WalkToMarket(Context,Way,Entry.Key,*Shop);
        }
    }
    for(int32 Cell=1;Cell<=5;++Cell)
    {
        const FFootway* Way=ExitFor(Atlas,Cell);
        if(!Way)continue;
        const FReport* File=Records.Reports.Find(Cell);
        if(File&&Clock>=File->Start&&File->Stage>0&&File->Stage<int32(EEnquiry::Resolved))
        {
            const FFootway* Officer=Relief(Atlas,*Way);
            FollowCase(Context,*File,*Way,*Officer,Clock,DateCase(*File,*Way,Officer));
        }
        else OnAnErrand(Context,*Way,LocalNumber(Cell,0),Cell,Day,Seed);
    }
}
