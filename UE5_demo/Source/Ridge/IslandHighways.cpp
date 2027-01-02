#include "IslandTransit.h"
#include "FiveIsles.h"
#include "Misc/Crc.h"
#include "Misc/FileHelper.h"
#include "Serialization/MemoryReader.h"

// This layer is optional for old installations. It must match the exact
// centre timetable, bridge alignments, road survey and front doors. Nothing
// in the centre roster is changed on a short read or a mismatched layer.
namespace IslandTransit
{
namespace
{
constexpr int32 OriginalSchedule=18361;
constexpr int32 WeeklySchedule=18362;
constexpr int32 ClassicSchedule=18363;
// The weekly pack groups identical byte offsets of the records together
// before zlib. Read directly from the bounds-checked input. This keeps
// all float bits intact without a second allocation for the shared graph.
template <int32 Stride>
void ReadColumns(FMemoryReader& Source,const TArray<uint8>& Packed,void* Output,int32 Count)
{
    const uint8* Bytes=Packed.GetData()+Source.Tell();
    uint8* Target=static_cast<uint8*>(Output);
    for(int32 Row=0;Row<Count;++Row)
        for(int32 Column=0;Column<Stride;++Column)
            *Target++=Bytes[Column*Count+Row];
    Source.Seek(Source.Tell()+int64(Stride)*Count);
}
bool SameSurvey(const FString& File,uint32 Expected,bool TextTable=false)
{
    TArray<uint8> Buffer;
    if(!FFileHelper::LoadFileToArray(Buffer,*File))return false;
    // Git may check a TSV out with CRLF on Windows. The survey writer
    // signs LF rows. Never normalise the two binary packs.
    if(TextTable)
    {
        int32 Kept=0;
        for(int32 I=0;I<Buffer.Num();++I)
        {
            if(Buffer[I]=='\r'&&I+1<Buffer.Num()&&Buffer[I+1]=='\n')continue;
            Buffer[Kept++]=Buffer[I];
        }
        Buffer.SetNum(Kept,EAllowShrinking::No);
    }
    return FCrc::MemCrc32(Buffer.GetData(),Buffer.Num())==Expected;
}
bool SurveyPosition(const FVector3f& P)
{
    return !P.ContainsNaN()&&P.X>=Isles::Origin*100.f&&P.X<Isles::Limit*100.f&&
        P.Y>=Isles::Origin*100.f&&P.Y<Isles::Limit*100.f&&P.Z>=-2600.f&&P.Z<45000.f;
}
struct FAddedTrip
{
    int32 Plan=INDEX_NONE;
    TArray<FAppointment> Visits;
};
}

bool FServices::Extend(const FString& Root,const Isles::FDirectory& Directory,TArray<FLink>& PublicLanes)
{
    if(!Highway.IsEmpty()||!PublicLanes.IsEmpty())return false;
    const FString Base=Isles::Root();
    TArray<uint8> Buffer;
    if(!Isles::Inflate(Base/IslandLayout::Journeys(),Buffer,176*1024*1024)||Buffer.Num()<44)
    {
        UE_LOG(LogTemp,Warning,TEXT("TRANSIT unable to read %s"),IslandLayout::Journeys());
        return false;
    }
    FMemoryReader Reader(Buffer);
    auto Reject=[&Reader](const TCHAR* Field,int32 Index=INDEX_NONE)
    {
        UE_LOG(LogTemp,Warning,TEXT("TRANSIT %s rejected %s index=%d at byte %lld"),IslandLayout::Journeys(),Field,Index,Reader.Tell());
        return false;
    };
    int32 Version=0,Bays=0,Knots=0,Strips=0,Drives=0,Drivers=0,Regulars=0,Original=0;
    uint32 Daily=0,Street=0,Express=0;
    Reader<<Version<<Daily<<Street<<Express<<Original<<Knots<<Strips<<Bays<<Drives<<Drivers<<Regulars;
    const bool Weekly=Version==WeeklySchedule||Version==ClassicSchedule;
    const bool Compatible=IslandLayout::Expanded()?(Version==OriginalSchedule||Version==WeeklySchedule):Version==ClassicSchedule;
    if(!Compatible||Original!=Plans.Num()||Bays<2||Bays>3000||Knots<2||Knots>2400000||
       Strips<1||Strips>5000||Drives<2||Drives>14000||Drivers<1||Drivers>1500||
       Regulars<0||Regulars>Original)return Reject(TEXT("version or counts"));
    if(!SameSurvey(Root/IslandLayout::Roster(),Daily))return Reject(TEXT("city roster"));
    if(!SameSurvey(Base/TEXT("Roads.tsv"),Street,true))return Reject(TEXT("roads"));
    if(!SameSurvey(Root/TEXT("Weathered/Express.rdg"),Express))return Reject(TEXT("bridge survey"));
    auto Enough=[&Reader](int32 Count,int32 Limit,int32 Bytes)
    {
        return !Reader.IsError()&&Count>=2&&Count<=Limit&&int64(Count)*Bytes<=Reader.TotalSize()-Reader.Tell();
    };
    if(!Enough(Knots,2400000,sizeof(FPoint)))return Reject(TEXT("node count"));
    TArray<FPoint> Nodes;
    Nodes.SetNumUninitialized(Knots);
    if(Weekly)ReadColumns<sizeof(FPoint)>(Reader,Buffer,Nodes.GetData(),Knots);
    else Reader.Serialize(Nodes.GetData(),int64(Knots)*sizeof(FPoint));
    for(const FPoint& P:Nodes)
    {
        if(!SurveyPosition(P.Position)||!FMath::IsFinite(P.Yaw)||FMath::Abs(P.Yaw)>360.f||
           !FMath::IsFinite(P.Pitch)||FMath::Abs(P.Pitch)>30.f||!FMath::IsFinite(P.Roll)||
           FMath::Abs(P.Roll)>25.f||P.At!=0.f||!FMath::IsFinite(P.Flags)||P.Flags<0.f||P.Flags>63.f)return Reject(TEXT("lane pose"));
    }
    TArray<FLink> Ribbons,Intercity;
    TArray<FStop> Ports;
    TArray<FSchedule> Outlying;
    TArray<FAddedTrip> Extra;
    Ribbons.Reserve(Strips);
    int32 StepsLeft=1200000;
    for(int32 I=0;I<Strips;++I)
    {
        int32 Count=0;
        Reader<<Count;
        if(!Enough(Count,FMath::Min(StepsLeft,22000),4))return Reject(TEXT("lane count"),I);
        StepsLeft-=Count;
        auto& Lane=Ribbons.AddDefaulted_GetRef();
        Lane.Curve.Reserve(Count);
        for(int32 J=0;J<Count;++J)
        {
            int32 Id=0;
            Reader<<Id;
            if(!Nodes.IsValidIndex(Id))return Reject(TEXT("lane node"),I);
            const auto& P=Nodes[Id];
            if((int32(P.Flags)&1)!=0)return Reject(TEXT("private parking lane"),I);
            if(J&&FVector3f::DistSquared(P.Position,Lane.Curve.Last().Position)>FMath::Square(1080.f))return Reject(TEXT("lane gap"),I);
            Lane.Curve.Add(P);
        }
    }
    TSet<int32> Lots,Numbers;
    for(const auto& V:Stops)Lots.Add(V.Bay);
    Ports.Reserve(Bays);
    for(int32 I=0;I<Bays;++I)
    {
        auto& V=Ports.AddDefaulted_GetRef();
        int32 Count=0;
        FVector3f Point;
        Reader<<V.Shore<<V.Bay<<Count;
        Reader.Serialize(&Point,12);
        Reader<<V.Heading;
        const auto* Place=Directory.Find(V.Shore);
        const bool Roadside=Isles::FFootway::RoadsideDoor(V.Shore);
        const bool Town=Place&&V.Bay>=21600&&V.Bay<23200&&
            (V.Bay-21600)/32+15==Place->Ward&&
            (V.Shore/100==Place->Ward||(Isles::FFootway::LaneDoor(V.Shore)&&(V.Shore-610000)/100==Place->Ward));
        // Match both identifiers and the ward. A market, shop, unrelated
        // activity marker or military field cannot become a parking bay.
        static constexpr int32 CounterWards[]={41,35,38,62,46,25,36,18,20,40,31,39,30,43,42};
        if(Place&&V.Bay>=23200&&V.Bay<23200+int32(UE_ARRAY_COUNT(CounterWards)))
        {
            const int32 Ordinal=V.Bay-23200;
            V.CounterStop=V.Shore==18420+Ordinal&&Place->Ward==CounterWards[Ordinal]&&
                Place->Use==TEXT("activity")&&Place->Tags==TEXT("handover");
        }
        if(!Enough(Count,256,12)||(!Roadside&&!Town&&!V.CounterStop)||!Place||Place->Ward<15||Place->Ward>=65||
           !SurveyPosition(Point)||!FMath::IsFinite(V.Heading)||V.Bay<0||Lots.Contains(V.Bay)||
           Numbers.Contains(V.Shore))return Reject(TEXT("address"),V.Shore);
        Numbers.Add(V.Shore);
        Lots.Add(V.Bay);
        V.At=FVector(Point);
        V.Caption=Place->Title;
        // These are private itinerary keys. The map and the saved shop
        // records continue to use the unmodified Shore code.
        V.Door=Roadside?Rural+20000+(V.Shore-11000):Rural+30000+(V.Bay-21600);
        const FVector Sill=Place->At(-.912)*100.;
        V.Surveyed=true;
        V.Interior=!V.CounterStop;
        V.Line.SetNumUninitialized(Count);
        Reader.Serialize(V.Line.GetData(),int64(Count)*12);
        V.Walk.Reserve(Count);
        for(int32 J=0;J<Count;++J)
        {
            const auto& X=V.Line[J];
            if(!SurveyPosition(X))return Reject(TEXT("pedestrian point"),V.Shore);
            // The walk can extend past the foyer to a side counter or
            // workbench. Retain the surveyed doorway on both journeys.
            if(J>0&&J+1<Count&&FVector::DistSquared(FVector(X),Sill)<=1.5*1.5)
            {
                if(V.Entrance!=INDEX_NONE)return Reject(TEXT("repeated doorway"),V.Shore);
                V.Entrance=J;
            }
            const float Step=J?FVector3f::Dist2D(V.Line[J-1],X):0.f;
            if(J&&(Step<.1f||Step>7000.f))return Reject(TEXT("pedestrian step"),V.Shore);
            V.Walk.Add(J?V.Walk.Last()+Step:0.f);
        }
        // The pin lies 91.2 cm beyond the threshold of the building
        // or covered stand. Validate it to ReadFootways tolerance.
        if(V.Walk.Last()>15500.f||FVector::Dist(V.At,FVector(V.Line[0]))>210.||
           V.Entrance==INDEX_NONE)return Reject(TEXT("entrance alignment"),V.Shore);
    }
    auto StopAt=[this,&Ports](int32 K)->const FStop&
    {
        return K<Stops.Num()?Stops[K]:Ports[K-Stops.Num()];
    };
    Intercity.Reserve(Drives);
    for(int32 I=0;I<Drives;++I)
    {
        auto& Link=Intercity.AddDefaulted_GetRef();
        int32 Count=0;
        Reader<<Link.Start<<Link.End<<Count;
        if(!Enough(Count,28000,sizeof(FTimedPose))||Link.Start<0||Link.Start>=Stops.Num()+Bays||
           Link.End<0||Link.End>=Stops.Num()+Bays||Link.Start==Link.End)return Reject(TEXT("trip header"),I);
        Link.Course.SetNumUninitialized(Count);
        if(Weekly)
        {
            ReadColumns<sizeof(FTimedPose)>(Reader,Buffer,Link.Course.GetData(),Count);
            // Unsigned differences per drive, including the bit pattern of
            // the elapsed time. No aliasing through a float or signed sum.
            uint32 PointBits=0,ClockBits=0;
            for(auto& Pose:Link.Course)
            {
                uint32 Delta[2];
                FMemory::Memcpy(Delta,&Pose,sizeof(Delta));
                PointBits+=Delta[0];
                ClockBits+=Delta[1];
                FMemory::Memcpy(&Pose.Point,&PointBits,4);
                FMemory::Memcpy(&Pose.At,&ClockBits,4);
            }
        }
        else Reader.Serialize(Link.Course.GetData(),int64(Count)*sizeof(FTimedPose));
        float Time=-1.f;
        FVector3f Previous=FVector3f::ZeroVector;
        for(const auto& Fix:Link.Course)
        {
            if(!Nodes.IsValidIndex(Fix.Point)||!FMath::IsFinite(Fix.At)||Fix.At<=Time)return Reject(TEXT("trip clock"),I);
            const auto& Position=Nodes[Fix.Point].Position;
            if(Time>=0.f&&FVector3f::DistSquared(Position,Previous)>
               FMath::Square(FMath::Min(1240.f,2700.f*(Fix.At-Time)+3.f)))return Reject(TEXT("trip speed"),I);
            Link.Bounds+=FVector(Position);
            Time=Fix.At;Previous=Position;
        }
        if(Link.Course[0].At!=0.f||Time>=Day/Rate||
           !FVector(Nodes[Link.Course[0].Point].Position).Equals(StopAt(Link.Start).At,.24)||
           !FVector(Previous).Equals(StopAt(Link.End).At,.24))return Reject(TEXT("trip endpoint"),I);
    }
    TSet<int32> Used,Extended;
    TArray<int32> Reserved;
    Reserved.Init(INDEX_NONE,(Stops.Num()+Bays)*7);
    TSet<int32> AssignedBays;
    // A customer space in town can take a visitor on the owner's day off.
    // Never lend a home bay. Compare calendar days, not just mask values,
    // as different residents have different weekends.
    auto Calendar=[](int32 Rota,const FAppointment& Visit)
    {
        int32 Mask=0;
        for(int32 Date=0;Date<7;++Date)
            if(Visit.Due((Date+Rota)%7))Mask|=1<<Date;
        return Mask;
    };
    TArray<int32> Busy;
    Busy.Init(0,Stops.Num());
    for(const auto& Resident:Plans)
    {
        Busy[Resident.Start]=127;
        for(const auto& Visit:Resident.Legs)
        {
            const auto& Drive=Links[Visit.Drive];
            const int32 Week=Calendar(Resident.Rota,Visit);
            Busy[Drive.Start]|=Week;
            Busy[Drive.End]|=Week;
        }
    }
    Outlying.Reserve(Drivers);
    Extra.Reserve(Regulars);
    for(int32 I=0;I<Drivers+Regulars;++I)
    {
        const bool NewOwner=I<Drivers;
        FSchedule* Plan=nullptr;
        int32 Count=0;
        if(NewOwner)
        {
            Plan=&Outlying.AddDefaulted_GetRef();
            Reader<<Plan->Start<<Plan->Work<<Plan->Job<<Plan->Vehicle<<Plan->Rota<<Plan->Pace<<Count;
            if(Plan->Start<Stops.Num()||Plan->Start>=Stops.Num()+Bays||Plan->Work<Stops.Num()||
               Plan->Work>=Stops.Num()+Bays||Plan->Job<0||Plan->Job>8||Plan->Vehicle<0||Plan->Vehicle>7||
               Plan->Rota<0||Plan->Rota>6||!FMath::IsFinite(Plan->Pace)||Plan->Pace<.88f||Plan->Pace>2.f)return Reject(TEXT("resident"),I);
        }
        else
        {
            auto& Add=Extra.AddDefaulted_GetRef();
            Reader<<Add.Plan<<Count;
            if(!Plans.IsValidIndex(Add.Plan)||Extended.Contains(Add.Plan))return Reject(TEXT("returning resident"),Add.Plan);
            Extended.Add(Add.Plan);
            Plan=&Plans[Add.Plan];
        }
        if(!Enough(Count,24-Plan->Legs.Num(),16))return Reject(TEXT("appointment count"),I);
        int32 Previous[7];
        double Free[7]={};
        for(int32 K=0;K<7;++K)
        {
            Previous[K]=Plan->Start;
            // Reserve residences on the full week, including idle days.
            if(NewOwner)
            {
                int32& ResidentId=Reserved[Plan->Start*7+K];
                if(ResidentId!=INDEX_NONE)return Reject(TEXT("private bay"),Plan->Start);
                ResidentId=I;
            }
            for(const auto& Prior:Plan->Legs)
                if(Prior.Due(K))Free[K]=Prior.Begin+Prior.Total*Rate;
        }
        auto& Visits=NewOwner?Plan->Legs:Extra.Last().Visits;
        for(int32 J=0;J<Count;++J)
        {
            auto& V=Visits.AddDefaulted_GetRef();
            Reader<<V.Drive<<V.Reason<<V.Days<<V.Begin;
            if(Weekly)
            {
                if(V.Days<1||V.Days>511)return Reject(TEXT("week mask"),I);
                V.Week=V.Days>>2;
                V.Days&=3;
                const int32 Allowed=((V.Days&1)?31:0)|((V.Days&2)?96:0);
                if((V.Week&~Allowed)!=0)return Reject(TEXT("rota mismatch"),I);
            }
            if(!Intercity.IsValidIndex(V.Drive)||V.Reason<0||V.Reason>23||V.Days<1||V.Days>3||
               (!NewOwner&&V.Days!=2)||!FMath::IsFinite(V.Begin)||V.Begin<0.f||V.Begin>=Day)return Reject(TEXT("appointment"),I);
            Used.Add(V.Drive);
            const FLink& L=Intercity[V.Drive];
            const int32 Dates=Calendar(Plan->Rota,V);
            if(!Dates)return Reject(TEXT("empty appointment"),I);
            for(int32 K:{L.Start,L.End})
            {
                if(K<Stops.Num())
                {
                    // Returning owners already hold their own driveway, but a
                    // visit across the flyover still needs a free destination.
                    if(!NewOwner&&K==Plan->Start)continue;
                    if(Busy[K]&Dates)return Reject(TEXT("occupied stop"),K);
                }
                AssignedBays.Add(K);
                for(int32 Date=0;Date<7;++Date)if(Dates&(1<<Date))
                {
                    int32& Bound=Reserved[K*7+Date];
                    if(Bound!=INDEX_NONE&&Bound!=I)return Reject(TEXT("duplicate bay"),K);
                    Bound=I;
                }
            }
            V.Drive+=Links.Num();
            V.Walk=StopAt(L.Start).Walk.Last()/(100.*Plan->Pace);
            V.EndDrive=V.Walk+Board+L.Duration();
            V.Total=V.EndDrive+Board+StopAt(L.End).Walk.Last()/(100.*Plan->Pace);
            for(int32 K=0;K<7;++K)if(V.Due(K))
            {
                if(Previous[K]!=L.Start||V.Begin<=Free[K])return Reject(TEXT("overlap"),I);
                Free[K]=V.Begin+Rate*V.Total;
                if(Free[K]>Day-180.)return Reject(TEXT("late return"),I);
                Previous[K]=L.End;
            }
        }
        for(int32 Where:Previous)if(Where!=Plan->Start)return Reject(TEXT("missing return"),I);
    }
    if(!Reader.AtEnd()||Reader.IsError()||Used.Num()!=Drives)return Reject(TEXT("incomplete layer"));
    for(int32 I=0;I<Bays;++I)if(!AssignedBays.Contains(Stops.Num()+I))return Reject(TEXT("unassigned bay"),I);
    // Append only after the whole layer is known to fit. Returnees keep
    // their car slots, identities, working week and already booked outings.
    // A car belongs to its owner throughout the week, including the days
    // on which that same resident only drives in the centre.
    for(auto& Row:Extra)
    {
        Plans[Row.Plan].Intercity=true;
        Plans[Row.Plan].Legs.Append(MoveTemp(Row.Visits));
    }
    for(auto& Resident:Outlying)Resident.Intercity=true;
    PublicLanes=MoveTemp(Ribbons);
    Highway=MoveTemp(Nodes);
    Stops.Append(MoveTemp(Ports));
    Links.Append(MoveTemp(Intercity));
    Plans.Append(MoveTemp(Outlying));
    UE_LOG(LogTemp,Display,TEXT("TRANSIT intercity drivers=%d visitors=%d stops=%d trips=%d lanes=%d"),
        Drivers,Regulars,Bays,Drives,Strips);
    return true;
}

void FServices::KeepClassicVisits()
{
    // The Classic neighbourhood has its own people at the desks and in
    // the city cars. Retain the surveyed street geometry for passengers,
    // and only the new day trips for households based on the city side.
    // Never register a second duty against an occupied job or dwelling.
    TArray<FSchedule> Visitors;
    for(auto& Plan:Plans)
    {
        if(!Plan.Intercity||Stops[Plan.Start].Shore)continue;
        Plan.Legs.RemoveAll([this](const FAppointment& Visit)
        {
            return Links[Visit.Drive].Course.IsEmpty();
        });
        Plan.Order=Plan.Flat=Plan.Role=Plan.Apartment=INDEX_NONE;
        Plan.Work=Plan.Start;
        if(!Plan.Legs.IsEmpty())Visitors.Add(MoveTemp(Plan));
        Plan.Intercity=false;
    }
    Plans.RemoveAll([](const FSchedule& Plan){return !Plan.Intercity;});
    // Preserve the indices of the island-based residents.
    Plans.Append(MoveTemp(Visitors));
    Deck.Reset();
}
}

