// Sectors along a branch line are seeded by absolute terrain coordinates.
// The three LODs in each mesh use the same trunk, tips and footprint.
namespace Isles
{
    constexpr int32 TreeBand=96,HerbBand=8,CanopyCount=16,FloraCount=24;
    constexpr int32 ForestEdge=Extent/Pitch;
    static constexpr float Radius[]={
        .316f,.259f,.176f,.324f,.399f,.171f,.221f,.338f,.195f,.178f,.506f,.216f,.328f,.113f,.061f,.22f};
    static constexpr float Trunk[]={
        7.6f,6.7f,4.9f,3.5f,4.6f,2.5f,5.5f,5.7f,2.2f,5.8f,7.2f,3.7f,4.6f,1.6f,.41f,3.7f};
    static constexpr const TCHAR* Cultivars[]={
        TEXT("Spruce"),TEXT("Larch"),TEXT("Birch"),TEXT("Willow"),TEXT("Holm"),TEXT("Pear"),
        TEXT("Poplar"),TEXT("Plane"),TEXT("Mangrove"),TEXT("Palm"),TEXT("Banyan"),TEXT("Bay"),
        TEXT("Pine"),TEXT("Banana"),TEXT("Heath"),TEXT("Copper"),TEXT("Herb0"),TEXT("Herb1"),
        TEXT("Herb2"),TEXT("Herb3"),TEXT("Herb4"),TEXT("Herb5"),TEXT("Herb6"),TEXT("Herb7")};
    static_assert(ForestEdge%TreeBand==0&&ForestEdge%HerbBand==0);
    static_assert(UE_ARRAY_COUNT(Cultivars)==FloraCount&&UE_ARRAY_COUNT(Radius)==CanopyCount&&UE_ARRAY_COUNT(Trunk)==CanopyCount);
}

bool ARidgeIsland::ReadGardens()
{
    // Optional sidecar. An older island pack has only the terrain forest.
    const FString SurveyFile=Isles::Root()/TEXT("Gardens.bin");
    if(!FPaths::FileExists(SurveyFile))return true;
    static constexpr int32 RecordBytes=28,MaxRecords=65535;
    TArray<uint8> PackedGarden;
    if(!Isles::Inflate(SurveyFile,PackedGarden,8+MaxRecords*RecordBytes)||PackedGarden.Num()<8)return false;
    int32 GardenHeader[2];
    FMemory::Memcpy(GardenHeader,PackedGarden.GetData(),8);
    const int32 PlantCount=GardenHeader[1];
    if(GardenHeader[0]!=1||PlantCount<1||PlantCount>MaxRecords||PackedGarden.Num()!=8+PlantCount*RecordBytes)
        return false;
    auto PlantCell=[](const FVector& RootAt,int32 BandSize)
    {
        const double CellWidth=Isles::Pitch*BandSize;
        return FIntPoint(FMath::FloorToInt32((RootAt.X-Isles::Origin)/CellWidth),
                         FMath::FloorToInt32((RootAt.Y-Isles::Origin)/CellWidth));
    };
    for(int32 PlantNumber=0;PlantNumber<PlantCount;++PlantNumber)
    {
        const uint8* RowStart=PackedGarden.GetData()+8+PlantNumber*RecordBytes;
        int32 CultivarIndex;
        float Values[6];
        FMemory::Memcpy(&CultivarIndex,RowStart,4);
        FMemory::Memcpy(Values,RowStart+4,24);
        if(CultivarIndex<0||CultivarIndex>=Isles::FloraCount)return false;
        for(const float Sample:Values)if(!FMath::IsFinite(Sample))return false;
        const FGardenPlant Planted{FVector(Values[0],Values[1],Values[2]),Values[3],Values[4],Values[5],CultivarIndex};
        if(!Isles::FWorld::Inside(Planted.RootMetres.X,Planted.RootMetres.Y)||
            FMath::Abs(Planted.RootMetres.Z)>1600.||FMath::Abs(Planted.Bearing)>2.*UE_PI+.001||
            Planted.Spread<.14||Planted.Spread>2.1||Planted.Rise<.14||Planted.Rise>2.1)return false;
        const bool Woody=CultivarIndex<Isles::CanopyCount;
        if(Woody)GardenCrowns.FindOrAdd(PlantCell(Planted.RootMetres,Isles::TreeBand)).Add(Planted);
        if(!Woody||CultivarIndex!=14)GardenBeds.FindOrAdd(PlantCell(Planted.RootMetres,Isles::HerbBand)).Add(Planted);
    }
    UE_LOG(LogTemp,Display,TEXT("ISLES planted gardens=%d canopies=%d beds=%d"),PlantCount,GardenCrowns.Num(),GardenBeds.Num());
    return true;
}

