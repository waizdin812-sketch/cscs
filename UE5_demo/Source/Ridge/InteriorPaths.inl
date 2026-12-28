// Colliders, furniture and walkways come from the same map revision.
// A mismatched file leaves the normal street search in charge.
namespace IndoorWays
{
static FIntVector Cell(FVector Q)
{
    return FIntVector(FMath::RoundToInt(Q.X),FMath::RoundToInt(Q.Y),FMath::RoundToInt(Q.Z));
}
static FIntPoint Pair(int A,int B){return FIntPoint(FMath::Min(A,B),FMath::Max(A,B));}
constexpr double SeatTime=285.; // equivalent flat walking distance in cm
constexpr double Stairs=1.62;
}

int FEntryWays::Target(const FVector& Position,int Door,int Use)const
{
    const int* I=ByAnchor.Find(IndoorWays::Cell(Position));
    if(!I)return INDEX_NONE;
    const FLeg& L=Legs[*I];
    return L.Door==Door&&L.Use==Use&&L.Anchor.Equals(Position,1.)?*I:INDEX_NONE;
}

int FEntryWays::Front(int Room,int Door)const
{
    const int* I=ByRoom.Find(Room);
    return I&&Legs[*I].Door==Door?*I:INDEX_NONE;
}

int FEntryWays::Link(int A,int B)const
{
    const int* I=Roads.Find(IndoorWays::Pair(A,B));
    return I?*I:INDEX_NONE;
}

int FEntryWays::Effort(int Id)const
{
    if(!Legs.IsValidIndex(Id))return 0;
    const auto& L=Legs[Id];
    return FMath::CeilToInt(double(L.Length)+(L.Seat()?IndoorWays::SeatTime:0.));
}

bool FEntryWays::Read(TArray<uint8>& Bytes,uint32 Expected,const TArray<FVector>& Doors)
{
    if(!Expected||Bytes.Num()<20||Bytes.Num()>64*1024*1024)return false;
    FMemoryReader In(Bytes);
    int Tag=0,Entries=0,Outside=0;
    uint32 Kit=0,Crc=0;
    In<<Tag<<Entries<<Outside<<Kit<<Crc;
    if(In.IsError()||Tag!=13826||Kit!=Expected||Entries<1||Entries>50000||Outside<0||Outside>65000||
        FCrc::MemCrc32(Bytes.GetData()+20,Bytes.Num()-20)!=Crc)return false;
    const int Total=Entries+Outside;
    if(Bytes.Num()<20+Total*28)return false;
    Legs.Reserve(Total);
    Nodes.Reserve(Bytes.Num()/10);
    TMap<int,FVector> Exits;
    auto RealDoor=[&](int Id){return Id>0&&Doors.IsValidIndex(Id);};
    auto ReadXYZ=[&](FVector3f& P)
    {
        In<<P.X<<P.Y<<P.Z;
        return !In.IsError()&&!P.ContainsNaN()&&P.GetAbsMax()<500000.f;
    };
    for(int N=0;N<Total;++N)
    {
        const bool Road=N>=Entries;
        FLeg& Way=Legs.AddDefaulted_GetRef();
        Way.First=Nodes.Num();
        int Station=0;
        if(Road)
        {
            Way.Use=Street;
            In<<Way.Door<<Way.End<<Way.Count;
            if(!RealDoor(Way.Door)||!RealDoor(Way.End)||Way.Door>=Way.End||
                !Exits.Contains(Way.Door)||!Exits.Contains(Way.End))return false;
            const FIntPoint Key(Way.Door,Way.End);
            if(Roads.Contains(Key))return false;
            Roads.Add(Key,N);
        }
        else
        {
            FVector3f Position(0.f);
            In<<Way.Door<<Way.Use<<Station;
            if(!RealDoor(Way.Door)||Way.Use<House||Way.Use>Arcade||Station<0||!ReadXYZ(Position))return false;
            Way.Anchor=FVector(Position);
            In<<Way.Count;
            const auto Key=IndoorWays::Cell(Way.Anchor);
            if(ByAnchor.Contains(Key))return false;
            ByAnchor.Add(Key,N);
            if(Way.Use==House)
            {
                if(ByRoom.Contains(Station))return false;
                ByRoom.Add(Station,N);
            }
        }
        if(In.IsError()||Way.Count<(Road?2:4)||Way.Count>400||
           In.TotalSize()-In.Tell()<int64(Way.Count)*12)return false;
        double TotalLength=0;
        for(int J=0;J<Way.Count;++J)
        {
            FVector3f Q(0.f);
            if(!ReadXYZ(Q))return false;
            if(J)
            {
                const FVector3f D=Q-Nodes.Last().Point;
                const double Length=D.Size();
                if(Length<2.||Length>(Road?50000.:4500.))return false;
                const bool Climb=!Road&&D.Z>20.f;
                if(!Road&&(D.Z<-.8f||(Climb&&(FMath::Abs(D.Z-190.f)>1.f||FMath::Abs(D.Size2D()-410.f)>1.f))))return false;
                TotalLength+=Length*(Climb?IndoorWays::Stairs:1.);
            }
            Nodes.Add({Q,float(TotalLength)});
        }
        if(TotalLength>75000.)return false;
        Way.Length=TotalLength;
        const FVector First=Point(Way),Last=Point(Way,Way.Count-1);
        if(Road)
        {
            if(FVector::DistSquared(Exits.FindChecked(Way.Door),First)>1.||
               FVector::DistSquared(Exits.FindChecked(Way.End),Last)>1.)return false;
        }
        else
        {
            if(FVector::DistSquared(Doors[Way.Door],First)>255.*255.||
               FVector::DistSquared(Way.Anchor,Last)>FMath::Square(Way.Seat()?116.:12.))return false;
            if(const auto* Old=Exits.Find(Way.Door);Old&&!Old->Equals(First,1.))return false;
            Exits.Add(Way.Door,First);
        }
    }
    return !In.IsError()&&In.AtEnd();
}

