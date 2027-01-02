#pragma once
#include "CoreMinimal.h"

namespace StreetCourts
{
// Local coordinates of the older plazas. U follows the building front,
// V points towards the street. Units here, as in the map banks, are m.
struct FForecourt
{
    double X,Y,Height,AlongX,AlongY;

    FVector Position(double U,double V,double Offset) const
    {
        return FVector(X+U*AlongX+V*AlongY,Y+U*AlongY-V*AlongX,Height+Offset);
    }
};

inline constexpr FForecourt Office{2048.002,235.08,8.106,.0399893,.99920};
inline constexpr FForecourt Branch{-121.992,2006.18,10.535,.0898785,.995953};
inline constexpr FForecourt Clinic{2003.87,1198.03,7.300,-.33350,.94275};
inline constexpr FForecourt Circle{-614.5,2670.,8.412,0.,1.};

// Cars in these rows were static sets of five meshes. The actual car,
// owner, stop, door and drive have separate records. Never match by
// proximity to a moving car or by a page index from a different layout.
inline bool DisplayCar(FVector& Pivot)
{
    struct FBank
    {
        const FForecourt* Court;
        double First,Spacing;
        int32 Count,Keep;
        double NewFirst,Depth;
    };
    static constexpr FBank Banks[]={
        {&Office,-8.,-3.12,6,0,0.,0.},
        {&Office, 8., 3.12,6,0,0.,0.},
        {&Branch,-8.,-3.12,6,0,0.,0.},
        {&Branch, 8., 3.12,1,1,9.70,14.60},
        {&Branch,11.12,3.12,5,5,24.10,1.20},
        {&Clinic,-8.74,-3.12,6,4,-21.74,-1.11},
        {&Clinic, 7.26, 3.12,1,1,18.36,5.71},
        {&Clinic,10.38, 3.12,5,5,23.25,.55},
    };
    for(const FBank& Bank:Banks)
    {
        const FForecourt& Plot=*Bank.Court;
        if(FMath::Abs(Pivot.Z-Plot.Height-.034)>.004)continue;
        const double U=(Pivot.X-Plot.X)*Plot.AlongX+(Pivot.Y-Plot.Y)*Plot.AlongY;
        const int32 Slot=FMath::RoundToInt((U-Bank.First)/Bank.Spacing);
        if(Slot<0||Slot>=Bank.Count)continue;
        const double Step=Slot*Bank.Spacing;
        if(!Pivot.Equals(Plot.Position(Bank.First+Step,15.,.034),.014))continue;
        if(Slot>=Bank.Keep)return false;
        Pivot=Plot.Position(Bank.NewFirst+Step,Bank.Depth,.022);
        return true;
    }
    // The two shopping forecourts and the circular drive.
    // The curbside stalls in use now have assigned residents.
    if(Pivot.Equals(FVector(2194.732,1059.059,7.863),.01))
    {
        Pivot=FVector(2181.65,1068.22,7.851);
        return true;
    }
    static const FVector Reserved[]={
        {2190.204,758.551,7.670},{2186.711,731.838,7.670},
        {-645.970,2570.468,8.446},{-665.616,2581.490,8.446},
        {-680.895,2598.043,8.446},{-690.311,2618.507,8.446},
        {-688.532,2662.970,8.446},{-677.510,2682.616,8.446}
    };
    for(const FVector& Site:Reserved)if(Pivot.Equals(Site,.01))return false;
    return true;
}

// Preserve the original post rotation. The lantern, base and close trim
// use the same pivot. Resolve them before collecting the night emitters.
inline bool Lamp(FVector& Pivot)
{
    struct FPost
    {
        const FForecourt* Court;
        double U,V,NextU,NextV;
        bool Keep=true;
    };
    static constexpr FPost Posts[]={
        {&Office,-28.,23.76,-27.3,22.05},
        {&Office,-14.,23.76,-12.4,24.42},
        {&Branch,  0.,23.76,1.5,18.2},
        {&Branch,-14.,23.76,-15.5,12.1},
        {&Branch, 14.,23.76,17.8,21.48},
        {&Branch, 28.,23.76,30.48,21.7},
        {&Clinic,13.26,23.76,6.72,19.43},
        {&Clinic,-.74,36.24,-3.8,36.24},
        {&Circle,-2.02,-20.29,0.,0.,false},
        {&Circle,-.23,-15.43,-1.47,-12.32},
        {&Circle,.974,-5.18,0.,0.,false},
        {&Circle,.36,-.04,.08,1.55},
        {&Circle,-6.10,13.95,-5.12,12.54},
        {&Circle,-9.617,17.749,0.,0.,false},
        {&Circle,-13.686,20.952,-14.86,22.36},
    };
    for(const FPost& Post:Posts)
    {
        const FForecourt& Plot=*Post.Court;
        if(!Pivot.Equals(Plot.Position(Post.U,Post.V,.054),.012))continue;
        if(!Post.Keep)return false;
        Pivot=Plot.Position(Post.NextU,Post.NextV,.054);
        break;
    }
    return true;
}

inline bool Adjust(int32 Kind,int32 Model,int32 Finish,int32 FabricBase,FVector& Pivot)
{
    if(Kind==14)
    {
        if(Model<FabricBase||Pivot.Z<7.3||Pivot.Z>10.6||
           (Finish!=20&&Finish!=9&&Finish!=12))return true;
        return Lamp(Pivot);
    }
    if(Kind!=1||Model<0||Model>=FabricBase)return true;
    if((Model>=1562&&Model<=1571)||(Model>=1786&&Model<=1790)||
       (Model>=2142&&Model<=2146)||(Model>=2763&&Model<=2767))return DisplayCar(Pivot);
    // The rusted saloon at the hill shops and its trim occupy the
    // live lane. The marked bay beyond the pavement belongs to a driver.
    if((Model==6475||Model==6476)&&Pivot.Equals(FVector(-299.,142.1,51.05),.01))return false;
    if(Model>=2756&&Model<=2758)return Lamp(Pivot);
    if(Finish==24&&Model>=30&&Model<=32)
    {
        // Keep the old planting beds outside the angled forecourt and
        // the woodland parking strip. Trim the shrubs in the bays.
        if(FMath::Abs(Pivot.Z-8.145)<.005&&Pivot.X>1618.3&&Pivot.X<1623.6&&
           Pivot.Y>2133.9&&Pivot.Y<2144.2)return false;
        if(FMath::Abs(Pivot.Z-37.638)<.005&&Pivot.X> -347.08&&Pivot.X< -343.06&&
           Pivot.Y>629.&&Pivot.Y<636.08)return false;
        // Cut back the three hedge ends at the shopping entrances.
        if(Pivot.X<2179.||Pivot.X>2197.)return true;
        if(FMath::Abs(Pivot.Z-7.69)<.005)
            return !((Pivot.X>=2187.&&Pivot.X<2194.&&Pivot.Y>762.&&Pivot.Y<763.1)||
                      (Pivot.X>=2180.2&&Pivot.X<2189.1&&Pivot.Y>727.4&&Pivot.Y<728.7));
        if(FMath::Abs(Pivot.Z-7.883)<.005&&Pivot.X>=2187.&&Pivot.Y>1054.4&&Pivot.Y<1057.)return false;
    }
    if(Finish==9)
    {
        if((Model==2800||Model==2801)&&Pivot.Equals(Office.Position(Model==2800?14.:-14.,21.,.054),.012))return false;
        if(Model==2872&&Pivot.Equals(Branch.Position(-14.,21.,.054),.012))return false;
        if(Model==2871&&Pivot.Equals(Branch.Position(14.,21.,.054),.012))Pivot=Branch.Position(30.6,-2.12,.054);
        if(Model==2837&&Pivot.Equals(Clinic.Position(13.26,21.,.054),.012))return false;
        if(Model==2838&&Pivot.Equals(Clinic.Position(-14.74,21.,.054),.012))Pivot=Clinic.Position(-27.95,-4.4,.054);
    }
    return true;
}
}
