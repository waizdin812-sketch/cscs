#include "RidgeDoor.h"
#include "Ridge.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/World.h"
#include "Engine/OverlapResult.h"
#include "GameFramework/PlayerController.h"
#include "GameFramework/Pawn.h"
#include "Engine/StaticMesh.h"
#include "PhysicsEngine/BodySetup.h"

ARidgeDoor::ARidgeDoor()
{
    PrimaryActorTick.bCanEverTick=true;
    PrimaryActorTick.bStartWithTickEnabled=false;
    SetRootComponent(CreateDefaultSubobject<USceneComponent>(TEXT("Hinge")));
    Leaf=CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Leaf"));
    Leaf->SetupAttachment(GetRootComponent());
    Leaf->SetMobility(EComponentMobility::Movable);
    Leaf->SetCollisionProfileName(TEXT("BlockAllDynamic"));
    Leaf->SetGenerateOverlapEvents(false);
}
void ARidgeDoor::BeginPlay()
{
    Super::BeginPlay();
    Rest=GetActorQuat();
    const UBodySetup* Body=Leaf->GetBodySetup();
    if(!Body || !Body->AggGeom.GetElementCount())
        UE_LOG(LogTemp,Warning,TEXT("Door %s needs a leaf with simple collision."),*GetName());
}
ARidgeDoor* ARidgeDoor::Focus(APlayerController* Player)
{
    if(!Player || !Player->GetPawn())return nullptr;
    FVector Eye; FRotator Aim;
    Player->GetPlayerViewPoint(Eye,Aim);
    FHitResult Hit;
    FCollisionQueryParams Q(SCENE_QUERY_STAT(RidgeDoor),false,Player->GetPawn());
    if(!Player->GetWorld()->LineTraceSingleByChannel(Hit,Eye,Eye+Aim.Vector()*235.,ECC_Visibility,Q))return nullptr;
    ARidgeDoor* Door=Cast<ARidgeDoor>(Hit.GetActor());
    return Door && Door->Leaf==Hit.GetComponent() ? Door : nullptr;
}
void ARidgeDoor::Toggle()
{
    const UBodySetup* Body=Leaf->GetBodySetup();
    if(!Body || !Body->AggGeom.GetElementCount())return;
    Opening=!Opening;
    SetActorTickEnabled(true);
}
void ARidgeDoor::Tick(float Dt)
{
    Super::Tick(Dt);
    const float Goal=Opening ? OpenDegrees : 0.f;
    const float Before=Angle;
    float Remaining=FMath::Min(FMath::Max(Dt,0.f)*DegreesPerSecond,FMath::Abs(Goal-Angle));
    // Subdivide the rotation. Sweeping only the root would miss the tip of the leaf.
    FComponentQueryParams Q(SCENE_QUERY_STAT(DoorClearance),this);
    FCollisionObjectQueryParams Objects(ECC_Pawn);
    while(Remaining>UE_KINDA_SMALL_NUMBER)
    {
        const float Step=FMath::Min(1.f,Remaining);
        float Next=Angle+FMath::Sign(Goal-Angle)*Step;
        FQuat Rotation=Rest*FQuat(FVector::UpVector,FMath::DegreesToRadians(Next));
        const FTransform Pose=Leaf->GetRelativeTransform()*FTransform(Rotation,GetActorLocation(),GetActorScale3D());
        TArray<FOverlapResult> Contacts;
        GetWorld()->ComponentOverlapMulti(Contacts,Leaf,Pose.GetLocation(),Pose.GetRotation(),Q,Objects);
        if(!Contacts.IsEmpty())
        {
            // Reverse the next request, never force a character through the frame.
            SetActorTickEnabled(false);
            return;
        }
        Angle=Next;
        SetActorRotation(Rotation);
        Remaining-=Step;
    }
    const bool Reached=FMath::IsNearlyEqual(Angle,Goal,.001f);
    if((Opening&&Before==0&&Angle!=0)||(!Opening&&Reached&&Before!=0))
    {
        auto* PC=GetWorld()->GetFirstPlayerController();
        auto* P=PC?Cast<ARidgePawn>(PC->GetPawn()):nullptr;
        if(P&&P->Lan.Playing)P->Lan.CueAt(*P,Opening?TEXT("Latch"):TEXT("Shut"),Leaf->Bounds.Origin,.41f);
    }
    if(Reached)SetActorTickEnabled(false);
}

