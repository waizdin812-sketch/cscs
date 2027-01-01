// Convert the island's actual addresses, shifts and appearance keys to one
// roster. There is deliberately no dependency on loaded actors or camera range.
namespace OnTheWay
{
static void ConnectShifts(FLanwan& L,const ARidgeIsland& Map,TConstArrayView<int> Commuters);
static void ReachableHomes(const FLanwan& L,const Neighbours::FVenue& Work,
    TConstArrayView<Neighbours::FVenue> Sites,TArray<FIntPoint>& Homes);
}
namespace IslandRoster
{
static Neighbours::ESpot Use(const FString& Label)
{
    using Neighbours::ESpot;
    auto Has=[&](std::initializer_list<const TCHAR*> Words)
    {
        for(const auto* Word:Words)if(Label.Contains(Word))return true;
        return false;
    };
    if(Has({TEXT("公寓"),TEXT("排屋"),TEXT("公馆"),TEXT("小区"),TEXT("山舍"),TEXT("住宅"),
            TEXT("旅馆"),TEXT("家园"),TEXT("民居"),TEXT("宿舍"),TEXT("新村"),TEXT("住区")}))return ESpot::Housing;
    if(Has({TEXT("餐"),TEXT("食"),TEXT("酒吧"),TEXT("饭"),TEXT("面包"),TEXT("茶馆"),TEXT("咖啡")}))return ESpot::Food;
    if(Has({TEXT("剧场"),TEXT("艺术"),TEXT("影院"),TEXT("网吧"),TEXT("游戏"),TEXT("书"),TEXT("文化")}))return ESpot::Culture;
    if(Has({TEXT("医"),TEXT("急救"),TEXT("诊所")}))return ESpot::Clinic;
    if(Has({TEXT("商"),TEXT("超市"),TEXT("店"),TEXT("铺"),TEXT("市场"),TEXT("补给")}))return ESpot::Shop;
    if(Has({TEXT("花园"),TEXT("公园"),TEXT("中庭"),TEXT("广场"),TEXT("码头"),TEXT("体育")}))return ESpot::Park;
    return ESpot::Work;
}

// Generated alongside furniture. Check both ends of every link before
// accepting the whole file. If an older map is loaded the outside meeting
// points remain usable and no one tries to sit in a missing chair.
static void Customers(TArray<Neighbours::FVenue>& Places,const TMap<int,int>& Lookup,bool Classic)
{
    TArray<uint8> Data;
    if(!FFileHelper::LoadFileToArray(Data,*(FPaths::ProjectContentDir()/
        (Classic?TEXT("RidgeData/Citizens/ClassicShops.bin"):TEXT("RidgeData/Citizens/CustomerSpots.bin")))))return;
    FMemoryReader Reader(Data);
    int Version=0,Count=0;
    Reader<<Version<<Count;
    if(Reader.IsError()||Version!=13808||Count<1||Count>4096||Reader.TotalSize()!=8+60*Count)return;
    int Food=0,Game=0,Skipped=0;
    for(int K=0;K<Count;++K)
    {
        int Door=0,Mode=0;
        FVector3f Anchor(0.f),Feet(0.f),Panel(0.f);
        float Yaw=0,View=0,W=0,H=0;
        Reader<<Door<<Mode<<Anchor.X<<Anchor.Y<<Anchor.Z<<Feet.X<<Feet.Y<<Feet.Z<<Yaw;
        Reader<<Panel.X<<Panel.Y<<Panel.Z<<View<<W<<H;
        if(Reader.IsError()||Anchor.ContainsNaN()||Feet.ContainsNaN()||!FMath::IsFinite(Yaw)||
           (Mode!=0&&Mode!=1&&!(Classic&&Mode==2))||FVector3f::Dist(Feet,Anchor)>2600.f)return;
        if(Mode==1&&(Panel.ContainsNaN()||!FMath::IsFinite(View)||!(W>40.f&&W<65.f&&H>25.f&&H<40.f)||
                  FVector3f::Dist(Panel,Feet)>180.f))return;
        const int* Site=Lookup.Find(Door);
        if(!Site){++Skipped;continue;}
        auto& V=Places[*Site];
        if(!V.Point.Equals(FVector(Anchor),15.)||(Mode==1&&!V.Name.Contains(TEXT("网吧"))))
        {++Skipped;continue;}
        if(Mode==2)V.LobbyBakery=true;
        auto& PlacesForOne=Mode==1?V.Computers:V.Takeaway;
        PlacesForOne.Add({FVector(Feet),Yaw,FVector(Panel),View,W,H});
        if(Mode==1)++Game;else ++Food;
    }
    UE_LOG(LogTemp,Display,TEXT("RESIDENTS counters=%d pcs=%d skipped=%d"),Food,Game,Skipped);
}

// Look for a 3x3 patch at a deterministic point on the next square ring.
// The one-time placement and any adjacent addresses share the same rules.
static int StreetPatch(const FLanwan& L,int X,int Y,int R,int J,int Offset=0,
                       const TBitArray<>* Taken=nullptr)
{
    const int Side=(J/(2*R)+Offset)%4,T=J%(2*R)-R;
    const int Col=X+(Side==0?R:Side==1?T:Side==2?-R:-T);
    const int Row=Y+(Side==0?-T:Side==1?R:Side==2?T:-R);
    if(Col<2||Row<2||Col>=Lan::N-2||Row>=Lan::N-2)return INDEX_NONE;
    const int Cell=Col+Row*Lan::N;
    if(Taken&&(*Taken)[Cell])return INDEX_NONE;
    for(int B=-1;B<=1;++B)
    for(int A=-1;A<=1;++A)
    {
        const int K=Cell+A+B*Lan::N;
        if(!(*L.Cost)[K]||L.Roof[K])return INDEX_NONE;
    }
    return Cell;
}

// Reserve separate patches of traversable ground at each public entrance.
// The live-world capsule and floor probes in Gatherings do the final placement.
static void PlacesAt(const FLanwan& L,Neighbours::FVenue& V,int Max)
{
    if(!L.Cost||L.Cost->Num()!=Lan::N*Lan::N||L.Roof.Num()!=L.Cost->Num())return;
    const int X=FMath::FloorToInt(V.Point.X*.01)+1024,Y=FMath::FloorToInt(V.Point.Y*.01)+1024;
    for(int R=2;R<=16&&V.Bays.Num()<Max;++R)
    for(int J=0;J<8*R&&V.Bays.Num()<Max;++J)
    {
        const int Cell=StreetPatch(L,X,Y,R,J,V.Id);
        if(Cell==INDEX_NONE)continue;
        const FVector Point(Lan::Point(Cell),V.Point.Z);
        if(!V.Bays.ContainsByPredicate([&](FVector Q){return FVector::DistSquared2D(Point,Q)<715.*715.;}))
            V.Bays.Add(Point);
    }
    if(V.Bays.IsEmpty())
    {
        int Best=-1,Range=24*24;
        for(int J=-24;J<=24;++J)
        for(int I=-24;I<=24;++I)
        {
            const int K=X+I+(Y+J)*Lan::N;
            if(X+I<0||X+I>=Lan::N||!L.Roof.IsValidIndex(K))continue;
            if((*L.Cost)[K]&&!L.Roof[K]&&I*I+J*J<Range){Best=K;Range=I*I+J*J;}
        }
        if(Best>=0)V.Bays.Emplace(Lan::Point(Best),V.Point.Z);
    }
}

// Neighbouring addresses can have the very same pavement on their
// respective grids. Resolve those overlaps once, in fixed address order,
// before the community binds. Never move a guest based on camera order.
static void SharePavement(const FLanwan& L,TArray<Neighbours::FVenue>& Places,
                           const TArray<Neighbours::FOrigin>& People)
{
    if(!L.Cost||L.Cost->Num()!=Lan::N*Lan::N||L.Roof.Num()!=L.Cost->Num())return;
    TBitArray<> Taken(false,L.Cost->Num());
    auto Cell=[](const FVector& P)
    {
        return FIntPoint(FMath::FloorToInt(P.X*.01)+1024,FMath::FloorToInt(P.Y*.01)+1024);
    };
    // Squared grid distance. Two groups need 3.60m of separation.
    // A single worker only needs 3m. All rejected cells fit a 7x7 square.
    constexpr int GroupGapSq=13,SingleGapSq=9;
    auto Claim=[&](const FIntPoint& Center,int GapSq)
    {
        for(int Y=-3;Y<=3;++Y)
        for(int X=-3;X<=3;++X)
        {
            if(X*X+Y*Y>=GapSq)continue;
            const int U=Center.X+X,V=Center.Y+Y;
            if(U>=0&&V>=0&&U<Lan::N&&V<Lan::N)Taken[U+V*Lan::N]=true;
        }
    };
    // A pair standing just outside the door can block the entire shift.
    // Reserve the surveyed threshold and the first step onto the pavement
    // before allocating meeting points and outdoor relief posts.
    for(const auto& Place:Places)if(L.EntryWays.Legs.IsValidIndex(Place.EntranceWay))
    {
        const auto& Passage=L.EntryWays.Legs[Place.EntranceWay];
        if(Passage.Use!=FEntryWays::Foyer||Passage.Count<2)continue;
        const FVector Sill=L.EntryWays.Point(Passage,Passage.Count-2);
        const FVector Outward=(Sill-Passage.Anchor).GetSafeNormal2D();
        Claim(Cell(Sill),GroupGapSq);
        Claim(Cell(Sill+Outward*165.),SingleGapSq);
    }
    auto Find=[&](const FVector& Origin,int Range,FVector& Out)
    {
        const FIntPoint Mid=Cell(Origin);
        for(int R=1;R<=Range;++R)
        for(int J=0;J<8*R;++J)
        {
            const int K=StreetPatch(L,Mid.X,Mid.Y,R,J,0,&Taken);
            if(K!=INDEX_NONE){Out=FVector(Lan::Point(K),Origin.Z);return true;}
        }
        return false;
    };
    struct FNearbyBay {FVector* Position;FVector Entrance;};
    TArray<FNearbyBay> Shared;
    for(auto& Place:Places)
    for(auto& Point:Place.Bays)
    {
        const auto XY=Cell(Point);
        if(XY.X<0||XY.Y<0||XY.X>=Lan::N||XY.Y>=Lan::N)continue;
        if(Taken[XY.X+XY.Y*Lan::N])Shared.Add({&Point,Place.Point});
        else Claim(XY,GroupGapSq);
    }
    // Preserve the address, the seat number and all existing bookings. A
    // tight entrance can still use its original spot and local collision.
    for(const auto& Bay:Shared)
    {
        FVector Next;
        if(Find(*Bay.Position,6,Next)||Find(Bay.Entrance,16,Next))*Bay.Position=Next;
        Claim(Cell(*Bay.Position),GroupGapSq);
    }
    // Overtime at an unfurnished worksite gets a different exterior spot.
    // A staffed counter or a physical studio takes precedence at runtime.
    TSet<int> Workplaces;
    for(const auto& O:People)if(!O.HasStation())Workplaces.Add(O.Work);
    for(auto& Place:Places)
    {
        if(!Workplaces.Contains(Place.Id)||Place.Bays.IsEmpty())continue;
        for(int Slot=0;Slot<3;++Slot)
        {
            FVector Seat;
            if(!Find(Place.Point,10,Seat))break;
            Place.Relief.Add(Seat);
            Claim(Cell(Seat),SingleGapSq);
        }
    }
}
}

