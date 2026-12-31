// The owner of a sleeping place is the current tenant, even after moving
// house. Use that assignment for the shared living room as well.
namespace Evening
{
// Only substitute the revised route table for the matching street and
// furniture surveys. Preserve the original bedroom data as a fallback.
static void RevisedHouseholds(TArray<uint8>& Bytes,uint32 Fabric)
{
    TArray<uint8> Revised;
    const FString File=FPaths::ProjectContentDir()/TEXT("RidgeData/Weathered/Households.rdg");
    if(!FFileHelper::LoadFileToArray(Revised,*File)||Revised.Num()<24)return;
    FMemoryReader Reader(Revised);
    uint32 Magic=0,SiteCrc=0,BaseCrc=0,RevisedCrc=0;
    Reader<<Magic<<SiteCrc<<BaseCrc<<RevisedCrc;
    if(Magic!=16001||SiteCrc!=Fabric||BaseCrc!=FCrc::MemCrc32(Bytes.GetData(),Bytes.Num())||
       RevisedCrc!=FCrc::MemCrc32(Revised.GetData()+16,Revised.Num()-16))return;
    Bytes.Reset(Revised.Num()-16);
    Bytes.Append(Revised.GetData()+16,Revised.Num()-16);
}
static void Receivers(TArray<FIslandBed>& Beds,uint32 HouseholdCrc,bool Alternate)
{
    const FString File=FPaths::ProjectContentDir()/TEXT("RidgeData/Weathered")/
        (Alternate?TEXT("SurveyReceivers.rdg"):TEXT("Receivers.rdg"));
    TArray<uint8> Bytes;
    if(!FFileHelper::LoadFileToArray(Bytes,*File)||Bytes.Num()<16)return;
    FMemoryReader Reader(Bytes);
    int32 Magic=0,Count=0;
    uint32 Survey=0,Check=0;
    Reader<<Magic<<Survey<<Check<<Count;
    if(Magic!=16001||Survey!=HouseholdCrc||Count<1||Count>50000||
       Bytes.Num()!=16+Count*56||Check!=FCrc::MemCrc32(Bytes.GetData()+16,Bytes.Num()-16))return;
    TMultiMap<int32,int32> Addresses;
    for(int32 J=0;J<Beds.Num();++J)Addresses.Add(Beds[J].Address,J);
    int32 Matched=0;
    for(int32 J=0;J<Count;++J)
    {
        int32 Address=0,Flat=0,Kind=0;
        Reader<<Address<<Flat<<Kind;
        auto Point=[&Reader]()
        {
            FVector3f Value(0.f,0.f,0.f);
            Reader<<Value.X<<Value.Y<<Value.Z;
            return FVector(Value);
        };
        const FVector Landing=Point(),Screen=Point(),Seat=Point();
        float Facing=0,Width=0;
        Reader<<Facing<<Width;
        if(Reader.IsError()||Landing.ContainsNaN()||Screen.ContainsNaN()||Seat.ContainsNaN()||
           !FMath::IsFinite(Facing)||!(Width>64.f&&Width<165.f)||
           FVector::DistSquared(Seat,Screen)>FMath::Square(610.))continue;
        for(auto It=Addresses.CreateConstKeyIterator(Address);It;++It)
        {
            auto& B=Beds[It.Value()];
            if(B.Kind!=Kind||B.Flat!=Flat||!Landing.Equals(B.Landing,3.)||B.Television.Width>0||
               FVector::DistSquared(Landing,Seat)>FMath::Square(1250.))continue;
            auto& Set=B.Television;
            Set.Seat=Seat;Set.Screen=Screen;Set.Heading=Facing;Set.Width=Width;
            ++Matched;
            break;
        }
    }
    UE_LOG(LogTemp,Display,TEXT("HOUSEHOLDS televisions=%d survey=%d"),Matched,Count);
}

// Deterministic daily slots. The same person keeps the same show time when
// the room streams back in. Real commitments always take priority.
static bool ProgrammeTime(const Neighbours::FCommunity& Life,int32 Index,int32 Address,double Now)
{
    const auto& Person=Life.People[Index];
    if(!Person.Alive()||Person.Home!=Address||Person.Hurt>=55)return false;
    const int32 Minute=int32(FMath::FloorToInt(Now/60.));
    const int32 Time=Minute%1440;
    const uint32 Mix=HashCombineFast(GetTypeHash(Person.Origin.Key),GetTypeHash(Minute/1440));
    const int32 Dinner=17*60+35+int32(Mix%218u);
    const int32 Matinee=11*60+45+int32((Mix>>8)%201u);
    const bool EveningShow=((Mix>>26)%6u)!=0&&Time>=Dinner&&Time<Dinner+53+int32((Mix>>16)%67u);
    const bool Afternoon=((Mix>>23)%3u)==1&&Time>=Matinee&&Time<Matinee+33+int32(Mix%36u);
    if((!EveningShow&&!Afternoon)||Person.AtWork(Minute)||Person.OnCall(Minute)||
       Person.HomeAfter>Minute||Person.KnockMinute+4>Minute)return false;
    Neighbours::FVisit Booking;
    Neighbours::FRestPeriod Sleep;
    return !Life.VisitAt(Index,Now,Booking)&&!Life.RestAt(Index,Now,Sleep);
}
}

