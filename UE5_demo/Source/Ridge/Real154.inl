// Task 154: scanned CC0 surfaces (Content/Real154). Each slot falls back to the
// earlier material when its asset is absent, so older Content trees still load.
{
    static const struct { int32 Slot; const TCHAR* Label; } Real154[]={
        {0,TEXT("Masonry")},{1,TEXT("Brick")},{3,TEXT("Plaster")},{4,TEXT("Timber")},
        {5,TEXT("Tile")},{6,TEXT("Oak")},{9,TEXT("Metal")},{22,TEXT("Porcelain")},
        {33,TEXT("Boards")},{38,TEXT("Glazed")},{IslandRooms::Concourse,TEXT("Concourse")},
        {7,TEXT("Setts")},{8,TEXT("Tar")},{16,TEXT("Tide")},{28,TEXT("Roadbed")},
        {60,TEXT("Apron")},{61,TEXT("Lane")},{62,TEXT("Furrow")}
    };
    int32 Count154=0;
    for(const auto& Entry:Real154)
    {
        if(Entry.Slot>=33 && Entry.Slot<60 && FabricVersion!=IslandRooms::Version)continue;
        const FString Path=FString::Printf(TEXT("/Game/Real154/M_%s154.M_%s154"),Entry.Label,Entry.Label);
        if(!FPackageName::DoesPackageExist(FPackageName::ObjectPathToPackageName(Path)))continue;
        if(auto* Source=LoadObject<UMaterialInterface>(nullptr,*Path))
        {
            IslandFinishes.Add(Entry.Slot,UMaterialInstanceDynamic::Create(Source,this));
            ++Count154;
        }
    }
    // Street and park canopies are faceted clumps. A leaf atlas with alpha
    // test breaks their silhouettes into individual leaves.
    if(Surfaces.IsValidIndex(24)&&FPackageName::DoesPackageExist(TEXT("/Game/Real154/M_Laurel154")))
        if(auto* Leaves=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Real154/M_Laurel154.M_Laurel154")))
            Surfaces[24]=UMaterialInstanceDynamic::Create(Leaves,this);
    UE_LOG(LogTemp,Display,TEXT("REAL154 finishes=%d"),Count154);
}