// Old floors have a separate geometry supplement, signed against the exact
// furniture that supplies the chair. Reject mismatched data as a unit.
void FLanwan::FurnishOffices(uint32 Expected)
{
    using Neighbours::ETrade;
    StudioIndex.Cells.Reset();
    Studios.Reset();
    if(!Expected||OfficeMoves.IsEmpty())return;
    TArray<uint8> Buffer;
    if(!FFileHelper::LoadFileToArray(Buffer,*(FPaths::ProjectContentDir()/TEXT("RidgeData/Citizens/ClassicWork.bin"))))return;
    FMemoryReader Table(Buffer);
    int Schema=0,Count=0;
    uint32 Kit=0;
    Table<<Schema<<Count<<Kit;
    if(Table.IsError()||Schema!=13819||Count<1||Count>8192||Kit!=Expected||Table.TotalSize()!=12+int64(Count)*40)return;
    auto& Life=World.Community;
    TMap<int,TArray<FStudioPost>> Free;
    for(int N=0;N<Count;++N)
    {
        int Door=0,Level=0,Type=0;
        FVector3f Threshold(0.f),Feet(0.f);
        float Heading=0;
        Table<<Door<<Level<<Type<<Threshold.X<<Threshold.Y<<Threshold.Z<<Feet.X<<Feet.Y<<Feet.Z<<Heading;
        const auto* Site=Life.Site(Door);
        if(Table.IsError()||!Site||Level<2||Level>90||Type<0||Type>1||Threshold.ContainsNaN()||
           Feet.ContainsNaN()||!FMath::IsFinite(Heading)||!Site->Point.Equals(FVector(Threshold),15.)||
           FVector::DistSquared2D(Site->Point,FVector(Feet))>6800.*6800.||
           Feet.Z<Threshold.Z+155.f||Feet.Z>Threshold.Z+34000.f)return;
        auto& Row=Free.FindOrAdd(Door);
        if(Row.Num()>=32||Row.ContainsByPredicate([&](const FStudioPost& A)
           {return FVector::DistSquared(A.Feet,FVector(Feet))<140.*140.;}))return;
        Row.Add({FVector(Feet),Heading,Level,Type});
    }
    if(!Table.AtEnd())return;
    // The same employee reclaims the same chair regardless of load order.
    // A home anchor stays in the apartment. It must not be relocated to work.
    int Staff=0;
    for(int Pass=0;Pass<2;++Pass)
    for(int I:Life.Active)
    {
        auto& C=Life.People[I];
        auto& O=C.Origin;
        const int J=O.Key-20000;
        if(!O.FixedPost||O.Transit||!Rooms.IsValidIndex(J)||(O.Skin.Len()!=3&&O.Skin.Len()!=4)||O.Skin[0]!='W'||
           O.HomePost!=(Pass==0)||O.Work==O.Home)continue;
        auto& R=Rooms[J];
        // A save may be reopened without reconstructing the fixed rooms.
        // Reclaim the previous classic assignment before allocating spares.
        // Original 8133 work orders and service actors remain untouched.
        if(R.OnGuard||R.Village||R.Service>=0||(R.Activity>=0&&R.ClassicUniform<0))continue;
        if(O.HomePost?(R.Role!=0||(O.Trade!=ETrade::Artist&&O.Trade!=ETrade::Student)):
           (R.Role!=1||O.Trade!=ETrade::Office||C.Work!=R.Door))continue;
        auto* Row=Free.Find(C.Work);
        if(!Row||Row->IsEmpty())continue;
        int Pick=Row->IndexOfByPredicate([&](const FStudioPost& Seat)
        {return Seat.Style==int(!O.HomePost);});
        if(Pick<0)Pick=0;
        auto Seat=(*Row)[Pick];
        O.WorkWay=EntryWays.Target(Seat.Feet,C.Work,FEntryWays::Office);
        O.WorkCm=EntryWays.Effort(O.WorkWay);
        Row->RemoveAt(Pick,1,EAllowShrinking::No);
        if(O.HomePost)
        {
            Studios.Add(I,Seat);
            StudioIndex.Add(Seat.Feet+FVector(0,0,88),I);
        }
        else
        {
            // Preserve the original roster, working hours and civilian clothes.
            R.A=O.Station=Seat.Feet;
            R.B=R.A-FRotator(0,Seat.Heading,0).Vector()*85.;
            R.Activity=Seat.Style?0:1;
            R.Heading=R.StationYaw=Seat.Heading;
            R.ClassicUniform=(O.Skin[1]-'0')*10+(O.Skin[2]-'0');
            R.ClassicTone=O.Skin.Len()==4?O.Skin[3]:0;
            R.ActivitySound=TEXT("Keys");
            R.WorkOffset=C.Persistent%67;
            ++Staff;
        }
    }
    UE_LOG(LogTemp,Display,TEXT("RESIDENTS desks=%d buildings=%d studio=%d staff=%d"),Count,Free.Num(),Studios.Num(),Staff);
}

