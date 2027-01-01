// Household motion. The character's work shift, travel and obligations decide
// when to sleep. A bed only supplies geometry, never a second copy of a person.
#include "EveningTelevision.inl"
void FIslandBedrooms::Load(const FLanwan& Island,ARidgeIsland& Map)
{
    if(Map.FabricVersion!=8133&&!Map.ClassicFittings)return;
    const auto Dir=FPaths::ProjectContentDir()/TEXT("RidgeData/Citizens");
    TArray<uint8> Binary;
    if(!FFileHelper::LoadFileToArray(Binary,*(Dir/(Map.ClassicFittings?TEXT("ClassicBeds.bin"):TEXT("RestSites.bin")))))return;
    if(Map.RegionSurvey==1&&!Map.ClassicFittings)Evening::RevisedHouseholds(Binary,Map.FabricChecksum);
    TMap<int,int> Flats,Farms,RowHouses;
    for(int J=0;J<Island.Rooms.Num();++J)
    {
        const auto& R=Island.Rooms[J];
        if(Map.ClassicFittings&&R.Role==0)Flats.Add(J,J);
        else if(R.FlatOrder>=0)Flats.Add(R.FlatOrder,J);
        if(R.HomeStyle==-2)RowHouses.Add(R.Door,J);
        if(R.Village&&!Farms.Contains(R.FarmLot))Farms.Add(R.FarmLot,J);
    }
    TArray<FIslandBed> Slots;
    {
        FMemoryReader In(Binary);
        int Tag=0,Count=0;
        In<<Tag<<Count;
        if(In.IsError()||(Tag!=13803&&Tag!=13812)||Count<1||Count>50000)return;
        Slots.Reserve(Count);
        auto Point=[&]()
        {
            FVector3f XYZ(0,0,0);
            In<<XYZ.X<<XYZ.Y<<XYZ.Z;
            if(XYZ.ContainsNaN()||XYZ.GetAbsMax()>500000.f)In.SetError();
            return FVector(XYZ);
        };
        for(int K=0;K<Count;++K)
        {
            FIslandBed B;
            int N=0;
            In<<B.Address<<B.Flat<<B.Kind<<B.Mirror<<N<<B.Yaw;
            if(Tag==13812)In<<B.Mattress;
            if(In.IsError()||B.Kind<0||B.Kind>4||B.Mirror<0||B.Mirror>2||
               !(B.Mattress>=118.f&&B.Mattress<=180.f)||
               N<2||N>6||!FMath::IsFinite(B.Yaw))return;
            B.Landing=Point();
            for(int J=0;J<N;++J)
            {
                const FVector Next=Point();
                float Length=J?B.Arc.Last()+FVector::Dist(Next,B.Path.Last()):0.;
                if(In.IsError()||Length>1800.f||(J&&Length-B.Arc.Last()<1.f))return;
                B.Path.Add(Next);B.Arc.Add(Length);
            }
            const int* Room=B.Flat>=0?Flats.Find(B.Flat):B.Kind==4?RowHouses.Find(B.Address):Farms.Find(B.Address-10000);
            if(!Room)continue;
            B.Room=*Room;
            const auto& R=Island.Rooms[*Room];
            if(B.Flat>=0||B.Kind==4)
            {
                if(B.Address!=R.Door||!(Map.ClassicFittings?R.A:R.Landing).Equals(B.Landing,6.))continue;
            }
            else if(!Map.VillagePorches.IsValidIndex(R.FarmLot)||
                    !Map.VillagePorches[R.FarmLot].Sill.Equals(B.Landing,40.))continue;
            Slots.Add(MoveTemp(B));
        }
        if(In.IsError()||!In.AtEnd()||Slots.IsEmpty())return;
    }
    if(!Map.ClassicFittings&&(Map.RegionSurvey==1||Map.RegionSurvey==2))
        Evening::Receivers(Slots,FCrc::MemCrc32(Binary.GetData(),Binary.Num()),Map.RegionSurvey==2);
    if(!FFileHelper::LoadFileToArray(Binary,*(Dir/TEXT("BedMotion.bin"))))return;
    FMemoryReader In(Binary);
    int Tag=0,Count=0,Models=0;
    In<<Tag<<Count<<Models;
    if(In.IsError()||Tag!=13812||Count!=9||Models!=ResidentPose::Models)return;
    TArray<float> Data;
    for(int I=0;I<Count;++I)
    {
        int N=0;
        In<<N;
        if(In.IsError()||N<60||N>300||In.TotalSize()-In.Tell()<int64(N)*ResidentPose::Width*4)return;
        Start[I]=Data.Num()/ResidentPose::Width;Frames[I]=N;
        int Offset=Data.AddUninitialized(N*ResidentPose::Width);
        In.Serialize(Data.GetData()+Offset,N*ResidentPose::Width*4);
        for(int J=0;J<N;++J)for(int Model=0;Model<3;++Model)
            if(Data[Offset+J*ResidentPose::Width+Model*ResidentPose::Palette+63*12+3]!=ResidentPose::Bed)return;
    }
    if(In.IsError()||!In.AtEnd())return;
    Poses=MoveTemp(Data);
    Beds=MoveTemp(Slots);
    for(const auto& Place:Map.Shores.Directory.Addresses)
    {
        if(Place.Use!=TEXT("guest"))continue;
        // Clip 2 approaches from the foot. The capsule stays at the
        // checked bedside position, away from the corridor and the door.
        auto& Stay=Beds.AddDefaulted_GetRef();
        Stay.GuestRoom=Place.Code;
        Stay.Address=-Place.Code;
        Stay.Kind=5;
        Stay.Mirror=2;
        Stay.Yaw=float(Place.Facing);
        Stay.Landing=Place.Door*100.;
        Stay.Path.Add(Stay.Landing);
        Stay.Arc.Add(0.f);
        Stay.Mattress=Place.Title.Contains(TEXT("套房"))?181.f:Place.Title.Contains(TEXT("大床"))?162.f:111.f;
    }
    for(int J=0;J<Beds.Num();++J)Index.Add(Beds[J].Path.Last()+FVector(0,0,90),J);
}