void ARidgeIsland::ReadForest()
{
    GardenCrowns.Reset();
    GardenBeds.Reset();
    const auto Survey=Isles::Root()/TEXT("Forest.bin");
    if(!FPaths::FileExists(Survey))return;
    constexpr int32 Size=2*Isles::ForestEdge*Isles::ForestEdge;
    if(!Isles::Inflate(Survey,Planting,Size)||Planting.Num()!=Size)
    {
        Planting.Reset();
        UE_LOG(LogTemp,Error,TEXT("ISLES damaged forest grid"));
        return;
    }
    TreeHull=LoadObject<UStaticMesh>(nullptr,TEXT("/Engine/BasicShapes/Cylinder.Cylinder"));
    int32 Forms=0;
    for(const TCHAR* Cultivar:Isles::Cultivars)
    {
        const FString Ref=FString::Printf(TEXT("/Game/Weathered/Isles/Woods/Meshes/SM_Isle%s.SM_Isle%s"),Cultivar,Cultivar);
        auto* Asset=LoadObject<UStaticMesh>(nullptr,*Ref);
        Woodland.Add(Asset);
        if(!Asset)continue;
        ++Forms;
        for(const auto& Slot:Asset->GetStaticMaterials())
        {
            auto* Parent=Slot.MaterialInterface.Get();
            if(!Parent||PlantLayers.Contains(Parent->GetFName()))continue;
            auto* Instance=UMaterialInstanceDynamic::Create(Parent,this);
            if(SnowCover)Instance->SetTextureParameterValue(TEXT("Coverage"),SnowCover);
            PlantLayers.Add(Parent->GetFName(),Instance);
        }
    }
    if(Forms!=Isles::FloraCount||!TreeHull)
    {
        Planting.Reset();
        UE_LOG(LogTemp,Error,TEXT("ISLES incomplete vegetation collection"));
        return;
    }
    if(!ReadGardens())
    {
        GardenCrowns.Reset();
        GardenBeds.Reset();
        UE_LOG(LogTemp,Warning,TEXT("ISLES ignoring invalid planted garden survey"));
    }
    UE_LOG(LogTemp,Display,TEXT("ISLES woodland species=%d weather layers=%d survey=%d"),Forms,PlantLayers.Num(),Planting.Num());
}

