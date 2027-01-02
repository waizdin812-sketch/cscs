#include "IslandDirectory.h"
#include "Misc/FileHelper.h"
#include "FiveIsles.h"

void Isles::FDrive::Pose(double Along,FVector& Feet,double& Facing) const
{
    if(Nodes.IsEmpty())return;
    int32 Left=0,Right=Nodes.Num()-1;
    while(Right>Left+1)
    {
        const int32 Middle=(Left+Right)/2;
        if(Nodes[Middle].Along>Along)Right=Middle;
        else Left=Middle;
    }
    const FLaneNode& A=Nodes[Left];
    const FLaneNode& B=Nodes[Right];
    const double Mix=Right>Left?FMath::Clamp((Along-A.Along)/(B.Along-A.Along),0.,1.):0.;
    Feet=FMath::Lerp(A.Feet,B.Feet,Mix);
    Facing=A.Facing+FMath::FindDeltaAngleDegrees(A.Facing,B.Facing)*Mix;
}

// Timings of the private car routes, derived from their existing metre
// stations. Reversing direction requires a stop even in a through street.
// The schedule uses real seconds here, just like the public road curves.
void Isles::FFleetMotion::Build(const FDrive& Drive,double Cruise)
{
    const auto& Points=Drive.Nodes;
    const int32 Count=Points.Num();
    Times.Reset(Count);
    if(Count<3)return;
    Times.SetNum(Count);
    bool PreviousReverse=false;
    for(int32 K=0;K<Count-1;++K)
    {
        const auto& From=Points[K];
        const auto& To=Points[K+1];
        const double Metres=To.Along-From.Along;
        const double Bearing=FMath::DegreesToRadians(From.Facing);
        const FVector Shift=To.Feet-From.Feet;
        const bool Reverse=Shift.X*FMath::Cos(Bearing)+Shift.Y*FMath::Sin(Bearing)<0.;
        const double Turn=FMath::DegreesToRadians(FMath::Abs(FMath::FindDeltaAngleDegrees(From.Facing,To.Facing)));
        const double Maximum=FMath::Min(Reverse?1.91:Cruise,FMath::Sqrt(2.35*Metres/FMath::Max(.00001,Turn)));
        Times[K+1].Speed=Maximum;
        Times[K].Speed=FMath::Min(Times[K].Speed,Maximum);
        if(K>0&&PreviousReverse!=Reverse)
        {
            Times[K].Speed=0.;
            Times[K].Hold=.64;
        }
        PreviousReverse=Reverse;
    }
    Times.Last().Speed=0.;
    // Reachable speeds from both ends. The last leg approaching a
    // garage has no way to borrow speed from the forward manoeuvre.
    for(int32 K=1;K<Count;++K)
    {
        const double Span=Points[K].Along-Points[K-1].Along;
        Times[K].Speed=FMath::Min(Times[K].Speed,FMath::Sqrt(FMath::Square(Times[K-1].Speed)+4.28*Span));
    }
    for(int32 K=Count-2;K>=0;--K)
    {
        const double Span=Points[K+1].Along-Points[K].Along;
        Times[K].Speed=FMath::Min(Times[K].Speed,FMath::Sqrt(FMath::Square(Times[K+1].Speed)+5.48*Span));
    }
    for(int32 K=1;K<Count;++K)
    {
        const double Sum=Times[K-1].Speed+Times[K].Speed;
        // A very short legacy track may not have an intermediate
        // moving sample. It can still use the original clock.
        if(Sum<.0001){Times.Reset();return;}
        Times[K].At=Times[K-1].At+Times[K-1].Hold+2.*(Points[K].Along-Points[K-1].Along)/Sum;
    }
}

double Isles::FFleetMotion::Distance(const FDrive& Drive,double Seconds) const
{
    if(Seconds<=0.||Times.Num()<2)return 0.;
    if(Seconds>=Times.Last().At)return Drive.Length();
    int32 Left=0,Right=Times.Num()-1;
    while(Right>Left+1)
    {
        const int32 Middle=(Left+Right)/2;
        if(Times[Middle].At>Seconds)Right=Middle;
        else Left=Middle;
    }
    const auto& Start=Times[Left];
    const auto& End=Times[Right];
    const double Begin=Start.At+Start.Hold;
    const double Elapsed=FMath::Max(.0,Seconds-Begin);
    const double Speed=FMath::Lerp(Start.Speed,End.Speed,Elapsed/(End.At-Begin));
    return Drive.Nodes[Left].Along+Elapsed*.5*(Start.Speed+Speed);
}