void FLanwan::AssignBeds(ARidgeIsland& Map)
{
    const auto& Life=World.Community;
    auto& D=Bedrooms;
    const int Previous=D.Homes;
    D.Homes=Life.AddressVersion;
    auto Changed=[&](int Address){return Previous<0||Life.HomeChanged.FindRef(Address)>Previous;};
    if(Previous<0)D.Owners.Reset();
    else for(const auto& B:D.Beds)
        if(B.Index>=0&&Changed(B.Address))D.Owners.Remove(Life.Key(B.Index));
    int FlatCount=0,Spare=0,Farms=0,Town=0;
    for(int J=0;J<D.Beds.Num();++J)
    {
        auto& B=D.Beds[J];
        if(B.GuestRoom||!Changed(B.Address))continue;
        const auto* Candidates=Life.Households.Find(B.Address);
        int Person=-1,Best=MIN_int32;
        if(Candidates)for(int I:*Candidates)
        {
            const auto& C=Life.People[I];
            const int Key=C.Origin.Key;
            if(!C.Alive()||C.Origin.Art<0||ResidentPose::Model(C.Origin.Art)>=3||
               (!C.Origin.FixedPost&&C.Origin.Flat<0)||D.Owners.Contains(Key))continue;
            // A linked co-tenant gets the second room of that flat. Never
            // take another household's bed just because it is streamed in.
            if(B.Flat>=0&&C.Origin.Flat>=0&&C.Origin.Flat!=B.Flat&&C.Home==C.Origin.Home)continue;
            int Priority=0;
            if((B.Kind==0||B.Kind==4)&&B.Room==Key-20000)Priority+=500;
            if(C.Origin.Flat>=0&&C.Origin.Flat==B.Flat)Priority+=240;
            if(B.Kind==2&&C.Origin.HomePost)Priority+=300;
            if(B.Kind==3&&C.Work==B.Address)Priority+=250;
            if(C.Home!=C.Origin.Home)Priority+=180;
            if(C.Tie(Life.Index(20000+B.Room)))Priority+=60;
            Priority+=(C.Persistent+J*71)%31;
            if(Priority>Best){Best=Priority;Person=I;}
        }
        if(Person!=B.Index)
        {
            if(B.Television.Viewer)Map.StreetPose(B.Television.Viewer,FString(),B.Television.Seat,0,nullptr,0,false);
            if(B.Figure)Map.StreetPose(B.Figure,FString(),B.Feet,0,nullptr,0,false);
            B.Index=Person;B.Phase=-1;B.Stamp=-1;B.AirAt=-1;
        }
        if(Person<0)continue;
        D.Owners.Add(Life.Key(Person),J);
        if(B.Kind==0)++FlatCount;
        else if(B.Kind==1)++Spare;
        else if(B.Kind==4)++Town;
        else ++Farms;
    }
    if(Previous<0)UE_LOG(LogTemp,Display,TEXT("HOUSEHOLDS beds=%d primary=%d secondary=%d country=%d rows=%d"),
        D.Beds.Num(),FlatCount,Spare,Farms,Town);
}

