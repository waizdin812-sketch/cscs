#include "Ridge.h"
#include "Sentry.h"
#include "Components/SkeletalMeshComponent.h"
#include "Animation/AnimSequence.h"
#include "Engine/SkeletalMesh.h"
#include "Camera/CameraComponent.h"
#include "Camera/CameraActor.h"
#include "Components/StaticMeshComponent.h"
#include "Components/CapsuleComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/InputComponent.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "Engine/Canvas.h"
#include "Engine/StaticMeshActor.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "Kismet/GameplayStatics.h"
#include "Sound/SoundBase.h"
#include "Modules/ModuleManager.h"
#include "Engine/GameViewportClient.h"
#include "UnrealClient.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "HAL/FileManager.h"
#include "Engine/Texture2D.h"
#include "Kismet/KismetMathLibrary.h"

namespace
{
constexpr int Capacity[]={30,15,0,5,3};
const TCHAR* Titles[]={TEXT("R-7  AUTO"),TEXT("K-9  SEMI"),TEXT("KNIFE"),TEXT("S-4  BOLT"),TEXT("GRENADE")};
const TCHAR* Sounds[]={TEXT("Report"),TEXT("Snap"),TEXT("Slash"),TEXT("Crack"),TEXT("Toss"),TEXT("Boom"),TEXT("Thud"),TEXT("DrawGear"),TEXT("Cycle")};
}

IMPLEMENT_PRIMARY_GAME_MODULE(FDefaultGameModuleImpl, Ridge, "Ridge");

ARidgeMode::ARidgeMode()
{
    DefaultPawnClass=ARidgePawn::StaticClass();
    HUDClass=ARidgeHUD::StaticClass();
}

ARidgePawn::ARidgePawn()
{
    PrimaryActorTick.bCanEverTick=true;
    GetCapsuleComponent()->InitCapsuleSize(34,88);
    GetCharacterMovement()->MaxWalkSpeed=445;
    GetCharacterMovement()->JumpZVelocity=440;
    bUseControllerRotationYaw=true;
    Eye=CreateDefaultSubobject<UCameraComponent>(TEXT("Eye"));
    Eye->SetupAttachment(GetCapsuleComponent());
    Eye->SetRelativeLocation(FVector(0,0,73));
    Eye->bUsePawnControlRotation=true;
    Gun=CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Carbine"));
    Gun->SetupAttachment(Eye);
    Patrol=CreateDefaultSubobject<USkeletalMeshComponent>(TEXT("PatrolRig"));
    Patrol->SetupAttachment(Gun);
    // Legacy FBX import bakes the Blender axis conversion into the animated
    // root. Gun uses the original static-mesh basis, so undo that half turn.
    Patrol->SetRelativeRotation(FRotator(0,180,0));
    Patrol->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    Patrol->SetCastShadow(false);
    Patrol->SetOnlyOwnerSee(true);
    Patrol->SetVisibility(false);
    Patrol->SetAnimationMode(EAnimationMode::AnimationSingleNode);
    Patrol->VisibilityBasedAnimTickOption=EVisibilityBasedAnimTickOption::AlwaysTickPoseAndRefreshBones;
    Support=CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Glove"));
    Support->SetupAttachment(Gun);
    Accessory=CreateDefaultSubobject<UStaticMeshComponent>(TEXT("MovingPart"));
    Accessory->SetupAttachment(Gun);
    Muzzle=CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Flare"));
    Muzzle->SetupAttachment(Gun);
    Blast=CreateDefaultSubobject<UPointLightComponent>(TEXT("BurstLight"));
    Blast->SetupAttachment(GetCapsuleComponent());
    Blast->SetAbsolute(true,true,true);
    Blast->SetLightColor(FLinearColor(1,.24f,.035f));
    Blast->SetCastShadows(false);
    Blast->SetAttenuationRadius(1350);
    Blast->SetIntensity(0);
    for(auto* Part : {Gun.Get(),Support.Get(),Accessory.Get(),Muzzle.Get()})
    {
        Part->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Part->SetCastShadow(false);
        Part->SetOnlyOwnerSee(true);
        Part->SetGenerateOverlapEvents(false);
    }
    Flash=CreateDefaultSubobject<UPointLightComponent>(TEXT("Pulse"));
    Flash->SetupAttachment(Gun);
    Flash->SetRelativeLocation(FVector(-65,0,-5));
    Flash->SetLightColor(FLinearColor(1,.39f,.09f));
    Flash->SetAttenuationRadius(290);
    Flash->SetCastShadows(false);
    Flash->SetIntensity(0);
}


