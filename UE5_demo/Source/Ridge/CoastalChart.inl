// Only replace the coast when both the relief and vector data are from
// this island build. Kind 2 is the surveyed inland road layer.
if(Island->RegionCheck)
{
    const auto ReadShoreSurvey=[&]() -> bool
    {
        TArray<uint8> Lines160,Pixels160;
        if(!FFileHelper::LoadFileToArray(Lines160,*(SiteRoot/TEXT("Weathered/Coast.rdg")))||
            Lines160.Num()<20||Lines160.Num()>=50000000)return false;
        FMemoryReader Survey160(Lines160);
        int32 Schema160=0,Number160=0;
        uint32 Source160=0,Image160=0,Curves160=0;
        Survey160<<Schema160<<Source160<<Image160<<Curves160<<Number160;
        if(Schema160!=16001||Source160!=Island->RegionCheck||Number160<1||Number160>8192||
            FCrc::MemCrc32(Lines160.GetData()+16,Lines160.Num()-16)!=Curves160)return false;
        decltype(Contours) Draft160;
        for(int32 Line160=0;Line160<Number160;++Line160)
        {
            if(Survey160.Tell()+8>Survey160.TotalSize())return false;
            int32 Kind160=0,Points160=0;
            Survey160<<Kind160<<Points160;
            if(Kind160<0||Kind160>4||Kind160==2||Points160<3||Points160>32768||
                Survey160.Tell()+4LL*Points160>Survey160.TotalSize())return false;
            FVector2D Prev160=FVector2D::ZeroVector;
            for(int32 Vertex160=0;Vertex160<Points160;++Vertex160)
            {
                uint16 U160=0,V160=0;
                Survey160<<U160<<V160;
                if(U160>16384||V160>16384)return false;
                if((Vertex160%32)==0)
                {
                    auto& Arc160=Draft160.AddDefaulted_GetRef();
                    Arc160.Kind=Kind160;
                    if(Vertex160){Arc160.Path.Add(Prev160);Arc160.Bounds+=Prev160;}
                }
                Prev160=FVector2D(U160*25.-102400.,V160*25.-102400.);
                Draft160.Last().Path.Add(Prev160);
                Draft160.Last().Bounds+=Prev160;
            }
        }
        if(Survey160.IsError()||Survey160.Tell()!=Survey160.TotalSize()||
            !FFileHelper::LoadFileToArray(Pixels160,*(SiteRoot/TEXT("Weathered/Coast.png")))||
            Pixels160.IsEmpty()||Pixels160.Num()>=50000000||
            FCrc::MemCrc32(Pixels160.GetData(),Pixels160.Num())!=Image160)return false;
        auto* NewTideChart=FImageUtils::ImportBufferAsTexture2D(Pixels160);
        if(!NewTideChart||NewTideChart->GetSizeX()!=4096||NewTideChart->GetSizeY()!=4096)return false;
        Island->CoastalRelief=NewTideChart;
        Contours.RemoveAll([](const auto& Arc160){return Arc160.Kind!=2;});
        Contours.Append(MoveTemp(Draft160));
        UE_LOG(LogTemp,Display,TEXT("ISLAND coastal relief loaded: %d surveyed lines"),Number160);
        return true;
    };
    ReadShoreSurvey();
}