namespace Evening
{
// Walking speed is measured in centimetres per real second. The authored
// lower-body gait advances by distance, including when the observer arrives
// halfway through a walk. A short planted turn joins the bed's side.
static void Walk(FIslandBed& B,double Along,bool Outward,double Turn)
{
    int J=1;
    while(J+1<B.Path.Num()&&B.Arc[J]<Along)++J;
    FVector A=B.Path[J-1],Z=B.Path[J];
    const double Span=B.Arc[J]-B.Arc[J-1];
    double U=FMath::Clamp((Along-B.Arc[J-1])/Span,0.,1.);
    B.Feet=FMath::Lerp(A,Z,U);
    FVector Look=(Z-A).GetSafeNormal2D();
    if(J+1<B.Path.Num()&&U>.70)
        Look=FMath::Lerp(Look,(B.Path[J+1]-Z).GetSafeNormal2D(),(U-.7)/.6);
    if(J>1&&U<.30)
        Look=FMath::Lerp(Look,(A-B.Path[J-2]).GetSafeNormal2D(),(.3-U)/.6);
    double Yaw=(Outward?-Look:Look).Rotation().Yaw;
    const double Face=B.Yaw+(B.Mirror==2?0.:B.Mirror?90.:-90.);
    B.Angle=Yaw+FMath::FindDeltaAngleDegrees(Yaw,Face)*Turn;
}
}