void ARidgePawn::BeginPlay()
{
    Super::BeginPlay();
    auto* Arms=LoadObject<USkeletalMesh>(nullptr,TEXT("/Game/Patrol/SK_Patrol.SK_Patrol"));
    auto* Take=LoadObject<UAnimSequence>(nullptr,TEXT("/Game/Patrol/SK_Patrol_Anim.SK_Patrol_Anim"));
    if(Arms && Take && Arms->GetSkeleton()==Take->GetSkeleton() && Take->GetPlayLength()>=4.79f)
    {
        Patrol->SetSkeletalMesh(Arms);
        Patrol->SetAnimation(Take);
        Patrol->Play(false);
        Patrol->SetPlayRate(0.f);
        Patrol->SetPosition(0,false);
        Patrol->AddTickPrerequisiteActor(this);
        RigReady=Patrol->GetBoneIndex(TEXT("index_3_l"))!=INDEX_NONE &&
                 Patrol->GetBoneIndex(TEXT("magazine"))!=INDEX_NONE &&
                 Patrol->GetBoneIndex(TEXT("muzzle"))!=INDEX_NONE;
        UE_LOG(LogTemp,Display,TEXT("PATROL ready=%d bones=%d time=%.3f muzzle=%s"),int(RigReady),Patrol->GetNumBones(),Take->GetPlayLength(),*Patrol->GetSocketTransform(TEXT("muzzle"),RTS_Component).GetLocation().ToString());
    }
    if(!RigReady)UE_LOG(LogTemp,Warning,TEXT("Patrol rig missing, using static fallback"));
    Drill=FParse::Param(FCommandLine::Get(),TEXT("PatrolDemo"));
    for(const TCHAR* Name : {TEXT("Carbine"),TEXT("Sidearm"),TEXT("Blade"),TEXT("LongGlass"),TEXT("ThrowHand"),
                             TEXT("Slide"),TEXT("Orb"),TEXT("FXBloomCore"),TEXT("FXFireball"),TEXT("FXSoot"),
                             TEXT("FXDustRing"),TEXT("Cinder"),TEXT("Support"),TEXT("Scuff"),TEXT("Plume")})
    {
        auto* Mesh=LoadObject<UStaticMesh>(nullptr,*FString::Printf(TEXT("/Game/Field/%s.%s"),Name,Name));
        if(!Mesh)UE_LOG(LogTemp,Error,TEXT("Missing mesh %s"),Name);
        Models.Add(Mesh);
    }
    for(auto Name:Sounds)
    {
        auto* Cue=LoadObject<USoundBase>(nullptr,*FString::Printf(TEXT("/Game/Field/%s.%s"),Name,Name));
        if(!Cue)UE_LOG(LogTemp,Error,TEXT("Missing sound %s"),Name);
        Cues.Add(Cue);
    }
    Support->SetStaticMesh(Models[12]);
    Spark=Models[13]; Dust=Models[14];
    Muzzle->SetStaticMesh(Models[7]);
    Equip();
    if(Drill){ Frame=-144; Reels=FPaths::ProjectSavedDir()/TEXT("Patrol");
        IFileManager::Get().MakeDirectory(*Reels,true);
        Hook=UGameViewportClient::OnScreenshotCaptured().AddUObject(this,&ARidgePawn::Capture);
    }
    else if(FParse::Param(FCommandLine::Get(),TEXT("RidgeTest")))
    {
        Frame=-24;
        Reels=TEXT("Test");
    }
    else if(FParse::Param(FCommandLine::Get(),TEXT("RidgeReel")))
    {
        Reels=FPaths::ProjectSavedDir()/TEXT("Reel");
        IFileManager::Get().MakeDirectory(*Reels,true);
        Hook=UGameViewportClient::OnScreenshotCaptured().AddUObject(this,&ARidgePawn::Capture);
        Frame=-144;
    }
    else if(!FParse::Param(FCommandLine::Get(),TEXT("NoSentry")))
    {
        WatchSentry=FParse::Param(FCommandLine::Get(),TEXT("SentryDemo"));
        FHitResult Ground;
        if(GetWorld()->LineTraceSingleByChannel(Ground,FVector(455,-354,360),FVector(455,-354,-180),ECC_Visibility,FCollisionQueryParams(NAME_None,true,this)))
        {
            Sentry=GetWorld()->SpawnActor<ARidgeSentry>(Ground.ImpactPoint+FVector(0,0,91),FRotator(0,90,0));
            if(Sentry.IsValid())Sentry->Waiting=WatchSentry;
        }
        if(!Sentry.IsValid())UE_LOG(LogTemp,Error,TEXT("SENTRY spawn failed"));
        if(WatchSentry)
        {
            Frame=-110;
            Reels=FPaths::ProjectSavedDir()/TEXT("Encounter");
            if(!FParse::Param(FCommandLine::Get(),TEXT("NoFrames")))
            {
                IFileManager::Get().MakeDirectory(*Reels,true);
                Hook=UGameViewportClient::OnScreenshotCaptured().AddUObject(this,&ARidgePawn::Capture);
            }
        }
    }
}

void ARidgePawn::ReceiveRound(int Damage)
{
    Health=FMath::Max(0,Health-Damage);Wound=.32f;
    if(!Health)UGameplayStatics::OpenLevel(this,FName(TEXT("/Game/Ridge")));
}

