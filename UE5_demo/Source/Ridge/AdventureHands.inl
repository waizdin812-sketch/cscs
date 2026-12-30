#include "HeldItems.inl"
#include "HeldDetails.inl"
#include "CardPrint.inl"
#include "LifeHands.inl"
#include "WorkHands.inl"
#include "TravelHands.inl"
#include "DeskHands.inl"
#include "HeldMotion.inl"
#include "GloveActions.inl"

namespace RidgeHands
{
struct FGesture
{
    RidgeGloves::FPair& Pair;
    FArm& Right;
    FArm& Left;
    const ECue Cue;
    double U;
    FVector Bob;
    UProceduralMeshComponent *Prop,*Detail;
    FLoad Load;
    FGesture(RidgeGloves::FPair& Hands,ECue Type,double Phase,
        FVector Sway,UProceduralMeshComponent* Mesh,UProceduralMeshComponent* Part,const FLoad& ItemLoad)
        :Pair(Hands),Right(Hands.Right),Left(Hands.Left),Cue(Type),U(Phase),Bob(Sway),
        Prop(Mesh),Detail(Part),Load(ItemLoad)
    {
        // Park unused arms out of the frustum. Both wrists always get a valid
        // pose even after switching instantly from a different item or vehicle.
        for(FArm* Arm:{&Right,&Left})
            Arm->Pose({18,Arm->Side*22,-35},{1,-Arm->Side*.3,.33},{0,0,1},.31);
    }

    void Carry(const TOptional<FTransform>& GroundPose)
    {
        const FItemPath Path=MoveItem(Cue,U,Bob,Load,Prop,GroundPose);
        const FVector& At=Path.At;
        const FQuat& Q=Path.Q;
        const FQuat& PalmFrame=Path.PalmFrame;
        const double Grip=Path.Grip;
        if(Load.Flat)
        {
            Right.Pinch(At,Q,Load.Half,Grip);
        }
        else if(Load.Palm)
        {
            const double Gap=Right.Glove?1.22:1.79;
            Right.Pose(At+PalmFrame.RotateVector({Gap+Load.Half.Z,1.14,0}),
                PalmFrame.GetAxisY(),PalmFrame.GetAxisZ(),.08+.13*Grip,.79,0.,FVector(3,-27,-20));
        }
        else if(Load.Stem)
        {
            Right.Precision(At,Path.Tilt.Quaternion(),Right.Glove?GlovePen:BarePen,FVector(5,-28,-17));
        }
        else
        {
            const FQuat Facing=Q*FRotator(0,-75.+(Cue==ECue::Drink?39.*Path.Bite:0.),0).Quaternion();
            Right.Around(At+Q.RotateVector(Load.HandPoint),Facing,Load.Radius,Grip,false);
            if(Cue==ECue::Search)
            {
                const double Sort=Window(U,.06,.32,.42,.72);
                Left.Pose(FMath::Lerp(FVector(21,18,-32),FVector(37,12,-13),Sort),
                    {1,-.24,-.1},{0,-.96,.3},.23+Sort*.2);
            }
        }
    }

