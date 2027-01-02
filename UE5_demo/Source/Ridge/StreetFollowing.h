#pragma once
#include "IslandTransit.h"

// Forward clearance along the actual lane, including its height. All
// distances are cm. A line tangent to the road would look into the next
// lane on a bend or miss a slowing vehicle farther down the same ramp.
namespace StreetYield
{
struct FProjection
{
    double Ahead=0.,Across=0.,Above=0.;
    FVector Heading=FVector::ZeroVector;
    FProjection(const FVector& At,const FVector& Along,const FVector& Target)
    {
        const FVector D=Target-At;
        Heading=Along;
        Ahead=Along|D;
        Across=Along.X*D.Y-Along.Y*D.X;
        Above=D.Z;
    }
};

struct FPreview
{
    struct FInterval
    {
        FVector Base,Axis;
        double Station,Length;
    };
    TArray<FInterval,TInlineAllocator<32>> Pieces;
    double Length=0.;

    void Add(const FVector& A,const FVector& B)
    {
        const double Distance=FVector::Dist2D(A,B);
        if(Distance<.01)return;
        Pieces.Add({A,(B-A)/Distance,Length,Distance});
        Length+=Distance;
    }

    void Follow(const IslandTransit::FServices& City,const IslandTransit::FSchedule& Plan,double Limit)
    {
        const auto& Progress=City.Links[Plan.Legs[Plan.Leg].Drive].Course;
        if(Progress.IsEmpty())return;
        int32 Lo=0,Hi=Progress.Num();
        while(Lo<Hi)
        {
            const int32 Mid=(Lo+Hi)/2;
            if(double(Progress[Mid].At)<=Plan.Travel)Lo=Mid+1;else Hi=Mid;
        }
        FVector Previous=Plan.Now.At;
        for(int32 I=Lo;I<Progress.Num()&&Length<Limit;++I)
        {
            const auto& Point=City.Highway[Progress[I].Point];
            if(int32(Point.Flags)&1)break;
            FVector Next(Point.Position);
            if(Plan.Now.Side!=0.)
            {
                const FVector Step=FRotator(0.,Point.Yaw,0.).Vector();
                Next+=FVector(-Step.Y,Step.X,0.)*Plan.Now.Side;
            }
            if(I+1<Progress.Num()&&FVector::DistSquared2D(Next,Previous)<FMath::Square(185.))continue;
            Add(Previous,Next);
            Previous=Next;
        }
    }

    // Sample the same curve used to see traffic. X/Y are measured in
    // horizontal centimetres and Z follows the deck, including its slope.
    bool Sample(double Distance,double Offset,FVector& Point,FVector& Forward)const
    {
        for(const FInterval& Part:Pieces)
        {
            if(Part.Station+Part.Length<Distance)continue;
            Point=Part.Base+Part.Axis*(Distance-Part.Station)+
                FVector(-Part.Axis.Y,Part.Axis.X,0.)*Offset;
            Forward=FVector(Part.Axis.X,Part.Axis.Y,0.);
            return true;
        }
        return false;
    }