void ARidgePawn::Encounter()
{
    if(Frame==-100 && FParse::Param(FCommandLine::Get(),TEXT("SentrySide")))
    {
        const FVector Point(93,73,132);
        auto* Camera=GetWorld()->SpawnActor<ACameraActor>(Point,(FVector(345,-274,113)-Point).Rotation());
        Camera->GetCameraComponent()->SetFieldOfView(58);
        CastChecked<APlayerController>(Controller)->SetViewTarget(Camera);
        SetActorHiddenInGame(true);
    }
    if(++Frame<0)return;
    if(Frame>=345)
    {
        UE_LOG(LogTemp,Display,TEXT("ENCOUNTER END frames=%d npc=%d player=%d"),Written,Sentry.IsValid()?Sentry->Health:-1,Health);
        GetWorld()->GetFirstPlayerController()->ConsoleCommand(TEXT("quit"));
        return;
    }
    if(Sentry.IsValid())
    {
        Sentry->Waiting=false;
        FVector Target=Sentry->GetActorLocation()+FVector(0,0,Sentry->Health?29:5);
        Controller->SetControlRotation((Target-Eye->GetComponentLocation()).Rotation());
        if(Frame==228 || Frame==242 || Frame==256 || Frame==270)Fire();
    }
    if(Hook.IsValid())FScreenshotRequest::RequestScreenshot(false);
}
void ARidgePawn::Sound(int Id)
{
    if(Cues[Id])UGameplayStatics::PlaySound2D(this,Cues[Id],.78f);
    UE_LOG(LogTemp,Display,TEXT("CUE %d %s"),Frame,Sounds[Id]);
}
void ARidgePawn::Select(int Index)
{
    if(Index==Slot || SwitchTime>0 || Action>0)return;
    Firing=false;Zoom=false;Reload=0;
    SwitchTime=.42f;Pending=Index;
    Sound(7);
}
void ARidgePawn::Equip()
{
    Slot=Pending;
    ShotAge=1.f;
    AimBlend=0;
    const bool UseRig=Slot==0 && RigReady;
    USceneComponent* Parent=UseRig?static_cast<USceneComponent*>(Patrol.Get()):Gun.Get();
    const FName Mount=UseRig?FName(TEXT("muzzle")):NAME_None;
    Flash->AttachToComponent(Parent,FAttachmentTransformRules::SnapToTargetNotIncludingScale,Mount);
    Muzzle->AttachToComponent(Parent,FAttachmentTransformRules::SnapToTargetNotIncludingScale,Mount);
    Gun->SetStaticMesh(Models[Slot]);
    Support->SetVisibility(Slot==0 || Slot==3);
    Accessory->SetStaticMesh(Slot==1?Models[5].Get():Slot==4?Models[6].Get():nullptr);
    Accessory->SetRelativeLocation(Slot==4?FVector(-32,0,-6):FVector::ZeroVector);
    const FVector Socket=UseRig?FVector::ZeroVector:Slot==1?FVector(-52,0,-2.5):Slot==3?FVector(-112,0,-8):FVector(-79,0,-8);
    Flash->SetRelativeLocation(Socket);
    Muzzle->SetRelativeLocation(Socket);
    FlashTime=Kick=Cooldown=0;
    Released=false;
    UE_LOG(LogTemp,Display,TEXT("EQUIPPED %d %s"),Frame,Titles[Slot]);
}
void ARidgePawn::SetupPlayerInputComponent(UInputComponent* I)
{
    Super::SetupPlayerInputComponent(I);
    I->BindAxisKey(EKeys::MouseX,this,&ARidgePawn::LookX);
    I->BindAxisKey(EKeys::MouseY,this,&ARidgePawn::LookY);
    I->BindKey(EKeys::LeftMouseButton,IE_Pressed,this,&ARidgePawn::StartFire);
    I->BindKey(EKeys::LeftMouseButton,IE_Released,this,&ARidgePawn::StopFire);
    I->BindKey(EKeys::RightMouseButton,IE_Pressed,this,&ARidgePawn::Raise);
    I->BindKey(EKeys::RightMouseButton,IE_Released,this,&ARidgePawn::Lower);
    I->BindKey(EKeys::One,IE_Pressed,this,&ARidgePawn::One);
    I->BindKey(EKeys::Two,IE_Pressed,this,&ARidgePawn::Two);
    I->BindKey(EKeys::Three,IE_Pressed,this,&ARidgePawn::Three);
    I->BindKey(EKeys::Four,IE_Pressed,this,&ARidgePawn::Four);
    I->BindKey(EKeys::Five,IE_Pressed,this,&ARidgePawn::Five);
    I->BindKey(EKeys::R,IE_Pressed,this,&ARidgePawn::Magazine);
    I->BindKey(EKeys::SpaceBar,IE_Pressed,this,&ACharacter::Jump);
    I->BindKey(EKeys::SpaceBar,IE_Released,this,&ACharacter::StopJumping);
}
void ARidgePawn::LookX(float V){AddControllerYawInput(V*(.15f-.065f*Aim));}
void ARidgePawn::LookY(float V){AddControllerPitchInput(-V*(.15f-.065f*Aim));}
void ARidgePawn::StartFire(){Firing=Slot==0;Fire();}
void ARidgePawn::StopFire(){Firing=false;}
void ARidgePawn::Raise(){Zoom=Slot!=2 && Slot!=4 && SwitchTime<=0;}
void ARidgePawn::Lower(){Zoom=false;}
void ARidgePawn::Magazine()
{
    if(SwitchTime<=0 && Reserve[Slot]>0 && Ammo[Slot]<Capacity[Slot] && Reload<=0 && Action<=0)
    {
        Reload=Slot==0 && RigReady?2.f:1.65f;
        Sound(8);
    }
}

