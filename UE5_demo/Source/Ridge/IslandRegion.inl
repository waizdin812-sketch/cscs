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
    if(Size<Heights*2+4*Cells||Size>704*1024*1024||Size>MAX_int32-Bytes.Num())return false;
    Raw.SetNumUninitialized(Size);
    if(!FCompression::UncompressMemory(NAME_Zlib,Raw.GetData(),Size,Packed.GetData()+8,Packed.Num()-8)||
        FCrc::MemCrc32(Raw.GetData(),Size)!=Check)return false;
    Packed.Empty();
    FScan Scan{Raw};
    const int32 Version=Scan.Next();
    if((Version<16001||Version>16012)||uint32(Scan.Next())!=FCrc::MemCrc32(DistrictData.GetData(),DistrictData.Num())||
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
    // Furniture adjustments belong to this exact revision of the island.
    // Do not reuse them on another island bake. One dresser is composed
    // of pieces shared with Classic so those moves address instances only.
    struct FFixture
    {
        int32 Record,Model;
        float Horizontal;
    };
    TMap<int32,TArray<FFixture>> Dressing;
    const FString Aisles=Isles::Root()/TEXT("Clearances.bin");
    if(FPaths::FileExists(Aisles))
    {
        TArray<uint8> LayoutData;
        if(!Isles::Inflate(Aisles,LayoutData,4*1024*1024))return false;
        FScan Moves{LayoutData};
        if(Moves.Next()!=1)return false;
        const uint32 ExpectedSurvey=uint32(Moves.Next());
        const int32 Edits=Moves.Next(),Separate=Moves.Next();
        if(Edits<0||Separate<0||16LL+24LL*Edits+16LL*Separate!=LayoutData.Num())return false;
        if(ExpectedSurvey==Check)
        {
            for(int32 I=0;I<Edits;++I)
            {
                const int32 ModelId=Moves.Next(),ExpectedCount=Moves.Next(),Begin=Moves.Next(),End=Moves.Next();
                const int32 Ratio=Moves.Next(),DeltaMM=Moves.Next();
                if(!AddModels.IsValidIndex(ModelId)||ExpectedCount!=AddModels[ModelId].Count||
                    Begin<0||Begin>=End||End>ExpectedCount||Ratio<750||Ratio>1100||DeltaMM< -2000||DeltaMM>2000)return false;
                FPoint* Points=reinterpret_cast<FPoint*>(Raw.GetData()+ArtAt+(AddModels[ModelId].Offset-Bytes.Num()));
                for(int32 K=Begin;K<End;++K)Points[K].X=(Points[K].X*float(Ratio)+float(DeltaMM))*.001f;
            }
            for(int32 I=0;I<Separate;++I)
            {
                const int32 J=Moves.Next(),Row=Moves.Next(),ModelId=Moves.Next(),DeltaMM=Moves.Next();
                if(J<0||J>=CountPages||Row<0||!AddModels.IsValidIndex(ModelId)||DeltaMM< -2000||DeltaMM>2000)return false;
                Dressing.FindOrAdd(J).Add(FFixture{Row,ModelId,.001f*float(DeltaMM)});
            }
            UE_LOG(LogTemp,Display,TEXT("ISLAND furniture rows=%d pieces=%d"),Edits,Separate);
        }
        else UE_LOG(LogTemp,Warning,TEXT("ISLAND survey changed, skipped old furniture adjustments"));
    }
    // Each verge light has a plinth, a lantern and two close-range
    // details. Resolve the entire sorted list before writing any pivot.
    // A missing or obsolete list leaves the previous street kit intact.
    const FString PostFile=Isles::Root()/TEXT("VergePosts.bin");
    if(FPaths::FileExists(PostFile))
    {
        auto MoveLampPosts=[&]() -> bool
        {
            TArray<uint8> PostData;
            if(!Isles::Inflate(PostFile,PostData,1024*1024))return false;
            FScan Placements{PostData};
            if(Placements.Next()!=18301||uint32(Placements.Next())!=Check)return false;
            const int32 Parts=Placements.Next();
            if(Parts<0||Parts%4!=0||12LL+24LL*Parts!=PostData.Num())return false;
            struct FPostPart
            {
                FRecord* Record;
                FVector3f Delta;
            };
            TArray<FPostPart> Edits;
            Edits.Reserve(Parts);
            FScan Blocks{Raw};
            Blocks.At=Scan.At;
            int32 CurrentPage=-1,PriorSlot=-1,RecordsAt=0,Items=0,Type=0,Layout=0;
            for(int32 PartIndex=0;PartIndex<Parts;++PartIndex)
            {
                const int32 Group=Placements.Next(),Slot=Placements.Next(),Expected=Placements.Next();
                const int32 Dx=Placements.Next(),Dy=Placements.Next(),Dz=Placements.Next();
                if(Group<0||Group<CurrentPage||Group>=CountPages||!AddModels.IsValidIndex(Expected)||
                   !FMath::IsWithinInclusive(Dx,-26000,26000)||!FMath::IsWithinInclusive(Dy,-26000,26000)||
                   !FMath::IsWithinInclusive(Dz,-2600,2600))return false;
                while(CurrentPage<Group)
                {
                    Type=Blocks.Next();
                    if(!Blocks.Take(8))return false;
                    Layout=Blocks.Next();
                    Items=Blocks.Next();
                    RecordsAt=Blocks.At;
                    if(Items<1||Items>200000||!Blocks.Take(int64(Items)*sizeof(FRecord)))return false;
                    PriorSlot=-1;
                    ++CurrentPage;
                }
                if(Layout!=0||(Type!=1&&Type!=3)||Slot<=PriorSlot||Slot>=Items)return false;
                FRecord* TargetPost=reinterpret_cast<FRecord*>(Raw.GetData()+RecordsAt)+Slot;
                if(TargetPost->Model!=Expected||TargetPost->Scale>=0.f||
                   (TargetPost->Finish!=66&&TargetPost->Finish!=68&&TargetPost->Finish!=69))return false;
                Edits.Add(FPostPart{TargetPost,FVector3f(float(Dx),float(Dy),float(Dz))*.001f});
                PriorSlot=Slot;
            }
            for(const FPostPart& Edit:Edits)
            {
                Edit.Record->V[3]+=Edit.Delta.X;
                Edit.Record->V[11]+=Edit.Delta.Y;
                Edit.Record->V[7]+=Edit.Delta.Z;
            }
            UE_LOG(LogTemp,Display,TEXT("ISLAND roadside lights relocated=%d"),Parts/4);
            return true;
        };
        if(!MoveLampPosts())UE_LOG(LogTemp,Warning,TEXT("ISLAND ignored unmatched street light survey"));
    }
    for(int32 J=0;J<CountPages;++J)
    {
        FTile Page;
        Page.Kind=Scan.Next();Page.X=Scan.Next();Page.Y=Scan.Next();
        if(Version>=16003&&Page.Kind>=100){Page.Deep=true;Page.Kind-=100;}
        const bool Vehicle=Version>=16003&&Page.Kind==80&&!Page.Deep;
        if(Version>=16007&&Page.Kind==22&&!Page.Deep)
        {
            Page.Kind=11;
            Page.FarBuilding=true;
        }
        if(Version>=16008&&Page.Kind==23&&!Page.Deep)
        {
            Page.Kind=11;
            Page.FarForest=true;
        }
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
        Page.WardGate=Version>=16006&&Page.Kind==12&&!Page.Deep&&Page.Count>1&&Page.Count<32;
        if(Extended<0||Extended>7||Page.Count<=0||Page.Count>200000||
            (!Vehicle&&!Skyline160&&!Page.WardGate&&Page.Kind!=1&&Page.Kind!=2&&Page.Kind!=3&&Page.Kind!=5&&Page.Kind!=6&&Page.Kind!=10&&
             Page.Kind!=11&&Page.Kind!=14&&Page.Kind!=15)||!Scan.Take(88LL*Page.Count))return false;
        if(Extended&&!(Extended&LayoutMask))continue;
        auto* Records=reinterpret_cast<FRecord*>(Raw.GetData()+Offset);
        if(const auto* Moved=Dressing.Find(J))
        {
            for(const FFixture& Fixture:*Moved)
            {
                if(Extended!=1||Fixture.Record>=Page.Count||Records[Fixture.Record].Model!=Fixture.Model)return false;
                FRecord& Part=Records[Fixture.Record];
                Part.V[3]+=Part.V[0]*Fixture.Horizontal;
                Part.V[11]+=Part.V[8]*Fixture.Horizontal;
            }
        }
        for(int32 K=0;K<Page.Count;++K)
        {
            FRecord& R=Records[K];
            if(Page.WardGate&&(R.Model<0||R.Scale>=0.f||(K==0&&R.Finish!=32)))return false;
            if(Page.ParkedHull&&(R.Finish!=32||R.Model<0))return false;
            if((Skyline160||Page.FarBuilding||Page.FarForest)&&(R.Scale>=0.f||R.Model<0))return false;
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
            if(Page.X<0||Page.X>(Version>=16012?39:(Version>=16011?33:31))||VehicleModels.Contains(Page.X))return false;
            VehicleModels.Add(Page.X,MoveTemp(Page));
        }
        else AddPages.Add(MoveTemp(Page));
    }
    TArray<FBreach> Alcoves;
    if(Version>=16006)
    {
        const int32 BreachCount=Scan.Next();
        if(BreachCount<0||BreachCount>16||!Scan.Take(24LL*BreachCount))return false;
        const int32 BeginAt=Scan.At-24*BreachCount;
        for(int32 J=0;J<BreachCount;++J)
        {
            int32 Cm[6];
            FMemory::Memcpy(Cm,Raw.GetData()+BeginAt+J*24,24);
            const FVector Lip(Cm[0],Cm[1],Cm[2]),Recess(Cm[3],Cm[4],Cm[5]);
            if(Lip.Z<100||Lip.Z>2600||!FBox(FVector(43000,179000,100),FVector(54600,190600,2600)).IsInside(Lip)||
               FVector::DistSquared(Lip,Recess)>810000.||FMath::Abs(Recess.Z-Lip.Z)>125.)return false;
            Alcoves.Add({Lip,Recess});
        }
    }
    TArray<FIslandRotor> NewMachinery;
    FTransform NewWheelBase=FTransform::Identity;
    uint32 WheelParts=0;
    if(Version>=16009)
    {
        const int32 Units=Scan.Next();
        if(Units<=0||Units>512||!Scan.Take(40LL*Units))return false;
        const int32 StartAt=Scan.At-40*Units;
        for(int32 J=0;J<Units;++J)
        {
            int32 Data[10];
            FMemory::Memcpy(Data,Raw.GetData()+StartAt+J*40,40);
            if(Data[0]<17||!VehicleModels.Contains(Data[0])||Data[1]<0||Data[1]>(Version>=16012?10:(Version>=16011?8:(Version>=16010?6:4)))||
               ((Data[1]==7||Data[1]==8)&&(Data[0]!=32+Data[1]-7||Data[6]!=0||Data[9]!=0))||
               (Data[1]>=9&&(Data[6]!=0||Data[7]!=1000||Data[8]!=817||Data[9]%3000!=0))||
               (Data[1]==9&&(Data[0]!=34||Data[9]!=0))||
               (Data[1]==10&&(Data[0]<35||Data[0]>38))||
               (Data[1]<7&&Data[0]>31&&!(Version>=16012&&Data[1]==2&&Data[0]==39))||
               (Data[1]==5&&(Data[0]<22||Data[0]>27||Data[8]!=422))||
               (Data[1]==6&&(Data[0]<28||Data[0]>31||Data[8]!=169))||
               Data[2]<-102400||Data[2]>307200||Data[3]<-102400||Data[3]>307200||
               Data[4]<-10000||Data[4]>40000||Data[5]<0||Data[5]>=36000||
               Data[6]<-500000||Data[6]>500000||Data[7]<50||Data[7]>8000||
               Data[8]<10||Data[8]>2000||Data[9]<0||Data[9]>=36000)return false;
            auto& Unit=NewMachinery.AddDefaulted_GetRef();
            Unit.Model=Data[0];
            Unit.Mode=Data[1];
            Unit.Pivot=FVector(Data[2],Data[3],Data[4]);
            Unit.Mount=FRotator(0.,Data[5]*.01,0.).Quaternion();
            Unit.Rpm=float(Data[6])*.001f;
            Unit.Scale=float(Data[7])*.001f;
            Unit.ReachSquared=FMath::Square(Data[8]*100.);
            Unit.Angle=Data[9]*.01;
            if(Unit.Mode>=9)
            {
                const uint32 PartBit=1u<<(Unit.Mode==9?CoastWheel::Seats:Data[9]/3000);
                const FTransform Attachment(Unit.Mount,Unit.Pivot);
                if((WheelParts&PartBit)!=0||(WheelParts&&!NewWheelBase.Equals(Attachment)))return false;
                WheelParts|=PartBit;
                NewWheelBase=Attachment;
            }
        }
    }
    if(Version>=16012&&WheelParts!=(1u<<(CoastWheel::Seats+1))-1u)return false;
    if(Scan.At!=Size)return false;
    CoastRail::FLine RailData,BusData;
    CoastAir::FSchedule Timetable;
    if(VehicleModels.Contains(10))
    {
        for(int32 J=10;J<=14;++J)if(!VehicleModels.Contains(J))return false;
        if(VehicleModels.Contains(15)!=VehicleModels.Contains(16))return false;
        if(!Timetable.Load(Root,Check))return false;
    }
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
    Breaches=MoveTemp(Alcoves);
    RegionSurvey=LayoutMask;
    ReadDisplays(Root);
    Metro=MoveTemp(RailData);
    Flight=MoveTemp(Timetable);
    BusLine=MoveTemp(BusData);
    RollingStock=MoveTemp(VehicleModels);
    Machinery=MoveTemp(NewMachinery);
    WheelBase=NewWheelBase;
    HasWheel=WheelParts!=0;
    WheelSeat=INDEX_NONE;
    WheelFinish=0.;
    for(int32 Offset:Retire)reinterpret_cast<FRecord*>(Bytes.GetData()+Offset)->Model=-1000;
    UE_LOG(LogTemp,Display,TEXT("ISLAND matched street survey=%d retired components=%d"),LayoutMask,Retire.Num());
    const auto* Delta=reinterpret_cast<const int16*>(Raw.GetData()+HeightAt);
    auto* Grid=reinterpret_cast<float*>(Bytes.GetData()+16);
    for(int32 J=0;J<Heights;++J)Grid[J]+=.01f*Delta[J];
    int32 Sculpted=0,ReplantedGroundCover=0,RetiredCliffPlants=0;
    for(const FTile& Page:Tiles)
    {
        if(Page.Kind!=1&&Page.Kind!=4&&Page.Kind!=5&&Page.Kind!=6&&Page.Kind!=7)continue;
        auto* Items=reinterpret_cast<FRecord*>(Bytes.GetData()+Page.Offset);
        for(int32 K=0;K<Page.Count;++K)
        {
            auto& R=Items[K];
            // The short-range layer also stores the old tuft and brush
            // survey. Moving just the forest left their roots above cuts.
            // Preserve offsets in pots, raised tree pits and interior art.
            if(Page.Kind==1&&R.Model!=-3&&R.Model!=-5)continue;
            if(R.Model<0)
            {
                if(R.Model==-1000)continue;
                const float RootX=R.V[3],RootY=R.V[11];
                R.V[7]+=ChangeAt(Delta,RootX,RootY);
                if(Page.Kind==1||Page.Kind==4||Page.Kind==7)
                {
                    const float SoilHeight=Elevation(RootX,RootY);
                    const float RootGap=R.V[7]-SoilHeight;
                    if(Page.Kind==1||Page.Kind==4||RootGap<=.08f)
                    {
                        const float BankDX=Elevation(RootX+.75f,RootY)-Elevation(RootX-.75f,RootY);
                        const float BankDY=Elevation(RootX,RootY+.75f)-Elevation(RootX,RootY-.75f);
                        const float Limit=Page.Kind==4?1.78f:1.38f;
                        if(SoilHeight<.18f||BankDX*BankDX+BankDY*BankDY>Limit*Limit)
                        {
                            R.Model=-1000;
                            ++RetiredCliffPlants;
                            continue;
                        }
                        const float CoverDepth=Page.Kind==4?.195f:.034f;
                        R.V[7]=FMath::Min(SoilHeight-CoverDepth,R.V[7]);
                        ++ReplantedGroundCover;
                    }
                }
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
    UE_LOG(LogTemp,Display,TEXT("ISLAND vegetation grounded=%d cliff culled=%d"),
        ReplantedGroundCover,RetiredCliffPlants);
    UE_LOG(LogTemp,Display,TEXT("ISLAND lots=%d edited terrain vertices=%d models=%d pages=%d masks=%d"),
        Outlines,Sculpted,CountModels,AddPages.Num(),ReplacedFaces.Num());
    Bytes.Append(Raw.GetData()+ArtAt,Raw.Num()-ArtAt);
    Models.Append(AddModels);
    Tiles.Append(MoveTemp(AddPages));
    return true;
}
