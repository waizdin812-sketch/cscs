#pragma once
#include "CoreMinimal.h"

// The metre grid does not see a parked car, fence or the corner of a
// shopfront. Find a short chain of real capsule sweeps around it. The
// caller still validates every stride against moving people and vehicles.
struct FFootBypass
{
    TArray<FVector> Steps;
    double Retry=0.;
    int32 Index=0;
    bool Active()const{return Steps.IsValidIndex(Index);}
    void Clear(){Steps.Reset();Index=0;}
    const FVector& Next(const FVector& Feet,const FVector& Goal,double Tolerance=9.)
    {
        while(Active()&&FVector::DistSquared2D(Feet,Steps[Index])<Tolerance*Tolerance)++Index;
        return Active()?Steps[Index]:Goal;
    }

    template<class FStep>
    bool Plan(const FVector& Feet,const FVector& Ahead,FStep&& CanWalk,double Pitch=48.)
    {
        Clear();
        const FVector Heading=(Ahead-Feet).GetSafeNormal2D();
        if(Heading.IsNearlyZero())return false;
        const FVector Side(-Heading.Y,Heading.X,0.);
        constexpr int32 Radius=12,Width=2*Radius+1;
        const double Target=FMath::Clamp(FVector::Dist2D(Feet,Ahead),150.,Pitch*10.);
        const FVector End=Feet+Heading*Target;
        struct FNode { FVector Point;int32 Parent;int32 X,Y;double Length; };
        struct FCandidate {int32 Node;double Cost;};
        TArray<FNode,TInlineAllocator<64>> Nodes;
        TArray<FCandidate,TInlineAllocator<64>> Open;
        bool Visited[Width*Width]={};
        auto Less=[](const FCandidate& A,const FCandidate& B){return A.Cost<B.Cost;};
        Nodes.Add(FNode{Feet,INDEX_NONE,0,0,0.});
        Open.Add(FCandidate{0,0.});
        Visited[Radius*Width+Radius]=true;
        int32 Pick=INDEX_NONE;
        double Best=Target-55.;
        for(int32 Count=0;!Open.IsEmpty()&&Count<90;++Count)
        {
            FCandidate Current;
            Open.HeapPop(Current,Less,EAllowShrinking::No);
            const FNode From=Nodes[Current.Node];
            const double Distance=FVector::Dist2D(From.Point,End);
            if(From.X>=2&&Distance<Best)
            {
                Pick=Current.Node;Best=Distance;
                if(Distance<55.)break;
            }
            // A grazing collision on a long wall may require walking
            // parallel to it before forward progress becomes possible.
            static constexpr int32 Moves[][2]={{1,0},{1,1},{1,-1},{0,1},{0,-1},{-1,1},{-1,-1},{-1,0}};
            for(const auto& Move:Moves)
            {
                const int32 X=From.X+Move[0],Y=From.Y+Move[1];
                if(X< -4||X>Radius||FMath::Abs(Y)>Radius)continue;
                const int32 Cell=(Y+Radius)*Width+X+Radius;
                if(Visited[Cell])continue;
                FVector To=Feet+Pitch*(Heading*X+Side*Y);
                To.Z=From.Point.Z;
                if(!CanWalk(From.Point,To))continue;
                Visited[Cell]=true;
                const double Length=From.Length+(Move[0]&&Move[1]?1.41421356:1.)*Pitch;
                const int32 At=Nodes.Add(FNode{To,Current.Node,X,Y,Length});
                Open.HeapPush(FCandidate{At,Length+1.45*FVector::Dist2D(To,End)},Less);
            }
        }
        if(Pick==INDEX_NONE)return false;
        for(int32 At=Pick;At>0;At=Nodes[At].Parent)Steps.Add(Nodes[At].Point);
        for(int32 Left=0,Right=Steps.Num()-1;Left<Right;++Left,--Right)Steps.Swap(Left,Right);
        return Active();
    }
};
