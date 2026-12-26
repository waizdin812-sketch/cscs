#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "RidgeIsland.generated.h"

class UProceduralMeshComponent;
class UMaterialInstanceDynamic;
class ARidgePawn;

UCLASS()
class ARidgeIsland : public AActor
{
    GENERATED_BODY()
public:
    friend struct FLanwan;
    ARidgeIsland();
    bool Enter(ARidgePawn* Player,bool UseTide);
    virtual void Tick(float Delta) override;
    FString Status() const;
    bool StartOnPass=false;
    void JumpPass(bool ToPass);
    bool IsArchipelago() const { return Tide; }
    static FVector PassOrigin() { return FVector(32000,16000,5100); }
private:
    UPROPERTY() TObjectPtr<class USkeletalMeshComponent> Passer;
    TArray<TSharedPtr<struct FPineClerk>> Clerks;
    TArray<float> Idle;
    FString ServiceHint;
    float Available[3]={};
    void PineLife(APlayerController* PC);
    struct FTile
    {
        int32 Kind,X,Y,Count,Offset;
        TArray<TWeakObjectPtr<UPrimitiveComponent>> Parts;
        bool Loaded=false,Solid=false;
    };
    struct FModel { int32 Count,Indices,Offset; };
    TArray<uint8> Bytes;
    TArray<FTile> Tiles;
    TArray<FModel> Models;
    TArray<FVector> Lamps;
    TWeakObjectPtr<ARidgePawn> Walker;
    UPROPERTY() TArray<TObjectPtr<UMaterialInstanceDynamic>> Surfaces;
    UPROPERTY() TArray<TObjectPtr<class UStaticMesh>> Trees;
    UPROPERTY() TArray<TObjectPtr<class UAudioComponent>> Loops;
    UPROPERTY() TArray<TObjectPtr<class UPointLightComponent>> LocalLights;
    UPROPERTY() TObjectPtr<class UDirectionalLightComponent> Sun;
    UPROPERTY() TObjectPtr<class USkyLightComponent> Sky;
    UPROPERTY() TObjectPtr<class UExponentialHeightFogComponent> Fog;
    UPROPERTY() TObjectPtr<UProceduralMeshComponent> Drops;
    UPROPERTY() TObjectPtr<class USoundBase> Footfall;
    FVector LastPage=FVector(1e7),LastStep=FVector(1e7);
    float LandingSpeed=0, Hour=9.4f, Rain=0, Mist=0, WeatherTime=0, Age=0, AmbientTime=0;
    int32 Location=0,Weather=0,TourFrame=0;
    bool Tour=false;
    bool Tide=false;
    int32 Stops() const;
    bool Decode();
    void Load(FTile& Page,bool Collision);
    void Stream(bool Force);
    void Warp(int Index);
    void Climate(float Delta);
    void Rainfall(FVector Camera);
    void Surroundings();
    float Elevation(float X,float Y) const;
};

