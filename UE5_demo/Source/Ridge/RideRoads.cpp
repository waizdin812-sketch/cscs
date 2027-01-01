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
void FTrack::Build(const TArray<FVector>& Raw)
{
    Points.Reset();Limit.Reset();
    if(Raw.Num()<2)return;
    double Carry=0.;
    for(int I=0;I+1<Raw.Num();++I)
    {
        const double Span=FVector::Dist2D(Raw[I],Raw[I+1]);
        for(;Carry<Span;Carry+=Step)Points.Add(FMath::Lerp(Raw[I],Raw[I+1],Carry/Span));
        Carry-=Span;
    }
    Points.Add(Raw.Last());
    // Two passes round the joins between recorded drives. The ends stay put.
    for(int Pass=0;Pass<3;++Pass)
    {
        const TArray<FVector> Old=Points;
        for(int I=1;I+1<Points.Num();++I)
        {
            const int R=FMath::Min3(3,I,Points.Num()-1-I);
            FVector Sum=FVector::ZeroVector;
            for(int J=-R;J<=R;++J)Sum+=Old[I+J];
            Points[I]=Sum/(2*R+1);
        }
    }
    Limit.Init(float(Top),Points.Num());
    for(int I=0;I<Points.Num();++I)
    {
        const int A=FMath::Max(0,I-4),B=FMath::Min(Points.Num()-1,I+4);
        if(B-A<4)continue;
        const FVector U=(Points[I]-Points[A]).GetSafeNormal2D(),V=(Points[B]-Points[I]).GetSafeNormal2D();
        const double Angle=FMath::Acos(FMath::Clamp(U|V,-1.,1.))/((B-A)*.5*Step);
        if(Angle>1.e-7)Limit[I]=float(FMath::Clamp(FMath::Sqrt(235./Angle),190.,Top));
    }
    Limit.Last()=0.f;
    for(int I=Limit.Num()-2;I>=0;--I)
        Limit[I]=FMath::Min(Limit[I],float(FMath::Sqrt(FMath::Square(double(Limit[I+1]))+2.*Brake*Step)));
}

void FNetwork::Build(const TArray<IslandTransit::FLink>& Links,TConstArrayView<IslandTransit::FLink> Highways)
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
                const FKey Key{FMath::FloorToInt32(P.X/Merge),FMath::FloorToInt32(P.Y/Merge),FMath::FloorToInt32(P.Z/300.),H};
                int32* Found=Known.Find(Key);
                int32 Node=Found?*Found:INDEX_NONE;
                const bool Terminal=Regional&&((!I&&!K)||K==Count);
                const FIntVector Joint(FMath::RoundToInt32(P.X),FMath::RoundToInt32(P.Y),FMath::RoundToInt32(P.Z));
                if(Terminal)
                {
                    const int32* Exact=Ends.Find(Joint);
                    if(Exact&&Turned(Yaw,Nodes[*Exact].Yaw)<51.)Node=*Exact;
                }
                if(Node<0)
                {
                    Node=Nodes.Add({P,float(Yaw),Regional});
                    Known.Add(Key,Node);Next.AddDefaulted();
                    Cells.FindOrAdd(Bucket(P)).Add(Node);
                }
                if(Regional)Nodes[Node].Surveyed=true;
                if(Terminal)Ends.Add(Joint,Node);
                if(Last>=0)Join(Last,Node,FVector::Dist(Nodes[Last].At,Nodes[Node].At));
                Last=Node;
            }
        }
    }
    // Neighbouring drives rarely share an exact point. Let traffic change
    // between parallel curves, and turn back where two lanes lie side by side.
    for(int32 I=0;I<Nodes.Num();++I)
    {
        const FVector P=Nodes[I].At,U=FRotator(0,Nodes[I].Yaw,0).Vector(),V(-U.Y,U.X,0.);
        const FIntPoint Home=Bucket(P);
        int32 Back=INDEX_NONE;
        double Best=MAX_dbl;
        for(int Y=-1;Y<=1;++Y)for(int X=-1;X<=1;++X)
        {
            const auto* Near=Cells.Find(Home+FIntPoint(X,Y));
            if(!Near)continue;
            for(int32 J:*Near)
            {
                const FVector D=Nodes[J].At-P;
                if(J==I||FMath::Abs(D.Z)>60.)continue;
                const double Along=D|U,Side=D|V,Angle=Turned(Nodes[I].Yaw,Nodes[J].Yaw);
                if(Angle<23.&&Along>60.&&D.SizeSquared2D()<290.*290.&&FMath::Abs(Side)<Along*.62)
                    Join(I,J,D.Size()*1.3+60.);
                // Traffic keeps right, so the opposite lane is on the left.
                if(!Nodes[I].Surveyed&&!Nodes[J].Surveyed&&Angle>157.&&FMath::Abs(Along)<190.&&Side<-280.&&Side>-900.)
                {
                    const double Score=FMath::Abs(Along)+FMath::Abs(-Side-520.)*.6;
                    if(Score<Best){Best=Score;Back=J;}
                }
            }
        }
        if(Back>=0&&I%3==0)Join(I,Back,26000.);
    }
    First.SetNumUninitialized(Nodes.Num()+1);
    for(int32 I=0;I<Nodes.Num();++I){First[I]=Edges.Num();Edges.Append(Next[I]);}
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
            const double S=D.Size2D()+Side*3.+Angle*6.;
            if(S<Score){Score=S;Best=I;}
        }
    }
    return Best;
}

FRoute FNetwork::Plan(const FVector& At,double Yaw,const FVector2D& Goal)const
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
    int32 Best=Start;
    double Score=MAX_dbl;
    while(Open.Num())
    {
        FOpen Now;Open.HeapPop(Now,Less,EAllowShrinking::No);
        if(Now.Cost>Cost[Now.Node])continue;
        const double Gap=(FVector2D(Nodes[Now.Node].At)-Goal).Size();
        // Do not prefer an inaccessible shore to a destination across
        // the strait just because the detour to a real bridge is long.
        const double S=Gap+FMath::Min(double(Now.Cost)*.04,3400.);
        if(S<Score){Score=S;Best=Now.Node;}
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
    TArray<int32> Chain;
    for(int32 I=Best;I>=0;I=From[I])Chain.Add(I);
    Out.Points.Add(At);
    Out.Points.Add(At+FRotator(0,Yaw,0).Vector()*160.);
    for(int I=Chain.Num()-1;I>=0;--I)Out.Points.Add(Nodes[Chain[I]].At);
    for(int I=1;I<Out.Points.Num();++I)Out.Length+=FVector::Dist2D(Out.Points[I-1],Out.Points[I]);
    Out.Short=(FVector2D(Nodes[Best].At)-Goal).Size();
    return Out;
}
}
