#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Sentry.generated.h"

class ARidgePawn;

UCLASS()
class ARidgeSentry : public AActor
{
    GENERATED_BODY()
    FVector PatrolAnchor=FVector::ZeroVector;
public:
    ARidgeSentry();
    virtual void BeginPlay() override;
    virtual void Tick(float Dt) override;
    virtual float TakeDamage(float Damage,const FDamageEvent& Event,AController* InstigatorController,AActor* Causer) override;
    int Health=100;
    bool Waiting=false;
private:
    enum class EAction { Patrol, Scan, Chase, Raise, Burst, Kneel, LowBurst, Stand, Reload, Hurt, Fall };
    EAction State=EAction::Patrol;
    void Enter(EAction Next);
    void Fire(ARidgePawn* Target);
    bool StepTo(FVector Goal,float Speed,float Dt);
    UPROPERTY() TObjectPtr<class UCapsuleComponent> Capsule;
    UPROPERTY() TObjectPtr<class USkeletalMeshComponent> Body;
    UPROPERTY() TObjectPtr<class UPointLightComponent> Flash;
    UPROPERTY() TObjectPtr<class UStaticMeshComponent> Flame;
    UPROPERTY() TObjectPtr<class USoundBase> Report;
    FVector LastSeen=FVector::ZeroVector;
    int Rounds=6, Route=1;
    UPROPERTY() TObjectPtr<class UPoseableMeshComponent> Silhouette;
    UPROPERTY() TArray<TObjectPtr<class USphereComponent>> Regions;
    FName Detached;
    void MakeTargets();
    void HitEffect(const FDamageEvent& Event,bool Fatal);
    TArray<FTransform> StartPose;
    float BlendAge=0, BlendLength=0;
    float Age=0, Lost=10, Cycle=0, LightTime=0, LastShot=1, Notice=0;
};