void FLanwan::OpenCommunity(ARidgePawn& P)
{
    using Neighbours::ETrade;
    using Neighbours::ESpot;
    using Neighbours::FVenue;
    using Neighbours::FOrigin;
    auto* Map=P.Island.Get();
    if(!Map)return;
    auto& Life=World.Community;
    // A few original home markers are registered to the adjacent building.
    // Resolve them by the actual bed and its verified kit, before assigning
    // households. Preserve the former door only for recognising older saves.
    for(const auto& Row:LegacyDoors)
        if(Rooms.IsValidIndex(Row.Key)&&Rooms[Row.Key].Role==0)Rooms[Row.Key].Door=Row.Value;
    LegacyDoors.Reset();
    EntryWays.Load(Map->ClassicFittings?Map->ClassicKit:0,Doors);
    EntryWays.LoadMotion();
    if(!EntryWays.Legs.IsEmpty())
    {
        IndoorWays::Thresholds(*this,P);
    }
    Bedrooms=FIslandBedrooms{};
    Bedrooms.Load(*this,*Map);
    if(Map->ClassicFittings&&!EntryWays.ByRoom.IsEmpty())
    {
        for(auto& Bed:Bedrooms.Beds)
        {
            const int* WayIndex=EntryWays.ByRoom.Find(Bed.Room);
            if(!WayIndex||Bed.Path.IsEmpty())continue;
            const auto& Way=EntryWays.Legs[*WayIndex];
            if(!Way.Anchor.Equals(Bed.Path[0],1.)||Bed.Address==Way.Door)continue;
            auto& R=Rooms[Bed.Room];
            if(R.Village||R.Role!=0||R.Door!=Bed.Address)continue;
            LegacyDoors.Add(Bed.Room,Bed.Address);
            R.Door=Bed.Address=Way.Door;
        }
    }
    MealPoses.Reset();
    if((Map->FabricVersion==8133||Map->ClassicFittings)&&!OfficeMoves.IsEmpty())
    {
        TArray<uint8> Bytes;
        if(FFileHelper::LoadFileToArray(Bytes,*(FPaths::ProjectContentDir()/TEXT("RidgeData/Citizens/EatBread.bin"))))
        {
            FMemoryReader Reader(Bytes);
            int32 Magic=0,Frames=0,Models=0;
            Reader<<Magic<<Frames<<Models;
            if(!Reader.IsError()&&Magic==13806&&Frames==276&&Models==ResidentPose::Models&&
               Reader.TotalSize()-Reader.Tell()==Frames*ResidentPose::Width*4)
            {
                MealPoses.SetNumUninitialized(Frames*ResidentPose::Width);
                Reader.Serialize(MealPoses.GetData(),MealPoses.Num()*4);
                if(Reader.IsError())MealPoses.Reset();
            }
        }
    }
    TArray<FVenue> Sites;
    TArray<FString> Areas;
    TMap<int,int> Lookup;
    TMap<int,TArray<int>> Housing,Jobs;
    auto Place=[&](int Post,int Door,FString Area,FString Name,FVector Point,ESpot Type)
    {
        if(Lookup.Contains(Post))return;
        const int K=Sites.AddDefaulted();
        Lookup.Add(Post,K);
        auto& V=Sites[K];V.Id=Post;V.Door=Door;V.Name=MoveTemp(Name);
        V.Point=Point;V.Type=Type;
        V.Workshop=V.Name.Contains(TEXT("维修"))||V.Name.Contains(TEXT("修理"))||V.Name.Contains(TEXT("工坊"))||
            V.Name.Contains(TEXT("汽修"))||V.Name.Contains(TEXT("铁匠"))||V.Name.Contains(TEXT("木作"));
        V.District=Areas.AddUnique(Area);V.DistrictName=MoveTemp(Area);
        (Type==ESpot::Housing?Housing:Jobs).FindOrAdd(V.District).Add(K);
        IslandRoster::PlacesAt(*this,V,Door?5:2);
    };
    TSet<int> Extra,FlatsHere;
    for(const auto& Room:Rooms)if(!Room.Village)
    {
        Extra.Add(Room.Door);
        if(Room.FlatOrder>=0)FlatsHere.Add(Room.Door);
    }
    for(const auto& Station:Stations)Extra.Add(Station.Door);
    for(const auto& Post:Map->DistrictDuty)Extra.Add(Post.Door);
    for(const auto& R:Trips)if(!R.Motor){Extra.Add(R.Start);Extra.Add(R.End);}
    for(const auto& Stop:Transit.Stops)if(Stop.Door<IslandTransit::Rural)Extra.Add(Stop.Door);
    for(int I=1;I<Doors.Num();++I)
    {
        if(I>Built&&!Extra.Contains(I)&&!VisibleDoor(I))continue;
        FString Label=Addresses[I];
        FString Area=Label.Left(3);
        if(!Area.EndsWith(TEXT("区"))&&!Area.EndsWith(TEXT("镇")))
        {
            int Closest=-1;double D=MAX_dbl;
            for(int K=1;K<=Built;++K)
            {
                const double Distance=FVector::DistSquared2D(Doors[I],Doors[K]);
                if(Distance<D){Closest=K;D=Distance;}
            }
            Area=Addresses[Closest].Left(3);
        }
        else Label.RightChopInline(3);
        auto Type=IslandRoster::Use(Label);
        if(FlatsHere.Contains(I)&&Type==ESpot::Work)Type=ESpot::Housing;
        Place(I,I,Area,Label,Doors[I],Type);
    }
    if((Map->FabricVersion==8133||Map->ClassicFittings)&&!OfficeMoves.IsEmpty())IslandRoster::Customers(Sites,Lookup,Map->ClassicFittings);
    // A legacy map may have a front porch but no fitted interior. Give it a
    // household, keeping the same plot-based identity when decor is upgraded.
    TMap<int,int> Village,UseByLot;
    for(const auto& R:Rooms)if(R.Village)
    {
        Village.Add(R.FarmLot,R.Village);
        if(!UseByLot.Contains(R.FarmLot)||R.RuralTrade<8)UseByLot.Add(R.FarmLot,R.RuralTrade);
    }
    for(int I=0;I<Map->VillagePorches.Num();++I)
    {
        const auto& Porch=Map->VillagePorches[I];
        int Town=Village.FindRef(I);
        if(!Town)
        {
            double Best=MAX_dbl;
            for(int K=0;K<int(UE_ARRAY_COUNT(VillageLife::Places));++K)
            {
                const auto& X=VillageLife::Places[K];
                double D=FVector::DistSquared2D(Porch.Sill,FVector(X.X*100.,X.Y*100.,0));
                if(D<Best){Town=K+1;Best=D;}
            }
            auto& R=Rooms.AddDefaulted_GetRef();
            R.FarmLot=I;R.Village=Town;R.RuralTrade=11;R.Role=1;
            R.Landing=Porch.Sill+FVector(Porch.Outward,0.)*143.;
            R.A=R.Landing;R.B=R.Landing+FVector(Porch.Outward,0.)*128.;
            R.WorkOffset=I%89;R.Rota=1;
        }
        const auto* Title=VillageLife::Places[Town-1].Title;
        int Role=UseByLot.Contains(I)?UseByLot.FindChecked(I):11;
        const TCHAR* Shop[]={TEXT("山货行"),TEXT("鱼行"),TEXT("车站"),TEXT("木工坊"),TEXT("面包房"),TEXT("杂货铺"),
            TEXT("茶馆"),TEXT("修理铺"),TEXT("村舍"),TEXT("集市"),TEXT("农庄"),TEXT("村舍")};
        ESpot Use=Role==4||Role==6?ESpot::Food:Role==3||Role==7?ESpot::Work:
            Role==8||Role>=10?ESpot::Housing:ESpot::Shop;
        Place(10000+I,0,Title,FString::Printf(TEXT("%s%d号%s"),Title,I+1,Shop[Role]),
              Porch.Sill+FVector(Porch.Outward,0.)*143.,Use);
    }
    auto Nearby=[&](int OriginKey,bool House,int Who)
    {
        if(!Lookup.Contains(OriginKey))return 6;
        const auto& Source=Sites[Lookup.FindChecked(OriginKey)];
        const auto* Choices=(House?Housing:Jobs).Find(Source.District);
        if(!Choices||Choices->IsEmpty())return OriginKey;
        int Selected=OriginKey;double Best=MAX_dbl;
        for(int K:*Choices)
        {
            const auto& V=Sites[K];
            const double Score=FVector::Dist2D(Source.Point,V.Point)+
                ((uint32(Who)*2389u+uint32(V.Id)*1583u)%6900u);
            if(Score<Best){Selected=V.Id;Best=Score;}
        }
        return Selected;
    };
    TArray<int> Schools;
    for(int K=0;K<Sites.Num();++K)
        for(const auto* Word:{TEXT("学校"),TEXT("中学"),TEXT("小学"),TEXT("大学"),TEXT("学院"),TEXT("夜校")})
            if(Sites[K].Name.Contains(Word)&&Sites[K].Type!=ESpot::Housing&&!Sites[K].Name.Contains(TEXT("地铁")))
            {Schools.AddUnique(K);break;}
    auto NearSchool=[&](int OriginKey)
    {
        int Best=0;
        double Range=26000.*26000.;
        if(const int* Source=Lookup.Find(OriginKey))for(int K:Schools)
        {
            const double D=FVector::DistSquared2D(Sites[*Source].Point,Sites[K].Point);
            if(D<Range){Range=D;Best=Sites[K].Id;}
        }
        return Best;
    };
    UE_LOG(LogTemp,Display,TEXT("RESIDENTS schools=%d"),Schools.Num());
    TArray<FOrigin> Origins;
    auto Person=[&](int Key,int Persistent,int Home,int Work,ETrade Trade,const TCHAR* Title,
                    int Start,int Length,int Art)->FOrigin&
    {
        auto& O=Origins.AddDefaulted_GetRef();
        O.Key=Key;O.Persistent=Persistent;O.Home=Home;O.Work=Work;
        O.Trade=Trade;O.Job=Title;O.Art=Art;
        O.Skin=FString::Printf(TEXT("Q%02d"),Art);
        O.Name=Resident(Key);O.Begin=Start;O.Duration=Length;
        O.Weekend=Trade==ETrade::Office||Trade==ETrade::Student?5:(Persistent+3)%7;
        if(const int* Cash=World.Purses.Find(Key))O.InitialCash=FMath::Max(0,*Cash);
        return O;
    };
    static constexpr ETrade Careers[]={ETrade::Artist,ETrade::Artist,ETrade::Mechanic,ETrade::Student,ETrade::Office,
        ETrade::Farmer,ETrade::Courier,ETrade::Care,ETrade::Baker,ETrade::Kitchen,ETrade::Merchant,ETrade::Office,
        ETrade::Clinic,ETrade::Clinic,ETrade::Clinic,ETrade::Driver,ETrade::Driver,ETrade::Security,ETrade::Security,
        ETrade::Security,ETrade::Courier,ETrade::Merchant,ETrade::Household,ETrade::Courier};
    static_assert(UE_ARRAY_COUNT(Careers)==Quay::Count);
    for(int I=0;I<Street.Num();++I)
    {
        if(I<Quay::Count)
        {
            const auto& Post=Quay::Posts[I];
            auto& O=Person(I,I,Post.Home,Post.Work,Careers[I],Post.Title,Post.Start*60,Post.Hours*60,I);
            O.InitialCash=World.Town[I].Wallet;
            O.Weekend=5;
        }
        // Operators have raid profiles, not jobs, beds or resident schedules.
    }
    auto AssignRoute=[&](FOrigin& O,const IslandTransit::FSchedule& S)
    {
        auto Address=[&](int StopIndex)
        {
            const auto& V=Transit.Stops[StopIndex];
            return V.Door<IslandTransit::Rural?V.Door:10000+V.Lot();
        };
        O.Transit=true;O.OwnCar=true;O.Flat=S.Flat;
        O.Home=Address(S.Start);O.Work=Address(S.Work);
        O.Weekend=(12-S.Rota%7)%7;
        // The transport timetable already includes ordinary meals and
        // pharmacy visits. Keep the amounts, but let the island minute own
        // settlement so a culled car can neither omit nor repeat a charge.
        for(const auto& Leg:S.Legs)
        {
            const int Reason=Leg.Reason;
            const bool Meal=Reason==4||Reason==23;
            const bool Clinic=Reason==5||Reason==14;
            const int Bill=Meal?7:Clinic?11:Reason==6?14:Reason==11?9:
                Reason==9?-15:Reason==3||Reason==10||Reason==13?-8:0;
            if(!Bill)continue;
            O.Services.Add({-1,Address(Transit.Links[Leg.Drive].End),
                static_cast<int>(FMath::CeilToInt(Leg.Begin+Leg.Total*IslandTransit::Rate)),Bill,Leg.Days,Meal,Clinic});
        }
        int First=1440,Last=0;
        for(const auto& Leg:S.Legs)if(Leg.Days&1)
        {
            First=FMath::Min(First,int(Leg.Begin/60.));
            Last=FMath::Max(Last,int((Leg.Begin+Leg.Total*IslandTransit::Rate)/60.));
        }
        if(Last>First){O.Begin=First;O.Duration=Last-First;}
    };
    for(const auto& A:Travellers)
    {
        if(A.Service>=0)
        {
            const auto& S=Transit.Plans[A.Service];
            if(S.Role>=0)continue; // The linked desk is the same human.
            const TCHAR* JobsAt[]={TEXT("职员"),TEXT("技工"),TEXT("街坊"),TEXT("种植户"),TEXT("市集商户"),
                TEXT("配送员"),TEXT("客运司机"),TEXT("夜班职员"),TEXT("照护者")};
            const ETrade Trades[]={ETrade::Office,ETrade::Mechanic,ETrade::Household,ETrade::Farmer,
                ETrade::Merchant,ETrade::Courier,ETrade::Driver,ETrade::Office,ETrade::Care};
            auto& O=Person(S.Key,100+A.Index,0,0,Trades[S.Job],JobsAt[S.Job],480,510,A.Art);
            AssignRoute(O,S);
            continue;
        }
        if(A.Parked&&!A.Home)continue;
        const auto& R=Trips[A.Trip];
        if(!A.Home&&R.Motor)continue;
        const int Key=A.PersonKey();
        if(A.Home)
        {
            auto& O=Person(Key,100+A.Index,A.Home,A.Work,A.Police?ETrade::Security:ETrade::Driver,
                A.Police?TEXT("巡逻警员"):TEXT("车队司机"),360+int(A.Phase*154),565,A.Police?17:A.Art);
            // A patrol vehicle is not a private car available for favours.
            O.OwnCar=R.Motor&&!A.Police;O.Weekend=(12-A.Index%7)%7;
        }
        else
        {
            const TCHAR* Roles[]={TEXT("送货员"),TEXT("店员"),TEXT("文员"),TEXT("快递员"),TEXT("学徒"),TEXT("夜班厨师")};
            const ETrade Trades[]={ETrade::Courier,ETrade::Merchant,ETrade::Office,ETrade::Courier,ETrade::Student,ETrade::Kitchen};
            const int Starts[]={5,7,9,12,16,21};
            Person(Key,100+A.Index,R.Start,R.End,Trades[A.Task],Roles[A.Task],Starts[A.Task]*60+int(A.Phase*115),455,A.Art);
        }
    }
    const int Opens[]={6,5,7,7,15,6},Closes[]={20,18,17,17,24,21};
    for(int J=0;J<6;++J)
        Person(10000+J,10000+J,243,240,J==5?ETrade::Security:ETrade::Merchant,
            J==5?TEXT("山谷巡警"):TEXT("镇上店员"),Opens[J]*60,(Closes[J]-Opens[J])*60,40+J);
    // 8133 has no ClassicPassages. Reuse just the measured crossing of a
    // building, never another resident's parking bay, flat or chair.
    TMap<int,int> Foyers;
    if(!Map->ClassicFittings)for(const auto& Stop:Transit.Stops)
    {
        const int D=Stop.Door,N=Stop.Entrance;
        if(D<=0||D>=IslandTransit::Rural||!Doors.IsValidIndex(D)||Foyers.Contains(D)||
           N<1||!Stop.Line.IsValidIndex(N+1))continue;
        const FVector Mid=Stop.Threshold();
        const FVector Outside=FVector(Stop.Line[N-1])-Mid,Inside=FVector(Stop.Line[N+1])-Mid;
        if(FVector::DistSquared(Mid,Doors[D])>300.*300.||Outside.Size2D()<25.||Inside.Size2D()<25.||
           (Outside|Inside)>=0.||FMath::Abs(Inside.Z)>45.||FMath::Abs(Outside.Z)>65.)continue;
        const FVector EndPoint=Mid+Inside.GetClampedToMaxSize(280.);
        // Parking walks can span an entire block in one line segment.
        // Join the first walkable spot outside the door, including points
        // between samples, instead of following the line to the parked car.
        int FirstPoint=N-1;
        FVector3f JoinPoint=Stop.Line[FirstPoint];
        float JoinArc=Stop.Walk[FirstPoint];
        const float ApproachLimit=FMath::Min(3200.f,Stop.Walk[N]);
        int Segment=N-1;
        for(float Back=200.f;Back<=ApproachLimit;Back+=36.f)
        {
            const float Along=Stop.Walk[N]-Back;
            while(Segment>0&&Stop.Walk[Segment]>Along)--Segment;
            const float SpanCm=Stop.Walk[Segment+1]-Stop.Walk[Segment];
            if(SpanCm<=.01f)continue;
            const float Ratio=FMath::Clamp((Along-Stop.Walk[Segment])/SpanCm,0.f,1.f);
            const FVector3f Node=FMath::Lerp(Stop.Line[Segment],Stop.Line[Segment+1],Ratio);
            const int Col=FMath::FloorToInt(Node.X*.01)+1024,Row=FMath::FloorToInt(Node.Y*.01)+1024;
            const int Cell=Col+Row*Lan::N;
            if(Col<0||Col>=Lan::N||!Cost||!Cost->IsValidIndex(Cell)||!Roof.IsValidIndex(Cell)||
               !(*Cost)[Cell]||Roof[Cell])continue;
            FirstPoint=Segment;
            JoinPoint=Node;JoinArc=Along;
            if(FirstPoint+1<N&&Stop.Walk[FirstPoint+1]-JoinArc<5.f)
            {
                ++FirstPoint;
                JoinPoint=Stop.Line[FirstPoint];JoinArc=Stop.Walk[FirstPoint];
            }
            break;
        }
        const int FoyerIndex=EntryWays.Legs.AddDefaulted();
        auto& FoyerLeg=EntryWays.Legs[FoyerIndex];
        FoyerLeg.Door=D;FoyerLeg.Use=FEntryWays::Foyer;FoyerLeg.First=EntryWays.Nodes.Num();FoyerLeg.Count=N-FirstPoint+2;
        FoyerLeg.Anchor=EndPoint;
        const float Approach=Stop.Walk[N]-JoinArc;
        FoyerLeg.Length=Approach+float(FVector::Dist(Mid,EndPoint));
        EntryWays.Nodes.Add({JoinPoint,0.f});
        for(int K=FirstPoint+1;K<=N;++K)
            EntryWays.Nodes.Add({Stop.Line[K],Stop.Walk[K]-JoinArc});
        EntryWays.Nodes.Add({FVector3f(EndPoint),FoyerLeg.Length});
        Foyers.Add(D,FoyerIndex);
        if(const int* PlaceIndex=Lookup.Find(D))
        {
            Sites[*PlaceIndex].EntranceWay=FoyerIndex;
            Sites[*PlaceIndex].EntranceCm=EntryWays.Effort(FoyerIndex);
        }
    }
    TMap<int,int> LotResidents,OfficeHouseholds;
    TMap<int,TArray<FIntPoint>> RemoteHomes;
    for(int J=0;J<Rooms.Num();++J)
    {
        const auto& R=Rooms[J];
        const int Key=20000+J;
        int Persistent=Key;
        const int Door=R.Village?10000+R.FarmLot:R.Door;
        const int Uniform[]={J%8,12+(R.Appearance>=0?R.Appearance:J%3),8+J%4,12+J%4,17,8+J%4,20+J%3};
        const ETrade Trades[]={ETrade::Household,ETrade::Office,ETrade::Kitchen,ETrade::Clinic,ETrade::Security,
                               ETrade::Merchant,ETrade::Security};
        const TCHAR* JobsAt[]={TEXT("照看家人"),TEXT("职员"),TEXT("厨师"),TEXT("医护员"),TEXT("保安"),TEXT("店员"),TEXT("值班警员")};
        const int Starts[]={7,8,5,7,6,8,6};
        const int Hours[]={8,9,11,12,12,12,12};
        int Start=Starts[R.Role],Length=Hours[R.Role];
        if(R.Role>=3&&J%2)Start=(Start+12)%24;
        if(R.Role==2&&J%2)Start=14;
        int Art=Uniform[R.Role];
        const bool House=R.Role==0||R.RuralTrade>=10||R.RuralTrade==8;
        int Home=House?Door:Nearby(Door,true,Key);
        int Work=House?Nearby(Door,false,Key):Door;
        ETrade Trade=Trades[R.Role];
        const TCHAR* Job=JobsAt[R.Role];
        if(R.Role==1&&R.ActivitySound==TEXT("Projector"))
        {
            Start=12;Length=10;Job=TEXT("放映员");
        }
        else if(R.Role==1&&R.ActivitySound==TEXT("Tools"))
        {
            Trade=ETrade::Mechanic;Job=TEXT("维修技工");
        }
        if(R.Appearance>=0)
        {
            Art=12+R.Appearance;
            Start=R.Rota==1?6:R.Rota==3?8:7+R.WorkOffset%3;
            Length=R.Rota==1?16:R.Rota==3?15:18+R.WorkOffset%4-Start;
            if(R.Rota==2){Start=(R.WorkOffset%2)*12;Length=12;}
        }
        if(R.Village)
        {
            const ETrade Local[]={ETrade::Merchant,ETrade::Fishmonger,ETrade::Office,ETrade::Mechanic,ETrade::Baker,
                ETrade::Merchant,ETrade::Kitchen,ETrade::Mechanic,ETrade::Care,ETrade::Courier,ETrade::Farmer,ETrade::Household};
            Persistent=200000+R.FarmLot*8+LotResidents.FindOrAdd(R.FarmLot)++;
            Trade=Local[R.RuralTrade];Job=VillageLife::Work[R.RuralTrade];
            if(R.Rota==4){Start=5+R.WorkOffset%3;Length=14;}
            if(House){Start=7+R.WorkOffset%4;Length=7;}
        }
        if(R.Role==0)
        {
            static constexpr int HomeFrom[]={7,21,10,8,13},HomeHours[]={9,10,9,9,2};
            Start=HomeFrom[J%5];Length=HomeHours[J%5];
            if(J%5==1){Trade=ETrade::Care;Job=TEXT("夜班护工");}
            if(J%5==2){Trade=ETrade::Student;Job=TEXT("学徒");}
            if(J%5==3){Trade=ETrade::Artist;Job=TEXT("画师");}
        }
        // Pupils go to an actual school when there is one within reach.
        if(R.Role==0&&!R.Village&&Trade==ETrade::Student)
            if(const int School=NearSchool(Home)){Work=School;Start=8;Length=8;Job=TEXT("学生");}
        const bool OfficeDay=Trade==ETrade::Office&&R.Role==1&&!R.Village&&!R.OnGuard&&
            R.Service<0&&(R.Rota==0||(R.Rota==2&&R.WorkOrder>=0));
        const bool Staff=!House&&!R.Village&&R.Service<0&&!Map->ClassicFittings;
        const bool FromFlat=House&&!R.Village&&R.Service<0&&!Map->ClassicFittings&&Work!=Home;
        int PreviousHome=0,RemoteChoice=0;
        if(Staff&&Lookup.Contains(Work))
        {
            // Some outlying districts have no city flats. Their village
            // houses have real porches and may be much closer than the
            // district's one apartment building across the island.
            const FVector BasePoint=Sites[Lookup.FindChecked(Work)].Point;
            const auto* Existing=Lookup.Find(Home);
            const bool Local=Home!=Work&&Existing&&Sites[*Existing].Type==ESpot::Housing&&
                FVector::DistSquared2D(BasePoint,Sites[*Existing].Point)<=24500.*24500.;
            if(!Local)PreviousHome=Home;
            double BestScore=MAX_dbl;
            if(OfficeDay||!Local)for(const auto& Flat:Sites)
            {
                if(Flat.Type!=ESpot::Housing||Flat.Id==Work)continue;
                const double Distance=FVector::Dist2D(BasePoint,Flat.Point);
                if(Local&&(Distance>24500.||!Flat.Door))continue;
                uint32 Draw=uint32(Persistent)*2654435761u+uint32(Flat.Id)*2246822519u;
                Draw=(Draw^(Draw>>16))*3266489917u;
                const double Score=Distance+FMath::Abs(BasePoint.Z-Flat.Point.Z)*2.+
                    OfficeHouseholds.FindRef(Flat.Id)*140.+double(Draw%11000u)+(Foyers.Contains(Flat.Id)?0.:6000.);
                if(Score<BestScore){Home=Flat.Id;BestScore=Score;}
            }
            if(!Local&&Lookup.Contains(Home)&&
               FVector::DistSquared2D(BasePoint,Sites[Lookup.FindChecked(Home)].Point)>31000.*31000.)
            {
                if(!RemoteHomes.Contains(Work))
                    OnTheWay::ReachableHomes(*this,Sites[Lookup.FindChecked(Work)],Sites,RemoteHomes.Add(Work));
                int TravelScore=MAX_int32;
                const int FirstChoice=Home;
                for(const FIntPoint& Choice:RemoteHomes.FindChecked(Work))
                {
                    const int WalkCost=Choice.Y+180*OfficeHouseholds.FindRef(Choice.X);
                    if(WalkCost<TravelScore){TravelScore=WalkCost;Home=Choice.X;}
                }
                if(FirstChoice!=Home&&FirstChoice!=Work)RemoteChoice=FirstChoice;
            }
            ++OfficeHouseholds.FindOrAdd(Home);
        }
        auto& O=Person(Key,Persistent,Home,Work,Trade,Job,Start*60,Length*60,Art);
        // Stable flex-time for civilian flats and offices. Stagger people
        // sharing a landing, keep the same number of paid minutes, and
        // leave all staffed services and transport timetables alone.
        const bool Flexible=Map->ClassicFittings&&!R.Village&&!R.OnGuard&&R.Service<0&&
            R.Appearance<0&&(R.Role==0||R.Role==1);
        // Imported office work orders also commute. Keep shift coverage for
        // shops, guards and the round-the-clock rota, and leave cars on their timetable.
        if(Flexible||OfficeDay||FromFlat)
        {
            O.FlexStart=O.Begin;
            O.Begin+=((Persistent%31)*7+(Door%31)*5)%31-15;
        }
        if(R.Village)O.Name=Resident(Persistent);
        O.Flat=Map->ClassicFittings&&R.Role==0?J:R.FlatOrder;
        O.FixedPost=true;O.Station=R.A;O.HomePost=House;
        if(const int* SiteIndex=Lookup.Find(Door))
        {
            auto& Address=Sites[*SiteIndex];
            if(EntryWays.Legs.IsValidIndex(Address.EntranceWay))
            {
                const auto& LobbyLeg=EntryWays.Legs[Address.EntranceWay];
                const FVector EntrancePoint=EntryWays.Point(LobbyLeg,LobbyLeg.Count-2);
                const FVector Inward=(LobbyLeg.Anchor-EntrancePoint).GetSafeNormal2D();
                const FVector Rel=R.A-EntrancePoint;
                if((Rel|Inward)>0.&&Rel.SizeSquared2D()<6000.*6000.)
                {
                    auto& Span=Address.InteriorSpan;
                    Span.X=FMath::Max(Span.X,Rel|Inward);
                    Span.Y=FMath::Max(Span.Y,FMath::Abs(Rel|FVector(-Inward.Y,Inward.X,0.)));
                }
            }
        }
        if(FromFlat)
        {
            // Use the shared lobby, without assigning a furnished flat's
            // breakfast animation or a desk to this public threshold.
            if(const int* Approach=Foyers.Find(Home))O.HomeCm=EntryWays.Effort(*Approach);
            if(const int* Approach=Foyers.Find(Work))O.WorkCm=EntryWays.Effort(*Approach);
        }
        if(OfficeDay||Staff)
        {
            O.FormerDoor=PreviousHome;
            O.FormerRemoteHome=RemoteChoice;
            O.WorkWay=EntryWays.Target(R.A,Work,FEntryWays::Office);
            O.OfficeEntrance=OfficeDay&&O.WorkWay<0&&!Map->ClassicFittings;
            if(const int* Approach=Foyers.Find(Work))O.WorkWay=*Approach;
            O.WorkCm=EntryWays.Effort(O.WorkWay);
            if(const int* Approach=Foyers.Find(Home))
            {
                O.HomeWay=*Approach;
                O.HomeCm=EntryWays.Effort(O.HomeWay);
            }
        }
        if(House&&Map->ClassicFittings&&!R.Village)
        {
            O.HomeWay=EntryWays.Front(J,Home);
            O.HomeCm=EntryWays.Effort(O.HomeWay);
            O.FormerDoor=LegacyDoors.FindRef(J);
        }
        if(R.Service>=0)AssignRoute(O,Transit.Plans[R.Service]);
        if(R.OnGuard){O.Art=17;O.Skin=TEXT("Q17");}
        else if(R.Appearance>=0)O.Skin=R.WorkSkin();
        else if(R.Role!=4&&R.Role!=6&&!OfficeMoves.IsEmpty()&&(Map->FabricVersion==8133||Map->ClassicFittings))
        {
            int Model=ResidentPose::Model(Art);
            if(Model==3)Model=(J+R.Door)%3;
            O.Art=12+Model;
            const int Cut=R.Role==3?1:R.Role==5?2:R.Role==1?J%2:1+(J+R.Door)%2;
            O.Skin=FString::Printf(TEXT("W%d%d"),Model,Cut);
            if(Flexible)O.Skin.AppendChar(TCHAR('a'+((uint32(O.Persistent)*2654435761u)>>29)));
        }
    }
    if((Map->FabricVersion==8133||Map->ClassicFittings)&&!OfficeMoves.IsEmpty())
    {
        // A driver or delivery worker should not borrow a patrol uniform
        // merely because the old crowd generator happened to draw rig 3.
        for(auto& O:Origins)if(!O.FixedPost&&O.Trade!=ETrade::Security)
        {
            int Model=ResidentPose::Model(O.Art);
            if(Model==3)Model=(O.Persistent+1)%3;
            const int Cut=O.Trade==ETrade::Kitchen||O.Trade==ETrade::Baker?2:
                O.Trade==ETrade::Clinic?1:(O.Persistent/3)%3;
            O.Art=12+Model;
            O.Skin=FString::Printf(TEXT("W%d%d"),Model,Cut);
            // Clothing follows the same persistent identity across the
            // street, car, meal and visit views, including after a move.
            if(O.Trade!=ETrade::Clinic&&O.Trade!=ETrade::Kitchen&&O.Trade!=ETrade::Baker)
            {
                const uint32 Colour=uint32(O.Persistent)*2654435761u;
                O.Skin.AppendChar(TCHAR('a'+(Colour>>29)));
            }
        }
    }
    IslandRoster::SharePavement(*this,Sites,Origins);
    UE_LOG(LogTemp,Display,TEXT("ISLAND layout=%d passage=%d motion=%d"),Map->FabricVersion,EntryWays.Legs.Num(),EntryWays.Motion.Num());
    EntryWays.Connect(Sites,Lookup);
    // Only the centre uses the one-metre pavement and legacy room roster.
    // The island timetable already contains a path from car to actual door.
    // Register these places after the city has allocated its meeting points.
    for(const auto& Stop:Transit.Stops)if(Stop.Shore)
    {
        const auto* LocalSite=Map->Shores.Directory.Find(Stop.Shore);
        if(!LocalSite)continue;
        auto& Venue=Sites.AddDefaulted_GetRef();
        Venue.Id=10000+Stop.Lot();
        Venue.Point=FVector(Stop.Line.Last());
        Venue.Name=Stop.Caption;
        Venue.DistrictName=Isles::Province(LocalSite->Ward);
        const int32 WardSlot=LocalSite->Ward-15;
        if(Map->Shores.Wards.IsValidIndex(WardSlot))
            Venue.DistrictName+=TEXT(" · ")+Map->Shores.Wards[WardSlot].Name;
        Venue.District=Areas.AddUnique(Venue.DistrictName);
        Venue.Type=(LocalSite->Use==TEXT("home")||LocalSite->Use==TEXT("cabin")||
            LocalSite->Use==TEXT("family"))?ESpot::Housing:ESpot::Work;
    }
    const int Expect=Origins.Num();
    Life.Bind(World.Seed,MoveTemp(Origins),MoveTemp(Sites),World.Injuries,World.Converted);
    for(auto& A:Travellers)if(!A.Police&&!A.Parked)
    {
        int I=Life.Index(A.PersonKey());
        if(I>=0)A.Art=Life.People[I].Origin.Art;
    }
    FurnishOffices(Map->ClassicFittings?Map->ClassicKit:0);
    if(!Foyers.IsEmpty())OnTheWay::ConnectShifts(*this,*Map,Life.Active);
    Life.RebuildTravel();
    Life.Advance(World.Time);
    RoomIndex.Cells.Reset();
    for(int J=0;J<Rooms.Num();++J)RoomIndex.Add(Rooms[J].A,J);
    LastHouse=FVector(1.e8,1.e8,1.e8);
    WaitingForDoor=-1;
    if(!Bedrooms.Beds.IsEmpty())AssignBeds(*Map);
    Map->PrepareResidents(!OfficeMoves.IsEmpty()&&(Map->FabricVersion==8133||Map->ClassicFittings),!Bedrooms.Beds.IsEmpty());
    // Assign only visual identities, after desk and route bindings have consumed
    // the original wardrobe codes. Armed patrols retain the officer hand rig.
    int GuardOrdinal=0;
    for(int CitizenIndex:Life.Active)
    {
        auto& Origin=Life.People[CitizenIndex].Origin;
        if(Origin.Art<0||Origin.Skin.Len()<3)continue;
        if(Origin.Art>=17&&Origin.Art<=19)
        {
            // The fixed posts have stable persistent ordering. Mobile police
            // and dispatched squads retain their original officer uniform.
            if(Origin.FixedPost&&Origin.Trade==ETrade::Security)
            {
                const int GuardMesh=7+(GuardOrdinal++%6);
                if(Map->ResidentExtras.Contains(GuardMesh))
                    Origin.Skin=ResidentPose::WithMesh(Origin.Skin,GuardMesh);
            }
            continue;
        }
        const uint32 Roll=(uint32(Origin.Persistent)*2654435761u)>>8;
        int BodyId=0;
        switch(Origin.Trade)
        {
        case ETrade::Clinic: case ETrade::Care: BodyId=1+int(Roll%2);break;
        case ETrade::Office: BodyId=3+int(Roll%2);break;
        case ETrade::Mechanic:
            BodyId=Roll%4==0?15:5+int(Roll%2);break;
        case ETrade::Security: continue;
        case ETrade::Farmer: BodyId=16+int(Roll%2);break;
        default:
            if(Roll%2)BodyId=18+int((Roll/2)%3);
            break;
        }
        if(Map->ResidentExtras.Contains(BodyId))
            Origin.Skin=ResidentPose::WithMesh(Origin.Skin,BodyId);
    }
    LastWorkMinute=Life.Minute;
    LastPlanMinute=-1;
    if(Life.Active.Num()!=Expect)
        UE_LOG(LogTemp,Error,TEXT("Incomplete resident roster %d of %d"),Life.Active.Num(),Expect);
    UE_LOG(LogTemp,Display,TEXT("RESIDENTS people=%d places=%d areas=%d appointments=%d"),Life.Active.Num(),
           Life.Places.Num(),Areas.Num(),Life.Plans.Num());
}