void ARidgePawn::Fire()
{
    if(SwitchTime>0 || Action>0 || Cooldown>0 || Reload>0 || !Controller)return;
    if(Slot==2)
    {
        Action=.64f;BladeHit=false;Sound(2);
        return;
    }
    if(!Ammo[Slot]){Magazine();return;}
    if(Slot==4)
    {
        if(Fuse<=0){Released=false; Action=1.18f; Sound(7);}
        return;
    }
    --Ammo[Slot];
    ShotAge=0;
    Cooldown=Slot==0?.098f:Slot==1?.22f:1.13f;
    Kick=1; FlashTime=Slot==3?.091f:.069f;
    if(Slot==3)Action=1.1f;
    Sound(Slot);
    Trace(false);
    AddControllerPitchInput(Slot==3?-1.3f:-.36f);
}

void ARidgePawn::Trace(bool Melee)
{
    FVector Origin;
    FRotator View;
    Controller->GetPlayerViewPoint(Origin,View);
    if(WatchSentry){Origin=Eye->GetComponentLocation();View=Controller->GetControlRotation();}
    FHitResult Hit;
    if(GetWorld()->LineTraceSingleByChannel(Hit,Origin,Origin+View.Vector()*(Melee?202.f:90000.f),ECC_Visibility,FCollisionQueryParams(NAME_None,true,this)))
    {
        HitTime=.125f;
        if(Melee)Sound(6);
        const bool BodyHit=Sentry.IsValid() && Hit.GetActor()==Sentry.Get();
        for(int i=0;i<(BodyHit?2:9);i++)Particle(11,Hit.ImpactPoint+Hit.ImpactNormal*3,
            FMath::VRand()*180+Hit.ImpactNormal*170,.12f+i*.018f,.54f,950);
        if(!BodyHit)Particle(9,Hit.ImpactPoint+Hit.ImpactNormal*9,FVector(4,0,44),.67f,.48f,0);
        UGameplayStatics::ApplyPointDamage(Hit.GetActor(),Melee?55:Slot==3?95:25,View.Vector(),Hit,Controller,this,nullptr);
        if(BodyHit)return;
        if(Dust)
        {
            auto* Puff=GetWorld()->SpawnActor<AStaticMeshActor>(Hit.ImpactPoint+Hit.ImpactNormal*5,FRotator(0,View.Yaw,0));
            if(Puff)
            {
                Puff->SetMobility(EComponentMobility::Movable);
                Puff->SetActorEnableCollision(false);
                Puff->GetStaticMeshComponent()->SetStaticMesh(Dust);
                Puff->GetStaticMeshComponent()->SetCastShadow(false);
                Puff->SetActorScale3D(FVector(.005));
                Puff->SetLifeSpan(.39f);
                Clouds.Add(Puff);
            }
        }
        if(Spark)
        {
            auto* Mark=GetWorld()->SpawnActor<AStaticMeshActor>(Hit.ImpactPoint+Hit.ImpactNormal*.35,Hit.ImpactNormal.Rotation());
            if(Mark)
            {
                Mark->SetMobility(EComponentMobility::Movable);
                Mark->SetActorEnableCollision(false);
                Mark->GetStaticMeshComponent()->SetStaticMesh(Spark);
                Mark->SetLifeSpan(15);
            }
        }
    }

    UE_LOG(LogTemp,Display,TEXT("IMPACT %d slot=%d hit=%s range=%.1f"),Frame,Slot,*GetNameSafe(Hit.GetActor()),Hit.Distance);
}

AStaticMeshActor* ARidgePawn::Prop(int Id,const FVector& Point)
{
    auto* A=GetWorld()->SpawnActor<AStaticMeshActor>(Point,FRotator::ZeroRotator);
    if(A)
    {
        A->SetMobility(EComponentMobility::Movable);
        A->SetActorEnableCollision(false);
        A->GetStaticMeshComponent()->SetStaticMesh(Models[Id]);
        A->GetStaticMeshComponent()->SetCastShadow(Id==6);
        A->SetLifeSpan(5);
    }
    return A;
}
void ARidgePawn::Particle(int Id,FVector Point,FVector Velocity,float Life,float Size,float Gravity)
{
    auto* A=Prop(Id,Point);
    if(!A)return;
    A->SetActorScale3D(FVector(.001));
    Particles.Add(FRidgeParticle{A,Velocity,Life,0,Size,Gravity,Id});
}

void ARidgePawn::Throw()
{
    --Ammo[4];Released=true;Sound(4);
    FVector EyePos=Eye->GetComponentLocation();
    FVector Direction=Controller->GetControlRotation().Vector();
    FHitResult Block;
    FVector Launch=EyePos+Direction*54;
    if(GetWorld()->SweepSingleByChannel(Block,EyePos,Launch,FQuat::Identity,ECC_Visibility,
            FCollisionShape::MakeSphere(6),FCollisionQueryParams(NAME_None,true,this)))Launch=Block.Location;
    Thrown=Prop(6,Launch);
    TossVelocity=Direction*1090+FVector(0,0,363);
    Fuse=Thrown.IsValid()?1.35f:0;
    UE_LOG(LogTemp,Display,TEXT("THROW %d remaining=%d"),Frame,Ammo[4]);
}