bool FLanwan::Watching(int Key)const
{
    const int* Slot=Bedrooms.Owners.Find(Key);
    return Slot&&Bedrooms.Beds[*Slot].Television.Viewer.IsValid();
}

void FLanwan::LivingRooms(ARidgePawn& P,ARidgeIsland& Map)
{
    const auto& Life=World.Community;
    const FVector Here=P.GetActorLocation();
    const FVector Eye=P.Eye->GetComponentLocation();
    const FCollisionQueryParams Query(NAME_None,false,&P);
    const FHomeTelevision* Closest=nullptr;
    double Best=1240.*1240.;
    int32 Choice=-1;
    bool Audible=false;
    int32 Active=0;
    const double Now=World.Time;
    for(int32 Slot:Bedrooms.Nearby)
    {
        auto& B=Bedrooms.Beds[Slot];
        auto& Set=B.Television;
        if(Set.Width<1.f)continue;
        const int32 Key=B.Index>=0?Life.Key(B.Index):-1;
        auto Release=[&]()
        {
            if(Set.Viewer&&Key>=0)Leave(P,Key,Set.Viewer,Set.Seat,Set.Heading,Life.People[B.Index].Origin.Skin,Life.People[B.Index].Origin.Art);
            Set.RefreshAt=-1.;
        };
        if(Key<0||B.Phase>=0||Motion.Bed==Slot||(Active>=8&&!Set.Viewer)||ClipCount[ResidentPose::Seated]<=0||
           FMath::Abs(Here.Z-Set.Screen.Z)>165.||FVector::DistSquared(Here,Set.Seat)>FMath::Square(1720.)||
           World.Injuries.FindRef(Key)>=55||Guests.Contains(Key)||Fear.FindRef(Key)>Now||
           Cover.FindRef(Key)>Now||Hail.FindRef(Key)>Now||(Key==20000+Guest&&AnswerBy>Now)||
           !Evening::ProgrammeTime(Life,B.Index,B.Address,Now))
        {
            Release();
            continue;
        }
        const FVector Face=FRotator(0,Set.Heading,0).Vector();
        const FVector Centre=Set.Screen-Face*3.;
        const bool Clear=!P.GetWorld()->LineTraceTestByChannel(Eye,Centre,ECC_Visibility,Query);
        if(!Set.Viewer)
        {
            const auto& O=Life.People[B.Index].Origin;
            if(Rooms.IsValidIndex(Key-20000))
            {
                auto& R=Rooms[Key-20000];
                Leave(P,Key,R.Figure,R.Feet,R.Heading,O.Skin,O.Art);
            }
            FVector Spot=Set.Seat;
            float Turn=Set.Heading;
            if(!Enter(P,Key,Set.Viewer,Spot,Turn,Set.Seat,O.Skin,O.Art))continue;
        }
        if(!Set.Viewer||Now>=Set.RefreshAt||Set.RefreshAt>Now+2.)
        {
            const auto& Origin=Life.People[B.Index].Origin;
            const int32 Clip=ResidentPose::Seated;
            const int32 Frame=ClipStart[Clip]+int32(FMath::Fmod(Now*1.25+Key*13.,double(ClipCount[Clip])));
            const FString Clothes=ResidentPose::WithMesh(FString::Printf(TEXT("Q%02d"),ResidentPose::Model(Origin.Art)),
                ResidentPose::MeshId(Origin.Skin));
            Map.StreetPose(Set.Viewer,Clothes,Set.Seat,Set.Heading,Moves.GetData(),Frame,true);
            Set.RefreshAt=Now+.8;
        }
        if(!Set.Viewer)continue;
        ++Active;
        if(Rooms.IsValidIndex(Key-20000))
        {
            auto& R=Rooms[Key-20000];
            R.AtDesk=false;
            R.Way.Reset();
        }
        const double D=FVector::DistSquared(Eye,Centre);
        if(D<Best&&FVector::DotProduct(Centre-Eye,Face)>0.)
        {
            Choice=Key;Best=D;Closest=&Set;Audible=Clear;
        }
    }
    Map.TuneIn(Closest,Choice,Life.Minute/1440,Audible);
}
