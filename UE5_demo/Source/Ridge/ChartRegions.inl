auto WeatherTitle=[&](FVector MetresAt)
{
    const auto Now=IslandClimate::At(MetresAt,World.Time,World.Seed);
    return FString::Printf(TEXT("  %s %d°"),Now.Description(),FMath::RoundToInt32(Now.Celsius));
};
if(Expanded)
{
    if(Overview)
    {
        // Place names in open water beside the relief, with a leader back
        // to the same weather observation point as the district view.
        for(int32 Key:{0,22,24,39,44,50,54,58,63,65})
        {
            if(Key>0&&!P.Island->Shores.Wards.IsValidIndex(Key-15))continue;
            const FVector Location=Key==0?FVector(2196.,872.,7.):P.Island->Shores.Wards[Key-15].Pin;
            V At=Project(V(Location)*100.);
            if(!Inside(At,10))continue;
            FString Title=Key==50?TEXT("西沙环礁"):Key==54?TEXT("东火山列岛"):
                Key==65?TEXT("隼湾军用机场"):Isles::Province(Key);
            if(MapFronts)Title+=WeatherTitle(Location);
            const Color Accent=Key==22?Color(.84,.95,1.):Key==24?Color(.94,.86,.52):Key==39?
                Color(.39,.86,1.):Key>=41?Color(.39,1.,.85):White;
            Disc(At,6.,Ink);Disc(At,3.,Accent);
            LabelAt(At,Title,Accent,true);
        }
    }
    else for(const auto& Ward:P.Island->Shores.Wards)
    {
        const int32 Key=DistrictStart+Ward.Key-15;
        const V At=Project(V(Ward.Pin)*100.);
        if(!Inside(At,10)||(Key==TargetDoor&&Navigating))continue;
        Disc(At,9.,Ink);Disc(At,6.,Key==Hover?Gold:Ice);Disc(At,2.5,Ink);
        FString Name=Detail&&!MapFronts&&!WardsWithLandmarkDoors.Contains(Ward.Key)?Ward.Landmark:Ward.Name;
        if(MapFronts)Name+=WeatherTitle(Ward.Pin);
        LabelAt(At,Name,Key==Hover?Gold:Ice,true);
    }
    for(const auto& Quay:Isles::Ports)
    {
        const V Pt=Project(V(Quay.Deck)*100.);
        if(!Inside(Pt,9.))continue;
        const Color Paint=Quay.Vehicle?Gold:SeaLine;
        Disc(Pt,Overview?5.:10.,Ink);
        if(Overview){Disc(Pt,2.8,Paint);continue;}
        Fill({Pt+V(-7,0),Pt+V(7,0),Pt+V(4,4),Pt+V(-4,4)},Paint);
        Stroke(Pt+V(-3,-3),Pt+V(3,-3),3.,Paint);
        LabelAt(Pt,Quay.Title,Paint);
    }
}
