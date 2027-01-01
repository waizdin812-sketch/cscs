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
            if(Hold)
            {
                Resident.NextMove+=Elapsed;
                Now=Isles::Journey(Gazetteer,Number,World.Time-Resident.NextMove);
            }
        }
        if(Away)
        {
            Now.Feet=AutoState.Feet;Now.Yaw=AutoState.Yaw;Now.Park=AutoState.Park;
            Now.Driving=false;Now.Transfer=0.;
        }
        else
        {
            const double Pass=FVector::DotProduct(Now.Feet-AutoState.Feet,FRotator(0.,Now.Yaw,0.).Vector());
            if(Elapsed>0.&&Elapsed<18.&&FMath::Abs(Pass)<10.)Seen.Turns=FMath::Fmod(Seen.Turns-Pass/Spec->Tyre,2.*PI);
            AutoState.Yaw=Now.Yaw;AutoState.Feet=Now.Feet;AutoState.Park=Now.Park;
        }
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
