#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Character.h"
#include "GameFramework/GameModeBase.h"
#include "GameFramework/HUD.h"
#include "Ridge.generated.h"

UCLASS()
class ARidgeMode : public AGameModeBase
{
    GENERATED_BODY()
public:
    ARidgeMode();
};

UCLASS()
class ARidgeHUD : public AHUD
{
    GENERATED_BODY()
public:
    virtual void DrawHUD() override;
};

struct FRidgeParticle
{
    TWeakObjectPtr<class AStaticMeshActor> Model;
    FVector Velocity;
    float Life, Age, Size, Gravity;
    int Style;
};

UCLASS()
class ARidgePawn : public ACharacter
{
    GENERATED_BODY()
public:
    ARidgePawn();
    virtual void BeginPlay() override;
    virtual void SetupPlayerInputComponent(UInputComponent* Input) override;
    virtual void Tick(float Dt) override;
    virtual void EndPlay(const EEndPlayReason::Type Reason) override;
    int RecordingFrame() const { return Frame; }
    void ReceiveRound(int Damage);
    int Health=100;
    float Wound=0;
    int Slot=0, Pending=0;
    int Ammo[5]={30,15,0,5,3}, Reserve[5]={120,60,0,20,0};
    float SwitchTime=0, Action=0;
    float Aim=0, Kick=0, Reload=0, HitTime=0;
private:
    UPROPERTY() TObjectPtr<class UCameraComponent> Eye;
    UPROPERTY() TObjectPtr<UStaticMeshComponent> Gun;
    UPROPERTY() TObjectPtr<class USkeletalMeshComponent> Patrol;
    bool RigReady=false, Drill=false;
    float ShotAge=1.f, AimBlend=0.f;
    void AnimatePatrol(float Dt);
    void RifleDrill();
    void Encounter();
    bool WatchSentry=false;
    TWeakObjectPtr<class ARidgeSentry> Sentry;
    UPROPERTY() TObjectPtr<UStaticMeshComponent> Support;
    UPROPERTY() TObjectPtr<class UPointLightComponent> Flash;
    UPROPERTY() TObjectPtr<UStaticMeshComponent> Accessory;
    UPROPERTY() TObjectPtr<UStaticMeshComponent> Muzzle;
    UPROPERTY() TObjectPtr<UPointLightComponent> Blast;
    UPROPERTY() TArray<TObjectPtr<UStaticMesh>> Models;
    UPROPERTY() TArray<TObjectPtr<class USoundBase>> Cues;
    TArray<FRidgeParticle> Particles;
    TWeakObjectPtr<class AStaticMeshActor> Thrown;
    FVector TossVelocity=FVector::ZeroVector;
    float Fuse=0, BlastTime=0;
    bool Released=false, BladeHit=false;
    void Select(int Index);
    void Equip();
    void One(){Select(0);}
    void Two(){Select(1);}
    void Three(){Select(2);}
    void Four(){Select(3);}
    void Five(){Select(4);}
    void Sound(int Index);
    void Trace(bool Melee);
    void Throw();
    void Burst(const FVector& Point);
    void Effects(float Dt);
    AStaticMeshActor* Prop(int Id,const FVector& Point);
    void Particle(int Id,FVector Point,FVector Velocity,float Life,float Size,float Gravity);
    void Demo();
    void Capture(int32 W,int32 H,const TArray<FColor>& Pixels);
    int Frame=-1, Written=0;
    FDelegateHandle Hook;
    FString Reels;
    UPROPERTY() TObjectPtr<UStaticMesh> Spark;
    UPROPERTY() TObjectPtr<UStaticMesh> Dust;
    TArray<TWeakObjectPtr<class AStaticMeshActor>> Clouds;
    float Clock=0, Step=0, Cooldown=0, FlashTime=0;
    bool Firing=false, Zoom=false;
    void Fire();
    void StartFire();
    void StopFire();
    void Raise();
    void Lower();
    void Magazine();
    void LookX(float V);
    void LookY(float V);
};