void ARidgeIsland::GrowPatch(FStand& Group,FIntPoint Grid,bool Ground)
{
    constexpr int32 Collider=Isles::FloraCount;
    TArray<FTransform> Instances[Collider+1];
    const int32 Span=Ground?Isles::HerbBand:Isles::TreeBand;
    const bool VisibleWorld=FApp::CanEverRender();
    // Cultivated trees reuse the forest meshes, winter materials, LODs and
    // close-range trunk collision. A planter is never moved by cell jitter.
    const auto* GardenSection=(Ground?GardenBeds:GardenCrowns).Find(Grid);
    if(GardenSection)
    for(const FGardenPlant& Plant:*GardenSection)
    {
        if(Ground&&Plant.Cultivar<Isles::CanopyCount)
        {
            const double WidthMetres=Isles::Radius[Plant.Cultivar]*Plant.Spread*2.1;
            const double BoleMetres=Isles::Trunk[Plant.Cultivar]*Plant.Rise;
            Instances[Collider].Emplace(FQuat::Identity,(Plant.RootMetres+FVector(0.,0.,BoleMetres*.5-.32))*100.,
                FVector(WidthMetres,WidthMetres,BoleMetres+.64));
        }
        else if(VisibleWorld)
            Instances[Plant.Cultivar].Emplace(FQuat(FVector::UpVector,Plant.Bearing),
                (Plant.RootMetres-FVector(0.,0.,.028))*100.,FVector(Plant.Spread,Plant.Spread,Plant.Rise));
    }
    for(int32 J=Grid.Y*Span;J<(Grid.Y+1)*Span;++J)
    for(int32 I=Grid.X*Span;I<(Grid.X+1)*Span;++I)
    {
        const int32 Key=J*Isles::ForestEdge+I;
        const int32 Code=Planting[2*Key];
        const int32 Carpet=Planting[2*Key+1];
        if(!Code&&!Carpet)continue;
        const double BaseX=Isles::Origin+I*Isles::Pitch,BaseY=Isles::Origin+J*Isles::Pitch;
        if(Code)
        {
            const int32 Species=(Code&31)-1;
            if(Species<0||Species>=Isles::CanopyCount)continue;
            FRandomStream Draw(int32(uint32(Key)*0x9e3779b9u+24583u));
            const double Jitter=Species==5?.24:1.39;
            const double X=BaseX+2.+(2.*Draw.FRand()-1.)*Jitter;
            const double Y=BaseY+2.+(2.*Draw.FRand()-1.)*Jitter;
            const double Z=Shores.Elevation(X,Y,0.f);
            const double Spin=Draw.FRand()*2.*UE_PI;
            const double Vigour=.415+(Code>>5)*.133;
            const double Spread=Vigour*Draw.FRandRange(.817f,1.194f);
            const double Rise=Vigour*Draw.FRandRange(.781f,1.193f);
            if(Ground)
            {
                // Only solid boles block movement. Use one invisible batch
                // per neighbourhood, so needles never become a wall.
                if(Species!=14)
                {
                    const double Diameter=Isles::Radius[Species]*Spread*2.1;
                    const double Height=Isles::Trunk[Species]*Rise;
                    Instances[Collider].Emplace(FQuat::Identity,FVector(X,Y,Z+Height*.5-.32)*100.,
                        FVector(Diameter,Diameter,Height+.64));
                }
            }
            else if(VisibleWorld)
                Instances[Species].Emplace(FQuat(FVector::UpVector,Spin),FVector(X,Y,Z-.042)*100.,
                    FVector(Spread,Spread,Rise));
        }
        if(!Ground||!Carpet||!VisibleWorld)continue;
        const int32 Kind=(Carpet&15)-1;
        if(Kind<0||Kind>=8)continue;
        const int32 Density=Carpet>>4;
        const int32 Copies=Kind==1?Density*2:Kind==2?Density:Kind==3?Density/2+1:Density+3;
        FRandomStream Herbs(int32(uint32(Key)*7152257u+156291u));
        for(int32 Piece=0;Piece<Copies;++Piece)
        {
            const double X=BaseX+(Kind==1?(Piece%4+.5+Herbs.FRand()*.26):Herbs.FRand()*4.);
            const double Y=BaseY+Herbs.FRand()*4.;
            const double Z=Shores.Elevation(X,Y,0.f);
            const double Size=Herbs.FRandRange(.61f,1.417f);
            const double Height=Size*(Kind==1?.784:Kind==2?.93:1.);
            const double Facing=Herbs.FRand()*2.*UE_PI;
            const double SlopeX=Shores.Elevation(X-.58,Y,0.f)-Shores.Elevation(X+.58,Y,0.f);
            const double SlopeY=Shores.Elevation(X,Y-.58,0.f)-Shores.Elevation(X,Y+.58,0.f);
            const FQuat Tilt=FRotationMatrix::MakeFromZX(FVector(SlopeX,SlopeY,1.44),
                FVector(FMath::Cos(Facing),FMath::Sin(Facing),0.)).ToQuat();
            Instances[Kind+Isles::CanopyCount].Emplace(Tilt,FVector(X,Y,Z-.036)*100.,FVector(Size,Size,Height));
        }
    }
    for(int32 N=0;N<=Collider;++N)
    {
        if(Instances[N].IsEmpty())continue;
        auto* Bed=NewObject<UInstancedStaticMeshComponent>(this);
        Bed->SetupAttachment(RootComponent);
        Bed->SetGenerateOverlapEvents(false);
        Bed->SetCanEverAffectNavigation(false);
        Bed->InstancingRandomSeed=151+Grid.X*6427+Grid.Y*83+N*71;
        if(N==Collider)
        {
            Bed->SetStaticMesh(TreeHull);
            Bed->SetCollisionProfileName(TEXT("BlockAllDynamic"));
            Bed->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
            Bed->SetCastShadow(false);
            Bed->SetVisibility(false);
            Bed->ComponentTags.Add(TEXT("Trunk"));
        }
        else
        {
            UStaticMesh* Asset=Woodland[N];
            Bed->SetStaticMesh(Asset);
            Bed->SetCollisionEnabled(ECollisionEnabled::NoCollision);
            Bed->SetCastShadow(!Ground&&Group.Shadow);
            Bed->SetCullDistances(Ground?3500:139000,Ground?4780:178000);
            const auto& Slots=Asset->GetStaticMaterials();
            for(int32 K=0;K<Slots.Num();++K)
                if(auto* Parent=Slots[K].MaterialInterface.Get())
                    if(const auto* Layer=PlantLayers.Find(Parent->GetFName()))Bed->SetMaterial(K,*Layer);
        }
        Bed->AddInstances(Instances[N],false,false,false);
        Bed->RegisterComponent();
        Group.Groups.Add(Bed);
    }
}

