#include "ApartmentDoors.inl"
bool FLanwan::AtHome(int J)const
{
    if(!Rooms.IsValidIndex(J)||Rooms[J].Role!=0||World.Injuries.FindRef(20000+J)>=100)return false;
    const int Citizen=World.Community.Index(20000+J);
    if(Citizen>=0)
    {
        const auto& C=World.Community.People[Citizen];
        return C.Home==Rooms[J].Door&&!World.Community.Away(20000+J,World.Time)&&
            (C.Hurt>=55||!C.AtWork(World.Community.Minute));
    }
    int Day=int(World.Time/86400),Hour=int(World.Time/3600)%24;
    if((J+Day*7)%13==0)return false;
    if(Day%7>=5)return Hour<11||Hour>=15||J%3;
    switch(J%5)
    {
        case 0:return Hour<7||Hour>=16;
        case 1:return Hour>=7&&Hour<21;
        case 2:return Hour<10||Hour>=19;
        case 3:return Hour<8||Hour>=17;
        default:return Hour<13||Hour>=15;
    }
}
bool FLanwan::Invite(int J,int Who)
{
    if(!AtHome(J)||World.Hosted.FindRef(J)>World.Time||Fear.FindRef(20000+J)>World.Time)return false;
    int Night=int((World.Time+21600)/86400);
    const int Citizen=World.Community.Index(20000+J);
    if(Citizen>=0)
    {
        const auto& C=World.Community.People[Citizen];
        if(Who<0)
        {
            if(C.AvoidPlayerUntil>World.Community.Minute||C.Confidence<0||
               C.Sociable+C.Confidence*3-C.Tired/3<51)return false;
        }
        else
        {
            const auto* Tie=C.Tie(World.Community.Index(Who));
            if(!Tie||Tie->Grudge||Tie->Faith<49)return false;
        }
    }
    else
    {
        FRandomStream Draw(HashCombineFast(World.Edition+Night*383+J,Who+7));
        if(Draw.FRand()>.54f+.08f*FMath::Min(3,World.Memories.FindRef(20000+J)))return false;
    }
    World.Hosted.Add(J,Night*86400.+21600);
    return true;
}
void FLanwan::FlatsTick(ARidgePawn& P)
{
    const FVector Here=P.GetActorLocation();
    auto* Scene=P.GetWorld();
    for(auto It=Flats.CreateIterator();It;++It)
    {
        if(!It.Value().IsValid()||FVector::Dist(Here,Rooms[It.Key()].A)>4850)
        {
            // Building entrances belong to the streamed street. Only the
            // spawned interior leaf is owned by this proximity list.
            if(It.Value().IsValid()&&It.Value()->ActorHasTag(TEXT("Flat")))It.Value()->Destroy();
            It.RemoveCurrent();
        }
    }
    FCollisionQueryParams Query(NAME_None,false,&P);
    for(int J:NearbyRooms)
    {
        auto& R=Rooms[J];
        if(R.Role||Flats.Contains(J)||FMath::Abs(Here.Z-R.A.Z)>245||FVector::Dist2D(Here,R.A)>2900)continue;
        if(R.HomeStyle==-2)
        {
            for(TActorIterator<ARidgeDoor> It(Scene);It;++It)
                if(!It->ActorHasTag(TEXT("Flat"))&&It->GetActorLocation().Equals(R.Landing,1.))
                {
                    Flats.Add(J,*It);
                    break;
                }
            continue;
        }
        const bool Fitted=R.HomeStyle>=0&&HomeParts.IsValid();
        const FVector Axis=Fitted?FRotator(0,R.StationYaw,0).Vector():(R.B-R.A).GetSafeNormal2D();
        const FVector Right=Axis.RotateAngleAxis(90,FVector::UpVector);
        if(Axis.IsZero())continue;
        FVector Site=Fitted?R.Landing:R.B+Axis*90;
        FHitResult Hit;
        if(!Scene->LineTraceSingleByChannel(Hit,Site+FVector(0,0,60),Site-FVector(0,0,40),ECC_Pawn,Query)||
           FMath::Abs(Hit.ImpactPoint.Z-Site.Z)>17)continue;
        Site.Z=Hit.ImpactPoint.Z;
        if(Scene->OverlapBlockingTestByChannel(Site+FVector(0,0,110),Axis.Rotation().Quaternion(),ECC_Pawn,FCollisionShape::MakeBox(FVector(18,55,104)),Query))continue;
        const double Width=Fitted?HomeParts->Width:108.;
        const double Height=Fitted?HomeParts->Height:217.;
        FTransform Pose(Axis.Rotation(),Site-Right*(Width*.5));
        auto* Door=Scene->SpawnActorDeferred<ARidgeDoor>(ARidgeDoor::StaticClass(),Pose,P.Island.Get(),nullptr,ESpawnActorCollisionHandlingMethod::AlwaysSpawn);
        if(!Door)continue;
        auto* Cube=LoadObject<UStaticMesh>(nullptr,TEXT("/Engine/BasicShapes/Cube.Cube"));
        Door->Tags.Add(TEXT("Flat"));Door->Leaf->SetStaticMesh(Cube);
        Door->Leaf->SetRelativeLocation(FVector(0,Width*.5,Height*.5+(Fitted?1.4:.5)));
        Door->Leaf->SetRelativeScale3D(FVector(.055,Width*.01,Height*.01));
        Door->Leaf->SetMaterial(0,P.Island->Surfaces[6]);Door->OpenDegrees=98;
        Door->FinishSpawning(Pose);
        if(Fitted)
        {
            MountDoor(P,*Door,R.HomeStyle);
            Flats.Add(J,Door);
            break;
        }
        if(HomeParts)MountDoor(P,*Door,J%3);
        auto Detail=[&](FVector At,FVector Size,int Material,bool Fixed)
        {
            auto* Part=NewObject<UStaticMeshComponent>(Door);
            Part->SetStaticMesh(Cube);
            const auto* Finish=P.Island->IslandFinishes.Find(Material);
            Part->SetMaterial(0,Finish?Finish->Get():P.Island->Surfaces[Material].Get());
            if(!Fixed)Part->SetupAttachment(Door->GetRootComponent());
            Part->SetCollisionEnabled(Fixed?ECollisionEnabled::QueryAndPhysics:ECollisionEnabled::NoCollision);
            if(Fixed)Part->SetWorldLocationAndRotation(Pose.TransformPosition(At),Pose.GetRotation());
            else Part->SetRelativeLocation(At);
            Part->SetRelativeScale3D(Size*.01);Part->RegisterComponent();
        };
        for(int Sign:{-1,1})
        {
            Detail(FVector(0,54+Sign*59,113),FVector(13,9,226),4,true);
            Detail(FVector(0,54+Sign*92,140),FVector(11,57,280),3,true);
            if(HomeParts)continue;
            Detail(FVector(Sign*5,92,104),FVector(6,18,4),9,false);
            for(int Z:{57,160})Detail(FVector(Sign*3,54,Z),FVector(1,81,79),4,false);
        }
        Detail(FVector(0,54,222),FVector(14,112,9),4,true);
        Detail(FVector(0,54,253),FVector(11,127,53),3,true);
        Flats.Add(J,Door);break;
    }
}
// Keep contact in leaf space. Aiming into an already open frame can also
// select its door, even when the moved panel no longer intersects the ray.
void FLanwan::ReachDoor(ARidgePawn& Visitor,ARidgeDoor& Door,IslandActions::EHands Gesture)
{
    const FVector Start=Visitor.Eye->GetComponentLocation();
    const FVector End=Start+Visitor.GetControlRotation().Vector()*245.;
    FHitResult Hit;
    const FVector Target=Door.Leaf->LineTraceComponent(Hit,Start,End,FCollisionQueryParams(NAME_None,false,&Visitor))?
        Hit.ImpactPoint:Door.Leaf->Bounds.Origin;
    auto& Hands=Motion.Hands;
    Hands.Play(Gesture,Gesture==IslandActions::EHands::Knock?.94:.81,-1,
        Door.Leaf->GetComponentTransform().InverseTransformPosition(Target));
    Hands.Leaf=Door.Leaf.Get();
}

