// The tutorial is local to the human account. No peer goes through these callbacks.
namespace Lessons121
{
struct FCard {int Door;const TCHAR* Name;const TCHAR* Action;};
static constexpr FCard Cards[]={
    {3,TEXT("初到中庭"),TEXT("跟随白色导航带走到创新园中庭门口")},
    {1,TEXT("清点背包"),TEXT("在云顶大厦门口按 Tab 或 B 查看背包")},
    {7,TEXT("艺术馆夜巡"),TEXT("在缪斯艺术馆门口按 C 打开手电")},
    {9,TEXT("市民问路"),TEXT("在市民大厦附近面向居民按 F 交谈")},
    {8,TEXT("港口低姿"),TEXT("在海港中心门口蹲下")},
    {68,TEXT("早班快跑"),TEXT("在面包店门前松开 Shift 跑动")},
    {140,TEXT("商场寻物"),TEXT("在日光商场附近拾取一件物品")},
    {2,TEXT("远光信号"),TEXT("在南埠中心门口按 C 切到远光")},
    {4,TEXT("查看街区"),TEXT("在太平洋中心门口放大地图查看街道")},
    {6,TEXT("回家小路"),TEXT("在椴树公馆门口打开地图查看撤离点")}
};
}
void FLanwan::Land(ARidgePawn& P,FLanRunner& R)
{
    // Only try streamed city streets. The spawn must have a floor, standing room and an exit.
    TArray<int> Sites={1,2,3,4,5,6,7,8,9,10,12,14,15,16,68,71,140};
    FRandomStream Rand(World.Edition);
    FCollisionQueryParams Q(NAME_None,false,&P);
    auto* Scene=P.GetWorld();
    const double Height=P.GetCapsuleComponent()->GetScaledCapsuleHalfHeight();
    const FVector Lift(0,0,Height+4);
    auto Capsule=P.GetCapsuleComponent()->GetCollisionShape();
    R.Spawn=90;
    for(int Trial=0;Trial<4;++Trial)
    {
        int I=Rand.RandRange(0,Sites.Num()-1),Door=Sites[I];Sites.RemoveAtSwap(I);
        const FVector Origin=Doors[Door];
        P.SetActorLocation(Origin+Lift);P.Island->Stream(true);
        auto Floor=[&](FVector& V){
            int X=FMath::FloorToInt((V.X+102400)/100),Y=FMath::FloorToInt((V.Y+102400)/100);
            FHitResult H;
            if(!(*Cost)[Y*4096+X]||!Scene->LineTraceSingleByChannel(H,V+FVector(0,0,90),V-FVector(0,0,180),ECC_Pawn,Q)||H.ImpactNormal.Z<.93)return false;
            V=H.ImpactPoint+Lift;
            return !Scene->OverlapBlockingTestByChannel(V,FQuat::Identity,ECC_Pawn,Capsule,Q);
        };
        for(int K=0;K<40;++K)
        {
            const FVector Dir=FRotator(0,Rand.FRandRange(-180,180),0).Vector();
            FVector At=Origin+Dir*Rand.RandRange(340,970),Ahead=At-Dir*280;
            if(!Floor(At)||!Floor(Ahead)||FMath::Abs(At.Z-Ahead.Z)>30||
                Scene->SweepTestByChannel(At,Ahead,FQuat::Identity,ECC_Pawn,Capsule,Q))continue;
            World.Landing=Door;P.SetActorLocation(At,false,nullptr,ETeleportType::TeleportPhysics);
            P.GetController()->SetControlRotation((-Dir).Rotation());return;
        }
    }
    World.Landing=-1;P.Island->Warp(90);
}

void FLanwan::TrackLesson(ARidgePawn& P,int I)
{
    if(I<0||I>=10||(World.Lessons&(1<<I)))return;
    World.Tracking=I;int J=Lessons121::Cards[I].Door;
    Navigate(FVector2D(Doors[J]),J);Mark=J;
    MessageTime=0;Store(P);
}
void FLanwan::Practice(ARidgePawn& P,bool Sprint)
{
    int I=World.Tracking;
    if(I<0||I>=10||World.Lessons&(1<<I)||InCar()||!P.Health)return;
    const auto& Card=Lessons121::Cards[I];
    FVector Gap=P.GetActorLocation()-Doors[Card.Door];
    if(Gap.Size2D()>(I==3||I==6?3200.:950.)||FMath::Abs(Gap.Z)>255)return;
    bool Lit=Torch.IsValid()&&Torch->IsVisible();
    bool Done=false;
    switch(I)
    {
    case 0:Done=!Panel;break;
    case 1:Done=InventoryOpen();break;
    case 2:Done=Lit;break;
    case 3:Done=Listener>=0&&P.GetController()&&Cast<APlayerController>(P.GetController())->WasInputKeyJustPressed(EKeys::F);break;
    case 4:Done=P.bIsCrouched;break;
    case 5:Done=Sprint;break;
    case 6:Done=Pickup121;break;
    case 7:Done=Lit&&FarBeam;break;
    case 8:Done=Panel==2&&MapRadius<35000;break;
    case 9:Done=Panel==2&&!ChartTab&&!World.Exits.IsEmpty()&&MapRadius>=180000;break;
    }
    if(!Done)return;
    World.Lessons|=1<<I;World.Tracking=-1;World.People.FindChecked(Id).Cash+=25;
    if(Panel==2&&!ChartTab&&Filter.IsEmpty())Search();
    if(TargetDoor==Card.Door){Navigating=false;++Generation;Path.Reset();}
    Say(FString(Card.Name)+TEXT("   已完成   +25 岛元"));Store(P);
}