void FLanwan::RestTick(ARidgePawn& P)
{
    auto* Map=P.Island.Get();
    auto* Scene=P.GetWorld();
    auto& D=Bedrooms;
    auto& Life=World.Community;
    if(!Map||!Scene||!Life.Bound||D.Beds.IsEmpty()||Moves.IsEmpty())return;
    if(D.Homes!=Life.AddressVersion)AssignBeds(*Map);
    const double Now=World.Time;
    const FVector Here=P.GetActorLocation();
    if(FVector::DistSquared2D(D.Center,Here)>385.*385.||FMath::Abs(Here.Z-D.Center.Z)>80.)
    {
        D.Center=Here;
        auto Close=[&](int J)
        {
            const FVector Point=D.Beds[J].Path.Last();
            return FVector::DistSquared2D(Point,Here)<FMath::Square(CharacterRange::Sleeper.Cm(true)+400.)&&FMath::Abs(Point.Z+90.-Here.Z)<288.;
        };
        for(int J:D.Nearby)if(!Close(J))
        {
            auto& B=D.Beds[J];
            if(B.Index>=0)
            {
                const auto& O=Life.People[B.Index].Origin;
                Leave(P,O.Key,B.Television.Viewer,B.Television.Seat,B.Television.Heading,O.Skin,O.Art);
                Leave(P,O.Key,B.Figure,B.Feet,B.Angle,O.Skin,O.Art);
            }
            B.Phase=-1;
        }
        D.Nearby.Reset();
        D.Index.Nearby(Here,[&](int J){if(Close(J))D.Nearby.Add(J);},2);
        D.Nearby.Sort([&](int X,int Y){return FVector::DistSquared(Here,D.Beds[X].Path.Last())<
                                               FVector::DistSquared(Here,D.Beds[Y].Path.Last());});
    }
    int Loading=2,Visible=0;
    for(int Idx:D.Nearby)
    {
        auto& B=D.Beds[Idx];
        if(B.Index<0||Motion.Bed==Idx)continue;
        auto& Person=Life.People[B.Index];
        const int Key=Person.Origin.Key;
        const FVector BedAnchor=B.Path.Last();
        auto Release=[&]()
        {
            Leave(P,Key,B.Figure,B.Feet,B.Angle,Person.Origin.Skin,Person.Origin.Art);
            B.Phase=-1;
        };
        if(World.Injuries.FindRef(Key)>=100)
        {
            Lay(P,Key,B.Figure,B.Feet,B.Angle,Person.Origin.Skin,Person.Origin.Art);
            B.Phase=-1;continue;
        }
        Neighbours::FRestPeriod Sleep;
        if(World.Injuries.FindRef(Key)>=100||Guests.Contains(Key)||!Life.RestAt(B.Index,Now,Sleep)||
           FMath::Abs(BedAnchor.Z+90.-Here.Z)>171.||FVector::DistSquared2D(Here,BedAnchor)>FMath::Square(CharacterRange::Sleeper.Cm(B.Figure.IsValid())))
        {Release();continue;}
        if(Fear.FindRef(Key)>Now||Cover.FindRef(Key)>Now)
        {
            if(!Sleep.Interrupted)Person.Roused=Now;
            Sleep.Interrupted=true;Sleep.Wake=Person.Roused;
        }
        const bool Rush=Sleep.Interrupted&&Fear.FindRef(Key)>Now;
        const int Base=3*B.Mirror;
        const double Span=B.Arc.Last();
        constexpr double Speed=129.;
        const double Approach=Span/Speed+.48;
        const double Elapsed=(Now-Sleep.Start)/24.;
        const double Raised=(Now-Sleep.Wake)/24.*(Rush?1.75:1.);
        const double Down=D.Frames[Base]/30.;
        const double Rise=D.Frames[Base+2]/30.;
        const double Leaving=Raised-Rise;
        if(Leaving>=Approach){Release();continue;}
        const int Old=B.Phase;
        const bool Arriving=Elapsed<Approach&&Raised<0;
        const bool Going=Leaving>=0;
        const float* Data=nullptr;
        int Pose=0;
        if(Arriving||Going)
        {
            const double Distance=FMath::Clamp((Going?Approach-Leaving:Elapsed)*Speed,0.,Span);
            double Shoulder=FMath::SmoothStep(Span-60.,Span,Distance);
            Evening::Walk(B,Distance,Going,Shoulder);
            B.Phase=Going?4:0;
            int State=Distance<Span?ResidentPose::Walk:ResidentPose::Idle;
            const double Done=Going?Span-Distance:Distance;
            int Frame=ClipStart[State]+int(Done*30./Speed)%ClipCount[State];
            Pose=StrideFrame(P,Key,Person.Origin.Art,B.Feet,State,Frame);
            Data=Moves.GetData();
        }
        else
        {
            B.Phase=Raised>=0?3:Elapsed<Approach+Down?1:2;
            B.Feet=BedAnchor;B.Angle=B.Yaw;
            const int Clip=Base+B.Phase-1;
            double At=B.Phase==3?Raised:Elapsed-Approach;
            if(B.Phase==2)At=FMath::Fmod(At-Down+B.Index*.43,D.Frames[Clip]/30.);
            Pose=D.Start[Clip]+FMath::Clamp(int(At*30.),0,D.Frames[Clip]-1);
            Data=D.Poses.GetData();
        }
        const bool Change=B.Phase!=Old;
        const bool Fresh=Now-B.Stamp>42.||B.Stamp<0||Now<B.Stamp;
        B.Stamp=Now;
        if(!B.Figure)
        {
            if(Loading<=0||Visible>=10){B.Phase=Old;continue;}
            if(Rooms.IsValidIndex(Key-20000))
            {
                auto& Room=Rooms[Key-20000];
                Leave(P,Key,Room.Figure,Room.Feet,Room.Heading,Person.Origin.Skin,Person.Origin.Art);
            }
            FVector Spot=B.Feet;
            float Turn=B.Angle;
            if(!Enter(P,Key,B.Figure,Spot,Turn,B.Feet,Person.Origin.Skin,Person.Origin.Art,3960.)){B.Phase=Old;continue;}
            --Loading;
        }
        ++Visible;
        if(Rooms.IsValidIndex(Key-20000))
        {
            auto& Room=Rooms[Key-20000];
            Leave(P,Key,Room.Figure,Room.Feet,Room.Heading,Person.Origin.Skin,Person.Origin.Art);
            Room.AtDesk=false;Room.Way.Reset();
        }
        if(!B.Figure||Change||Fresh||Now>=B.Cadence)
        {
            const int Model=ResidentPose::Model(Person.Origin.Art);
            const FString SleepSkin=ResidentPose::WithMesh(FString::Printf(TEXT("H%d0"),Model),ResidentPose::MeshId(Person.Origin.Skin));
            Map->StreetPose(B.Figure,SleepSkin,B.Feet,B.Angle,Data,Pose,true,0,B.Mattress,B.LinenTone());
            B.Cadence=Now+(B.Phase==2?2.4:.795);
        }
        if(!B.Figure)continue;
        if(Fresh){B.LastSound=-1;B.AirAt=Now+26.+B.Index%64;B.NextStep=Now;}
        auto Cue=[&](const TCHAR* Name,float Gain,double Height=85.)
        {
            CueAt(P,Name,B.Feet+FVector(0,0,Height),Gain,.95f+(Key%6)*.018f,1040);
        };
        if(Change)B.LastSound=-1;
        if(B.Phase==2)
        {
            if(Now>=B.AirAt){Cue(TEXT("SleepAir"),.085f);B.AirAt=Now+118.+Person.Patient*.17;}
        }
        else if(Going||Arriving)
        {
            if(Now>=B.NextStep){Cue(TEXT("HomeFoot"),.19f,10.);B.NextStep=Now+12.8;}
        }
        else
        {
            const double T=B.Phase==1?Elapsed-Approach:Raised;
            auto AtSecond=[&](int K,double At,const TCHAR* Sound,float Gain)
            {
                if(B.LastSound<K&&T>=At)
                {
                    B.LastSound=K;
                    if(T<At+.18&&!Fresh)Cue(Sound,Gain);
                }
            };
            if(B.Phase==1)
            {
                AtSecond(0,.82,TEXT("SpringSeat"),.32f);
                AtSecond(1,2.05,TEXT("Bedding"),.45f);
            }
            else
            {
                if(!Sleep.Interrupted&&Person.AtWork(Life.Minute+Person.Origin.Journey+54))
                    AtSecond(0,0.,TEXT("RiseBeep"),.18f);
                AtSecond(1,.41,TEXT("Bedding"),.44f);
                AtSecond(2,1.74,TEXT("SpringSeat"),.32f);
                AtSecond(3,3.12,TEXT("HomeFoot"),.21f);
            }
        }
        if(Going&&(B.Flat>=0||B.Kind==4)&&Key==20000+B.Room)
        {
            auto& Room=Rooms[B.Room];
            Room.Feet=B.Feet;
            Room.Heading=B.Angle;
        }
    }
    LivingRooms(P,*Map);
    Map->BedLinen(D,Here);
}