void FLanwan::Visit(ARidgePawn& P,bool Knock,bool Yes,bool No)
{
    if(!Knock&&!Yes&&!No)return;
    auto* Door=ARidgeDoor::Focus(Cast<APlayerController>(P.GetController()),false);
    if(Knock)
    {
        Guest=-1;
        for(auto& Pair:Flats)if(Door&&Pair.Value.Get()==Door){Guest=Pair.Key;break;}
        if(Guest<0){Say(TEXT("请走近住宅木门，对准门板按 F 敲门"));return;}
        CueAt(P,FString::Printf(TEXT("Tap%d"),Guest%4),Door->Leaf->GetComponentLocation(),.62f);
        ReachDoor(P,*Door,IslandActions::EHands::Knock);
        auto& R=Rooms[Guest];
        const auto* Call=World.Community.CallFor(Id);
        if(Call&&Call->AtHouse&&Call->Inside&&Call->Person==World.Community.Index(20000+Guest)&&World.Time>=60.*Call->Arrive)
        {
            if(!Door->Opening)Door->ToggleByHand(.69f);
            Hail.Add(20000+Guest,World.Time+360);
            Say(TEXT("快进来吧，等你很久了。"));Guest=-1;return;
        }
        if(AtHome(Guest)&&WakeResident(Guest)){Guest=-1;return;}
        if(!AtHome(Guest)||!R.Figure){Say(TEXT("敲了几下，屋里无人应答。"));Guest=-1;return;}
        if(!Door->Opening)Door->ToggleByHand(.69f);
        Hail.Add(20000+Guest,World.Time+360);AnswerBy=World.Time+360;
        Say(TEXT("住户  你好，有事吗？   Y  能住一晚吗？    N  没事了"));MessageTime=14;return;
    }
    if(WaitingForDoor>=0||Guest<0||World.Time>AnswerBy)return;
    int J=Guest;Guest=-1;
    if(No){Say(TEXT("住户  路上小心。"));return;}
    if(FVector::Dist(P.GetActorLocation(),Rooms[J].B)>475||!AtHome(J))return;
    int Hour=int(World.Time/3600)%24;
    if(Hour>=6&&Hour<18){Say(TEXT("住户  天还早，晚上再来问问吧。"));return;}
    if(!Invite(J,-1)){Say(TEXT("住户  今晚不方便收留你，抱歉。"));return;}
    Say(TEXT("住户  进来吧，找张空床按 F 休息。"));MessageTime=7;
    Store(P);
}

