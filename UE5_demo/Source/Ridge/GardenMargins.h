#pragma once
#include "CoreMinimal.h"

// Trim only the old district survey. Each 14 x 20 m garden has five
// north/south rows 3 m apart. A bit marks one complete 2 m section of
// raised bed affected by a road, pavement, driveway or turning area.
// Include the paved shoulders and the coast path beside the beach.
// Leave whole usable runs between the driveways. Use the
// same footprint for the soil mesh and the crops streamed in later.
// The separate four perimeter posts are numbered west to east, then south.
namespace GardenMargins
{
struct FPlot
{
    int32 X,Y;
    uint16 Beds[5];
    uint8 Posts;
};

inline constexpr FPlot Cuts[]={
    {-474,2598,{0x007,0x007,0x1ff,0x1ff,0x1ff},11},
    {-369,190,{0x03f,0x03f,0x07f,0x1ff,0x1ff},15},
    {-364,2420,{0x1ff,0x1ff,0x1ff,0x03f,0x03f},3},
    {-172,640,{0x1ff,0x1ff,0x03f,0x000,0x000},5},
    {-68,-623,{0x000,0x000,0x000,0x180,0x1c0},8},
    {-63,178,{0x03f,0x03f,0x03f,0x03f,0x03f},3},
    {-54,-20,{0x1f8,0x1f8,0x1f8,0x1f8,0x1ff},14},
    {38,1892,{0x07f,0x07f,0x07f,0x07f,0x07f},3},
    {60,14,{0x000,0x000,0x000,0x000,0x000},5},
    {250,2132,{0x1f1,0x1e0,0x1e3,0x1cf,0x1ff},15},
    {373,122,{0x1ff,0x1ff,0x1f8,0x1f8,0x1f8},5},
    {503,-592,{0x1e0,0x1f0,0x1f8,0x1fc,0x1ff},12},
    {780,2075,{0x000,0x000,0x000,0x003,0x007},2},
    {1336,1335,{0x000,0x000,0x1e3,0x1ff,0x1ff},10},
    {1480,2160,{0x1ff,0x1ff,0x1ff,0x1fc,0x1f8},13},
    {1746,225,{0x1ff,0x1ff,0x178,0x030,0x000},5},
    {2197,1482,{0x1ff,0x1ff,0x1ff,0x1fc,0x1f0},13},
    {2305,619,{0x1c0,0x1fc,0x1fc,0x1ff,0x1ff},12},
    {2356,158,{0x000,0x1ff,0x1ff,0x1ff,0x1ff},10},
    {2420,202,{0x1ff,0x1ff,0x1ff,0x1ff,0x000},5},
    {2487,2760,{0x007,0x007,0x007,0x03f,0x03f},3},
    {2561,1030,{0x18f,0x18f,0x18f,0x1ff,0x1ff},15},
    {2728,2502,{0x03f,0x07f,0x1ff,0x1fc,0x1f8},9},
    {2824,1868,{0x000,0x100,0x180,0x180,0x180},8},
};

inline bool Remove(const FVector& Metres,bool Post)
{
    for(const auto& Plot:Cuts)
    {
        const double X=Metres.X-Plot.X;
        const double Y=Metres.Y-Plot.Y;
        if(FMath::Abs(X)>7.14||FMath::Abs(Y)>10.14)continue;
        if(Post)
        {
            if(FMath::Abs(FMath::Abs(X)-7.)>.13||FMath::Abs(FMath::Abs(Y)-10.)>.13)continue;
            const int32 Number=(X>0.?1:0)+(Y>0.?2:0);
            return (Plot.Posts&(1u<<Number))!=0;
        }
        const int32 Row=FMath::RoundToInt(X/3.)+2;
        const int32 Cell=FMath::FloorToInt((Y+9.)*.5);
        if(Row<0||Row>=5||Cell<0||Cell>=9||FMath::Abs(X-(Row-2)*3.)>.81)continue;
        return (Plot.Beds[Row]&(1u<<Cell))!=0;
    }
    return false;
}
}
