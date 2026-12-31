namespace PhoneModel
{
constexpr int Figures[]={63,6,91,79,102,109,125,7,127,111,64,73};

FVector BoothKey(int Cell)
{
    return {0.,-6.+(Cell%3-1)*7.,145.-(Cell/3)*7.};
}
void SegmentDigit(RidgeDrive::FShape& Part,int Figure,FVector Center,FColor Color)
{
    for(int I=0;I<7;++I)if(Figures[Figure]&(1<<I))
    {
        const bool Across=I==0||I==3||I==6;
        const double Dy=Across?0.:(I<3?.82:-.82);
        const double Dz=Across?(I==0?1.52:I==3?-1.52:0.):(I==1||I==5?.75:-.75);
        const FVector V(0,Across?.87:.155,0),H(0,0,Across?.16:.78);
        const FVector At=Center+FVector(0,Dy,Dz);
        Part.Quad(At-H-V,At+H-V,At+H+V,At-H+V,Color);
    }
}
void BoothDisplay(UProceduralMeshComponent& Panel,int& Previous,int Number,double Time)
{
    const double Beat=IslandPhone::Beat(Time);
    const double Phase=Beat-int(Beat);
    const int Press=Phase>=.36&&Phase<=.72?(Beat>=7?11:Key(Number,int(Beat))):INDEX_NONE;
    const int Count=Time<0?0:IslandPhone::Digits(Time);
    const int Code=(Number*8+Count)*16+Press+1;
    if(Code==Previous)return;
    Previous=Code;
    RidgeDrive::FShape Display;
    const FColor Glow(79,249,220);
    for(int I=6;I>=0;--I)
    {
        SegmentDigit(Display,I<Count?Number%10:10,{2.61,-6.+(I-3)*2.92,160.},I<Count?Glow:FColor(84,125,125));
        Number/=10;
    }
    if(Press>=0)
    {
        const FVector Face=BoothKey(Press)-FVector(.93,0,0);
        for(double Side:{-1.,1.})
        {
            Display.Block(Face+FVector(0,Side*2.63,0),{.018,.12,2.65},Glow);
            Display.Block(Face+FVector(0,0,Side*2.53),{.018,2.58,.12},Glow);
        }
    }
    Display.Finish(Panel,Panel.GetMaterial(0),1);
}
}
void FLanwan::PlacePhones(ARidgePawn& P)
{
    auto* Island=P.Island.Get();
    if(!Island||!World.Community.Bound)return;
    auto* Finish=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Cape/M_Graphite.M_Graphite"));
    if(!Finish)return;
    RidgeDrive::FShape Booth,Receiver;
    const FColor Navy(12,30,46),Metal(139,156,164),Blue(8,141,163),Light(201,245,234);
    Booth.Block({0,0,2},{44,51,2},Navy);
    Booth.Block({33,0,110},{5,47,108},Blue);
    for(int Side:{-1,1})
    {
        Booth.Block({-35,Side*46.,111},{3,3,108},Metal);
        Booth.Block({0,Side*46.,42},{36,3,39},Navy);
        Booth.Block({0,Side*46.,168},{36,2,2},Blue);
    }
    Booth.Block({0,0,222},{46,54,9},Blue);
    Booth.Block({-46,0,222},{1,31,5},Light);
    Booth.Block({17,0,141},{12,28,37},Navy);
    const FColor Graphite(19,24,32);
    // Recessed keypad with individual raised caps and a narrow coin return.
    Booth.Block({4,-6,160},{1,13,6},Metal);
    Booth.Block({2.9,-6,160},{.2,12.1,5.25},Graphite);
    Booth.Block({3,-6,134.5},{2,11.5,15},Metal);
    Booth.Block({.9,-6,134.5},{.28,10.35,13.65},Graphite);
    for(int Cell=0;Cell<12;++Cell)
    {
        const FVector Key=PhoneModel::BoothKey(Cell);
        const FColor KeyColor=Cell==11?Blue:Light;
        Booth.Block(Key,{.88,2.79,2.72},KeyColor);
        PhoneModel::SegmentDigit(Booth,Cell<9?Cell+1:Cell==10?0:Cell==9?10:11,Key-FVector(.93,0,0),Graphite);
    }
    Booth.Block({3,-6,113},{2,10,3.75},Metal);
    Booth.Block({.94,-6,113},{.11,7.6,2.1},Graphite);
    Booth.Block({4,-22,132},{1,2.1,8},Metal);
    Booth.Block({2.95,-22,132},{.1,.48,5.3},Graphite);
    for(int S:{-1,1})
    {
        Booth.Block({2,16,141+S*13.},{4,6,1.25},Metal);
        // A curved receiver with flared cups. The central grip is 4.3 cm wide.
        const FVector End(2.,0.,S*10.9);
        Receiver.Block(End,FVector(3.15,3.2,2.9),Graphite,FRotator(S*-22.,0,0).Quaternion());
        Receiver.Block(End+FVector(3.,0,0),{.27,2.85,2.4},Metal);
    }
    for(int J=0;J<20;++J)
    {
        const double A=J*.1*PI,B=(J+1)*.1*PI;
        const FVector V(2.15*FMath::Cos(A),2.15*FMath::Sin(A),0);
        const FVector U(2.15*FMath::Cos(B),2.15*FMath::Sin(B),0);
        const FVector Lift(0,0,10.5);
        Receiver.Quad(V-Lift,U-Lift,U+Lift,V+Lift,Graphite);
    }
    FCollisionQueryParams Probe(NAME_None,false,&P);
    for(int Door=1;Door<=Built;++Door)
    {
        const auto* Site=World.Community.Site(Door);
        if(!Site)continue;
        for(const FVector& Bay:Site->Bays)
        {
            if(Booths.ContainsByPredicate([&](const FPublicPhone& B){return FVector::DistSquared2D(B.Feet,Bay)<11000.*11000.;}))continue;
            FHitResult Ground;
            if(!P.GetWorld()->LineTraceSingleByChannel(Ground,Bay+FVector(0,0,130),Bay-FVector(0,0,215),ECC_Visibility,Probe)||
               Ground.ImpactNormal.Z<.94||P.GetWorld()->OverlapBlockingTestByChannel(Ground.ImpactPoint+FVector(0,0,126),
                FQuat::Identity,ECC_Pawn,FCollisionShape::MakeBox(FVector(55,55,108)),Probe))continue;
            auto* Mesh=NewObject<UProceduralMeshComponent>(Island);
            Mesh->SetWorldLocationAndRotation(Ground.ImpactPoint,FRotator(0,(Site->Point-Bay).Rotation().Yaw,0));
            Mesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
            Booth.Finish(*Mesh,Finish);
            Mesh->RegisterComponent();
            auto* Back=NewObject<UBoxComponent>(Island);
            Back->SetupAttachment(Mesh);Back->SetBoxExtent(FVector(12,46,105));
            Back->SetRelativeLocation(FVector(29,0,110));
            Back->SetCollisionProfileName(TEXT("BlockAll"));Back->RegisterComponent();
            auto* ReceiverMesh=NewObject<UProceduralMeshComponent>(Island);
            ReceiverMesh->SetupAttachment(Mesh);ReceiverMesh->SetRelativeLocation(FVector(-3,16,141));
            ReceiverMesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
            Receiver.Finish(*ReceiverMesh,Finish);ReceiverMesh->RegisterComponent();
            Booths.Add(FPublicPhone{Ground.ImpactPoint,Mesh,ReceiverMesh});
            PhoneModel::BoothDisplay(*Mesh,Booths.Last().DisplayCode,0,-1.);
            break;
        }
    }
}

