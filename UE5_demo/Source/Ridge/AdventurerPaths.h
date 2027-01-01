#pragma once
#include "CoreMinimal.h"

// A strip is one uninterrupted run of walkable metres in a row of the
// island survey. Two adjacent rows connect only through a shared column.
// This gives exactly the same components as a grid without corner cutting,
// while a search across a long beach can visit one strip per row.
struct FAdventurerPaths
{
    struct FStrip { int32 First,Last,Region; };
    struct FNode { int32 Strip,X,Cost,Priority; };
    struct FSearch
    {
        TMap<int32,FIntPoint> Via;
        TArray<FNode> Open;
        int32 From=INDEX_NONE,To=INDEX_NONE;
    };
    int32 Width=0,Main=INDEX_NONE;
    TArray<int32> Rows;
    TArray<FStrip> Strips;

    int32 FirstAt(int32 Cell)const
    {
        const int32 Row=Cell/Width;
        int32 Lo=Rows[Row],Hi=Rows[Row+1];
        while(Lo<Hi)
        {
            const int32 Middle=(Lo+Hi)/2;
            if(Strips[Middle].Last<Cell)Lo=Middle+1;
            else Hi=Middle;
        }
        return Lo;
    }
    int32 At(int32 Cell)const
    {
        if(Cell<0||Cell>=Width*Width)return INDEX_NONE;
        const int32 Index=FirstAt(Cell);
        return Index<Rows[Cell/Width+1]&&Strips[Index].First<=Cell?Index:INDEX_NONE;
    }
    int32 Region(int32 Cell)const
    {
        const int32 Index=At(Cell);
        return Index<0?INDEX_NONE:Strips[Index].Region;
    }
    bool Ready()const{return Main!=INDEX_NONE;}

    template<class FOpen>
    void Build(int32 Side,FOpen&& Open)
    {
        Width=Side;Main=INDEX_NONE;
        Strips.Reset();Rows.Init(0,Side+1);
        TArray<int32> Area;
        auto Root=[&](int32 K)
        {
            while(K!=Strips[K].Region)K=Strips[K].Region;
            return K;
        };
        for(int32 Y=1;Y<Side-1;++Y)
        {
            int32 Previous=Rows[Y-1];
            Rows[Y]=Strips.Num();
            const int32 LastCell=(Y+1)*Side-2;
            for(int32 P=Y*Side+1;P<=LastCell;)
            {
                if(!Open(P)){++P;continue;}
                const int32 Begin=P;
                do{++P;}while(P<=LastCell&&Open(P));
                int32 Current=Strips.Num();
                Strips.Add(FStrip{Begin,P-1,Current});
                Area.Add(P-Begin);
                while(Previous<Rows[Y]&&Strips[Previous].Last<Begin-Side)++Previous;
                for(int32 J=Previous;J<Rows[Y]&&Strips[J].First<P-Side;++J)
                {
                    int32 Other=Root(J);
                    if(Current==Other)continue;
                    if(Area[Current]<Area[Other])Swap(Current,Other);
                    Strips[Other].Region=Current;
                    Area[Current]+=Area[Other];
                }
            }
        }
        if(Side>0)Rows[Side-1]=Rows[Side]=Strips.Num();
        for(int32 K=0;K<Strips.Num();++K)
        {
            const int32 Group=Root(K);
            Strips[K].Region=Group;
            if(Main<0||Area[Group]>Area[Main])Main=Group;
        }
    }

    // Coordinates are continuous grid positions. Test the distance to
    // the cell centre, not the distance to the marker's rounded cell.
    int32 Nearest(FVector2D Grid,double Radius,int32 Required=INDEX_NONE)const
    {
        if(!Ready()||Grid.X< -Radius||Grid.Y< -Radius||Grid.X>Width+Radius||Grid.Y>Width+Radius)return INDEX_NONE;
        const int32 X=FMath::FloorToInt(Grid.X),Y=FMath::FloorToInt(Grid.Y);
        if(X>=0&&Y>=0&&X<Width&&Y<Width&&Radius>=.71)
        {
            const int32 Here=Y*Width+X;
            const int32 Group=Region(Here);
            if(Group>=0&&(Required<0||Group==Required))return Here;
        }
        const int32 Span=FMath::CeilToInt(Radius);
        int32 Found=INDEX_NONE;
        double Best=Radius*Radius;
        for(int32 J=FMath::Max(1,Y-Span);J<=FMath::Min(Width-2,Y+Span);++J)
        {
            const double DY=J+.5-Grid.Y;
            if(DY*DY>=Best)continue;
            for(int32 K=FirstAt(J*Width+FMath::Max(0,X-Span));K<Rows[J+1];++K)
            {
                const auto& Strip=Strips[K];
                if(Strip.First>J*Width+X+Span)break;
                if(Required>=0&&Strip.Region!=Required)continue;
                const int32 Cell=FMath::Clamp(J*Width+X,Strip.First,Strip.Last);
                const double Distance=FMath::Square(Cell%Width+.5-Grid.X)+DY*DY;
                if(Distance<Best){Best=Distance;Found=Cell;}
            }
        }
        return Found;
    }

