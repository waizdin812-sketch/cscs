#include "IslandClimate.h"

namespace IslandClimate
{
    int32 FReading::Front() const
    {
        if(Snow>.035f && Rain>.035f)return 6;
        if(Snow>.025f)return Snow>.70f&&Wind>11.f?9:Snow>.32f?8:7;
        if(Rain>.025f)return Rain>.7f?5:Rain>.28f?4:3;
        return Fog>.46f?2:Cloud>.32f?1:0;
    }

    const TCHAR* FReading::Description() const
    {
        static const TCHAR* const Labels[]={TEXT("晴"),TEXT("多云"),TEXT("雾"),TEXT("小雨"),TEXT("雨"),
            TEXT("暴雨"),TEXT("雨夹雪"),TEXT("小雪"),TEXT("雪"),TEXT("暴雪")};
        if(Front()<=1&&Wind>=7.f)return Cloud>.32f?TEXT("多云有风"):TEXT("晴间有风");
        return Labels[Front()];
    }

    FReading At(const FVector& Metres,double Seconds,int32 Seed)
    {
        // Two moving systems with unrelated speeds. The high ridge cools
        // before the saddle. Humid air reaches the west lowlands at dawn.
        const double X=Metres.X*.001,Y=Metres.Y*.001,H=Seconds/3600.;
        const double Phase=double(uint32(Seed)%997u)/997.*2.*UE_DOUBLE_PI;
        const double North=FMath::SmoothStep(.45,2.78,-Y);
        const double South=FMath::SmoothStep(2.86,4.81,Y);
        const double East=FMath::SmoothStep(2.4,4.7,X);
        const double West=FMath::SmoothStep(1.35,3.7,-X);
        const double Day=FMath::Cos((H-14.)*(UE_DOUBLE_PI/12.));
        const double Flow=.49*H-1.23*X-.76*Y+.4*FMath::Sin(.68*Y+.27*H)+Phase;
        const double Humidity=.57*FMath::Sin(Flow)+.27*FMath::Cos(.28*H+1.56*Y-.65*X)
            +.16*FMath::Sin(1.14*H+1.7*X-.55*Y+Phase);
        const double Storm=Humidity+.15*East+.07*North-.10*West-.17*South;
        // Moving breaks in the cloud interrupt a long wet front. The wind
        // follows independent pressure changes even when there is no rain.
        const double Clearing=FMath::SmoothStep(-.25,.68,FMath::Cos(1.61*H-.4*X+.33*Y+Phase*.8));
        const double Breeze=FMath::SmoothStep(.45,.98,FMath::Sin(1.19*H-.5*X+.26*Y+Phase*1.7));
        const double Cloud=FMath::SmoothStep(-.51,.64,Storm)*(1.-.47*Clearing);
        const double Rate=FMath::SmoothStep(.38,.89,Storm)*(1.-Clearing);
        const double Altitude=FMath::Max(0.,Metres.Z-5.);
        const double Temp=17.2-14.6*North+10.*South+2.2*West+Day*(4.1-2.7*Cloud)
            -Altitude*.016-4.5*Cloud+4.8*FMath::Sin(.079*H-.16*X+Phase*.7);
        const double Water=FMath::SmoothStep(-1.1,1.9,Temp);
        const double Dawn=FMath::SmoothStep(.74,.995,FMath::Cos((H-5.6)*UE_DOUBLE_PI/12.));
        FReading Out;
        Out.Celsius=float(Temp);
        Out.Cloud=float(Cloud);
        Out.Fog=float(FMath::Clamp(.11*Cloud+.20*Rate+
            Dawn*(.14+West*.67+North*.22)*FMath::SmoothStep(-.55,.14,Storm),0.,1.));
        Out.Rain=float(Rate*Water);
        Out.Snow=float(Rate*(1.-Water));
        Out.Wind=float(2.7+North*1.7+10.*Rate+1.6*FMath::Sin(.55*Flow)+7.7*Breeze*(1.-Rate));
        Out.Azimuth=float(43.+36.*FMath::Sin(.18*H+Phase)+X*4.+Y*2.);
        return Out;
    }

    FCover Ground(const FVector& Metres,double Seconds,int32 Seed,float Insolation)
    {
        // Integrate on absolute quarter-hour boundaries. Thus off-island
        // accumulation, sleeping and reload all give the same result. The
        // finite 96h window includes both overnight frost and the cold front.
        // At warm sites with no possible snowfall only surface water remains.
        FCover Result;
        const double End=Seconds/900.;
        const int32 Last=FMath::FloorToInt32(End);
        const int32 History=Metres.Y>=-450. && Metres.Z<145.?48:384;
        for(int32 Step=Last-History;Step<=Last;++Step)
        {
            const double Portion=Step==Last?End-Last:Step==Last-History?1.-(End-Last):1.;
            const float Hours=float(.25*Portion);
            const double Middle=(Step+.5)*900.;
            const FReading Sample=At(Metres,Middle,Seed);
            const float Sunlight=FMath::Max(0.f,float(FMath::Cos((Middle/3600.-12.)*(UE_DOUBLE_PI/12.))))*
                (1.f-Sample.Cloud)*Insolation;
            const float MeltRate=.41f*FMath::Max(0.f,Sample.Celsius)+1.56f*Sample.Rain+.54f*Sunlight;
            const float Melt=FMath::Min(Result.DepthCm,Hours*MeltRate);
            Result.DepthCm=FMath::Clamp(Result.DepthCm*(1.f-.026f*Hours)+Hours*Sample.Snow*5.5f-Melt,0.f,39.f);
            Result.Water=FMath::Clamp(Result.Water+Melt*.22f+Hours*(Sample.Rain*2.12f-.091f-
                .45f*Sunlight-.008f*FMath::Max(0.f,Sample.Celsius)),0.f,1.f);
        }
        return Result;
    }
}
