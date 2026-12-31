#pragma once
#include "CoreMinimal.h"

namespace Isles
{
    // Berth origins in metres, yaw points offshore. Routes and time are
    // shared by the chart, journey planner and passenger simulation.
    struct FPort
    {
        FVector Deck;
        double Yaw;
        const TCHAR* Title;
        bool Vehicle;
    };
    inline const FPort Ports[]={
        {{-668,2920,3.55},90,TEXT("西南港车渡"),true},
        {{868,3108,3.55},90,TEXT("南岬客渡"),false},
        {{288,3704,3.55},-90,TEXT("椰渡码头"),true},
        {{2654,86,3.54},0,TEXT("东北客运港"),false},
        {{3840,52,3.55},180,TEXT("灯海码头"),false},
        {{4284,2364,3.55},90,TEXT("东坞码头"),false},
        {{2500,4788,3.55},0,TEXT("青礁码头"),false},
        {{6052,-2996,3.55},-90,TEXT("砾港补给码头"),false},
        {{6068,-3468,3.55},90,TEXT("隼湾军港"),false}};
    struct FFerry
    {
        int32 From, To, First, Last, Every, Minutes;
        const TCHAR* Name;
        TArray<FVector2D> Channel;
        bool Cars() const {return Ports[From].Vehicle&&Ports[To].Vehicle;}
        int32 Other(int32 Port) const {return Port==From?To:From;}
        int32 VehicleSpaces(int32 Time,int32 Seed) const
        {
            // Seven bookable bays and a protected local return bay.
            return Cars()?8-int32((uint32(Time/Every)*73u+uint32(Seed)*13u)%8u):0;
        }
        int32 Wait(int32 Port,int32 Now,bool Guaranteed=false) const
        {
            const int32 Start=First+(Port==To?Every/2:0);
            const int32 Minute=(Now%1440+1440)%1440;
            if(Guaranteed&&Cars()&&Port==To)
                return (Start-Minute+1440)%Every;
            const int32 Departure=Start+FMath::Max(0,(Minute-Start+Every-1)/Every)*Every;
            if(Departure<=Last+(Port==To?Every/2:0))return Departure-Minute;
            return Start+1440-Minute;
        }
    };
    inline const FFerry Boats[]={
        {0,2,330,1320,90,31,TEXT("南湾车客渡"),{{-668,3150},{-305,3428},{228,3490},{288,3566}}},
        {1,2,370,1330,60,19,TEXT("南岬快船"),{{868,3270},{730,3384},{420,3470},{306,3582}}},
        {3,4,360,1380,60,21,TEXT("灯海轮渡"),{{2812,86},{3320,47},{3690,52}}},
        {5,6,390,1230,120,46,TEXT("青礁航线"),{{4284,2678},{4048,3152},{3128,3880},{2736,4736}}},
        {7,8,320,1370,30,11,TEXT("隼湾交通艇"),{{6052,-3136},{6068,-3324}}}};
}