FString FLanwan::Resident(int Key)const
{
    if(Key<0)return TEXT("调度站");
    if(World.Community.Bound)
    {
        int I=World.Community.Index(Key);
        if(I>=0)return World.Community.Name(I);
    }
    if(Key<24)return Quay::Posts[Key].Name;
    if(World.Town.IsValidIndex(Key))return Names.FindRef(World.Town[Key].Skin);
    const FString Surname=TEXT("林陈张王朱李周方黄马江许郑孙叶顾韩吴宋齐陆秦苏杜赵沈金石余刘徐杨罗白胡陶钟谢夏何董");
    const FString Middle=TEXT("安星青海清秋雨晓天一如景思子明宁松春云文嘉乐世知若向成南月林远晨书怀小元正北");
    const FString End=TEXT("晴平兰明文青安华川玉雪泉东光阳宁枫然林海舟松星山江月凡霞风莺禾竹言云泽君新");
    uint32 N=uint32(Key==10020?50000+World.Cases:Key)*2377u+uint32(World.Seed);
    FString Out;Out.AppendChar(Surname[N%Surname.Len()]);N/=Surname.Len();
    Out.AppendChar(Middle[N%Middle.Len()]);N/=Middle.Len();Out.AppendChar(End[N%End.Len()]);
    return Out;
}
int FLanwan::Specialty(int Key)const
{
    if(Key>=0&&Key<24)
    {
        const int Type[]={7,7,5,0,1,0,5,0,2,2,5,1,3,3,3,6,6,4,4,4,8,8,8,0};
        return Type[Key];
    }
    if(Rooms.IsValidIndex(Key-20000))return Rooms[Key-20000].Role==6?4:Rooms[Key-20000].Role;
    if(Travellers.IsValidIndex(World.TravelSlot(Key)))
    {
        const auto& A=Travellers[World.TravelSlot(Key)];
        const int Type[]={6,5,1,6,0,0};
        return A.Police?4:A.Home?6:Type[A.Task%6];
    }
    return Key==10020?8:Key>=10005&&Key<=10012?4:Key>=10000?5:0;
}
namespace Lessons121
{
struct FAccount
{
    int Role,Mode;
    const TCHAR *Title,*Past,*Event,*Goal,*Plan,*Evidence,*End;
};
static constexpr FAccount Accounts[]={
    {0,2,TEXT("空屋的灯"),TEXT("搬走前我把钥匙交给邻居，请他替我关掉总闸。"),TEXT("上周空屋每晚都亮灯，电费单却一直是零。"),TEXT("那是父亲遇险时约好的求救信号，"),TEXT("我会带着救援队回去看。"),TEXT("屋顶上发现了一块旧太阳能板。"),TEXT("被困的守房人获救了，他认得你留下的记号。")},
    {0,3,TEXT("没有落款的汇款"),TEXT("我在岛外打工时，每个月给母亲汇一笔钱。"),TEXT("她去世半年后，邮局还在退给我盖好收讫章的存根。"),TEXT("我怕有人冒领了她的救济金，"),TEXT("我会把这件事查到底。"),TEXT("领款人一直没动过那笔钱。"),TEXT("原来母亲早给外孙办了助学账户。")},
    {0,1,TEXT("台风后的猫"),TEXT("撤离时我把猫交给了隔壁的男孩。"),TEXT("他家第二天就搬走了，猫项圈上的铃声却每晚都从旧楼传来。"),TEXT("我怕它被困在夹层，"),TEXT("听见回应我就去接它。"),TEXT("空调管里传来了抓挠声。"),TEXT("猫跟着维修工出来了，还带着两只小猫。")},
    {0,4,TEXT("错送的婚纱"),TEXT("母亲给我改好了婚纱，自己却没能等到婚礼那天。"),TEXT("我去洗衣店取衣服，袋子里竟装着一套军装。"),TEXT("店主只记得有人一早来过，"),TEXT("找到裙子我就能把它留给女儿。"),TEXT("军装口袋里有另一张取衣票。"),TEXT("两家人换回了衣服，还一起拍了合照。")},
    {1,1,TEXT("停在凌晨的钟"),TEXT("我每天负责给办公楼校时。"),TEXT("停电后整层楼都慢了七分钟，值班员因此被当成擅离岗位。"),TEXT("他那晚其实在救人，"),TEXT("我想替他申请复职。"),TEXT("备用机留下了准确的通电时刻。"),TEXT("值班记录已更正，他明天回来上班。")},
    {1,0,TEXT("多出的工号"),TEXT("同事离职后，我替她整理抽屉。"),TEXT("工资表上多出了一个不存在的人，薪水正好等于她被扣掉的奖金。"),TEXT("我怀疑有人在做假账，"),TEXT("我会把原件送去审计。"),TEXT("两份工资表出自同一台打印机。"),TEXT("冒领的奖金已追回，同事收到了欠款。")},
    {1,5,TEXT("迟到的辞职信"),TEXT("我师父退休那年给自己寄了封信，嘱咐我十年后拆开。"),TEXT("昨天信封送到了，里面是被人撕过的施工图。"),TEXT("楼里正要改建，图上那道裂缝让我不安，"),TEXT("我会通知工人先离开。"),TEXT("图上的承重柱后来被墙封住了。"),TEXT("工程暂缓，检查人员找到了松脱的支架。")},
    {1,4,TEXT("遗失的印章"),TEXT("刚调来这里时，我把公章锁进了档案室。"),TEXT("今天三张拆迁通知上竟有它的印迹，而封条一直没破。"),TEXT("有人要趁居民离岛占下房子，"),TEXT("我会把假通知撤掉。"),TEXT("纸上的印迹少了一道缺口。"),TEXT("伪造的通知作废了，住户没有被赶走。")},
    {2,3,TEXT("过敏名单"),TEXT("我接手食堂时，前任特意留了一份不能吃花生的客人名单。"),TEXT("早上新菜单换过，名单也不见了，今晚还有一车学生来吃饭。"),TEXT("我不敢冒险开餐，"),TEXT("确认过后我会另备一锅。"),TEXT("校车司机保存了一份家长回执。"),TEXT("孩子们都吃到了安全的晚餐。")},
    {2,1,TEXT("海边的最后一桌"),TEXT("老渔夫每次出海都来订一桌庆功饭。"),TEXT("船队已经返港两天，这次却没人来，只有一笔预付的饭钱。"),TEXT("我想知道他们是不是还困在外面，"),TEXT("如果有需要我就把饭送过去。"),TEXT("船队临时改去接应难民了。"),TEXT("热汤送上了救援船，老渔夫又订了下周的位子。")},
    {2,2,TEXT("冰柜报警"),TEXT("我把一整天的收入换成了新鲜鱼虾。"),TEXT("天还没亮冰柜就响了，电闸上多了一条来路不明的接线。"),TEXT("冷库可能也断了电，"),TEXT("我会把没坏的食材先分出去。"),TEXT("线路一直通向临时救护站。"),TEXT("供电恢复后，店里给救护站留了一组电池。")},
    {2,5,TEXT("奶奶的配方"),TEXT("奶奶把做糕点的配方缝进了围裙。"),TEXT("老店关门那天围裙被人当成旧布捐走，家里没人记得最后一道工序。"),TEXT("我找到了收衣服的车，"),TEXT("开张时第一盘糕点会送给街坊。"),TEXT("布料被裁成了救济包的内衬。"),TEXT("配方还在，巷口又飘出了桂花香。")},
    {3,0,TEXT("失温的血箱"),TEXT("我负责把血浆从码头送到手术室。"),TEXT("接班时有一只保温箱的封条开了，记录器却一直显示低温。"),TEXT("如果中途换过箱子，手术就得推迟，"),TEXT("我会按结果重新配血。"),TEXT("记录器属于前一批物资。"),TEXT("新血浆及时送达，病人平安出了手术室。")},
    {3,1,TEXT("病房的口琴"),TEXT("一位失语的病人每天都吹同一支曲子。"),TEXT("昨夜走廊有人接上了后半段，等我跑出去人已经走了。"),TEXT("也许来人知道他的姓名，"),TEXT("我会替他联系家属。"),TEXT("曲子是旧船厂的换班铃。"),TEXT("老工友带来了照片，家人终于找到了他。")},
    {3,2,TEXT("停电的呼吸机"),TEXT("我答应让病人回家过生日，替他借了便携呼吸机。"),TEXT("刚才家属来电说备用电源撑不到天亮，街上又封了路。"),TEXT("我要确认哪条路还能送电池，"),TEXT("我会跟着下一辆车过去。"),TEXT("后巷的应急灯还在工作。"),TEXT("电池已经换好，病人在家里吹灭了蜡烛。")},
    {3,3,TEXT("走失的导盲犬"),TEXT("入院那天，一位老人把导盲犬交给了门卫。"),TEXT("火警演练结束后，门卫回来发现绳子断了，老人一直不肯出院。"),TEXT("有人在街上听到了犬铃，"),TEXT("我想陪他们一起回家。"),TEXT("它去老车站等主人了。"),TEXT("导盲犬回到了老人身边，护理员送他们上了车。")},
    {4,2,TEXT("求救的闪光"),TEXT("巡夜时我注意到一扇窗有规律地闪烁。"),TEXT("房东说屋里空着，可每当巡逻车靠近，光就会突然熄灭。"),TEXT("我怀疑有人被关在里面，"),TEXT("我会带队从楼后接应。"),TEXT("灯光是在回应对面屋顶的手电。"),TEXT("两名被困的巡线员获救，积水区已封锁。")},
    {4,3,TEXT("旧案的目击者"),TEXT("三年前我接手过一起逃逸案。"),TEXT("唯一的证人当年没开口，昨天却托人送来一张写着车号的纸。"),TEXT("我怕他受到威胁，"),TEXT("核实后我会申请重新立案。"),TEXT("证人一直在替伤者照顾家人。"),TEXT("司机承认了当年的事，证人终于肯署名。")},
    {4,5,TEXT("哨位的空白"),TEXT("我带新兵巡过这条街上每一座桥。"),TEXT("今早交班时两本日志都少了同一分钟，新兵坚持说有人叫他离开。"),TEXT("那是巡逻线上唯一的盲区，"),TEXT("我会重排今晚的岗哨。"),TEXT("潮汐让两名哨兵同时绕了路。"),TEXT("岗哨前移，桥下再没有无人值守的时段。")},
    {5,3,TEXT("抵押的相机"),TEXT("有个年轻人用相机换了离岛路费，约好开春就赎回去。"),TEXT("昨天有人拿着当票来取，相片里的脸却跟他完全不同。"),TEXT("我不能随便交出去，"),TEXT("确认身份后再决定交给谁。"),TEXT("来人拿的是双胞胎弟弟的票。"),TEXT("兄弟俩一起取回相机，留下了一张合影。")},
    {5,4,TEXT("空箱的重量"),TEXT("我给几家杂货店合订过一批电池。"),TEXT("到货时每箱重量都对，打开却全是碎石，承运人拒绝赔付。"),TEXT("同一批封箱带还有余料，"),TEXT("我准备拿着证物去索赔。"),TEXT("封箱带上有二次加热的痕迹。"),TEXT("仓库承认货物被换过，几家店收回了货款。")},
    {5,0,TEXT("柜台下的抽屉"),TEXT("我盘店时答应老店主永远不卖最后一个抽屉。"),TEXT("昨天有人出高价来买，半夜又有人撬了锁，只拿走一叠收据。"),TEXT("上面记着整条街的欠款，"),TEXT("我要赶在有人上门骗钱前通知街坊。"),TEXT("收据上都盖过已付的印章。"),TEXT("街坊认清了骗局，没有再交第二次钱。")},
    {6,0,TEXT("无人签收的花"),TEXT("每周三我都要给海边送一束花。"),TEXT("这周桥断了，订单却显示已经签收，收花的人还打电话问我在哪儿。"),TEXT("我怀疑有人冒用了车号，"),TEXT("查清楚我才敢再接单。"),TEXT("另一辆车用了我的旧车牌。"),TEXT("车牌注销了，鲜花终于送到本人手上。")},
    {6,2,TEXT("车灯下的路标"),TEXT("我开夜车十年，从没走错回家的路。"),TEXT("连续两晚，路牌都把我领向断桥，天亮却又恢复原样。"),TEXT("有人趁夜里转动路牌，"),TEXT("我会把情况报告给车队。"),TEXT("反光漆下面还有一道旧箭头。"),TEXT("车队换掉了旧牌，最后一班车安全到站。")},
    {6,7,TEXT("未到站的包裹"),TEXT("我替一名水手把包裹送回老家。"),TEXT("门牌没错，原来的院子却已改成临时学校，孩子们说有人每天来等车。"),TEXT("我不想把包裹退回海上，"),TEXT("我会再跑一趟。"),TEXT("等车的人正是水手的父亲。"),TEXT("老人收下包裹，把回信托给了下一班车。")},
};
}
int FLanwan::Narrative(int Key)const
{
    if(Key<24)return -1;
    int Role=Specialty(Key);
    int Count=1;
    for(auto& A:Lessons121::Accounts)Count+=A.Role==Role;
    int Pick=int(HashCombineFast(uint32(Key),uint32(World.Seed))%Count);
    if(!Pick)return -1;
    for(int J=0;J<UE_ARRAY_COUNT(Lessons121::Accounts);++J)
        if(Lessons121::Accounts[J].Role==Role&&!--Pick)return J;
    return -1;
}
int FLanwan::Method(int Key,int Fallback)const
{
    static const int Modes[]={1,0,5,3,0,4,4,3,5,4,2,7,0,3,0,2,5,1,3,5,6,4,3,1};
    if(Key>=0&&Key<24)return Modes[Key];
    int J=Narrative(Key);
    return J<0?Fallback:Lessons121::Accounts[J].Mode;
}
FString FLanwan::History(int Key,int Story)const
{
    static const TCHAR* People[]={
        TEXT("父亲去世后，我把他的录音棚搬进中庭。上周试麦，耳机里竟传来父亲报时的声音，日期却是昨天。只有旧广播室还留着他的母带。我怕有人用它发假警报，想让你帮我追查信号。"),
        TEXT("我带学生去海边写生，回来时少了一本画册。失主说不急，可她第二天就退了学。昨天我在旧货摊认出了封面，里面全是她家搬走前的街景。我想在她离岛前找回那一页。"),
        TEXT("弟弟第一次独自修车，我替他签了检修单。那辆车半路失控，弟弟从此不敢再碰扳手。拆下来的刹车片却印着另一家店的章。我想查清零件从哪儿来的，给伤者一个交代。"),
        TEXT("我在夜校学会计，白天给车站抄票号。有一张作废的票每晚都能进站，号码正是母亲失踪那天买的。我不敢惊动值班员，怕最后一条线索也断掉。请帮我沿着车票找人。"),
        TEXT("市民大厦搬库那年，我把一箱受潮的户籍卡登记成废纸。昨天有人拿着半张卡来找亲生父亲，我才知道箱子还在。转运单上有两个地址，我得在清库前把它追回来。"),
        TEXT("我和老伴在商场外种过一排树。他去世后，我在树根下埋了他的信。施工队连夜移走了树，只留下几张褪色的标签。我想在下个花期前认出它，把信带回家。"),
        TEXT("那天码头涨潮，我擅自提前关了闸，救下货场却困住了一条小船。船主没来索赔，只托人问我有没有见到一只蓝箱子。箱里是他女儿的助听器，我得把它找回来。"),
        TEXT("我坐夜船来看病，醒来时床边多了一双湿鞋。护士说有人背我走了两条街，连车费都替我垫了。那人只留下半截登船牌。我想赶在下一班船开走前，亲口道谢。"),
        TEXT("父亲教我的第一件事是把卖剩的面包留给夜班工人。最近篮子每天原封不动，工人却说取货地点改了。我从没贴过通知。请查查是谁把人带走了，今晚不能再让他们挨饿。"),
        TEXT("我给一位常客留了三年的靠窗座位。上个月她不再来，今天有人用她的杯子换走了寄存的钥匙。杯底那道裂纹是画出来的。我得在她回家前弄明白钥匙去了哪里。"),
        TEXT("商场火警那天，我让员工先撤，自己最后锁门。复盘时，监控里还有个孩子在玩具柜台后面。家长说孩子已被人送回，却没人知道那人怎么进去的。我需要查出那条安全通道。"),
        TEXT("我父亲开了二十年末班车，退休后每晚还会来站台数人。昨天他坚持说最后一班少了两名乘客。上车记录证实他是对的。我得在明早交班前查明他们在哪里下了车。"),
        TEXT("急诊室停电时，我把两个同姓病人的腕带装进了同一个袋子。现在有人要接亲属回家，病历却对不上。我不能靠猜。请帮我找到转运那晚留下的交接记录。"),
        TEXT("巡诊路上我给一位独居老人留下了备用药箱。今天药箱被送回医院，里面全是写着陌生地址的小纸条。老人从不出门，恐怕是替别人求救。请帮我确认谁还在等药。"),
        TEXT("我曾答应一名小病人，等她能独自走路就带她去看海。她出院时只留下一张盖错章的复诊单。海边栈道快修好了，我想先核对她的新住址，别再让她白等。"),
        TEXT("我常载夜班护士回家。上周一位乘客让我在半路停车，自己跑去帮一辆抛锚的车。从那以后她再没来坐车。行车记录只有灯光和雨声，我想把那段路重新走一遍。"),
        TEXT("我运的第一车救援物资少了两箱，赔款让我卖掉了旧车。昨天在仓库门口，我看见那两箱货还封着原条码。我需要证据证明它们根本没上车，才能拿回押金。"),
        TEXT("我当巡警头一天，师父说最怕两个人同时报同一个假案。昨晚两处报警把整支队伍调离了医院，药房随即失窃。我要查出两通电话的先后，免得今晚再中计。"),
        TEXT("第一次尸潮时我守在车站，最后一个上车的人把座位让给了孩子。后来清点名单，那人却被记作已撤离。我一直没敢签字。请帮我核对两处哨位的记录，我要知道他去了哪里。"),
        TEXT("我带队封过商场的后门，第二天有人从里面敲门。我们救出了被困的人，却发现封条完好无损。队员们因此互相猜疑。我得先查清有没有另一条路，再决定谁该负责。"),
        TEXT("当年我替码头的人卖假票，妹妹也买到了一张，没能赶上撤离船。我认得票上的暗记，却找不到刻章的人。昨天暗记又出现在街口。这一次我要让他付出代价。"),
        TEXT("我撮合过一笔旧船交易，买家付了全款，卖家却连夜拆走了发动机。两家人都以为我拿了好处。现在有人愿意交出当晚的装货单，我要靠它把自己的名声拿回来。"),
        TEXT("我在桥下过冬时，有人每晚把热汤放在台阶上。后来那人被指认偷了旧票，我知道他当时在哪儿，却没人肯听。请替我找个能开口的证人，别让他替别人背账。"),
        TEXT("为了找失散的哥哥，我追着一张旧船票来到岛上。售票人说哥哥已经走了，可我昨晚听见有人在码头吹我们小时候的口哨。末班船快开了，我想查清是谁在等我。")
    };

    struct FArc {const TCHAR *Past,*Break,*Need,*Future;};
    static const FArc Arcs[]={
        {TEXT("我和妹妹从小住在岛上。"),TEXT("上次海水进了家门，我们分头撤离，之后只收到一张没有地址的明信片。"),TEXT("我认出了角落的街灯，想请你帮我查清她走过的路。"),TEXT("一有消息，我就把家里的灯点起来，等她回来。")},
        {TEXT("我替街坊保管旧档案。"),TEXT("停电那晚，两份住户名单对不上，三家人没能领到过冬的钱。"),TEXT("我的签名就在上面，我得找回当晚的记录。"),TEXT("有了证据，我会亲自去给他们补办。")},
        {TEXT("我跟父亲学会了做面包。"),TEXT("风暴后我们给夜班的人留了热饭，可最后一车面粉没有到店。"),TEXT("送货人失去联系，我想请你查出断在哪一站。"),TEXT("找到原因，我就能重开夜里的窗口。")},
        {TEXT("我第一次值夜班就赶上了停电。"),TEXT("爷爷在门外等药，我却先把最后一盒给了孩子。天亮时他已被转走。"),TEXT("转院记录上只有一行地址，我一直没能去核对。"),TEXT("知道他去了哪里，我才能把药亲手送到。")},
        {TEXT("刚来岛上时，是老巡警教我认路。"),TEXT("一次警报把我们调到两条街，他护住了最后一班车，自己却没回来。"),TEXT("我需要查明是谁改了当时的信号。"),TEXT("查清后，我会把他的名字写回值班表。")},
        {TEXT("我用多年的存款盘下了一间小店。"),TEXT("开业第一天有人拿走了账本，供货人以为我想赖账。"),TEXT("有两张旧票还能对上时间，我需要有人帮我核实。"),TEXT("对清账目，我就能给街坊重新供货。")},
        {TEXT("我第一次独自跑夜车时迷了路。"),TEXT("一位老人带我走出大雾，可第二天我在后座发现了他的病历。"),TEXT("我沿路问了三天，才打听到他最后两次换车的地方。"),TEXT("找到他，我就能把病历还回去。")},
        {TEXT("我一直在记录岛上的声音。"),TEXT("艺术馆闭馆前，旧录音里传出了失联多年的同伴的声音。"),TEXT("我想从两处回声里确认录音的地点。"),TEXT("只要能对上，我就能去接他。")},
        {TEXT("我曾跟着码头的人倒卖旧票。"),TEXT("他们把假票交给我的家人，害她没能登上最后一班船。"),TEXT("现在有人愿意指认当年的买家，我要翻出旧账。"),TEXT("事情了结后，我会把自己的那一份也交出去。")}
    };
    const auto& A=Arcs[Specialty(Key)];
    static const TCHAR* Means[]={TEXT("对照两处的记录"),TEXT("在原地等候信号"),TEXT("用手电确认暗记"),TEXT("找另一位居民作证"),TEXT("带一件普通物品作证"),TEXT("再走一次原路复核"),TEXT("避开追捕后再来"),TEXT("等到接应的人出现")};
    if(Key>=0&&Key<24)return FString(People[Key])+TEXT("请")+Means[Story%8]+TEXT("。");
    const auto* Trip=Travellers.IsValidIndex(World.TravelSlot(Key))?&Travellers[World.TravelSlot(Key)]:nullptr;
    int Door=Rooms.IsValidIndex(Key-20000)?Rooms[Key-20000].Door:Trip?(Trip->Home?Trip->Home:Trips[Trip->Trip].Start):1+Key%16;
    if(!Addresses.IsValidIndex(Door))Door=1;
    FString StreetName,Place;Addresses[Door].Split(TEXT(" "),&StreetName,&Place);
    const int Alt=Narrative(Key);
    if(Alt>=0)
    {
        const auto& Life=Lessons121::Accounts[Alt];
        return TEXT("我叫")+Resident(Key)+TEXT("，常在")+Place+TEXT("一带。")+Life.Past+Life.Event+Life.Goal+TEXT("请")+Means[Story%8]+TEXT("。")+Life.Plan;
    }
    const int Person=Specialty(Key);
    const TCHAR* Clues[]={TEXT("寄出的邮戳"),TEXT("签收的底稿"),TEXT("最后一张送货单"),TEXT("转院的时间"),TEXT("那晚的值班表"),TEXT("买家的签名"),TEXT("夜车的票号"),TEXT("录音的时间"),TEXT("那一批旧票")};
    const TCHAR* DiscoveryTexts[]={TEXT("替我问过了街坊，只有一位老人记得"),TEXT("在修屋顶时翻出了旧报纸，夹页上写着"),TEXT("在旧物店买回一个记事本，里面记着"),TEXT("去车站问过，站务员不愿透露"),TEXT("冒雨赶到码头，才从守夜人那里打听到"),TEXT("陪我查了三天，发现有人故意改过"),TEXT("想起那晚有人在广播里反复念过"),TEXT("翻出一盒旧磁带，最后几秒提到了")};
    int Friend=20000+(Key*73+World.Seed)%FMath::Max(1,Rooms.Num());
    if(Friend==Key)Friend=20000+(Friend-19999)%Rooms.Num();
    return TEXT("我叫")+Resident(Key)+TEXT("，常在")+Place+TEXT("一带。")+A.Past+A.Break+
        Resident(Friend)+DiscoveryTexts[(Key*13+World.Seed)%8]+Clues[Person]+TEXT("。")+A.Need+TEXT("请")+Means[Story%8]+TEXT("。")+A.Future;
}
// A fixed set of staggered notices. The issue number is derived from island
// time, so no per-frame NPC scan is needed to age out unclaimed postings.
int FLanwan::PostOwner(int Slot)const
{
    if(Slot==386)return 20;
    if(Slot==384)return World.VictimId;
    if(Slot==385)return 18;
    return Slot<24?Slot:20000+int((int64(Slot-24)+World.Seed+int64(Issue(Slot))*383)%Rooms.Num());
}
int FLanwan::Issue(int Slot)const
{
    if(Slot==386)return 1;
    if(Slot==384)return World.Cases;
    if(Slot==385)return World.Wave;
    return 1+(int(World.Time/30)+Slot*137%384)/384;
}
int FLanwan::PostStory(int Slot,int Serial)const
{
    int Source=PostOwner(Slot);
    const int Modes[]={3,0,4,1,2,4,5,7,6};
    int Mode=Modes[Specialty(Source)];
    if(Serial%3==0)Mode=(Mode+1+Slot%7)%8;
    return int(((Slot+int64(Serial)*397+World.Seed)*37)%1024)*8+Method(Source,Mode);
}
bool FLanwan::Available(int Slot,int Serial,bool OperatorRequest)const
{
    if(World.Community.Bound&&Slot<384&&!OperatorRequest)return false;
    if(Slot<0||Slot>386||Rooms.IsEmpty()||Tales.Num()<8192||Issue(Slot)!=Serial)return false;
    if(auto* Stamp=World.Claimed.Find(Slot);Stamp&&*Stamp==Serial)return false;
    if(Slot==386&&(!World.Town.IsValidIndex(21)||World.Injuries.FindRef(21)>=100||World.Converted.Contains(21)))return false;
    if(Slot==384&&(!World.Site||!World.SuspectHP||World.Incident!=World.Cases||World.VictimId<0))return false;
    if(Slot==385&&!World.Wild.ContainsByPredicate([](const auto& Z){return Z.HP>0;}))return false;
    const int Source=PostOwner(Slot);
    if(World.Injuries.FindRef(Source)>=100||World.Converted.Contains(Source))return false;
    if(Slot==20&&Available(386,1))return false;
    if(Slot<384&&(Source==World.VictimId&&World.Incident==World.Cases&&World.Site))return false;
    for(const auto& Pair:World.Contracts)if(Pair.Value.Source==Source)return false;
    return true;
}
// Agent indices are non-negative. The tracked human job stays at -1 for
// compatibility. Other accepted jobs are addressed by their issuer.
void FLanwan::RefreshJournal()
{
    Personal.Reset();
    for(const auto& Pair:World.Contracts)if(Pair.Key<0)Personal.Add(Pair.Key);
    Personal.Sort([](int A,int B){return A>B;});
    PageStart=0;ChosenJob=Personal.IsEmpty()?0:Personal[0];ConfirmDrop=false;
    if(Panel==2&&!ChartTab&&Filter.IsEmpty())Search();
}
void FLanwan::EndPersonal(int Index)
{
    if(Index>=0||!World.Contracts.Remove(Index))return;
    if(Index==-1&&World.Tracking<0&&JobRoute==Generation)
    {
        Navigating=false;++Generation;Path.Reset();
    }
    RefreshJournal();
}
void FLanwan::ExpirePersonal(FVector Here)
{
    TArray<int,TInlineAllocator<4>> Ended;
    for(auto& Pair:World.Contracts)
    {
        if(Pair.Key>=0)continue;
        auto& Job=Pair.Value;
        if(Job.Since&&FVector::Dist2D(Here,Doors[Job.Stage==1?Job.Last:Job.First])>690)Job.Since=0;
        if(World.Time>=Job.Deadline||(Job.Fight==3&&World.Injuries.FindRef(21)>=100)||
            (Job.Fight==1&&(!World.Site||World.Cases!=Job.CaseId)))Ended.Add(Pair.Key);
    }
    for(int Index:Ended)EndPersonal(Index);
    if(Ended.Num())Say(TEXT("任务已结束"));
}
void FLanwan::TrackPersonal(int Index)
{
    FIslandRequest Next;
    if(Index>=0||!World.Contracts.RemoveAndCopyValue(Index,Next))return;
    FIslandRequest Previous;
    if(World.Contracts.RemoveAndCopyValue(-1,Previous))
    {
        Previous.Since=0;
        World.Contracts.Add(-2-Previous.Source,Previous);
    }
    World.Contracts.Add(-1,Next);
    World.Tracking=-1;OfferEnd=0;
    RefreshJournal();
    if(Next.Fight==3)Navigate(FVector2D(World.Town[21].Feet),0);
    else if(Next.Fight==1)Navigate(FVector2D(World.Suspect),0);
    else if(Next.Fight==2)
    {
        const auto Here=World.People.FindChecked(Id).Position;
        double Best=DBL_MAX;
        Navigating=false;++Generation;Path.Reset();
        for(const auto& Z:World.Wild)if(Z.HP>0)
        {
            const double D=FVector::DistSquared(Z.Position,Here);
            if(D<Best){Best=D;Navigate(FVector2D(Z.Position),0);}
        }
        if(!Navigating)Say(TEXT("等待下一波尸潮"));
    }
    else
    {
        Mark=Next.Stage==1?Next.Last:Next.First;
        Navigate(FVector2D(Doors[Mark]),Mark);
    }
    JobRoute=Generation;
}
int FLanwan::Reward(int Kind,int Story)const
{
    return Kind==3?260:Kind==2?145:Kind==1?190:85+Story%8*11;
}
FString FLanwan::Brief(int Key,int Story,int Kind)const
{
    if(Kind==3)return TEXT("阿凯的妹妹拿着假票被赶下了最后一班船。阿凯曾替老李倒卖船票，直到昨天才在账本上认出妹妹的票号。老李说只是替人转手，阿凯却认定是他设了局。他愿意出钱让你杀掉老李。这是私人复仇，警方会追捕你。");
    if(Kind==1)return TEXT("我叫")+Resident(Key)+TEXT("。我刚刚在街头遭到袭击，认出了行凶的人。他叫")+Resident(10020)+TEXT("。他又一次当街行凶，巡警正在赶来。这次我不要他再逃走。请在他离开前击杀他，别伤到旁人。");
    if(Kind==2)return TEXT("我是林卫。第一次尸潮时，我守住了车站，却没能把整条街的人带出去。现在又有活尸靠近，我得留下接应，不能离开。请击杀一名活尸，给居民留一条回家的路。");
    return History(Key,Story);
}
bool FLanwan::Take(int Who,int Slot,int Serial)
{
    if(Who<Quay::Count||Slot>=384||World.Contracts.Contains(Who)||!Available(Slot,Serial,true))return false;
    StartRequest(Who,PostOwner(Slot),PostStory(Slot,Serial));
    if(!World.Contracts.Contains(Who))return false;
    World.Claimed.Add(Slot,Serial);
    return true;
}
int FLanwan::ConversationTask(int Key)const
{
    if(Key<0||Rooms.IsEmpty()||Tales.Num()<8192)return -1;
    // Share the existing posting and claim with other adventurers.
    for(int Slot=386;Slot>=0;--Slot)
    {
        if(Slot<384&&Key<24&&Slot!=Key)continue;
        if(PostOwner(Slot)==Key&&Available(Slot,Issue(Slot),true))return Slot;
    }
    return -1;
}

