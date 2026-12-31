// One active yard per scheduled wave. The infection budget, damage, alerts
// and save data belong to the original outbreak system. No ambient spawner.
namespace Isles
{
    static bool IsYardInfected(int32 RouteKey)
    {
        return (RouteKey<=-820000&&RouteKey>=-820005)||(RouteKey<=-820100&&RouteKey>=-820105);
    }

    static bool YardClear(const FLanWorld& Ledger)
    {
        return !Ledger.Wild.ContainsByPredicate([](const FLanInfected& Body)
        {
            return Body.HP>0&&IsYardInfected(Body.DispatchRoute);
        });
    }

    static bool CompleteAlarm(FLanWorld& Ledger, const FString& Identity,int32 Desk)
    {
        auto* Earner=Ledger.People.Find(Identity);
        auto& Event=Ledger.Chronicle;
        if(!Earner||Event.Completed.Contains(Desk))return false;
        if(Desk==820099)
        {
            if(Event.Emergency!=2080||!YardClear(Ledger))return false;
        }
        else if(Desk!=820199||Event.Emergency!=3970)return false;
        Earner->Cash+=Desk==820099?245:110;
        Event.Completed.Add(Desk);
        Event.Books.FindOrAdd(Identity).Progress.FindOrAdd(Desk)++;
        Event.Restock.Add(Desk,Ledger.Time);
        return true;
    }

    // Local route in the seven-shaft building. The survivor returns along
    // the same two stair flights that the visitor used. The saved departure
    // time determines the pose even after sleeping or streaming the room.
    static FVector Refugee(const FSite& Works,double Duration,float& Azimuth)
    {
        static const FVector Path[]={
            {-3.39,10.735,-3.26},{-3.31,4.56,-3.26},{-7.244,4.56,-3.26},
            {-7.244,9.03,-3.26},{-7.244,12.23,-1.63},{-7.244,13.13,-1.63},
            {-5.204,13.13,-1.63},{-5.204,12.23,-1.63},{-5.204,9.03,0.},
            {-5.204,4.617,0.},{0.,4.617,0.},{0.,.71,0.}
        };
        double Remaining=FMath::Max(Duration,0.)*.053;
        constexpr int32 Stops=int32(UE_ARRAY_COUNT(Path));
        for(int32 J=1;J<Stops;++J)
        {
            const FVector Span=Path[J]-Path[J-1];
            const double Length=Span.Size();
            if(Remaining<Length||J==Stops-1)
            {
                const FVector Point=Path[J-1]+Span*FMath::Min(1.,Remaining/Length);
                Azimuth=float(Works.Facing-90.+Span.Rotation().Yaw);
                return Works.At(Point.Y-.912,-Point.X,Point.Z+.018);
            }
            Remaining-=Length;
        }
        return Works.Door;
    }
}

void FLanwan::AssignInfestedYard(ARidgePawn& Pawn)
{
    auto& Event=World.Chronicle;
    if(World.Wild.ContainsByPredicate([](const FLanInfected& Body){return Isles::IsYardInfected(Body.DispatchRoute);}))return;
    Event.Emergency=0;
    Event.Completed.Remove(820099);
    Event.Completed.Remove(820199);
    if(!Pawn.Island.IsValid()||!Pawn.Island->Shores.Active()||World.Wild.Num()+6>FLanWorld::WaveSize)return;
    const auto& Gazetteer=Pawn.Island->Shores.Directory;
    const FVector Arriving=Pawn.GetActorLocation();
    for(int32 Attempt=0;Attempt<2;++Attempt)
    {
        const int32 Chain=(World.Wave^World.Seed^Attempt)&1;
        const int32 Identity=Chain?3970:2080;
        const auto* Works=Gazetteer.Find(Identity);
        if(!Works||FVector::Dist2D(Works->Door*100.,Arriving)<FLanWorld::SpawnClearance)continue;
        TArray<const Isles::FSite*,TInlineAllocator<6>> Sites;
        for(int32 Item=0;Item<6;++Item)
        {
            const auto* Pocket=Gazetteer.Find(820000+100*Chain+Item);
            if(!Pocket||Pocket->Use!=TEXT("activity")||Pocket->Tags!=TEXT("alert")||
               FVector::Dist2D(Pocket->Door*100.,Arriving)<FLanWorld::SpawnClearance)break;
            Sites.Add(Pocket);
        }
        if(Sites.Num()!=6)continue;
        Event.Emergency=Identity;
        for(const auto* Pocket:Sites)
        {
            auto& Undead=World.Wild.AddDefaulted_GetRef();
            Undead.Position=Pocket->Door*100.+FVector(0.,0.,1.);
            Undead.Heading=float(Pocket->Facing);
            Undead.Goal=Pocket->At(.82,0.,.01)*100.;
            Undead.DispatchRoute=-Pocket->Code;
            Type(Undead,World.Wild.Num()-1);
        }
        return;
    }
}

