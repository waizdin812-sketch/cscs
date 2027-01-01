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
    void Build(const TArray<FVector>& Raw);
    void StopAt(double Along);
};

struct FRoute
{
    TArray<FVector> Points;
    double Length=0,Short=0; // Short: straight distance left to walk.
};

struct FNetwork
{
    static constexpr double Cell=1200.;
    TArray<FNode> Nodes;
    TArray<int32> First;
    TArray<FEdge> Edges;
    TMap<FIntPoint,TArray<int32>> Cells;
    void Build(const TArray<IslandTransit::FLink>& Links,TConstArrayView<IslandTransit::FLink> Highways={});
    int32 Nearest(const FVector& At,double Yaw,double Range,double Turn)const;
    // Drives to the reachable point of the road closest to Goal.
    FRoute Plan(const FVector& At,double Yaw,const FVector2D& Goal)const;
};

inline int Fare(double Centimetres){return 4+FMath::CeilToInt(Centimetres/23000.);}
}