void FLanwan::OfferTask()
{
    OfferSlot=PendingTask;PendingTask=-1;
    if(OfferSlot<0||Listener<0||PostOwner(OfferSlot)!=Listener||
       !Available(OfferSlot,Issue(OfferSlot),true))
    {Say(TEXT("这件事已经有人处理了。"));return;}
    ChatEnd=0;Notes=false;
    OfferFrom=Listener;SpeechStarted=World.Time;OfferEnd=World.Time+600;
    OfferSerial=Issue(OfferSlot);
    OfferBook=PostStory(OfferSlot,OfferSerial);
    Hail.Add(Listener,OfferEnd);
    if(Street.IsValidIndex(Listener))Street[Listener].ChatUntil=OfferEnd;
}

void FLanwan::AcceptTask()
{
    if(OfferEnd<=World.Time||Listener<0||OfferFrom!=Listener)return;
    OfferEnd=0;
    if(OfferSlot<0||PostOwner(OfferSlot)!=Listener||!Available(OfferSlot,OfferSerial,true))
    {Say(TEXT("任务已结束，请重新询问"));return;}
    World.Claimed.Add(OfferSlot,OfferSerial);
    const int Index=-2-Listener;
    StartRequest(Index,Listener,OfferBook);
    auto& Job=World.Contracts.FindChecked(Index);
    Job.Fight=OfferedFight();Job.CaseId=OfferSerial;
    if(Rooms.IsValidIndex(Listener-20000))
    {
        int ListenerDoor=Rooms[Listener-20000].Door;
        if(ListenerDoor!=Job.First&&ListenerDoor>0&&ListenerDoor<=Built)Job.Last=ListenerDoor;
    }
    if(Job.Fight==1)Job.Deadline=World.Dispatch;
    TrackPersonal(Index);
    Say(Navigating?TEXT("任务已接取，已开始导航"):TEXT("任务已接取，可在地图中查看"));
}
void FLanwan::ResolveFight(int Kind)
{
    int Index=0;
    for(const auto& Pair:World.Contracts)
    {
        const auto& Job=Pair.Value;
        if(Pair.Key>=0||Job.Fight!=Kind||World.Time>=Job.Deadline)continue;
        if(Kind==1&&World.Cases!=Job.CaseId)continue;
        Index=Pair.Key;break;
    }
    if(!Index)return;
    auto& Job=World.Contracts.FindChecked(Index);
    auto& R=World.People.FindChecked(Id);
    R.Cash+=Reward(Kind,Job.Story);if(Kind!=3)++R.Trust;
    Say(Kind==3?FString(TEXT("阿凯拿到了旧账本。老李已死，警方正在追查   +260")):Resident(Job.Source)+(Kind==1?TEXT(" 已得到消息，袭击者已死   +190"):TEXT(" 已带人离开危险区   +145")));
    ++World.Memories.FindOrAdd(Job.Source);
    GiveCard(Job.Source);
    EndPersonal(Index);
}

