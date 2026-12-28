#pragma once
#include "CoreMinimal.h"
#include "ProceduralMeshComponent.h"

class UMaterialInstanceDynamic;
class UBoxComponent;
struct FIslandTraveller;

struct FRidgeVehicle
{
    TWeakObjectPtr<UProceduralMeshComponent> Wheels[4],Door;
    int32 Signals[5]={-1,-1,-1,-1,-1};
    bool Detailed=false;
    float Radius=35,Axles=252,Angle=0,Steer=0,LastHeading=0;
    FVector Last=FVector::ZeroVector;
    void SetMovement(UProceduralMeshComponent& Body,float Seconds,int32 Flags,float Open,bool Night);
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
        float Front=0,Rear=0,Track=0,Radius=0,Bonnet=0,Tail=0,Width=0,Top=0;
    };
    FPattern Patterns[8][2];
    bool Load(const FString& Source);
    void Assemble(AActor* Owner,const TArray<TObjectPtr<UMaterialInstanceDynamic>>& Palette,
        FIslandTraveller& Car,FRidgeVehicle& Gear,int32 Kind,int32 Resident,bool Near)const;
};