void ARidgePawn::Burst(const FVector& Point)
{
    UE_LOG(LogTemp,Display,TEXT("BURST %d %s"),Frame,*Point.ToString());
    Sound(5);
    UGameplayStatics::ApplyRadialDamage(this,110,Point,485,nullptr,TArray<AActor*>(),this,Controller,false);
    Blast->SetWorldLocation(Point+FVector(0,0,100));
    BlastTime=.48f;
    Particle(7,Point+FVector(0,0,90),FVector::ZeroVector,.24f,3.1f,0);
    Particle(10,Point+FVector(0,0,16),FVector(0,0,22),1.1f,5.4f,0);
    for(int j=0;j<19;j++)
    {
        FVector V=FMath::VRand();
        V.Z=FMath::Abs(V.Z)+.24;
        Particle(8,Point+V*45,V*246,.34f+.019f*j,1.12f+FMath::FRand(),225);
        Particle(9,Point+V*71,V*109+FVector(14,0,38),1.75f+.068f*j,1.3f+FMath::FRand()*1.39f,24);
        FVector Side=V; Side.Z=.066;
        Particle(9,Point+Side*42,Side*265,1.22f,.95f,0);
    }
    for(int j=0;j<74;j++)
    {
        FVector V=FMath::VRand()*FMath::RandRange(290.f,950.f);
        V.Z=FMath::Abs(V.Z);
        Particle(11,Point+FVector(0,0,14),V,.38f+FMath::FRand()*.91f,1.9f,1020);
    }
}

