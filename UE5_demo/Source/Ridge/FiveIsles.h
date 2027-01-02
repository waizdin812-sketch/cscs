#pragma once
#include "CoreMinimal.h"
#include "Async/Future.h"
#include "IslandDirectory.h"

// Public coordinates in metres. The old 4096 square is embedded unchanged.
// New districts have stable keys starting at 15. No legacy address is renumbered.
namespace Isles
{
    constexpr int32 Origin=-5120, Extent=12288, Limit=Origin+Extent;
    constexpr int32 Pitch=4, Edge=Extent/Pitch+1, Side=32;
    constexpr int32 FirstFinish=79, Inscription=125, CoachFinish=126;
    constexpr int32 Version=18305;
    constexpr int32 ClimateSide=96, PrintSide=384;
    FString Root();
    inline const TCHAR* Province(int32 Ward)
    {
        return Ward<15?TEXT("澜湾中心"):Ward<23?TEXT("霁峰岛"):Ward<31?TEXT("芦洲岛"):Ward<41?TEXT("长汐岛"):
            Ward<56?TEXT("月汀群岛"):Ward<61?TEXT("雁角群岛"):Ward<65?TEXT("北汐群岛"):TEXT("隼湾岛");
    }
    bool Inflate(const FString& File,TArray<uint8>& Data,int32 Ceiling);
    struct FCell
    {
        int16 Height;
        uint8 Material, Cost, R, G, B, Ward;
        float Z() const {return float(Height)*.02f;}
        bool Valid() const {return Material!=0;}
    };
    static_assert(sizeof(FCell)==8);
    struct FWard
    {
        int32 Key=0;
        FString Name, Landmark;
        FVector Pin=FVector::ZeroVector;
    };
    struct FWorld
    {
        TArray<FCell> Cells;
        TArray<FWard> Wards;
        FDirectory Directory;
        struct FBore { FVector A,B; double Radius; };
        TArray<FBore> Bores;
        bool InsideTunnel(FVector Metres) const;
        TArray<uint8> Approach;
        bool OnApproach(const FVector& Site) const
        {
            if(!InCentre(Site.X,Site.Y)||Approach.IsEmpty())return false;
            const int32 Position=(FMath::FloorToInt32(Site.Y)+1024)*4096+FMath::FloorToInt32(Site.X)+1024;
            return (Approach[Position>>3]&(1u<<(Position&7)))!=0;
        }
        TArray<FVector> ClimateSites;
        bool Load();
        bool Active() const {return Cells.Num()==Edge*Edge;}
        static bool Inside(double X,double Y)
        {
            return X>=Origin&&Y>=Origin&&X<Limit&&Y<Limit;
        }
        static bool InCentre(double X,double Y)
        {
            return X>=-1024&&Y>=-1024&&X<3072&&Y<3072;
        }
        const FCell& At(int32 X,int32 Y) const
        {
            return Cells[FMath::Clamp(Y,0,Edge-1)*Edge+FMath::Clamp(X,0,Edge-1)];
        }
        const FCell& Near(double X,double Y) const
        {
            return At(FMath::RoundToInt32((X-Origin)/Pitch),FMath::RoundToInt32((Y-Origin)/Pitch));
        }
        float Elevation(double X,double Y,float Fallback) const;
    };
    struct FPrint
    {
        FVector2D Point, Forward;
        double Time;
        bool Tyre;
    };
    struct FSurfaceState
    {
        double Refresh=-1.,StampTime=-1.;
        int32 Seed=-1;
        bool Natural=false;
        TArray<FPrint> Press;
        FVector2D Last=FVector2D(1.e8,1.e8);
        FVector2D OriginCm=FVector2D::ZeroVector;
        float Wait=0.f;
        int32 Foot=0;
        TFuture<TArray<FColor>> Computing;
    };
}