bool Isles::FDirectory::Import(const FString& Source)
{
    if(!FPaths::FileExists(Source))return true;
    TArray<FString> Rows;
    if(!FFileHelper::LoadFileToStringArray(Rows,*Source)||Rows.Num()>120000)return false;
    TArray<FString> Fields;
    auto I=[&](int32 K){return FCString::Atoi(*Fields[K]);};
    auto D=[&](int32 K){return FCString::Atod(*Fields[K]);};
    auto P=[&](int32 K){return FVector(D(K),D(K+1),D(K+2));};
    for(const auto& Line:Rows)
    {
        Fields.Reset();
        Line.ParseIntoArray(Fields,TEXT("\t"),false);
        if(Fields.Num()<2)return false;
        const auto& Type=Fields[0];
        if(Type==TEXT("site"))
        {
            if(Fields.Num()!=13||I(1)<=0||Index.Contains(I(1)))return false;
            FSite Place;
            Place.Code=I(1);Place.Ward=I(2);Place.Use=Fields[3];Place.Title=Fields[4];
            Place.Door=P(5);Place.Facing=D(8);Place.Tags=Fields[9];Place.Opens=D(10);Place.Closes=D(11);
            Place.Storey=I(12);
            if(Place.Door.ContainsNaN()||!FWorld::Inside(Place.Door.X,Place.Door.Y)||
               Place.Ward<1||Place.Ward>65||Place.Title.IsEmpty()||Place.Use.IsEmpty()||
               Place.Opens<0.||Place.Closes>24.)return false;
            Index.Add(Place.Code,Addresses.Num());
            Addresses.Add(MoveTemp(Place));
            continue;
        }
        if(Type==TEXT("duty"))
        {
            if(Fields.Num()!=6||I(1)<=0||I(2)<0||I(2)>1||Duties.Num()>4096)return false;
            FDuty& Work=Duties.FindOrAdd(I(1));
            FDrive& Course=I(2)==0?Work.Lobby:Work.Floor;
            const FVector NextStep=P(3);
            if(NextStep.ContainsNaN()||!FWorld::Inside(NextStep.X,NextStep.Y)||Course.Nodes.Num()>=320)return false;
            double Chainage=0.,Azimuth=0.;
            if(!Course.Nodes.IsEmpty())
            {
                auto& Tail=Course.Nodes.Last();
                const FVector Segment=NextStep-Tail.Feet;
                const double Gap=Segment.Size();
                if(Gap<=.01||Gap>13.||FMath::Abs(Segment.Z)>.32)return false;
                Chainage=Tail.Along+Gap;
                Azimuth=Segment.Rotation().Yaw;
                Tail.Facing=Azimuth;
            }
            Course.Nodes.Add(FLaneNode{NextStep,Chainage,Azimuth});
            continue;
        }
        if(Type==TEXT("rotor"))
        {
            if(Fields.Num()!=9||I(1)<3000||I(1)>4095||I(2)<0||I(2)>8||
                Machines.Num()>=1024||P(3).ContainsNaN()||!FWorld::Inside(D(3),D(4))||
                !FMath::IsFinite(D(6)+D(7)+D(8))||FMath::Abs(D(7))>260.||D(8)<4.||D(8)>3000.)return false;
            Machines.Add(FMill{I(1),I(2),P(3),D(6),D(7),D(8)});
            continue;
        }
        if(Type==TEXT("auto"))
        {
            if(Fields.Num()!=15||I(1)<0||I(1)>63||Coaches.Contains(I(1)))return false;
            FCoach Motor;
            Motor.Title=Fields[2];Motor.Front=D(3);Motor.Rear=D(4);
            Motor.Nose=D(5);Motor.Tail=D(6);Motor.Side=D(7);Motor.Tyre=D(8);
            Motor.Roof=D(9);Motor.Hinge=D(10);Motor.Seat=P(11);Motor.Opening=D(14);
            if(Motor.Title.IsEmpty()||Motor.Seat.ContainsNaN()||
                !(Motor.Front>0.&&Motor.Front<Motor.Nose&&Motor.Nose<5.&&
                  Motor.Rear<0.&&Motor.Rear>Motor.Tail&&Motor.Tail> -5.&&
                  Motor.Tyre>.13&&Motor.Tyre<.86&&Motor.Side>.29&&Motor.Side<1.7&&
                  Motor.Roof>Motor.Seat.Z&&Motor.Roof<3.5&&Motor.Opening>.4&&Motor.Opening<3.&&
                  Motor.Hinge>0.&&Motor.Hinge<Motor.Front))return false;
            Coaches.Add(I(1),MoveTemp(Motor));
            continue;
        }
        if(Type==TEXT("drive"))
        {
            if(Fields.Num()!=7||I(1)< -499||I(1)>499||FMath::Abs(I(1))<100)return false;
            FDrive& Route=Drives.FindOrAdd(I(1));
            const FVector Feet=P(2);
            const double Facing=D(5),Along=D(6);
            if(Feet.ContainsNaN()||!FWorld::Inside(Feet.X,Feet.Y)||!FMath::IsFinite(Facing+Along)||
               (Route.Nodes.IsEmpty()?Along!=0.:(Along<=Route.Length()||Along-Route.Length()>8.)))return false;
            Route.Nodes.Add(FLaneNode{Feet,Along,Facing});
            continue;
        }
        if(Type==TEXT("basement"))
        {
            if(Fields.Num()!=7||I(1)<1||I(1)>65||PublicFloors.Num()>=32)return false;
            const double X=D(2),Y=D(3),DX=D(4),DY=D(5),Z=D(6);
            if(!FMath::IsFinite(X+Y+DX+DY+Z)||DX<=0.||DY<=0.||DX>55.||DY>55.||Z<0.||
                !FWorld::Inside(X-DX,Y-DY)||!FWorld::Inside(X+DX,Y+DY))return false;
            PublicFloors.Add(FBelowGrade{FBox2D(FVector2D(X-DX,Y-DY),FVector2D(X+DX,Y+DY)),Z});
            continue;
        }
        FCellar* Room=Cellars.FindByPredicate([&](const FCellar& Area){return Area.Key==I(1);});
        if(Type==TEXT("cut"))
        {
            if(Fields.Num()!=11||Room||I(1)<1||I(1)>5)return false;
            FCellar& Added=Cellars.AddDefaulted_GetRef();
            Added.Key=I(1);Added.Ward=I(2);Added.Name=Fields[3];Added.Paving=P(4);
            Added.Depth=D(7);Added.Width=D(8);Added.Length=D(9);Added.Capacity=I(10);
            if(Added.Paving.ContainsNaN()||Added.Depth<2.9||Added.Depth>4.3||Added.Capacity<1||Added.Capacity>32||
                !FWorld::Inside(Added.Paving.X,Added.Paving.Y)||Added.Paving.Z-Added.Depth<.8)return false;
            continue;
        }
        if(!Room)return false;
        if(Type==TEXT("room"))
        {
            if(Fields.Num()!=8||I(2)<0||I(2)>=31||D(6)<=D(4)||D(7)<=D(5))return false;
            FChamber& Chamber=Room->Rooms.AddDefaulted_GetRef();
            Chamber.Index=I(2);Chamber.Name=Fields[3];
            Chamber.Bounds=FBox2D(FVector2D(D(4),D(5)),FVector2D(D(6),D(7)));
        }
        else if(Type==TEXT("wall"))
        {
            if(Fields.Num()!=8)return false;
            FDivider& RoomDivider=Room->Walls.AddDefaulted_GetRef();
            RoomDivider.Visible=uint32(I(2));RoomDivider.Passage=I(3);
            RoomDivider.A=FVector2D(D(4),D(5));RoomDivider.B=FVector2D(D(6),D(7));
        }
        else if(Type==TEXT("step"))
        {
            if(Fields.Num()!=5||P(2).ContainsNaN())return false;
            Room->Trail.Add(P(2));
        }
        else return false;
    }
    for(const auto& It:Drives)
    {
        const FSite* A=Find((It.Key<0?860000:850000)+FMath::Abs(It.Key));
        const FSite* B=Find((It.Key<0?850000:860000)+FMath::Abs(It.Key));
        if(!A||!B||!Drives.Contains(-It.Key)||A->Use!=(It.Key<0?TEXT("vehicle"):TEXT("park"))||
            B->Use!=(It.Key<0?TEXT("park"):TEXT("vehicle"))||
            !Coaches.Contains(FCString::Atoi(*A->Tags))||A->Tags!=B->Tags||It.Value.Nodes.Num()<2||
            !A->Door.Equals(It.Value.Nodes[0].Feet,.015)||!B->Door.Equals(It.Value.Nodes.Last().Feet,.015))return false;
        MotorTimes.FindOrAdd(It.Key).Build(It.Value,FMath::Abs(It.Key)/100==1?10.28:4.27);
    }
    for(const auto& Site:Addresses)
    {
        if(Site.Use==TEXT("hotel"))Lodges.Add(Site.Code);
        if(Site.Use!=TEXT("guest"))continue;
        const int32 House=FCString::Atoi(*Site.Tags);
        const auto* Counter=Find(House);
        if(!Counter||Counter->Use!=TEXT("hotel")||Counter->Ward!=Site.Ward||
            (Site.Code-1000000)/10000!=House)return false;
        GuestRooms.FindOrAdd(House).Add(Site.Code);
    }
    for(auto& Inventory:GuestRooms)Inventory.Value.Sort();
    if(!LinkCounters())
    {
        UE_LOG(LogTemp,Warning,TEXT("ISLES failed to link shifts and counters in %s"),*Source);
        return false;
    }
    for(const auto& Space:Cellars)
        if(Space.Rooms.IsEmpty()||Space.Trail.Num()<4||Space.Walls.IsEmpty())return false;
    // Older islands have no street schedules. Loading addresses must
    // also work if a content update is only partway through copying.
    if(!ReadFootways(FPaths::GetPath(Source)/TEXT("Promenade.tsv")))
    {
        UE_LOG(LogTemp,Warning,TEXT("ISLES street survey didn't match %s. Local walks are disabled."),*Source);
    }
    else if(!ReadFootways(FPaths::GetPath(Source)/TEXT("Errands.tsv"),true))
    {
        UE_LOG(LogTemp,Warning,TEXT("ISLES roadside survey didn't match %s. Keeping the original street walks."),*Source);
    }
    UE_LOG(LogTemp,Display,TEXT("ISLES address book %d parcels %d cellars"),Addresses.Num(),Cellars.Num());
    return true;
}

