// The pre-fitted 8133 map already owns all its rooms. Older 8132 maps may
// ship a separate kit surveyed against their own apartment coordinates.
// Append only after the indexed map layers have finished all replacements.
ClassicFittings=false;
ClassicKit=0;
if(Tide&&FabricVersion==8132)
{
    const FString KitDir=FPaths::ProjectContentDir()/TEXT("RidgeData");
    TArray<uint8> Kit,Interior;
    if(FFileHelper::LoadFileToArray(Kit,*(KitDir/TEXT("Citizens/ClassicFurniture.bin")))&&
       FFileHelper::LoadFileToArray(Interior,*(KitDir/TEXT("Lanwan/Interior.bin"))))
    {
        if(Kit.Num()<16||Kit.Num()>32*1024*1024||Cursor!=Bytes.Num()||Cursor+Kit.Num()>MAX_int32)return false;
        uint32 Survey=0;
        FMemory::Memcpy(&Survey,Kit.GetData()+12,sizeof(Survey));
        if(Survey!=FCrc::MemCrc32(Interior.GetData(),Interior.Num()))
        {
            UE_LOG(LogTemp,Warning,TEXT("RESIDENTS room layout changed, ignoring old furnishings"));
        }
        else
        {
            Bytes.Append(Kit);
            if(Read()!=13809)return false;
            const int32 MeshCount=Read(),PageCount=Read(),KitBase=Models.Num();
            if(MeshCount<1||MeshCount>512||PageCount<1||PageCount>20000)return false;
            Cursor+=4;
            for(int32 J=0;J<MeshCount;++J)
            {
                const int32 V=Read(),I=Read();
                if(V<3||I<3||I%3||V>200000||I>1200000)return false;
                Models.Add({V,I,int32(Cursor)});
                Cursor+=int64(V)*sizeof(FPoint)+int64(I)*4;
                if(Cursor>Bytes.Num())return false;
                const auto* Floats=reinterpret_cast<const float*>(Bytes.GetData()+Models.Last().Offset);
                for(int32 K=0;K<V*11;++K)if(!FMath::IsFinite(Floats[K]))return false;
                const auto* Ids=reinterpret_cast<const uint32*>(Bytes.GetData()+Cursor-I*4);
                for(int32 K=0;K<I;++K)if(Ids[K]>=uint32(V))return false;
            }
            for(int32 J=0;J<PageCount;++J)
            {
                FTile Page;
                Page.Kind=Read();Page.X=Read();Page.Y=Read();Page.Count=Read();Page.Offset=int32(Cursor);
                if((Page.Kind!=IslandRooms::Close&&Page.Kind!=IslandRooms::Solid)||
                   Page.X < -5000||Page.X>5000||Page.Y < -5000||Page.Y>5000||
                   Page.Count<1||Page.Count>1024)return false;
                Cursor+=int64(Page.Count)*sizeof(FRecord);
                if(Cursor>Bytes.Num())return false;
                auto* Items=reinterpret_cast<FRecord*>(Bytes.GetData()+Page.Offset);
                for(int32 K=0;K<Page.Count;++K)
                {
                    auto& Item=Items[K];
                    if(Item.Model<0||Item.Model>=MeshCount||Item.Finish<0||Item.Finish>31||
                       Item.Scale!=(Page.Kind==IslandRooms::Solid?1.f:-1.f)||
                       !FMath::IsFinite(Item.R)||!FMath::IsFinite(Item.G)||!FMath::IsFinite(Item.B))return false;
                    for(float Entry:Item.V)if(!FMath::IsFinite(Entry)||FMath::Abs(Entry)>5000.f)return false;
                    Item.Model+=KitBase;
                }
                Tiles.Add(MoveTemp(Page));
            }
            if(Cursor!=Bytes.Num())return false;
            ClassicFittings=true;
            ClassicKit=FCrc::MemCrc32(Kit.GetData(),Kit.Num());
            UE_LOG(LogTemp,Display,TEXT("RESIDENTS classic surfaces=%d pages=%d"),MeshCount,PageCount);
        }
    }
}
