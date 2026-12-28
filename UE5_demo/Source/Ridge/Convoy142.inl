// All transforms use the Ridge map's original centimetre scale.
{
    auto* Carrier142=LoadObject<UStaticMesh>(nullptr,TEXT("/Game/Field/Carrier.Carrier"));
    if(!Carrier142)return false;
    const auto Box142=Carrier142->GetBoundingBox();
    int32 Count142=0;
    for(int32 Bay142=0;Bay142<=10;++Bay142)
    {
        if(Bay142<10 && Bay142%3==0)continue;
        auto* APC142=NewObject<UStaticMeshComponent>(Island.Get());
        APC142->SetMobility(EComponentMobility::Static);
        APC142->SetStaticMesh(Carrier142);
        APC142->SetCollisionProfileName(TEXT("BlockAll"));
        const double X142=Bay142==10?-67100.:-74100.-Bay142*900.;
        const double Y142=Bay142==10?-71500.:-72700.;
        const double Yaw142=Bay142==10?97.45:90.+4.297*(Bay142%3-1);
        APC142->SetWorldLocationAndRotation(FVector(X142,Y142,1563.-Box142.Min.Z),FRotator(0,Yaw142,0));
        APC142->RegisterComponent();
        ++Count142;
    }
    UE_LOG(LogTemp,Display,TEXT("CONVOY142 Carrier=%d bounds=%s"),Count142,*Box142.ToString());
    FRandomStream Rng142(14209);
    for(const TCHAR* Name142 : {TEXT("Spruce0"),TEXT("Spruce1"),TEXT("Spruce2"),TEXT("Brush"),TEXT("Tuft")})
    {
        const FString Key142(Name142);
        const bool Tree142=Key142.StartsWith(TEXT("Spruce"));
        const bool Bush142=Key142==TEXT("Brush");
        auto* Plant142=LoadObject<UStaticMesh>(nullptr,*FString::Printf(TEXT("/Game/Field/%s.%s"),Name142,Name142));
        if(!Plant142)return false;
        auto* Grove142=NewObject<UInstancedStaticMeshComponent>(Island.Get());
        Grove142->SetMobility(EComponentMobility::Static);
        Grove142->SetStaticMesh(Plant142);
        for(int32 Slot142=0;Slot142<Grove142->GetNumMaterials();++Slot142)
        {
            auto* Original142=Grove142->GetMaterial(Slot142);
            if(!Original142)continue;
            const FString Path142=TEXT("/Game/Coast/")+Original142->GetName();
            auto* Native142=LoadObject<UMaterialInterface>(nullptr,*Path142);
            if(Native142)Grove142->SetMaterial(Slot142,Native142);
            UE_LOG(LogTemp,Display,TEXT("GROVE142 %s %s native=%d"),Name142,*Path142,Native142!=nullptr);
        }
        Grove142->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Grove142->SetCullDistances(Tree142?14500:4900,Tree142?18200:7100);
        Grove142->RegisterComponent();
        TArray<FTransform> Group142;
        for(const FVector2D& Seed142 : {FVector2D(-666,-711),FVector2D(-661,-721),FVector2D(-669,-730),FVector2D(-691,-709),FVector2D(-694,-718),FVector2D(-692,-732),FVector2D(-700,-738),FVector2D(-737,-733),FVector2D(-753,-734),FVector2D(-765,-734)})
        {
            const int32 Amount142=Tree142?1:Bush142?4:6;
            for(int32 J142=0;J142<Amount142;++J142)
            {
                const double D142=Rng142.FRandRange(.5f,Tree142?2.1f:3.3f);
                const double A142=Rng142.FRandRange(-PI,PI);
                const double X142=Seed142.X+D142*FMath::Cos(A142),Y142=Seed142.Y+D142*FMath::Sin(A142);
                const double S142=Rng142.FRandRange(.57f,1.17f);
                Group142.Emplace(FRotator(Tree142?Rng142.FRandRange(-4.f,4.f):0.,Rng142.FRandRange(0.f,360.f),0.),FVector(X142*100.,Y142*100.,Tree142?1550.:1566.),FVector(S142));
            }
        }
        Grove142->AddInstances(Group142,false,true,false);
    }
}
