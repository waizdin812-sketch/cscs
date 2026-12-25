#include "CSCSFlash.h"
#include "Components/MaterialBillboardComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Materials/MaterialInterface.h"
#include "Engine/World.h"
#include "TimerManager.h"

void UCSCSFlash::Notify(USkeletalMeshComponent* MeshComp, UAnimSequenceBase* Animation,
                        const FAnimNotifyEventReference& EventReference)
{
    if (!IsValid(MeshComp) || Frames.IsEmpty() || !MeshComp->DoesSocketExist(Bone)) return;
    UWorld* World = MeshComp->GetWorld();
    if (!World || World->GetNetMode() == NM_DedicatedServer) return;
    UMaterialInterface* Material = Frames[FMath::RandHelper(Frames.Num())];
    if (!Material) return;
    auto* Flash = NewObject<UMaterialBillboardComponent>(MeshComp, NAME_None, RF_Transient);
    Flash->SetupAttachment(MeshComp, Bone);
    Flash->SetRelativeLocation(Offset);
    Flash->SetAbsolute(false, false, true);
    Flash->SetCastShadow(false);
    Flash->SetOnlyOwnerSee(MeshComp->bOnlyOwnerSee);
    Flash->AddElement(Material, nullptr, false, Size.X * 0.5, Size.Y * 0.5, nullptr);
    Flash->RegisterComponentWithWorld(World);
    // Keep at least one draw interval, including at low frame rates.
    FTimerHandle Handle;
    World->GetTimerManager().SetTimer(Handle, FTimerDelegate::CreateWeakLambda(Flash, [Flash]()
    {
        Flash->DestroyComponent();
    }), FMath::Max(0.01f, World->GetDeltaSeconds() * 1.05f), false);
}
