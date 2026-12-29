#pragma once
#include "CoreMinimal.h"

// The route uses survey metres. Only convert to UE centimetres at the scene
// boundary. Trains share world time with residents, including after a time skip.
namespace CoastRail
{
    constexpr double Dwell=10.;
    constexpr double DoorTime=1.35;
    constexpr double Maximum=27.;
    constexpr double Acceleration=2.35;
    inline double Wrap(double Value,double Extent)
    {
        const double Mod=FMath::Fmod(Value,Extent);
        return Mod<0.?Mod+Extent:Mod;
    }
    struct FFrame
    {
        FVector At=FVector::ZeroVector;
        FVector Along=FVector::ForwardVector;
        FVector Across()const{return FVector(-Along.Y,Along.X,0.);}
        FVector World(double X,double Y,double Z=0.)const
        {
            return (At+Along*X+Across()*Y+FVector(0,0,Z))*100.;
        }
        FVector2D Relative(FVector Spot)const
        {
            const FVector Offset=Spot*.01-At;
            return FVector2D(Along|Offset,Across()|Offset);
        }
        double Yaw()const{return FMath::RadiansToDegrees(FMath::Atan2(Along.Y,Along.X));}
    };
    struct FStop
    {
        FString Title;
        FFrame Lift,Platform;
        // A street pavilion and a public concourse can share one stop.
        FFrame SecondLift;
        FString SecondExit;
        bool Interchange()const{return !SecondExit.IsEmpty();}
        double Distance=0.;
        double Arrival[2]={};
    };
    struct FTrip
    {
        int32 Start=0,End=0;
        double Time=0.,Length=0.,Top=0.,Brake=0.,Duration=0.,Rate=Acceleration;
    };
    struct FService
    {
        int32 Station=INDEX_NONE,Next=INDEX_NONE;
        double Metres=0.,Seconds=0.,Doors=0.,TimeLeft=0.,Speed=0.;
        bool Open()const{return Seconds>=DoorTime&&Seconds<Dwell-DoorTime;}
        bool Halt()const{return Seconds<Dwell;}
    };
    struct FLine
    {
        TArray<FVector> Rail; // X / Y / arc length, includes the repeated origin
        TArray<FStop> Stops;
        TArray<FTrip> Runs[2];
        double Level=0.,Offset=0.,Coupling=0.,Length=0.,Period=0.,Spacing=0.;
        int32 Count=0;
        bool Busway=false;
        bool Operational()const{return Count>0;}
        void Prepare()
        {
            Length=Rail.Last().Z;
            const int32 N=Stops.Num();
            for(int32 Side=0;Side<2;++Side)
            {
                const int32 Dir=Side?-1:1;
                double Time=0.;
                Runs[Side].Reset(N);
                for(int32 J=0;J<N;++J)
                {
                    auto& Run=Runs[Side].AddDefaulted_GetRef();
                    Run.Start=(N+Dir*J)%N;
                    Run.End=(Run.Start+Dir+N)%N;
                    Run.Time=Time;
                    Stops[Run.Start].Arrival[Side]=Time;
                    Run.Length=Wrap(Dir*(Stops[Run.End].Distance-Stops[Run.Start].Distance),Length);
                    const bool Turning=Busway&&Stops[Run.Start].Title==Stops[Run.End].Title;
                    const double Limit=Busway?(Turning?5.8:13.6):Maximum;
                    Run.Rate=Busway?1.566:Acceleration;
                    Run.Top=FMath::Min(Limit,FMath::Sqrt(Run.Rate*Run.Length));
                    Run.Brake=Run.Top/Run.Rate;
                    Run.Duration=Run.Length/Run.Top+Run.Brake;
                    Time+=Dwell+Run.Duration;
                }
                if(!Side)Period=Time;
            }
            Count=FMath::Max(1,FMath::FloorToInt32(Period/(Busway?38.:32.)));
            Spacing=Period/Count;
        }
        FFrame Track(double Distance,double Lane)const
        {
            const double D=Wrap(Distance,Length);
            int32 L=0,R=Rail.Num()-1;
            while(L+1<R)
            {
                const int32 M=(L+R)/2;
                if(Rail[M].Z>D)R=M;else L=M;
            }
            const FVector& A=Rail[L];
            const FVector& B=Rail[R];
            const double T=(D-A.Z)/(B.Z-A.Z);
            const FVector U=(B-Rail[L?L-1:Rail.Num()-2]).GetSafeNormal2D();
            const FVector V=(Rail[R+1<Rail.Num()?R+1:1]-A).GetSafeNormal2D();
            const FVector F=FMath::Lerp(U,V,T).GetSafeNormal2D();
            FFrame Sample;
            Sample.Along=F;
            Sample.At=FVector(FMath::Lerp(A.X,B.X,T)-F.Y*Lane,FMath::Lerp(A.Y,B.Y,T)+F.X*Lane,Level);
            return Sample;
        }
        FFrame Car(double Distance,int32 Side)const
        {
            const double Lane=Side?-Offset:Offset;
            const FVector Ahead=Track(Distance+(Busway?2.004:4.87),Lane).At;
            const FVector Behind=Track(Distance-(Busway?3.831:4.87),Lane).At;
            FFrame Body;
            Body.At=(Ahead+Behind)*.5;
            Body.Along=(Ahead-Behind).GetSafeNormal2D();
            if(Busway)Body.At+=Body.Along*.9135;
            return Body;
        }
        double Phase(int32 Side,int32 Train)const
        {
            return (Train+(Side?.37:0.))*Spacing;
        }
        FService Sample(int32 Side,int32 Train,double Clock)const
        {
            const double T=Wrap(Clock+Phase(Side,Train),Period);
            const auto& Schedule=Runs[Side];
            int32 L=0,R=Schedule.Num();
            while(L+1<R)
            {
                const int32 M=(L+R)/2;
                if(Schedule[M].Time>T)R=M;else L=M;
            }
            const auto& Sector=Schedule[L];
            FService Out;
            Out.Station=Sector.Start;
            Out.Next=Sector.End;
            Out.Seconds=T-Sector.Time;
            Out.TimeLeft=Dwell+Sector.Duration-Out.Seconds;
            const double Elapsed=FMath::Clamp(Out.Seconds-Dwell,0.,Sector.Duration);
            const double RunOut=Sector.Duration-Elapsed;
            Out.Speed=FMath::Min(Sector.Top,Sector.Rate*FMath::Min(Elapsed,RunOut));
            const double Travel=Elapsed<Sector.Brake?.5*Sector.Rate*Elapsed*Elapsed:
                RunOut<Sector.Brake?Sector.Length-.5*Sector.Rate*RunOut*RunOut:
                Sector.Top*(Elapsed-.5*Sector.Brake);
            Out.Metres=Wrap(Stops[Sector.Start].Distance+(Side?-Travel:Travel),Length);
            Out.Doors=FMath::SmoothStep(.45,1.45,FMath::Min(Out.Seconds,Dwell-Out.Seconds));
            return Out;
        }
        int32 Closest(int32 Stop,int32 Side,double Clock,double& Wait)const
        {
            const double Delta=Stops[Stop].Arrival[Side]-Clock-Phase(Side,0);
            const double Deadline=Dwell-DoorTime;
            const int32 Train=FMath::FloorToInt32(Wrap(Delta+Deadline,Period)/Spacing)%Count;
            Wait=Wrap(Delta-Train*Spacing+Deadline,Period)-Deadline;
            return Train;
        }
    };
    struct FPassenger
    {
        int32 Station=INDEX_NONE,Train=INDEX_NONE,Side=0;
        double Heading=0.;
        bool Alight=false,Bus=false,FromHall=false;
        FString Banner,Hint;
        bool Underground()const{return !Bus&&Station!=INDEX_NONE;}
        bool Riding()const{return Train!=INDEX_NONE;}
    };
}