bool FLanwan::BulletinInput(ARidgePawn& P,bool Click,bool Released)
{
    if(Click&&Lan::In(Mouse,74,22,492,40))
    {
        ChartTab=FMath::Clamp(int(Mouse.X-74)/164,0,2);ConfirmDrop=false;Dragging=false;
        if(ChartTab==2)RefreshJournal();
        if(ChartTab==0){Filter.Reset();Search();MapRadius=AtlasRadius;Center={102400,102400};}
        return true;
    }
    if(!ChartTab)return false;
    if(ChartTab==1&&Released&&Dragging&&(Mouse-DragFrom).Size()<=5)
    {
        for(int I=0;I<10;++I)
        {
            FVector2D At=Badge(I);
            if((At-Mouse).Size()<=20&&Lan::In(At,20,20,1240,1040))
            {Dragging=false;TrackLesson(P,I);return true;}
        }
    }
    if(!Click||!Lan::In(Mouse,1300,146,520,839))return false;
    if(ChartTab==1)
    {
        if(Lan::In(Mouse,1310,226,500,560))TrackLesson(P,int(Mouse.Y-226)/56);
        if(Lan::In(Mouse,1310,914,500,68))
        {
            if(World.Tracking>=0){World.Tracking=-1;Navigating=false;++Generation;Path.Reset();Store(P);}
            else {ChartTab=0;Search();}
        }
        return true;
    }
    if(Personal.IsEmpty())return true;
    if(Lan::In(Mouse,1310,207,500,360))
    {
        int J=PageStart+int(Mouse.Y-207)/60;
        if(Personal.IsValidIndex(J))ChosenJob=Personal[J];
        ConfirmDrop=false;
    }
    if(Lan::In(Mouse,1310,572,500,44))
    {
        if(Mouse.X<1460)PageStart=FMath::Max(0,PageStart-6);
        if(Mouse.X>=1660&&PageStart+6<Personal.Num())PageStart+=6;
        ChosenJob=Personal[PageStart];ConfirmDrop=false;
    }
    if(ChosenJob>=0||!World.Contracts.Contains(ChosenJob))return true;
    if(Lan::In(Mouse,1310,914,310,68))
    {
        TrackPersonal(ChosenJob);Store(P);
    }
    else if(Lan::In(Mouse,1630,914,180,68))
    {
        if(!ConfirmDrop){ConfirmDrop=true;return true;}
        EndPersonal(ChosenJob);Store(P);Say(TEXT("已放弃任务"));
    }
    else ConfirmDrop=false;
    return true;
}
FVector2D FLanwan::Badge(int I)const
{
    const int Door=Lessons121::Cards[I].Door;
    const FVector2D Exact=Lan::Middle+(FVector2D(Doors[Door])-Center)*(Lan::MapHalfHeight/MapRadius);
    if(MapRadius<34000)return Exact;
    // Fan out close landmarks on the overview. Keep the original endpoint for routing.
    static const FVector2D Offset[]={{95,-65},{90,0},{20,-119},{-92,-36},{-80,72},{-165,-100},{167,16},{85,80},{-22,-64},{0,122}};
    return Exact+Offset[I];
}

