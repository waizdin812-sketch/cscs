// Route.bin remains the immutable traffic survey. Apply pedestrian-only
// changes to this sortie after loading both grids (the tour has neither).
{
    constexpr int32 GridCells=4096*4096;
    if(Cost.IsValid()&&Cost->Num()==GridCells&&Roof.Num()==GridCells&&
        Island->LaneEdit.Num()==GridCells&&Island->RoofEdit.Num()==GridCells)
    {
        for(int32 Cell=0;Cell<GridCells;++Cell)
        {
            const uint8 Weight=Island->LaneEdit[Cell];
            const uint8 Covered=Island->RoofEdit[Cell];
            if(Weight!=255)(*Cost)[Cell]=Weight;
            if(Covered!=255)Roof[Cell]=Covered;
        }
        Blocks.RemoveAll([&](const FMapBlock& Footprint)
        {
            const int32 U=FMath::FloorToInt32(Footprint.Center.X*.01)+1024;
            const int32 V=FMath::FloorToInt32(Footprint.Center.Y*.01)+1024;
            return uint32(U)<4096&&uint32(V)<4096&&Island->LotClearance[U+4096*V];
        });
        for(const auto& Plan:Island->NewFootprints)
        {
            auto& Footprint=Blocks.AddDefaulted_GetRef();
            Footprint.Height=FMath::Max(1,(Plan.Height+50)/100);
            for(int32 J=0;J<8;J+=2)
            {
                Footprint.Outline.Emplace(Plan.XY[J],Plan.XY[J+1]);
                Footprint.Center+=Footprint.Outline.Last()*.25;
            }
            Footprint.Radius=(Footprint.Outline[0]-Footprint.Center).Size();
            Footprint.Indices={0,1,2,0,2,3};
        }
        UE_LOG(LogTemp,Display,TEXT("ISLAND pedestrian survey applied, outlines=%d"),Island->NewFootprints.Num());
    }
    Island->LaneEdit.Empty();
    Island->RoofEdit.Empty();
    Island->NewFootprints.Empty();
}
