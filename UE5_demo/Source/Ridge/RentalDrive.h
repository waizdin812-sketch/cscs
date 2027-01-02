#pragma once
#include "CoreMinimal.h"

namespace RentalDrive
{
    inline FQuat Chassis(const FRotator& Heading,const FVector& SurfaceNormal)
    {
        // The box bottom stays parallel to the road on a rise or a bank.
        return FQuat::FindBetweenNormals(FVector::UpVector,SurfaceNormal)*Heading.Quaternion();
    }
    inline bool Separating(const FVector& Step,const FVector& Normal)
    {
        return (Step|Normal)>.01*Step.Size();
    }
    inline bool Road(double Change,double Up)
    {
        return FMath::Abs(Change)<32.&&Up>=.84;
    }
}
