#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Character.h"
#include "GameFramework/GameModeBase.h"
#include "GameFramework/HUD.h"
#include "RidgeWeather.h"
#include "Lanwan.h"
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
    FRidgeWeather Atmosphere;
    friend struct FLanwan;
    FLanwan Lan;
    UPROPERTY() TObjectPtr<class UTexture2D> LanAtlas;
    bool SurvivalLaunch=false;
    UPROPERTY() TObjectPtr<class ARidgeLobby> Lobby;
    void Deploy();
    FString OperatorId;
    UPROPERTY() TObjectPtr<class UTexture2D> Portrait;
    int Gear=0;
    bool Night=false;
    FName Names[6]={TEXT("m4a1"),TEXT("usp"),TEXT("knife"),TEXT("awp"),TEXT("hegrenade"),NAME_None};
    int Capacity[6]={30,15,0,5,3,7};
    float Interval[6]={.098f,.22f,0,1.13f,0,.24f};
    FString Title() const;
    void FieldJump(){if(!Lobby && (!Lan.Playing || (Lan.World.Driver!=Lan.Id && !Lan.Panel && Health>0 && Lan.World.People.FindChecked(Lan.Id).Energy>12)))Jump();}
    int TourEnd=0;
    void LobbyFrame();
    TWeakObjectPtr<class ARidgeIsland> Island;
    void ChangeMap(bool Tide=false);
    virtual void BeginPlay() override;
    virtual void SetupPlayerInputComponent(UInputComponent* Input) override;
    virtual void Tick(float Dt) override;
    virtual void EndPlay(const EEndPlayReason::Type Reason) override;
    int RecordingFrame() const { return Frame; }
    bool IsScopeVisible() const { return Slot == 3 && Aim >= .8f; }
    void ReceiveRound(int Damage);
    bool IsMosin() const { return Names[Slot]==TEXT("uni_mosin"); }
    UPROPERTY() TObjectPtr<class UTexture2D> MosinScope;
    int Health=100;
    float Wound=0;
    int Slot=0, Pending=0;
    int Ammo[6]={30,15,0,5,3,7}, Reserve[6]={120,60,0,20,0,35};
    float SwitchTime=0, Action=0;
    float Aim=0, Kick=0, Reload=0, HitTime=0;
private:
    UPROPERTY() TObjectPtr<class UCameraComponent> Eye;
    UPROPERTY() TObjectPtr<UStaticMeshComponent> Gun;
    UPROPERTY() TObjectPtr<class USkeletalMeshComponent> Patrol;
    UPROPERTY() TObjectPtr<class UProceduralMeshComponent> UniMesh;
    TSharedPtr<struct FUniView> Uni;
    float DrawAge=0;
    int32 InsertCount=0,Inserted=0;
    float ReloadDuration=0;
    UPROPERTY() TObjectPtr<USkeletalMeshComponent> ViewArms;
    UPROPERTY() TMap<FName,TObjectPtr<class UAnimSequence>> ViewClips;
    bool PlayView(FName Key, float Duration=0.f);
    // The current viewmodel remains the only animation driver.
    UPROPERTY() TObjectPtr<USkeletalMeshComponent> BareHands;
    enum EHandStyle : uint8 { Male, Grey, Ember, Bare };
    EHandStyle HandStyle=Male;
    void EquipView();
    void UpdateView(float Stride);
    bool HasView() const { return Uni.IsValid() || !ViewClips.IsEmpty(); }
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
    UPROPERTY() TMap<FName,TObjectPtr<USoundBase>> PistolAudio;
    UPROPERTY() TMap<FName,TObjectPtr<USoundBase>> HeritageAudio;
    void HeritageCue(FName Id);
    void PistolCue(FName Key);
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






