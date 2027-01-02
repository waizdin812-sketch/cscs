namespace StreetYield
{
// The route clock belongs to this resident. Return the fraction of this
// tick to spend driving. Delay the rest exactly as when they wait for the
// player. Sample the private turns instead of projecting through a bend.
static double DrivewayPace(const FLanwan& Town,const Isles::FDrive& Route,const Isles::FCarPose& Pose,
                           const Isles::FCoach& Spec,double PreviousSpeed,double Seconds,double Wanted,
                           FDrivewayTraffic* Outlook)
{
    if(Seconds<=0.||Wanted<=0.)return 1.;
    IslandTransit::FFrame Frame;
    Frame.At=Pose.Feet*100.;
    Frame.Step=FRotator(0.,Pose.Yaw,0.).Vector();
    FPreview Path;
    FVector Prior=Frame.At;
    for(double S=Pose.Travel+1.63;S<Route.Length()+1.63;S+=1.63)
    {
        FVector Point;
        double Facing=0.;
        Route.Pose(FMath::Min(S,Route.Length()),Point,Facing);
        Point*=100.;
        if(Path.Pieces.IsEmpty())
        {
            if(((Point-Prior)|Frame.Step)<0.)Frame.Step*=-1.;
        }
        else if(((Point-Prior)|Path.Pieces.Last().Axis)<0.)break; // beginning of the reversing turn
        Path.Add(Prior,Point);
        Prior=Point;
        if(Path.Length>=3530.)break;
    }
    if(Path.Pieces.IsEmpty())return 1.;
    const double Nose=100.*FMath::Max(Spec.Nose,-Spec.Tail);
    double Pace=1.;
    int32 WaitingFor=INDEX_NONE;
    for(int32 Index:Town.LocalTraffic)
    {
        const auto& Traveller=Town.Travellers[Index];
        const auto* Vehicle=Traveller.Vehicle.Get();
        if(!Vehicle)continue;
        const FVector At=Vehicle->GetComponentLocation();
        const double RangeSq=FVector::DistSquared2D(At,Frame.At);
        if(RangeSq>FMath::Square(10900.))continue;
        const auto* Plan=Town.Transit.Plans.IsValidIndex(Traveller.Service)?&Town.Transit.Plans[Traveller.Service]:nullptr;
        const bool Moving=Plan&&Plan->Active()&&!Traveller.Parked;
        if(Outlook&&Moving&&!Plan->OwnerAbsent&&Plan->PassLength<=0.&&FMath::Abs(Plan->Now.Side)<1.)
        {
            const auto* Lift=Town.Rides.Find(Traveller.Service);
            const bool Hired=Lift&&!Lift->Joined&&Lift->Track.Points.Num()>1&&
                (Lift->Phase==FRide::Driving||(Lift->Phase==FRide::Leaving&&Lift->Time>1.2));
            if(Hired||(!Lift&&Plan->Legs.IsValidIndex(Plan->Leg)&&
                            Town.Transit.Links.IsValidIndex(Plan->Legs[Plan->Leg].Drive)))
            {
                const auto Envelope=FVehicleSize::Measured(Traveller.Hull.Get());
                FStreetPath Crossing;
                if(Hired)Crossing.Passenger(Lift->Track,Lift->Along,Plan->Now,Envelope);
                else Crossing.Predict(Town.Transit,*Plan,Envelope);
                FStreetMeeting Junction;
                Junction.Find(Outlook->Approach,Crossing);
                const double Rate=Junction.Allowed(Outlook->Approach,Crossing,Outlook->Motion,*Plan,Seconds,false);
                if(Rate<Pace){Pace=Rate;WaitingFor=Index;}
                continue;
            }
        }
        if(RangeSq>FMath::Square(4270.))continue;
        const FVector Along=Moving?Plan->Now.Step:Vehicle->GetForwardVector();
        const double Speed=Moving?Plan->Now.Speed*Plan->Progress:0.;
        const auto Place=Path.At(Frame,At);
        if(Place.Ahead>Path.Length+375.)continue;
        const FDriveGap Gap(Place,Along,Speed,252.,104.,Nose,Spec.Side*100.,true,Wanted);
        if(!Gap.Occupied)continue;
        const double Range=FMath::Max(208.,Headway(Wanted,Gap.LeaderSpeed));
        const double Allowed=Wanted*FMath::Clamp(Gap.Clearance/Range,0.,1.);
        const double Limit=FollowSpeed(Allowed,FMath::Abs(PreviousSpeed),Gap.LeaderSpeed,
                                       Gap.Clearance,Seconds);
        if(Limit/Wanted<Pace){Pace=Limit/Wanted;WaitingFor=Index;}
    }
    if(Outlook)
    {
        Outlook->Motion.Blocker=WaitingFor;
        Pace=FMath::Min(Pace,Outlook->Motion.Progress+Seconds*231./FMath::Max(150.,Wanted));
    }
    return Pace;
}
}

