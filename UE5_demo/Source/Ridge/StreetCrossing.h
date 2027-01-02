#pragma once
#include "StreetFollowing.h"
#include "RideRoads.h"
#include "ShoreCars.h"
#include "Components/BoxComponent.h"

// Two drivers can approach on separate lanes, then sweep across one
// another on a left turn. Compare the bodies along both turns, including
// the rear overhang. A test against the current tangent misses that case.
namespace StreetYield
{
// Horizontal separating axes of the two bodies. Both directions are
// normalised on the road plane. Delta joins rectangle centres, which
// differ from route anchors on cars with unequal overhangs.
inline bool BodiesMeet(const FVector& Delta,const FVector& Ahead,double Length,double Width,
                       const FVector& Across,double OtherLength,double OtherWidth)
{
    const double Cos=FMath::Abs(Ahead|Across);
    const double Sin=FMath::Abs(Ahead.X*Across.Y-Ahead.Y*Across.X);
    return FMath::Abs(Ahead.X*Delta.Y-Ahead.Y*Delta.X)<=Width+Cos*OtherWidth+Sin*OtherLength&&
           FMath::Abs(Across.X*Delta.Y-Across.Y*Delta.X)<=OtherWidth+Cos*Width+Sin*Length&&
           FMath::Abs(Ahead|Delta)<=Length+Cos*OtherLength+Sin*OtherWidth&&
           FMath::Abs(Across|Delta)<=OtherLength+Cos*Length+Sin*Width;
}

struct FVehicleSize
{
    double Nose=245.,Tail=245.,HalfWidth=99.;
    double Offset()const{return (Nose-Tail)*.5;}

    static FVehicleSize Measured(const UBoxComponent* Hull)
    {
        if(!Hull)return {};
        // Undo the small inset used for pedestrian collision on street
        // vehicles. The overhang matters more than the axle spacing here.
        const auto Extent=Hull->GetUnscaledBoxExtent();
        const double Shift=Hull->GetRelativeLocation().X;
        return {Extent.X/.972+Shift,Extent.X/.972-Shift,Extent.Y+3.};
    }

    bool Occupied(const FVector& Origin,const FVector& Forward,const FVehicleSize& Other,
                  const FVector& OtherOrigin,const FVector& OtherForward)const
    {
        const FVector Separation=OtherOrigin-Origin;
        if(FMath::Abs(Separation.Z)>172.)return false;
        const FVector Delta=Separation+OtherForward*Other.Offset()-Forward*Offset();
        return BodiesMeet(Delta,Forward,(Nose+Tail)*.5+29.,HalfWidth+13.,OtherForward,
                          (Other.Nose+Other.Tail)*.5+29.,Other.HalfWidth+13.);
    }
};

struct FStreetPath
{
    struct FPlace
    {
        FVector Centre,Forward;
        double Distance,Seconds;
    };
    TArray<FPlace,TInlineAllocator<64>> Trace;
    static constexpr double EndBuffer=29.,SideBuffer=13.;
    // At a pair of bends a vehicle can leave the shared lane, then
    // cross the oncoming lane again when it enters a driveway. Include
    // that second turn before either driver commits to the first one.
    // The slower, final turn into a parking space needs time as well
    // as distance. Stop the search inside the local traffic radius.
    static constexpr double Sight=9640.,PreviewTime=11.5;
    static constexpr int32 PreviewLimit=184;
    // Skip whole stretches of the other lane when its bends are well
    // outside the combined body radius. Keep the original order of
    // both traces when testing the remaining pairs.
    static constexpr int32 GroupSize=12;
    TArray<FBox,TInlineAllocator<16>> Sections;
    enum class EBayMove : uint8 { Through,Leaving,Arriving };
    EBayMove BayMove=EBayMove::Through;
    double HalfLength=0.,HalfWidth=0.;
    FBox Bounds=FBox(ForceInit);

