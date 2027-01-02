#pragma once
#include "IslandTransit.h"

// One road network for the whole island, assembled from the surveyed drives of
// every resident. Those curves already keep to a lane and follow the slopes, so
// a driver can be asked to go anywhere another resident has a reason to drive.
namespace RideRoads
{
struct FNode
{
    FVector At;
    float Yaw=0;
    bool Surveyed=false;
    bool Junction=false;
    bool CityStreet=false; // Survey of a public street on the old grid.
};
struct FEdge
{
    int32 To=0;
    float Cost=0;
};

// A drive in centimetres. Limit is the speed for the bend ahead, the braking
// distance included, so following it can never overshoot a corner or the end.
struct FTrack
{
    static constexpr double Step=100.,Top=1380.,Brake=250.;
    TArray<FVector> Points;
    TArray<float> Limit;
    double Length()const{return FMath::Max(0,Points.Num()-1)*Step;}
    FVector At(double Along)const;
    double LimitAt(double Along)const;
    void Build(const TArray<FVector>& Raw,TConstArrayView<uint8> Survey={},double ExitSpeed=0.);
    void StopAt(double Along);
};

// A forward point on the owner's interrupted leg. The async path finder
// only gets these values, never references into the live roster.
struct FReturnLane
{
    FVector At=FVector::ZeroVector;
    double Yaw=0.,Advance=0.,Distance=0.,Speed=0.;
};
TArray<FReturnLane> RemainingLanes(const IslandTransit::FServices& Services,const IslandTransit::FSchedule& Owner);

struct FRoute
{
    TArray<FVector> Points;
    TArray<uint8> Survey; // Indexed with Points. Preserve measured turn radii.
    double Length=0,Short=0; // Short: straight distance left to walk.
    double Advance=0.,ExitSpeed=0.; // Time earned on the original leg and speed at the join.
};

struct FNetwork
{
    static constexpr double Cell=1200.;
    TArray<FNode> Nodes;
    TArray<int32> First;
    TArray<FEdge> Edges;
    TMap<FIntPoint,TArray<int32>> Cells;
    bool StreetSurvey=false;
    void Build(const TArray<IslandTransit::FLink>& Links,TConstArrayView<IslandTransit::FLink> Highways={},
               TConstArrayView<IslandTransit::FStop> Bays={});
    int32 Nearest(const FVector& At,double Yaw,double Range,double Turn)const;
    // Drives to the reachable point of the road closest to Goal.
    FRoute Plan(const FVector& At,double Yaw,const FVector2D& Goal,
                TConstArrayView<FReturnLane> Continuations={},double Spent=0.)const;
};

inline int Fare(double Centimetres){return 4+FMath::CeilToInt(Centimetres/23000.);}
}
