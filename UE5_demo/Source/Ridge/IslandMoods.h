#pragma once
#include "CoreMinimal.h"

namespace IslandMoods
{
    inline float Zone(const FVector& Eye,double X,double Y,float Inner,float Outer)
    {
        const float Radius=float(FVector2D(Eye.X*.01-X,Eye.Y*.01-Y).Size());
        return 1.f-FMath::SmoothStep(Inner,Outer,Radius);
    }
    inline float Cypress(const FVector& Eye){return Zone(Eye,700.,838.,95.f,135.f);}
    inline float Infirmary(const FVector& Eye){return Zone(Eye,488.,1848.,101.f,146.f);}
    inline float Derelict(const FVector& Eye){return Zone(Eye,1710.,2664.,73.f,126.f);}
    inline bool SilentWildlife(const FVector& Eye)
    {
        return Cypress(Eye)>.02f||Infirmary(Eye)>.02f||Derelict(Eye)>.09f;
    }
}
