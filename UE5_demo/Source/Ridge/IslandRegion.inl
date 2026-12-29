// Loose island extension. Store offsets, never pointers into Bytes. A missing
// or incompatible extension leaves the original district intact.
namespace IslandSurfaces
{
    constexpr int32 Cells=4096*4096;
    constexpr int32 Heights=2049*2049;
    constexpr int32 PlantBase=2000;
    constexpr int32 SpeciesLimit=32;

    struct FScan
    {
        const TArray<uint8>& Data;
        int32 At=0;
        bool Take(int64 Size)
        {
            if(Size<0||Size>Data.Num()-At)return false;
            At+=int32(Size);
            return true;
        }
        int32 Next()
        {
            int32 Value=-1;
            if(Take(4))FMemory::Memcpy(&Value,Data.GetData()+At-4,4);
            return Value;
        }
    };

    static float ChangeAt(const int16* D,float X,float Y)
    {
        const float U=FMath::Clamp((X+1024.f)*.5f,0.f,2047.999f);
        const float V=FMath::Clamp((Y+1024.f)*.5f,0.f,2047.999f);
        const int32 A=int32(U),B=int32(V),K=A+2049*B;
        return .01f*FMath::Lerp(FMath::Lerp(float(D[K]),float(D[K+1]),U-A),
            FMath::Lerp(float(D[K+2049]),float(D[K+2050]),U-A),V-B);
    }
}

