#pragma once

#include "CoreMinimal.h"
#include "Animation/AnimNotifies/AnimNotify.h"
#include "CSCSFlash.generated.h"

/** First-person muzzle flash. The animation owns its timing and attachment. */
UCLASS(meta=(DisplayName="CSCS Muzzle Flash"))
class RIDGE_API UCSCSFlash : public UAnimNotify
{
    GENERATED_BODY()
public:
    UPROPERTY(EditAnywhere, Category="Flash")
    TArray<TObjectPtr<class UMaterialInterface>> Frames;

    UPROPERTY(EditAnywhere, Category="Flash")
    FName Bone;

    UPROPERTY(EditAnywhere, Category="Flash")
    FVector Offset = FVector::ZeroVector;

    UPROPERTY(EditAnywhere, Category="Flash")
    FVector2D Size = FVector2D(10.0,10.0);

    virtual void Notify(USkeletalMeshComponent* MeshComp, UAnimSequenceBase* Animation,
                        const FAnimNotifyEventReference& EventReference) override;
};