FString FLanwan::Aftermath(int Key,bool Done)const
{
    struct FResult {const TCHAR *Turn,*End;};
    static const FResult Local[]={
        {TEXT("录音末尾有个孩子在数拍子。"),TEXT("是电台的孩子修好了报时钟。陈路决定教他们录音。")},
        {TEXT("摊主说画册是房东收来的。"),TEXT("孩子收到了旧街的画，寄回一幅新家的窗景。")},
        {TEXT("装车单上的车牌被改过。"),TEXT("查明是零件被调包，弟弟带着证据去见了伤者。")},
        {TEXT("刷票的人穿着车站旧制服。"),TEXT("母亲的同事找到了她的新地址。小艾帮忙送去了信。")},
        {TEXT("档案箱被拿去垫漏水的屋顶。"),TEXT("卡片找到了，父子约在市民大厦见面。")},
        {TEXT("标签背面写着苗圃的新编号。"),TEXT("信还在，树已在新街口抽芽。")},
        {TEXT("箱子随潮水进了旧船坞。"),TEXT("助听器修好了，女孩第一次听见船笛。")},
        {TEXT("票根上的名字是借来的。"),TEXT("救命的人收到了谢信，还把湿鞋要了回去。")},
        {TEXT("新通知背面盖着工棚的章。"),TEXT("夜班改去了新工地，热面包也按时到了。")},
        {TEXT("开锁人留下了换锁的收据。"),TEXT("常客赶在入夜前换了锁，第二天又坐到了窗边。")},
        {TEXT("后门旁有一道没上图纸的坡道。"),TEXT("坡道已标上疏散图，孩子给救他的人画了张卡。")},
        {TEXT("两人都在临时车站下了车。"),TEXT("两名乘客平安回家，站务员补上了漏记的站点。")},
        {TEXT("转运单背面记着两个人的血型。"),TEXT("腕带重新核对过，两家人都接到了亲人。")},
        {TEXT("求救纸条是送饭的人写的。"),TEXT("巡诊队沿纸条找到了三户断药的病人。")},
        {TEXT("旧章来自海边的临时诊所。"),TEXT("女孩自己走完了栈道，把第一枚贝壳送给了医生。")},
        {TEXT("有人在雨里听见救护车的声音。"),TEXT("护士只是换了班，今晚又坐上了老蓝的车。")},
        {TEXT("封条下压着两份相同的运单。"),TEXT("仓库退回了押金，秦师傅又能出车了。")},
        {TEXT("电话里传来同一班车的报站声。"),TEXT("巡警查清了假警报的来源，药房恢复值守。")},
        {TEXT("哨兵记得有人折回去找孩子。"),TEXT("那人跟第二队平安撤离，林卫终于签了字。")},
        {TEXT("地下通道里留着小车的轮印。"),TEXT("队员查清了另一条入口，没人被冤枉。")},
        {TEXT("刻章人把旧印藏在售票窗下。"),TEXT("假票账本已送交警局，阿凯也去做了笔录。")},
        {TEXT("发动机在成交前就已入库。"),TEXT("双方对清了日期，老李拿到了道歉信。")},
        {TEXT("汤摊的收据上记着那天的时间。"),TEXT("证人出面后，送汤的人被放了回来。")},
        {TEXT("口哨声来自修船的浮台。"),TEXT("兄弟俩在开船前见了面，这次谁也没走。")}
    };
    static const FResult Other[]={
        {TEXT("寄信的人记得那盏街灯。"),TEXT("妹妹回信了，家门口的灯又亮了。")},
        {TEXT("找到了缺失的登记页。"),TEXT("三家人的补助已经办好。")},
        {TEXT("运货车困在了积水里。"),TEXT("面粉运到了，夜班窗口重新开门。")},
        {TEXT("值班员认出了转院的笔迹。"),TEXT("病人已经收到药，家人赶到了病床前。")},
        {TEXT("巡逻记录里多出了一次临时调动。"),TEXT("信号已经查清，老巡警的名字回到了值班表。")},
        {TEXT("票号在另一本账上出现过。"),TEXT("账目已经核对，供货车又开到了店门口。")},
        {TEXT("换车司机记得老人下车的地方。"),TEXT("病历物归原主，老人终于能去复诊。")},
        {TEXT("回声里有旧车站的钟声。"),TEXT("失联的同伴听到了录音，主动打来电话。")},
        {TEXT("担保人认出了票上的暗记。"),TEXT("卖假票的人已经露面，证词送到了警局。")}
    };
    int Alt=Narrative(Key);
    if(Alt>=0)return Done?Lessons121::Accounts[Alt].End:Lessons121::Accounts[Alt].Evidence;
    const auto& A=Key>=0&&Key<24?Local[Key]:Other[Specialty(Key)];
    return Done?A.End:A.Turn;
}

