#include "Ridge.h"
#include "Components/PoseableMeshComponent.h"
#include "Components/PointLightComponent.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Components/SpotLightComponent.h"
#include "RidgeImpact.h"
#include "PhysicalMaterials/PhysicalMaterial.h"
#include "RidgeLobby.h"
#include "RidgeHeritage.h"
#include "UniView.h"
#include "UnrealClient.h"
#include "Engine/Texture2D.h"
#include "ImageUtils.h"
#include "ImageCore.h"
#include "Engine/GameInstance.h"
#include "Sentry.h"
#include "RidgeIsland.h"
#include "RidgeDoor.h"
#include "Misc/PackageName.h"
#include "Misc/ScopeExit.h"
#include "Materials/MaterialInterface.h"
#include "Materials/Material.h"
#include "RidgeActions.h"
#include "Components/SkeletalMeshComponent.h"
#include "Animation/AnimSequence.h"
#include "Engine/SkeletalMesh.h"
#include "Camera/CameraComponent.h"
#include "Camera/CameraActor.h"
#include "Components/StaticMeshComponent.h"
#include "Components/CapsuleComponent.h"
#include "Components/BoxComponent.h"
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
#include "Rendering/SkeletalMeshRenderData.h"
#include "Misc/Paths.h"
#include "HAL/FileManager.h"
#include "Engine/Texture2D.h"
#include "Kismet/KismetMathLibrary.h"

namespace
{
constexpr int32 ColtSlot=5;
constexpr float ColtReload=65.f/30.f;

const TCHAR* Titles[]={TEXT("R-7  AUTO"),TEXT("K-9  SEMI"),TEXT("KNIFE"),TEXT("S-4  BOLT"),TEXT("GRENADE"),TEXT("M1911")};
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
    GetCharacterMovement()->MaxWalkSpeed=RunSpeed;
    GetCharacterMovement()->MaxAcceleration=5.f*RunSpeed;
    GetCharacterMovement()->GetNavAgentPropertiesRef().bCanCrouch=true;
    GetCharacterMovement()->SetCrouchedHalfHeight(55.f);
    GetCharacterMovement()->JumpZVelocity=440;
    bUseControllerRotationYaw=true;
    Eye=CreateDefaultSubobject<UCameraComponent>(TEXT("Eye"));
    Eye->SetupAttachment(GetCapsuleComponent());
    Eye->SetRelativeLocation(FVector(0,0,73));
    Eye->bUsePawnControlRotation=true;
    Eye->SetFieldOfView(HipFov);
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
    UniMesh=CreateDefaultSubobject<UProceduralMeshComponent>(TEXT("UniArms"));
    UniMesh->SetupAttachment(Eye);
    UniMesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    UniMesh->SetCastShadow(false);
    UniMesh->SetBoundsScale(6.f);
    ViewArms=CreateDefaultSubobject<USkeletalMeshComponent>(TEXT("CSCSArms"));
    ViewArms->SetupAttachment(Eye);
    ViewArms->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    ViewArms->SetCastShadow(false);
    // The camera is close to the animation bounds during recoil and melee swings.
    ViewArms->SetBoundsScale(6.f);
    ViewArms->SetOnlyOwnerSee(true);
    ViewArms->SetVisibility(false);
    BareHands=CreateDefaultSubobject<USkeletalMeshComponent>(TEXT("BareHands"));
    BareHands->SetupAttachment(ViewArms);
    BareHands->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    BareHands->SetOnlyOwnerSee(true);
    BareHands->SetCastShadow(false);
    BareHands->SetBoundsScale(6.f);
    BareHands->SetVisibility(false);
    ViewArms->SetAnimationMode(EAnimationMode::AnimationSingleNode);
    ViewArms->VisibilityBasedAnimTickOption=EVisibilityBasedAnimTickOption::AlwaysTickPoseAndRefreshBones;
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
        auto* FieldMesh=LoadObject<UStaticMesh>(nullptr,*FString::Printf(TEXT("/Game/Field/%s.%s"),Name,Name));
        if(!FieldMesh)UE_LOG(LogTemp,Error,TEXT("Missing mesh %s"),Name);
        Models.Add(FieldMesh);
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
    const TCHAR* Args=FCommandLine::Get();
    if(FParse::Param(Args,TEXT("EmberHands"))) HandStyle=Ember;
    else if(FParse::Param(Args,TEXT("GreyHands"))) HandStyle=Grey;
    else if(FParse::Param(Args,TEXT("BareHands")) || FParse::Param(Args,TEXT("FemaleHands")))
        HandStyle=FParse::Param(Args,TEXT("OriginalGloves")) ? Grey : Bare;
    bool Direct=Drill;
    for(auto Flag:{TEXT("NoLobby"),TEXT("RidgeReel"),TEXT("RidgeTest"),TEXT("PatrolDemo"),TEXT("SentryDemo"),
          TEXT("CoastTour"),TEXT("Archipelago"),TEXT("Island"),TEXT("LegacyArms")})
        Direct|=FParse::Param(Args,Flag);
    const bool Outpost=GetWorld()->URL.HasOption(TEXT("Outpost"));
    if(!Direct && !Outpost && !GetWorld()->URL.HasOption(TEXT("TideEntry")))
    {
        Lobby=GetWorld()->SpawnActor<ARidgeLobby>();
        if(Lobby && Lobby->Open(this))return;
        UE_LOG(LogTemp,Error,TEXT("Lobby unavailable. Check staged RidgeData/Lobby files"));
        if(Lobby)Lobby->Destroy();
        Lobby=nullptr;
        return;
    }
    Deploy();
}

FString ARidgePawn::Title() const
{
    if(const auto* Variant=FRidgeHeritage::Find(Names[Slot]))return Variant->Weapon.Label;
    return OperatorId.IsEmpty()?FString(Titles[Slot]):Names[Slot].ToString().ToUpper();
}