void ARidgeIsland::StreamForest(const FVector& Here,bool High)
{
    auto Ring=[&](TMap<FIntPoint,FStand>& Groups,FIntPoint& Prior,int32 Band,int32 Radius,bool Ground,bool Visible)
    {
        const double Span=Band*Isles::Pitch;
        const FIntPoint Cell=Visible?FIntPoint(FMath::FloorToInt32((Here.X-Isles::Origin)/Span),
            FMath::FloorToInt32((Here.Y-Isles::Origin)/Span)):FIntPoint(-37,-37);
        if(Prior==Cell)return;
        Prior=Cell;
        auto Cover=[&](FIntPoint Grid)
        {
            return FMath::Abs(Grid.X-Cell.X)<=Radius&&FMath::Abs(Grid.Y-Cell.Y)<=Radius;
        };
        auto Shadowed=[&](FIntPoint Grid)
        {
            return !Ground&&FMath::Abs(Grid.X-Cell.X)<=1&&FMath::Abs(Grid.Y-Cell.Y)<=1;
        };
        for(auto It=Groups.CreateIterator();It;++It)
        {
            auto& Sector=It.Value();
            if(!Cover(It.Key()))
            {
                for(const auto& Weak:Sector.Groups)if(auto* Batch=Weak.Get())Batch->DestroyComponent();
                It.RemoveCurrent();
            }
            else if(Shadowed(It.Key())!=Sector.Shadow)
            {
                Sector.Shadow=!Sector.Shadow;
                for(const auto& Weak:Sector.Groups)if(auto* Batch=Weak.Get())Batch->SetCastShadow(Sector.Shadow);
            }
        }
        if(!Visible)return;
        for(int32 J=Cell.Y-Radius;J<=Cell.Y+Radius;++J)
        for(int32 I=Cell.X-Radius;I<=Cell.X+Radius;++I)
        {
            const FIntPoint Grid(I,J);
            if(I<0||J<0||I>=Isles::ForestEdge/Band||J>=Isles::ForestEdge/Band||Groups.Contains(Grid))continue;
            auto& Sector=Groups.Add(Grid);
            Sector.Shadow=Shadowed(Grid);
            GrowPatch(Sector,Grid,Ground);
        }
    };
    Ring(Copse,LastCopse,Isles::TreeBand,5,false,!BelowStreet()&&FApp::CanEverRender());
    Ring(GroundPlants,LastPatch,Isles::HerbBand,2,true,!High&&!BelowStreet()&&
        Here.Z-Shores.Elevation(Here.X,Here.Y,0.f)<58.);
}

