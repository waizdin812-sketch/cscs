// Longtide counters and the workday of their local employees. Quantities
// use the saved island clock. Camera movement cannot refresh shop inventory.
void FLanwan::ShoreEmployees(ARidgePawn& Visitor,float StepSeconds,int32 GreetAtCounter)
{
    auto* Coast=Visitor.Island.Get();
    if(!Coast)return;
    const auto& Borough=Coast->Shores.Directory;
    auto& Residents=World.Chronicle.Locals;
    const FVector FeetHere=Visitor.GetActorLocation()*.01;
    for(const auto& Pair:Borough.Duties)
    {
        const auto& Role=Pair.Value;
        const auto* Booth=Borough.Find(Pair.Key);
        const auto* Office=Borough.Find(Isles::PublicOffice(Role.Workplace));
        if(!Booth||!Office)continue;
        const int32 EmployeeId=Isles::WorkerKey(Booth->Code);
        auto& Employee=Residents.FindOrAdd(EmployeeId);
        if(!Employee.ID)
        {
            Employee.ID=EmployeeId;Employee.Employment=Booth->Code;
            Employee.Feet=Booth->Door;Employee.Routine=Booth->Code%11;
            Employee.Home=Isles::ChooseLodging(Borough,*Booth);
        }
        auto& Worker=Employees.FindOrAdd(Booth->Code);
        if(Isles::FShoreConflict::InCare(Employee))
        {
            if(Worker.Body)Coast->StreetPose(Worker.Body,FString(),FVector::ZeroVector,0.f,nullptr,0,false);
            Worker.LastPose=-1.;
            continue;
        }
        const double Gap=FVector::DistSquared(FeetHere,Booth->Door);
        if(Gap>FMath::Square(CharacterRange::Counter.Radius(true,true))&&!Worker.Body&&Employee.Clock<=World.Time&&Employee.Clock+170.>World.Time&&Employee.Clock>0.)continue;
        const bool Suspended=World.Chronicle.Closed.FindRef(Office->Code)>World.Time||Employee.ReturnAt>World.Time;
        const bool Greet=GreetAtCounter==Pair.Key;
        auto Job=Isles::WorkDay(Role,*Booth,*Office,Worker,Employee,World.Time,Greet,Suspended);
        if(CoastLife.Conflict.Alerts.Contains(EmployeeId)&&Job.Here)Job.Clip=ResidentPose::Cover;
        if(!Job.Active||FVector::DistSquared(FeetHere,Job.Ground)>FMath::Square(CharacterRange::Counter.Radius(
            Worker.Body.IsValid(),Coast->RecentlyVisible(Worker.Body)))||Moves.IsEmpty())
        {
            if(Worker.Body)Coast->StreetPose(Worker.Body,FString(),FVector::ZeroVector,0.f,nullptr,0,false);
            continue;
        }
        const double Heading=Job.Here&&Greet?(FeetHere-Job.Ground).Rotation().Yaw:Job.Heading;
        const double YawLimit=FMath::Max(0.,double(StepSeconds))*290.;
        Worker.Yaw+=FMath::Clamp(FMath::FindDeltaAngleDegrees(Worker.Yaw,Heading),-YawLimit,YawLimit);
        if(Worker.FrameBank!=Job.Clip)
        {
            Worker.FrameBank=Job.Clip;
            Worker.PoseSeconds=0.f;
        }
        Worker.PoseSeconds+=StepSeconds;
        const int32 Span=FMath::Max(1,ClipCount[Job.Clip]);
        const int32 Offset=Job.Clip==ResidentPose::Idle?Pair.Key%Span:0;
        const int32 Posture=ClipStart[Job.Clip]+(Offset+int32(Worker.PoseSeconds*24.f))%Span;
        if(Worker.PoseSeconds>600.f)Worker.PoseSeconds=FMath::Fmod(Worker.PoseSeconds,float(Span)/24.f);
        const auto* AssignedDesk=Borough.Services.Find(Role.Customer);
        const FString StaffModel=Isles::WorkMesh(Pair.Key,Booth->Ward,AssignedDesk,&Coast->ResidentExtras);
        Coast->StreetPose(Worker.Body,StaffModel,Job.Ground*100.,
                          float(Worker.Yaw),Moves.GetData(),Posture,StepSeconds>0.f);
        if(Worker.Body)CoastLife.Conflict.Place(EmployeeId,Job.Ground*100.,StaffModel,Worker.Yaw);
    }
}