bool ARidgeIsland::LoadRegion(const FString& Root)
{
    using namespace IslandSurfaces;
    TArray<uint8> Packed,Raw;
    if(!FFileHelper::LoadFileToArray(Packed,*(Root/TEXT("Weathered/Island.rdg")))||Packed.Num()<9)return false;
    if(Packed.Num()==16)
    {
        FScan Parts{Packed};
        if(Parts.Next()!=-16001)return false;
        const int32 TotalBytes=Parts.Next();
        const uint32 ExpectedCrc=uint32(Parts.Next());
        const int32 Files=Parts.Next();
        if(TotalBytes<=16||TotalBytes>=384*1024*1024||Files<2||Files>32)return false;
        Packed.Reset(TotalBytes);
        for(int32 J=0;J<Files;++J)
        {
            const FString Piece=Root/FString::Printf(TEXT("Weathered/Island.%02d.rdg"),J);
            TArray<uint8> Buffer;
            if(!FFileHelper::LoadFileToArray(Buffer,*Piece)||Buffer.IsEmpty()||
                Buffer.Num()>=50000000||Buffer.Num()>TotalBytes-Packed.Num())return false;
            Packed.Append(Buffer);
        }
        if(Packed.Num()!=TotalBytes||FCrc::MemCrc32(Packed.GetData(),TotalBytes)!=ExpectedCrc)return false;
        UE_LOG(LogTemp,Display,TEXT("ISLAND joined %d pieces (%d bytes)"),Files,TotalBytes);
    }
    FScan Header{Packed};
    const int32 Size=Header.Next();
    const uint32 Check=uint32(Header.Next());
    if(Size<Heights*2+4*Cells||Size>512*1024*1024||Size>MAX_int32-Bytes.Num())return false;
    Raw.SetNumUninitialized(Size);
    if(!FCompression::UncompressMemory(NAME_Zlib,Raw.GetData(),Size,Packed.GetData()+8,Packed.Num()-8)||
        FCrc::MemCrc32(Raw.GetData(),Size)!=Check)return false;
    Packed.Empty();
    FScan Scan{Raw};
    const int32 Version=Scan.Next();
    if((Version<16001||Version>16005)||uint32(Scan.Next())!=FCrc::MemCrc32(DistrictData.GetData(),DistrictData.Num())||
        uint32(Scan.Next())!=FCrc::MemCrc32(Bytes.GetData()+16,Heights*4))return false;

    TMap<int32,TArray<uint8>> Cuts;
    FScan District{DistrictData};
    const int32 Masks=Scan.Next();
    if(Masks<0||Masks>512)return false;
    int32 Batch=-1,TriCount=0;
    for(int32 J=0;J<Masks;++J)
    {
        const int32 Which=Scan.Next(),Count=Scan.Next(),Span=Scan.Next();
        if(Which<=Batch||Which>=512||Count<=0||Count>10000000||Span!=(Count+7)/8)return false;
        while(Batch<Which)
        {
            District.Next();
            const int32 V=District.Next(),I=District.Next();
            if(V<=0||I<=0||I%3||!District.Take(44LL*V+4LL*I))return false;
            TriCount=I/3;
            ++Batch;
        }
        const int32 Start=Scan.At;
        if(TriCount!=Count||!Scan.Take((Span+3)&~3))return false;
        Cuts.Add(Which).Append(Raw.GetData()+Start,Span);
    }

    // Reuse the exact lots and the door heights of this sortie. A change to
    // either street plan disables only the matching house replacements.
    TArray<int32> Retire;
    int32 LayoutMask=FabricVersion==IslandRooms::Version?1:0;
    if(Version>=16002)
    {
        LayoutMask=0;
        for(int32 Layout:{1,2,4})
        {
            const uint32 Expected=uint32(Scan.Next());
            const int32 Revisions=Scan.Next();
            if(Revisions<0||Revisions>100000||int64(Scan.At)+16LL*Revisions>Size)return false;
            if(Expected!=FabricChecksum||LayoutMask)
            {
                Scan.Take(16LL*Revisions);
                continue;
            }
            LayoutMask=Layout;
            Retire.Reserve(Revisions);
            for(int32 J=0;J<Revisions;++J)
            {
                const int32 Group=Scan.Next(),Entry=Scan.Next(),Shape=Scan.Next(),Finish=Scan.Next();
                if(!Tiles.IsValidIndex(Group)||Entry<0||Entry>=Tiles[Group].Count||Tiles[Group].Kind==9)return false;
                const int32 Offset=Tiles[Group].Offset+Entry*int32(sizeof(FRecord));
                const auto* Source=reinterpret_cast<const FRecord*>(Bytes.GetData()+Offset);
                if(Source->Model!=Shape||Source->Finish!=Finish)return false;
                Retire.Add(Offset);
            }
        }
    }
    const int32 HeightAt=Scan.At;
    if(!Scan.Take(Heights*2+2))return false;
    const int32 GridAt=Scan.At;
    if(!Scan.Take(4*Cells))return false;
    const int32 Outlines=Scan.Next();
    const int32 ShapesAt=Scan.At;
    static_assert(sizeof(FSiteFootprint)==36);
    if(Outlines<0||Outlines>20000||!Scan.Take(36LL*Outlines))return false;
    const int32 CountModels=Scan.Next(),CountPages=Scan.Next();
    if(CountModels<1||CountModels>50000||CountPages<1||CountPages>50000)return false;
    const int32 ArtAt=Scan.At;
    const int32 First=Models.Num();
    TArray<FModel> AddModels;
    TArray<FTile> AddPages;
    TMap<int32,FTile> VehicleModels;
    AddModels.Reserve(CountModels);
    AddPages.Reserve(CountPages);
    for(int32 J=0;J<CountModels;++J)
    {
        const int32 V=Scan.Next(),I=Scan.Next();
        const int32 Offset=Bytes.Num()+(Scan.At-ArtAt);
        if(V<3||V>1500000||I<3||I%3||I>4500000||!Scan.Take(44LL*V+4LL*I))return false;
        const auto* Ids=reinterpret_cast<const uint32*>(Raw.GetData()+Scan.At-I*4);
        for(int32 K=0;K<I;++K)if(Ids[K]>=uint32(V))return false;
        AddModels.Add({V,I,Offset});
    }
    for(int32 J=0;J<CountPages;++J)
    {
        FTile Page;
        Page.Kind=Scan.Next();Page.X=Scan.Next();Page.Y=Scan.Next();
        if(Version>=16003&&Page.Kind>=100){Page.Deep=true;Page.Kind-=100;}
        const bool Vehicle=Version>=16003&&Page.Kind==80&&!Page.Deep;
        // Same loading distance and blocking response as a building. Keep
        // the body in its own component for pedestrian floor queries.
        if(Version>=16004&&Page.Kind==21&&!Page.Deep)
        {
            Page.Kind=10;
            Page.ParkedHull=true;
        }
        const int32 Extended=Scan.Next();
        Page.Count=Scan.Next();
        Page.Offset=Bytes.Num()+(Scan.At-ArtAt);
        const int32 Offset=Scan.At;
        // Tall silhouettes share the base island's distance band. Their
        // ground-level skirts stay in the ordinary collision pages.
        const bool Skyline160=Version>=16005&&Page.Kind==0&&!Page.Deep;
        if(Extended<0||Extended>7||Page.Count<=0||Page.Count>200000||
            (!Vehicle&&!Skyline160&&Page.Kind!=1&&Page.Kind!=2&&Page.Kind!=3&&Page.Kind!=5&&Page.Kind!=6&&Page.Kind!=10&&
             Page.Kind!=11&&Page.Kind!=14&&Page.Kind!=15)||!Scan.Take(88LL*Page.Count))return false;
        if(Extended&&!(Extended&LayoutMask))continue;
        auto* Records=reinterpret_cast<FRecord*>(Raw.GetData()+Offset);
        for(int32 K=0;K<Page.Count;++K)
        {
            FRecord& R=Records[K];
            if(Page.ParkedHull&&(R.Finish!=32||R.Model<0))return false;
            if(Skyline160&&(R.Scale>0.f||R.Model<0))return false;
            // Both near and distant shoreline tiles store the finished height.
            // They are appended after the original survey has been sculpted.
            if((Page.Kind==5||Page.Kind==6)&&(Page.Deep||R.Finish!=16||R.Model<0||
                (Page.Kind==5)!=(R.Scale>0.f)))return false;
            if(R.Model< -SpeciesLimit||R.Model>=CountModels||R.Finish<0||R.Finish>IslandSurfaces::Last)return false;
            R.Model+=R.Model>=0?First:-PlantBase;
            if(FabricVersion!=IslandRooms::Version)
            {
                if(R.Finish==33)R.Finish=6;
                if(R.Finish==36)R.Finish=27;
                if(R.Finish==38)R.Finish=22;
            }
        }
        if(Vehicle)
        {
            if(Page.X<0||Page.X>31||VehicleModels.Contains(Page.X))return false;
            VehicleModels.Add(Page.X,MoveTemp(Page));
        }
        else AddPages.Add(MoveTemp(Page));
    }
    if(Scan.At!=Size)return false;
    CoastRail::FLine RailData,BusData;
    if(Version>=16003)
    {
        for(int32 J=0;J<6;++J)if(!VehicleModels.Contains(J))return false;
        if(!ReadRail(Root,Check,RailData))return false;
    }
    if(Version>=16004)
    {
        for(int32 J=6;J<=9;++J)if(!VehicleModels.Contains(J))return false;
        BusData.Busway=true;
        if(!ReadRail(Root,Check,BusData))return false;
    }
    TArray<uint8> Letters;
    if(!FFileHelper::LoadFileToArray(Letters,*(Root/TEXT("Weathered/Wayfinding.png"))))return false;
    auto* Texture=FImageUtils::ImportBufferAsTexture2D(Letters);
    auto* Master=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Lanwan/M_LanScan.M_LanScan"));
    if(!Texture||!Master)return false;
    CampusLetters=UMaterialInstanceDynamic::Create(Master,this);
    CampusLetters->SetTextureParameterValue(TEXT("Albedo"),Texture);

    // All inputs are now validated. The base survey and its collision remain
    // a single mesh at every LOD, including the translated western tiles.
    LaneEdit.Append(Raw.GetData()+GridAt,Cells);
    RoofEdit.Append(Raw.GetData()+GridAt+Cells,Cells);
    const uint8* Clearing=Raw.GetData()+GridAt+2*Cells;
    LotClearance.Init(false,Cells);
    for(int32 J=0;J<Cells;++J)if(Clearing[J])LotClearance[J]=true;
    GroundCover.Append(Raw.GetData()+GridAt+3*Cells,Cells);
    NewFootprints.SetNumUninitialized(Outlines);
    if(Outlines)FMemory::Memcpy(NewFootprints.GetData(),Raw.GetData()+ShapesAt,36*Outlines);
    ReplacedFaces=MoveTemp(Cuts);
    RegionCheck=Check;
    RegionSurvey=LayoutMask;
    ReadDisplays(Root);
    Metro=MoveTemp(RailData);
    BusLine=MoveTemp(BusData);
    RollingStock=MoveTemp(VehicleModels);
    for(int32 Offset:Retire)reinterpret_cast<FRecord*>(Bytes.GetData()+Offset)->Model=-1000;
    UE_LOG(LogTemp,Display,TEXT("ISLAND matched street survey=%d retired components=%d"),LayoutMask,Retire.Num());
    const auto* Delta=reinterpret_cast<const int16*>(Raw.GetData()+HeightAt);
    auto* Grid=reinterpret_cast<float*>(Bytes.GetData()+16);
    for(int32 J=0;J<Heights;++J)Grid[J]+=.01f*Delta[J];
    int32 Sculpted=0;
    for(const FTile& Page:Tiles)
    {
        if(Page.Kind!=4&&Page.Kind!=5&&Page.Kind!=6&&Page.Kind!=7)continue;
        auto* Items=reinterpret_cast<FRecord*>(Bytes.GetData()+Page.Offset);
        for(int32 K=0;K<Page.Count;++K)
        {
            auto& R=Items[K];
            if(R.Model<0)
            {
                R.V[7]+=ChangeAt(Delta,R.V[3],R.V[11]);
                continue;
            }
            if(R.Finish!=16||!Models.IsValidIndex(R.Model))continue;
            const FModel& Model=Models[R.Model];
            auto* Verts=reinterpret_cast<FPoint*>(Bytes.GetData()+Model.Offset);
            for(int32 J=0;J<Model.Count;++J)
            {
                FPoint& P=Verts[J];
                const float X=P.X+R.V[3],Y=P.Z+R.V[11];
                const float Lift=ChangeAt(Delta,X,Y);
                const float Dx=ChangeAt(Delta,X+2.f,Y)-ChangeAt(Delta,X-2.f,Y);
                const float Dy=ChangeAt(Delta,X,Y+2.f)-ChangeAt(Delta,X,Y-2.f);
                if(Lift==0.f&&Dx==0.f&&Dy==0.f)continue;
                P.Y+=Lift;
                const FVector3f N=FVector3f(P.NX-.25f*Dx*P.NY,P.NY,P.NZ-.25f*Dy*P.NY).GetSafeNormal();
                P.NX=N.X;P.NY=N.Y;P.NZ=N.Z;
                ++Sculpted;
            }
        }
    }
    UE_LOG(LogTemp,Display,TEXT("ISLAND lots=%d edited terrain vertices=%d models=%d pages=%d masks=%d"),
        Outlines,Sculpted,CountModels,AddPages.Num(),ReplacedFaces.Num());
    Bytes.Append(Raw.GetData()+ArtAt,Raw.Num()-ArtAt);
    Models.Append(AddModels);
    Tiles.Append(MoveTemp(AddPages));
    return true;
}
