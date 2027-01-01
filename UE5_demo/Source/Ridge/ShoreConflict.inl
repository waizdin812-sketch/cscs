// Local contacts and wounds for the outer shores. Staff, residents and
// drivers keep their own roster. Never put these IDs into the central
// island's resident index or an adventurer's expedition.
bool FLanwan::ShoreImpact(ARidgePawn& Visitor,int32 LocalId,const FVector& Point,const FVector& Ray,
                          int32 Injury,bool HeadStrike)
{
    auto& Hazard=CoastLife.Conflict;
    auto& Ledger=World.Chronicle;
    auto* Patient=Ledger.Locals.Find(LocalId);
    const auto* Contact=Hazard.Contacts.Find(LocalId);
    const auto* IslandActor=Visitor.Island.Get();
    auto* Realm=Visitor.GetWorld();
    if(!Patient||!Contact||!IslandActor||!Realm||Patient->HP<=0||Training.Active())return false;
    const double Now=World.Time;
    const auto* Fight=Hazard.Alerts.Find(LocalId);
    const bool Incident=!Contact->Restrained&&(Contact->ArmedIncident||(Fight&&Fight->Intervention(Now)));
    const bool Ongoing=Fight&&Fight->Defending(Now);
    const bool Serious=Isles::FShoreConflict::Injure(*Patient,Injury,Now);
    Visitor.Confirm(Point,Ray,HeadStrike,Serious,true);
    if(Serious)
    {
        auto& Aid=Hazard.Fallen.FindOrAdd(LocalId);
        Aid.Patient=*Contact;
        Aid.Start=Now;
        Hazard.Alerts.Remove(LocalId);
        CoastLife.NextDraw=-1.;
    }
    if(Contact->ArmedIncident&&!Contact->Restrained)
    {
        for(const auto& Report:Ledger.Reports)if(Report.Value.Member==LocalId)
        {
            Isles::Telephone(Ledger,IslandActor->Shores.Directory,Report.Key,Now,true);
            break;
        }
    }
    const FVector Origin=Visitor.GetPawnViewLocation();
    FCollisionQueryParams Sight(SCENE_QUERY_STAT(ShoreWitness),false,&Visitor);
    for(const auto& Other:Hazard.Contacts)
    {
        const bool Struck=Other.Key==LocalId;
        if(!Struck&&FVector::DistSquared(Other.Value.Feet,Point)>FMath::Square(1620.))continue;
        const auto* Bystander=Ledger.Locals.Find(Other.Key);
        if(!Bystander||Bystander->HP<=0||Other.Value.Restrained)continue;
        const FVector Eyes=Other.Value.Feet+FVector(0.,0.,151.);
        if(!Struck&&Realm->LineTraceTestByChannel(Eyes,Point,ECC_Visibility,Sight))continue;
        const bool Ally=Patient->Crew>0&&Patient->Crew==Bystander->Crew;
        const bool Clear=(Struck||Ally)&&!Realm->LineTraceTestByChannel(Eyes,Origin,ECC_Visibility,Sight);
        Hazard.React(*Bystander,Now,Struck,Clear);
    }
    if(Incident)
    {
        if(!Ongoing||Serious)Say(Serious?TEXT("持枪者已倒下，警方已接警"):TEXT("已报告持枪威胁，请远离交火地点"));
        return true;
    }
    // Resistance to an earlier assault never clears the original charge.
    // Record the incident on the same dispatcher used by the old streets.
    World.LastCrime=Visitor.GetActorLocation();
    World.WantedUntil=FMath::Max(World.WantedUntil,Now+(Serious?7200.:3600.));
    if(!World.CallAt||World.CallAt<Now-7200.)World.CallAt=Now+100.;
    if(!Ongoing||Serious)
    {
        if(auto* Profile=World.People.Find(Id))Profile->Trust=FMath::Max(0,Profile->Trust-(Serious?10:1));
        Say(Serious?TEXT("有人重伤，警方已接警"):TEXT("伤人警报，巡警正在赶来"));
    }
    return true;
}

bool FLanwan::ShoreSight(ARidgePawn& Visitor,const FVector& FeetCm,const Isles::FStreetAlarm& Alarm) const
{
    // Losing sight behind a pillar must also lower the visible weapon.
    // The shot itself has a second check against cover and passers-by.
    if(!Alarm.Aiming(World.Time)||Visitor.Health<=0||Training.Active()||Blocked)return false;
    auto* Realm=Visitor.GetWorld();
    if(!Realm)return false;
    const FVector Eyes=FeetCm+FVector(0.,0.,151.);
    const FVector TargetEyes=Visitor.GetPawnViewLocation();
    if(FVector::DistSquared(Eyes,TargetEyes)>FMath::Square(Alarm.Weapon>=3?3400.:2400.))return false;
    FCollisionQueryParams Sight(SCENE_QUERY_STAT(ShoreLookout),false,&Visitor);
    return !Realm->LineTraceTestByChannel(Eyes,TargetEyes,ECC_Visibility,Sight);
}

