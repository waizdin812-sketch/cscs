// Union 8133 adds floor-based sets. Version 8132 still supports the existing estate.
// Offsets remain valid across Bytes reallocation. The extension precedes the separate hulls.
if(Tide)
{
    TArray<uint8> Pack;
    const FString Path=FPaths::ProjectContentDir()/(IslandLayout::Survey()?TEXT("RidgeData/Survey/Fabric.rdg"):
        IslandLayout::Expanded()?TEXT("RidgeData/Union/Fabric.rdg"):TEXT("RidgeData/Classic/Fabric.rdg"));
    if(!FFileHelper::LoadFileToArray(Pack,*Path)||Pack.Num()<8)return false;
    FabricChecksum=FCrc::MemCrc32(Pack.GetData(),Pack.Num());
    int32 Size=0;
    FMemory::Memcpy(&Size,Pack.GetData(),4);
    if(Size<28||Size>150*1024*1024)return false;
    Bytes.AddUninitialized(Size);
    if(!FCompression::UncompressMemory(NAME_Zlib,Bytes.GetData()+Cursor,Size,Pack.GetData()+4,Pack.Num()-4))return false;
    const int32 Base=Models.Num();
    FabricVersion=Read();
    const bool WithRooms=FabricVersion==IslandRooms::Version;
    if((!WithRooms&&FabricVersion!=8132)||Read()!=Base||Read()!=Tiles.Num())return false;
    const int32 Added=Read(),Changed=Read(),Cleared=Read(),Pages=Read();
    if(Added<1||Added>50000||Changed<0||Changed>Base||Cleared<0||Cleared>1000000||Pages<1||Pages>30000)return false;
    for(int32 J=0;J<Added;++J)
    {
        const int32 V=Read(),I=Read();
        if(V<3||I<3||I%3)return false;
        Models.Add({V,I,int32(Cursor)});
        Cursor+=int64(V)*sizeof(FPoint)+int64(I)*4;
        if(Cursor>Bytes.Num())return false;
        const auto* Ids=reinterpret_cast<const uint32*>(Bytes.GetData()+Cursor-I*4);
        for(int32 K=0;K<I;++K)if(Ids[K]>=uint32(V))return false;
    }
    for(int32 J=0;J<Changed;++J)
    {
        const int32 Old=Read(),New=Read();
        if(Old<0||Old>=Base||New<Base||!Models.IsValidIndex(New))return false;
        if(Read()!=Models[Old].Count||Read()!=Models[Old].Indices)return false;
        Models[Old]=Models[New];
    }
    for(int32 J=0;J<Cleared;++J)
    {
        const int32 Slot=Read(),At=Read(),Id=Read();
        if(!Tiles.IsValidIndex(Slot)||At<0||At>=Tiles[Slot].Count||Id==MIN_int32)return false;
        if(Id>=0 && (!WithRooms||!IslandRooms::Removable(Tiles[Slot].Kind,Id,Base)))return false;
        auto& Record=reinterpret_cast<FRecord*>(Bytes.GetData()+Tiles[Slot].Offset)[At];
        if(Record.Model!=Id)return false;
        Record.Model=-1000; // Nonexistent vegetation index, skipped before instancing.
    }
    for(int32 J=0;J<Pages;++J)
    {
        FTile Page;
        Page.Kind=Read();Page.X=Read();Page.Y=Read();Page.Count=Read();Page.Offset=Cursor;
        const bool RoomPage=WithRooms&&(Page.Kind==IslandRooms::Close||Page.Kind==IslandRooms::Solid);
        if((!RoomPage&&Page.Kind!=1&&Page.Kind!=10&&Page.Kind!=13&&Page.Kind!=14&&Page.Kind!=15)||Page.Count<1)return false;
        Cursor+=int64(Page.Count)*sizeof(FRecord);
        if(Cursor>Bytes.Num())return false;
        const auto* Items=reinterpret_cast<const FRecord*>(Bytes.GetData()+Page.Offset);
        for(int32 K=0;K<Page.Count;++K)
        {
            const auto& Item=Items[K];
            // The valley's original scanned brush and tuft use the same
            // nonblocking instancer as the existing negative Union slots.
            if(WithRooms&&Page.Kind==1&&(Item.Model==-3||Item.Model==-5)&&
               Item.Finish==0&&Item.Scale==-1.f&&Item.V[5]>=.17f&&Item.V[5]<=1.68f)continue;
            if(!Models.IsValidIndex(Item.Model)||Item.Finish<0||Item.Finish>(WithRooms?IslandRooms::SurfaceLast:32))return false;
            if(Item.Finish==32&&(Page.Kind!=10||Item.Scale<=0))return false;
            if(RoomPage && (Item.Model<Base||Item.Scale!=(Page.Kind==IslandRooms::Solid?1.f:-1.f)))return false;
        }
        Tiles.Add(MoveTemp(Page));
    }
    // Unnumbered open doorways are navigation exits, not mission or extraction targets.
    const int32 Entries=Read();
    if(Entries<1||Entries>5000||Cursor+int64(Entries)*20>Bytes.Num())return false;
    VillagePorches.Reserve(Entries);
    for(int32 J=0;J<Entries;++J)
    {
        float P[5];
        FMemory::Memcpy(P,Bytes.GetData()+Cursor,sizeof(P));Cursor+=sizeof(P);
        const FVector LocationM(P[0],P[1],P[2]);
        const FVector2D Outward(P[3],P[4]);
        if(LocationM.ContainsNaN()||Outward.ContainsNaN()||!FMath::IsNearlyEqual(Outward.SizeSquared(),1.,.001))return false;
        VillagePorches.Add({LocationM*100,Outward});
    }
    if(Cursor<Bytes.Num())
    {
        const int32 Flights=Read();
        if(Flights<0||Flights>Entries||Cursor+int64(Flights)*28!=Bytes.Num())return false;
        for(int32 J=0;J<Flights;++J)
        {
            const int32 Slot=Read();
            if(!VillagePorches.IsValidIndex(Slot))return false;
            float P[6];
            FMemory::Memcpy(P,Bytes.GetData()+Cursor,sizeof(P));Cursor+=sizeof(P);
            auto& Entry=VillagePorches[Slot];
            Entry.Upper=FVector(P[0],P[1],P[2])*100;
            Entry.Lower=FVector(P[3],P[4],P[5])*100;
            if(Entry.Upper.ContainsNaN()||Entry.Lower.ContainsNaN()||Entry.Upper.Z<=Entry.Lower.Z)return false;
        }
    }
    if(Cursor!=Bytes.Num())return false;
    UE_LOG(LogTemp,Display,TEXT("UNION %d models=%d replacements=%d pages=%d clear=%d"),FabricVersion,Added,Changed,Pages,Cleared);
}