void ARidgePawn::PhoneView(float Dt)
{
    const bool Show=Health>0&&Lan.Panel==8&&Lan.PublicPhone<0&&Lan.HasPhone();
    PhoneLift=FMath::Clamp(PhoneLift+Dt*(Show?2.05f:-2.55f),0.f,1.f);
    if(!Health||Lan.InCar())PhoneLift=0;
    if(PhoneLift<=0)
    {
        if(Handset)Handset->SetVisibility(false);
        PhoneTime=-1;
        return;
    }
    if(DashMesh&&DashMesh->IsVisible())DashMesh->SetVisibility(false,true);
    if(!PrepareHands(HandStyle))return;
    LastStyle=-1;
    Eye->SetFieldOfView(HipFov);
    if(!Handset)
    {
        Handset=NewObject<UProceduralMeshComponent>(this);
        Handset->SetupAttachment(Eye);Handset->SetOnlyOwnerSee(true);
        Handset->SetCastShadow(false);Handset->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        PhoneModel::Build(*Handset);
        Handset->RegisterComponent();
    }
    if(DriverHands->GetAttachParent()!=Eye.Get())
        DriverHands->AttachToComponent(Eye,FAttachmentTransformRules::SnapToTargetIncludingScale);
    // Mirror the two CSCS arms only. The glass and text always face the player.
    DriverHands->SetRelativeScale3D(FVector(1,-1,1));
    DriverHands->SetVisibility(true);Handset->SetVisibility(true);
    if(Show)PhoneTime=Lan.DialTime;
    PhoneSway=FMath::Fmod(PhoneSway+Dt,12.f);
    const double Time=PhoneTime;
    const double Rise=FMath::SmoothStep(0.,1.,double(PhoneLift));
    const double Breath=FMath::Sin(PhoneSway*PI*.5);
    const double Arc=FMath::Sin(Rise*PI);
    const double Beat=IslandPhone::Beat(Time);
    const int Press=FMath::Min(7,int(Beat));
    const double Fraction=Beat-Press;
    const double Tap=RidgeHands::Window(Fraction,.0,.405,.665,1.);
    const double Listen=FMath::SmoothStep(2.23,2.94,Time)*(1.-FMath::SmoothStep(3.55,4.27,Time));
    const double Swing=FMath::Sin(Listen*PI);
    const FVector Hold(30.5+.07*Tap,-6.4+.08*Breath,-4.5+.14*Breath-.044*Tap);
    const FVector Call=FMath::Lerp(Hold,FVector(-1,-13.7,-.8),Listen)+FVector(2.5,-7.2,1.7)*Swing;
    const FVector Body=FMath::Lerp(FVector(21,-15,-39),Call,Rise)+FVector(3.7,-1.6,2.5)*Arc;
    const FRotator Angle(-9.+.32*Breath-12.*Arc,-12.-75.*Listen-14.*Arc,-6.+14.*(1.-Rise)+9.*Swing);
    const FQuat Tilt=Angle.Quaternion();
    const FTransform Device(Tilt,Body);
    Handset->SetRelativeLocationAndRotation(FVector(Body.X,-Body.Y,Body.Z),FRotator(Angle.Pitch,-Angle.Yaw,-Angle.Roll));
    const int Number=Lan.Cards.IsValidIndex(Lan.CardIndex)?IslandPhone::NumberValue(Lan.Cards[Lan.CardIndex]):0;
    PhoneModel::Refresh(*Handset,DisplayState,Lan.World.Community.Minute%1440,Number,Time);

    TArray<FTransform,TInlineAllocator<40>> Bones;
    Bones.Append(HandBind);
    RidgeGloves::FPair Pair(Bones,HandBind,HandStyle==Male?0:HandStyle==Bare?2:1);
    Pair.Place(true,RidgeGloves::Phone[Pair.Style],Body,Tilt,{3,-30,-26});
    // Leave each key vertically. Start sliding only after the pad releases.
    const int Prev=FMath::Clamp(int(Beat-.5),0,7);
    const FVector KeyPoint=FMath::Lerp(PhoneModel::TouchPoint(Number,Prev),PhoneModel::TouchPoint(Number,Prev+1),
        FMath::SmoothStep(.71,1.31,Beat-Prev));
    const double Reach=FMath::SmoothStep(.015,.39,Time)*(1.-FMath::SmoothStep(2.08,2.46,Time))*Rise;
    const FVector Contact=Device.TransformPosition(KeyPoint-FVector(.47+1.53*(1.-Tap),0,0));
    const FVector Touch=FMath::Lerp(FVector(25,19,-32),Contact,Reach)+FVector(-2.6,1.8,4.2)*FMath::Sin(PI*Reach);
    Pair.Dial(Touch,Tilt,Tap);
    Pair.Submit(*DriverHands,DriveIndices);
}
