#pragma once
#include "CoreMinimal.h"

namespace IslandVitals
{
    inline float Pace(float Mind)
    {
        return .55f+.45f*FMath::Clamp(Mind/40.f,0.f,1.f);
    }
    inline float Legacy(float Cold)
    {
        return 37.f-.035f*FMath::Clamp(Cold,0.f,100.f);
    }
    inline float Balance(float Body,float Amount)
    {
        return FMath::FInterpConstantTo(Body,37.f,1.f,Amount);
    }
    constexpr float SleepHours=6.f;
    constexpr float SleepFoodCost=30.f;
    // Charge only the span actually spent asleep.
    template<class T> void Sleep(T& R,float Hours,float FoodPerHour=SleepFoodCost/SleepHours)
    {
        R.Rest=FMath::Clamp(R.Rest+Hours*17.f,0.f,100.f);
        R.Food=FMath::Clamp(R.Food-Hours*FoodPerHour,0.f,100.f);
        R.Illness=FMath::Max(0.f,R.Illness-Hours*90.f);
        R.BodyC=Balance(R.BodyC,Hours*.8f);
    }
    inline bool AudibleLoss(int Loss,float Food){return Loss>0&&Food>0.f;}
    template<class T> int Tick(T& R,float Dt,bool Run,float Air,float Rain,float Wind,float Exposure,float& Debt,
        bool InBed=false,bool InVehicle=false)
    {
        if(InVehicle){Run=false;Air=21.f;Rain=0.f;Wind=0.f;}
        const float Chill=Exposure*FMath::Clamp((10.f-Air)/20.f+Rain*.24f,0.f,1.f);
        const float Heat=FMath::Clamp((Air-30.f)/10.f,0.f,1.f);
        const float Gale=FMath::Clamp((Wind-11.f)/12.f,0.f,1.f);
        R.Illness=FMath::Max(0.f,R.Illness-Dt);
        if(R.BodyC<35.f&&Chill>.25f)R.Illness=300.f;
        const float Target=37.f+(R.Illness>0?1.8f:0.f)+Heat*3.5f-Chill*(3.4f+Gale)+(Run?.22f:0.f);
        R.BodyC=FMath::Clamp(FMath::FInterpTo(R.BodyC,Target,Dt,.018f),32.f,42.f);
        const float Strain=FMath::Max(0.f,FMath::Abs(R.BodyC-37.f)-.5f);
        if(!InBed)R.Food=FMath::Clamp(R.Food-Dt*(Run?.077f:.032f),0.f,100.f);
        // A cold passenger still warms up, without losing spirit while sheltered in transit.
        if(!InVehicle)
        {
            const float Stress=(Run?.027f:0.f)+.05f*Rain+.06f*(Chill+Heat)+.09f*Gale+.07f*Strain;
            R.Rest=FMath::Clamp(R.Rest-Dt*Stress,0.f,100.f);
        }
        Debt=(R.Food<=0||R.Rest<=0)?Debt+Dt:0.f;
        const int Steps=FMath::FloorToInt(Debt/5.f);
        Debt-=Steps*5.f;
        return Steps*((R.Food<=0?1:0)+(R.Rest<=0?1:0));
    }
}