int32 FLanwan::ParcelPin(const Isles::FDirectory& Borough)const
{
    const auto* Courier=World.Chronicle.Books.Find(Id);
    const auto* StopAt=Isles::DestinationWindow(Borough,Courier);
    const auto* Window=StopAt?Borough.Services.Find(StopAt->Code):nullptr;
    return Window?SitePin.FindRef(Window->Office):0;
}

void FLanwan::OfferServices(const Isles::FDirectory& Borough,int32 WindowNumber)
{
    using ERequest=Isles::ECounterUse;
    auto& Form=AtWindow;
    const auto* Counter=Borough.Services.Find(WindowNumber);
    const auto* Booth=Borough.Find(WindowNumber);
    const auto* Storefront=Counter?Borough.Find(Isles::PublicOffice(Counter->Office)):nullptr;
    auto* Holder=World.People.Find(Id);
    if(!Storefront||!Booth||!Holder){Form.Leave();return;}
    if(Form.Current!=WindowNumber)Form.Leave();
    Form.Menu.Reset();Form.Current=WindowNumber;Form.Refreshed=World.Time;
    Form.Open=Isles::DeskOpen(World.Chronicle,Borough,*Counter,World.Time);
    Form.Hint=Isles::ReportAt(*Booth,World.Time,World.Seed);
    const auto* Salesperson=World.Chronicle.Locals.Find(Isles::WorkerKey(Counter->Staff));
    Form.Attended=Counter->Staff==0||(Salesperson&&Salesperson->State==1&&Salesperson->HP>0);
    Form.Status=Form.Open?(Form.Attended?(Counter->Staff?TEXT("营业中"):TEXT("自助")):TEXT("店员正在返回")):TEXT("休息中");
    auto AddOption=[&](ERequest Action,const FString& Caption,int32 Fee=0,int32 ItemCode=0,int32 Amount=1)
    {
        Form.Menu.Add(Isles::FChoice{Action,ItemCode,Fee,Amount,Caption});
    };
    const FString& Trade=Counter->Trade;
    const auto* Book=World.Chronicle.Books.Find(Id);
    const auto* Scheduled=Isles::DestinationWindow(Borough,Book);
    const bool Expired=Book&&Book->Parcel.Destination&&(Book->Parcel.Due<World.Time||!Scheduled);
    if(Scheduled==Booth&&!Expired)
    {
        const bool Sample=Book->Progress.FindRef(Isles::ReturnSample)&&Book->Progress.FindRef(Isles::ManifestStep)==0;
        AddOption(Sample?ERequest::Collect:ERequest::HandIn,Sample?TEXT("核对实物，取得记录"):TEXT("交付并领取报酬"),-Book->Parcel.Reward);
    }
    if(Expired)AddOption(ERequest::Decline,TEXT("注销过期委托"));
    if(Isles::CareService(Trade))AddOption(ERequest::FirstAid,TEXT("包扎并诊治不适"),28);
    if(Trade==TEXT("repair")||Trade==TEXT("tool")||Trade==TEXT("salvage")||Trade==TEXT("tyre"))
    {
        const auto* GearPiece=Isles::WornItem(*Holder);
        if(GearPiece)AddOption(ERequest::ServiceGear,FString(TEXT("检修 "))+Lan::Label(GearPiece->Kind),
                               6+(100-GearPiece->Durability)/3);
    }
    if(Trade==TEXT("warm")||Trade==TEXT("bath"))AddOption(ERequest::WarmUp,TEXT("回暖与恢复体力"),12);
    if(WindowNumber==2032100)
    {
        AddOption(ERequest::Account,TEXT("现金存入账户"),0,0,100);
        AddOption(ERequest::Account,TEXT("从账户提取现金"),0,0,-100);
    }
    if(Trade==TEXT("ticket")||Trade==TEXT("ferry")||Trade==TEXT("night")||WindowNumber==2062100)
    {
        int32 DockNumber=0;
        Form.Hint=Isles::NextBoat(*Booth,World.Time,DockNumber);
        AddOption(ERequest::Transfer,TEXT("地图标记客运码头"),0,DockNumber);
    }
    if(!Scheduled&&!Expired&&(!Book||Book->LastJob.FindRef(WindowNumber)<=World.Time))
    {
        const int32 Research=Isles::ResearchStop(WindowNumber);
        if(const auto* Observation=Borough.Find(Research))
        {
            const int32 Bonus=28+FMath::Min(106,int32(FVector::Dist2D(Booth->Door,Observation->Door)*.16));
            AddOption(ERequest::FieldTrip,TEXT("实地核对  ")+Observation->Title,-Bonus,Research);
        }
        const int32 Destination=Isles::CargoTo(Booth->Ward);
        if(const auto* Dock=Borough.Find(Destination);Dock&&Counter->Staff&&WindowNumber%10==0&&
           (Counter->Office%100==10||WindowNumber==2040200||Trade==TEXT("freight")))
        {
            const auto* To=Borough.Services.Find(Destination);
            const auto* Unit=To?Borough.Find(To->Office):nullptr;
            if(Unit)
            {
                const int32 Bonus=54+FMath::Min(285,int32(FVector::Dist2D(Booth->Door,Dock->Door)*.072));
                AddOption(ERequest::Shipping,FString(Isles::Shipment(Booth->Ward))+TEXT(" 送至 ")+Unit->Title,-Bonus,Destination);
            }
        }
    }
    if(Trade==TEXT("weather")||Trade==TEXT("survey")||Trade==TEXT("scope")||Trade==TEXT("panorama")||Trade==TEXT("study"))
        AddOption(ERequest::Observe,TEXT("记录现场读数"));
    if(Counter->Staff||Trade==TEXT("food")||Trade==TEXT("supplies")||Trade==TEXT("repair")||Trade==TEXT("health"))
    {
        for(int32 ProductCode:Isles::Wares(*Counter))
        {
            if(ProductCode<=0||ProductCode>=Lan::Products)continue;
            const int32 ShelfPrice=Lan::Price(ProductCode);
            if(ShelfPrice<=0)continue;
            const int32 CountHere=Isles::AvailableGoods(World.Chronicle,WindowNumber,ProductCode,World.Time);
            AddOption(ERequest::Goods,Lan::Label(ProductCode),ShelfPrice,ProductCode,CountHere);
        }
    }
    if(Scheduled&&!Expired)
    {
        AddOption(ERequest::Route,TEXT("重新标记委托地点"));
        if(Book->Progress.FindRef(Isles::OriginDesk)==WindowNumber)AddOption(ERequest::Decline,TEXT("退回委托"));
    }
    if(Form.Menu.IsEmpty()||Trade==TEXT("info")||Trade==TEXT("report")||Trade==TEXT("lost"))
        AddOption(ERequest::Enquiry,TEXT("查找附近营业中的服务点"));
    Form.Selection=FMath::Clamp(Form.Selection,0,Form.Menu.Num()-1);
}