void FLanwan::ShoreResponse(ARidgePawn& Visitor,float StepSeconds)
{
    auto* IslandActor=Visitor.Island.Get();
    auto* Realm=Visitor.GetWorld();
    if(!IslandActor||!Realm)return;
    auto& Hazard=CoastLife.Conflict;
    const double Now=World.Time;
    for(auto It=Hazard.Fallen.CreateIterator();It;++It)
    {
        auto& Aid=It.Value();
        const double Passed=Now-Aid.Start;
        if(Moves.IsEmpty()||Passed<0.||Passed>218.||FVector::DistSquared(Visitor.GetActorLocation(),Aid.Patient.Feet)>FMath::Square(11500.))
        {
            if(Aid.Body)IslandActor->StreetPose(Aid.Body,FString(),FVector::ZeroVector,0.f,nullptr,0,false);
            It.RemoveCurrent();
            continue;
        }
        constexpr int32 Pose=ResidentPose::Dead;
        const int32 Frame=ClipStart[Pose]+FMath::Min(int32(Passed),FMath::Max(0,ClipCount[Pose]-1));
        IslandActor->StreetPose(Aid.Body,Aid.Patient.Costume,Aid.Patient.Feet,
                                float(Aid.Patient.Yaw),Moves.GetData(),Frame,StepSeconds>0.f);
    }
    if(Hazard.Alerts.IsEmpty()||StepSeconds<=0.f||Training.Active()||InCar()||Visitor.Health<=0||Blocked)return;
    const auto* Profile=World.People.Find(Id);
    if(!Profile||Profile->Down||Profile->Return)return;
    const FVector Eye=Visitor.GetPawnViewLocation();
    const FVector Chest=Visitor.GetActorLocation()+FVector(0.,0.,24.);
    FCollisionQueryParams Sight(SCENE_QUERY_STAT(ShoreDefence),false,&Visitor);
    for(auto& Pair:Hazard.Alerts)
    {
        auto& Alarm=Pair.Value;
        if(!Alarm.Defending(Now)||Alarm.NextShot>Now||Alarm.Ready>Now)continue;
        const auto* Contact=Hazard.Contacts.Find(Pair.Key);
        const auto* Resident=World.Chronicle.Locals.Find(Pair.Key);
        if(!Contact||!Resident||Contact->Restrained||Resident->HP<=0||Resident->ReturnAt>Now||
           Alarm.Weapon!=Isles::FShoreConflict::Equipped(*Resident))continue;
        if(!ShoreSight(Visitor,Contact->Feet,Alarm))continue;
        const FVector Shoulder=Contact->Feet+FVector(0.,0.,141.);
        const FVector ToPlayer=Chest-Shoulder;
        const double Gap=ToPlayer.Size();
        const double Error=FMath::FindDeltaAngleDegrees(Contact->Yaw,ToPlayer.Rotation().Yaw);
        const bool LongArm=Alarm.Weapon>=3;
        if(Gap>(LongArm?3220.:2220.)||Gap<45.||FMath::Abs(ToPlayer.Z)>.508*Gap||
           !Alarm.CanFire(Now,Error,true))continue;
        const bool Clear=!Realm->LineTraceTestByChannel(Shoulder,Chest,ECC_Visibility,Sight)&&
            !Realm->LineTraceTestByChannel(Shoulder,Eye,ECC_Visibility,Sight)&&
            !Hazard.Shielded(Pair.Key,Shoulder,Chest);
        if(!Alarm.CanFire(Now,Error,Clear))continue;
        const int32 Piece=Isles::RetailChoice(Alarm.Weapon);
        if(Piece>=0||!RidgeArmory().IsValidIndex(-1-Piece))continue;
        const auto& Definition=RidgeArmory()[-1-Piece];
        const FRidgeBallistics Gun=FRidgeBallistics::For(Definition.Key,Definition.Group);
        const FVector Muzzle=Shoulder+ToPlayer.GetSafeNormal()*FMath::Min(63.,.55*Gap);
        PeerGunSound(Visitor,Muzzle,Piece,!LongArm,false);
        Alarm.Discharge(Now,Gun.Interval);
        // Allow distance, movement and recoil to affect the result, using
        // a private draw so an exchange cannot change the daily schedule.
        const double MotionPenalty=FMath::Clamp(Visitor.GetVelocity().Size2D()/1050.,0.,.43);
        const double Chance=FMath::Clamp(.94-Gap*.000217-MotionPenalty-.08*double(Alarm.Sequence%3),.17,.93);
        FRandomStream ShotRoll(int32(uint32(Pair.Key)*709u+uint32(Alarm.Sequence)*71u+GetTypeHash(Alarm.Ready)));
        if(ShotRoll.FRand()<Chance)
        {
            const int32 Damage=Gun.Loss(float(Gap),1.f,LongArm?.39f:.58f);
            Hurt(Visitor,Damage);
            if(Visitor.Health<=0)break;
        }
    }
}