bool FLanwan::InBed(int Key)const
{
    const int* N=Bedrooms.Owners.Find(Key);
    return N&&Bedrooms.Beds[*N].Phase>=0;
}

bool FLanwan::WakeResident(int J)
{
    int Key=20000+J;
    int I=World.Community.Index(Key);
    auto* Slot=Bedrooms.Owners.Find(Key);
    if(I<0||!Slot)return false;
    auto& Bed=Bedrooms.Beds[*Slot];
    if(Bed.Room!=J)return false;
    Neighbours::FRestPeriod Sleep;
    if(!World.Community.RestAt(I,World.Time,Sleep))return false;
    auto& C=World.Community.People[I];
    if(Bed.Phase==0||Bed.Phase==1)
    {
        Say(TEXT("屋里有窸窸窣窣的声音，等一会儿再敲吧。"));
        return true;
    }
    if(C.AvoidPlayerUntil>World.Community.Minute||C.Confidence<0||
       (C.Tired>65&&C.Loyal+C.Confidence<C.Tired))
    {
        Say(TEXT("门里传来一声含糊的回应，没听见脚步。"));
        return true;
    }
    if(!Sleep.Interrupted&&World.Time<Sleep.Wake)
    {
        C.Roused=World.Time;
        C.KnockMinute=World.Community.Minute;
        C.Tired=FMath::Min(100,C.Tired+FMath::Clamp(int((Sleep.Wake-World.Time)/1200.),2,16));
    }
    WaitingForDoor=J;
    Say(TEXT("听到里面有人起身，等一下。"));
    return true;
}

void FLanwan::AnswerAfterWaking(ARidgePawn& P)
{
    const int J=WaitingForDoor;
    if(J<0)return;
    const auto Door=Flats.FindRef(J);
    if(!Rooms.IsValidIndex(J)||!Door.IsValid()||!AtHome(J)||Fear.FindRef(20000+J)>World.Time||
       FVector::DistSquared(P.GetActorLocation(),Rooms[J].B)>510.*510.)
    {WaitingForDoor=-1;return;}
    if(InBed(20000+J))return;
    auto& R=Rooms[J];
    Guest=J;AnswerBy=World.Time+360;
    Hail.Add(20000+J,AnswerBy);
    if(!R.Figure||FVector::DistSquared2D(R.Feet,R.B)>90.*90.)return;
    if(!Door->Opening)Door->Toggle();
    WaitingForDoor=-1;
    CueAt(P,FString::Printf(TEXT("Talk%d"),J%4),R.Feet+FVector(0,0,130),.31f);
    Say(TEXT("住户  刚才睡着了，什么事？   Y  能住一晚吗？    N  没事了"));
    MessageTime=14;
}