void ARidgePawn::Deploy()
{
    Portrait=nullptr;
    auto* Loadout=GetGameInstance()->GetSubsystem<URidgeLoadout>();
    if(!Loadout->Id.IsEmpty())
    {
        OperatorId=Loadout->Id;
        TArray<uint8> Bytes;
        FString Bust=FPaths::ProjectContentDir()/TEXT("RidgeData/Lobby")/(TEXT("Bust_")+OperatorId+TEXT(".png"));
        if(FFileHelper::LoadFileToArray(Bytes,*Bust))Portrait=FImageUtils::ImportBufferAsTexture2D(Bytes);
        UE_LOG(LogTemp,Display,TEXT("BUST %s %d"),*OperatorId,Portrait?Portrait->GetSizeX():0);
        HandStyle=Loadout->Hands==TEXT("bare")?Bare:Loadout->Hands==TEXT("ember")?Ember:Loadout->Hands==TEXT("female")?Grey:Male;
        Gear=Loadout->Gear;
        Pending=FMath::Clamp(Loadout->Active,0,4);
        for(int I=0;I<UE_ARRAY_COUNT(Loadout->Slots);++I)
        {
            const auto& Entry=RidgeArmory()[Loadout->Slots[I]];
            Names[I]=Entry.Key;
            Ammo[I]=Capacity[I]=Entry.Rounds;
            Reserve[I]=I==4?0:Entry.Rounds*4;
            Interval[I]=Entry.Interval;
        }
        UE_LOG(LogTemp,Display,TEXT("DEPLOY operator=%s hands=%s gear=%d slot=%d"),*OperatorId,*Loadout->Hands,Gear,Pending);
    }
    if(SurvivalLaunch)
    {
        Gun->SetVisibility(false,true);ViewArms->SetVisibility(false,true);UniMesh->SetVisibility(false,true);
        Lan.Enter(*this);
        return;
    }
    FString TestId;
    if(FParse::Value(FCommandLine::Get(),TEXT("UniWeapon="),TestId))
        if(const auto* Spec=FRidgeHeritage::Find(FName(*(TEXT("uni_")+TestId))))
        {
            const auto& W=Spec->Weapon;
            Pending=W.Slot;Names[Pending]=W.Key;Ammo[Pending]=Capacity[Pending]=W.Rounds;
            Reserve[Pending]=W.Rounds*4;Interval[Pending]=W.Interval;
        }
    Equip();
    if(GetWorld()->URL.HasOption(TEXT("TideEntry")))ChangeMap(true);
    else if(!GetWorld()->URL.HasOption(TEXT("Outpost")) && !OperatorId.IsEmpty() && Loadout->Map)
        ChangeMap(Loadout->Map==2);
    else if((FParse::Param(FCommandLine::Get(),TEXT("Archipelago")) || FParse::Param(FCommandLine::Get(),TEXT("Island")) || FParse::Param(FCommandLine::Get(),TEXT("CoastTour"))) &&
       !UGameplayStatics::HasOption(GetWorld()->URL.ToString(),TEXT("Outpost")))ChangeMap(FParse::Param(FCommandLine::Get(),TEXT("Archipelago")));
    else if(Drill){ Frame=-144; Reels=FPaths::ProjectSavedDir()/TEXT("Patrol");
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
    else
    {
        // Keep fixed-coordinate animation and sentry capture fixtures isolated.
        if(!FParse::Param(FCommandLine::Get(),TEXT("SentryDemo")))
        {
            auto* Pass=GetWorld()->SpawnActor<ARidgeIsland>();
            if(Pass)
            {
                Pass->StartOnPass=true;
                if(Pass->Enter(this,false))Island=Pass;
                else {Pass->Destroy();UE_LOG(LogTemp,Error,TEXT("Pine world unavailable"));}
            }
        }
        if(FParse::Param(FCommandLine::Get(),TEXT("NoSentry")))return;
        const FVector Base=Island.IsValid()?ARidgeIsland::PassOrigin():FVector::ZeroVector;
        WatchSentry=FParse::Param(FCommandLine::Get(),TEXT("SentryDemo"));
        FHitResult Ground;
        if(GetWorld()->LineTraceSingleByChannel(Ground,Base+FVector(455,-354,360),Base+FVector(455,-354,-180),ECC_Visibility,FCollisionQueryParams(NAME_None,true,this)))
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

void ARidgePawn::ChangeMap(bool Tide)
{
    if(Island.IsValid())
    {
        if(!Tide && !Island->IsArchipelago())Island->JumpPass(false);
        else if(Tide!=Island->IsArchipelago())
            UGameplayStatics::OpenLevel(this,TEXT("/Game/Ridge"),true,Tide?TEXT("TideEntry"):TEXT("Outpost"));
        return;
    }
    auto* City=GetWorld()->SpawnActor<ARidgeIsland>();
    if(City && City->Enter(this,Tide))
    {
        Island=City;
        if(Tide && !Lan.LoadDistrictSurfaces(*this))
        {
            UE_LOG(LogTemp,Error,TEXT("Cannot load district geometry or finishes"));
            Island.Reset();
            City->Destroy();
            return;
        }
        if(Sentry.IsValid())Sentry->Destroy();
    }
    else
    {
        if(City)City->Destroy();
        UE_LOG(LogTemp,Error,TEXT("Cannot load Cape map data or materials"));
    }
}

void ARidgePawn::ReceiveRound(int Damage)
{
    if(Lobby)return;
    if(Lan.Playing){Lan.Hurt(*this,Damage);return;}
    if(Gear&1)Damage=FMath::RoundToInt(Damage*.7f);
    if(Gear&2)Damage=FMath::RoundToInt(Damage*.85f);
    Health=FMath::Max(0,Health-Damage);Flinch(Damage);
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
void ARidgePawn::PistolCue(FName Key)
{
    if(auto* Sfx=PistolAudio.FindRef(Key).Get())
    {
        UGameplayStatics::PlaySound2D(this,Sfx,.78f);
        UE_LOG(LogTemp,Display,TEXT("1911_AUDIO %d %s"),Frame,*Key.ToString());
    }
}
void ARidgePawn::Sound(int Id)
{
    if(Cues[Id])UGameplayStatics::PlaySound2D(this,Cues[Id],.78f);
    UE_LOG(LogTemp,Display,TEXT("CUE %d %s"),Frame,Sounds[Id]);
}
void ARidgePawn::Select(int Index)
{
    if(Lan.Playing || Index<0 || Index>=5 || Lobby || Index==Slot || SwitchTime>0 || Action>0)return;
    Firing=false;Zoom=false;Reload=0;
    SwitchTime=.42f;Pending=Index;
    if(!HasView()) Sound(7);
}
void ARidgePawn::Equip()
{
    Slot=Pending;
    if(Slot==ColtSlot)Names[Slot]=TEXT("m1911");
    const auto* Spec=RidgeArmory().FindByPredicate([this](const auto& W){return W.Key==Names[Slot];});
    Ballistics=FRidgeBallistics::For(Names[Slot],Spec?Spec->Group:Slot==ColtSlot?0:3);
    if(Ballistics.Catalogued)Interval[Slot]=Ballistics.Interval;
    Pressure=0;
    ScopeStep=0;
    InsertCount=Inserted=0;
    EquipView();
    ShotAge=1.f;
    AimBlend=0;
    const bool UseRig=Slot==0 && RigReady;
    USceneComponent* Parent=UseRig?static_cast<USceneComponent*>(Patrol.Get()):Gun.Get();
    const FName Mount=UseRig?FName(TEXT("muzzle")):NAME_None;
    Flash->AttachToComponent(Parent,FAttachmentTransformRules::SnapToTargetNotIncludingScale,Mount);
    Muzzle->AttachToComponent(Parent,FAttachmentTransformRules::SnapToTargetNotIncludingScale,Mount);
    Gun->SetStaticMesh(Models[Slot==ColtSlot?1:Slot]);
    Support->SetVisibility(Slot==0 || Slot==3);
    Accessory->SetStaticMesh(Slot==1?Models[5].Get():Slot==4?Models[6].Get():nullptr);
    Accessory->SetRelativeLocation(Slot==4?FVector(-32,0,-6):FVector::ZeroVector);
    const FVector Socket=UseRig?FVector::ZeroVector:(Slot==1 || Slot==ColtSlot)?FVector(-52,0,-2.5):Slot==3?FVector(-112,0,-8):FVector(-79,0,-8);
    Flash->SetRelativeLocation(Socket);
    Muzzle->SetRelativeLocation(Socket);
    FlashTime=Kick=Cooldown=0;
    Released=false;
    UE_LOG(LogTemp,Display,TEXT("EQUIPPED %d %s"),Frame,*Title());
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
    I->BindKey(EKeys::SpaceBar,IE_Pressed,this,&ARidgePawn::FieldJump);
    I->BindKey(EKeys::SpaceBar,IE_Released,this,&ACharacter::StopJumping);
}
float ARidgePawn::LookScale() const
{
    // DefaultInput.ini passes mouse deltas through at unity. Match CSCS
    // main.gd and blend in match_game.gd's optic ratio as the sight rises.
    constexpr float DegreesPerCount=.022f*3.3f;
    const float Optic=(1.f+.2f*Aim)*Eye->FieldOfView/HipFov;
    return DegreesPerCount*Optic*(Lan.Playing?Lan.Sensitivity:1.f);
}
void ARidgePawn::LookX(float V)
{
    if(Lan.Inspect){OrbitYaw+=V*.24f;return;}
    if(Lobby||Lan.Panel)return;
    const float Delta=V*LookScale();
    AddControllerYawInput(Delta);
}
void ARidgePawn::LookY(float V)
{
    if(Lan.Inspect){OrbitPitch=FMath::Clamp(OrbitPitch-V*.2f,-22.f,64.f);return;}
    if(Lobby||Lan.Panel)return;
    const float Delta=V*LookScale();
    AddControllerPitchInput(Delta);
}
void ARidgePawn::StartFire()
{
    if(Lan.Playing && (!Lan.CanFire() || !Health))return;
    if(Lobby){Lobby->Press();return;}
    if(SwitchTime>0)return;
    const auto* Variant=FRidgeHeritage::Find(Names[Slot]);
    if(Reload>0 && Ammo[Slot]>0 && (Ballistics.Tube||UsesManualFeed()||IsMosin()))
    {
        Reload=0;
        Inserted=InsertCount=0;
    }
    Firing=Variant ? Variant->Automatic : Slot==0 && Names[0]!=TEXT("m3");
    if(Ballistics.Catalogued)Firing=Ballistics.Automatic;
    else if(Ballistics.SinglePress)Firing=false;
    Fire();
}
void ARidgePawn::StopFire(){Firing=false;}
void ARidgePawn::Raise()
{
    if(Lobby||SwitchTime>0||Reload>0||(Lan.Playing&&(!Lan.CanFire()||!Health)))return;
    if(Slot==3)
    {
        ScopeStep=Zoom?(ScopeStep+1)%3:1;
        Zoom=ScopeStep!=0;
    }
    else Zoom=Slot!=2&&Slot!=4;
}
void ARidgePawn::Lower(){if(Slot!=3)Zoom=false;}

void ARidgePawn::Magazine()
{
    if(Lan.Playing && (!Lan.CanFire() || !Health))return;
    if(Lobby)return;
    if(SwitchTime<=0 && Reserve[Slot]>0 && Ammo[Slot]<Capacity[Slot] && Reload<=0 && Action<=0)
    {
        const auto* Variant=FRidgeHeritage::Find(Names[Slot]);
        Zoom=false;ScopeStep=0;
        Reload=Variant?Variant->ReloadFrames/30.f:Slot==ColtSlot?ColtReload:Slot==0 && RigReady?2.f:1.65f;
        if(Ballistics.ReloadSeconds>0 && (!Variant || Ballistics.Tube))Reload=Ballistics.ReloadSeconds;
        if(IsMosin() && Uni)
        {
            InsertCount=FMath::Min(Reserve[Slot],Capacity[Slot]-Ammo[Slot]);
            Inserted=0;
            Uni->LoadRounds(InsertCount);
            ReloadDuration=Reload=(77+16*InsertCount)/30.f;
        }
        if(UsesManualFeed())
        {
            InsertCount=FMath::Min(Reserve[Slot],Capacity[Slot]-Ammo[Slot]);
            Inserted=0;
            ReloadDuration=Reload=(77+16*InsertCount)/30.f;
            const FName Seq=InsertCount==1?FName(TEXT("reload")):FName(*FString::Printf(TEXT("Feed%d"),InsertCount));
            PlayView(Seq,Reload);
            return;
        }
        if(!PlayView(TEXT("reload"),Reload) || (Variant && Variant->Magazine.IsEmpty())) Sound(8);
    }
}

void ARidgePawn::Fire()
{
    if(SwitchTime>0 || Action>0 || Cooldown>0 || Reload>0 || !Controller)return;
    if(Lan.Playing && (!Health || !Lan.CanFire())){Firing=false;return;}
    if(Slot==2)
    {
        Action=.64f;BladeHit=false;if(!PlayView(TEXT("shoot"),Action) || Uni) Sound(2);
        return;
    }
    if(!Ammo[Slot])
    {
        if(Reserve[Slot]>0)Magazine();
        else
        {
            Firing=false;
            Cooldown=.18f;
            if(Cues[8])UGameplayStatics::PlaySound2D(this,Cues[8],.32f,1.75f);
        }
        return;
    }
    if(Slot==4)
    {
        if(Fuse<=0)
        {
            Released=false;Action=1.18f;
            // The keypad, remote and mine animations include preparation.
            // Play their full gesture once over the same gameplay interval.
            if(SingleThrowClip()){PlayView(TEXT("shoot"),Action);Sound(7);}
            else if(!PlayView(TEXT("pullpin"),.32f)||Uni)Sound(7);
        }
        return;
    }
    if(Lan.Playing&&Lan.Training.Active()&&!Lan.PracticeAim(*this))
    {
        Firing=false;
        Lan.Say(TEXT("试用仅限二号靶道，朝向靶纸后再试"));
        return;
    }
    --Ammo[Slot];
    ShotAge=0;
    Cooldown+=FMath::Max(.025f,Interval[Slot]);
    Kick=1; FlashTime=Slot==3?.091f:.069f;
    // A scoped self-loader uses the weapon interval instead of the bolt animation lock.
    if(Slot==3 && Names[Slot]!=TEXT("vssv") && !Ballistics.Automatic && Interval[Slot]>=.8f)
        Action=FMath::Min(1.1f,Interval[Slot]);
    if(Slot!=3 && Ballistics.Precision && !Firing && Interval[Slot]>=.8f)Action=Interval[Slot];
    if(Names[Slot]==TEXT("uni_m3"))Action=.875f;
    if(Slot==ColtSlot)
    {
        PlayView(TEXT("shoot"));
        PistolCue(TEXT("Report"));
    }
    else if(const auto* Variant=FRidgeHeritage::Find(Names[Slot]))
    {
        PlayView(TEXT("shoot"));
        if(HeritageAudio.FindRef(Variant->Report).Get())HeritageCue(Variant->Report);else Sound(Slot);
    }
    else
    {
        const bool Animated=PlayView(TEXT("shoot"));
        if(Slot==3||!Animated)Sound(Slot);
    }
    Trace(false);
    PendingKick+=(.65f+.09f*Pressure)*Ballistics.Kick;
    Pressure=FMath::Min(5.f,Pressure+1.f);
    if(!Names[Slot].ToString().Contains(TEXT("crossbow")) && Names[Slot]!=TEXT("watergun") && Names[Slot]!=TEXT("waterpistol"))
    {
        Eject();
        if(Lan.Playing&&!Lan.Training.Active())Lan.GunReflection(*this,Names[Slot]==TEXT("vssv")?.25f:Slot==1?.62f:1.f);
    }
}

namespace
{
FString ImpactFinish(const FHitResult& Hit)
{
    auto* Part=Hit.GetComponent();
    if(!Part)return FString();
    int32 Section=INDEX_NONE;
    UMaterialInterface* Mat=Hit.FaceIndex>=0?
        Part->GetMaterialFromCollisionFaceIndex(Hit.FaceIndex,Section):nullptr;
    if(!Mat && Part->GetNumMaterials()==1)Mat=Part->GetMaterial(0);
    // Runtime island surfaces are MIDs. Their names alone omit glass, timber and metal.
    return GetNameSafe(Hit.PhysMaterial.Get())+GetNameSafe(Mat)+(Mat?GetNameSafe(Mat->GetMaterial()):FString());
}
}
void ARidgePawn::Trace(bool Melee)
{
    ConfirmedThisShot=false;
    FVector Origin;
    FRotator View;
    Controller->GetPlayerViewPoint(Origin,View);
    if(WatchSentry){Origin=Eye->GetComponentLocation();View=Controller->GetControlRotation();}
    const int Count=Melee?1:Ballistics.Pellets;
    const float Spread=Melee?0.f:Cone();
    FCollisionQueryParams Query(NAME_None,true,this);
    Query.bReturnPhysicalMaterial=true;
    Query.bReturnFaceIndex=true;
    bool SaveDamage=false;
    for(int Pellet=0;Pellet<Count;++Pellet)
    {
        const FVector Direction=FMath::VRandCone(View.Vector(),FMath::Atan(Spread));
        if(Lan.Playing&&Lan.Training.Active())
        {
            if(!Melee&&!Pellet)Lan.MarkTarget(*this,Origin,Direction);
            return;
        }
        FVector Start=Origin;
        float Power=1;
        for(int Layer=0;Layer<2;++Layer)
        {
            FHitResult Hit;
            const bool Solid=GetWorld()->LineTraceSingleByChannel(Hit,Start,Origin+Direction*(Melee?202.:90000.),ECC_Visibility,Query);
            const float Travel=FVector::Distance(Origin,Start);
            if(Lan.Playing && Lan.CitizenHit(*this,Start,Direction,Solid?Hit.Distance:(Melee?202.:90000.),Travel,Power,Melee))
            {
                SaveDamage=true;
                break;
            }
            if(!Solid)break;
            const float Distance=Travel+Hit.Distance;
            if(Lan.Playing && Lan.Shot(*this,Hit,Direction,Distance,Power,Melee))
            {
                SaveDamage=true;
                break;
            }
            auto* Guard=Cast<ARidgeSentry>(Hit.GetActor());
            auto* Part=Hit.GetComponent();
            float Zone=1;
            if(Guard && Part && !Melee)
            {
                if(Part->ComponentHasTag(TEXT("head")))Zone=4;
                else if(Part->ComponentHasTag(TEXT("thighL"))||Part->ComponentHasTag(TEXT("thighR")))Zone=.75f;
                else if(Part->GetAttachSocketName()==TEXT("hips"))Zone=1.25f;
            }
            const int Loss=Melee?55:Ballistics.Loss(Distance,Zone,Power);
            float Applied=UGameplayStatics::ApplyPointDamage(Hit.GetActor(),Loss,Direction,Hit,Controller,this,nullptr);
            if(Guard)
            {
                if(Applied>0)Confirm(Hit.ImpactPoint,Direction,Zone==4,!Guard->Health,false);
                break;
            }
            Strike(Hit,Melee,Count>1,Pellet);
            if(!Melee&&Island.IsValid()&&Island->BreakWindow(Hit))
            {
                Lan.CueAt(*this,FString::Printf(TEXT("Break%d"),FMath::RandRange(0,3)),Hit.ImpactPoint,.85f);
                for(int Shard=0;Shard<14;++Shard)Particle(11,Hit.ImpactPoint,Direction*130+FMath::VRand()*180,.33f,.36f,0);
                if(Layer||Count>1)break;
                Start=Hit.ImpactPoint+Direction*14.;Power=.78f;continue;
            }
            if(!Part||Melee||Layer||Count>1)break;
            // Only pass through a verified thin sheet, never an unknown wall.
            const FString Material=ImpactFinish(Hit);
            const bool Glass=Material.Contains(TEXT("Glass"))||Material.Contains(TEXT("Pane"))||Part->ComponentHasTag(TEXT("Glass"));
            const bool Wood=Material.Contains(TEXT("Wood"))||Material.Contains(TEXT("Timber"))||Material.Contains(TEXT("Oak"))||Part->ComponentHasTag(TEXT("Wood"));
            if(!Glass&&!Wood)break;
            if(Glass && Material.Contains(TEXT("Harbor")) && Hit.FaceIndex>=0)
            {
                // Thin, single-surface glazing in the island batches. Keep tracing the other faces.
                Start=Hit.ImpactPoint+Direction*.25;
                Power=.78f;
                continue;
            }
            const double Limit=Glass?5.:Slot==1?6.:15.;
            FHitResult Exit;
            const FVector Probe=Hit.ImpactPoint+Direction*Limit;
            if(!GetWorld()->LineTraceSingleByChannel(Exit,Probe,Hit.ImpactPoint-Direction,ECC_Visibility,Query)
                ||Exit.GetComponent()!=Part||Exit.bStartPenetrating||FVector::DotProduct(Exit.ImpactNormal,Direction)<.05)break;
            Start=Exit.ImpactPoint+Direction*.2;
            Power=Glass?.78f:.48f;
        }
    }
    if(SaveDamage)Lan.Store(*this);
}

void ARidgePawn::Strike(const FHitResult& Hit,bool Melee,bool Shotgun,int Pellet)
{
    const FRotator View=(Hit.TraceEnd-Hit.TraceStart).Rotation();
    const FString Surface=ImpactFinish(Hit);
    const bool Metal=Surface.Contains(TEXT("Metal"))||Surface.Contains(TEXT("Steel"));
    const bool Timber=Surface.Contains(TEXT("Wood"))||Surface.Contains(TEXT("Timber"))||Surface.Contains(TEXT("Oak"));
    const bool Pane=Surface.Contains(TEXT("Glass"))||Surface.Contains(TEXT("Pane"));
    if(!Pellet && !Melee && Cues[6])
        UGameplayStatics::PlaySoundAtLocation(this,Cues[6],Hit.ImpactPoint,.34f,Metal?1.85f:Pane?1.49f:Timber?.76f:1.12f);
    if(Melee)Sound(6);
    for(int i=0;i<(Shotgun?2:Metal?9:3);i++)Particle(11,Hit.ImpactPoint+Hit.ImpactNormal*3,
        FMath::VRand()*180+Hit.ImpactNormal*170,.12f+i*.018f,.54f,950);
    if(!Pellet && !Pane)Particle(9,Hit.ImpactPoint+Hit.ImpactNormal*9,FVector(4,0,44),.67f,.48f,0);
    if(Hit.Component.IsValid() && Hit.Component->IsSimulatingPhysics())
        Hit.Component->AddImpulseAtLocation(View.Vector()*(Melee?2500:Shotgun?800:5200),Hit.ImpactPoint);
    if(Dust && Pellet==0 && !Metal && !Pane)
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
    if(Spark && Pellet<3 && !Pane)
    {
        auto* Mark=GetWorld()->SpawnActor<AStaticMeshActor>(Hit.ImpactPoint+Hit.ImpactNormal*.35,Hit.ImpactNormal.Rotation());
        if(Mark)
        {
            Mark->SetMobility(EComponentMobility::Movable);
            Mark->SetActorEnableCollision(false);
            Mark->GetStaticMeshComponent()->SetStaticMesh(Spark);
            Mark->SetLifeSpan(15);
            if(auto* Part=Hit.GetComponent())
                Mark->AttachToComponent(Part,FAttachmentTransformRules::KeepWorldTransform);
        }
    }
}

float ARidgePawn::Cone() const
{
    if(Slot==2||Slot==4)return 0;
    return Ballistics.Spread(GetVelocity().Size2D(),Pressure,GetCharacterMovement()->IsFalling(),bIsCrouched,Slot==3||Ballistics.Precision,Aim);
}

float ARidgePawn::CrossGap() const
{
    return FMath::Clamp(4.f+620.f*Cone()+2.f*Kick,4.f,56.f);
}

void ARidgePawn::CycleFire(float Dt)
{
    // Carry overshoot only between consecutive shots, never across a reload or pause.
    if(!Firing || Reload>0 || Action>0 || SwitchTime>0 || (Lan.Playing&&!Lan.CanFire()))
    {
        Cooldown=FMath::Max(0.f,Cooldown-Dt);
        return;
    }
    Cooldown-=Dt;
    for(int Shot=0;Shot<4 && Cooldown<=0;++Shot)
    {
        const int Before=Ammo[Slot];
        Fire();
        if(Ammo[Slot]==Before || Action>0 || Reload>0)break;
    }
    Cooldown=FMath::Max(0.f,Cooldown);
}

void ARidgePawn::Flinch(int Damage)
{
    Wound=.32f;
    PendingKick+=FMath::Clamp(.07f*Damage,.85f,3.f);
}

void ARidgePawn::Confirm(FVector Point,FVector Direction,bool Head,bool Fatal,bool Spray)
{
    const bool Fresh=!ConfirmedThisShot;
    ConfirmedThisShot=true;
    HeadHit=Head||(!Fresh&&HeadHit);
    KillHit=Fatal||(!Fresh&&KillHit);
    HitTime=KillHit?.32f:.16f;
    if(Fresh||Fatal)
    {
        if(Cues[6])UGameplayStatics::PlaySound2D(this,Cues[6],.48f,Head?1.6f:1.f);
        if(Fatal && Cues[8])UGameplayStatics::PlaySound2D(this,Cues[8],.42f,1.32f);
    }
    if(Spray && (Fresh||Fatal))
        if(auto* FX=GetWorld()->SpawnActor<ARidgeImpact>(Point,FRotator::ZeroRotator))
            FX->Start(nullptr,NAME_None,Direction);
}

void ARidgePawn::Eject()
{
    const FVector Right=Eye->GetRightVector();
    const FVector Port=Eye->GetComponentLocation()+Eye->GetForwardVector()*34+Right*11-FVector(0,0,7);
    if(auto* Shell=GetWorld()->SpawnActor<ARidgeImpact>(Port,Eye->GetComponentRotation()))
        Shell->Casing(Right*FMath::FRandRange(125.f,210.f)+GetVelocity()*.45+FVector(0,0,110),Ballistics.Pellets>1);
    Particle(9,Port+Eye->GetForwardVector()*40,FVector(6,3,47),.32f,.18f,0);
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
    if(Lobby){Lobby->Advance(PC,Dt);return;}
    HitTime=FMath::Max(0.f,HitTime-Dt);
    Wound=FMath::Max(0.f,Wound-Dt);
    Pressure=FMath::Max(0.f,Pressure-3.f*Dt);
    const float Next=FRidgeBallistics::Recover(Recoil,PendingKick,Dt);
    if(Next!=Recoil)
    {
        FRotator View=PC->GetControlRotation();
        View.Pitch=FMath::Clamp(FRotator::NormalizeAxis(View.Pitch)+Next-Recoil,-89.,89.);
        PC->SetControlRotation(View);
    }
    Recoil=Next;PendingKick=0;
    const bool Duck=!Lan.Motion.Busy()&&!Lan.Inspect&&PC->IsInputKeyDown(EKeys::LeftControl)&&(!Lan.Playing||(!Lan.Panel&&!Lan.InCar()&&Health>0));
    if(Duck)Crouch();else UnCrouch();
    // The previous frame may have followed a seat, mattress or passenger
    // view. Gameplay queries must always see the unmodified control pose.
    if(!Eye->bUsePawnControlRotation)
    {
        Eye->bUsePawnControlRotation=true;
        Eye->SetWorldRotation(PC->GetControlRotation());
    }
    if(!Lan.Playing||!Lan.InCar())
        Eye->SetRelativeLocation(FVector(0,0,bIsCrouched?42:73));
    if(Lan.Playing)
    {
        if(Lan.Inspect)
        {
            if(PC->WasInputKeyJustPressed(EKeys::MouseScrollUp))OrbitDistance=FMath::Max(120.f,OrbitDistance-30);
            if(PC->WasInputKeyJustPressed(EKeys::MouseScrollDown))OrbitDistance=FMath::Min(560.f,OrbitDistance+30);
        }
        Lan.Update(*this,*PC,Dt);
        const bool ScenicRide=Island.IsValid()&&Island->OnScenicRide();
        if(ScenicRide&&!Island->ExteriorFlight())
        {
            FMinimalViewInfo CabinView;
            if(Island->AirView(CabinView)||Island->WheelView(CabinView)||Island->BoatView(CabinView))
            {
                Eye->bUsePawnControlRotation=false;
                Eye->SetWorldLocationAndRotation(CabinView.Location,CabinView.Rotation);
            }
        }
        if(Lan.PublicPhone>=0||BoothLean>0)BoothView(Dt);
        if(Lan.Panel==8||PhoneLift>0.f)PhoneView(Dt);
        else DriveView();
        RideView();
        Lan.ShowLife(*this,*PC,Dt);
        if(AdventureView(Dt)||ScenicRide)
        {
            EmptyView(Dt,true);
            if(ScenicRide&&Island->ExteriorFlight())
            {
                if(Handset)Handset->SetVisibility(false);
                if(DriverHands)DriverHands->SetVisibility(false);
                if(Palms)Palms->SetVisibility(false);
            }
            Gun->SetVisibility(false,true);ViewArms->SetVisibility(false,true);UniMesh->SetVisibility(false,true);
            return;
        }
        if(Lan.Motion.Visible||Lan.Motion.Busy())
        {
            if(Palms)Palms->SetVisibility(false);
            if(Lan.Motion.Busy()||!Lan.Armed)return;
        }
        if(Lan.Panel==8||PhoneLift>0.f)
        {
            EmptyView(Dt,true);
            Gun->SetVisibility(false,true);ViewArms->SetVisibility(false,true);UniMesh->SetVisibility(false,true);
            return;
        }
        if(Lan.Playing&&!Lan.Inspect&&!Lan.Armed&&Health>0&&!Lan.InCar()&&!Lan.Panel)EmptyView(Dt);
        else if(Palms)Palms->SetVisibility(false);
        if(Lan.Inspect)return;
        if(!Lan.Playing||!Lan.Armed||!Health)return;
    }
    else
    {
    if(TourEnd)
    {
        ++TourEnd;
        if(Hook.IsValid())LobbyFrame();
        else if(TourEnd==66)FScreenshotRequest::RequestScreenshot(TEXT("Field.png"),false,false);
    }
    if(TourEnd==77){UE_LOG(LogTemp,Display,TEXT("LOBBY_END %s shots=%d"),*Title(),Written);FPlatformMisc::RequestExit(false);}
    if(!Island.IsValid())Atmosphere.Advance(*this,*PC,Dt,false,0);
    if(PC->WasInputKeyJustPressed(EKeys::F2))
    {
        UGameplayStatics::OpenLevel(this,TEXT("/Game/Ridge"));return;
    }
    if((Gear&4) && PC->WasInputKeyJustPressed(EKeys::N))
    {
        Night=!Night;
        auto& Post=Eye->PostProcessSettings;
        Post.bOverride_AutoExposureBias=Night;Post.AutoExposureBias=3;
        Post.bOverride_SceneColorTint=Night;Post.SceneColorTint=FLinearColor(.25f,1,.48f);
        Post.bOverride_ColorSaturation=Night;Post.ColorSaturation=FVector4(.18,.18,.18,1.);
    }
    if(PC->WasInputKeyJustPressed(EKeys::F6))ChangeMap();
    else if(PC->WasInputKeyJustPressed(EKeys::F10))ChangeMap(true);
    if(PC->WasInputKeyJustPressed(EKeys::F))
    {
        if(auto* Door=ARidgeDoor::Focus(PC))Door->Toggle();
        else if(Island.IsValid())Island->PineCounter(true);
    }
    AddMovementInput(Island.IsValid() && GetCharacterMovement()->IsFlying()?PC->GetControlRotation().Vector():GetActorForwardVector(),int(PC->IsInputKeyDown(EKeys::W))-int(PC->IsInputKeyDown(EKeys::S)));
    AddMovementInput(GetActorRightVector(),int(PC->IsInputKeyDown(EKeys::D))-int(PC->IsInputKeyDown(EKeys::A)));
    }
    if(const auto* Variant=FRidgeHeritage::Find(Names[Slot]))
    {
        // Cross markers even when the renderer misses a frame. Slot changes clear Reload.
        auto Dispatch=[&](const TArray<FRidgeCuePoint>& Points,float Seconds)
        {
            for(const auto& Point:Points)
                if(Seconds*30.f<=Point.Frame && (Seconds+Dt)*30.f>Point.Frame)
                    HeritageCue(Point.Sound);
        };
        if(Uni && Uni->Active==1)Dispatch(Variant->Draw,DrawAge);
        DrawAge+=Dt;
        if(Reload>0 && UsesManualFeed() && InsertCount>0)
        {
            const float Start=(ReloadDuration-Reload)*30.f,End=Start+Dt*30.f;
            auto Cross=[&](int32 F){return Start<=F+.0001f && End>F+.0001f;};
            if(Cross(7))HeritageCue(TEXT("W_nagant_boltup"));
            if(Cross(13))HeritageCue(TEXT("W_nagant_boltback"));
            while(Inserted<InsertCount && Cross(31+Inserted*16))
            {
                HeritageCue(TEXT("W_nagant_insert"));
                ++Inserted;++Ammo[Slot];--Reserve[Slot];
                UE_LOG(LogTemp,Display,TEXT("TYPE38 insert %d/%d ammo=%d"),Inserted,InsertCount,Ammo[Slot]);
            }
            if(Cross(37+16*InsertCount))HeritageCue(TEXT("W_nagant_boltforward"));
            if(Cross(42+16*InsertCount))HeritageCue(TEXT("W_nagant_boltdown"));
        }
        else if(Reload>0 && IsMosin() && InsertCount>0)
        {
            const float Start=(ReloadDuration-Reload)*30.f,End=Start+Dt*30.f;
            auto Cross=[&](int32 Marker){return Start<=Marker+.0001f && End>Marker+.0001f;};
            if(Cross(7))HeritageCue(TEXT("W_mosin_start_reload"));
            while(Inserted<InsertCount && Cross(24+Inserted*16+7))
            {
                HeritageCue(TEXT("W_89db0fbf115b6f9a9d7f"));
                ++Inserted;
                ++Ammo[Slot];
                --Reserve[Slot];
                UE_LOG(LogTemp,Display,TEXT("MOSIN insert %d/%d ammo=%d reserve=%d"),Inserted,InsertCount,Ammo[Slot],Reserve[Slot]);
            }
            if(Cross(24+InsertCount*16+9))HeritageCue(TEXT("W_mosin_after_reload"));
        }
        else if(Reload>0)Dispatch(Variant->Magazine,Variant->ReloadFrames/30.f-Reload);
        else if(ShotAge<1)Dispatch(Variant->Cycle,ShotAge);
    }
    ShotAge+=Dt;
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
        if(Slot==4 && Last>.86f && Action<=.86f && !SingleThrowClip())PlayView(TEXT("shoot"),.86f);
        if(Slot==4 && !Released && Action<.76f)Throw();
        if(Slot==4 && Action==0 && Ammo[4]>0)Released=false;
        if(!HasView() && Slot==3 && Last>.69f && Action<=.69f)Sound(8);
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
    Kick=FMath::FInterpTo(Kick,0,Dt,12);
    FlashTime-=Dt;
    if(!HasView() && Reload>0 && Slot==0 && RigReady && Reload>.60f && Reload-Dt<=.60f)Sound(8);
    if(Slot==ColtSlot && Reload>0)
    {
        // Crossing a marker works at variable frame rates. Switching away clears Reload.
        auto Marker=[&](float At, FName Key)
        {
            const float Elapsed=ColtReload-Reload;
            if(Elapsed<At && Elapsed+Dt>=At) PistolCue(Key);
        };
        Marker(9.5f/30.f,TEXT("Out"));
        Marker(29.5f/30.f,TEXT("In"));
        Marker(43.5f/30.f,TEXT("Rack"));
        Marker(51.5f/30.f,TEXT("Latch"));
    }
    if(Reload>0 && (Reload-=Dt)<=0 && !((IsMosin() || UsesManualFeed()) && InsertCount>0))
    {
        int32 Extra=FMath::Min(Reserve[Slot],Capacity[Slot]-Ammo[Slot]);
        if(Ballistics.Tube)Extra=FMath::Min(Extra,1);
        Ammo[Slot]+=Extra;Reserve[Slot]-=Extra;
        if(Ballistics.Tube && !Firing && Ammo[Slot]<Capacity[Slot] && Reserve[Slot]>0)Magazine();
    }
    CycleFire(Dt);
    const bool WorkingBolt=UsesManualFeed() && ShotAge<.94f;
    float FreeAim=((Slot==3 && Action>0) || WorkingBolt)?0.f:1.f;
    if(Slot==0 && RigReady)
    {
        const bool WantsSight=Zoom && !WorkingBolt && Reload<=0 && SwitchTime<=0;
        AimBlend=FMath::Clamp(AimBlend+Dt*(WantsSight?3.9f:-4.8f),0.f,1.f);
        Aim=AimBlend*AimBlend*(3.f-2.f*AimBlend);
    }
    else Aim=FMath::FInterpTo(Aim,Zoom && Reload<=0 && SwitchTime<=0 ? FreeAim : 0.f,Dt,16);
    const float TargetFov=Slot==3?(ScopeStep==2?15.f:40.f):61.f;
    Eye->SetFieldOfView(FMath::Lerp(HipFov,TargetFov,Aim));
    if(!Lan.Playing)GetCharacterMovement()->MaxWalkSpeed=WeaponSpeed();
    if(Aim>.5f)GetCharacterMovement()->MaxWalkSpeed=FMath::Min(205.f,GetCharacterMovement()->MaxWalkSpeed);
    GetCharacterMovement()->MaxWalkSpeedCrouched=.34f*GetCharacterMovement()->MaxWalkSpeed;
    float Stride=FMath::Min(1.f,float(GetVelocity().Size2D()/RunSpeed));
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
    Gun->SetVisibility(!Skinned && !IsScopeVisible());
    Support->SetVisibility(!Skinned && (Slot==0 || (Slot==3 && !IsScopeVisible())));
    Flash->SetIntensity(FlashTime>0?1700.f*Strength:0);
    Muzzle->SetVisibility(FlashTime>0);
    Muzzle->SetRelativeRotation(FRotator(0,0,Clock*650));
    Muzzle->SetRelativeScale3D(FVector(.23f*Strength*FMath::Clamp(FlashTime*20,0.f,1.f)));
    UpdateView(Dt);
}

void ARidgePawn::AnimatePatrol(float Dt)
{
    // Time ranges are authored in patrol_rig.py at 60Hz. Gameplay owns phase,
    // so an interrupted reload cannot keep running behind a newly equipped prop.
    float Key=FMath::Fmod(Clock*60.f,120.f);
    if(Reload>0)
    {
        const float Span=Ballistics.ReloadSeconds>0?Ballistics.ReloadSeconds:2.f;
        Key=140.f+120.f*(1.f-FMath::Clamp(Reload/Span,0.f,1.f));
    }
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

void ARidgePawn::LobbyFrame()
{
    if(!Hook.IsValid())
        Hook=UGameViewportClient::OnScreenshotCaptured().AddUObject(this,&ARidgePawn::Capture);
    FScreenshotRequest::RequestScreenshot(false);
}

void ARidgePawn::EndPlay(const EEndPlayReason::Type Reason)
{
    Lan.EndAddressEdit();
    if(Hook.IsValid())UGameViewportClient::OnScreenshotCaptured().Remove(Hook);
    if(Lan.Playing)Lan.Store(*this);
    Super::EndPlay(Reason);
}

void ARidgePawn::Capture(int32 W,int32 H,const TArray<FColor>& Pixels)
{
    FString File=(Reels.IsEmpty()?FPaths::ScreenShotDir():Reels)/FString::Printf(TEXT("%05d.bgra"),Written);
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
    if(P->Lobby){P->Lobby->Paint(Canvas);P->Lan.Paint(*P,Canvas);return;}
    if(P->Lan.Inspect)return;
    if(P->Lan.Playing)
    {
        P->Lan.Paint(*P,Canvas);
        if(P->Lan.Panel||!P->Health)return;
    }
    float X=Canvas->SizeX*.5f,Y=Canvas->SizeY*.5f,S=Canvas->SizeY/1080.f;
    FLinearColor White(.92,.95,.89), Amber(1,.63,.2), Panel(.009,.016,.02,.67);
    auto Box=[&](float x,float y,float w,float h){DrawRect(Panel,x,y,w*S,h*S);};
    auto Label=[&](FString Text,float x,float y,float Scale,FLinearColor C){DrawText(Text,C,x,y,nullptr,Scale*S);};
    if(P->Wound>0)DrawRect(FLinearColor(.58,.02,.006,P->Wound*.4),0,0,2*X,2*Y);
    if(P->Lan.Playing && !P->Lan.CanFire())return;
    if(P->IsScopeVisible() && P->IsMosin() && P->MosinScope)
    {
        const float Radius=FMath::Min(X,Y);
        if(X>Radius)
        {
            DrawRect(FLinearColor::Black,0,0,X-Radius+1,2*Y);
            DrawRect(FLinearColor::Black,X+Radius-1,0,X-Radius+1,2*Y);
        }
        if(Y>Radius)
        {
            DrawRect(FLinearColor::Black,0,0,2*X,Y-Radius+1);
            DrawRect(FLinearColor::Black,0,Y+Radius-1,2*X,Y-Radius+1);
        }
        DrawTexture(P->MosinScope,X-Radius,Y-Radius,2*Radius,2*Radius,0,0,1,1);
    }
    else if(P->IsScopeVisible())
    {
        const float R=FMath::Min(X,Y)*.925f;
        for(int i=0;i<int(Canvas->SizeY);i+=2)
        {
            float Dx=FMath::Sqrt(FMath::Max(0.f,R*R-(i-Y)*(i-Y)));
            DrawRect(FLinearColor::Black,0,i,X-Dx,2);
            DrawRect(FLinearColor::Black,X+Dx,i,X-Dx,2);
        }
        // EtchedType97: centre remains the gameplay aim point.
        if(P->Names[P->Slot]==TEXT("type97"))
        {
            const float Unit=R/52.f, Ink=FMath::Max(1.f,FMath::RoundToFloat(S));
            const FLinearColor Black(.004f,.003f,.002f,1.f);
            DrawRect(Black,X-R,Y,2*R,Ink);
            DrawRect(Black,X,Y-3*Unit,Ink,15*Unit);
            for(int Sign : {-1,1})
            {
                for(int J=1;J<=4;++J)
                {
                    float U=X+Sign*J*5*Unit;
                    float H=(J%2==0?1.1f:.6f)*Unit;
                    DrawRect(Black,FMath::RoundToFloat(U),Y-H,Ink,2*H);
                }
            }
            for(int J=0;J<=15;++J)
            {
                if(J==3)continue;
                float V=Y+(J-3)*Unit;
                float H=(J%5==0?2.3f:.8f)*Unit;
                DrawRect(Black,X-H,FMath::RoundToFloat(V),2*H,Ink);
                if(J%5==0)Label(FString::FromInt(J),X+H+2*S,V-6*S,.77f,Black);
            }
        }
        else
        {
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
    }
    if(P->Aim>.75f && !P->IsMosin() && P->Names[P->Slot]!=TEXT("type97"))
    {
        DrawRect(FLinearColor(1,.055,.01),X-2*S,Y-2*S,4*S,4*S);
    }
    else if(P->Reload<=0 && !P->IsScopeVisible())
    {
        for(int i : {-1,1})
        {
            float r=i*P->CrossGap()*S;
            DrawLine(X+r,Y,X+r+i*6*S,Y,White,S*1.6);
            DrawLine(X,Y+r,X,Y+r+i*6*S,White,S*1.6);
        }
    }
    if(P->HitTime>0)
    {
        const FLinearColor Ink=P->KillHit?FLinearColor(1,.06,.025):P->HeadHit?Amber:White;
        const float Radius=P->KillHit?21:15;
        for(int i : {-1,1})for(int j : {-1,1})DrawLine(X+i*9*S,Y+j*9*S,X+i*Radius*S,Y+j*Radius*S,Ink,2*S);
        if(P->HeadHit)DrawLine(X-5*S,Y-19*S,X+5*S,Y-19*S,Ink,2*S);
    }
    if(P->Lan.Playing)return;
    int Bearing=FMath::RoundToInt(FRotator::ClampAxis(PlayerOwner->GetControlRotation().Yaw))%360;
    Box(X-155*S,19*S,310,33);
    for(int i=-6;i<=6;i++)DrawRect(White,X+i*23*S,21*S,S,(i%3?4:9)*S);
    Label(FString::Printf(TEXT("%03d"),Bearing),X-14*S,30*S,1.2f,Amber);
    const auto& Air=P->Atmosphere;
    if(Air.Visible && Air.Ready && !P->IsScopeVisible())
    {
        const float L=2*X-351*S;
        Box(L,24*S,321,68);
        DrawRect(Air.Temperature<1.f?FLinearColor(.3f,.72f,1):Amber,L,24*S,3*S,68*S);
        Label(FString::Printf(TEXT("%s   %+.1f C   %s"),*Air.Name(),Air.Temperature,Air.Covered?TEXT("COVER"):TEXT("")),L+15*S,33*S,1.18f,White);
        Label(FString::Printf(TEXT("%s   %s%s"),*Air.WindText(),Air.Auto?TEXT("AUTO"):TEXT("HOLD"),Air.WindOverride>=0?TEXT("  WIND LOCK"):TEXT("")),L+15*S,62*S,1.f,Amber);
    }
    const bool Profile=P->Portrait!=nullptr;
    const float Left=Profile?219.f:36.f;
    if(Profile)
    {
        const float Scale=S*FMath::Min(203.f/P->Portrait->GetSizeX(),193.f/P->Portrait->GetSizeY());
        const FVector2D D(P->Portrait->GetSizeX()*Scale,P->Portrait->GetSizeY()*Scale);
        DrawRect(FLinearColor(.008,.017,.029,.7),26*S,2*Y-141*S,193*S,102*S);
        Canvas->K2_DrawTexture(P->Portrait,FVector2D(122*S-D.X*.5,2*Y-39*S-D.Y),D,FVector2D::ZeroVector,
            FVector2D(1,1),FLinearColor::White);
        DrawRect(Amber,26*S,2*Y-40*S,193*S,2*S);
        DrawRect(FLinearColor(.006,.015,.024,.76),Left*S,2*Y-141*S,312*S,102*S);
        DrawRect(Amber,Left*S,2*Y-141*S,3*S,102*S);
        Label(P->OperatorId.ToUpper(),(Left+16)*S,2*Y-133*S,1.48f,White);
        FString State=FString::Printf(TEXT("HP  %03d"),P->Health);
        if(P->Gear&1)State+=TEXT("   ARMOR");
        if(P->Gear&2)State+=TEXT("   HELMET");
        if(P->Gear&4)State+=P->Night?TEXT("   NV ON"):TEXT("   NV [N]");
        Label(State,(Left+16)*S,2*Y-105*S,1.05f,Amber);
    }
    else
    {
        Box(36*S,2*Y-85*S,P->Island.IsValid()?312:193,46);
        if(P->Health<100)Label(FString::Printf(TEXT("+   %03d"),P->Health),47*S,2*Y-121*S,1.35f,White);
    }
    Label(P->Island.IsValid()?P->Island->Status():FString(TEXT("01   /   PINE RIDGE")),(Left+16)*S,2*Y-74*S,1.27f,White);
    Box(2*X-286*S,2*Y-98*S,250,60);
    DrawRect(Amber,2*X-286*S,2*Y-98*S,3*S,60*S);
    Label(P->Reload>0?TEXT("RELOAD"):P->Title(),2*X-270*S,2*Y-77*S,1.2f,White);
    if(P->Slot==2){Label(TEXT("MELEE"),2*X-133*S,2*Y-77*S,1.2f,Amber);return;}
    Label(FString::Printf(TEXT("%02d"),P->Ammo[P->Slot]),2*X-153*S,2*Y-89*S,2.3f,P->Ammo[P->Slot]<=2?Amber:White);
    if(P->Slot!=4)Label(FString::Printf(TEXT("/ %03d"),P->Reserve[P->Slot]),2*X-99*S,2*Y-74*S,1.1f,White);
}

bool ARidgePawn::SingleThrowClip()const
{
    if(Slot!=4||!HasView())return false;
    return Uni?Uni->Tracks[4].Frames<=1:!ViewClips.Contains(TEXT("pullpin"));
}

bool ARidgePawn::PlayView(FName Key, float Duration)
{
    if(Uni)return Uni->Play(Key,Duration);
    UAnimSequence* Clip=ViewClips.FindRef(Key);
    if (!Clip) return false;
    ViewArms->PlayAnimation(Clip, Key==TEXT("idle"));
    // Frontier's breathing clips contain per-frame hand clearance corrections.
    // Hold one seated pose. Apply breathing to the combined mesh in UpdateView.
    const auto* Spec=FRidgeHeritage::Find(Names[Slot]);
    if(Key==TEXT("idle") && Spec && Spec->MotionSource()->IsFrontier())
    {
        ViewArms->SetPosition(0.f,false);
        ViewArms->SetPlayRate(0.f);
    }
    else ViewArms->SetPlayRate(Duration>0.f ? Clip->GetPlayLength()/Duration : 1.f);
    return true;
}

void ARidgePawn::HeritageCue(FName Id)
{
    if(auto* Wave=HeritageAudio.FindRef(Id).Get())
    {
        UGameplayStatics::PlaySound2D(this,Wave,.78f);
        UE_LOG(LogTemp,Verbose,TEXT("HERITAGE_CUE %s %s"),*Names[Slot].ToString(),*Id.ToString());
    }
}

// Weapon, idle and interaction components all use the character's CSCS
// glove texture. The knife is hidden separately on the non-weapon views.
void ARidgePawn::ApplyHandFinish(USkinnedMeshComponent& Arms,USkeletalMesh& Source,EHandStyle Style)
{
    if(FParse::Param(FCommandLine::Get(),TEXT("OriginalGloves")))return;
    int32 Index=0;
    for(const auto& SlotMaterial:Source.GetMaterials())
    {
        if(auto* Material=SlotMaterial.MaterialInterface.Get())
        {
            const FString Name=Material->GetName();
            FString Path=TEXT("/Game/Coast/M_H_")+Name.Mid(2);
            if(Style==Ember)
            {
                const FString EmberPath=TEXT("/Game/Cape/M_Ember_")+Name.Mid(2);
                if(FPackageName::DoesPackageExist(EmberPath))Path=EmberPath;
            }
            if(Name.StartsWith(TEXT("M_"))&&FPackageName::DoesPackageExist(Path))
                if(auto* Updated=LoadObject<UMaterialInterface>(nullptr,*Path))
                {
                    Arms.SetMaterial(Index,Updated);
                    UE_LOG(LogTemp,Display,TEXT("HAND_FINISH %s %s"),*Source.GetName(),*Updated->GetName());
                }
        }
        ++Index;
    }
}

void ARidgePawn::EquipView()
{
    BareHands->SetVisibility(false);
    BareHands->SetLeaderPoseComponent(nullptr);
    BareHands->SetSkeletalMesh(nullptr);
    Uni.Reset();UniMesh->ClearAllMeshSections();UniMesh->EmptyOverrideMaterials();UniMesh->SetVisibility(false);
    ViewClips.Reset();
    ViewArms->Stop();
    ViewArms->SetVisibility(false);
    if (FParse::Param(FCommandLine::Get(),TEXT("LegacyArms"))) return;

    const bool Female=HandStyle!=Male;
    const bool HD=!FParse::Param(FCommandLine::Get(),TEXT("StandardHands"));
    const auto* Variant=FRidgeHeritage::Find(Names[Slot]);
    HeritageAudio.Reset();
    const auto* Motion=Variant ? Variant->MotionSource() : nullptr;
    if(Variant)
    {
        if(!ensure(Motion))return;
        auto LoadCue=[&](FName Id)
        {
            if(Id.IsNone() || HeritageAudio.Contains(Id))return;
            const FString Path=((Variant->IsRevival() || Variant->IsFrontier())?Motion->Directory():FString(TEXT("/Game/CSCS/University/Sounds/")))+Id.ToString();
            if(auto* Wave=LoadObject<USoundBase>(nullptr,*Path))HeritageAudio.Add(Id,Wave);
            else UE_LOG(LogTemp,Error,TEXT("Missing heritage sound %s"),*Path);
        };
        if(!(Variant->IsRevival() || Variant->IsFrontier())){
        Uni=MakeShared<FUniView>();
        if(!Uni->Load(UniMesh,Names[Slot],Female?2:1))
        {
            UE_LOG(LogTemp,Error,TEXT("University model missing %s"),*Names[Slot].ToString());
            Uni.Reset();return;
        }
        DrawAge=0;
        Uni->Play(TEXT("draw"));
        }
        for(const auto& Point:Variant->Draw)LoadCue(Point.Sound);
        if(IsMosin())
        {
            LoadCue(TEXT("W_mosin_start_reload"));
            LoadCue(TEXT("W_mosin_after_reload"));
            TArray<uint8> ScopeBytes;
            if(!MosinScope && FFileHelper::LoadFileToArray(ScopeBytes,*(FPaths::ProjectContentDir()/TEXT("RidgeData/University/MosinScope.png"))))
                MosinScope=FImageUtils::ImportBufferAsTexture2D(ScopeBytes);
        }
        LoadCue(Variant->Report);
        for(const auto& Point:Variant->Magazine)LoadCue(Point.Sound);
        for(const auto& Point:Variant->Cycle)LoadCue(Point.Sound);
        if(!(Variant->IsRevival() || Variant->IsFrontier()))return;
    }
    const FString Colt=Variant?Variant->Asset(Female):FString::Printf(TEXT("/Game/CSCS/M1911/SK_M1911_%d"),int(Female));
    const FString ClipBase=Motion ? Motion->Asset(Female) : Colt;
    USkeletalMesh* ViewModelMesh=(Variant || Slot==ColtSlot) ? LoadObject<USkeletalMesh>(nullptr,*Colt) :
        URidgeActions::WeaponMesh(Names[Slot],Female,HD);
    if (!ViewModelMesh) return;
    for (FName Key : {FName("idle"),FName("draw"),FName("shoot"),FName("reload"),FName("pullpin")})
    {
        UAnimSequence* Seq=nullptr;
        if(Variant || Slot==ColtSlot)
        {
            if(Key==TEXT("pullpin")) continue;
            const TCHAR* Take=Key==TEXT("idle")?TEXT("Hold"):Key==TEXT("draw")?TEXT("Present"):
                Key==TEXT("shoot")?TEXT("Fire"):TEXT("Replace");
            Seq=LoadObject<UAnimSequence>(nullptr,*(ClipBase+TEXT("_Anim_RootRig_")+Take));
        }
        else Seq=URidgeActions::WeaponAction(Names[Slot],Female,HD,Key);
        if (Seq && Seq->GetSkeleton()==ViewModelMesh->GetSkeleton()) ViewClips.Add(Key,Seq);
    }
    if(UsesManualFeed())
        for(int N=2;N<=Capacity[Slot];++N)
        {
            const FString Take=FString::Printf(TEXT("Feed%d"),N);
            auto* Seq=LoadObject<UAnimSequence>(nullptr,*(ClipBase+TEXT("_Anim_RootRig_")+Take));
            if(Seq && Seq->GetSkeleton()==ViewModelMesh->GetSkeleton())ViewClips.Add(FName(*Take),Seq);
        }
    if (!ViewClips.Contains(TEXT("idle")) || !ViewClips.Contains(TEXT("shoot")) ||
        (Capacity[Slot] && Slot!=4 && !ViewClips.Contains(TEXT("reload"))))
    {
        UE_LOG(LogTemp,Warning,TEXT("Incomplete CSCS set for %s"),*Names[Slot].ToString());
        ViewClips.Reset();
        return;
    }
    ViewArms->EmptyOverrideMaterials();
    ViewArms->SetSkeletalMesh(ViewModelMesh);
    ApplyHandFinish(*ViewArms,*ViewModelMesh,HandStyle);
    if (HandStyle==Bare)
    {
        // The HD rifle has a distinct skeleton. All other slots keep their standard skeleton.
        const FString Id=Variant ? Variant->Rig.ToString().ToLower() : Slot==ColtSlot ? TEXT("usp") : Slot==0 && HD && Names[0]==TEXT("m4a1") ? FString(TEXT("m4a1_hd")) : Names[Slot].ToString().ToLower();
        FString Path=TEXT("/Game/CSCS/BareHands/SK_Bare_")+Id;
        if(!FPackageName::DoesPackageExist(Path))Path=TEXT("/Game/CSCS/Lobby/SK_Bare_")+Id;
        auto* Skin=LoadObject<USkeletalMesh>(nullptr,*Path);
        auto* Mask=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/CSCS/BareHands/M_GloveOff"));
        int32 GloveIndex=INDEX_NONE;
        for(int32 I=0; I<ViewModelMesh->GetMaterials().Num(); ++I)
        {
            if(auto* Material=ViewModelMesh->GetMaterials()[I].MaterialInterface.Get())
            {
                // Original female hand slots, standard and higher-density rifle respectively.
                const FName Name=Material->GetFName();
                if(Name==TEXT("M_70c6f22ebaf4b92530") || Name==TEXT("M_377dbfaeaf9266ce7f") || (Id==TEXT("mg3") && Name==TEXT("M_3c6e17794383aed688")))
                {
                    GloveIndex=I;
                    break;
                }
            }
        }
        if(Skin && Mask && GloveIndex!=INDEX_NONE && Skin->GetSkeleton()==ViewModelMesh->GetSkeleton())
        {
            BareHands->SetSkeletalMesh(Skin);
            BareHands->SetLeaderPoseComponent(ViewArms,true);
            ViewArms->SetMaterial(GloveIndex,Mask);
            BareHands->SetVisibility(true);
            UE_LOG(LogTemp,Display,TEXT("BARE_HANDS %s slot=%d"),*Skin->GetName(),GloveIndex);
        }
        else UE_LOG(LogTemp,Warning,TEXT("Bare hand binding unavailable for %s"),*ViewModelMesh->GetName());
    }
    // The exported rig uses -X forward. The knife already has right-handed lateral placement.
    ViewArms->SetRelativeScale3D(FVector(-1,Slot==2 ? -1 : 1,1));
    ViewArms->SetRelativeLocation(FVector(0,0,-2.54));
    ViewArms->SetVisibility(true);
    if (!PlayView(TEXT("draw"))) PlayView(TEXT("idle"));
    UE_LOG(LogTemp,Display,TEXT("CSCS_VIEW %s clips=%d"),*ViewModelMesh->GetName(),ViewClips.Num());
}

// scripts/main.gd _gait_sample / _apply_gait. Godot right/up/back = UE Y/Z/-X.
FTransform ARidgePawn::ViewGait(float Dt,FName Weapon)
{
    constexpr float Unit=2.54f;
    const bool Pistol=Weapon==TEXT("usp");
    if(GetCharacterMovement()->IsMovingOnGround())
    {
        const float Speed=GetVelocity().Size2D();
        if(Speed<1.f)GaitTime=GaitBob=0;
        else
        {
            GaitTime=FMath::Fmod(GaitTime+Dt,.8f);
            const float Phase=2*PI*GaitTime/.8f;
            GaitBob=FMath::Min(Speed*.0005f,.14f*Unit)*(Pistol?FMath::Sin(Phase):-FMath::Cos(Phase));
        }
    }
    const FVector Offset(.4f*GaitBob,Pistol?-1.46f*GaitBob:0.f,GaitBob-Unit);
    const FVector Angles=(Weapon==TEXT("knife")?FVector(.19,-.26,-.56):FVector(.34,-.44,-.54))
        *FMath::DegreesToRadians(GaitBob/Unit*.05f);
    const FQuat Rotation=FQuat(FVector::UpVector,-Angles.Y)*FQuat(FVector::RightVector,-Angles.X)
        *FQuat(FVector::ForwardVector,Angles.Z);
    return FTransform(Rotation,Offset);
}

void ARidgePawn::UpdateView(float Dt)
{
    if (!HasView()) return;
    const bool Hidden = IsScopeVisible() || (Slot==4 && !Ammo[4] && Action<=0);
    if(Uni){UniMesh->SetVisibility(!Hidden);Uni->Advance(GetWorld()->GetDeltaSeconds(),false,Hidden);}
    ViewArms->SetVisibility(!Hidden && !Uni);
    BareHands->SetVisibility(!Hidden && BareHands->GetSkeletalMeshAsset()!=nullptr);
    if (!Uni && !ViewArms->IsPlaying() && !Hidden) PlayView(TEXT("idle"));
    // Iron sights use camera-space landmarks in cm on the mirrored idle mesh.
    // Align both posts to the optical axis and remove roll using the gun's
    // own right vector. A new mesh only needs its own reference points.
    struct FIronSight
    {
        FQuat Rotation;
        FVector Offset;

        FIronSight(const FVector& Rear, const FVector& Front, const FVector& Right, double EyeRelief)
        {
            Rotation = FRotationMatrix::MakeFromXY(Front-Rear,Right).ToQuat().Inverse();
            Offset = FVector(EyeRelief,0,0) - Rotation.RotateVector(Rear);
        }
    };
    static const FVector RifleRight(.026432,.988582,-.148347);
    static const FVector RifleUp(.003449,.148305,.988936);
    static const FVector RifleForward = FVector::CrossProduct(RifleRight, RifleUp).GetSafeNormal();
    static const FIronSight M4A1(
        19.94*RifleForward + 18.222*RifleRight - 2.16*RifleUp,
        47.31*RifleForward + 18.158*RifleRight - 3.117*RifleUp, RifleRight, 30.);
    static const FIronSight USP(
        FVector(24.76,11.989,-6.04), FVector(39.71,11.987,-5.69), FVector::RightVector, 29.);
    static const FIronSight Colt(FVector(24.78,11.989,-6.11),FVector(40.4,11.989,-6.04),FVector::RightVector,28.);
    FIronSight Custom=M4A1;
    const FIronSight* Sight = Slot==0 ? &M4A1 : Slot==1 ? &USP : Slot==ColtSlot ? &Colt : nullptr;
    const auto* Variant=FRidgeHeritage::Find(Names[Slot]);
    if(Variant && Slot!=3)
    {
        Custom.Rotation=FQuat::Identity;
        Custom.Offset=FVector(Slot==1?4.:Variant->Rig==TEXT("mg3")?17.:10.,-Variant->Tip.Y+((Names[Slot]==TEXT("zb26") || Names[Slot]==TEXT("bren1"))?2.31:0.),-Variant->SightHeight);
        Sight=&Custom;
    }
    else if((Slot==0 || Slot==1) && Names[Slot]!=TEXT("m4a1") && Names[Slot]!=TEXT("usp")
        && ARidgeLobby::Sight(Names[Slot],Custom.Offset,Custom.Rotation)) Sight=&Custom;
    const double Blend = Sight ? Aim : 0.;
    const FTransform Hip=ViewGait(Dt,Names[Slot]);
    ViewArms->SetRelativeLocationAndRotation(
        Sight ? FMath::Lerp(Hip.GetLocation(),Sight->Offset,Blend) : Hip.GetLocation(),
        Sight ? FQuat::Slerp(Hip.GetRotation(),Sight->Rotation,Blend) : Hip.GetRotation());
    if(Uni)UniMesh->SetRelativeLocationAndRotation(ViewArms->GetRelativeLocation(),ViewArms->GetRelativeRotation());
    Gun->SetVisibility(false);
    Patrol->SetVisibility(false);
    Support->SetVisibility(false);
    Accessory->SetVisibility(false);
    Muzzle->SetVisibility(false);
    if((Variant || Slot==ColtSlot) && !Hidden && FlashTime>0)
    {
        const FVector Tip=ViewArms->GetComponentTransform().TransformPosition(Variant?FVector(-Variant->Tip.X,Variant->Tip.Y,Variant->Tip.Z):FVector(-42.35,11.989,-7.25));
        Flash->SetWorldLocation(Tip);
        Muzzle->SetWorldLocation(Tip);
        Muzzle->SetVisibility(true);
    }
}








// Only the skinned hand layer renders. The original skeleton supplies the finger motion.
#include "GloveSkin.inl"
#include "Steering.inl"
#include "RideView.inl"
#include "PhoneModel.inl"
#include "HandPlacement.inl"
#include "GloveHands.inl"
#include "PhoneView.inl"
#include "AdventureHands.inl"
#include "GloveTests.inl"
void ARidgePawn::EmptyView(float Dt,bool Lowering)
{
    // Move idle hands through the bottom of the view while the action rig
    // is still below the frame. Never summon bare hands over a weapon.
    if(Lowering&&(!Palms||!Palms->IsVisible())){ReturnHands=1;return;}
    ReturnHands=FMath::Clamp(ReturnHands+Dt*(Lowering?10.5f:-5.8f),0.f,1.f);
    if(Lowering&&ReturnHands>=1){Palms->SetVisibility(false);return;}
    if(!EmptyRig)
    {
        EmptyRig=NewObject<USkeletalMeshComponent>(this);
        EmptyRig->SetupAttachment(Eye);
        EmptyRig->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        EmptyRig->SetCastShadow(false);
        EmptyRig->VisibilityBasedAnimTickOption=EVisibilityBasedAnimTickOption::AlwaysTickPoseAndRefreshBones;
        EmptyRig->SetAnimationMode(EAnimationMode::AnimationSingleNode);
        EmptyRig->SetVisibility(false);
        EmptyRig->RegisterComponent();
        EmptyRig->SetRelativeScale3D(FVector(-1,-1,1));
        Palms=NewObject<UPoseableMeshComponent>(this);
        Palms->SetupAttachment(EmptyRig);
        Palms->SetOnlyOwnerSee(true);
        Palms->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Palms->SetCastShadow(false);
        Palms->SetBoundsScale(5.f);
        Palms->SetVisibility(false);
        Palms->RegisterComponent();
    }
    if(!Palms)return;
    if(EmptyStyle!=int(HandStyle))
    {
        Palms->SetVisibility(false);
        const bool Female=HandStyle!=Male;
        const RidgeGloves::FSource Hands(HandStyle);
        auto* Clip=URidgeActions::WeaponAction(TEXT("knife"),Female,false,TEXT("idle"));
        if(!Clip||!Hands.Valid())return;
        EmptyRig->SetSkeletalMesh(Hands.Original);
        EmptyRig->PlayAnimation(Clip,true);
        EmptyRig->TickAnimation(0.f,false);
        EmptyRig->RefreshBoneTransforms();
        Hands.Apply(*Palms);
        EmptyStyle=int(HandStyle);
    }
    Eye->SetFieldOfView(HipFov);
    const FTransform Hip=ViewGait(Dt,TEXT("knife"));
    // Sample the original knife animation, including all its finger motion.
    // Give the arms opposing strides in the rig's local (-X,-Y,+Z) space.
    // Their common camera motion is applied only once on the parent below.
    const auto& IdlePose=EmptyRig->GetComponentSpaceTransforms();
    const bool MaleRig=HandStyle==Male;
    if(IdlePose.Num()<(MaleRig?40:39)){Palms->SetVisibility(false);return;}
    CrouchBlend=FMath::FInterpTo(CrouchBlend,bIsCrouched?1.f:0.f,Dt,11.f);
    const double Phase=HandCycle;
    const double Sway=FMath::Sin(Phase)*StrideAmount;
    const double Rise=FMath::Cos(Phase*2.)*StrideAmount;
    const double Lower=FMath::SmoothStep(0.,1.,double(ReturnHands));
    const double Fast=FMath::SmoothStep(.48,.99,double(StrideAmount));
    for(int ArmIndex:{1,21})
    {
        const double Side=ArmIndex==1?-1.:1.;
        const double Swing=Side*Sway;
        const double Open=FMath::Abs(AirLift)+.48*Landing;
        const FVector Pivot=IdlePose[RidgeHands::ArmBone(MaleRig,ArmIndex+1)].GetLocation();
        const FVector Travel(-(2.8+2.65*Fast)*Swing+.74*Open-.88*CrouchBlend,
            Side*(.88*Fast+.59*CrouchBlend-1.4*Open),1.9*Swing+1.55*Fast+.42*Side*AirLift);
        const FQuat Turn=FRotator(-4.*Swing,Side*(Fast*3.-2.*Open),Side*2.4*Swing).Quaternion();
        for(int I=ArmIndex;I<ArmIndex+20&&I<39;++I)
        {
            if(MaleRig&&I==20)continue;
            const int BoneIndex=RidgeHands::ArmBone(MaleRig,I);
            FTransform Bone=IdlePose[BoneIndex];
            Bone.SetLocation(Pivot+Travel+Turn.RotateVector(Bone.GetLocation()-Pivot));
            Bone.SetRotation(Turn*Bone.GetRotation());
            Palms->SetBoneTransformByName(Palms->GetBoneName(BoneIndex),Bone,EBoneSpaces::ComponentSpace);
        }
    }
    Palms->RefreshBoneTransforms();
    const FVector Shift(-1.5*StrideAmount,1.15*Sway,
        .81*Rise-1.9*StrideAmount+AirLift*2.35-Landing*2.1-1.25*CrouchBlend-23.*Lower);
    const FQuat Roll=FRotator(-2.35*StrideAmount-5.*Lower+1.7*AirLift,1.27*Sway,1.52*Sway).Quaternion();
    EmptyRig->SetRelativeLocationAndRotation(Hip.GetLocation()+Shift,Roll*Hip.GetRotation());
    Palms->SetVisibility(true);
}

void ARidgePawn::CalcCamera(float Dt,FMinimalViewInfo& Out)
{
    Super::CalcCamera(Dt,Out);
    if(Island.IsValid()&&(Island->AirView(Out)||Island->WheelView(Out)||Island->BoatView(Out)))return;
    if(const auto* Ride=Lan.Riding();Lan.Playing&&Ride)
    {
        Out.Location=Ride->Eye;Out.Rotation=GetControlRotation();Out.FOV=88;
        return;
    }
    if(Lan.Playing&&Lan.World.Driver==Lan.Id&&!Lan.Motion.Transfer)
    {
        Out.Location=Lan.World.CarPos+FRotator(0,Lan.World.Yaw,0).RotateVector(FVector(12,-38,122));
        Out.Rotation=FRotator(-6,Lan.World.Yaw,0);
        Out.FOV=91;
        return;
    }
    if(Lan.Playing&&Lan.Motion.Visible&&!Lan.Inspect&&(Lan.World.Driver!=Lan.Id||Lan.Motion.Transfer))
    {
        const auto& State=Lan.Motion;
        const FVector Target=State.Focus;
        const FVector Desired=Target+FRotator(State.RestSeconds>0?37:16,State.Look,0).Vector()*342.;
        FCollisionQueryParams Trace(NAME_None,false,this);
        Trace.AddIgnoredActor(Lan.Stand.Get());
        FHitResult Hit;
        Out.Location=GetWorld()->SweepSingleByChannel(Hit,Target,Desired,FQuat::Identity,ECC_Visibility,
            FCollisionShape::MakeSphere(10),Trace)?Hit.Location:Desired;
        Out.Rotation=(Target-Out.Location).Rotation();Out.FOV=62;
        return;
    }
    if(!Lan.Inspect)return;
    const FVector Focus=GetActorLocation()+FVector(0,0,8);
    const FVector Ray=FRotator(OrbitPitch,OrbitYaw,0).Vector();
    FCollisionQueryParams Q(NAME_None,false,this);
    Q.AddIgnoredActor(Lan.Stand.Get());
    FHitResult Obstacle;
    const FVector End=Focus+Ray*OrbitDistance;
    Out.Location=GetWorld()->SweepSingleByChannel(Obstacle,Focus,End,FQuat::Identity,ECC_Visibility,
        FCollisionShape::MakeSphere(12),Q)?Obstacle.Location:End;
    Out.Rotation=(-Ray).Rotation();
    Out.FOV=54;
}
void ARidgePawn::InspectView(bool Enable)
{
    auto* Stage=Lan.Stand.Get();
    if(!Stage||!Enable)
    {
        if(Stage&&Lan.Inspect)Stage->Observe(false,0,INDEX_NONE);
        Lan.Inspect=false;
        return;
    }
    if(!Lan.Playing||Lan.Panel||!Health||Lan.InCar()||!GetCharacterMovement()->IsMovingOnGround()
        ||SwitchTime>0||Action>0||Reload>0||bIsCrouched)return;
    StopJumping();ConsumeMovementInputVector();GetCharacterMovement()->StopMovementImmediately();
    Firing=false;Zoom=false;Aim=0;Eye->SetFieldOfView(HipFov);
    OrbitYaw=GetActorRotation().Yaw+20;OrbitPitch=6;OrbitDistance=372;
    Lan.Inspect=true;
    Gun->SetVisibility(false,true);ViewArms->SetVisibility(false,true);UniMesh->SetVisibility(false,true);
    if(Palms)Palms->SetVisibility(false);
    Lan.SetTorchVisible(false);
    Stage->Observe(true,0,Lan.Armed?Lan.InspectWeapon:INDEX_NONE);
}