void ARidgePawn::Effects(float Dt)
{
    if(auto* Ball=Thrown.Get())
    {
        float Rem=Dt;
        while(Rem>0)
        {
            const float H=FMath::Min(Rem,.012f);Rem-=H;
            FVector P=Ball->GetActorLocation();
            TossVelocity.Z-=980*H;
            FVector End=P+TossVelocity*H;
            FHitResult Hit;
            if(GetWorld()->SweepSingleByChannel(Hit,P,End,FQuat::Identity,ECC_Visibility,FCollisionShape::MakeSphere(5),
                                              FCollisionQueryParams(NAME_None,true,this)))
            {
                if(TossVelocity.Size()>260)Sound(6);
                End=Hit.Location+Hit.Normal*.45;
                TossVelocity=TossVelocity.MirrorByVector(Hit.Normal)*.39;
            }
            Ball->SetActorLocation(End);
            Ball->AddActorLocalRotation(FRotator(-H*480,H*180,0));
        }
        if((Fuse-=Dt)<=0)
        {
            FVector P=Ball->GetActorLocation();Ball->Destroy();Thrown.Reset();
            Burst(P);
        }
    }
    BlastTime=FMath::Max(0.f,BlastTime-Dt);
    Blast->SetIntensity(86000*FMath::Square(BlastTime/.48f));
    for(int i=Particles.Num()-1;i>=0;--i)
    {
        auto& P=Particles[i];auto* A=P.Model.Get();
        P.Age+=Dt;
        if(!A || P.Age>=P.Life)
        {
            if(A)A->Destroy();
            Particles.RemoveAtSwap(i);
            continue;
        }
        float F=P.Age/P.Life;
        P.Velocity.Z-=P.Gravity*Dt;
        A->AddActorWorldOffset(Dt*P.Velocity);
        FRotator Rot=(Eye->GetComponentLocation()-A->GetActorLocation()).Rotation();
        Rot.Roll=F*32+i*73;
        float Scale=P.Size*FMath::Min(1.f,.11f+F*5)*FMath::Min(1.f,(1-F)*2.2f);
        if(P.Style==11){Rot=P.Velocity.Rotation();Scale=P.Size*(1-F);}
        if(P.Style==10){Rot=FRotator(90,0,0);Scale=P.Size*FMath::Sqrt(F);}
        A->SetActorRotation(Rot);
        A->SetActorScale3D(FVector(Scale));
    }
}
void ARidgePawn::Tick(float Dt)
{
    Super::Tick(Dt);
    auto* PC=Cast<APlayerController>(Controller);
    if(!PC)return;
    AddMovementInput(GetActorForwardVector(),int(PC->IsInputKeyDown(EKeys::W))-int(PC->IsInputKeyDown(EKeys::S)));
    AddMovementInput(GetActorRightVector(),int(PC->IsInputKeyDown(EKeys::D))-int(PC->IsInputKeyDown(EKeys::A)));
    ShotAge+=Dt;
    Wound=FMath::Max(0.f,Wound-Dt);
    if(WatchSentry)Encounter();
    else if(Drill)RifleDrill();
    else if(!Reels.IsEmpty())Demo();
    Clock+=Dt;
    Effects(Dt);
    if(SwitchTime>0)
    {
        SwitchTime=FMath::Max(0.f,SwitchTime-Dt);
        if(SwitchTime<=.21f && Slot!=Pending)Equip();
    }
    if(Action>0)
    {
        float Last=Action;
        Action=FMath::Max(0.f,Action-Dt);
        if(Slot==2 && !BladeHit && Action<.39f){BladeHit=true;Trace(true);}
        if(Slot==4 && !Released && Action<.76f)Throw();
        if(Slot==4 && Action==0 && Ammo[4]>0)Released=false;
        if(Slot==3 && Last>.69f && Action<=.69f)Sound(8);
    }
    for(int32 i=Clouds.Num()-1;i>=0;--i)
    {
        auto* Puff=Clouds[i].Get();
        if(!Puff){Clouds.RemoveAtSwap(i);continue;}
        float Life=FMath::Clamp(Puff->GetLifeSpan()/.39f,0.f,1.f);
        Puff->AddActorWorldOffset(FVector(44,16,63)*Dt);
        float Size=.027f*FMath::Sin(Life*PI);
        Puff->SetActorScale3D(FVector(Size,Size,.47f*Size));
    }
    HitTime-=Dt;
    Cooldown-=Dt;
    Kick=FMath::FInterpTo(Kick,0,Dt,12);
    FlashTime-=Dt;
    if(Reload>0 && Slot==0 && RigReady && Reload>.60f && Reload-Dt<=.60f)Sound(8);
    if(Reload>0 && (Reload-=Dt)<=0)
    {
        int32 Extra=FMath::Min(Reserve[Slot],Capacity[Slot]-Ammo[Slot]);
        Ammo[Slot]+=Extra;Reserve[Slot]-=Extra;
    }
    if(Firing)Fire();
    float FreeAim=(Slot==3 && Action>0)?0.f:1.f;
    if(Slot==0 && RigReady)
    {
        const bool WantsSight=Zoom && Reload<=0 && SwitchTime<=0;
        AimBlend=FMath::Clamp(AimBlend+Dt*(WantsSight?3.9f:-4.8f),0.f,1.f);
        Aim=AimBlend*AimBlend*(3.f-2.f*AimBlend);
    }
    else Aim=FMath::FInterpTo(Aim,Zoom && Reload<=0 && SwitchTime<=0 ? FreeAim : 0.f,Dt,16);
    Eye->SetFieldOfView(87-(Slot==3?65:26)*Aim);
    GetCharacterMovement()->MaxWalkSpeed=Aim>.5f ? 205 : 445;
    float Stride=FMath::Min(1.f,float(GetVelocity().Size2D()/430));
    Step+=Dt*(5+Stride*5);
    float Swap=Slot==0 && RigReady?0.f:FMath::Sin(FMath::Max(Reload,0.f)*PI/1.65f);
    float Free=1-Aim;
    float Drop=FMath::Sin(SwitchTime*PI/.42f);
    float Strength=Slot==3?2.f:Slot==1?1.35f:1.f;
    FVector Offset(7+5*Aim,Free*(13+Stride*FMath::Sin(Step)),Free*(-7+.6*Stride*FMath::Cos(2*Step)+.22*FMath::Sin(2*Clock)));
    Offset+=FVector(-Kick*2*Strength,0,-Swap*6-34*Drop);
    FRotator Pose(-2*Kick*Strength+9*Swap+15*Drop,180-7*Free,32*Swap+25*Drop);
    if(Slot==1)
    {
        Offset.Y-=4*Free;
        Pose.Pitch-=Kick*4;
        Accessory->SetRelativeLocation(FVector(Kick*3,0,0));
    }
    if(Slot==2)
    {
        float T=1-Action/.64f;
        float Cut=FMath::Square(FMath::Sin(PI*T));
        Offset+=FVector(16*Cut,3-24*Cut,-2+9*Cut);
        Pose.Yaw+=20*FMath::Sin(2*PI*T)-20*Cut;
        Pose.Roll+=61*Cut;
        Pose.Pitch+=9*FMath::Sin(2*PI*T);
    }
    if(Slot==3)
    {
        float Cycle=FMath::Sin(Action*PI/1.1f);
        Pose.Roll-=Cycle*23;
        Offset.Z-=Cycle*7;
        Offset.X+=6*Free;
    }
    if(Slot==4)
    {
        float Wind=FMath::Clamp((1.18f-Action)/.30f,0.f,1.f);
        float Forward=FMath::Clamp((.88f-Action)/.17f,0.f,1.f);
        float Follow=FMath::Clamp(Action/.71f,0.f,1.f);
        Offset+=FVector((-18*Wind+43*Forward)*Follow,(-1+9*Wind-22*Forward)*Follow,
                        5+(-3*Wind+10*Forward)*Follow-24*FMath::Sin(Follow*PI));
        Pose.Pitch+=(-20*Wind+23*Forward)*Follow;
        Pose.Roll+=(-30*Wind+58*Forward)*Follow;
        Accessory->SetVisibility(!Released && Ammo[4]>0);
        if(!Ammo[4] && Action<=0 && SwitchTime<=0)Select(0);
    }
    if(BlastTime>0)Offset.Z+=BlastTime*FMath::Sin(Clock*97)*2.3f;
    Gun->SetRelativeLocationAndRotation(Offset,Pose);
    Support->SetRelativeLocation(FVector(17*Swap,4*Swap,-13*Swap));
    const bool Skinned=Slot==0 && RigReady;
    Patrol->SetVisibility(Skinned);
    if(Skinned)AnimatePatrol(Dt);
    Gun->SetVisibility(!Skinned && (Slot!=3 || Aim<.8f));
    Support->SetVisibility(!Skinned && (Slot==0 || (Slot==3 && Aim<.8f)));
    Flash->SetIntensity(FlashTime>0?1700.f*Strength:0);
    Muzzle->SetVisibility(FlashTime>0);
    Muzzle->SetRelativeRotation(FRotator(0,0,Clock*650));
    Muzzle->SetRelativeScale3D(FVector(.23f*Strength*FMath::Clamp(FlashTime*20,0.f,1.f)));
}