    void Begin(const FVehicleSize& Body)
    {
        Trace.Reset();
        Sections.Reset();
        BayMove=EBayMove::Through;
        Bounds=FBox(ForceInit);
        // Allow for the interval between successive footprints and the
        // sweep of a corner. The box faces still follow the car on bends.
        HalfLength=(Body.Nose+Body.Tail)*.5+EndBuffer;
        HalfWidth=Body.HalfWidth+SideBuffer;
    }
    void Point(const FVector& Origin,const FVector& Forward,double Offset,double Distance,double Seconds)
    {
        const FVector Centre=Origin+Forward*Offset;
        Bounds+=Centre;
        if(Trace.Num()%GroupSize==0)Sections.Emplace(ForceInit);
        Sections.Last()+=Centre;
        Trace.Add({Centre,Forward,Distance,Seconds});
    }
    // An angled bay can put a rear corner across the bend even when the
    // centre projects onto a clear verge. Test at the actual heading of
    // the driver, including the short swing between two steering samples.
    // A stationary car needs less clearance than another moving vehicle.
    double ParkedDistance(const FVector& Origin,const FVector& Facing,const FVehicleSize& Parked)const
    {
        if(Trace.IsEmpty())return MAX_dbl;
        const FVector Centre=Origin+Facing*Parked.Offset();
        const double TravelLength=HalfLength-EndBuffer+9.;
        const double TravelWidth=HalfWidth-SideBuffer+4.;
        const double ParkedLength=(Parked.Nose+Parked.Tail)*.5;
        const double Reach=FMath::Sqrt(TravelLength*TravelLength+TravelWidth*TravelWidth)+
            FMath::Sqrt(ParkedLength*ParkedLength+Parked.HalfWidth*Parked.HalfWidth)+96.;
        const double Radius=Reach*Reach;
        if(Bounds.ComputeSquaredDistanceToPoint(Centre)>Radius)return MAX_dbl;
        for(int32 Index=0;Index<Trace.Num();++Index)
        {
            const FPlace& End=Trace[Index];
            if(FVector::DistSquared2D(Centre,End.Centre)>Radius)continue;
            const FPlace& Start=Trace[FMath::Max(0,Index-1)];
            for(int32 Slice=Index?1:4;Slice<=4;++Slice)
            {
                const double Alpha=.25*Slice;
                const FVector Delta=Centre-FMath::Lerp(Start.Centre,End.Centre,Alpha);
                if(FMath::Abs(Delta.Z)>172.)continue;
                const FVector Along=FMath::Lerp(Start.Forward,End.Forward,Alpha).GetSafeNormal2D();
                if(BodiesMeet(Delta,Along,TravelLength,TravelWidth,Facing,ParkedLength,Parked.HalfWidth))
                    return FMath::Lerp(Start.Distance,End.Distance,Alpha);
            }
        }
        return MAX_dbl;
    }
    // The passenger can change the destination partway through the trip.
    // While hired, the next junction is on the live track, even when the
    // owner is on the way back to the original appointment.
    void Passenger(const RideRoads::FTrack& Track,double Along,const IslandTransit::FFrame& Frame,
                   const FVehicleSize& Body)
    {
        Begin(Body);
        const double Shift=Body.Offset();
        Point(Frame.At,FRotator(0.,Frame.Yaw.Yaw,0.).Vector(),Shift,0.,0.);
        const double Distance=FMath::Min(Track.Length()-Along,Sight);
        double Elapsed=0.;
        for(double Station=0.;Station<Distance&&Elapsed<PreviewTime;)
        {
            const double Next=FMath::Min(Station+80.,Distance);
            const double At=Along+Next;
            const FVector Heading=(Track.At(At+126.)-Track.At(At-126.)).GetSafeNormal2D();
            if(Heading.IsNearlyZero())break;
            Elapsed+=(Next-Station)/FMath::Max(128.,Track.LimitAt(At));
            Point(Track.At(At),Heading,Shift,Next,Elapsed);
            Station=Next;
        }
    }

