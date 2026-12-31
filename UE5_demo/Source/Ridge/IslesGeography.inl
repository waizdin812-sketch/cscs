// Append after legacy hulls. Model numbers in an authored package are local.
// A package can therefore be rebuilt without invalidating the IDs of desks,
// entryways, transit or any other island.
bool ARidgeIsland::ReadCoastObjects(const FString& Asset)
{
    TArray<uint8> Raw;
    if(!Isles::Inflate(Isles::Root()/Asset,Raw,480*1024*1024))return false;
    const int32 Bank=CoastBanks.Num(),FirstModel=Models.Num();
    if(Bank>=192)return false;
    IslandSurfaces::FScan Scan{Raw};
    const int32 Parts=Scan.Next(),Pages=Scan.Next();
    if(Parts<1||Parts>600000||Pages<1||Pages>195000)return false;
    for(int32 Index=0;Index<Parts;++Index)
    {
        const int32 Vertices=Scan.Next(),Indices=Scan.Next();
        if(Vertices<3||Vertices>2500000||Indices<3||Indices>8000000||Indices%3!=0)return false;
        const int32 At=Scan.At;
        if(!Scan.Take(int64(Vertices)*sizeof(FPoint)+int64(Indices)*4))return false;
        const auto* Faces=reinterpret_cast<const uint32*>(Raw.GetData()+Scan.At-Indices*4);
        for(int32 J=0;J<Indices;++J)if(Faces[J]>=uint32(Vertices))return false;
        Models.Add({Vertices,Indices,At,Bank});
    }
    for(int32 Index=0;Index<Pages;++Index)
    {
        FTile Page;
        Page.Kind=Scan.Next();Page.X=Scan.Next();Page.Y=Scan.Next();
        const int32 Flags=Scan.Next();
        Page.FarBuilding=(Flags&1)!=0;
        Page.CoastDetail=uint8((Flags>>1)&7);
        Page.ParkedHull=(Flags&16)!=0;
        Page.Count=Scan.Next();Page.Offset=-1-Tiles.Num();
        Page.Bank=Bank;Page.RecordOffset=Scan.At;
        if(Page.Kind<0||Page.Kind>20||Page.Kind==9||Page.Kind==19||Page.Count<1||Page.Count>250000||
            !Isles::FWorld::Inside(Page.X,Page.Y)||!Scan.Take(int64(Page.Count)*sizeof(FRecord)))return false;
        auto* Records=reinterpret_cast<FRecord*>(Raw.GetData()+Page.RecordOffset);
        for(int32 J=0;J<Page.Count;++J)
        {
            auto& Record=Records[J];
            if(Record.Model<0||Record.Model>=Parts||Record.Finish<Isles::FirstFinish||
                Record.Finish>Isles::Inscription)return false;
            Record.Model+=FirstModel;
        }
        if(Page.Kind==20)
        {
            // Authored at a local pivot, never streamed as a fixed object.
            if(Flags<=0||Flags>65535||MovingTypes.Contains(Flags))return false;
            Page.Offset=-1000000-Flags;
            Page.Kind=10;Page.FarBuilding=false;Page.ParkedHull=false;Page.CoastDetail=0;
            MovingTypes.Add(Flags,MoveTemp(Page));
        }
        else Tiles.Add(MoveTemp(Page));
    }
    if(Scan.At!=Raw.Num())return false;
    UE_LOG(LogTemp,Display,TEXT("ISLES %s models=%d pages=%d bytes=%d"),*Asset,Parts,Pages,Raw.Num());
    CoastBanks.Add(MoveTemp(Raw));
    return true;
}