void ARidgePawn::AnimatePatrol(float Dt)
{
    // Time ranges are authored in patrol_rig.py at 60Hz. Gameplay owns phase,
    // so an interrupted reload cannot keep running behind a newly equipped prop.
    float Key=FMath::Fmod(Clock*60.f,120.f);
    if(Reload>0)Key=140.f+(2.f-Reload)*60.f;
    else if(ShotAge<.20f)Key=124.f+FMath::Min(12.f,60.f*(ShotAge+.5f*Dt));
    else if(AimBlend>0)Key=264.f+24.f*AimBlend;
    Patrol->SetPosition(Key/60.f,false);
    if(Drill && Frame>=0 && Frame%6==0)
        UE_LOG(LogTemp,Display,TEXT("POSE %d key=%.1f ammo=%d reserve=%d hand=%s mag=%s"),Frame,Key,Ammo[0],Reserve[0],
            *Patrol->GetSocketTransform(TEXT("hand_l"),RTS_Component).GetLocation().ToString(),
            *Patrol->GetSocketTransform(TEXT("magazine"),RTS_Component).GetLocation().ToString());
}

void ARidgePawn::RifleDrill()
{
    ++Frame;
    if(Frame<0)return;
    if(Frame==0)Controller->SetControlRotation(FRotator(-3,0,0));
    if(Frame==22 || Frame==66 || Frame==188)StartFire();
    if(Frame==30 || Frame==72 || Frame==191)StopFire();
    if(Frame==41 || Frame==166)Raise();
    if(Frame==77 || Frame==196)Lower();
    if(Frame==88)Magazine();
    if(Frame>=216)
    {
        UE_LOG(LogTemp,Display,TEXT("PATROL END %d ammo=%d reserve=%d"),Written,Ammo[0],Reserve[0]);
        GetWorld()->GetFirstPlayerController()->ConsoleCommand(TEXT("quit"));
        return;
    }
    FScreenshotRequest::RequestScreenshot(false);
}

void ARidgePawn::EndPlay(const EEndPlayReason::Type Reason)
{
    if(Hook.IsValid())UGameViewportClient::OnScreenshotCaptured().Remove(Hook);
    Super::EndPlay(Reason);
}

void ARidgePawn::Capture(int32 W,int32 H,const TArray<FColor>& Pixels)
{
    FString File=Reels/FString::Printf(TEXT("%05d.bgra"),Written);
    if(!FFileHelper::SaveArrayToFile(TArrayView<const uint8>(reinterpret_cast<const uint8*>(Pixels.GetData()),Pixels.Num()*4),*File))
    {
        UE_LOG(LogTemp,Error,TEXT("Capture write failed"));
        return;
    }
    if(Written%48==0)UE_LOG(LogTemp,Display,TEXT("REC %d %d %d x %d"),Frame,Written,W,H);
    ++Written;
}

void ARidgePawn::Demo()
{
    ++Frame;
    if(Frame<0)return;
    if(Frame>=696)
    {
        UE_LOG(LogTemp,Display,TEXT("REEL END %d"),Written);
        GetWorld()->GetFirstPlayerController()->ConsoleCommand(TEXT("quit"));
        return;
    }
    if(Frame==0)Controller->SetControlRotation(FRotator(-4,0,0));
    if(Frame==27 || Frame==75 || Frame==153 || Frame==163 || Frame==198 || Frame==276 ||
       Frame==317 || Frame==402 || Frame==429 || Frame==522) StartFire();
    if(Frame==38 || Frame==86 || Frame==154 || Frame==164 || Frame==199 ||
       Frame==277 || Frame==318 || Frame==403 || Frame==430 || Frame==523)StopFire();
    if(Frame==51 || Frame==176 || Frame==299)Raise();
    if(Frame==95 || Frame==211 || Frame==345)Lower();
    if(Frame==120)Two();
    if(Frame==240)Four();
    if(Frame==360)Three();
    if(Frame==480)Five();
    if(Frame>=360 && Frame<385)AddMovementInput(GetActorForwardVector());
    if(Frame>=360 && Frame<=390)Controller->SetControlRotation(FRotator(FMath::Lerp(-3.f,-21.f,(Frame-360)/30.f),0,0));
    if(Frame>=463 && Frame<=491)Controller->SetControlRotation(FRotator(FMath::Lerp(-21.f,-3.f,(Frame-463)/28.f),FMath::Lerp(0.f,12.f,(Frame-463)/28.f),0));
    if(Hook.IsValid())FScreenshotRequest::RequestScreenshot(false);
    else
    {
        if(Frame==553)One();
        if(Frame==615)Five();
        if(Frame==644)Three();
        if(Frame==679)One();
        if(Frame==691)UE_LOG(LogTemp,Display,TEXT("TEST AMMO %d %d %d %d slot %d"),Ammo[0],Ammo[1],Ammo[3],Ammo[4],Slot);
    }
}