FString FLanwan::Title121(int Key,int Story)const
{
    static const TCHAR* Named[]={TEXT("昨日的报时声"),TEXT("最后一页街景"),TEXT("错装的刹车片"),TEXT("失效的车票"),TEXT("纸箱里的亲人"),TEXT("树根下的信"),TEXT("潮水里的蓝箱"),TEXT("湿鞋的主人"),TEXT("夜班的面包篮"),TEXT("复制的裂纹"),TEXT("火场的出口"),TEXT("少了两名乘客"),TEXT("同姓的病人"),TEXT("药箱里的字条"),TEXT("看海的约定"),TEXT("雨夜停靠"),TEXT("两张装货单"),TEXT("调虎离山"),TEXT("让座的人"),TEXT("完好的封条"),TEXT("妹妹的假船票"),TEXT("消失的发动机"),TEXT("热汤的证词"),TEXT("浮台上的口哨")};
    if(Key>=0&&Key<24)return Named[Key];
    int Alt=Narrative(Key);
    if(Alt>=0)return Lessons121::Accounts[Alt].Title;
    static const TCHAR* Topic[]={TEXT("失散的妹妹"),TEXT("漏掉的三户"),TEXT("失联的货车"),TEXT("转院之夜"),TEXT("最后一班车"),TEXT("不翼而飞的账本"),TEXT("后座的病历"),TEXT("旧录音"),TEXT("假票")};
    static const TCHAR* Lead[]={TEXT("老人证词"),TEXT("报纸夹页"),TEXT("旧物线索"),TEXT("站务疑云"),TEXT("守夜口信"),TEXT("被改的记录"),TEXT("广播回声"),TEXT("磁带余音")};
    return FString(Topic[Specialty(Key)])+TEXT(" · ")+Lead[(Key*13+World.Seed)%8];
}