void FLanwan::YardTick(ARidgePawn& Pawn,APlayerController& Controller)
{
    const auto& Gazetteer=Pawn.Island->Shores.Directory;
    const auto& Event=World.Chronicle;
    const auto* Works=Gazetteer.Find(Event.Emergency);
    const bool Mine=Event.Emergency==2080;
    const int32 Desk=Mine?820099:820199;
    const auto* Checkpoint=Gazetteer.Find(Desk);
    const FVector Shoes=(Pawn.GetActorLocation()-FVector(0,0,Pawn.GetSimpleCollisionHalfHeight()))*.01;
    const bool Nearby=Works&&Checkpoint&&FVector::DistSquared(Works->Door,Shoes)<93.*93.;
    const bool Done=Event.Completed.Contains(Desk);
    const bool Clear=Nearby&&Isles::YardClear(World);
    const double Duration=Done?World.Time-Event.Restock.FindRef(Desk):0.;
    YardHint.Reset();
    YardContact=0;
    for(int32 J=0;J<6;++J)
    {
        auto& Lamp=YardLamps[J];
        const bool Lit=Nearby&&(Mine||Done||J<2);
        if(!Lit)
        {
            if(Lamp.IsValid())Lamp->SetVisibility(false);
            continue;
        }
        if(!Lamp.IsValid())
        {
            auto* Point=NewObject<UPointLightComponent>(Pawn.Island.Get());
            Point->SetMobility(EComponentMobility::Movable);
            Point->SetCastShadows(false);
            Point->SetAttenuationRadius(688.f);
            Point->SetIntensityUnits(ELightUnits::Candelas);
            Point->SetSourceRadius(11.f);
            Point->RegisterComponent();
            Lamp=Point;
        }
        const FVector LampPosition=Mine?
            Works->At((J%3)*4.16+2.,J>=3?-.1:5.2,J>=3?-.81:2.481):
            Works->At((J/2)*7.612+3.17,J%2?9.23:-9.23,2.71);
        Lamp->SetWorldLocation(LampPosition*100.);
        Lamp->SetLightColor(Done?FLinearColor(.81f,.921f,1.f):FLinearColor(1.f,.312f,.071f));
        Lamp->SetIntensity(Done?382.f:107.f+26.f*FMath::Sin(float(FMath::Fmod(World.Time,48.)*.1309)));
        Lamp->SetVisibility(true);
    }
    if(Nearby&&Mine&&Duration<846.&&Moves.Num()&&ClipCount[ResidentPose::Crouch]>0)
    {
        float Bearing=float(Checkpoint->Facing);
        const FVector Ground=Done?Isles::Refugee(*Works,Duration,Bearing):Checkpoint->Door;
        const int32 Clip=Done?ResidentPose::Walk:ResidentPose::Crouch;
        const int32 Frame=ClipStart[Clip]+int32(FMath::Fmod(World.Time*1.25,double(FMath::Max(ClipCount[Clip],1))));
        Pawn.Island->StreetPose(MineWorker,TEXT("Q10"),Ground*100.,Bearing,Moves.GetData(),Frame,true);
    }
    else if(MineWorker)Pawn.Island->StreetPose(MineWorker,FString(),FVector::ZeroVector,0.f,nullptr,0,false);
    if(!Nearby||Panel||InCar()||Motion.Busy()||Pawn.Health<=0||Training.Active()||Inspect)return;
    if(Clear&&Done)return;
    if(!Clear)YardHint=Works->Title+TEXT("   警报中   注意附近感染者");
    if(Done)return;
    if(!Mine)YardHint=TEXT("零号冷库   进入值班室合上总电闸");
    else if(Clear)YardHint=TEXT("七号矿井   沿应急灯下到积水巷道，寻找检修员");
    if(FMath::Abs(Shoes.Z-Checkpoint->Door.Z)>.81||FVector::DistSquared(Shoes,Checkpoint->Door)>2.25*2.25)return;
    if(Pawn.GetWorld()->LineTraceTestByChannel(Pawn.Eye->GetComponentLocation(),Checkpoint->Door*100.+FVector(0.,0.,102.),
        ECC_Visibility,FCollisionQueryParams(NAME_None,false,&Pawn)))return;
    if(Mine&&!Clear){YardHint=TEXT("检修员在此避险   先清除井区的感染者");return;}
    YardContact=Desk;
    YardHint=Mine?TEXT("Y   通知检修员可以撤离"):TEXT("Y   合上总电闸，恢复库区照明");
    if(Controller.WasInputKeyJustPressed(EKeys::Y))HelpYard(Pawn);
}

bool FLanwan::HelpYard(ARidgePawn& Pawn)
{
    if(!YardContact||!Pawn.Island.IsValid())return false;
    const auto* Destination=Pawn.Island->Shores.Directory.Find(YardContact);
    const FVector Shoes=(Pawn.GetActorLocation()-FVector(0,0,Pawn.GetSimpleCollisionHalfHeight()))*.01;
    if(!Destination||FVector::DistSquared(Shoes,Destination->Door)>2.25*2.25||
       !Isles::CompleteAlarm(World,Id,YardContact))return false;
    Say(YardContact==820099?TEXT("检修员正沿原路撤离   救援酬金 245"):TEXT("照明已恢复   检修酬金 110"));
    YardHint.Reset();
    YardContact=0;
    return true;
}