    void CarDoor(const FTransform& Car,const FTransform& Camera,int Side)
    {
        if(U<.5)
        {
            // Follow the actual rotating handle until the door starts to clear
            // the player, then release before the window swings past the arm.
            const IslandActions::FTransfer Step(U,Side);
            const FVector Normal=IslandActions::FTransfer::Rotation(Side,Step.Open).RotateVector({0,double(Side),0});
            const FVector Touch=Step.Handle(Side)+Normal*4.6+FVector(0,0,5.8);
            FVector Local=Camera.InverseTransformPosition(Car.TransformPosition(Touch))*FVector(1,-1,1);
            Local=Local.GetClampedToMaxSize(64.);
            FArm& Arm=Side>0?Left:Right;
            const double Grab=Window(U,0.,.108,.169,.252);
            const double Hold=Window(U,.056,.121,.166,.229);
            const double Release=Ease(.17,.249,U);
            FVector Rest(21,Arm.Side*17.,-36);
            Local+=FVector(-13.,9.*Arm.Side,-5.)*Release;
            const FVector Path=FMath::Lerp(Rest,Local,Grab)+FVector(-1.,2.*Arm.Side,6.)*FMath::Sin(PI*Grab);
            Arm.Pose(Path,{.94,-Arm.Side*.23,.36},{-.18,-Arm.Side*.98,.2},.13+.36*Hold,.58,0.,
                FVector(3,Arm.Side*21.,-22));
        }
        else
        {
            FArm& Arm=Side>0?Right:Left;
            const IslandActions::FTransfer Step(U,Side);
            const double Reach=Window(U,.566,.703,.829,IslandActions::FTransfer::TakeWheel);
            const double Grip=Window(U,.679,.735,.815,.867);
            const FVector Point=Step.Trim(Side).TransformPosition(IslandActions::FTransfer::Rail());
            const FVector Local=Camera.InverseTransformPosition(Car.TransformPosition(Point))*FVector(1,-1,1);
            const FVector Path=FMath::Lerp(FVector(19,Arm.Side*17,-36),Local,Reach);
            const FVector Up=Camera.InverseTransformVectorNoScale(FVector::UpVector)*FVector(1,-1,1);
            const FVector Along=FVector(1,Arm.Side*.36,.12);
            Arm.Around(Path,FRotationMatrix::MakeFromZY(Up,Along).ToQuat(),1.58,Grip,false,FVector(4,Arm.Side*23,-25));
        }
    }

    void Surface(FVector Point,bool Tracked)
    {
        const bool Knock=Cue==ECue::Knock,Pull=Cue==ECue::Pull;
        const double Reach=Window(U,.0,.31,Knock?.73:.57,.98);
        const double Turn=Window(U,.18,.43,.63,.85);
        const double Tap=Knock?FMath::Square(FMath::Sin(3.*PI*Ease(.25,.76,U))):0.;
        const double Slide=Ease(.39,.72,U);
        if(Pull)
        {
            Point.X-=4.;
            if(!Tracked)Point+=FVector(-13.,-10.,1.)*Slide;
        }
        else if(Knock)Point.X+=6.5*Tap-9.;
        else Point.X+=Tracked?-3.7:6.2*Slide;
        const FVector At=FMath::Lerp(FVector(20,-18,-33),Point,Reach)
            +FVector(2.,-2.,5.)*FMath::Sin(PI*Reach);
        if(Pull)Right.Pose(At,{1,.28,.34-Turn*.14},{-.32,.88,.4},.14+.54*Turn,.52);
        else if(Knock)Right.Pose(At,{1,.18,.42-Tap*.18},{-.23,.58,.81},.96,.25);
        else Right.Pose(At,{.31,.24,.94},{-.08,1,.10},.03,1.18);
    }

    void Work(double HeldLight=-1.,bool Far=false)
    {
        const double Lift=Window(U,0.,.26,.72,1.);
        const double Effort=Window(U,.22,.33,.62,.82);
        const double A=Ease(.22,.72,U)*PI*4.;
        const double Shift=FMath::Sin(A)*Effort;
        const bool Guard=Cue==ECue::Guard;
        FVector At(36,-5.8,-9.3),Along(.88,.42,.28),Up(-.28,-.1,1);
        double Curl=.33,Spread=.75,Pointing=0.;
        if(Cue==ECue::Punch)
        {
            const double Strike=Window(U,.23,.37,.42,.76);
            At=FMath::Lerp(FVector(24,-16,-9),FVector(49,-2,-2),Strike);
            Along=FVector(1,.24,.06);Up=FVector(0,.9,.3);Curl=.98;
        }
        else if(Guard)
        {
            At=FVector(25,-8.2,1);Along=FVector(.31,.48,.87);Up=FVector(-.2,.94,-.41);Curl=.32;
        }
        else if(Cue==ECue::Speak)
        {
            At=FVector(33,-14+2.6*Shift,-14+2.*Effort);
            Along=FVector(1,.52,.25);Up=FVector(.41,-.78,.44);Curl=.12+.09*Effort;
        }
        else if(Cue==ECue::Reach||Cue==ECue::Take)
        {
            At=FVector(43,-2.5,Cue==ECue::Take?-16.:-6.);
            Along=FVector(1,.21,-.05);Up=FVector(0,.9,.24);
            Curl=.09+.46*Ease(.35,.57,U);
        }
        else if(Cue==ECue::Light)
        {
            const double Raise=HeldLight<0.?Lift:Ease(0.,1.,HeldLight);
            const double Click=Window(U,.14,.31,.39,.59);
            At=FVector(31,-12,-10.-.48*Click)+Bob*.72;
            const FVector Handle=FMath::Lerp(FVector(19,-19,-35),At,Raise);
            const FQuat Q=FRotator(-16.+(Far?18.:16.)*Raise-2.9*Click,4,1.6*Click).Quaternion();
            if(Prop)Load.Attach(*Prop,Handle,Q);
            // Keep the thumb behind the enlarged head and the switch.
            const FQuat Axis=Q*FRotationMatrix::MakeFromZY(FVector(1,0,0),FVector(0,.84,.54)).ToQuat();
            Pair.Place(true,RidgeGloves::Flashlight[Pair.Style],Handle-Q.GetAxisX()*1.72,
                Axis,FVector(19,-38,-24));
            return;
        }
        Right.Pose(FMath::Lerp(FVector(19,-18,-34),At,Lift),Along,Up,Curl,Spread,Pointing);
        if(Guard||Cue==ECue::Punch)
        {
            const FVector Other=Guard?FVector(24,8.8,1):FVector(24,12,-9);
            Left.Pose(FMath::Lerp(FVector(18,19,-34),Other,Window(U,.03,.23,.68,.97)),
                Guard?FVector(.18,-.52,.87):FVector(.65,-.58,.18),Guard?FVector(-.2,-.94,-.41):FVector(0,-.34,.9),
                Cue==ECue::Punch?.88:.42,.54);
        }
    }
};
}