bool Isles::FDirectory::LinkCounters()
{
    // The original market roster names the public stall. Later surveys
    // name the customer counter. Resolve either through the actual desk.
    TMap<int32,int32> MarketCounters;
    for(const auto& Window:Addresses)
    {
        FServicePoint Port;
        if(Window.Use==TEXT("activity")&&Window.Code>=2000000)
        {
            FString Unit;
            if(!Window.Tags.Split(TEXT(" "),&Port.Trade,&Unit)||Port.Trade.IsEmpty()||!Unit.IsNumeric())return false;
            Port.Office=FCString::Atoi(*Unit);
            if(Window.Code>=2400000||(Window.Code-2000000)/10!=Port.Office)return false;
        }
        else if(Window.Use==TEXT("desk")&&Window.Code>700000)
        {
            Port.Office=Window.Code-700000;
            const auto* Stall=Find(Port.Office);
            if(!Stall||Stall->Use!=TEXT("market"))continue;
            MarketCounters.Add(Port.Office,Window.Code);
            Port.Trade=TEXT("bazaar");
        }
        else continue;
        const auto* Building=Find(Port.Office);
        if(!Building||Building->Ward!=Window.Ward||!Listed(Building->Use))return false;
        Port.Window=Window.Code;
        Services.Add(Window.Code,MoveTemp(Port));
    }
    for(const auto& Post:Addresses)
    {
        if(Post.Use!=TEXT("shifts"))continue;
        if(!Post.Tags.IsNumeric())return false;
        const int32 ServiceNumber=FCString::Atoi(*Post.Tags);
        const int32* MarketCounter=MarketCounters.Find(ServiceNumber);
        const int32 WindowCode=MarketCounter?*MarketCounter:ServiceNumber;
        const auto* Window=Find(WindowCode);
        if(!Window||Window->Ward!=Post.Ward||Window->Use==TEXT("market"))
        {
            UE_LOG(LogTemp,Warning,TEXT("ISLES unresolved shift %d ward=%d service=%d counter=%d"),
                Post.Code,Post.Ward,ServiceNumber,WindowCode);
            return false;
        }
        auto& Duty=Duties.FindOrAdd(Post.Code);
        Duty.Customer=WindowCode;
        if(auto* Desk=Services.Find(WindowCode))
        {
            if(Desk->Staff)return false;
            Desk->Staff=Post.Code;
            Duty.Workplace=Desk->Office;
        }
        else if(Window->Use==TEXT("desk"))Duty.Workplace=WindowCode-700000;
        else if(Window->Use==TEXT("range")||Window->Use==TEXT("outfitter"))Duty.Workplace=WindowCode;
        else return false;
    }
    for(const auto& Pair:Duties)
    {
        const auto* Staff=Find(Pair.Key);
        const auto* Building=Find(Pair.Value.Workplace);
        if(!Staff||!Building||Building->Ward!=Staff->Ward)return false;
        for(const FDrive* Walk:{&Pair.Value.Lobby,&Pair.Value.Floor})
        {
            if(Walk->Nodes.IsEmpty())continue;
            if(Walk->Nodes.Num()<2||!Walk->Nodes[0].Feet.Equals(Staff->Door,.02))return false;
        }
    }
    UE_LOG(LogTemp,Display,TEXT("ISLES counters=%d workstations=%d"),Services.Num(),Duties.Num());
    return true;
}
