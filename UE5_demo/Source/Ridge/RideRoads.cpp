#include "RideRoads.h"

namespace RideRoads
{
namespace
{
constexpr double Merge=200.,Spacing=400.;
struct FKey
{
    int32 X,Y,Z,H;
    bool operator==(const FKey& B)const{return X==B.X&&Y==B.Y&&Z==B.Z&&H==B.H;}
    friend uint32 GetTypeHash(const FKey& K)
    {
        return HashCombineFast(HashCombineFast(uint32(K.X)*73856093u,uint32(K.Y)*19349663u),uint32(K.Z*31+K.H));
    }
};
FIntPoint Bucket(const FVector& P)
{
    return FIntPoint(FMath::FloorToInt(P.X/FNetwork::Cell),FMath::FloorToInt(P.Y/FNetwork::Cell));
}
double Turned(double A,double B){return FMath::Abs(FMath::FindDeltaAngleDegrees(A,B));}

// Some of the city drives run through a private parking court. Its
// entrance has a short lowered apron with stalls on both sides of the
// aisle. A through trip should pay for the slow manoeuvre. Keep the link
// reachable for a home inside the court or a street with no other exit.
struct FParkingCourts
{
    TMap<FIntPoint,TArray<FVector>> Places;
    static FIntPoint CellFor(const FVector& Point)
    {
        return FIntPoint(FMath::FloorToInt(Point.X/1900.),FMath::FloorToInt(Point.Y/1900.));
    }
    float ApronCost(const FNode& Start,const FNode& End)const
    {
        const double Rise=FMath::Abs(Start.At.Z-End.At.Z);
        const double Span=FVector::Dist2D(Start.At,End.At);
        if(Rise<=6.5||Rise<=Span*.032||Places.IsEmpty())return 0.f;
        const FNode& Foot=Start.At.Z<End.At.Z?Start:End;
        const FIntPoint Home=CellFor(Foot.At);
        const FVector Across=FRotator(0.,Foot.Yaw+90.,0.).Vector();
        bool Left=false,Right=false;
        double Closest=1900.*1900.,Elevation=MAX_dbl,Offset=0.;
        for(int32 Y=-1;Y<=1;++Y)for(int32 X=-1;X<=1;++X)
        {
            const auto* Nearby=Places.Find(Home+FIntPoint(X,Y));
            if(!Nearby)continue;
            for(const FVector& Slot:*Nearby)
            {
                const FVector Delta=Slot-Foot.At;
                const double Square=Delta.SizeSquared2D();
                if(Square>=1900.*1900.)continue;
                const double Lateral=Across|Delta;
                if(Square<Closest){Closest=Square;Elevation=FMath::Abs(Delta.Z);Offset=FMath::Abs(Lateral);}
                if(Square>=1500.*1500.||FMath::Abs(Delta.Z)>=6.4)continue;
                if(Lateral< -300.)Left=true;
                if(Lateral>300.)Right=true;
            }
        }
        if(Left&&Right&&Closest<1210.*1210.&&Elevation<5.8&&Rise>Span*.043)return 21000.f;
        // The outside edge of a large forecourt can have bays on one
        // side only. A full-height kerb dropping to the level of the
        // parking strip is still a poor shortcut along a through road.
        if(Rise>11.8&&Closest<1825.*1825.&&Offset>640.&&Elevation<3.4)return 6350.f;
        return 0.f;
    }
};
}

FVector FTrack::At(double Along)const
{
    if(Points.IsEmpty())return FVector::ZeroVector;
    const double U=FMath::Clamp(Along/Step,0.,double(Points.Num()-1));
    const int I=FMath::Min(int(U),Points.Num()-1),J=FMath::Min(I+1,Points.Num()-1);
    return FMath::Lerp(Points[I],Points[J],U-I);
}
double FTrack::LimitAt(double Along)const
{
    if(Limit.IsEmpty())return 0.;
    const double U=FMath::Clamp(Along/Step,0.,double(Limit.Num()-1));
    const int I=FMath::Min(int(U),Limit.Num()-1),J=FMath::Min(I+1,Limit.Num()-1);
    return FMath::Lerp(double(Limit[I]),double(Limit[J]),U-I);
}
void FTrack::StopAt(double Along)
{
    const int Last=FMath::Clamp(FMath::CeilToInt(Along/Step),0,Points.Num()-1);
    if(Points.IsEmpty()||Last>=Points.Num()-1)return;
    Points.SetNum(Last+1);Limit.SetNum(Last+1);
    Limit[Last]=0.f;
    for(int I=Last-1;I>=0;--I)
        Limit[I]=FMath::Min(Limit[I],float(FMath::Sqrt(FMath::Square(double(Limit[I+1]))+2.*Brake*Step)));
}
void FTrack::Build(const TArray<FVector>& Raw,TConstArrayView<uint8> Survey,double ExitSpeed)
{
    Points.Reset();Limit.Reset();
    if(Raw.Num()<2)return;
    const bool HasSurvey=Survey.Num()==Raw.Num();
    TArray<float> Weights;
    double Carry=0.;
    for(int I=0;I+1<Raw.Num();++I)
    {
        const double Span=FVector::Dist2D(Raw[I],Raw[I+1]);
        for(;Carry<Span;Carry+=Step)
        {
            Points.Add(FMath::Lerp(Raw[I],Raw[I+1],Carry/Span));
            if(HasSurvey)Weights.Add(Survey[I]&&Survey[I+1]?1.f:0.f);
        }
        Carry-=Span;
    }
    Points.Add(Raw.Last());
    if(HasSurvey)
    {
        Weights.Add(0.f);
        const TArray<float> Source=Weights;
        for(int I=0;I<Source.Num();++I)
        {
            float Amount=0.f;
            for(int J=FMath::Max(0,I-3);J<=FMath::Min(Source.Num()-1,I+3);++J)Amount+=Source[J];
            Weights[I]=Amount/7.f;
        }
    }
    // Use the full filter only at legacy joins. A seven metre window
    // cuts across a surveyed bend and can run a wheel over the kerb.
    // Blend into the surveyed street over the first few metres.
    for(int Pass=0;Pass<3;++Pass)
    {
        const TArray<FVector> Old=Points;
        for(int I=1;I+1<Points.Num();++I)
        {
            const int R=FMath::Min3(3,I,Points.Num()-1-I);
            FVector Sum=FVector::ZeroVector;
            for(int J=-R;J<=R;++J)Sum+=Old[I+J];
            Points[I]=Sum/(2*R+1);
            if(HasSurvey&&Weights[I]>0.f)
            {
                const FVector Local=(Old[I-1]+Old[I]*2.+Old[I+1])*.25;
                Points[I]=FMath::Lerp(Points[I],Local,double(Weights[I]));
            }
        }
    }
    Limit.Init(float(Top),Points.Num());
    // Only interior points have two tangents. Comparing the incoming
    // tangent with an empty outgoing segment creates a fictitious right
    // angle and brakes a car that is merging onto a straight road.
    for(int I=1;I+1<Points.Num();++I)
    {
        const int A=FMath::Max(0,I-4),B=FMath::Min(Points.Num()-1,I+4);
        if(B-A<4)continue;
        const FVector U=(Points[I]-Points[A]).GetSafeNormal2D(),V=(Points[B]-Points[I]).GetSafeNormal2D();
        const double Angle=FMath::Acos(FMath::Clamp(U|V,-1.,1.))/((B-A)*.5*Step);
        if(Angle>1.e-7)Limit[I]=float(FMath::Clamp(FMath::Sqrt(235./Angle),190.,Top));
    }
    Limit.Last()=FMath::Min(Limit.Last(),float(FMath::Max(0.,ExitSpeed)));
    for(int I=Limit.Num()-2;I>=0;--I)
        Limit[I]=FMath::Min(Limit[I],float(FMath::Sqrt(FMath::Square(double(Limit[I+1]))+2.*Brake*Step)));
}

void FNetwork::Build(const TArray<IslandTransit::FLink>& Links,TConstArrayView<IslandTransit::FLink> Highways,
                     TConstArrayView<IslandTransit::FStop> Bays)
{
    Nodes.Reset();Edges.Reset();First.Reset();Cells.Reset();
    TMap<FKey,int32> Known;
    TArray<TArray<FEdge,TInlineAllocator<2>>> Next;
    auto Join=[&](int32 A,int32 B,double Cost)
    {
        if(A==B||A<0||B<0)return;
        for(auto& E:Next[A])if(E.To==B){E.Cost=FMath::Min(E.Cost,float(Cost));return;}
        Next[A].Add({B,float(Cost)});
    };
    // The island survey has explicit junction arcs. Use the exact ends to
    // meet at forks even where adjacent headings straddle a 22.5 degree bin.
    TMap<FIntVector,int32> Ends;
    TMap<FKey,int32> Streets;
    // The old city grid can suggest a turn across a parallel street.
    // Suppress that shortcut on both approaches to a surveyed junction,
    // including the part of the approach owned by the old grid.
    TSet<FIntPoint> Approaches;
    StreetSurvey=false;
    auto Sector=[](const FVector& P)
    {
        constexpr double Size=8600.;
        return FIntPoint(FMath::FloorToInt(P.X/Size),FMath::FloorToInt(P.Y/Size));
    };
    for(int32 L=0;L<Links.Num()+Highways.Num();++L)
    {
        const bool Regional=L>=Links.Num();
        const auto& Link=Regional?Highways[L-Links.Num()]:Links[L];
        int32 Last=INDEX_NONE;
        for(int I=0;I+1<Link.Curve.Num();++I)
        {
            const FVector A(Link.Curve[I].Position),B(Link.Curve[I+1].Position);
            // Backing out of a bay is private to that bay.
            if(int32(Link.Curve[I].Flags)&1){Last=INDEX_NONE;continue;}
            const double Span=FVector::Dist2D(A,B);
            if(Span<1.)continue;
            const double Yaw=(B-A).Rotation().Yaw;
            const int H=((FMath::RoundToInt(Yaw/22.5)%16)+16)%16;
            const int Count=FMath::Max(1,FMath::CeilToInt(Span/Spacing));
            const bool EndPoint=Regional&&I+2==Link.Curve.Num();
            for(int K=0;K<Count+int(EndPoint);++K)
            {
                const FVector P=FMath::Lerp(A,B,double(K)/Count);
                const bool Terminal=Regional&&((!I&&!K)||K==Count);
                // A survey includes the position at both ends of every
                // turn, sometimes sampled every few centimetres. Do not
                // collapse adjacent lanes, merge a ramp into the street
                // below it, or pull the path off the measured centreline.
                if(Regional&&!Terminal&&Last>=0&&FVector::DistSquared2D(P,Nodes[Last].At)<64.*64.)continue;
                const double Band=Regional?16.:Merge;
                const double Lift=Regional?12.:300.;
                const FKey Key{FMath::FloorToInt32(P.X/Band),FMath::FloorToInt32(P.Y/Band),FMath::FloorToInt32(P.Z/Lift),H};
                auto& Cache=Regional?Streets:Known;
                const int32* Found=Cache.Find(Key);
                int32 Node=Found?*Found:INDEX_NONE;
                const FIntVector Joint(FMath::RoundToInt32(P.X),FMath::RoundToInt32(P.Y),FMath::RoundToInt32(P.Z));
                if(Terminal)
                {
                    const int32* Exact=Ends.Find(Joint);
                    if(Exact&&Turned(Yaw,Nodes[*Exact].Yaw)<51.)Node=*Exact;
                }
                if(Node<0)
                {
                    Node=Nodes.Add({P,float(Yaw),Regional});
                    Cache.Add(Key,Node);Next.AddDefaulted();
                    Cells.FindOrAdd(Bucket(P)).Add(Node);
                }
                if(Regional&&(int32(Link.Curve[I].Flags)&32)!=0)
                {
                    Nodes[Node].CityStreet=true;
                    StreetSurvey=true;
                }
                if(Terminal)
                {
                    Nodes[Node].Junction=true;
                    Ends.Add(Joint,Node);
                    const FIntPoint At=Sector(P);
                    for(int Y=-1;Y<=1;++Y)for(int X=-1;X<=1;++X)
                        Approaches.Add(At+FIntPoint(X,Y));
                }
                if(Last>=0)Join(Last,Node,FVector::Dist(Nodes[Last].At,Nodes[Node].At));
                Last=Node;
            }
        }
    }
    // Only the city archive needs inferred connections. Island roads
    // already have both ends, explicit turns and private side entrances.
    for(int32 I=0;I<Nodes.Num();++I)
    {
        if(Nodes[I].Surveyed&&!Nodes[I].Junction)continue;
        const FVector P=Nodes[I].At,U=FRotator(0,Nodes[I].Yaw,0).Vector(),V(-U.Y,U.X,0.);
        const FIntPoint Home=Bucket(P);
        const bool LocalTurn=!Nodes[I].Surveyed&&!Approaches.Contains(Sector(P));
        int32 Back=INDEX_NONE;
        double Best=MAX_dbl;
        for(int Y=-1;Y<=1;++Y)for(int X=-1;X<=1;++X)
        {
            const auto* Near=Cells.Find(Home+FIntPoint(X,Y));
            if(!Near)continue;
            for(int32 J:*Near)
            {
                if(Nodes[J].Surveyed&&(Nodes[I].Surveyed||(!Nodes[J].Junction&&!Nodes[J].CityStreet)))continue;
                const FVector D=Nodes[J].At-P;
                if(J==I||FMath::Abs(D.Z)>60.)continue;
                const double Along=D|U,Side=D|V,Angle=Turned(Nodes[I].Yaw,Nodes[J].Yaw);
                if(Nodes[I].Surveyed||Nodes[J].Surveyed)
                {
                    // The two surveys follow the same street through
                    // town. Join them in the direction of travel, with a
                    // few metres to settle on the lane. Never infer a
                    // turn onto an adjacent bridge or a private arrival.
                    if(Nodes[J].CityStreet&&Angle<18.&&FMath::Abs(D.Z)<37.&&
                       FMath::Abs(Along)>81.&&D.SizeSquared2D()<381.*381.&&
                       FMath::Abs(Side)<FMath::Min(83.,FMath::Abs(Along)*.277))
                    {
                        if(Along>0.)Join(I,J,D.Size()+176.);
                        else Join(J,I,D.Size()+16200.);
                    }
                    if(Nodes[J].Surveyed&&!Nodes[J].Junction)continue;
                    // A route within the core can leave the arterial
                    // grid here. Through trips prefer the checked turns.
                    if(Angle<28.&&D.SizeSquared2D()<411.*411.&&
                       ((Along>=32.&&FMath::Abs(Side)<Along*.56)||D.SizeSquared2D()<38.*38.))
                    {
                        Join(I,J,D.Size()+(Nodes[I].Surveyed?178000.:180.));
                    }
                    continue;
                }
                if(Angle<23.&&Along>60.&&D.SizeSquared2D()<290.*290.&&FMath::Abs(Side)<Along*.62)
                    Join(I,J,D.Size()*1.3+60.);
                // Traffic keeps right, so the opposite lane is on the left.
                if(LocalTurn&&!Nodes[J].Surveyed&&Angle>157.&&FMath::Abs(Along)<190.&&
                   Side<(Highways.IsEmpty()?-280.:-490.)&&Side>-900.)
                {
                    const double Score=FMath::Abs(Along)+FMath::Abs(-Side-520.)*.6;
                    if(Score<Best){Best=Score;Back=J;}
                }
            }
        }
        if(Back>=0&&I%3==0)Join(I,Back,Highways.IsEmpty()?26000.:84000.);
    }
    FParkingCourts Courts;
    if(StreetSurvey)
    {
        for(const auto& Bay:Bays)
            if(!Bay.Shore)Courts.Places.FindOrAdd(FParkingCourts::CellFor(Bay.At)).Add(Bay.At);
    }
    First.SetNumUninitialized(Nodes.Num()+1);
    for(int32 I=0;I<Nodes.Num();++I)
    {
        // Use the slower residential grid for the last few streets of
        // a trip. Avoid replacing a through lane with parking manoeuvres
        // simply because they cut a few metres off a corner.
        if(StreetSurvey&&!Nodes[I].Surveyed)
        {
            for(auto& Link:Next[I])
            {
                const FNode& Target=Nodes[Link.To];
                if(Target.Surveyed)continue;
                Link.Cost*=1.27f;
                Link.Cost+=Courts.ApronCost(Nodes[I],Target);
            }
        }
        First[I]=Edges.Num();
        Edges.Append(Next[I]);
    }
    First.Last()=Edges.Num();
}

int32 FNetwork::Nearest(const FVector& At,double Yaw,double Range,double Turn)const
{
    int32 Best=INDEX_NONE;
    double Score=MAX_dbl;
    const FVector U=FRotator(0,Yaw,0).Vector();
    const FIntPoint Home=Bucket(At);
    const int R=FMath::CeilToInt(Range/Cell);
    for(int Y=-R;Y<=R;++Y)for(int X=-R;X<=R;++X)
    {
        const auto* Near=Cells.Find(Home+FIntPoint(X,Y));
        if(!Near)continue;
        for(int32 I:*Near)
        {
            const FVector D=Nodes[I].At-At;
            const double Along=D|U,Angle=Turned(Yaw,Nodes[I].Yaw),Side=(D-U*Along).Size2D();
            if(D.SizeSquared2D()>Range*Range||FMath::Abs(D.Z)>260.||Angle>Turn||Along<250.||Side>Along*.7)continue;
            // The nearest forward sample may be 4 m away. Keep the car
            // on the lane under it even when a neighbouring lane happens
            // to have a sample a little closer along the street.
            const double S=Nodes[I].Surveyed?
                (D.Size2D()+Side*7.5+Angle*6.+FMath::Abs(D.Z)*1.6)*.76:
                D.Size2D()+Side*3.+Angle*6.;
            if(S<Score){Score=S;Best=I;}
        }
    }
    return Best;
}

TArray<FReturnLane> RemainingLanes(const IslandTransit::FServices& Services,const IslandTransit::FSchedule& Owner)
{
    TArray<FReturnLane> Choices;
    if(!Owner.Active()||!Owner.Legs.IsValidIndex(Owner.Leg))return Choices;
    const int32 Drive=Owner.Legs[Owner.Leg].Drive;
    if(!Services.Links.IsValidIndex(Drive))return Choices;
    const auto& Link=Services.Links[Drive];
    const bool ViaCoast=!Link.Course.IsEmpty();
    const int32 Count=ViaCoast?Link.Course.Num():Link.Curve.Num();
    auto Point=[&](int32 I)->const IslandTransit::FPoint&
    {
        return ViaCoast?Services.Highway[Link.Course[I].Point]:Link.Curve[I];
    };
    auto Clock=[&](int32 I)->double{return ViaCoast?Link.Course[I].At:Point(I).At;};
    // Keep the entire private parking manoeuvre under the original clock.
    // Don't aim at a stall, the reverse leg, or a point mid-turn.
    double Distance=0.,Next=360.;
    for(int32 I=1;I+1<Count;++I)
    {
        const double Seconds=Clock(I);
        if(Seconds<=Owner.Travel)continue;
        const auto& A=Point(I-1);
        const auto& B=Point(I);
        const auto& C=Point(I+1);
        const FVector Intro=FVector(B.Position)-FVector(A.Position);
        const FVector Leave=FVector(C.Position)-FVector(B.Position);
        const double Part=FMath::Min(1.,(Seconds-Owner.Travel)/FMath::Max(.0001,Seconds-Clock(I-1)));
        Distance+=Intro.Size2D()*Part;
        if(Distance<Next||Seconds>Link.Duration()-2.6)continue;
        if((int32(A.Flags)|int32(B.Flags)|int32(C.Flags))&1)continue;
        if((Intro.GetSafeNormal2D()|Leave.GetSafeNormal2D())<.985)continue;
        const double TravelSpeed=Leave.Size2D()/FMath::Max(.0001,Clock(I+1)-Seconds);
        if(TravelSpeed<225.)continue;
        Choices.Add({FVector(B.Position),Leave.Rotation().Yaw,Seconds-Owner.Travel,Distance,TravelSpeed});
        Next=Distance+200.;
    }
    return Choices;
}

FRoute FNetwork::Plan(const FVector& At,double Yaw,const FVector2D& Goal,
                      TConstArrayView<FReturnLane> Continuations,double Spent)const
{
    FRoute Out;
    const int32 Start=Nearest(At,Yaw,1600.,48.);
    if(Start<0||First.Num()!=Nodes.Num()+1)return Out;
    struct FOpen{float Cost;int32 Node;};
    auto Less=[](const FOpen& A,const FOpen& B){return A.Cost<B.Cost;};
    TArray<float> Cost;Cost.Init(MAX_flt,Nodes.Num());
    TArray<int32> From;From.Init(INDEX_NONE,Nodes.Num());
    TArray<FOpen> Open;
    Cost[Start]=0.f;Open.HeapPush(FOpen{0.f,Start},Less);
    int32 Best=Start,Kerb=INDEX_NONE;
    double Score=MAX_dbl,KerbCost=MAX_dbl;
    while(Open.Num())
    {
        FOpen Now;Open.HeapPop(Now,Less,EAllowShrinking::No);
        if(Now.Cost>Cost[Now.Node])continue;
        const double Gap=(FVector2D(Nodes[Now.Node].At)-Goal).Size();
        // Do not prefer an inaccessible shore to a destination across
        // the strait just because the detour to a real bridge is long.
        const double S=Gap+FMath::Min(double(Now.Cost)*.04,3400.);
        if(S<Score){Score=S;Best=Now.Node;}
        // Several arms of a roundabout can all be within a car width
        // of the pin. An extra metre on foot should not send the driver
        // kilometres around the coast to approach from the other side.
        if(Gap<=300.)
        {
            const double Price=double(Now.Cost)+Gap*40.;
            if(Price<KerbCost){KerbCost=Price;Kerb=Now.Node;}
        }
        for(int32 E=First[Now.Node];E<First[Now.Node+1];++E)
        {
            const auto& Edge=Edges[E];
            // Turning back costs time at a junction. Prefer a loop if it is not much longer.
            const float C=Now.Cost+Edge.Cost+(From[Now.Node]>=0&&From[From[Now.Node]]==Edge.To?12000.f:0.f);
            if(C>=Cost[Edge.To])continue;
            Cost[Edge.To]=C;From[Edge.To]=Now.Node;
            Open.HeapPush(FOpen{C,Edge.To},Less);
        }
    }
    if(Kerb!=INDEX_NONE&&(FVector2D(Nodes[Best].At)-Goal).SizeSquared()<=300.*300.)Best=Kerb;
    // For an empty car a drop-off can already be halfway to work.
    // Search the same directed graph once. Prefer a short approach plus
    // the remaining distance of the duty, on the correct level and lane.
    const FReturnLane* ResumeAt=nullptr;
    double ReturnCost=MAX_dbl;
    bool FoundNearby=false;
    // Test the displacement that was actually driven, not the speed
    // profile of a different journey. A lightly loaded inbound street
    // can be tens of seconds quicker than the scheduled route. Allow a
    // few metres for the initial pull-over and the seat offset.
    const bool ReachedDropoff=(FVector2D(At)-Goal).Size()<=Spent*FTrack::Top+620.;
    for(const FReturnLane& Lane:Continuations)
    {
        if(!ReachedDropoff)break;
        const FVector Fwd=FRotator(0.,Lane.Yaw,0.).Vector();
        const FIntPoint Bin=Bucket(Lane.At);
        for(int32 Y=-1;Y<=1;++Y)for(int32 X=-1;X<=1;++X)
        {
            const auto* Candidates=Cells.Find(Bin+FIntPoint(X,Y));
            if(!Candidates)continue;
            for(int32 I:*Candidates)
            {
                if(From[I]<0||Cost[I]==MAX_flt)continue;
                const FVector ToLane=Lane.At-Nodes[I].At;
                // Cover one complete 4 m sampling interval after the
                // lead-in, even at the largest permitted side offset.
                // Otherwise regular waypoints fall in a blind interval
                // and the owner passes a long row of valid joins.
                constexpr double LeadIn=150.,Reach=Spacing+LeadIn+4.;
                if(FMath::Abs(ToLane.Z)>34.||ToLane.SizeSquared2D()>Reach*Reach)continue;
                const double Forward=ToLane|Fwd;
                if(Forward<LeadIn||FMath::Abs(ToLane.Z)>Forward*.27)continue;
                const double Lateral=FMath::Abs(ToLane.X*Fwd.Y-ToLane.Y*Fwd.X);
                if(Lateral>FMath::Min(41.,Forward*.135)||Turned(Nodes[I].Yaw,Lane.Yaw)>11.)continue;
                const FVector Approach=(Nodes[I].At-Nodes[From[I]].At).GetSafeNormal2D();
                if((Approach|Fwd)<.974)continue;
                // If the passenger left us on our own road, hand the
                // car back to the owner here. Do not take a city
                // shortcut to skip a long bend in the rest of the job.
                // The prefix price includes parking and turn penalties.
                const double Prefix=double(Cost[I])+Forward;
                const bool Nearby=Prefix<=4200.&&Turned(Yaw,Lane.Yaw)<24.;
                const double Price=Prefix+Lateral*4.+FMath::Abs(ToLane.Z)*.8-
                    (Nearby?.32:.943)*Lane.Distance;
                if((Nearby&&!FoundNearby)||(Nearby==FoundNearby&&Price<ReturnCost))
                {
                    FoundNearby=Nearby;
                    ReturnCost=Price;
                    Best=I;
                    ResumeAt=&Lane;
                }
            }
        }
    }
    TArray<int32> Chain;
    for(int32 I=Best;I>=0;I=From[I])Chain.Add(I);
    Out.Points.Add(At);
    Out.Points.Add(At+FRotator(0,Yaw,0).Vector()*160.);
    Out.Survey.Init(0,2);
    for(int I=Chain.Num()-1;I>=0;--I)
    {
        const auto& Waypoint=Nodes[Chain[I]];
        FVector RoadPoint=Waypoint.At;
        // At the old fishing quay the eastbound lane follows a sloping
        // timber rail. Merging points into the city grid can shave the
        // bend. Ease left along that lane, leaving the road below alone.
        if(StreetSurvey&&!Waypoint.Surveyed&&FMath::Abs(RoadPoint.X-24334.)<1700.&&
           FMath::Abs(RoadPoint.Z-1179.)<110.&&Turned(Waypoint.Yaw,22.83)<24.)
        {
            const FVector Rail(24334.,214143.,1179.);
            const double Distance=FVector::Dist2D(RoadPoint,Rail);
            const double Blend=1.-FMath::SmoothStep(495.,1690.,Distance);
            const double Departure=FMath::SmoothStep(200.,1020.,FVector::Dist2D(At,RoadPoint));
            RoadPoint+=FVector(.388,-.922,0.)*(74.*Blend*Departure);
        }
        Out.Points.Add(RoadPoint);
        Out.Survey.Add(Waypoint.Surveyed?1:0);
    }
    if(ResumeAt)
    {
        Out.Points.Add(ResumeAt->At);
        Out.Survey.Add(Nodes[Best].Surveyed?1:0);
        Out.Advance=ResumeAt->Advance;
        Out.ExitSpeed=FMath::Min(FTrack::Top,ResumeAt->Speed);
    }
    for(int I=1;I<Out.Points.Num();++I)Out.Length+=FVector::Dist2D(Out.Points[I-1],Out.Points[I]);
    Out.Short=ResumeAt?0.:(FVector2D(Nodes[Best].At)-Goal).Size();
    return Out;
}
}
