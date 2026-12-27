#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "RidgeImpact.generated.h"

class UPoseableMeshComponent;
class UProceduralMeshComponent;
UCLASS()
class ARidgeImpact : public AActor
{
    GENERATED_BODY()
public:
    ARidgeImpact();
    void Start(UPoseableMeshComponent* Target,FName Joint,FVector Direction);
    void Casing(FVector Launch,bool Shell);
    virtual void Tick(float Delta) override;
private:
    struct FDrop { FVector P,V; float Radius; bool Stuck=false; };
    TArray<FDrop> Drops;
    UPROPERTY() TObjectPtr<UProceduralMeshComponent> Spray;
    UPROPERTY() TObjectPtr<UPoseableMeshComponent> Loose;
    FVector Velocity, Spin;
    float Age=0, Radius=0;
};
