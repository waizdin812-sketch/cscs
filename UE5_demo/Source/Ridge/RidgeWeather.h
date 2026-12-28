#pragma once
#include "CoreMinimal.h"

class ARidgePawn;
class UProceduralMeshComponent;
class UDirectionalLightComponent;
class USkyLightComponent;
class UExponentialHeightFogComponent;
class UWindDirectionalSourceComponent;

// Per player, per level. All weather values are shared by lighting, movement and the HUD.
struct FRidgeWeather
{
    enum { Count=12, WindCount=6 };
    int32 Front=0, WindOverride=-1, RouteIndex=0;
    float Hour=8, Temperature=14, Offset=0, MeanWind=0, Speed=0, Heading=30;
    float Rain=0, Snow=0, Wet=0, Frost=0, Cloud=0, Fog=0, Precip=0;
    float Clock=0, Elapsed=0, Probe=0, ParticleClock=0, BaseFriction=8;
    FVector Travel=FVector::ZeroVector,Drift=FVector::ZeroVector;
    bool Auto=true, Covered=false, Visible=true, Ready=false;
    void Advance(ARidgePawn& Pawn,APlayerController& PC,float Dt,bool Coast,float LocalHour);
    FString Name() const;
    FString WindText() const;
    void Select(int32 Index);
    void Simulate(float Dt,float Altitude,bool Snap=false);
private:
    struct FParticleSeed { double Phase,Scale,X,Y,Z; };
    TArray<FParticleSeed> Samples[2];
    TArray<FVector> Vertices,Normals;
    TArray<int32> Indices;
    TArray<FLinearColor> Shades;
    TWeakObjectPtr<UProceduralMeshComponent> Particles;
    TWeakObjectPtr<UDirectionalLightComponent> Sun;
    TWeakObjectPtr<USkyLightComponent> Sky;
    TWeakObjectPtr<UExponentialHeightFogComponent> Haze;
    TWeakObjectPtr<UWindDirectionalSourceComponent> Air;
    FVector LastProbe=FVector::ZeroVector;
    float SunBase=0,SkyBase=0,FogBase=0;
    void Start(ARidgePawn& Pawn,bool Coast);
    void DrawPrecipitation(ARidgePawn& Pawn,const FVector& Eye,const FRotator& View);
};