bool ARidgeIsland::OpenIslands()
{
    if(!FPaths::FileExists(Isles::Root()/TEXT("Terrain.rdg")))return true;
    if(!Shores.Load())return false;
    TArray<FString> Catalog;
    if(!FFileHelper::LoadFileToStringArray(Catalog,*(Isles::Root()/TEXT("Catalog.txt"))))return false;
    for(const auto& Asset:Catalog)
    {
        TArray<FString> Fields;
        if(Asset.ParseIntoArrayWS(Fields)!=2)return false;
        if((Fields[0]==TEXT("default")&&FabricVersion!=IslandRooms::Version)||
           (Fields[0]==TEXT("classic")&&FabricVersion==IslandRooms::Version))continue;
        if(!Fields[1].EndsWith(TEXT(".rdg"))||Fields[1]!=FPaths::GetCleanFilename(Fields[1])||
            !ReadCoastObjects(Fields[1]))return false;
    }
    const int32 Baseline=Tiles.Num();
    for(int32 Row=0;Row<Isles::Edge-1;Row+=128)
    for(int32 Col=0;Col<Isles::Edge-1;Col+=128)
    {
        bool Dry=false;
        for(int32 Y=Row;Y<Row+128;Y+=32)
        for(int32 X=Col;X<Col+128;X+=32)
        {
            bool HasLand=false;
            for(int32 I=Y;!HasLand&&I<=Y+32;++I)
                for(int32 J=X;J<=X+32;++J)
                    if(Shores.At(J,I).Valid()){HasLand=true;break;}
            if(!HasLand)continue;
            Dry=true;
            for(int32 Mode=1;Mode<=2;++Mode)
            {
                FTile Ground;
                Ground.Kind=Mode==1?5:6;
                Ground.X=Isles::Origin+(X+16)*Isles::Pitch;
                Ground.Y=Isles::Origin+(Y+16)*Isles::Pitch;
                Ground.Count=0;Ground.Offset=-1-Tiles.Num();
                Ground.Relief=uint8(Mode);
                Tiles.Add(MoveTemp(Ground));
            }
        }
        if(Dry)
        {
            FTile Vista;
            Vista.X=Isles::Origin+(Col+64)*Isles::Pitch;
            Vista.Y=Isles::Origin+(Row+64)*Isles::Pitch;
            Vista.Kind=6;Vista.Relief=3;Vista.Count=0;Vista.Offset=-1-Tiles.Num();
            Tiles.Add(MoveTemp(Vista));
        }
    }
    UE_LOG(LogTemp,Display,TEXT("ISLES land=%d cells, %d districts, %d patches, %d total tiles, %d bytes"),
        Shores.Cells.Num(),Shores.Wards.Num(),Tiles.Num()-Baseline,Tiles.Num(),Bytes.Num());
    return true;
}

