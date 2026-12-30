// Apply a street kit to the matching police survey only. A new live survey
// keeps its native buildings until the new street kit has been generated.
// The upgraded public venues sit in the same precincts on the older
// island. Use the corresponding doors and shell there as well. Private
// apartments and work orders still come from ClassicFurniture.
if(Tide&&(FabricVersion==IslandRooms::Version||
   (FabricVersion==8132&&FPaths::FileExists(FPaths::ProjectContentDir()/TEXT("RidgeData/Weathered/Island.rdg")))))
{
    const FString DistrictRoot=FPaths::ProjectContentDir()/TEXT("RidgeData");
    TArray<uint8> Bundle;
    if(FFileHelper::LoadFileToArray(Bundle,*(DistrictRoot/TEXT("Union/Borough.rdg"))))
    {
        if(Bundle.Num()<8)return false;
        int32 DistrictSize=0;
        FMemory::Memcpy(&DistrictSize,Bundle.GetData(),4);
        if(DistrictSize<24||DistrictSize>32*1024*1024)return false;
        const int64 Begin=Cursor;
        Bytes.AddUninitialized(DistrictSize);
        if(!FCompression::UncompressMemory(NAME_Zlib,Bytes.GetData()+Cursor,DistrictSize,
                                           Bundle.GetData()+4,Bundle.Num()-4))return false;
        if(Read()!=13242)return false;
        const uint32 Survey=uint32(Read());
        TArray<uint8> Roads;
        if(!FFileHelper::LoadFileToArray(Roads,*(DistrictRoot/TEXT("Lanwan/PoliceRoads.bin")))||
           FCrc::MemCrc32(Roads.GetData(),Roads.Num())!=Survey)
        {
            UE_LOG(LogTemp,Warning,TEXT("BOROUGH source changed, using the live police street meshes"));
            Cursor=Begin;
            Bytes.SetNum(int32(Begin),EAllowShrinking::No);
        }
        else
        {
            const int32 Lots=Read(),Positions=Read(),SolidsCount=Read(),BlocksCount=Read();
            if(Lots<1||Lots>512||Positions<1||Positions>4096||SolidsCount<1||SolidsCount>16000||
               BlocksCount<1||BlocksCount>24000||Cursor+4*Lots+40*Positions>Bytes.Num())return false;
            for(int32 J=0;J<Lots;++J)
            {
                const int32 H=Read();
                if(H<100||H>5000)return false;
                DistrictHeights.Add(H);
            }
            for(int32 J=0;J<Positions;++J)
            {
                auto& At=DistrictDuty.AddDefaulted_GetRef();
                At.Door=Read();At.Kind=Read();At.Job=Read();
                float V[7];
                FMemory::Memcpy(V,Bytes.GetData()+Cursor,sizeof(V));Cursor+=sizeof(V);
                At.A=FVector(V[0],V[1],V[2]);At.Heading=V[3];At.B=FVector(V[4],V[5],V[6]);
                if(At.Door<=0||At.Kind<0||At.Kind>4||At.A.ContainsNaN()||At.B.ContainsNaN()||
                   !FMath::IsFinite(At.Heading)||At.Job< -1||At.Job>=12)return false;
            }
            const int32 First=Models.Num();
            for(int32 J=0;J<SolidsCount;++J)
            {
                const int32 Count=Read(),Indices=Read();
                if(Count<3||Count>1000000||Indices<3||Indices%3||Indices>3000000)return false;
                Models.Add({Count,Indices,int32(Cursor)});
                Cursor+=int64(Count)*sizeof(FPoint)+int64(Indices)*4;
                if(Cursor>Bytes.Num())return false;
                const auto* Ids=reinterpret_cast<const uint32*>(Bytes.GetData()+Cursor-Indices*4);
                for(int32 A=0;A<Indices;++A)if(Ids[A]>=uint32(Count))return false;
            }
            int32 Entrances=0;
            for(int32 J=0;J<BlocksCount;++J)
            {
                FTile Tile;
                Tile.Kind=Read();Tile.X=Read();Tile.Y=Read();Tile.Count=Read();Tile.Offset=int32(Cursor);
                if(Tile.Count<=0||Tile.Count>200000||
                    (Tile.Kind!=10&&Tile.Kind!=12&&Tile.Kind!=14&&Tile.Kind!=15&&
                     Tile.Kind!=IslandRooms::Solid&&Tile.Kind!=IslandRooms::Close))return false;
                if(Tile.Kind==12)
                {
                    if(Tile.Count<2)return false;
                    ++Entrances;
                }
                Cursor+=int64(Tile.Count)*sizeof(FRecord);
                if(Cursor>Bytes.Num())return false;
                auto* Entries=reinterpret_cast<FRecord*>(Bytes.GetData()+Tile.Offset);
                for(int32 K=0;K<Tile.Count;++K)
                {
                    auto& Item=Entries[K];
                    if(Item.Model<0||Item.Model>=SolidsCount||Item.Finish<0||Item.Finish>IslandRooms::SurfaceLast||
                       Item.Finish==32||Item.Finish==31)return false;
                    Item.Model+=First;
                }
                Tiles.Add(MoveTemp(Tile));
            }
            if(Entrances!=Lots||Cursor!=Bytes.Num())return false;
            UE_LOG(LogTemp,Display,TEXT("BOROUGH survey=%u lots=%d doors=%d duties=%d"),Survey,Lots,Entrances,Positions);
        }
    }
}