void ARidgePawn::BoothView(float Dt)
{
    const bool Use=Lan.Panel==8&&Lan.Booths.IsValidIndex(Lan.PublicPhone)&&Health>0;
    if(Use&&BoothLean<=0)
    {
        BoothIndex=Lan.PublicPhone;
        StreetView=Controller->GetControlRotation();
    }
    if(!Lan.Booths.IsValidIndex(BoothIndex)){BoothLean=0;return;}
    auto& Station=Lan.Booths[BoothIndex];
    auto* Box=Station.Mesh.Get();
    if(!Box){BoothLean=0;return;}
    const int Number=Use&&Lan.DialTime>=0&&Lan.Cards.IsValidIndex(Lan.CardIndex)?
        IslandPhone::NumberValue(Lan.Cards[Lan.CardIndex]):0;
    PhoneModel::BoothDisplay(*Box,Station.DisplayCode,Number,Number?Lan.DialTime:-1.);
    if(!Use||Lan.DialTime<0)
        if(auto* Handpiece=Station.Receiver.Get())
            Handpiece->SetRelativeLocationAndRotation(FVector(-3,16,141),FRotator::ZeroRotator);
    BoothLean=FMath::Clamp(BoothLean+Dt*(Use?2.55f:-3.1f),0.f,1.f);
    if(!Health||Lan.World.Driver==Lan.Id||FVector::DistSquared(Station.Feet,GetActorLocation())>380.*380.)
    {
        BoothLean=0;BoothIndex=-1;return;
    }
    const double Weight=RidgeHands::Ease(0.,1.,BoothLean);
    const FQuat Face=Box->GetComponentQuat()*FRotator(-17,0,0).Quaternion();
    const FVector Target=Box->GetComponentTransform().TransformPosition(FVector(-44,0,150));
    Eye->SetWorldLocation(FMath::Lerp(Eye->GetComponentLocation(),Target,Weight));
    Controller->SetControlRotation(FQuat::Slerp(StreetView.Quaternion(),Face,Weight).Rotator());
    if(!Use&&BoothLean==0)BoothIndex=-1;
}