bool FLanwan::OrderHere(ARidgePawn& Visitor,int32 WindowNumber,int32 Option)
{
    using ERequest=Isles::ECounterUse;
    const auto& Borough=Visitor.Island->Shores.Directory;
    auto& Events=World.Chronicle;
    auto* Holder=World.People.Find(Id);
    const auto* Booth=Borough.Find(WindowNumber);
    if(!Holder||!Booth||AtWindow.Current!=WindowNumber||!AtWindow.Menu.IsValidIndex(Option))return false;
    const auto Request=AtWindow.Menu[Option];
    const FVector StandingAt=(Visitor.GetActorLocation()-FVector(0.,0.,Visitor.GetSimpleCollisionHalfHeight()))*.01;
    if(FMath::Abs(StandingAt.Z-Booth->Door.Z)>.74||FVector::DistSquared2D(StandingAt,Booth->Door)>2.16*2.16)return false;
    OfferServices(Borough,WindowNumber);
    // A transaction is tied to a quote. A refresh at shift change must
    // never turn a stale menu index into a different purchase.
    if(!AtWindow.Open||!AtWindow.Attended||!AtWindow.Menu.IsValidIndex(Option))return false;
    const auto& Fresh=AtWindow.Menu[Option];
    if(Fresh.Use!=Request.Use||Fresh.Fee!=Request.Fee||Fresh.Product!=Request.Product||Fresh.Amount!=Request.Amount)return false;
    auto& LocalManifest=Events.Books.FindOrAdd(Id);
    auto Reply=[&](const FString& Message)
    {
        AtWindow.Receipt=Message;
        AtWindow.Until=World.Time+93.;
    };
    if(Request.Fee>Holder->Cash){Reply(TEXT("随身现金不足"));return false;}
    auto ReleaseManifest=[&]()
    {
        const int32 PreviousPin=ParcelPin(Borough);
        LocalManifest.Parcel=Isles::FDelivery{};
        for(int32 Field:{Isles::OriginDesk,Isles::TargetDesk,Isles::ReturnSample,Isles::ManifestStep})LocalManifest.Progress.Remove(Field);
        if(Mark==PreviousPin)Mark=0;
    };
    switch(Request.Use)
    {
    case ERequest::Goods:
        {
            if(Request.Amount<=0){Reply(TEXT("今天的货已经卖完"));return false;}
            auto Packing=*Holder;
            FLanItem Packet{World.Serial+1,Request.Product};
            if(!Packing.Put(Packet)){Reply(TEXT("背包空间或负重不足"));return false;}
            Packing.Cash-=Request.Fee;
            *Holder=MoveTemp(Packing);
            ++World.Serial;
            const int32 Column=Isles::SupplySlot(WindowNumber,Request.Product);
            Events.Stock.Add(Column,Request.Amount-1);
            Events.Restock.Add(Column,(1.+FMath::FloorToDouble(World.Time/86400.))*86400.);
            Reply(Request.Label+TEXT("  已放进背包"));
            break;
        }
    case ERequest::FirstAid:
        if(Visitor.Health<=0)return false;
        if(Visitor.Health>=100&&Holder->Illness<=0.f){Reply(TEXT("目前无需诊治，未收费"));return false;}
        Holder->Cash-=Request.Fee;
        Visitor.Health=FMath::Min(100,Visitor.Health+37);Holder->Hp=Visitor.Health;
        Holder->Illness=FMath::Max(0.f,Holder->Illness-72.f);
        Reply(TEXT("伤口已处理，身体不适减轻"));
        break;
    case ERequest::ServiceGear:
        {
            const auto* GearPiece=Isles::WornItem(*Holder);
            if(!GearPiece)return false;
            const int32 BagSlot=Holder->Bag.IndexOfByPredicate([&](const FLanItem& Candidate){return Candidate.Id==GearPiece->Id;});
            if(BagSlot==INDEX_NONE)return false;
            Holder->Cash-=Request.Fee;
            Holder->Bag[BagSlot].Durability=100;
            Reply(TEXT("已修复，耐久度 100"));
            break;
        }
    case ERequest::WarmUp:
        if(Holder->Energy>=100.f&&Holder->BodyC>=36.9f){Reply(TEXT("体力和体温正常，未收费"));return false;}
        Holder->Cash-=Request.Fee;Holder->Energy=FMath::Min(100.f,Holder->Energy+40.f);
        if(Holder->BodyC<37.f)Holder->BodyC=FMath::Min(37.f,Holder->BodyC+1.6f);
        Reply(TEXT("手脚暖和了些，体力恢复"));
        break;
    case ERequest::Account:
        if(Holder->Cash<Request.Amount||Holder->Bank< -Request.Amount||
           Holder->Cash>MAX_int32-101||Holder->Bank>MAX_int32-101){Reply(TEXT("余额不足或已达上限"));return false;}
        Holder->Cash-=Request.Amount;Holder->Bank+=Request.Amount;
        Reply(FString::Printf(TEXT("账户余额 %d    随身现金 %d"),Holder->Bank,Holder->Cash));
        break;
    case ERequest::FieldTrip:
    case ERequest::Shipping:
        {
            if(LocalManifest.Parcel.Destination||LocalManifest.LastJob.FindRef(WindowNumber)>World.Time)return false;
            const auto* Destination=Borough.Find(Request.Product);
            if(!Destination||!Borough.Services.Contains(Destination->Code))return false;
            const bool RoundTrip=Request.Use==ERequest::FieldTrip;
            const double RangeMetres=FVector::Dist2D(Booth->Door,Destination->Door);
            // Enough time to wait through one closing period. No cargo
            // overwrites the independent food-delivery order or its items.
            const double Deadline=World.Time+(RoundTrip?72000.:100800.)+RangeMetres*12.;
            LocalManifest.Parcel=Isles::FDelivery{Booth->Ward,Destination->Ward,-Request.Fee,World.Time,Deadline};
            LocalManifest.Progress.Add(Isles::OriginDesk,WindowNumber);
            LocalManifest.Progress.Add(Isles::TargetDesk,Destination->Code);
            LocalManifest.Progress.Add(Isles::ReturnSample,RoundTrip?1:0);
            LocalManifest.Progress.Add(Isles::ManifestStep,0);
            Mark=ParcelPin(Borough);
            Reply(TEXT("已登记，前往 ")+Destination->Title);
            break;
        }
    case ERequest::Collect:
        {
            const int32 ReturnTo=LocalManifest.Progress.FindRef(Isles::OriginDesk);
            if(!Borough.Services.Contains(ReturnTo)||Isles::DestinationWindow(Borough,&LocalManifest)!=Booth||
                !LocalManifest.Progress.FindRef(Isles::ReturnSample)||LocalManifest.Progress.FindRef(Isles::ManifestStep)||World.Time>LocalManifest.Parcel.Due)return false;
            LocalManifest.Progress.Add(Isles::TargetDesk,ReturnTo);
            LocalManifest.Progress.Add(Isles::ManifestStep,1);
            Mark=ParcelPin(Borough);
            Reply(TEXT("记录已装袋，送回登记处"));
            break;
        }
    case ERequest::HandIn:
        {
            if(Isles::DestinationWindow(Borough,&LocalManifest)!=Booth||World.Time>LocalManifest.Parcel.Due||
                (LocalManifest.Progress.FindRef(Isles::ReturnSample)&&!LocalManifest.Progress.FindRef(Isles::ManifestStep)))return false;
            const int32 Fee=LocalManifest.Parcel.Reward;
            if(Fee<=0||Holder->Cash>MAX_int32-Fee)return false;
            LocalManifest.LastJob.Add(LocalManifest.Progress.FindRef(Isles::OriginDesk),World.Time+21600.);
            Holder->Cash+=Fee;++Holder->Trust;++LocalManifest.Delivered;
            ReleaseManifest();
            Reply(FString::Printf(TEXT("已签收，报酬 +%d    累计 %d 次"),Fee,LocalManifest.Delivered));
            break;
        }
    case ERequest::Decline:
        if(!LocalManifest.Parcel.Destination)return false;
        ReleaseManifest();
        Reply(TEXT("运单已注销"));
        break;
    case ERequest::Transfer:
        {
            const int32 PierNumber=RegionalStart-int32(UE_ARRAY_COUNT(Isles::Ports))+Request.Product;
            if(!Doors.IsValidIndex(PierNumber)||Request.Product<0||Request.Product>=int32(UE_ARRAY_COUNT(Isles::Ports)))return false;
            Mark=PierNumber;
            Reply(FString(TEXT("已标记 "))+Isles::Ports[Request.Product].Title);
            break;
        }
    case ERequest::Route:
        Mark=ParcelPin(Borough);
        Reply(TEXT("已重新标记委托地点"));
        break;
    case ERequest::Observe:
        {
            const auto Meter=IslandClimate::At(Booth->Door,World.Time,World.Seed);
            const int32 Sample=int32(FMath::RoundToInt(Meter.Celsius*10.f));
            const auto* Previous=LocalManifest.Progress.Find(WindowNumber);
            Reply(Previous?FString::Printf(TEXT("上次 %.1f℃    本次 %.1f℃"),*Previous*.1,Sample*.1):
                  FString::Printf(TEXT("首次记录 %.1f℃    风速 %.1f 米/秒"),Sample*.1,Meter.Wind));
            LocalManifest.Progress.Add(WindowNumber,Sample);
            break;
        }
    case ERequest::Enquiry:
        {
            double BestRange=1.e18;
            const Isles::FSite* Found=nullptr;
            for(const auto& Desk:Borough.Services)
            {
                if(!Desk.Value.Staff||Desk.Key==WindowNumber||!Isles::DeskOpen(Events,Borough,Desk.Value,World.Time))continue;
                const auto* Place=Borough.Find(Desk.Value.Office);
                if(!Place||!SitePin.Contains(Place->Code))continue;
                const double Distance=FVector::DistSquared(Place->Door,Booth->Door);
                if(Distance>8.*8.&&Distance<BestRange){Found=Place;BestRange=Distance;}
            }
            if(!Found){Reply(TEXT("附近没有正在营业的服务点"));return false;}
            Mark=SitePin.FindRef(Found->Code);
            Reply(TEXT("已标记 ")+Found->Title);
            break;
        }
    default:return false;
    }
    return true;
}

