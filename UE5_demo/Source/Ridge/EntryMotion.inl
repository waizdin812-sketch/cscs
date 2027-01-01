// The stair clip covers a measured half-flight. The chair clips end on
// frame zero of OfficeMotion. No per-person rig solving on the game thread.
bool FEntryWays::ReadMotion(TArray<uint8>& Bytes)
{
    if(Bytes.Num()<16)return false;
    FMemoryReader In(Bytes);
    int Tag=0,Clips=0,Models=0;
    uint32 Crc=0;
    In<<Tag<<Clips<<Models<<Crc;
    if(In.IsError()||Tag!=13823||Clips!=7||Models!=ResidentPose::Models||
       Bytes.Num()!=16+7*4+(2*133+4*65+151)*ResidentPose::Width*4||
       Crc!=FCrc::MemCrc32(Bytes.GetData()+16,Bytes.Num()-16))return false;
    Motion.Reserve((2*133+4*65+151)*ResidentPose::Width);
    for(int J=0;J<7;++J)
    {
        int N=0;In<<N;
        if(In.IsError()||N!=(J<2?133:J==6?151:65))return false;
        Start[J]=Motion.Num()/ResidentPose::Width;
        int Offset=Motion.AddUninitialized(N*ResidentPose::Width);
        In.Serialize(Motion.GetData()+Offset,N*ResidentPose::Width*4);
        if(In.IsError())return false;
        // Task 138 predates the shared vehicle bank. Keep Cabin's live ID.
        const int Kind=J<2?ResidentPose::Stairs:J==6?ResidentPose::Prepare:ResidentPose::Chair;
        for(int F=0;F<N;++F)for(int M=0;M<ResidentPose::Models;++M)
            Motion[Offset+F*ResidentPose::Width+M*ResidentPose::Palette+63*12+3]=float(Kind);
    }
    return !In.IsError()&&In.AtEnd();
}

void FEntryWays::LoadMotion()
{
    TArray<uint8> Data;
    if(!FFileHelper::LoadFileToArray(Data,*(FPaths::ProjectContentDir()/TEXT("RidgeData/Citizens/EntryMotion.bin")))||
       !ReadMotion(Data))
    {
        Motion.Empty();
        UE_LOG(LogTemp,Warning,TEXT("RESIDENTS skipped incompatible stair and chair poses"));
    }
}

namespace IndoorWays
{
// Share the game's normal latch, audio, pawn clearance and automatic
// closing. Match physical hinges once at entry. Never scan the level in Tick.
static void Thresholds(FLanwan& L,ARidgePawn& P)
{
    if(L.EntryWays.Legs.IsEmpty())return;
    TMap<FIntVector,int> DoorAt;
    TSet<int> Used;
    for(const auto& Way:L.EntryWays.Legs)
    {
        const int D=Way.Door;
        // A street stores venue identifiers. A village address can be
        // outside Doors entirely, even when the other end is a city flat.
        if(Way.Use==FEntryWays::Street||D<=0||!L.Doors.IsValidIndex(D)||Used.Contains(D))continue;
        Used.Add(D);
        const auto Key=Cell(L.Doors[D]/36.);
        for(int X=-1;X<=1;++X)for(int Y=-1;Y<=1;++Y)for(int Z=-1;Z<=1;++Z)
            DoorAt.Add(Key+FIntVector(X,Y,Z),D);
    }
    int Found=0;
    for(TActorIterator<ARidgeDoor> It(P.GetWorld());It;++It)
    {
        if(It->GetOwner()!=P.Island.Get()||It->ActorHasTag(TEXT("Flat")))continue;
        const FVector Q=It->GetActorLocation();
        const auto* D=DoorAt.Find(Cell(Q/36.));
        if(!D||!L.Doors[*D].Equals(Q,4.))continue;
        L.Transit.Gates.Add(*D,*It);
        ++Found;
    }
    UE_LOG(LogTemp,Display,TEXT("RESIDENTS linked thresholds=%d/%d clips=%d"),Found,Used.Num(),L.EntryWays.Motion.Num()/ResidentPose::Width);
}

static void Open(FLanwan& L,ARidgeDoor* Door,int Id)
{
    if(!Door)return;
    if(!Door->Opening)
    {
        Door->Toggle();
        if(Door->Opening)L.Transit.AutoClose.Add(Id,L.World.Time+38.);
    }
    else
    {
        Door->ResumeOpening();
        if(auto* Close=L.Transit.AutoClose.Find(Id))*Close=FMath::Max(*Close,L.World.Time+38.);
    }
}

// An open request can take most of a second. Stay outside the swept
// area of the panel while it turns. A late arrival that is already
// up against the leaf takes ordinary collision-tested steps back.
static bool StandClear(const FLanwan& L,const FEntryWays::FLeg& Passage,
                       bool Arriving,const FVector& Feet,FVector& Aim)
{
    const auto* Gate=L.Transit.Gates.FindRef(Passage.Door).Get();
    if(!Gate||!Gate->AwaitingClearance()||Passage.Count<2)return false;
    const FVector Sill=L.EntryWays.Point(Passage,Passage.Count-2);
    const FVector Back=(Passage.Anchor-Sill).GetSafeNormal2D()*(Arriving?-1.:1.);
    const FVector Delta=Feet-Sill;
    const double Depth=Delta|Back;
    if(Depth<0.||FMath::Abs(Delta.Z)>75.||FMath::Abs(Delta|FVector(-Back.Y,Back.X,0.))>128.)return false;
    const bool InSwing=(Gate->ClosedRotation().Vector()|Back)*Gate->OpenDegrees<0.;
    const double StandOff=InSwing?148.*Gate->GetActorScale3D().Y+38.:58.;
    if(Depth>StandOff+18.)return false;
    Aim=Feet+Back*FMath::Max(0.,StandOff-Depth);
    return true;
}

static void Pass(FLanwan& L,int Key,const FPassageSample& Step,const FVector& At)
{
    if(Step.Door>0)Open(L,L.Transit.Gates.FindRef(Step.Door).Get(),Step.Door);
    if(Step.Stage!=1||L.EntryWays.Legs[Step.Leg].Use!=FEntryWays::House)return;
    int J=Key-20000;
    if(auto* Door=L.Flats.FindRef(J).Get();Door&&FVector::DistSquared(At,Door->GetActorLocation())<244.*244.)
        Open(L,Door,-1-J);
}
}