void ARidgeIsland::ReliefTile(FTile& Page,bool Collision)
{
    const int32 Stride=Page.Relief==3?8:Page.Relief==2?3:1;
    const int32 Span=Page.Relief==3?128:32;
    const int32 X0=(Page.X-Isles::Origin)/Isles::Pitch-Span/2;
    const int32 Y0=(Page.Y-Isles::Origin)/Isles::Pitch-Span/2;
    const int32 Size=FMath::DivideAndRoundUp(Span,Stride)+1;
    TArray<FProcMeshVertex> Samples;
    TArray<int32> Slots;
    Samples.SetNum(Size*Size);
    Slots.SetNumZeroed(Size*Size);
    for(int32 Row=0;Row<Size;++Row)
    for(int32 Col=0;Col<Size;++Col)
    {
        const int32 J=Row*Size+Col;
        const int32 X=X0+FMath::Min(Span,Col*Stride),Y=Y0+FMath::Min(Span,Row*Stride);
        const auto& C=Shores.At(X,Y);
        Slots[J]=C.Material;
        const double U=Isles::Origin+X*Isles::Pitch,V=Isles::Origin+Y*Isles::Pitch;
        const FVector N(Shores.At(X-1,Y).Z()-Shores.At(X+1,Y).Z(),
            Shores.At(X,Y-1).Z()-Shores.At(X,Y+1).Z(),Isles::Pitch*2.);
        auto& Vertex=Samples[J];
        const double Level=Page.Relief==1?Shores.Directory.Excavate(U,V,C.Z()):C.Z();
        Vertex.Position=FVector(U,V,Level)*100.;
        Vertex.Normal=N.GetSafeNormal();
        Vertex.Tangent=FProcMeshTangent(FVector(N.Z,0.,-N.X).GetSafeNormal(),false);
        Vertex.UV0=FVector2D(U,V);
        Vertex.UV1=FVector2D((U-Isles::Origin)/Isles::Extent,(V-Isles::Origin)/Isles::Extent);
        Vertex.UV2=FVector2D(U,V);
        Vertex.UV3=FVector2D(C.Cost==1?1.94:1.,2.);
        Vertex.Color=FColor(C.R,C.G,C.B,255);
    }
    struct FStrip
    {
        FProcMeshSection Mesh;
        TArray<int32> Map;
    };
    TMap<int32,FStrip> Sheets;
    auto Face=[&](int32 A,int32 B,int32 C)
    {
        if(!Slots[A]&&!Slots[B]&&!Slots[C])return;
        int32 SurfaceID=(Slots[B]==Slots[C]&&Slots[B])?Slots[B]:Slots[A]?Slots[A]:Slots[B]?Slots[B]:Slots[C];
        if(Page.Relief==3)SurfaceID=102;
        auto& Section=Sheets.FindOrAdd(SurfaceID);
        if(Section.Map.IsEmpty())Section.Map.Init(INDEX_NONE,Samples.Num());
        auto& Mesh=Section.Mesh;
        for(int32 J:{A,B,C})
        {
            if(Section.Map[J]==INDEX_NONE)
            {
                Section.Map[J]=Mesh.ProcVertexBuffer.Add(Samples[J]);
                Mesh.SectionLocalBox+=Samples[J].Position;
            }
            Mesh.ProcIndexBuffer.Add(uint32(Section.Map[J]));
        }
    };
    for(int32 I=0;I<Size-1;++I)
    for(int32 J=0;J<Size-1;++J)
    {
        const int32 A=I*Size+J;
        Face(A,A+Size,A+1);
        Face(A+1,A+Size,A+Size+1);
    }
    // Vertical edge skirts continue in the lower LOD. They never affect a
    // physical seam, and both exact neighbouring cells use the same heights.
    if(!Collision&&!Sheets.IsEmpty())
    {
        auto& Skirt=Sheets.CreateIterator().Value().Mesh;
        auto Edge=[&](int32 A,int32 B)
        {
            if(!Slots[A]&&!Slots[B])return;
            const uint32 First=uint32(Skirt.ProcVertexBuffer.Num());
            auto P=Samples[A],Q=Samples[B];
            Skirt.ProcVertexBuffer.Add(P);Skirt.ProcVertexBuffer.Add(Q);
            P.Position.Z-=Page.Relief==3?3900.:850.;
            Q.Position.Z-=Page.Relief==3?3900.:850.;
            Skirt.ProcVertexBuffer.Add(P);Skirt.ProcVertexBuffer.Add(Q);
            Skirt.SectionLocalBox+=P.Position;Skirt.SectionLocalBox+=Q.Position;
            Skirt.ProcIndexBuffer.Append({First,First+1,First+2,First+2,First+1,First+3});
        };
        for(int32 A=0;A<Size-1;++A)
        {
            Edge(A,A+1);Edge((Size-1)*Size+A,(Size-1)*Size+A+1);
            Edge(A*Size,A*Size+Size);Edge(A*Size+Size-1,A*Size+2*Size-1);
        }
    }
    if(!Sheets.IsEmpty())
    {
        auto* Part=Surface(this,Collision,true);
        Part->ComponentTags.Add(TEXT("Ground"));
        if(Page.Relief==3)Part->SetCastShadow(false);
        Part->SetCanEverAffectNavigation(false);
        int32 Index=0;
        if(Sheets.Num()>1)Part->SetProcMeshSection(Sheets.Num()-1,FProcMeshSection());
        for(auto& Section:Sheets)
        {
            auto* Built=IslandFinishes.Find(Section.Key);
            Part->SetMaterial(Index,Built?Built->Get():Surfaces[Section.Key].Get());
            Section.Value.Mesh.bEnableCollision=Collision;
            if(Index==Sheets.Num()-1)Part->SetProcMeshSection(Index,Section.Value.Mesh);
            else *Part->GetProcMeshSection(Index)=MoveTemp(Section.Value.Mesh);
            ++Index;
        }
        Part->RegisterComponent();
        Page.Parts.Add(Part);
    }
    Page.Loaded=true;
}