void FLanwan::ShoreFront(ARidgePawn& Visitor,APlayerController& Input,float StepSeconds)
{
    const auto& Borough=Visitor.Island->Shores.Directory;
    const FVector StandingAt=(Visitor.GetActorLocation()-FVector(0.,0.,Visitor.GetSimpleCollisionHalfHeight()))*.01;
    const bool Ready=!Panel&&!InCar()&&!Inspect&&Visitor.Health>0&&!Motion.Busy()&&!Training.Active()&&!Training.Shop&&
        !Training.AtLine&&!Reception.Desk&&!YardContact&&!Visitor.Island->OnScenicRide()&&!Visitor.Island->OnBus()&&
        !Visitor.Island->OnTrain();
    const Isles::FServicePoint* Nearby=nullptr;
    double RangeSq=2.12*2.12;
    if(Ready)
    {
        for(const auto& Desk:Borough.Services)
        {
            const auto* Counter=Borough.Find(Desk.Key);
            if(!Counter||FMath::Abs(Counter->Door.Z-StandingAt.Z)>.715)continue;
            const double Distance=FVector::DistSquared2D(StandingAt,Counter->Door);
            if(Distance>=RangeSq)continue;
            if(Desk.Value.Staff)
            {
                const FVector ToWorker=Counter->At(1.)-Counter->Door;
                if(FVector::DotProduct(StandingAt-Counter->Door,ToWorker)>.773)continue;
            }
            if(Visitor.GetWorld()->LineTraceTestByChannel(Visitor.Eye->GetComponentLocation(),
                Counter->Door*100.+FVector(0.,0.,139.),ECC_Visibility,FCollisionQueryParams(NAME_None,false,&Visitor)))continue;
            RangeSq=Distance;Nearby=&Desk.Value;
        }
    }
    ShoreEmployees(Visitor,StepSeconds,Nearby?Nearby->Staff:Reception.Desk?740000+Reception.Desk:0);
    if(!Nearby)
    {
        if(!Motion.Busy())AtWindow.Leave();
        return;
    }
    const bool Different=AtWindow.Current!=Nearby->Window;
    if(Different||!AtWindow.Attended||AtWindow.Refreshed+9.5<=World.Time||AtWindow.Refreshed>World.Time)
        OfferServices(Borough,Nearby->Window);
    const int32 Options=AtWindow.Menu.Num();
    if(!Options||!AtWindow.Open)return;
    if(Input.WasInputKeyJustPressed(EKeys::Left))AtWindow.Selection=(AtWindow.Selection+Options-1)%Options;
    if(Input.WasInputKeyJustPressed(EKeys::Right))AtWindow.Selection=(AtWindow.Selection+1)%Options;
    if(!Input.WasInputKeyJustPressed(EKeys::Y)||!AtWindow.Attended)return;
    const int32 Choice=AtWindow.Selection;
    const auto Gesture=AtWindow.Menu[Choice].Use==Isles::ECounterUse::Goods?IslandActions::EHands::Take:IslandActions::EHands::Sign;
    if(OrderHere(Visitor,Nearby->Window,Choice))
    {
        Motion.Hands.Play(Gesture,.89);
        OfferServices(Borough,Nearby->Window);
        Store(Visitor);
    }
}
