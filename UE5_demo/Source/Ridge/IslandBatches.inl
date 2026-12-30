// Once all indexed replacement layers have been applied, combine only pages that
// share the exact same streaming cutoffs and collision policy. No copy of vertex data.
if(Tide)
{
    TMap<FIntVector,int32> LastTile;
    TArray<FTile> Kept;
    TArray<int32> Work;
    Kept.Reserve(Tiles.Num());
    Work.Reserve(Tiles.Num());
    for(auto& Tile:Tiles)
    {
        const int32 Kind=Tile.Kind;
        if(FabricVersion==IslandRooms::Version && (Kind==13||Kind==16))
        {
            // Skip an old set only if every single one of its pieces has been replaced.
            const auto* Items=reinterpret_cast<const FRecord*>(Bytes.GetData()+Tile.Offset);
            int32 J=0;
            while(J<Tile.Count&&Items[J].Model==-1000)++J;
            if(J==Tile.Count)continue;
        }
        // Keep every moving leaf and every height-gated interior on its original page.
        if(Kind!=1&&Kind!=3&&Kind!=10&&Kind!=11)
        {
            Work.Add(0);
            Kept.Add(MoveTemp(Tile));
            continue;
        }
        const auto* Records=reinterpret_cast<const FRecord*>(Bytes.GetData()+Tile.Offset);
        int32 Vertices=0;
        for(int32 J=0;J<Tile.Count&&Vertices<48000;++J)
            if(Models.IsValidIndex(Records[J].Model))Vertices+=Models[Records[J].Model].Count;
        // The distant layers share their material pipeline with nearby props.
        // If their band is lost here, a sealed skyline shell covers a real door.
        const int32 Band=Kind+(Tile.Deep?100:0)+(Tile.ParkedHull?200:0)+
            (Tile.FarBuilding?400:0)+(Tile.FarForest?800:0);
        const FIntVector Key(Tile.X,Tile.Y,Band);
        const int32* Prev=LastTile.Find(Key);
        if(Prev&&Vertices+Work[*Prev]<=48000)
        {
            Work[*Prev]+=Vertices;
            Kept[*Prev].Slices.Emplace(Tile.Offset,Tile.Count);
        }
        else
        {
            LastTile.Add(Key,Kept.Num());
            Work.Add(Vertices);
            Kept.Add(MoveTemp(Tile));
        }
    }
    UE_LOG(LogTemp,Display,TEXT("UNION shared pages %d -> %d"),Tiles.Num(),Kept.Num());
    Tiles=MoveTemp(Kept);
}