    void Predict(const IslandTransit::FServices& City,const IslandTransit::FSchedule& Driver,
                 const FVehicleSize& Body)
    {
        const auto& Route=City.Links[Driver.Legs[Driver.Leg].Drive];
        const bool Shared=!Route.Course.IsEmpty();
        const int32 Count=Shared?Route.Course.Num():Route.Curve.Num();
        auto TimeAt=[&](int32 Index){return Shared?Route.Course[Index].At:Route.Curve[Index].At;};
        int32 First=0,Last=Count;
        while(First<Last)
        {
            const int32 Middle=(First+Last)/2;
            if(TimeAt(Middle)<=Driver.Travel)First=Middle+1;
            else Last=Middle;
        }
        Begin(Body);
        const auto& Frame=Driver.Now;
        // At neighbouring bays an arrival can pass the nose of a
        // departing van, stop to change gear, then back across its exit.
        // Its low speed during the gear change does not free the aisle.
        // Restrict this rule to the terminal manoeuvres of the two
        // scheduled vehicles. A hired car follows its live through path.
        const double Remaining=double(Route.Duration())-Driver.Travel;
        const bool Leaving=Driver.Travel<Remaining;
        // A passing vehicle that will park later cannot take priority
        // from someone already pulling out. Reserve the aisle only at
        // manoeuvring speed. Keep a previous yield through the transition.
        if(Frame.Speed<=460.f&&FMath::Min(Driver.Travel,Remaining)<22.)
        {
            const int32 Terminal=Leaving?0:Count-1;
            const auto& EndPoint=Shared?City.Highway[Route.Course[Terminal].Point]:Route.Curve[Terminal];
            if(FVector::DistSquared2D(Frame.At,FVector(EndPoint.Position))<4200.*4200.)
                BayMove=Leaving?EBayMove::Leaving:EBayMove::Arriving;
        }
        FVector Prior=Frame.At;
        double Heading=Frame.Yaw.Yaw;
        const double Shift=Body.Offset();
        Point(Prior,FRotator(0.,Heading,0.).Vector(),Shift,0.,0.);
        const double Horizon=FMath::Clamp(Driver.Now.Speed*5.9+1160.,2580.,Sight);
        if(Horizon>5300.)Trace.Reserve(PreviewLimit);
        double Run=0.,Elapsed=0.;
        for(int32 I=First;I<Count&&Run<Horizon&&Trace.Num()<PreviewLimit;++I)
        {
            const auto& Knot=Shared?City.Highway[Route.Course[I].Point]:Route.Curve[I];
            const FVector Next(Knot.Position);
            const double Span=FVector::Dist2D(Prior,Next);
            const double HeadingDelta=FMath::FindDeltaAngleDegrees(Heading,double(Knot.Yaw));
            const double Until=double(TimeAt(I))-Driver.Travel;
            if(Span<54.&&FMath::Abs(HeadingDelta)<4.&&Until<PreviewTime&&I+1<Count)continue;
            const int32 Steps=FMath::Max(1,FMath::CeilToInt(FMath::Max(Span/86.,FMath::Abs(HeadingDelta)/5.)));
            for(int32 J=1;J<=Steps&&Trace.Num()<PreviewLimit;++J)
            {
                const double Alpha=double(J)/Steps;
                const double At=Run+Alpha*Span;
                const double Seconds=FMath::Lerp(Elapsed,Until,Alpha);
                Point(FMath::Lerp(Prior,Next,Alpha),FRotator(0.,Heading+Alpha*HeadingDelta,0.).Vector(),Shift,At,Seconds);
                if(At>=Horizon||Seconds>=PreviewTime)return;
            }
            Prior=Next;
            Heading=Knot.Yaw;
            Run+=Span;
            Elapsed=Until;
        }
    }
};

// Both kinds of car negotiate with the same information, without
// manufacturing a second resident, a stop number or a false assignment.
struct FDriverMotion
{
    int32 Key=0,Car=INDEX_NONE,Blocker=INDEX_NONE;
    double Progress=1.,Speed=0.;
    FVector Step=FVector::ZeroVector;
    FDriverMotion()=default;
    FDriverMotion(const IslandTransit::FSchedule& Driver)
        : Key(Driver.Key),Car(Driver.Car),Blocker(Driver.Blocker),Progress(Driver.Progress),
          Speed(Driver.Now.Speed),Step(Driver.Now.Step){}
};

struct FDrivewayTraffic
{
    FDriverMotion Motion;
    FStreetPath Approach;

