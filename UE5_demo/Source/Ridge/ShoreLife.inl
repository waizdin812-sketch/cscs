// Local citizens use the same clock as their jobs and the existing
// resident rigs. Visibility never creates or advances a case by itself.
void FLanwan::StreetLocals(ARidgePawn& Visitor,APlayerController& Input,float StepSeconds)
{
    ARidgeIsland* Land=Visitor.Island.Get();
    if(!Land)return;
    const auto& CoastAddresses=Land->Shores.Directory;
    auto& Journal=World.Chronicle;
    auto& Views=CoastLife;
    const FVector Eye=Visitor.GetActorLocation()*.01;
    const double Now=World.Time;
    const double Elapsed=FMath::Max(0.,double(StepSeconds));
    const bool Jumped=Views.NextDraw<0.||Now<Views.NextDraw-1.05||Now>Views.NextDraw+7.;
    if(Jumped||Now>=Views.NextDraw)
    {
        Views.NextDraw=Now+.75;
        Isles::StreetDay(CoastAddresses,Journal,Now,World.Seed,Eye,Views.Visible);
        for(auto It=Views.Visible.CreateIterator();It;++It)
        {
            const auto* ExistingView=Views.Images.Find(It.Key());
            const bool HasFigure=ExistingView&&ExistingView->Body.IsValid();
            const double ReachMetres=CharacterRange::Shore.Radius(HasFigure,HasFigure&&Land->RecentlyVisible(ExistingView->Body));
            if(FVector::DistSquared(Eye,It.Value().Feet)>FMath::Square(ReachMetres))It.RemoveCurrent();
        }
        for(auto It=Views.Images.CreateIterator();It;++It)
        {
            if(Views.Visible.Contains(It.Key()))continue;
            Land->StreetPose(It.Value().Body,FString(),FVector::ZeroVector,0.f,nullptr,0,false);
            It.RemoveCurrent();
        }
    }
    for(const auto& Entry:Views.Visible)
    {
        auto Walker=Entry.Value;
        const auto* Citizen=Journal.Locals.Find(Entry.Key);
        if(!Citizen||Citizen->HP<=0||Citizen->ReturnAt>Now)continue;
        const bool Incident=Walker.Armed;
        bool Detained=false;
        if(Walker.Role==Isles::EStreetRole::Visitor)
        {
            for(const auto& Filed:Journal.Reports)
            {
                if(Filed.Value.Member!=Entry.Key)continue;
                const int32 PhaseNow=Filed.Value.Stage;
                Detained=PhaseNow>=int32(Isles::EEnquiry::Interview)&&PhaseNow<=int32(Isles::EEnquiry::Detained);
                break;
            }
        }
        float ArmPitch=0.f;
        const auto* Alarm=Views.Conflict.Alerts.Find(Entry.Key);
        auto& Figure=Views.Images.FindOrAdd(Entry.Key);
        Figure.Route.Sample(Walker,Elapsed,!Detained&&Alarm!=nullptr,Jumped||!Figure.Body);
        if(!Detained&&Alarm)
        {
            if(Figure.Body)Walker.Feet=Figure.Ground;
            Walker.Armed=ShoreSight(Visitor,Walker.Feet*100.,*Alarm);
            if(Walker.Armed)
            {
                const FRotator AimAt=(Visitor.GetPawnViewLocation()-Walker.Feet*100.-FVector(0.,0.,143.)).Rotation();
                ArmPitch=float(AimAt.Pitch);
                Walker.Heading=AimAt.Yaw;
            }
            else if(Figure.Body)Walker.Heading=Figure.Angle;
            Walker.Speed=0.;
            Walker.Clip=Walker.Armed?ResidentPose::Idle:ResidentPose::Cover;
        }
        if(Walker.Door)
        {
            auto& Gate=Views.Gates.FindOrAdd(Walker.Door);
            if(!Gate.Leaf.IsValid()&&(Jumped||Now>=Gate.CloseAfter))
            {
                Gate.Opened=false;
                Gate.CloseAfter=Now+5.;
                const auto* EntryCode=CoastAddresses.ExitsToShops.Find(Walker.Door);
                const auto* Passage=EntryCode?CoastAddresses.Footways.Find(*EntryCode):nullptr;
                const auto* Front=Isles::FFootway::LaneDoor(Walker.Door)?CoastAddresses.Find(Walker.Door):nullptr;
                if(Passage||Front)
                {
                    FVector Threshold;
                    double Heading=0.;
                    if(Front)Threshold=Front->At(-.912);
                    else Passage->At(Passage->Hinge,false,Threshold,Heading);
                    double Best=FMath::Square(111.);
                    for(TActorIterator<ARidgeDoor> It(Land->GetWorld());It;++It)
                    {
                        const double Gap=FVector::DistSquared(It->GetActorLocation(),Threshold*100.);
                        if(Gap>=Best)continue;
                        Best=Gap;
                        Gate.Leaf=*It;
                    }
                }
            }
            if(auto* Leaf=Gate.Leaf.Get())
            {
                if(!Leaf->Opening)
                {
                    const FVector Offset=Walker.Feet*100.-Leaf->GetActorLocation();
                    if(!Leaf->IsActorTickEnabled())
                        Leaf->OpenDegrees=Offset.Dot(Leaf->ClosedRotation().Vector())>0.?102.f:-102.f;
                    Leaf->Toggle();
                    Gate.Opened=Leaf->Opening;
                }
                Gate.CloseAfter=Now+42.;
            }
        }
        if(Moves.IsEmpty()||Walker.Clip<0||Walker.Clip>=ResidentPose::Count)continue;
        if(Jumped||!Figure.Body||FVector::DistSquared(Figure.Ground,Walker.Feet)>6.25)
        {
            Figure.Ground=Walker.Feet;
            Figure.Angle=Walker.Heading;
        }
        else
        {
            const double Swing=Elapsed*333.;
            Figure.Angle+=FMath::Clamp(FMath::FindDeltaAngleDegrees(Figure.Angle,Walker.Heading),-Swing,Swing);
            const double CatchUp=FMath::Max(.63,Walker.Speed*1.22)*Elapsed;
            Figure.Ground+=(Walker.Feet-Figure.Ground).GetClampedToMaxSize(CatchUp);
        }
        if(Figure.Clip!=Walker.Clip)
        {
            Figure.Clip=Walker.Clip;
            Figure.Phase=0.f;
        }
        const int32 Span=FMath::Max(1,ClipCount[Walker.Clip]);
        const double SpeedFactor=Walker.Speed>0.?
            FMath::Clamp(Walker.Speed/(Walker.Clip==ResidentPose::Run?2.79:1.27),.63,1.36):1.;
        Figure.Phase=FMath::Fmod(Figure.Phase+float(Elapsed*SpeedFactor*24.),float(Span));
        int32 Frame=ClipStart[Walker.Clip]+(Entry.Key%Span+int32(Figure.Phase))%Span;
        if(Walker.Clip==ResidentPose::Walk||Walker.Clip==ResidentPose::Run)
        {
            const int32 GaitBase=GaitStart[Walker.Clip-ResidentPose::Walk];
            if(GaitBase!=INDEX_NONE)
            {
                const int32 SliceTick=FMath::RoundToInt(Figure.Phase*GaitSlices)%(Span*GaitSlices);
                const int32 SlotIndex=(Entry.Key%Span+SliceTick/GaitSlices)%Span;
                const int32 Remainder=SliceTick%GaitSlices;
                Frame=Remainder?GaitBase+SlotIndex*(GaitSlices-1)+Remainder-1:ClipStart[Walker.Clip]+SlotIndex;
            }
        }
        const int32 Outfit=Isles::ResidentOutfit(Entry.Key,*Citizen,Walker.Role);
        const int32 Mesh=Land->ResidentExtras.Contains(Outfit)?Outfit:0;
        const FString Face=Mesh?ResidentPose::WithMesh(TEXT("Q12"),Mesh):
            FString::Printf(TEXT("Q%02d"),12+Entry.Key%4);
        const bool RefreshWalker=!Figure.Body||Walker.Armed||FVector::DistSquared(Eye,Figure.Ground)<91.*91.||
            Land->Age>=Figure.NextPoseAt;
        if(RefreshWalker)Figure.NextPoseAt=Land->Age+.125;
        Land->StreetPose(Figure.Body,Face,Figure.Ground*100.,float(Figure.Angle),Moves.GetData(),Frame,
                         RefreshWalker&&Elapsed>0.,ArmPitch,142.7f,0,Citizen->Crew>0?Citizen:nullptr,Walker.Armed&&!Detained);
        if(Figure.Body)Views.Conflict.Place(Entry.Key,Figure.Ground*100.,Face,Figure.Angle,Detained,Incident);
    }
    for(auto& PassageView:Views.Gates)
    {
        auto& Gate=PassageView.Value;
        if(!Gate.Opened||Now<Gate.CloseAfter)continue;
        if(auto* Leaf=Gate.Leaf.Get())
        {
            if(FVector::DistSquared(Leaf->GetActorLocation(),Eye*100.)<FMath::Square(268.))continue;
            if(Leaf->Opening)Leaf->Toggle();
        }
        Gate.Opened=false;
    }
    StreetCase(Visitor,Input,CoastAddresses);
}