void FEntryWays::Load(uint32 Expected,const TArray<FVector>& Doors)
{
    *this=FEntryWays{};
    if(!Expected)return;
    TArray<uint8> Bytes;
    const FString File=FPaths::ProjectContentDir()/TEXT("RidgeData/Citizens/ClassicPassages.bin");
    if(!FFileHelper::LoadFileToArray(Bytes,*File))return;
    if(!Read(Bytes,Expected,Doors))
    {
        *this=FEntryWays{};
        UE_LOG(LogTemp,Warning,TEXT("RESIDENTS skipped incompatible indoor walkways"));
        return;
    }
    UE_LOG(LogTemp,Display,TEXT("RESIDENTS approaches=%d flats=%d streets=%d points=%d"),
           ByAnchor.Num(),ByRoom.Num(),Roads.Num(),Nodes.Num());
}

void FEntryWays::Connect(TArray<Neighbours::FVenue>& Town,const TMap<int,int>& Lookup)const
{
    if(Legs.IsEmpty())return;
    for(const auto& K:Roads)
    {
        const int* A=Lookup.Find(K.Key.X);
        const int* B=Lookup.Find(K.Key.Y);
        if(!A||!B)continue;
        const int Cm=Effort(K.Value);
        Town[*A].Roads.Add(K.Key.Y,Cm);
        Town[*B].Roads.Add(K.Key.X,Cm);
    }
    // Room routes share the first four points from the pavement to the
    // inside of the foyer. A lunch downstairs need not go out and back.
    for(const auto& Walk:Legs)if(Walk.Use==Counter&&Walk.Count>=4)
    {
        if(const int* At=Lookup.Find(Walk.Door))
            Town[*At].FoyerCm=FMath::FloorToInt(Nodes[Walk.First+3].Arc);
    }
    for(auto& V:Town)
    {
        auto Stops=[&](TArray<Neighbours::FComputer>& S,int Use)
        {
            int Longest=0;
            for(auto& X:S)
            {
                X.Way=Target(X.Feet,V.Id,Use);
                Longest=FMath::Max(Longest,Effort(X.Way));
            }
            return Longest;
        };
        V.LunchCm=Stops(V.Takeaway,Counter);
        V.ArcadeCm=Stops(V.Computers,Arcade);
    }
}