    // A garage move can change direction half way through. Use the
    // driver's clock, including the stop at the reversing point. Sample
    // in real seconds and convert the metre survey to centimetres once.
    void Predict(const Isles::FDrive& Route,const Isles::FFleetMotion& Clock,
                 const Isles::FCarPose& Pose,const Isles::FCoach& Model,double Speed)
    {
        Motion.Key=50000+FMath::Abs(Pose.Course);
        Motion.Car=-Motion.Key;
        Motion.Speed=Speed;
        const FVehicleSize Body{Model.Nose*100.,-Model.Tail*100.,Model.Side*100.};
        Approach.Begin(Body);
        Motion.Step=FRotator(0.,Pose.Yaw,0.).Vector();
        Approach.Point(Pose.Feet*100.,Motion.Step,Body.Offset(),0.,0.);
        const double Horizon=FMath::Min(7.,Clock.Times.Last().At-Pose.DriveTime);
        for(double Seconds=0.;Seconds<Horizon;)
        {
            Seconds=FMath::Min(Horizon,Seconds+.075);
            const double Along=Clock.Distance(Route,Pose.DriveTime+Seconds);
            if(Along<=Pose.Travel+.0001)continue;
            FVector Point;
            double Rotation=0.;
            Route.Pose(Along,Point,Rotation);
            if(Approach.Trace.Num()==1&&((Point-Pose.Feet)|Motion.Step)<0.)Motion.Step*=-1.;
            const double Travel=(Along-Pose.Travel)*100.;
            Approach.Point(Point*100.,FRotator(0.,Rotation,0.).Vector(),Body.Offset(),Travel,Seconds);
            if(Travel>=5960.)break;
        }
    }
};

struct FStreetMeeting
{
    int32 Entry=INDEX_NONE,PeerEntry=INDEX_NONE;
    double Alignment=0.,ClearDistance=0.;

    // The first overlapping sample can be almost a metre beyond first
    // contact. As the samples move with the driver that overestimate
    // disappears in a single frame. Interpolate the rotating body up to
    // the last free position, leaving the priority clocks unchanged.
    static double ApproachLimit(const FStreetPath& A,int32 Index,const FStreetPath& B,
                                const FStreetPath::FPlace& Fixed,double Ends,double Sides)
    {
        if(!Index)return 0.;
        const auto& Start=A.Trace[Index-1];
        const auto& Finish=A.Trace[Index];
        double Low=0.,High=1.;
        for(int32 Pass=0;Pass<6;++Pass)
        {
            const double Alpha=(Low+High)*.5;
            const FVector D=Fixed.Centre-FMath::Lerp(Start.Centre,Finish.Centre,Alpha);
            const FVector Along=FMath::Lerp(Start.Forward,Finish.Forward,Alpha).GetSafeNormal2D();
            if(FMath::Abs(D.Z)<=172.&&BodiesMeet(D,Along,A.HalfLength-Ends,A.HalfWidth-Sides,
                                                  Fixed.Forward,B.HalfLength-Ends,B.HalfWidth-Sides))
                High=Alpha;
            else Low=Alpha;
        }
        return FMath::Lerp(Start.Distance,Finish.Distance,Low);
    }

    void Find(const FStreetPath& A,const FStreetPath& B,bool Braking=false)
    {
        // Both tests include the complete vehicle body. The first uses
        // normal following clearances. A second test is needed only if
        // that margin just closed faster than the brakes can respond.
        const double Ends=Braking?FStreetPath::EndBuffer-12.:0.;
        const double Sides=Braking?FStreetPath::SideBuffer-7.:0.;
        Entry=PeerEntry=INDEX_NONE;
        ClearDistance=Alignment=0.;
        const double Reach=FMath::Sqrt(A.HalfLength*A.HalfLength+A.HalfWidth*A.HalfWidth)+
            FMath::Sqrt(B.HalfLength*B.HalfLength+B.HalfWidth*B.HalfWidth);
        if(!A.Bounds.ExpandBy(Reach).Intersect(B.Bounds))return;
        const double Radius=Reach*Reach;
        for(int32 I=0;I<A.Trace.Num();++I)
        {
            const auto& U=A.Trace[I];
            // Box distance includes Z. Retain the full admissible deck
            // height here, then apply the horizontal and vertical limits
            // independently at each sample.
            const double Limit=Radius+172.*172.;
            if(B.Bounds.ComputeSquaredDistanceToPoint(U.Centre)>Limit)continue;
            int32 End=PeerEntry==INDEX_NONE?B.Trace.Num():PeerEntry;
            for(int32 Base=0;Base<End;Base+=FStreetPath::GroupSize)
            {
                const FBox& Section=B.Sections[Base/FStreetPath::GroupSize];
                if(Section.ComputeSquaredDistanceToPoint(U.Centre)>Limit)continue;
                const int32 Stop=FMath::Min(End,Base+FStreetPath::GroupSize);
                for(int32 J=Base;J<Stop;++J)
                {
                    const auto& V=B.Trace[J];
                    const FVector D=V.Centre-U.Centre;
                    if(D.SizeSquared2D()>Radius||FMath::Abs(D.Z)>172.)continue;
                    if(!BodiesMeet(D,U.Forward,A.HalfLength-Ends,A.HalfWidth-Sides,
                                   V.Forward,B.HalfLength-Ends,B.HalfWidth-Sides))continue;
                    if(Entry==INDEX_NONE)
                    {
                        Entry=I;
                        Alignment=U.Forward|V.Forward;
                        ClearDistance=ApproachLimit(A,I,B,V,Ends,Sides);
                    }
                    PeerEntry=J;
                    if(!J)return;
                    End=J;
                    break;
                }
            }
        }
    }

