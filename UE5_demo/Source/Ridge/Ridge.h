#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Character.h"
#include "GameFramework/GameModeBase.h"
#include "GameFramework/HUD.h"
#include "RidgeWeather.h"
#include "Lanwan.h"
#include "RidgeBallistics.h"
#include "Ridge.generated.h"

namespace RidgeGloves { struct FSource; }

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
    friend struct RidgeGloves::FSource;
    friend class FRidgeFirstPersonGloves;
    FLanwan Lan;
    UPROPERTY() TArray<TObjectPtr<class UTexture2D>> LanArms;
    UPROPERTY() TObjectPtr<class UTexture2D> LanIcons;
    UPROPERTY() TObjectPtr<class UTexture2D> LanStudio;
    UPROPERTY() TObjectPtr<class UTexture2D> LanChart;
    UPROPERTY() TObjectPtr<class UMaterialInstanceDynamic> LanFigure;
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
    virtual void CalcCamera(float Dt,FMinimalViewInfo& Out) override;
    void InspectView(bool Enable);
    void EmptyView(float Dt,bool Lowering=false);
    void DriveView();
    void RideView();
    void PhoneView(float Dt);
    bool AdventureView(float Dt);
    UPROPERTY() TObjectPtr<class UProceduralMeshComponent> HeldMesh;
    UPROPERTY() TObjectPtr<class UProceduralMeshComponent> HeldDetail;
    TWeakObjectPtr<UProceduralMeshComponent> HiddenDrop;
    TArray<FTransform> HandBind;
    int HeldKind=INDEX_NONE,PrintedContact=INDEX_NONE;
    float HandCycle=0,StrideAmount=0,AirLift=0,Landing=0,ReturnHands=0,CarriedRise=0,FlashlightRise=0;
    bool WasAirborne=false;
    float FloorLean=0.f;
    UPROPERTY() TObjectPtr<class UProceduralMeshComponent> Handset;
    float PhoneLift=0,PhoneTime=-1,PhoneSway=0;
    float BoothLean=0;
    int BoothIndex=INDEX_NONE;
    FRotator StreetView=FRotator::ZeroRotator;
    void BoothView(float Dt);
    int64 DisplayState=INDEX_NONE;
    UPROPERTY() TObjectPtr<class UProceduralMeshComponent> DashMesh;
    UPROPERTY() TObjectPtr<class UProceduralMeshComponent> RideRoom;
    UPROPERTY() TObjectPtr<class UProceduralMeshComponent> RideDash;
    UPROPERTY() TObjectPtr<class UProceduralMeshComponent> RideRim;
    UPROPERTY() TObjectPtr<class UProceduralMeshComponent> DoorTrim;
    UPROPERTY() TObjectPtr<class UProceduralMeshComponent> RimMesh;
    UPROPERTY() TObjectPtr<class UPoseableMeshComponent> DriverHands;
    UPROPERTY() TObjectPtr<class UPointLightComponent> DashLight;
    TArray<FTransform> DrivingPose;
    int DriveIndices[39]={};
    int DrivingStyle=-1,LastStyle=-1;
    float LastSteer=360;
    float OrbitYaw=0,OrbitPitch=0,OrbitDistance=372;
    UPROPERTY() TObjectPtr<class USkeletalMeshComponent> EmptyRig;
    UPROPERTY() TObjectPtr<class UPoseableMeshComponent> Palms;
    float CrouchBlend=0.f;
    int EmptyStyle=INDEX_NONE;
    void FieldJump(){if(!Lan.Motion.Busy()&&!Lan.Inspect&&!Lobby && (!Lan.Playing || (!Lan.InCar() && !Lan.Panel && Health>0 && Lan.World.People.FindChecked(Lan.Id).Energy>12)))Jump();}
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
    float CrossGap() const;
    bool HeadHit=false,KillHit=false;
private:
    bool ConfirmedThisShot=false;
    FRidgeBallistics Ballistics;
    float Pressure=0,Recoil=0,PendingKick=0;
    float GaitTime=0,GaitBob=0;
    float Cone() const;
    float WeaponSpeed() const {return Ballistics.Speed*2.54f;}
    void Confirm(FVector Point,FVector Direction,bool Head,bool Fatal,bool Spray);
    void Flinch(int Damage);
    void CycleFire(float Dt);
    void Eject();
    void Strike(const FHitResult& Hit,bool Melee,bool Shotgun,int Pellet);
    static constexpr float HipFov=90.f;
    static constexpr float RunSpeed=230.f*2.54f; // CSCS units/s to cm/s
    float LookScale() const;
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
    bool SingleThrowClip()const;
    // The current viewmodel remains the only animation driver.
    UPROPERTY() TObjectPtr<USkeletalMeshComponent> BareHands;
    enum EHandStyle : uint8 { Male, Grey, Ember, Bare };
    bool PrepareHands(EHandStyle Style);
    static void FitHandSurface(class USkinnedMeshComponent& Arms,EHandStyle Style);
    static void ApplyHandFinish(class USkinnedMeshComponent& Arms,USkeletalMesh& Source,EHandStyle Style);
    EHandStyle HandStyle=Male;
    void EquipView();
    bool UsesManualFeed() const
    {
        static const TSet<FName> Rifles={TEXT("type38"),TEXT("kar98k"),TEXT("m1903"),TEXT("enfield4"),TEXT("cn53"),TEXT("m700"),TEXT("zhongzheng"),TEXT("type97"),TEXT("mosiniron")};
        return Rifles.Contains(Names[Slot]);
    }
    void UpdateView(float Dt);
    FTransform ViewGait(float Dt,FName Weapon);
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
    UPROPERTY() TMap<FString,TObjectPtr<USoundBase>> PeerAudio;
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
    uint8 ScopeStep=0;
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






