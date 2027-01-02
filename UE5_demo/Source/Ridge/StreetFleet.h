#pragma once
#include "CoreMinimal.h"
#include "ProceduralMeshComponent.h"

class UMaterialInstanceDynamic;
class UBoxComponent;
class USpotLightComponent;
class UWorld;
struct FCollisionQueryParams;
struct FIslandTraveller;

struct FRidgeVehicle
{
    TWeakObjectPtr<UProceduralMeshComponent> Wheels[4],Door;
    TWeakObjectPtr<USpotLightComponent> LowBeam[2];
    FVector Headlight=FVector::ZeroVector;
    FVector DriverHinge=FVector::ZeroVector;
    int32 DriverStyle=INDEX_NONE;
    bool Touring=false;
    int32 Signals[5]={-1,-1,-1,-1,-1};
    bool Detailed=false;
    float SeatLift=0;
    float Radius=35,Axles=252,Angle=0,Steer=0,LastHeading=0;
    float ForeAxle=126.f,HalfTrack=80.f;
    bool HasSupport=false;
    FVector Last=FVector::ZeroVector;
    void FollowRoad(UWorld& Scene,const FCollisionQueryParams& Query,FVector& Centre,FRotator& Pose,
                    const USceneComponent& Body,float Seconds,double Weight);
    void SetMovement(UProceduralMeshComponent& Body,float Seconds,int32 Flags,float Open,bool Night,double Distance=MAX_dbl);
    void Disassemble();
};

struct FStreetFleet
{
    struct FSection
    {
        int32 Material=0;
        TArray<int32> Painted;
        FProcMeshSection Mesh;
    };
    struct FPattern
    {
        TArray<FSection> Parts[8];
        FVector Hinge=FVector::ZeroVector;
        float SeatLift=0;
        float Front=0,Rear=0,Track=0,Radius=0,Bonnet=0,Tail=0,Width=0,Top=0;
    };
    FPattern Patterns[8][2];
    bool TouringFleet=false;
    TWeakObjectPtr<UMaterialInstanceDynamic> CoachFinish;
    bool Load(const FString& Source,bool Touring=false);
    void Assemble(AActor* Owner,const TArray<TObjectPtr<UMaterialInstanceDynamic>>& Palette,
        FIslandTraveller& Car,FRidgeVehicle& Gear,int32 Kind,int32 Resident,bool Near)const;
};
