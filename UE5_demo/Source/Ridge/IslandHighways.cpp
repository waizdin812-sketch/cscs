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
constexpr int32 HighwayVersion=18361;
bool SameSurvey(const FString& File,uint32 Expected)
{
    TArray<uint8> Buffer;
    return FFileHelper::LoadFileToArray(Buffer,*File)&&FCrc::MemCrc32(Buffer.GetData(),Buffer.Num())==Expected;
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
    if(!Highway.IsEmpty()||!PublicLanes.IsEmpty()||IslandLayout::Survey())return false;
    const FString Base=Isles::Root();
    TArray<uint8> Buffer;
    if(!Isles::Inflate(Base/TEXT("Highways.bin"),Buffer,176*1024*1024)||Buffer.Num()<44)return false;
    FMemoryReader Reader(Buffer);
    int32 Version=0,Bays=0,Knots=0,Strips=0,Drives=0,Drivers=0,Regulars=0,Original=0;
    uint32 Daily=0,Street=0,Express=0;
    Reader<<Version<<Daily<<Street<<Express<<Original<<Knots<<Strips<<Bays<<Drives<<Drivers<<Regulars;
    if(Version!=HighwayVersion||Original!=Plans.Num()||Bays<2||Bays>3000||Knots<2||Knots>2400000||
       Strips<1||Strips>5000||Drives<2||Drives>14000||Drivers<1||Drivers>1500||
       Regulars<0||Regulars>Original||!SameSurvey(Root/TEXT("Union/Services.rdg"),Daily)||
       !SameSurvey(Base/TEXT("Roads.tsv"),Street)||!SameSurvey(Root/TEXT("Weathered/Express.rdg"),Express))return false;
    auto Enough=[&Reader](int32 Count,int32 Limit,int32 Bytes)
    {
        return !Reader.IsError()&&Count>=2&&Count<=Limit&&int64(Count)*Bytes<=Reader.TotalSize()-Reader.Tell();
    };
    if(!Enough(Knots,2400000,sizeof(FPoint)))return false;
    TArray<FPoint> Nodes;
    Nodes.SetNumUninitialized(Knots);
    Reader.Serialize(Nodes.GetData(),int64(Knots)*sizeof(FPoint));
    for(const FPoint& P:Nodes)
    {
        if(!SurveyPosition(P.Position)||!FMath::IsFinite(P.Yaw)||FMath::Abs(P.Yaw)>360.f||
           !FMath::IsFinite(P.Pitch)||FMath::Abs(P.Pitch)>30.f||!FMath::IsFinite(P.Roll)||
           FMath::Abs(P.Roll)>25.f||P.At!=0.f||!FMath::IsFinite(P.Flags)||P.Flags<0.f||P.Flags>63.f)return false;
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
        if(!Enough(Count,FMath::Min(StepsLeft,22000),4))return false;
        StepsLeft-=Count;
        auto& Lane=Ribbons.AddDefaulted_GetRef();
        Lane.Curve.Reserve(Count);
        for(int32 J=0;J<Count;++J)
        {
            int32 Id=0;
            Reader<<Id;
            if(!Nodes.IsValidIndex(Id))return false;
            const auto& P=Nodes[Id];
            if((int32(P.Flags)&1)!=0)return false;
            if(J&&FVector3f::DistSquared(P.Position,Lane.Curve.Last().Position)>FMath::Square(1080.f))return false;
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
        if(!Enough(Count,256,12)||!Isles::FFootway::RoadsideDoor(V.Shore)||!Place||Place->Ward<15||Place->Ward>=65||
           !SurveyPosition(Point)||!FMath::IsFinite(V.Heading)||V.Bay<0||Lots.Contains(V.Bay)||
           Numbers.Contains(V.Shore))return false;
        Numbers.Add(V.Shore);
        Lots.Add(V.Bay);
        V.At=FVector(Point);
        V.Caption=Place->Title;
        // These are private itinerary keys. The map and the saved shop
        // records continue to use the unmodified Shore code.
        V.Door=Rural+20000+(V.Shore-11000);
        V.Entrance=Count-2;
        V.Surveyed=V.Interior=true;
        V.Line.SetNumUninitialized(Count);
        Reader.Serialize(V.Line.GetData(),int64(Count)*12);
        V.Walk.Reserve(Count);
        for(int32 J=0;J<Count;++J)
        {
            const auto& X=V.Line[J];
            if(!SurveyPosition(X))return false;
            const float Step=J?FVector3f::Dist2D(V.Line[J-1],X):0.f;
            if(J&&(Step<.1f||Step>7000.f))return false;
            V.Walk.Add(J?V.Walk.Last()+Step:0.f);
        }
        if(V.Walk.Last()>15500.f||FVector::Dist(V.At,FVector(V.Line[0]))>210.||
           FVector::Dist(V.Threshold(),Place->Door*100.)>55.)return false;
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
           Link.End<0||Link.End>=Stops.Num()+Bays||Link.Start==Link.End)return false;
        Link.Course.SetNumUninitialized(Count);
        Reader.Serialize(Link.Course.GetData(),int64(Count)*sizeof(FTimedPose));
        float Time=-1.f;
        FVector3f Previous=FVector3f::ZeroVector;
        for(const auto& Fix:Link.Course)
        {
            if(!Nodes.IsValidIndex(Fix.Point)||!FMath::IsFinite(Fix.At)||Fix.At<=Time)return false;
            const auto& Position=Nodes[Fix.Point].Position;
            if(Time>=0.f&&FVector3f::DistSquared(Position,Previous)>
               FMath::Square(FMath::Min(1240.f,2700.f*(Fix.At-Time)+3.f)))return false;
            Link.Bounds+=FVector(Position);
            Time=Fix.At;Previous=Position;
        }
        if(Link.Course[0].At!=0.f||Time>=Day/Rate||
           !FVector(Nodes[Link.Course[0].Point].Position).Equals(StopAt(Link.Start).At,.24)||
           !FVector(Previous).Equals(StopAt(Link.End).At,.24))return false;
    }
    TSet<int32> Used,Extended;
    TMap<int32,int32> Reserved;
    // A customer space in town can take a visitor on the owner's day off.
    // Never lend a home bay. Compare calendar days, not just mask values,
    // as different residents have different weekends.
    auto Calendar=[](int32 Rota,int32 Days)
    {
        int32 Mask=0;
        for(int32 Date=0;Date<7;++Date)
            if(Days&(((Date+Rota)%7<5)?1:2))Mask|=1<<Date;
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
            const int32 Week=Calendar(Resident.Rota,Visit.Days);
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
               Plan->Rota<0||Plan->Rota>6||!FMath::IsFinite(Plan->Pace)||Plan->Pace<.88f||Plan->Pace>2.f)return false;
        }
        else
        {
            auto& Add=Extra.AddDefaulted_GetRef();
            Reader<<Add.Plan<<Count;
            if(!Plans.IsValidIndex(Add.Plan)||Extended.Contains(Add.Plan))return false;
            Extended.Add(Add.Plan);
            Plan=&Plans[Add.Plan];
        }
        if(!Enough(Count,24-Plan->Legs.Num(),16))return false;
        int32 Previous[2]={Plan->Start,Plan->Start};
        double Free[2]={0.,0.};
        for(const auto& V:Plan->Legs)for(int32 K=0;K<2;++K)if(V.Days&(1<<K))
            Free[K]=V.Begin+V.Total*Rate;
        auto& Visits=NewOwner?Plan->Legs:Extra.Last().Visits;
        for(int32 J=0;J<Count;++J)
        {
            auto& V=Visits.AddDefaulted_GetRef();
            Reader<<V.Drive<<V.Reason<<V.Days<<V.Begin;
            if(!Intercity.IsValidIndex(V.Drive)||V.Reason<0||V.Reason>23||V.Days<1||V.Days>3||
               (!NewOwner&&V.Days!=2)||!FMath::IsFinite(V.Begin)||V.Begin<0.f||V.Begin>=Day)return false;
            Used.Add(V.Drive);
            const FLink& L=Intercity[V.Drive];
            for(int32 K:{L.Start,L.End})
            {
                if(K<Stops.Num())
                {
                    if(!NewOwner)
                    {
                        if(K!=Plan->Start)return false;
                        continue;
                    }
                    if(Busy[K]&Calendar(Plan->Rota,V.Days))return false;
                }
                if(const auto* Bound=Reserved.Find(K);Bound&&*Bound!=I)return false;
                Reserved.Add(K,I);
            }
            V.Drive+=Links.Num();
            V.Walk=StopAt(L.Start).Walk.Last()/(100.*Plan->Pace);
            V.EndDrive=V.Walk+Board+L.Duration();
            V.Total=V.EndDrive+Board+StopAt(L.End).Walk.Last()/(100.*Plan->Pace);
            for(int32 K=0;K<2;++K)if(V.Days&(1<<K))
            {
                if(Previous[K]!=L.Start||V.Begin<=Free[K])return false;
                Free[K]=V.Begin+Rate*V.Total;
                if(Free[K]>Day-180.)return false;
                Previous[K]=L.End;
            }
        }
        if(Previous[0]!=Plan->Start||Previous[1]!=Plan->Start)return false;
    }
    if(!Reader.AtEnd()||Reader.IsError()||Used.Num()!=Drives)return false;
    for(int32 I=0;I<Bays;++I)if(!Reserved.Contains(Stops.Num()+I))return false;
    // Append only after the whole layer is known to fit. Returnees keep
    // their car slots, identities, working week and already booked outings.
    for(auto& Row:Extra)Plans[Row.Plan].Legs.Append(MoveTemp(Row.Visits));
    PublicLanes=MoveTemp(Ribbons);
    Highway=MoveTemp(Nodes);
    Stops.Append(MoveTemp(Ports));
    Links.Append(MoveTemp(Intercity));
    Plans.Append(MoveTemp(Outlying));
    UE_LOG(LogTemp,Display,TEXT("TRANSIT intercity drivers=%d visitors=%d stops=%d trips=%d lanes=%d"),
        Drivers,Regulars,Bays,Drives,Strips);
    return true;
}
}