bool ARidgePawn::AdventureView(float Dt)
{
    using namespace RidgeHands;
    auto& State=Lan.Motion;
    auto& Hands=State.Hands;
    const bool Air=GetCharacterMovement()->IsFalling();
    const float Speed=GetVelocity().Size2D();
    StrideAmount=FMath::FInterpTo(StrideAmount,Air?0.f:FMath::Min(1.f,Speed/585.f),Dt,8.f);
    HandCycle=FMath::Fmod(HandCycle+Dt*(6.3f+StrideAmount*4.1f),2.f*PI);
    AirLift=FMath::FInterpTo(AirLift,Air?FMath::Clamp(float(GetVelocity().Z)/365.f,-.61f,1.f):0.f,Dt,11.f);
    Landing=WasAirborne&&!Air?1.f:FMath::Max(0.f,Landing-5.f*Dt);
    WasAirborne=Air;
    bool ShowItem=false,ShowExtra=false,ShowHands=false,KeepRaised=false,KeepLight=false;
    UProceduralMeshComponent* Replaced=nullptr;
    ON_SCOPE_EXIT
    {
        // The inventory transaction has already spawned the world object.
        // Restore it on release or any interruption, including an early return.
        if(HiddenDrop.Get()!=Replaced)
        {
            if(HiddenDrop.IsValid())HiddenDrop->SetVisibility(true);
            HiddenDrop=Replaced;
            if(Replaced)Replaced->SetVisibility(false);
        }
        if(!KeepRaised)CarriedRise=0;
        if(!KeepLight)FlashlightRise=0;
        if(HeldMesh&&HeldMesh->IsVisible()!=ShowItem)HeldMesh->SetVisibility(ShowItem);
        if(HeldDetail&&HeldDetail->IsVisible()!=ShowExtra)HeldDetail->SetVisibility(ShowExtra);
        if(PhoneLift<=0&&DriverHands&&DriverHands->GetAttachParent()==Eye.Get()&&DriverHands->IsVisible()!=ShowHands)
            DriverHands->SetVisibility(ShowHands);
    };
    if(PhoneLift>0)
    {
        // Opening contacts interrupts the old gesture. After closing, a
        // reward or interaction can arrive while the phone is being stowed.
        // Leave that new cue at its first frame until both hands are free.
        if(Lan.Panel==8)Hands.Clear();
        return false;
    }
    const bool AtBooth=Lan.Panel==8&&Lan.DialTime>=0&&Lan.Booths.IsValidIndex(BoothIndex);
    const bool Enter=State.Transfer&&State.FirstPerson()&&State.DoorPhase<IslandActions::FTransfer::TakeWheel;
    const bool Driving=Lan.World.Driver==Lan.Id&&!Enter;
    const auto* Runner=Lan.World.People.Find(Lan.Id);
    const bool Downed=Runner&&Runner->Down>0;
    const bool SeatedRide=Island.IsValid()&&Island->OnScenicRide();
    const bool Riding=SeatedRide||(Island.IsValid()&&Island->OnTrain());
    if(!Lan.Playing||!Runner||(!Health&&!Downed)||Runner->Return>0)
    {
        FloorLean=0;Hands={};return false;
    }
    if(SeatedRide&&Island->ExteriorFlight()){Hands.Clear();return false;}
    if(Driving||Lan.Inspect||State.Visible||(State.Busy()&&!State.FirstPerson())||
       (!SeatedRide&&Lan.Armed&&(Firing||Zoom||Aim>.05f||Action>0||SwitchTime>0||Reload>0)))
    {
        FloorLean=0;Hands.Clear();return false;
    }
    if(Downed){Hands={};FloorLean=FMath::Min(1.f,FloorLean+Dt*1.42f);}
    else FloorLean=FMath::Max(0.f,FloorLean-Dt*1.62f);
    FQuat Floor=FQuat::Identity;
    if(FloorLean>0.f)
    {
        const double Lean=Ease(.03,.94,FloorLean);
        const auto Control=Controller->GetControlRotation();
        const auto Low=FRotator(-12.,Control.Yaw,-6.5).Quaternion();
        const FQuat Look=FQuat::Slerp(Control.Quaternion(),Low,Lean);
        const FVector Ground=GetActorLocation()+FVector(0,0,24.-GetSimpleCollisionHalfHeight());
        Eye->bUsePawnControlRotation=false;
        Eye->SetWorldLocationAndRotation(FMath::Lerp(Eye->GetComponentLocation(),Ground,Lean),Look);
        const FQuat Flat=Look.Inverse()*FRotator(0.,Control.Yaw,0.).Quaternion();
        Floor=FQuat(-Flat.X,Flat.Y,-Flat.Z,Flat.W);
    }
    if(Lan.Panel&&!AtBooth)
    {
        if(Lan.Panel==8)Hands.Clear();
        return false;
    }
    if(Lan.Armed)Hands.Carried=0;
    const auto* Holding=Hands.Carried?Runner->Bag.FindByPredicate([&](const FLanItem& Item)
        {return Item.Id==Hands.Carried&&Item.Count>0;}):nullptr;
    if(!Holding)Hands.Carried=0;
    Hands.FinishGesture();
    ECue Cue=Hands.Cue;
    int Kind=Hands.Item;
    const bool LightOn=Lan.Torch.IsValid()&&Lan.Torch->IsVisible();
    const bool FreeForLight=!Holding&&!Lan.Armed;
    double U=Hands.Duration>0?FMath::Clamp(Hands.Elapsed/Hands.Duration,0.,1.):0.;
    if(Downed){Cue=ECue::Down;U=FMath::Clamp(30.-(Runner->Down-Lan.World.Time)/24.,0.,30.);}
    else if(Enter){Cue=ECue::Car;U=State.DoorPhase;}
    else if(AtBooth){Cue=ECue::Booth;U=Lan.DialTime;}
    else if(Cue==ECue::None&&Holding)
    {
        Cue=ECue::Present;Kind=Holding->Kind;
        U=FMath::Min(1.f,CarriedRise+Dt*2.9f);
    }
    else if(Cue==ECue::None&&FreeForLight&&LightOn){Cue=ECue::Light;U=1.;}
    else if(Cue==ECue::None&&Riding&&(SeatedRide||!Lan.Armed)){Cue=ECue::Brace;U=1.;}
    else if(Cue==ECue::None)return false;
    else if(State.Action<0)Hands.Elapsed+=Dt;

    const bool Portable=(Cue==ECue::Type||Cue==ECue::Computer)&&!State.AtDesk;
    const int Desired=Portable?Notebook:Model(Cue,Kind);
    if(Desired!=INDEX_NONE&&(HeldKind!=Desired||(Desired==Ticket&&PrintedContact!=Kind)))
    {
        auto NewProp=[&]()
        {
            auto* Component=NewObject<UProceduralMeshComponent>(this);
            Component->SetupAttachment(Eye);Component->SetOnlyOwnerSee(true);
            Component->SetCastShadow(false);Component->SetCollisionEnabled(ECollisionEnabled::NoCollision);
            Component->SetVisibility(false);Component->RegisterComponent();return Component;
        };
        if(!HeldMesh)HeldMesh=NewProp();
        if(Desired==Notebook)
        {
            Office::Portable(*HeldMesh,LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Cape/Lanwan/M_ConsoleBuilt.M_ConsoleBuilt")));
            if(!HeldDetail)HeldDetail=NewProp();
            Office::Pointer(*HeldDetail);
        }
        else if(HasFastener(Desired))
        {
            if(!HeldDetail)HeldDetail=NewProp();
            MakeFastener(*HeldMesh,*HeldDetail,Desired);
        }
        else ModelMesh(*HeldMesh,Desired);
        PrintedContact=Desired==Ticket?Kind:INDEX_NONE;
        if(PrintedContact>=0)PrintContact(*this,*HeldMesh,PrintedContact);
        if(Desired==Pen||Desired==WaterBottle||Desired==Roll||Desired==Ratchet)
        {
            if(!HeldDetail)HeldDetail=NewProp();
            if(Desired==Ratchet)MakeBracket(*HeldDetail);
            else MakeDetail(*HeldMesh,*HeldDetail,Desired);
        }
        HeldKind=Desired;
    }
    const double Wave=FMath::Sin(GetWorld()->GetTimeSeconds()*1.7);
    const double Gait=StrideAmount*FMath::Sin(HandCycle);
    const FVector Bob(.13*Wave,.08*Wave+Gait,.16*Wave+Gait*.68-StrideAmount+AirLift*1.5-Landing);
    auto* Item=Desired==INDEX_NONE?nullptr:HeldMesh.Get();
    auto* Accessory=HeldDetail&&HeldDetail->GetNumSections()?HeldDetail.Get():nullptr;
    FLoad Load(Item,Desired,Cue);
    const bool Carrying=Desired>=0&&(Cue==ECue::Present||Cue==ECue::Take||Cue==ECue::Stow||
        Cue==ECue::Give||Cue==ECue::Eat||Cue==ECue::Drink||Cue==ECue::Search);
    const bool Interaction=Cue==ECue::Card||Cue==ECue::Wrap||Cue==ECue::Treat||Cue==ECue::Sign||
        (Carrying&&(Desired==WaterBottle||Load.Two||Load.Round));
    if(!PrepareHands(HandStyle))return false;
    LastStyle=INDEX_NONE;
    if(Cue==ECue::Present&&Holding){KeepRaised=true;CarriedRise=float(U);}
    Eye->SetFieldOfView(HipFov);
    if(DriverHands->GetAttachParent()!=Eye.Get())
        DriverHands->AttachToComponent(Eye,FAttachmentTransformRules::SnapToTargetIncludingScale);
    DriverHands->SetRelativeScale3D(FVector(1,-1,1));
    TArray<FTransform,TInlineAllocator<40>> Bones;
    Bones.Append(HandBind);
    RidgeGloves::FPair Pair(Bones,HandBind,HandStyle==Male?0:HandStyle==Bare?2:1);
    if(Interaction)
    {
        FInteraction ActionPose{Pair,
            Cue,U,Bob,Item,Accessory,Load};
        if(Cue==ECue::Card)ActionPose.Card();
        else if(Cue==ECue::Sign)ActionPose.Sign();
        else if(Carrying)ActionPose.Carry(Desired,Hands.GroundPose);
        else ActionPose.Aid();
        if(Cue==ECue::Give&&Load.Shown)Replaced=Hands.Placed.Get();
        ShowItem=Load.Shown;
        ShowExtra=Load.Extra;
    }
    else
    {
        FGesture Pose(Pair,Cue,U,Bob,Item,Accessory,Load);
        switch(Cue)
        {
        case ECue::Hail: case ECue::Button:CallOrPress(Pose.Right,Cue,U);break;
        case ECue::Mend: case ECue::Adjust: case ECue::Unfasten:
            if(HasFastener(Desired))
                Fasten(Pose.Right,Pose.Left,Pose.Load,*HeldMesh,*HeldDetail,Desired,Cue,U,Bob);
            else Tighten(Pose.Right,Pose.Left,Pose.Load,*HeldMesh,*HeldDetail,U,Bob);
            break;
        case ECue::Board: case ECue::Alight: case ECue::Brace:
            for(auto* Arm:{&Pose.Right,&Pose.Left})Ride(*Arm,Cue,U,GetWorld()->GetTimeSeconds(),SeatedRide);
            break;
        case ECue::Down:
            for(auto* Arm:{&Pose.Right,&Pose.Left})Prone(*Arm,U,Ease(.03,.94,FloorLean),Floor);
            break;
        case ECue::Squat:
            for(auto* Arm:{&Pose.Right,&Pose.Left})CrouchHands(*Arm,U,State.Time);
            break;
        case ECue::Sit: case ECue::SeatedRest: case ECue::SeatedTalk:
            for(auto* Arm:{&Pose.Right,&Pose.Left})ChairHands(*Arm,State,U);
            break;
        case ECue::Sleep:
            for(auto* Arm:{&Pose.Right,&Pose.Left})BedHands(*Arm,State);
            break;
        case ECue::Type: case ECue::Computer:
            Office::Work(Pose.Right,Pose.Left,Pose.Load,Pose.Prop,Pose.Detail,State,Eye->GetComponentTransform());
            break;
        case ECue::Light:
            // An occupied hand only comes up to change the beam. With free
            // hands, keep the torch raised between the first and second clicks.
            if(FreeForLight&&(LightOn||FlashlightRise>0.f))
            {
                KeepLight=true;
                FlashlightRise=FMath::Clamp(FlashlightRise+Dt*(LightOn?3.42f:-2.66f),0.f,1.f);
                Pose.Work(FlashlightRise,Lan.FarBeam);
                if(!LightOn&&FlashlightRise==0.f)Hands.Clear();
            }
            else Pose.Work();
            break;
        case ECue::Booth:
        {
            auto& Booth=Lan.Booths[BoothIndex];
            if(!Booth.Mesh.IsValid())return false;
            const int Number=Lan.Cards.IsValidIndex(Lan.CardIndex)?IslandPhone::NumberValue(Lan.Cards[Lan.CardIndex]):0;
            const double Beat=IslandPhone::Beat(U);
            const int Prev=FMath::Clamp(int(Beat-.5),0,7);
            const double Press=Window(Beat-FMath::Min(7,int(Beat)),.0,.405,.665,1.);
            const FTransform Station=Booth.Mesh->GetComponentTransform();
            const FTransform View(Controller->GetControlRotation(),Eye->GetComponentLocation());
            auto Local=[&](FVector V){return View.InverseTransformPosition(Station.TransformPosition(V))*FVector(1,-1,1);};
            auto KeyPos=[&](int J)
            {
                const int I=J>=7?11:PhoneModel::Key(Number,J);
                return Local(PhoneModel::BoothKey(I)-FVector(.96+3.18*(1.-Press),0,0));
            };
            const FVector Contact=FMath::Lerp(KeyPos(Prev),KeyPos(Prev+1),Ease(.71,1.31,Beat-Prev));
            const double Reach=Window(U,.08,.44,2.08,2.49)*(1.-Ease(0.,.24,Lan.HangUpTime));
            const FQuat Tap=FRotator(17,0,0).Quaternion();
            Pair.Dial(FMath::Lerp(FVector(20,17,-33),Contact,Reach),Tap,Press);

            const double Lift=Window(U,.34,.95,3.37,4.)*(1.-Ease(0.,.31,Lan.HangUpTime));
            const double Grip=Window(U,.06,.35,4.,4.31)*(1.-Ease(.30,.48,Lan.HangUpTime));
            const FVector Hook=Local({-3,16,141});
            const FVector Carry=FMath::Lerp(Hook,FVector(-2,-16,-5),Lift)+FVector(-3,-5,5)*FMath::Sin(Lift*PI);
            const FQuat Tilt=FRotator(17-42.*Lift,78.*Lift,8.*Lift).Quaternion();
            Pair.Place(true,RidgeGloves::Receiver[Pair.Style],FMath::Lerp(FVector(22,-21,-36),Carry,Grip),
                Tilt*FRotator(0,-67,0).Quaternion(),{5,-28,-19});
            if(auto* Part=Booth.Receiver.Get())
            {
                const FVector Position=View.TransformPosition(Carry*FVector(1,-1,1));
                Part->SetWorldLocationAndRotation(Position,View.GetRotation()*FQuat(-Tilt.X,Tilt.Y,-Tilt.Z,Tilt.W));
            }
            break;
        }
        case ECue::Present: case ECue::Stow: case ECue::Give: case ECue::Take: case ECue::Eat: case ECue::Drink: case ECue::Search:
            if(Desired!=INDEX_NONE)Pose.Carry(Hands.GroundPose);else Pose.Work();
            if(Cue==ECue::Give&&Pose.Load.Shown)Replaced=Hands.Placed.Get();
            break;
        case ECue::Car:
            Pose.CarDoor(FTransform(FRotator(0,Lan.World.Yaw,0),Lan.World.CarPos),
                FTransform(Controller->GetControlRotation(),Eye->GetComponentLocation()),State.Side);
            break;
        case ECue::Push: case ECue::Pull: case ECue::Knock:
        {
            const auto* Leaf=Hands.Leaf.Get();
            FVector AimPoint(40,0,-5);
            if(Leaf)
            {
                const FVector WorldPoint=Leaf->GetComponentTransform().TransformPosition(Hands.Target);
                const FVector Local=Controller->GetControlRotation().UnrotateVector(WorldPoint-Eye->GetComponentLocation());
                const double Depth=FMath::Clamp(Local.X,24.,63.);
                const double Scale=Depth/FMath::Max(1.,Local.X);
                AimPoint=FVector(Depth,FMath::Clamp(-Local.Y*Scale,-22.,21.),FMath::Clamp(Local.Z*Scale,-19.,7.));
            }
            Pose.Surface(AimPoint,Leaf!=nullptr);
            break;
        }
        default:Pose.Work();break;
        }
        ShowItem=Pose.Load.Shown;
        ShowExtra=Pose.Load.Extra;
    }
    Pair.Submit(*DriverHands,DriveIndices);
    ShowHands=true;
    return true;
}
