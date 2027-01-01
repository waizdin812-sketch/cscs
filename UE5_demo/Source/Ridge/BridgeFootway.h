#pragma once
#include "CoreMinimal.h"

// The G2 crossing has its own surface above open water. Use the same
// survey as the carriageways, including the bank, narrowing and kerbs
// from Tools/IslandRealism/strait.py. Queries and results are in UE cm.
struct FBridgeFootway
{
    struct FSample
    {
        FVector Center,Side;
        double Width,Metres;
    };
    struct FSection
    {
        FVector Axis,Verge;
        double Reach,Blend;
    };
    TArray<FSection> Sections;
    FBox2D Bounds=FBox2D(ForceInit);

    void Build(TConstArrayView<FSample> Survey)
    {
        Sections.Reset(Survey.Num());
        Bounds=FBox2D(ForceInit);
        if(Survey.Num()<2)return;
        const double Length=Survey.Last().Metres;
        double Largest=0.;
        for(const auto& Point:Survey)
        {
            const double Edge=FMath::Min(Point.Metres,Length-Point.Metres);
            const double Strip=2.473-.624*(1.-FMath::SmoothStep(0.,14.722,Edge));
            const double Kerb=.122*FMath::SmoothStep(1.173,8.634,Edge)*
                FMath::SmoothStep(34.,44.8,Length-Point.Metres);
            const FVector Centre=Point.Center*100.+FVector(0,0,Kerb*100.);
            // The outermost valid metre cell may straddle the rail.
            const double Reach=(Point.Width+Strip)*100.+71.;
            Sections.Add(FSection{Centre,Point.Side*((Point.Width+.5*Strip)*100.),Reach,
                FMath::SmoothStep(0.,9.,Edge)});
            Largest=FMath::Max(Largest,Reach);
            Bounds+=FVector2D(Centre);
        }
        Bounds=Bounds.ExpandBy(Largest);
    }

    bool Project(const FVector2D& XY,int32& Bank,FVector& Surface)const
    {
        if(Sections.IsEmpty()||!Bounds.IsInside(XY))return false;
        double Best=MAX_dbl,Alpha=0.;
        bool Outside=false;
        int32 Nearest=INDEX_NONE;
        for(int32 I=1;I<Sections.Num();++I)
        {
            const FVector2D Start(Sections[I-1].Axis);
            const FVector2D Along=FVector2D(Sections[I].Axis)-Start;
            const double Size=Along.SizeSquared();
            if(Size<1.)continue;
            const double Raw=((XY-Start)|Along)/Size;
            const double T=FMath::Clamp(Raw,0.,1.);
            const double Dist=(XY-(Start+Along*T)).SizeSquared();
            if(Dist<Best)
            {
                Best=Dist;Nearest=I;Alpha=T;
                Outside=(I==1&&Raw<0.)||(I+1==Sections.Num()&&Raw>1.);
            }
        }
        if(Nearest==INDEX_NONE||Outside)return false;
        const auto& A=Sections[Nearest-1];
        const auto& B=Sections[Nearest];
        if(Best>FMath::Square(FMath::Lerp(A.Reach,B.Reach,Alpha)))return false;
        const FVector Centre=FMath::Lerp(A.Axis,B.Axis,Alpha);
        const FVector Across=FMath::Lerp(A.Verge,B.Verge,Alpha);
        if(!Bank)Bank=((XY-FVector2D(Centre))|FVector2D(Across))<0.?-1:1;
        const double Mix=FMath::Lerp(A.Blend,B.Blend,Alpha);
        Surface=FMath::Lerp(FVector(XY,Centre.Z),Centre+Across*double(Bank),Mix);
        return true;
    }

    // The road grid joins the lanes. Split them for pedestrians so
    // that a route to the opposite verge goes via a bridge approach.
    void Divide(TBitArray<>& Closed,int32 Width,int32 Origin)const
    {
        for(int32 I=1;I<Sections.Num();++I)
        {
            const FVector2D A(Sections[I-1].Axis),B(Sections[I].Axis);
            const int32 Count=FMath::Max(1,FMath::CeilToInt((B-A).Size()/40.));
            for(int32 J=0;J<=Count;++J)
            {
                const FVector2D Point=FMath::Lerp(A,B,double(J)/Count);
                const int32 X=FMath::FloorToInt(Point.X*.01)+Origin,Y=FMath::FloorToInt(Point.Y*.01)+Origin;
                if(X>=0&&X<Width&&Y>=0&&Y<Width)Closed[Y*Width+X]=true;
            }
        }
    }

    // Choose a side on approach. Grid points on either side of the
    // centre line must never send a walker across the median mid-span.
    void Align(const FVector2D& Start,TArray<FVector2D>& Walk,TArray<double>& Arc)const
    {
        if(Walk.Num()<2||Sections.IsEmpty())return;
        int32 Bank=0;
        FVector Projected;
        Project(Start,Bank,Projected);
        bool Changed=false;
        for(FVector2D& Point:Walk)
        {
            if(!Project(Point,Bank,Projected)){Bank=0;continue;}
            Point=FVector2D(Projected);
            Changed=true;
        }
        if(!Changed)return;
        Arc.SetNum(Walk.Num());
        Arc[0]=0.;
        for(int32 J=1;J<Walk.Num();++J)Arc[J]=Arc[J-1]+(Walk[J]-Walk[J-1]).Size();
    }
};