// The chassis, both front doors and the wheels have separate pivots.
// The location and driver are saved once per car, independent of visibility.
void FLanwan::ShoreTraffic(ARidgePawn& Pawn,float Delta)
{
    ARidgeIsland* Land=Pawn.Island.Get();
    if(!Land)return;
    const auto& Gazetteer=Land->Shores.Directory;
    if(Gazetteer.Coaches.IsEmpty())return;
    const FVector Eye=Pawn.GetActorLocation()*.01;
    auto& Logbook=World.Chronicle;
    for(const auto& Entry:Gazetteer.Drives)
    {
        const int32 Number=Entry.Key;
        if(Number<0)continue;
        const auto* StartBay=Gazetteer.Find(850000+Number);
        if(!StartBay)continue;
        const int32 TypeCode=FCString::Atoi(*StartBay->Tags);
        const auto* Spec=Gazetteer.Coaches.Find(TypeCode);
        if(!Spec)continue;
        const int32 OwnerId=50000+Number;
        if(!Logbook.Locals.Contains(OwnerId))Logbook.Locals.Add(OwnerId,Isles::Motorist(Number));
        auto& Resident=Logbook.Locals.FindChecked(OwnerId);
        auto& AutoState=Logbook.Fleet.FindOrAdd(Number);
        auto& Seen=LocalCars.FindOrAdd(Number);
        if(!AutoState.Key)
        {
            AutoState.Key=Number;AutoState.Model=TypeCode;AutoState.Owner=OwnerId;
            AutoState.Park=850000+Number;
            AutoState.Feet=StartBay->Door;AutoState.Yaw=StartBay->Facing;
        }
        const double Elapsed=World.Time-AutoState.Updated;
        if(Elapsed<0.||Elapsed>900.)Resident.NextMove=0.;
        const bool Away=Resident.HP<=0||Resident.ReturnAt>World.Time;
        const auto* LocalAlarm=CoastLife.Conflict.Alerts.Find(OwnerId);
        if(LocalAlarm&&!Away&&!AutoState.Driver&&Elapsed>0.&&Elapsed<12.)Resident.NextMove+=Elapsed;
        auto Now=Isles::Journey(Gazetteer,Number,World.Time-Resident.NextMove);
        const double LastSpeed=Seen.Advance;
        Seen.Advance=0.;
        bool Projected=false;
        // Yield to the player, including when backing into a tight garage.
        if(!Away&&Now.Driving&&Now.Park==0&&Elapsed>0.&&Elapsed<12.&&AutoState.Driver==OwnerId)
        {
            const FVector Ahead=FRotator(0.,Now.Yaw,0.).UnrotateVector(Eye-Now.Feet);
            const FVector Travel=Now.Feet-AutoState.Feet;
            const double Radius=Pawn.GetSimpleCollisionRadius()*.01;
            bool Hold=FMath::Abs(Ahead.Z)<Spec->Roof+1.1&&FMath::Abs(Ahead.Y)<Spec->Side+Radius+.57&&
                Ahead.X>Spec->Tail-1.5&&Ahead.X<Spec->Nose+2.84&&FVector::DotProduct(Travel,Eye-Now.Feet)>=0.;
            for(const auto& It:Logbook.Fleet)
            {
                if(It.Key==Number||!It.Value.Driver||FVector::DistSquared(It.Value.Feet,Now.Feet)>43.)continue;
                if(FVector::DotProduct(Travel,It.Value.Feet-Now.Feet)>0.)Hold=true;
            }
            double Pace=Hold?0.:1.;
            const auto* Profile=Now.Course?Gazetteer.MotorTimes.Find(Now.Course):nullptr;
            const Isles::FDrive* ForecastRoute=nullptr;
            const double Wanted=Travel.Size2D()*2400./Elapsed;
            if(!Hold&&!LocalAlarm&&Seen.Grade>=0&&Travel.SizeSquared2D()>.0000001)
            {
                const double Clock=FMath::Fmod(World.Time-Resident.NextMove,86400.);
                const auto* Route=Gazetteer.Drives.Find(Clock>=Isles::Evening(Number)?-Number:Number);
                if(Route&&Profile)
                {
                    if(!Seen.Outlook)Seen.Outlook=MakeShared<StreetYield::FDrivewayTraffic>();
                    ForecastRoute=Route;
                    Seen.Outlook->Predict(*Route,*Profile,Now,*Spec,Wanted);
                    Projected=true;
                }
                if(Route)Pace=StreetYield::DrivewayPace(*this,*Route,Now,*Spec,LastSpeed,Elapsed/24.,Wanted,
                                                       Projected?Seen.Outlook.Get():nullptr);
            }
            if(Pace<1.)
            {
                Resident.NextMove+=Elapsed*(1.-Pace);
                Now=Isles::Journey(Gazetteer,Number,World.Time-Resident.NextMove);
                if(ForecastRoute&&Profile&&Now.Course)
                    Seen.Outlook->Predict(*ForecastRoute,*Profile,Now,*Spec,Wanted);
            }
            if(Projected)Seen.Outlook->Motion.Progress=Pace;
        }
        if(!Projected||Now.Park)Seen.Outlook.Reset();
        if(Away)
        {
            Now.Feet=AutoState.Feet;Now.Yaw=AutoState.Yaw;Now.Park=AutoState.Park;
            Now.Driving=false;Now.Transfer=0.;
        }
        else
        {
            const double Pass=FVector::DotProduct(Now.Feet-AutoState.Feet,FRotator(0.,Now.Yaw,0.).Vector());
            if(Elapsed>0.&&Elapsed<18.&&FMath::Abs(Pass)<10.)
            {
                Seen.Turns=FMath::Fmod(Seen.Turns-Pass/Spec->Tyre,2.*PI);
                Seen.Advance=FMath::Clamp(Pass*2400./Elapsed,-1200.,1200.);
            }
            AutoState.Yaw=Now.Yaw;AutoState.Feet=Now.Feet;AutoState.Park=Now.Park;
        }
        Seen.OnRoad=Now.Driving&&!Now.Park;
        AutoState.Updated=World.Time;
        AutoState.Driver=Now.Driving&&Now.Transfer>.47?OwnerId:0;
        const FTransform Chassis(FRotator(Now.Pitch,Now.Yaw,0.),Now.Feet*100.);
        const IslandActions::FTransfer Slide(Now.Transfer,-1);
        const FVector Kerb=Chassis.TransformPosition(FVector(-77.,-(Spec->Side+.862)*100.,0.));
        const FVector OnSeat=Chassis.TransformPosition(FVector(Spec->Seat.X,Spec->Seat.Y,Spec->Seat.Z-.413)*100.);
        const FVector Occupant=Slide.At(Kerb,OnSeat);
        if(!Away)
        {
            Resident.Feet=Occupant*.01;
            Resident.State=AutoState.Driver?2:Now.Park>=860000?1:0;
            Resident.Clock=World.Time;
        }
        const double Distance=FVector::DistSquared(Eye,Now.Feet);
        const bool Watch=Distance<FMath::Square(Seen.Grade<0?367.:399.);
        const int32 Detail=Watch?(Distance<FMath::Square(Seen.Grade==0?78.:68.)?0:1):-1;
        if(Seen.Grade!=Detail)
        {
            Seen.DropParts();
            Seen.Grade=Detail;
        }
        if(Watch)
        {
            const int32 First=2000+16*TypeCode+Detail;
            auto ShowPiece=[&](TWeakObjectPtr<UPrimitiveComponent>& Link,int32 Subtype,const FTransform& Local)
            {
                if(!Link.IsValid())Link=Land->MovingPart(First+Subtype);
                if(!Link.IsValid())return;
                const FTransform Pose=Local*Chassis;
                if(!Link->GetComponentTransform().Equals(Pose))Link->SetWorldTransform(Pose,false,nullptr,ETeleportType::TeleportPhysics);
            };
            ShowPiece(Seen.Shell,0,FTransform::Identity);
            if(!Spec->Bike())
            {
                for(int32 J=0;J<2;++J)
                {
                    const double Angle=J==0?Slide.Open*64.:0.;
                    ShowPiece(Seen.FrontDoors[J],2+2*J,FTransform(FRotator(0.,Angle,0.),Spec->Pivot(J)*100.));
                }
            }
            for(int32 I=0;I<4;++I)
            {
                if(Spec->Bike()&&I%2)continue;
                const double Reflect=I%2?-1.:1.;
                const FRotator Spin(Reflect*FMath::RadiansToDegrees(Seen.Turns),
                    (I%2?180.:0.)+(I<2?Now.Steering:0.),0.);
                ShowPiece(Seen.Rims[I],6,FTransform(Spin,Spec->Axle(I)*100.));
            }
            if(!Seen.Hull.IsValid())
            {
                UBoxComponent* Box=NewObject<UBoxComponent>(Land);
                Box->SetupAttachment(Land->GetRootComponent());
                Box->SetMobility(EComponentMobility::Movable);
                Box->SetBoxExtent(FVector((Spec->Nose-Spec->Tail)*48.,Spec->Side*95.,Spec->Roof*45.));
                Box->SetCollisionObjectType(ECC_WorldDynamic);
                Box->SetGenerateOverlapEvents(false);
                Box->SetCollisionResponseToAllChannels(ECR_Block);
                Box->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
                Box->ComponentTags.Add(TEXT("ShoreCar"));
                Box->RegisterComponent();
                Seen.Hull=Box;
            }
            const FVector Centre((Spec->Nose+Spec->Tail)*50.,0.,Spec->Roof*51.);
            const FTransform Position=FTransform(Centre)*Chassis;
            if(!Seen.Hull->GetComponentTransform().Equals(Position))
                Seen.Hull->SetWorldTransform(Position,false,nullptr,ETeleportType::TeleportPhysics);
        }
        if(!Away&&Distance<FMath::Square(CharacterRange::Motorist.Radius(Seen.Owner.IsValid(),Land->RecentlyVisible(Seen.Owner)))&&!Cabin.IsEmpty()&&!Moves.IsEmpty())
        {
            constexpr int32 StreetOutfits[]={18,4,20,3,19};
            const uint32 WardrobeSeed=uint32(Number)*0x814769dbu+uint32(Resident.Crew)*227u;
            const int32 Costume=StreetOutfits[(WardrobeSeed^(WardrobeSeed>>16))%uint32(UE_ARRAY_COUNT(StreetOutfits))];
            const FString Nameplate=ResidentPose::WithMesh(TEXT("Q12"),Land->ResidentExtras.Contains(Costume)?Costume:0);
            const bool Mount=Now.Driving&&Now.Transfer>.001;
            const bool FacingThreat=LocalAlarm&&!Mount&&!Now.Driving;
            const bool ReturningFire=FacingThreat&&ShoreSight(Pawn,Occupant,*LocalAlarm);
            const int Resting=FacingThreat&&!ReturningFire?ResidentPose::Cover:ResidentPose::Idle;
            const int IdleFrame=ClipStart[Resting]+int32(World.Time*.88+Number)%FMath::Max(1,ClipCount[Resting]);
            const FRotator TurnTo=ReturningFire?(Pawn.GetPawnViewLocation()-Occupant-FVector(0.,0.,143.)).Rotation():
                FRotator(0.,FacingThreat?Seen.Heading:Now.Yaw+89.*(1.-Slide.Turn),0.);
            const double OldYaw=Seen.Heading;
            const double Arc=FMath::Max(0.,double(Delta))*319.;
            Seen.Heading=FacingThreat?OldYaw+FMath::Clamp(FMath::FindDeltaAngleDegrees(OldYaw,TurnTo.Yaw),-Arc,Arc):TurnTo.Yaw;
            Land->StreetPose(Seen.Owner,Nameplate,Occupant,float(Seen.Heading),
                Mount?Cabin.GetData():Moves.GetData(),Mount?Slide.Frame:IdleFrame,Delta>0.,
                float(TurnTo.Pitch),142.7f,0,Mount?nullptr:&Resident,ReturningFire);
            if(Seen.Owner&&!Mount&&!Now.Driving)
                CoastLife.Conflict.Place(OwnerId,Occupant,Nameplate,Seen.Heading);
        }
        else if(Seen.Owner)Land->StreetPose(Seen.Owner,FString(),FVector::ZeroVector,0.f,nullptr,0,false);
    }
}