    double Allowed(const FStreetPath& Own,const FStreetPath& Other,const FDriverMotion& A,
                   const FDriverMotion& B,double Seconds,bool First)const
    {
        if(Entry==INDEX_NONE)return 1.;
        const auto& Here=Own.Trace[Entry];
        const auto& There=Other.Trace[PeerEntry];
        const double Speed=A.Speed;
        if(Entry==0&&PeerEntry!=0)return 1.;
        if(Entry!=0&&PeerEntry!=0)
        {
            // The first body already in the shared space clears it. Before
            // either enters, a driver who has started to yield keeps doing
            // so. Unrelated stops must not book the junction indefinitely.
            if(First)return 1.;
            const bool Waiting=A.Blocker==B.Car;
            const bool Giving=B.Blocker==A.Car;
            if(Waiting!=Giving)
            {
                if(Giving)return 1.;
            }
            else if(Own.BayMove!=Other.BayMove&&Own.BayMove!=FStreetPath::EBayMove::Through&&
                    Other.BayMove!=FStreetPath::EBayMove::Through)
            {
                // Yield before the nose enters the swept path, even
                // while the arriving driver is stopped to reverse.
                if(Own.BayMove==FStreetPath::EBayMove::Arriving)return 1.;
            }
            else
            {
                const double Arrive=Here.Seconds/FMath::Max(A.Progress,.23);
                const double Ahead=There.Seconds/FMath::Max(B.Progress,.23);
                // Cars update one after the other. An older sample of the
                // other approach can make *both* vehicles believe they win
                // a close call. Give the first driver to brake a chance to
                // commit before the other car decides. This also covers a
                // change of one footprint at the edge of a curved lane.
                const double Uncertainty=Waiting?0.:FMath::Clamp(Seconds+.095,.095,.21);
                const double Priority=A.Key<B.Key?.34:-.34;
                if(Arrive-Ahead<Priority-Uncertainty)return 1.;
            }
        }
        if(Entry==0&&PeerEntry==0)
        {
            // The margins can overlap when queueing at walking speed. Let
            // the leading vehicle clear the space, even around a curve.
            const FVector Separation=Other.Trace[0].Centre-Own.Trace[0].Centre;
            const double Facing=(Separation|A.Step)+(Separation|B.Step);
            if(First||Facing< -1.||(FMath::Abs(Facing)<=1.&&A.Key<B.Key))return 1.;
        }
        const double Parallel=A.Step|B.Step;
        const bool Following=!PeerEntry&&Alignment>.88&&Parallel>.78;
        const double Leader=Following?B.Speed*B.Progress*FMath::Max(.0,Parallel):0.;
        const double Margin=Following?47.:74.;
        const double Room=FMath::Max(0.,ClearDistance-Margin);
        const double Gap=FMath::Max(192.,Headway(Speed,Leader));
        const double Free=FMath::Min(1.,Room/Gap);
        if(Speed<=1.||Free>=A.Progress)return Free;
        const double Present=Speed*A.Progress;
        double NextSpeed=FollowSpeed(Speed*Free,Present,Leader,Room,Seconds);
        if(Seconds>0.&&Present-NextSpeed>760.*Seconds)
        {
            // A reversing tail or a passing corner can clip the comfort
            // margin for just one tick. Brake inside that margin only if
            // the full sweep still has stopping room, even with the other
            // car stationary. A genuine obstruction still stops us now.
            FStreetMeeting Stop;
            Stop.Find(Own,Other,true);
            const double Distance=Stop.Entry==INDEX_NONE?Own.Trace.Last().Distance:Stop.ClearDistance;
            NextSpeed=FollowSpeed(NextSpeed,Present,0.,FMath::Max(0.,Distance-5.),Seconds);
        }
        return FMath::Min(1.,NextSpeed/Speed);
    }
};
}