void ARidgeHUD::DrawHUD()
{
    Super::DrawHUD();
    auto* P=Cast<ARidgePawn>(GetOwningPawn());
    if(!P || !Canvas || P->IsHidden())return;
    float X=Canvas->SizeX*.5f,Y=Canvas->SizeY*.5f,S=Canvas->SizeY/1080.f;
    FLinearColor White(.92,.95,.89), Amber(1,.63,.2), Panel(.009,.016,.02,.67);
    auto Box=[&](float x,float y,float w,float h){DrawRect(Panel,x,y,w*S,h*S);};
    auto Label=[&](FString Text,float x,float y,float Scale,FLinearColor C){DrawText(Text,C,x,y,nullptr,Scale*S);};
    if(P->Health<100)
    {
        Box(36*S,2*Y-126*S,161,31);
        Label(FString::Printf(TEXT("+   %03d"),P->Health),47*S,2*Y-121*S,1.35f,White);
        DrawRect(Amber,112*S,2*Y-113*S,P->Health*.74*S,4*S);
    }
    if(P->Wound>0)DrawRect(FLinearColor(.58,.02,.006,P->Wound*.4),0,0,2*X,2*Y);
    if(P->Slot==3 && P->Aim>=.8f)
    {
        float R=Y*.925f;
        for(int i=0;i<int(Canvas->SizeY);i+=2)
        {
            float Dx=FMath::Sqrt(FMath::Max(0.f,R*R-(i-Y)*(i-Y)));
            DrawRect(FLinearColor::Black,0,i,X-Dx,2);
            DrawRect(FLinearColor::Black,X+Dx,i,X-Dx,2);
        }
        for(int K : {-1,1})
        {
            DrawLine(X,Y+K*6*S,X,Y+K*R,FLinearColor::Black,1.5*S);
            DrawLine(X+K*6*S,Y,X+K*R,Y,FLinearColor::Black,1.5*S);
            for(int j=1;j<10;j++)
            {
                float B=K*j*R*.08f,L=(j%2?5:10)*S;
                DrawLine(X+B,Y-L,X+B,Y+L,FLinearColor::Black,S);
                DrawLine(X-L,Y+B,X+L,Y+B,FLinearColor::Black,S);
            }
        }
        Label(TEXT("4x"),X+R+15*S,Y,1.4f,White);
    }
    if(P->Aim>.75f)
    {
        DrawRect(FLinearColor(1,.055,.01),X-2*S,Y-2*S,4*S,4*S);
    }
    else if(P->Reload<=0)
    {
        for(int i : {-1,1})
        {
            float r=i*(7+6*P->Kick)*S;
            DrawLine(X+r,Y,X+r+i*6*S,Y,White,S*1.6);
            DrawLine(X,Y+r,X,Y+r+i*6*S,White,S*1.6);
        }
    }
    if(P->HitTime>0)
        for(int i : {-1,1})for(int j : {-1,1})DrawLine(X+i*9*S,Y+j*9*S,X+i*15*S,Y+j*15*S,Amber,2*S);
    int Bearing=FMath::RoundToInt(FRotator::ClampAxis(PlayerOwner->GetControlRotation().Yaw))%360;
    Box(X-155*S,19*S,310,33);
    for(int i=-6;i<=6;i++)DrawRect(White,X+i*23*S,21*S,S,(i%3?4:9)*S);
    Label(FString::Printf(TEXT("%03d"),Bearing),X-14*S,30*S,1.2f,Amber);
    Box(36*S,2*Y-85*S,193,46);
    Label(TEXT("01   /   PINE RIDGE"),49*S,2*Y-74*S,1.35f,White);
    Box(2*X-286*S,2*Y-98*S,250,60);
    DrawRect(Amber,2*X-286*S,2*Y-98*S,3*S,60*S);
    Label(P->Reload>0?TEXT("RELOAD"):Titles[P->Slot],2*X-270*S,2*Y-77*S,1.2f,White);
    if(P->Slot==2){Label(TEXT("MELEE"),2*X-133*S,2*Y-77*S,1.2f,Amber);return;}
    Label(FString::Printf(TEXT("%02d"),P->Ammo[P->Slot]),2*X-153*S,2*Y-89*S,2.3f,P->Ammo[P->Slot]<=2?Amber:White);
    if(P->Slot!=4)Label(FString::Printf(TEXT("/ %03d"),P->Reserve[P->Slot]),2*X-99*S,2*Y-74*S,1.1f,White);
}