    // A resumed expedition may already be on land with no public stop
    // or exit. Keep exploring that land without teleporting or pretending
    // to have reached a contract address on the far shore.
    int32 Explore(int32 Start,int32 Visit)const
    {
        const int32 Group=Region(Start);
        if(Group<0)return INDEX_NONE;
        const FVector2D Centre(Start%Width+.5,Start/Width+.5);
        const double Offset=double(HashCombineFast(uint32(Start),uint32(Visit))%360u);
        for(double Range:{46.,22.,9.,3.})
        {
            for(int32 K=0;K<8;++K)
            {
                const FVector2D Aim=Centre+FVector2D(Range,0.).GetRotated(Offset+K*135.);
                const int32 Destination=Nearest(Aim,.52*Range,Group);
                if(Destination>=0&&Destination!=Start)return Destination;
            }
        }
        return INDEX_NONE;
    }

    // Follow overlapping intervals, then shorten the staircase only
    // when every step and both neighbours of each diagonal are clear.
    void Trace(const FSearch& Search,TArray<int32>& Path)const
    {
        const int32 Origin=At(Search.From);
        TArray<int32> Reversed;
        for(int32 K=At(Search.To);K!=Origin;K=Search.Via.FindChecked(K).X)Reversed.Add(K);
        TArray<int32> Steps;
        Steps.Add(Search.From);
        auto Across=[&](int32 X)
        {
            const int32 Delta=X-Steps.Last()%Width;
            const int32 Sign=Delta<0?-1:1;
            for(int32 J=0;J<FMath::Abs(Delta);++J)Steps.Add(Steps.Last()+Sign);
        };
        int32 Prior=Origin;
        for(int32 J=Reversed.Num()-1;J>=0;--J)
        {
            const int32 K=Reversed[J];
            const int32 Left=FMath::Max(Strips[K].First%Width,Strips[Prior].First%Width);
            const int32 Right=FMath::Min(Strips[K].Last%Width,Strips[Prior].Last%Width);
            const int32 X=Steps.Last()%Width;
            const int32 Toward=FMath::RoundToInt(double(Search.To%Width-X)/(J+1));
            Across(FMath::Clamp(X+Toward,Left,Right));
            Steps.Add(Strips[K].First/Width*Width+Steps.Last()%Width);
            Prior=K;
        }
        Across(Search.To%Width);
        Path.Reset();Path.Add(Search.From);
        auto Line=[&](int32 A,int32 B,bool Append)
        {
            const int32 DX=B%Width-A%Width,DY=B/Width-A/Width;
            const int32 Count=FMath::Max(FMath::Abs(DX),FMath::Abs(DY));
            int32 Prev=A;
            for(int32 J=1;J<=Count;++J)
            {
                const int32 Next=A+FMath::RoundToInt(double(DX)*J/Count)+Width*FMath::RoundToInt(double(DY)*J/Count);
                if(Append)Path.Add(Next);
                else if(At(Next)<0||(Prev%Width!=Next%Width&&Prev/Width!=Next/Width&&
                    (At(Prev/Width*Width+Next%Width)<0||At(Next/Width*Width+Prev%Width)<0)))return false;
                Prev=Next;
            }
            return true;
        };
        for(int32 I=0;I+1<Steps.Num();)
        {
            int32 End=FMath::Min(I+64,Steps.Num()-1);
            while(End>I+1&&!Line(Steps[I],Steps[End],false))End=I+(End-I)/2;
            Line(Steps[I],Steps[End],true);
            I=End;
        }
    }

    // False means pending. The caller shares a single expansion budget
    // among the roster, including searches queued with zero allowance.
    bool Advance(FSearch& Search,int32 Start,int32 Finish,int32& Budget,TArray<int32>& Path)const
    {
        if(Search.From==INDEX_NONE)
        {
            const int32 A=At(Start);
            if(A<0||Strips[A].Region!=Region(Finish))return true;
            Search.From=Start;Search.To=Finish;
            Search.Via.Add(A,FIntPoint(A,0));
            Search.Open.Add(FNode{A,Start%Width,0,0});
        }
        const int32 Target=At(Search.To);
        auto Less=[](const FNode& A,const FNode& B)
        {return A.Priority==B.Priority?A.Cost>B.Cost:A.Priority<B.Priority;};
        while(!Search.Open.IsEmpty())
        {
            if(Budget<=0)return false;
            --Budget;
            FNode Current;
            Search.Open.HeapPop(Current,Less,EAllowShrinking::No);
            if(Current.Strip==Target){Trace(Search,Path);return true;}
            auto& Mark=Search.Via.FindChecked(Current.Strip);
            if(Mark.Y!=Current.Cost)continue;
            Mark.Y=INDEX_NONE;
            const auto& Run=Strips[Current.Strip];
            for(int32 Offset:{-Width,Width})
            {
                const int32 Row=(Run.First+Offset)/Width;
                for(int32 K=FirstAt(Run.First+Offset);K<Rows[Row+1]&&Strips[K].First<=Run.Last+Offset;++K)
                {
                    const int32 X=FMath::Clamp(Current.X,FMath::Max(Run.First,Strips[K].First-Offset)%Width,
                        FMath::Min(Run.Last,Strips[K].Last-Offset)%Width);
                    const int32 Cost=Current.Cost+1+FMath::Abs(X-Current.X);
                    if(const auto* Prior=Search.Via.Find(K);Prior&&Prior->Y<=Cost)continue;
                    const int32 Gap=FMath::Abs(Search.To%Width-X)+FMath::Abs(Search.To/Width-Row);
                    Search.Via.Add(K,FIntPoint(Current.Strip,Cost));
                    Search.Open.HeapPush(FNode{K,X,Cost,Cost*5+Gap*6},Less);
                }
            }
        }
        return true;
    }
};