    FProjection At(const IslandTransit::FFrame& Current,const FVector& Target)const
    {
        FProjection Result(Current.At,Current.Step,Target);
        if(Pieces.IsEmpty()||Result.Ahead< -260.)return Result;
        // Minimise horizontal distance to the polyline, then compare the
        // vertical separation at that station. An underpass stays separate.
        double Best=MAX_dbl;
        for(const FInterval& Part:Pieces)
        {
            const FVector D=Target-Part.Base;
            const double Along=D.X*Part.Axis.X+D.Y*Part.Axis.Y;
            const double T=FMath::Clamp(Along,0.,Part.Length);
            const double Gap=(D-Part.Axis*T).SizeSquared2D();
            if(Gap>=Best)continue;
            Best=Gap;
            Result.Ahead=Part.Station+Along;
            Result.Above=D.Z-T*Part.Axis.Z;
            Result.Across=Part.Axis.X*D.Y-Part.Axis.Y*D.X;
            Result.Heading=FVector(Part.Axis.X,Part.Axis.Y,0.);
        }
        return Result;
    }
};

// Reserve room for a lane change before and after a stationary car.
// Travel controls the offset. A car that stops midway holds its position.
constexpr double LaneChange=844.;
constexpr double PassStart=1460.;
inline double PassFraction(double Distance)
{
    const double T=FMath::Clamp(Distance/LaneChange,0.,1.);
    return T*T*(3.-2.*T);
}
inline double PassSlope(double Distance)
{
    const double T=FMath::Clamp(Distance/LaneChange,0.,1.);
    return T*(1.-T)*6./LaneChange;
}

// Blink into the passing lane and again before merging back. Keep the
// middle of the manoeuvre steady, without flashing both indicators.
inline int32 PassSignal(const IslandTransit::FSchedule& Trip,int32 Lamps)
{
    if(Trip.PassLength<=0.)return Lamps;
    const double Outward=Trip.PassLength-Trip.ShiftLeft;
    const int32 Running=Lamps&~12;
    if(Outward<LaneChange)return Running|(Trip.ShiftTo>0.?4:8);
    if(Trip.ShiftLeft<LaneChange+322.)return Running|(Trip.ShiftTo>0.?8:4);
    return Running;
}

// An abrupt slowdown up the queue changes the desired time gap in one
// frame. Ease off the throttle over the distance that is still free.
inline double FollowSpeed(double Desired,double Present,double LeadSpeed,double Room,double DeltaSeconds)
{
    if(Desired>=Present||Room<=0.||DeltaSeconds<=0.)return Desired;
    constexpr double Emergency=760.;
    const double Required=(Present*Present-LeadSpeed*LeadSpeed)/(2.*Room);
    const double Deceleration=FMath::Clamp(Required+42.,365.,Emergency);
    // Reserve one tick of travel before braking. An actual cut-in closer
    // than our stopping distance must still be allowed to slow us faster.
    const double Tick=Emergency*DeltaSeconds;
    const double Ceiling=FMath::Sqrt(LeadSpeed*LeadSpeed+2.*Emergency*Room+Tick*Tick)-Tick;
    return FMath::Max(Desired,FMath::Min(Ceiling,Present-Deceleration*DeltaSeconds));
}

// Maintain a following gap at cruise speed. On closing traffic, also
// budget for braking to the leading car's speed before its rear bumper.
inline double Headway(double Speed,double Ahead)
{
    const double Approach=FMath::Max(0.,Speed-Ahead);
    const double Stopping=Approach*(Speed+Ahead)/880.;
    return FMath::Min(4850.,FMath::Max(Speed*1.12+Approach*.54,Stopping+Speed*.22));
}

// The estate and logging crews use a separate door, vehicle and clock.
// Both drivers still see the same projected footprint on shared streets.
// The front and rear distances are measured from the car's route anchor.
struct FDriveGap
{
    double Width=0.,Reserve=0.,Clearance=0.,LeaderSpeed=0.;
    bool Occupied=false;

    FDriveGap(const FProjection& Seen,const FVector& Direction,double Speed,
              double HalfLength,double HalfWidth,double Front,double Side,bool Joining,double Approach)
    {
        if(FMath::Abs(Seen.Above)>172.||Seen.Ahead<0.)return;
        const double Align=Seen.Heading.X*Direction.X+Seen.Heading.Y*Direction.Y;
        const double Skew=Seen.Heading.X*Direction.Y-Seen.Heading.Y*Direction.X;
        Width=HalfWidth*FMath::Abs(Align)+HalfLength*FMath::Abs(Skew);
        const double Depth=HalfLength*FMath::Abs(Align)+HalfWidth*FMath::Abs(Skew);
        Reserve=Front+Depth+61.;
        Clearance=Seen.Ahead-Reserve;
        if(FMath::Abs(Seen.Across)<Width+Side+9.)
        {
            LeaderSpeed=Align>.8?FMath::Max(0.,Speed*Align):0.;
            Occupied=true;
            return;
        }
        // Give way before the nose enters a side street. Once a vehicle
        // is crossing, even the through driver has to respect its body.
        if(!Joining||FMath::Abs(Skew)<.25||Speed*Skew*Seen.Across>=0.)return;
        const double ToStreet=-Seen.Across/Skew;
        const double ToJunction=Seen.Ahead+ToStreet*Align;
        if(ToJunction<Front||ToJunction>2080.)return;
        const double Arrival=ToStreet/Speed;
        const double OwnArrival=ToJunction/FMath::Max(140.,Approach);
        if(Arrival>OwnArrival+1.36||Arrival<OwnArrival-1.21)return;
        Clearance=ToJunction-Front-Side-96.;
        Occupied=true;
    }
};
}