void FLanwan::StreetCase(ARidgePawn& Visitor,APlayerController& Input,const Isles::FDirectory& Atlas)
{
    using Stage=Isles::EEnquiry;
    auto& Ledger=World.Chronicle;
    auto& View=CoastLife;
    View.Hint.Reset();
    View.Title.Reset();
    View.Action=0;
    View.Case=0;
    if(Panel||InCar()||Motion.Busy()||Inspect||Visitor.Health<=0||Training.Active()||
        Visitor.Island->OnTrain()||Visitor.Island->OnScenicRide())return;
    const auto* Living=World.People.Find(Id);
    if(!Living||Living->Down||Living->Return)return;
    const FVector Here=Visitor.GetActorLocation()*.01;
    double Best=FMath::Square(22.);
    for(const auto& Entry:Ledger.Reports)
    {
        const int32 Cell=Entry.Key;
        const auto& CaseFile=Entry.Value;
        if(CaseFile.Stage<int32(Stage::Incident)||CaseFile.Stage>int32(Stage::Resolved)||
            (CaseFile.Stage==int32(Stage::Resolved)&&World.Time>CaseFile.Recovery+549.))continue;
        const auto* Lane=Atlas.ExitsToShops.Find(Cell);
        const auto* Way=Lane?Atlas.Footways.Find(*Lane):nullptr;
        const auto* Site=Way?Atlas.Find(Way->To):nullptr;
        if(!Site||Way->Path.Nodes.IsEmpty())continue;
        const FVector EventSpot=Way->Path.Nodes.Last().Feet;
        const double Gap=FVector::DistSquared(Here,EventSpot);
        if(FMath::Abs(Here.Z-EventSpot.Z)>2.36||Gap>=Best)continue;
        Best=Gap;
        const auto& Account=Isles::RuleFor(Cell);
        View.Case=Cell;
        View.Action=0;
        View.Title=FString::Printf(TEXT("%s   ·   %s"),*Site->Title,Account.Headline);
        auto CanSpeak=[&](int32 Subject,double Distance)
        {
            const auto* Pose=View.Visible.Find(Subject);
            if(!Pose||FVector::DistSquared(Here,Pose->Feet)>FMath::Square(Distance))return false;
            FCollisionQueryParams Sight(SCENE_QUERY_STAT(StreetWitness),false,&Visitor);
            return !Visitor.GetWorld()->LineTraceTestByChannel(Visitor.GetPawnViewLocation(),
                Pose->Feet*100.+FVector(0.,0.,131.),ECC_Visibility,Sight);
        };
        if(CaseFile.Stage==int32(Stage::Incident))
        {
            View.Hint=Account.Request;
            if(CanSpeak(CaseFile.Member,17.)||CanSpeak(CaseFile.Witness,12.))
            {
                View.Action=1;
                View.Hint+=TEXT("    K 报警");
            }
        }
        else if(CaseFile.Stage<int32(Stage::Interview))
            View.Hint=TEXT("已接警，巡警正在赶来");
        else if(CaseFile.Stage==int32(Stage::Interview))
        {
            View.Hint=CaseFile.Compensated?TEXT("现场情况已登记，谢谢你的帮助"):TEXT("巡警正在询问目击者");
            if(!CaseFile.Compensated&&CanSpeak(CaseFile.Responding,3.65))
            {
                View.Action=2;
                View.Hint+=TEXT("    K 说明情况");
            }
        }
        else if(CaseFile.Stage==int32(Stage::Detained))
            View.Hint=TEXT("巡警正在把涉事人员带离现场");
        else View.Hint=CaseFile.Stage==int32(Stage::Clearing)?Account.Attending:Account.Result;
    }
    if(!View.Action||!Input.WasInputKeyJustPressed(EKeys::K))return;
    if(View.Action==1&&Isles::Telephone(Ledger,Atlas,View.Case,World.Time,true))
    {
        View.Hint=TEXT("已告知警方现场位置");
        View.Action=0;
    }
    else if(View.Action==2&&Isles::Assist(Ledger,Atlas,View.Case,World.Time))
    {
        auto& PlayerAccount=World.People.FindChecked(Id);
        if(PlayerAccount.Trust<MAX_int32)++PlayerAccount.Trust;
        View.Hint=TEXT("情况已登记    信任 +1");
        View.Action=0;
    }
}
