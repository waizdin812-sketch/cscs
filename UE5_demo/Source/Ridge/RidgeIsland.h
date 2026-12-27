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
    bool BreakWindow(const FHitResult& Hit);
    TArray<TPair<FVector,FVector>> Shattered;
    bool StartOnPass=false;
    void JumpPass(bool ToPass);
    bool IsArchipelago() const { return Tide; }
    static FVector PassOrigin() { return FVector(32000,16000,5100); }
private:

    friend struct FPineClerk;
    UPROPERTY() TMap<FString,TObjectPtr<UMaterialInstanceDynamic>> ResidentMaterials;
    TMap<FString,TSharedPtr<const struct FCitizenRig>> ResidentRigs;
    TArray<TSharedPtr<struct FPineClerk>> Clerks;
    TWeakObjectPtr<class UPointLightComponent> StreetBounce;
    TArray<float> Idle;
    int PineWalkStart=0,PineWalkLength=0;
    FString ServiceHint;
    float Available[3]={};
    void StreetPose(TSharedPtr<FPineClerk>& Actor,const FString& Skin,const FVector& Ground,
                    float Heading,const float* Data,int Frame,bool Refresh,float AimPitch=0);
    void PineLife(APlayerController* PC);
    struct FTile
    {
        int32 Kind,X,Y,Count,Offset;
        TArray<TWeakObjectPtr<UPrimitiveComponent>> Parts;
        TArray<FIntPoint> Slices;
        bool Loaded=false,Solid=false;
    };
    struct FModel { int32 Count,Indices,Offset; };
    TArray<uint8> Bytes;
    TArray<FTile> Tiles;
    TArray<FModel> Models;
    struct FOpenPorch
    {
        FVector Sill;
        FVector2D Outward;
        FVector Upper=FVector::ZeroVector;
        FVector Lower=FVector::ZeroVector;
    };
    TArray<FOpenPorch> VillagePorches;
    int32 FabricBase=0;
    int32 FabricVersion=0;
    TMap<int32,TArray<FVector>> RoomLights;
    UPROPERTY() TMap<int32,TObjectPtr<UMaterialInstanceDynamic>> IslandFinishes;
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
    int StepGroup(const UPrimitiveComponent* Floor,const FVector& At) const;
    void Footstep(float Gain);
    float WalkDistance=0;
    FVector PreviousStep=FVector::ZeroVector;
    TArray<uint8> StepPCM;
    TArray<int> StepStarts;
    int StepSide=0;
    float StepWait=0;
    FVector LastPage=FVector(1e7);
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

