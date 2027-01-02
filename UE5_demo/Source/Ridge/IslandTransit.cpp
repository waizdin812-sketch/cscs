#include "IslandTransit.h"
#include "BridgeParking.h"
#include "Misc/Compression.h"
#include "Misc/Crc.h"
#include "Misc/FileHelper.h"
#include "Serialization/MemoryReader.h"

namespace IslandTransit
{
static bool InMap(FVector P)
{
    return !P.ContainsNaN()&&P.X>-102400.&&P.Y>-102400.&&P.X<307200.&&P.Y<307200.&&P.Z>0.&&P.Z<25000.;
}

bool FServices::Load(const FString& Root,int Buildings,int Lots)
{
    TArray<uint8> Packed,Buffer;
    if(!FFileHelper::LoadFileToArray(Packed,*(Root/IslandLayout::Roster()))||Packed.Num()<20)return false;
    int32 Size=0;
    FMemory::Memcpy(&Size,Packed.GetData(),4);
    if(Size<=32||Size>80*1024*1024)return false;
    Buffer.SetNumUninitialized(Size);
    if(!FCompression::UncompressMemory(NAME_Zlib,Buffer.GetData(),Size,Packed.GetData()+4,Packed.Num()-4))return false;
    FMemoryReader In(Buffer);
    int32 Version=0,N=0,M=0,A=0;
    In<<Version<<N<<M<<A;
    if((Version!=Codec&&Version!=13253&&Version!=13251)||N<2||N>6800||M<2||M>10500||A<=0||A>3100)return false;
    for(const TCHAR* Name:{TEXT("Union/Office.bin"),TEXT("Union/Homes.bin"),TEXT("Lanwan/Route.bin"),TEXT("Lanwan/PoliceRoads.bin")})
    {
        uint32 Expected=0;In<<Expected;
        TArray<uint8> Source;
        const TCHAR* File=IslandLayout::OldGrid()&&FCString::Strcmp(Name,TEXT("Lanwan/Route.bin"))==0?TEXT("Classic/Route.bin"):Name;
        if(!FFileHelper::LoadFileToArray(Source,*(Root/File))||FCrc::MemCrc32(Source.GetData(),Source.Num())!=Expected)
        {
            UE_LOG(LogTemp,Warning,TEXT("TRANSIT incompatible layer %s"),Name);
            return false;
        }
    }
    auto CountFits=[&In](int Count,int Max,int Bytes)
    {
        return !In.IsError()&&Count>=2&&Count<=Max&&In.TotalSize()-In.Tell()>=int64(Count)*Bytes;
    };
    if(Version>=13253)
    {
        int32 Cells=0;In<<Cells;
        if(!CountFits(Cells,179999,4))return false;
        Deck.SetNumUninitialized(Cells);
        In.Serialize(Deck.GetData(),4*Cells);
        int32 Prev=-1;
        for(int32 Cell:Deck)
        {
            if(Cell<=Prev||Cell>=4096*4096)return false;
            Prev=Cell;
        }
    }
    FBridgeParking Parking;
    if(Version==Codec&&IslandLayout::Expanded()&&FPaths::FileExists(Isles::Root()/IslandLayout::Journeys()))
    {
        if(!Parking.Read(Packed,N,M))
        {
            Parking={};
            UE_LOG(LogTemp,Warning,TEXT("TRANSIT incompatible bridge parking, retaining city survey"));
        }
        else if(!Parking.Spaces.IsEmpty())
            UE_LOG(LogTemp,Display,TEXT("TRANSIT bridge parking spaces=%d manoeuvres=%d"),
                   Parking.Spaces.Num(),Parking.Manoeuvres.Num());
    }
    Packed.Empty();
    TSet<int32> Reserved;
    Stops.Reserve(N);
    for(int32 I=0;I<N;++I)
    {
        FStop& S=Stops.AddDefaulted_GetRef();
        int32 Count=0;FVector3f Point;
        In<<S.Door<<S.Bay<<Count;
        if(Count<2||Count>800)return false;
        In.Serialize(&Point,12);In<<S.Heading;
        if(Version>=13254)
        {
            int32 Detail=0;
            In<<S.Entrance<<S.Landing<<S.Level<<Detail;
            if(S.Entrance<0||S.Entrance>=Count||S.Landing< -1||S.Landing>=Count||
               S.Level<1||S.Level>100||Detail<0||Detail>2)return false;
            S.Surveyed=Detail>0;
            S.Interior=Detail==2;
        }
        else S.Entrance=Count-2;
        S.At=FVector(Point);
        const bool Known=S.Door>0&&(S.Door<Buildings||(S.Lot()>=0&&S.Lot()<Lots));
        if(!CountFits(Count,800,12)||!Known||!InMap(S.At)||!FMath::IsFinite(S.Heading)||
           S.Bay<0||Reserved.Contains(S.Bay))return false;
        Reserved.Add(S.Bay);
        S.Line.SetNumUninitialized(Count);
        In.Serialize(S.Line.GetData(),Count*12);
        // Apply the matched path before computing the walk clock. The
        // normal extent, floor and appointment checks cover both surveys.
        if(FStop* Space=Parking.Spaces.Find(I))
        {
            if(Space->Door!=S.Door||Space->Bay!=S.Bay||!InMap(Space->At)||
               FVector::Dist(S.At,Space->At)>2200.||!Space->Threshold().Equals(S.Threshold(),.1))return false;
            S.At=Space->At;
            S.Heading=Space->Heading;
            S.Entrance=Space->Entrance;
            S.Landing=Space->Landing;
            S.Line=MoveTemp(Space->Line);
            Count=S.Line.Num();
        }
        S.Walk.Reserve(Count);
        for(int32 J=0;J<Count;++J)
        {
            if(!InMap(FVector(S.Line[J])))return false;
            const float Length=J?FVector3f::Dist2D(S.Line[J-1],S.Line[J]):0.f;
            if(J&&Length<.01f)return false;
            S.Walk.Add(J?S.Walk.Last()+Length:0.f);
        }
        if(S.Walk.Last()>(S.Surveyed?165000:19000)||FVector::Dist(S.At,FVector(S.Line[0]))>220)return false;
    }
    Links.Reserve(M);
    for(int32 I=0;I<M;++I)
    {
        auto& Link=Links.AddDefaulted_GetRef();
        int32 Count=0;
        In<<Link.Start<<Link.End<<Count;
        if(!Stops.IsValidIndex(Link.Start)||!Stops.IsValidIndex(Link.End)||Link.Start==Link.End||
           !CountFits(Count,5500,32))return false;
        Link.Curve.SetNumUninitialized(Count);
        In.Serialize(Link.Curve.GetData(),Count*32);
        if(FLink* Drive=Parking.Manoeuvres.Find(I))
        {
            if(Drive->Start!=Link.Start||Drive->End!=Link.End)return false;
            Link.Curve=MoveTemp(Drive->Curve);
        }
        float Last=-1;
        for(const FPoint& K:Link.Curve)
        {
            const FVector P(K.Position);
            if(!InMap(P)||!FMath::IsFinite(K.At)||!FMath::IsFinite(K.Yaw)||!FMath::IsFinite(K.Pitch)||
               !FMath::IsFinite(K.Roll)||!FMath::IsFinite(K.Flags)||K.Flags<0||K.Flags>63||K.At<=Last)return false;
            Link.Bounds+=P;Last=K.At;
        }
        if(Link.Curve[0].At!=0||Last>3200||
           !FVector(Link.Curve[0].Position).Equals(Stops[Link.Start].At,.15)||
           !FVector(Link.Curve.Last().Position).Equals(Stops[Link.End].At,.15))return false;
    }
    Plans.Reserve(A);
    TSet<int32> Orders,Owners;
    for(int32 I=0;I<A;++I)
    {
        FSchedule& O=Plans.AddDefaulted_GetRef();
        int32 Count=0;
        In<<O.Start<<O.Work<<O.Job<<O.Vehicle<<O.Order<<O.Flat<<O.Rota<<Count<<O.Pace;
        if(!CountFits(Count,24,16)||!Stops.IsValidIndex(O.Start)||!Stops.IsValidIndex(O.Work)||
           O.Vehicle<0||O.Vehicle>7||O.Job<0||O.Job>8||O.Rota<0||O.Rota>=7||
           O.Order< -1||O.Flat< -1||!FMath::IsFinite(O.Pace)||O.Pace<.88||O.Pace>2.)return false;
        if(O.Order>=0)
        {
            if(Orders.Contains(O.Order))return false;
            Orders.Add(O.Order);
        }
        int32 Active[2]={O.Start,O.Start};
        double Finish[2]={-1,-1};
        for(int32 J=0;J<Count;++J)
        {
            auto& Visit=O.Legs.AddDefaulted_GetRef();
            In<<Visit.Drive<<Visit.Reason<<Visit.Days<<Visit.Begin;
            if(In.IsError()||!Links.IsValidIndex(Visit.Drive)||Visit.Reason<0||Visit.Reason>23||
               Visit.Days<1||Visit.Days>3||!FMath::IsFinite(Visit.Begin)||Visit.Begin<0)return false;
            const FLink& L=Links[Visit.Drive];
            Visit.Walk=Stops[L.Start].Walk.Last()/(100.*O.Pace);
            Visit.EndDrive=Visit.Walk+Board+L.Duration();
            Visit.Total=Visit.EndDrive+Board+Stops[L.End].Walk.Last()/(100.*O.Pace);
            for(int K=0;K<2;++K)if(Visit.Days&(1<<K))
            {
                if(Visit.Begin<=Finish[K]||L.Start!=Active[K])return false;
                Active[K]=L.End;
                Finish[K]=Visit.Begin+Rate*Visit.Total;
                if(Finish[K]>Day-180.)return false;
            }
            for(int K:{L.Start,L.End})
            {
                if(Owners.Contains(K))return false;
            }
        }
        for(auto& Visit:O.Legs)Owners.Add(Links[Visit.Drive].End);
        if(Active[0]!=O.Start||Active[1]!=O.Start)return false;
    }
    return In.AtEnd()&&!In.IsError()&&Owners.Num()==Stops.Num();
}

template<class T,class F> static int32 Prior(const TArray<T>& Keys,double Value,F Key)
{
    int32 Lo=0,Hi=Keys.Num()-1;
    while(Hi-Lo>1)
    {
        const int32 Mid=(Hi+Lo)/2;
        if(Key(Keys[Mid])<=Value)Lo=Mid;else Hi=Mid;
    }
    return Lo;
}
int32 FSchedule::SaveDelay()const
{
    // Non-negative milliseconds are the original save representation.
    // Only an early arrival uses a negative value. Keep its appointment
    // with the offset so a load hours later cannot speed up a later job.
    if(Delay>=0.)return FMath::RoundToInt(1000.*FMath::Min(Delay,3600.));
    if(!Legs.IsValidIndex(EarlyLeg)||EarlyLeg>=32)return 0;
    const int32 EarlyMs=FMath::RoundToInt(1000.*FMath::Min(-Delay,3600.));
    return EarlyMs>0?-(EarlyMs*32+EarlyLeg):0;
}

void FSchedule::RestoreDelay(int32 Value)
{
    Delay=FMath::Clamp(Value*.001,0.,3600.);
    EarlyLeg=INDEX_NONE;
    if(Value> -32||Value< -(3600000*32+31))return;
    const int32 Index=(-Value)%32;
    if(!Legs.IsValidIndex(Index))return;
    EarlyLeg=Index;
    Delay=-(double((-Value)/32)*.001);
}

double FSchedule::VisitTime(double Today,int32 WeekdaySlot)
{
    if(Delay<0.)
    {
        if(Legs.IsValidIndex(EarlyLeg))
        {
            const auto& Visit=Legs[EarlyLeg];
            const double Finish=Visit.Begin+Visit.Total*Rate;
            if(Visit.Due(WeekdaySlot)&&Today>=Visit.Begin&&Today<Finish)
                return FMath::Min(Today-Delay*Rate,Finish+.000001);
        }
        // A day change, a later departure or a changed roster consumes
        // any remaining lead. Never move the following departure forward.
        Delay=0.;
        EarlyLeg=INDEX_NONE;
    }
    return Today-Delay*Rate;
}

void FServices::Seek(FSchedule& S,double When,int32 Seed)const
{
    int32 Date=FMath::FloorToInt(When/Day);
    // A driver held by the player at midnight must finish the return
    // before a new day can put the car back at the home bay.
    if(Date==S.Date+1&&S.Delay>0.&&When-Date*Day<S.Delay*Rate&&When>=S.Stamp)
        Date=S.Date;
    if(Date!=S.Date||When<S.Stamp-1.)
    {
        S.Delay=0;S.Hold=0;S.EarlyLeg=INDEX_NONE;
        S.Date=Date;
    }
    S.Stamp=When;
    // The per-person clock jitter is shared by all legs that day. A
    // delay at an intersection carries through the rest of this journey.
    const uint32 Mix=uint32(S.Key)*2654435761u ^ uint32(Seed) ^ uint32(Date)*732487u;
    const int32 WeekdaySlot=((Date%7)+S.Rota+7)%7;
    const double Today=S.VisitTime(When-Date*Day-(int((Mix^(Mix>>13))%257u)-128),WeekdaySlot);
    S.Leg=-1;S.Stage=EStage::Home;S.Where=S.Goal=S.Start;S.Activity=0;S.Travel=0;S.Offset=0;
    for(int32 I=0;I<S.Legs.Num();++I)
    {
        const auto& Visit=S.Legs[I];
        if(!Visit.Due(WeekdaySlot))continue;
        if(Visit.Begin>Today)break;
        const auto& Link=Links[Visit.Drive];
        S.Leg=I;
        S.Begin=When-(Today-Visit.Begin);
        S.Offset=(Today-Visit.Begin)/Rate;
        S.Goal=Link.End;
        S.Activity=Visit.Reason;
        S.Where=Link.Start;
        if(S.Offset<Visit.Walk){S.Stage=EStage::Approach;break;}
        if(S.Offset<Visit.Walk+Board){S.Stage=EStage::BoardCar;break;}
        S.Travel=S.Offset-Visit.Walk-Board;
        if(S.Offset<Visit.EndDrive){S.Stage=EStage::Road;break;}
        S.Where=Link.End;
        if(S.Offset<Visit.EndDrive+Board){S.Stage=EStage::Alight;break;}
        if(S.Offset<Visit.Total){S.Stage=EStage::Doorstep;break;}
        S.Stage=S.Where==S.Start?EStage::Home:S.Where==S.Work&&S.Role>=0?EStage::Duty:EStage::Visit;
    }
    S.Now=Sample(S,S.Travel);
}

FFrame FServices::Sample(const FSchedule& S,double Clock)const
{
    FFrame Result;
    if(!S.Active())
    {
        const auto& Bay=Stops[S.Where];
        Result.At=Bay.At;Result.Yaw=FRotator(0,Bay.Heading,0);
        if(S.Boarding())Result.Lamps=2;
        return Result;
    }
    const auto& Link=Links[S.Legs[S.Leg].Drive];
    Clock=FMath::Clamp(Clock,0.,double(Link.Duration()));
    const bool Regional=!Link.Course.IsEmpty();
    const int32 I=Regional?Prior(Link.Course,Clock,[](const FTimedPose& K){return K.At;}):
        Prior(Link.Curve,Clock,[](const FPoint& K){return K.At;});
    const auto& A=Regional?Highway[Link.Course[I].Point]:Link.Curve[I];
    const auto& B=Regional?Highway[Link.Course[I+1].Point]:Link.Curve[I+1];
    const double From=Regional?Link.Course[I].At:A.At;
    const double Until=Regional?Link.Course[I+1].At:B.At;
    const double Dt=FMath::Max(.00001,Until-From);
    const FVector Delta=FVector(B.Position-A.Position);
    const double Mean=Delta.Size2D()/Dt;
    double F=(Clock-From)/Dt;
    double Velocity=Mean;
    if(Regional&&Mean>0.)
    {
        // Keep the surveyed path and arrival times exact. Blend speed
        // between successive sections, including the approach to a bend.
        // A harmonic mean keeps the Hermite curve monotone in each section.
        auto Knot=[&](int32 Adjacent)
        {
            if(Adjacent<0||Adjacent+1>=Link.Course.Num())return 0.;
            const auto& First=Link.Course[Adjacent];
            const auto& Last=Link.Course[Adjacent+1];
            const auto& P=Highway[First.Point];
            const auto& Q=Highway[Last.Point];
            if((int32(P.Flags)^int32(A.Flags))&1)return 0.; // stop to reverse
            const double Other=FVector(Q.Position-P.Position).Size2D()/FMath::Max(.00001,double(Last.At)-First.At);
            return 2.*Other/(Other+Mean);
        };
        const double D0=Knot(I-1),D1=Knot(I+1);
        const double T=FMath::Clamp(F,0.,1.);
        const double Quadratic=3.-2.*D0-D1,Cubic=D0+D1-2.;
        F=T*(D0+T*(Quadratic+T*Cubic));
        Velocity=Mean*FMath::Max(0.,D0+T*(2.*Quadratic+3.*T*Cubic));
    }
    Result.At=FMath::Lerp(FVector(A.Position),FVector(B.Position),F);
    Result.Yaw=FMath::Lerp(FRotator(A.Pitch,A.Yaw,A.Roll),FRotator(B.Pitch,B.Yaw,B.Roll),F);
    Result.Step=Delta.GetSafeNormal2D();
    Result.Speed=float(Velocity);
    Result.Lamps=int32(A.Flags);
    return Result;
}

FVector FServices::OnFoot(const FSchedule& S,double& Facing,float* Flight)const
{
    const auto& Place=Stops[S.Where];
    const auto& Work=S.Legs[S.Leg];
    const bool Arriving=S.Stage==EStage::Doorstep;
    const double Distance=FMath::Clamp(100.*S.Pace*(Arriving?S.Offset-Work.EndDrive-Board:
        S.Stage==EStage::Approach?Work.Walk-S.Offset:0.),0.,double(Place.Walk.Last()));
    const int32 I=Prior(Place.Walk,Distance,[](float V){return V;});
    const double Phase=(Distance-Place.Walk[I])/(Place.Walk[I+1]-Place.Walk[I]);
    const FVector A(Place.Line[I]),B(Place.Line[I+1]);
    if(Flight)
    {
        *Flight=0;
        // Only use a measured flight, never a kerb or a sloping road.
        const double Rise=FMath::Abs(B.Z-A.Z);
        if(Place.Interior&&I>=Place.Entrance&&FMath::Abs(Rise-190.)<=3.&&
           FMath::Abs(FVector::Dist2D(A,B)-596.)<=5.)
            *Flight=float(((B.Z>A.Z)==Arriving?1.:-1.)*(1.+(Arriving?Phase:1.-Phase)));
    }
    Facing=S.Boarding()?Place.Heading+90.:(Arriving?B-A:A-B).Rotation().Yaw;
    return FMath::Lerp(A,B,Phase);
}
}
