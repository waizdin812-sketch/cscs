#include "Lanwan.h"
#include "RidgeActions.h"
#include "Animation/AnimSequence.h"
#include "Components/CapsuleComponent.h"
#include "Engine/SkeletalMesh.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Camera/CameraComponent.h"
#include "Sentry.h"
#include "Components/StaticMeshComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "ProceduralMeshComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/SpotLightComponent.h"
#include "RidgeDoor.h"
#include "Engine/GameInstance.h"
#include "Ridge.h"
#include "RidgeIsland.h"
#include "RidgeLobby.h"
#include "Engine/Canvas.h"
#include "Engine/Texture2D.h"
#include "ImageUtils.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Kismet/GameplayStatics.h"
#include "Serialization/MemoryReader.h"
#include "Serialization/MemoryWriter.h"
#include "Misc/Crc.h"

namespace Lan
{
    static FString File(int Index)
    {
        return FPaths::ProjectSavedDir()/TEXT("Lanwan")/FString::Printf(TEXT("World%d.sav"),Index);
    }
    static const int Targets[]={2,3,4,5,6,8,9,39,68,140};
    struct FProduct
    {
        const TCHAR* Name;
        int Width,Height,Grams,Price,Stack;
    };
    static const FProduct Catalog[]={
        {TEXT("面包袋"),2,1,850,0,1},{TEXT("热食"),1,1,350,12,1},
        {TEXT("急救箱"),1,1,650,45,1},{TEXT("旧渡票"),1,1,5,0,1},
        {TEXT("手枪"),2,1,920,80,1},{TEXT("绷带"),1,1,50,8,5},
        {TEXT("长枪"),4,1,3500,260,1},{TEXT("手枪弹"),1,1,150,15,5},
        {TEXT("长枪弹"),1,1,460,35,5},{TEXT("通信盔"),2,2,960,60,1},
        {TEXT("面罩盔"),2,2,2600,150,1},{TEXT("软背心"),2,2,1800,85,1},
        {TEXT("标准护甲"),2,3,4500,190,1},{TEXT("布料"),1,1,120,6,8},
        {TEXT("织带"),1,1,50,5,8},{TEXT("扣件"),1,1,30,4,8},
        {TEXT("现金券"),1,1,1,50,20},{TEXT("瓷器箱"),2,2,2800,75,1},
        {TEXT("小包"),1,1,200,5,1},{TEXT("挎包"),1,1,420,30,1},
        {TEXT("标准包"),1,2,650,65,1},{TEXT("旅行包"),2,2,1000,110,1},
        {TEXT("勤务包"),2,2,1230,135,1},{TEXT("远行包"),2,3,1650,180,1}
    };
    static const int Width[]={2,3,4,5,5,6},Height[]={2,3,5,6,6,6};
    static uint64 Mask(const FLanItem& I,int N)
    {
        if(I.Cell<0||N<0||N>=6||I.Kind<0||I.Kind>=24)return 0;
        auto& Product=Catalog[I.Kind];
        int W=I.Vertical?Product.Height:Product.Width,H=I.Vertical?Product.Width:Product.Height;
        int X=I.Cell%Width[N],Y=I.Cell/Width[N];
        if(X+W>Width[N]||Y+H>Height[N]||(N==4&&Y<3&&Y+H>3))return 0;
        uint64 Bits=0;
        for(int J=0;J<H;++J)Bits|=((1ULL<<W)-1)<<(I.Cell+J*Width[N]);
        return Bits;
    }
}
int FLanRunner::Mass() const
{
    int G=Lan::Catalog[18+Size].Grams;
    for(auto& I:Bag)G+=Lan::Catalog[I.Kind].Grams*I.Count;
    return G;
}
bool FLanRunner::SwapPack(int Index)
{
    if(!Bag.IsValidIndex(Index)||Bag[Index].Kind<18)return false;
    auto Copy=*this;
    auto New=Bag[Index];
    Copy.Bag.Reset();
    Copy.Size=New.Kind-18;
    Copy.PackId=New.Id;
    for(auto& Item:Bag)if(Item.Id!=New.Id&&!Copy.Put(Item))return false;
    if(!Copy.Put({PackId,18+Size}))return false;
    *this=MoveTemp(Copy);return true;
}
bool FLanRunner::Put(FLanItem Item)
{
    if(Mass()+Lan::Catalog[Item.Kind].Grams*Item.Count>32000)return false;
    for(auto& Old:Bag)if(Old.Kind==Item.Kind&&Old.Count+Item.Count<=Lan::Catalog[Item.Kind].Stack)
    {Old.Count+=Item.Count;return true;}
    uint64 Used=0;
    for(const auto& I:Bag)Used|=Lan::Mask(I,Size);
    for(int J=0;J<2;++J)
    {
        for(Item.Cell=0;Item.Cell<Lan::Width[Size]*Lan::Height[Size];++Item.Cell)
        {
            uint64 Bits=Lan::Mask(Item,Size);
            if(Bits && !(Bits&Used)){Bag.Add(Item);return true;}
        }
        Item.Vertical=!Item.Vertical;
    }
    return false;
}
void FLanWorld::Archive(FArchive& A)
{
    A<<Revision<<Serial<<Time<<Next<<Seed<<Orders<<Stock<<Weather<<Route<<Elapsed<<Wet<<Frost<<People<<Wild<<Peers<<Cases<<Reports<<CarPos<<Yaw<<Fuel<<Driver<<Closed<<Site<<SuspectHP<<Dispatch<<NextCrime<<Suspect;
}
bool FLanWorld::Save()
{
    FString Path=Lan::File((Revision+1)&1);
    IFileManager::Get().MakeDirectory(*FPaths::GetPath(Path),true);
    TArray<uint8> Data;
    FMemoryWriter A(Data);
    uint32 Version=0x4C570005;
    ++Revision; A<<Version;Archive(A);
    uint32 Sum=FCrc::MemCrc32(Data.GetData(),Data.Num());A<<Sum;
    if(!FFileHelper::SaveArrayToFile(Data,*(Path+TEXT(".new"))) ||
       !IFileManager::Get().Move(*Path,*(Path+TEXT(".new")),true))
    {--Revision;return false;}
    return true;
}
bool FLanWorld::Load()
{
    bool Exists=false;
    for(int J=0;J<2;++J)
    {
        FString Path=Lan::File(J);
        if(!FPaths::FileExists(Path))continue;
        Exists=true;
        TArray<uint8> Data;
        if(!FFileHelper::LoadFileToArray(Data,*Path)||Data.Num()<16)continue;
        uint32 Sum=0;
        FMemory::Memcpy(&Sum,Data.GetData()+Data.Num()-4,4);
        if(FCrc::MemCrc32(Data.GetData(),Data.Num()-4)!=Sum)continue;
        FMemoryReader A(Data);uint32 Version=0;A<<Version;
        if(Version!=0x4C570005)continue;
        FLanWorld W;W.Archive(A);
        if(!A.IsError() && A.Tell()==Data.Num()-4 && W.Revision>Revision)*this=MoveTemp(W);
    }
    return !Exists||Revision>0;
}
void FLanWorld::Advance(double Seconds)
{
    Time+=Seconds;
    while(Next<=Time)
    {
        int64 Minute=int64(Next/60);
        if(Site && Next>=Dispatch){Site=0;SuspectHP=0;++Closed;}
        if(Next>=NextCrime)
        {
            const FVector Locations[]={{232200,91400,840},{214988,80602,856},{187843,55244,2620}};
            int J=Cases%3;Site=J==0?1:J==1?68:39;
            Suspect=Locations[J];SuspectHP=100;
            ++Cases;Dispatch=Next+1800;NextCrime=Next+7200;
        }
        if(Minute%10==0)Orders=FMath::Min(8,Orders+4);
        if(Minute%60==0)Stock=FMath::Min(16,Stock+4);
        for(auto& Peer:Peers)
        {
            if(Peer.Arrive>Next)continue;
            if(Peer.To)
            {
                Peer.Cash+=120;++Peer.Jobs;Peer.From=Peer.To;Peer.To=0;
                Peer.Arrive=Next+600;
            }
            else if(Orders>0)
            {
                --Orders;
                Peer.To=Lan::Targets[(GetTypeHash(Peer.Id)+Peer.Jobs+Seed)%UE_ARRAY_COUNT(Lan::Targets)];
                if(Peer.To==Peer.From)Peer.To=1;
                Peer.Leave=Next;Peer.Arrive=Next+900+60*(GetTypeHash(Peer.Id)%25);
            }
        }
        Next+=60;
    }
    for(auto& Pair:People)
    {
        auto& R=Pair.Value;
        if(R.Due && R.Due<=Time)
        {
            R.Bag.RemoveAll([](const auto& Item){return Item.Kind==0;});
            R.Due=0;R.Destination=0;--R.Trust;
        }
        if(R.Down && R.Down<=Time)
        {
            R.Helmet=R.Armor=0;R.Size=0;R.PackId=0;R.Equipped=0;R.Return=R.Down+259200;R.Down=0;R.Remains=MoveTemp(R.Bag);
            R.Due=0;R.Destination=0;R.Cash=0;
        }
        if(R.Return && R.Return<=Time)
        {
            R.Remains.Reset();R.Return=0;R.Spawn=-1;
            R.Hp=100;R.Food=88;R.Rest=95;R.Cold=0;R.Energy=100;
        }
    }
}
void FLanwan::Open(ARidgePawn& P)
{
    Blocked=!World.Load();
    FString Root=FPaths::ProjectContentDir()/TEXT("RidgeData/Lanwan");
    FString Keys;
    TArray<uint8> Bytes;
    FFileHelper::LoadFileToString(Keys,*(Root/TEXT("Keys.txt")));
    for(int I=0;I<Keys.Len();++I)Font.Add(Keys[I],I);
    if(FFileHelper::LoadFileToArray(Bytes,*(Root/TEXT("Atlas.png"))))P.LanAtlas=FImageUtils::ImportBufferAsTexture2D(Bytes);
    TArray<FString> Lines;
    FFileHelper::LoadFileToStringArray(Lines,*(Root/TEXT("Doors.tsv")));
    Doors.Add(FVector::ZeroVector);Addresses.Add(TEXT("调度站"));
    for(auto& Row:Lines)
    {
        TArray<FString> C;Row.ParseIntoArray(C,TEXT("\t"),false);
        if(C.Num()!=5 || FCString::Atoi(*C[0])!=Doors.Num()){Blocked=true;break;}
        Addresses.Add(C[1]);Doors.Emplace(FCString::Atod(*C[2])*100,FCString::Atod(*C[3])*100,FCString::Atod(*C[4])*100);
    }
    if(!P.LanAtlas||Doors.Num()<141||Font.Num()<100)Blocked=true;
    if(!World.Revision)World.Seed=FMath::RandRange(1,1000000);
}
void FLanwan::Enter(ARidgePawn& P)
{
    Id=P.OperatorId;
    if(Blocked || Id.IsEmpty())return;
    Playing=true;
    TArray<FString> Rows;
    FFileHelper::LoadFileToStringArray(Rows,*(FPaths::ProjectContentDir()/TEXT("RidgeData/Lobby/Roster.tsv")));
    // A selected actor leaves the dispatch pool. Keep outstanding routes assigned.
    int Start=World.Seed%FMath::Max(1,Rows.Num());
    for(int I=0;I<Rows.Num();++I)
    {
        int Replace=World.Peers.IndexOfByPredicate([&](auto& V){return V.Id==Id;});
        if(World.Peers.Num()>=12 && Replace<0)break;
        FString Name,Rest;
        if(!Rows[(I+Start)%Rows.Num()].Split(TEXT("\t"),&Name,&Rest)||Name==Id||World.People.Contains(Name)||
           World.Peers.ContainsByPredicate([&](auto& V){return V.Id==Name;}))continue;
        if(Replace>=0){World.Peers[Replace].Id=Name;continue;}
        FLanPeer Peer;Peer.Id=Name;Peer.Arrive=World.Time+300+World.Peers.Num()*120;World.Peers.Add(Peer);
    }
    auto& R=World.People.FindOrAdd(Id);
    if(!R.PackId)R.PackId=++World.Serial;
    P.Gear=0;P.Health=R.Hp;
    for(int J=0;J<6;++J)P.Ammo[J]=P.Reserve[J]=0;
    P.Atmosphere.Front=World.Weather;P.Atmosphere.RouteIndex=World.Route;
    P.Atmosphere.Elapsed=World.Elapsed;P.Atmosphere.Wet=World.Wet;P.Atmosphere.Frost=World.Frost;
    P.ChangeMap(true);
    if(!P.Island.IsValid()){Blocked=true;return;}
    if(R.Spawn<0)
    {
        R.Spawn=90+FMath::RandRange(0,1);P.Island->Warp(R.Spawn);
        R.Position=P.GetActorLocation();
    }
    else
    {
        P.SetActorLocation(R.Position);P.GetController()->SetControlRotation(R.Face);
        P.Island->Stream(true);
    }
    if(!World.Revision)
    {
        FCollisionQueryParams Query(NAME_None,true,&P);
        auto FindParking=[&]()
        {
            for(int Y=0;Y<=30;Y+=2)for(int Side:{-1,1})for(int X:{2333,2327,2311,2305,2340})
            for(int Direction:{0,90,180,270})
            {
                FRotator Rot(0,Direction,0);
                FVector Start(X*100,91400+Y*Side*100,748),Prev,First;
                bool Valid=true;
                for(int J=0;J<=15;++J)
                {
                    FVector V=Start+Rot.Vector()*(100*J);
                    FHitResult H;
                    if(!P.GetWorld()->LineTraceSingleByChannel(H,V+FVector(0,0,120),V-FVector(0,0,350),ECC_Visibility,Query)
                       ||H.ImpactNormal.Z<.92){Valid=false;break;}
                    V=H.ImpactPoint+FVector(0,0,3);
                    if(!J)First=Prev=V;
                    FVector Lift(0,0,91);
                    if(FMath::Abs(Prev.Z-V.Z)>15||P.GetWorld()->SweepTestByChannel(Prev+Lift,V+Lift,Rot.Quaternion(),ECC_Pawn,FCollisionShape::MakeBox(FVector(240,110,70)),Query))
                    {Valid=false;break;}
                    Prev=V;
                }
                if(Valid && FVector::Dist2D(First,FVector(233300,91400,0))>450 && FVector::Dist2D(First,FVector(230700,91000,0))>450)
                {
                    World.CarPos=First;World.Yaw=Direction;
                    UE_LOG(LogTemp,Display,TEXT("LAN_PARK %s yaw=%d"),*First.ToString(),Direction);
                    return;
                }
            }
            UE_LOG(LogTemp,Warning,TEXT("LAN_PARK no clearance"));
        };
        FindParking();
    }
    InitWild(P);
    SyncGun(P);
    Say(TEXT("夜班调度   按 P 接单   M 查门牌"));
    Store(P);
}
bool FLanwan::Store(ARidgePawn& P)
{
    if(Blocked)return false;
    if(Playing)
    {
        auto& R=World.People.FindChecked(Id);
        if(!R.Return && !R.Down && P.GetActorLocation().Z>=-80)
        {
            R.Position=P.GetActorLocation();
            if(auto* C=P.GetController())R.Face=C->GetControlRotation();
        }
        SyncGun(P);R.Hp=P.Health;
        World.Weather=P.Atmosphere.Front;World.Route=P.Atmosphere.RouteIndex;
        World.Elapsed=P.Atmosphere.Elapsed;World.Wet=P.Atmosphere.Wet;World.Frost=P.Atmosphere.Frost;
    }
    Interval=0;
    if(!World.Save()){Blocked=true;return false;}
    return true;
}
void FLanwan::Hurt(ARidgePawn& P,int Damage)
{
    auto& R=World.People.FindChecked(Id);
    if(R.Down||R.Return||Blocked)return;
    if(Damage>=8)
    {
        for(auto& I:R.Bag)if(I.Id==R.Armor&&I.Durability>0)
        {
            I.Durability=FMath::Max(0,I.Durability-Damage);
            Damage=FMath::RoundToInt(Damage*(I.Kind==11?.77f:.56f));
        }
    }
    P.Health=FMath::Max(0,P.Health-Damage);
    if(!P.Health)
    {
        R.Position=P.GetActorLocation();if(World.Driver==Id)
        {
            World.Driver.Reset();P.Eye->SetRelativeLocation(FVector(0,0,73));
            P.GetCharacterMovement()->SetMovementMode(MOVE_Walking);
        }
        R.Down=World.Time+720;R.Equipped=0;SyncGun(P);Store(P);
    }
}
void FLanwan::Search()
{
    Results.Reset();Cursor=0;
    for(int J=1;J<Doors.Num();++J)
        if(Filter.IsEmpty()||FString::FromInt(J).StartsWith(Filter))Results.Add(J);
}
void FLanwan::Action(FLanRunner& R,int Key)
{
    auto Near=[&](int Stop){return FVector::Dist2D(R.Position,Doors[Stop])<1150 && FMath::Abs(R.Position.Z-Doors[Stop].Z)<360;};
    auto Add=[&](int Kind)
    {
        if(!R.Put({World.Serial+1,Kind})){Say(TEXT("背包空间不足"));return false;}
        ++World.Serial;return true;
    };
    // DISPATCH
    if(Key==7)
    {
        if(!World.Site){Say(TEXT("附近暂无警情"));return;}
        if(World.Dispatch>World.Time+480)
        {
            ++World.Reports;World.Dispatch=World.Time+480;
        }
        Say(TEXT("已通知巡逻队   请远离现场"));
    }
    if(Key==8)
    {
        if(R.Find(4)>=0){Say(TEXT("已持有手枪"));return;}
        if(!Near(39)&&!Near(1)){Say(TEXT("请前往医院或云顶大厦附近交易"));return;}
        if(R.Cash<80||!World.Stock){Say(TEXT("余额或库存不足"));return;}
        if(Add(4))
        {
            R.Cash-=80;--World.Stock;
            R.Bag.Last().Loaded=12;R.Bag.Last().Spare=24;
            Say(TEXT("手枪已入包   B 选择后按 E 装备"));
        }
    }
    if(Key==9)
    {
        int I=R.Find(3);
        if(I<0){Say(TEXT("没有旧渡票"));return;}
        for(auto& Peer:World.Peers)
        {
            if(Peer.Cash<30||Peer.To||!Near(Peer.From))continue;
            Peer.Cash-=30;++Peer.Trust;Peer.Collection.Add(R.Bag[I]);
            R.Bag.RemoveAt(I);R.Cash+=30;Say(Peer.Id+TEXT(" 收下旧渡票   +30"));return;
        }
        Say(TEXT("附近没有愿意收购的同行"));
    }
    if(Key==0)
    {
        if(R.Due){Mark=R.Destination;Say(TEXT("已标记交付地点"));return;}
        if(!World.Orders){Say(TEXT("同行已接单   等待下一批"));return;}
        if(!Near(1)&&!Near(2)&&!Near(3)&&!Near(39)&&!Near(68)&&!Near(140)&&
            FVector::Dist2D(R.Position,FVector(232000,91200,0))>2100)
        {Mark=1;Say(TEXT("前往黄莺大道取货"));return;}
        auto Copy=R;
        if(!Copy.Put({World.Serial+1,0})||!Copy.Put({World.Serial+2,0})){Say(TEXT("两份餐箱需要四格空间"));return;}
        R.Bag=MoveTemp(Copy.Bag);World.Serial+=2;
        --World.Orders;
        R.Destination=R.Done%3==0?39:R.Done%3==1?68:140;
        if(Near(R.Destination))R.Destination=1;
        R.Due=World.Time+14400;Mark=R.Destination;Say(TEXT("已取餐箱   四小时内送达"));
    }
    if(Key==1)
    {
        int I=R.Find(0);
        if(I<0||!R.Due||!Near(R.Destination)){Say(TEXT("需携带餐箱到指定门牌"));return;}
        R.Bag.RemoveAll([](const auto& Item){return Item.Kind==0;});R.Cash+=120;++R.Done;++R.Trust;
        R.Destination=0;R.Due=0;Mark=0;Say(TEXT("签收成功   工资 +120"));
    }
    if(Key==2||Key==3)
    {
        int Price=Key==2?12:45;
        if(!Near(39)&&!Near(68)&&!Near(1)&&!Near(140)){Say(TEXT("请到医院或商场等补给点"));return;}
        if(R.Cash<Price||!World.Stock){Say(TEXT("余额或库存不足"));return;}
        if(Add(Key-1)){--World.Stock;R.Cash-=Price;Say(TEXT("已放入背包"));}
    }
    if(Key==4||Key==5)
    {
        if(!Near(39)&&!Near(1)){Say(TEXT("银行终端在医院和云顶大厦"));return;}
        int& Source=Key==4?R.Cash:R.Bank;
        int& Dest=Key==4?R.Bank:R.Cash;
        if(Source>=50){Source-=50;Dest+=50;Say(TEXT("转账成功"));}
        else Say(TEXT("余额不足"));
    }
    if(Key==6 && R.Done && R.Trust>=1 && R.Find(3)<0)
    {
        if(R.Trust>=1 && Add(3)){--R.Trust;Say(TEXT("收到失主的旧渡票"));}
    }
}
void FLanwan::Update(ARidgePawn& P,APlayerController& PC,float Dt)
{
    auto Key=[&](FKey K){return PC.WasInputKeyJustPressed(K);};
    MessageTime-=Dt;
    if(!Playing)
    {
        if(Key(EKeys::F4)){Panel=Panel?0:4;Cursor=0;}
        if(!Panel||Blocked)return;
        Id=P.GetGameInstance()->GetSubsystem<URidgeLoadout>()->Id;
        if(Id.IsEmpty())return;
        auto& R=World.People.FindOrAdd(Id);
        if(R.Down||R.Return)return;
        if(Key(EKeys::Down))++Cursor;
        if(Key(EKeys::Up))--Cursor;
        int Count=R.Bag.Num()+R.Vault.Num();
        Cursor=FMath::Clamp(Cursor,0,FMath::Max(0,Count-1));
        if(Key(EKeys::E)&&Count)
        {
            if(Cursor<R.Bag.Num())
            {
                if(R.Bag[Cursor].Kind==0){Say(TEXT("委托货物不可存仓"));return;}
                if(R.Equipped==R.Bag[Cursor].Id)R.Equipped=0;
                if(R.Helmet==R.Bag[Cursor].Id)R.Helmet=0;
                if(R.Armor==R.Bag[Cursor].Id)R.Armor=0;
                R.Vault.Add(R.Bag[Cursor]);R.Bag.RemoveAt(Cursor);
            }
            else
            {
                int I=Cursor-R.Bag.Num();
                if(!R.Put(R.Vault[I])){Say(TEXT("背包空间不足"));return;}
                R.Vault.RemoveAt(I);
            }
            Cursor=0;Store(P);
        }
        return;
    }
    if(Blocked){if(Key(EKeys::F2))UGameplayStatics::OpenLevel(&P,TEXT("/Game/Ridge"));return;}
    auto& R=World.People.FindChecked(Id);
    bool WasDead=R.Return>0,WasDown=R.Down>0;
    World.Advance(Dt*24.);
    auto& Post=P.Eye->PostProcessSettings;
    float Arc=FMath::Sin((World.Time/43200.-.5)*PI);
    Post.bOverride_AutoExposureBias=true;
    Post.AutoExposureBias=-1.65f*(1.f-FMath::SmoothStep(-.1f,.27f,Arc));
    Interval+=Dt;
    if(WasDead&&!R.Return)
    {
        P.Health=100;R.Spawn=90;P.Island->Warp(90);Store(P);
    }
    if(WasDown&&R.Return)Store(P);
    if(Key(EKeys::F2))
    {
        if(Store(P)){Playing=false;UGameplayStatics::OpenLevel(&P,TEXT("/Game/Ridge"));}
        return;
    }
    if(R.Down||R.Return)
    {
        Panel=0;
        if(R.Down&&Key(EKeys::H)&&(R.Find(2)>=0||R.Bank>=50))
        {
            int I=R.Find(2);if(I>=0)R.Bag.RemoveAt(I);else R.Bank-=50;
            P.Health=40;R.Down=0;Store(P);
        }
        SyncGun(P);if(Interval>10)Store(P);
        return;
    }
    WildTick(P,Dt);
    Car(P,PC,Dt);
    R.Position=P.GetActorLocation();
    if(World.Driver==Id)
    {
        Panel=0;
        if(Interval>5)Store(P);
        return;
    }
    if(Key(EKeys::J)||Key(EKeys::B)||Key(EKeys::M)||Key(EKeys::P))
    {
        int Target=Key(EKeys::J)?5:Key(EKeys::B)?1:Key(EKeys::M)?2:3;
        Panel=Panel==Target?0:Target;Cursor=0;
        if(Panel==2){Filter.Reset();Search();}
    }
    bool Dirty=false;
    if(Panel==2)
    {
        if(Key(EKeys::MouseScrollUp))MapRadius=FMath::Max(10000.,MapRadius*.5);
        if(Key(EKeys::MouseScrollDown))MapRadius=FMath::Min(480000.,MapRadius*2);
        const FKey Digits[]={EKeys::Zero,EKeys::One,EKeys::Two,EKeys::Three,EKeys::Four,EKeys::Five,EKeys::Six,EKeys::Seven,EKeys::Eight,EKeys::Nine};
        for(int J=0;J<10;++J)if(Key(Digits[J])&&Filter.Len()<4){Filter+=FString::FromInt(J);Search();}
        if(Key(EKeys::BackSpace)&&Filter.Len()){Filter.LeftChopInline(1);Search();}
        if(Key(EKeys::Down))++Cursor;
        if(Key(EKeys::Up))--Cursor;
        Cursor=FMath::Clamp(Cursor,0,FMath::Max(0,Results.Num()-1));
        if(Key(EKeys::Enter)&&Results.IsValidIndex(Cursor)){Mark=Results[Cursor];Panel=0;}
    }
    else if(Panel==5)
    {
        if(Key(EKeys::Down))Cursor=(Cursor+1)%24;
        if(Key(EKeys::Up))Cursor=(Cursor+23)%24;
        if(Key(EKeys::E))
        {
            int Price=Lan::Catalog[Cursor].Price;
            bool Shop=false;
            for(int J:{1,39,68,140})Shop|=FVector::Dist(R.Position,Doors[J])<1150;
            FLanItem Item{World.Serial+1,Cursor};
            if(Cursor==4){Item.Loaded=12;Item.Spare=24;}
            if(Cursor==6){Item.Loaded=30;Item.Spare=30;}
            if(!Shop)Say(TEXT("到云顶大厦或医院等补给点购买"));
            else if(!Price)Say(TEXT("只可通过订单或关系获得"));
            else if(R.Cash<Price||!World.Stock)Say(TEXT("余额或库存不足"));
            else if(!R.Put(Item))Say(TEXT("空间不足或已达负重上限"));
            else{++World.Serial;--World.Stock;R.Cash-=Price;Dirty=true;Say(TEXT("已购入")); }
        }
    }
    else if(Panel==1)
    {
        if(Key(EKeys::Down))++Cursor;
        if(Key(EKeys::Up))--Cursor;
        Cursor=FMath::Clamp(Cursor,0,FMath::Max(0,R.Bag.Num()-1));
        if(R.Bag.IsValidIndex(Cursor))
        {
            int K=R.Bag[Cursor].Kind;
            if(Key(EKeys::E)&&K>=18)
            {
                Dirty=R.SwapPack(Cursor);
                Say(Dirty?TEXT("换包完成"):TEXT("无法放下全部物品和旧包"));
                Cursor=0;
            }
            else if(Key(EKeys::E)&&(K==5||K==7||K==8||K==16))
            {
                int Weapon=R.Find(K==7?4:6);
                if(K==7||K==8)
                {
                    if(Weapon<0){Say(TEXT("背包中无配套武器"));return;}
                    int N=K==7?12:30;
                    if(R.Bag[Weapon].Id==R.Equipped)P.Reserve[K==7?1:0]+=N;
                    R.Bag[Weapon].Spare+=N;
                }
                if(K==5)P.Health=FMath::Min(100,P.Health+15);
                if(K==16)R.Cash+=50;
                if(--R.Bag[Cursor].Count==0)R.Bag.RemoveAt(Cursor);
                Dirty=true;
            }
            else if(Key(EKeys::E)&&K>=9&&K<=12)
            {
                int64& Slot=K<11?R.Helmet:R.Armor;
                Slot=Slot==R.Bag[Cursor].Id?0:R.Bag[Cursor].Id;Dirty=true;
            }
            else if(Key(EKeys::E)&&(K==4||K==6)){R.Equipped=R.Equipped==R.Bag[Cursor].Id?0:R.Bag[Cursor].Id;Dirty=true;}
            else if(Key(EKeys::E)&&(K==1||K==2))
            {
                if(K==1)R.Food=FMath::Min(100.f,R.Food+42);
                else P.Health=FMath::Min(100,P.Health+45);
                R.Bag.RemoveAt(Cursor);Dirty=true;
            }
            else if(Key(EKeys::R)&&Lan::Catalog[K].Width!=Lan::Catalog[K].Height)
            {
                auto Copy=R;auto Item=Copy.Bag[Cursor];Copy.Bag.RemoveAt(Cursor);
                Item.Vertical=!Item.Vertical;
                if(Copy.Put(Item)&&Copy.Bag.Last().Vertical==Item.Vertical){R.Bag=MoveTemp(Copy.Bag);Dirty=true;}
            }
        }
    }
    else if(Panel==3)
    {
        const FKey Choices[]={EKeys::One,EKeys::Two,EKeys::Three,EKeys::Four,EKeys::Five,EKeys::Six,EKeys::Seven,EKeys::Eight,EKeys::Nine,EKeys::Zero};
        for(int J=0;J<10;++J)if(Key(Choices[J])){Action(R,J);Dirty=true;break;}
    }
    else
    {
        if(Key(EKeys::F))if(auto* Door=ARidgeDoor::Focus(&PC))Door->Toggle();
        if(Key(EKeys::E)){Action(R,R.Due?1:0);Dirty=true;}
        for(auto& Pair:World.People)
        {
            auto& Lost=Pair.Value;
            if(!Lost.Return||!Lost.Remains.Num()||FVector::Dist(R.Position,Lost.Position)>250)continue;
            Say(TEXT("G 搜取遗物"));
            if(Key(EKeys::G)&&R.Put(Lost.Remains.Last())){Lost.Remains.Pop();Dirty=true;}
            break;
        }
        if(Key(EKeys::H)&&R.Rest<90)
        {
            if(R.Cash>=10 && FVector::Dist2D(R.Position,Doors[1])<1150)
            {
                R.Cash-=10;World.Advance(7200);P.Atmosphere.Simulate(300,R.Position.Z*.01f,true);
                R.Rest=FMath::Min(100.f,R.Rest+35);R.Food=FMath::Max(0.f,R.Food-8);Dirty=true;
            }
            else Say(TEXT("到云顶大厦休息   费用 10"));
        }
        P.AddMovementInput(P.GetActorForwardVector(),int(PC.IsInputKeyDown(EKeys::W))-int(PC.IsInputKeyDown(EKeys::S)));
        P.AddMovementInput(P.GetActorRightVector(),int(PC.IsInputKeyDown(EKeys::D))-int(PC.IsInputKeyDown(EKeys::A)));
    }
    bool Sprint=!Panel&&PC.IsInputKeyDown(EKeys::LeftShift)&&R.Energy>2&&P.GetVelocity().Size2D()>50;
    R.Energy=FMath::Clamp(R.Energy+Dt*(Sprint?-7.f:3.f),0.f,100.f);
    R.Food=FMath::Max(0.f,R.Food-Dt*(Sprint?.077f:.032f));
    R.Rest=FMath::Max(0.f,R.Rest-Dt*.027f);
    R.Cold=FMath::Clamp(R.Cold+Dt*(P.Atmosphere.Temperature<6&&!P.Atmosphere.Covered?.12f+P.Atmosphere.Precip*.2f:-.3f),0.f,100.f);
    P.GetCharacterMovement()->MaxWalkSpeed=(Sprint?645:445)-R.Mass()*.005f-(R.Rest<15?100:0);
    if((R.Food<=0||R.Cold>=95) && (RestTime+=Dt)>=5){RestTime=0;Hurt(P,4);}
    SyncGun(P);
    Encounter(P);
    if(Dirty||Interval>=10)Store(P);
}
void FLanwan::Paint(ARidgePawn& P,UCanvas* C)
{
    float S=FMath::Min(C->SizeX/1920.f,C->SizeY/1080.f);
    FLinearColor Ink(.007,.017,.034,.93),Gold(1,.64,.19),Mint(.32,1,.81),White(.91,.95,1);
    auto Box=[&](int X,int Y,int W,int H,FLinearColor Col)
    {C->K2_DrawTexture(nullptr,FVector2D(X,Y)*S,FVector2D(W,H)*S,{0,0},{1,1},Col);};
    auto Txt=[&](FString Str,int X,int Y,int H,FLinearColor Col)
    {
        for(auto Ch:Str)
        {
            auto* G=Font.Find(Ch);
            if(G && Ch!=32)C->K2_DrawTexture(P.LanAtlas,FVector2D(X,Y)*S,FVector2D(H,H)*S,
                FVector2D(*G%48,*G/48)/48.,FVector2D(1,1)/48.,Col);
            X+=Ch<128?H*3/5:H;
        }
    };
    if(!Playing&&!Panel&&!Blocked)
    {
        Box(622,965,648,74,Ink);Txt(TEXT("F4  个人仓库     F5  澜湾生存"),655,984,32,Mint);return;
    }
    if(Blocked){Box(410,430,1100,120,Ink);Txt(TEXT("读写失败   已停止生存操作   请检查存档和素材"),452,470,32,Gold);return;}
    auto* Person=World.People.Find(Id);if(!Person)return;
    auto& R=*Person;
    auto Date=FDateTime(2035,1,1)+FTimespan::FromSeconds(World.Time);
    FString Time=Date.ToString(TEXT("%Y-%m-%d   %H:%M"));
    if(Playing)
    {
        Box(32,30,450,217,Ink);Txt(TEXT("澜湾   ")+Time,52,48,24,Mint);
        Txt(FString::Printf(TEXT("生命 %d   体力 %.0f   饱食 %.0f"),P.Health,R.Energy,R.Food),52,95,23,White);
        Txt(FString::Printf(TEXT("精神 %.0f   寒冷 %.0f   %.1f C"),R.Rest,R.Cold,P.Atmosphere.Temperature),52,135,23,White);
        Txt(FString::Printf(TEXT("现金 %d    存款 %d"),R.Cash,R.Bank),52,185,26,Gold);
        Box(32,974,802,72,Ink);Txt(TEXT("P 电话  B 背包  M 门牌  E 取送  J 商店  F2 大厅"),54,994,26,White);
        int D=Mark?Mark:R.Destination;
        if(!D)D=1;
        FVector Delta=Doors[D]-P.GetActorLocation();
        Box(32,262,562,119,Ink);Txt(Addresses[D],52,276,23,Gold);
        float Angle=FRotator::NormalizeAxis(Delta.Rotation().Yaw-P.GetControlRotation().Yaw);
        Txt(FString::Printf(TEXT("%.0f m   %s %.0f   高差 %.1f m"),Delta.Size2D()/100,Angle>0?TEXT("右转"):TEXT("左转"),FMath::Abs(Angle),Delta.Z/100),52,326,22,White);
        if(World.Driver==Id)
            Txt(FString::Printf(TEXT("%.0f km/h   油量 %.1f   空格刹车   V 下车"),FMath::Abs(CarSpeed)*.036,World.Fuel),618,861,28,Mint);
        else if(FVector::Dist(P.GetActorLocation(),World.CarPos)<440)
            Txt(TEXT("V 租车   20"),755,858,32,Gold);
        if(World.Site)Txt(TEXT("持械警情   ")+Addresses[World.Site],55,450,23,Gold);
        // Plot public entrances only. People and concealed loot never enter this layer.
        const bool Expanded=Panel==2;
        const int CX=Expanded?298:147,CY=Expanded?637:613,Radius=Expanded?242:111;
        const int Focus=Expanded&&Results.IsValidIndex(Cursor)?Results[Cursor]:D;
        const double Scale=Radius/(Expanded?MapRadius:11000.);
        const FVector Center=P.GetActorLocation();
        Box(CX-Radius-3,CY-Radius-3,Radius*2+6,Radius*2+6,Ink);
        for(int J=-3;J<=3;++J)
        {
            int A=Radius*J/4;
            Box(CX+A,CY-Radius,1,Radius*2,FLinearColor(.065,.105,.13));
            Box(CX-Radius,CY+A,Radius*2,1,FLinearColor(.065,.105,.13));
        }
        for(int J=1;J<Doors.Num();++J)
        {
            FVector V=(Doors[J]-Center)*Scale;
            if(FMath::Abs(V.X)>Radius-3||FMath::Abs(V.Y)>Radius-3)continue;
            Box(CX+int(V.X)-1,CY+int(V.Y)-1,3,3,FLinearColor(.28,.44,.51));
        }
        FVector Park=(World.CarPos-Center)*Scale;
        if(FMath::Abs(Park.X)<Radius&&FMath::Abs(Park.Y)<Radius)
            Box(CX+int(Park.X)-5,CY+int(Park.Y)-4,11,8,FLinearColor(.25,.59,1));
        FVector Offset=(Doors[Focus]-Center)*Scale;
        Offset*=FMath::Min(1.,(Radius-8)/FMath::Max(1.,FMath::Max(FMath::Abs(Offset.X),FMath::Abs(Offset.Y))));
        FVector Heading=Center+P.GetControlRotation().Vector();
        FVector F=(Heading-Center).GetSafeNormal2D();
        C->K2_DrawLine(FVector2D(CX,CY)*S,FVector2D(CX+F.X*19,CY+F.Y*19)*S,3*S,Mint);
        Box(CX-4,CY-4,8,8,Mint);
        Box(CX+int(Offset.X)-4,CY+int(Offset.Y)-4,9,9,Gold);
        if(Expanded)Txt(FString::Printf(TEXT("半径 %d m   滚轮缩放"),int(MapRadius/100)),64,904,23,White);
        if(Armed){Txt(FString::Printf(TEXT("%s   %d  /  %d"),P.Slot?TEXT("USP"):TEXT("M4"),P.Ammo[P.Slot],P.Reserve[P.Slot]),1540,982,32,White);Box(955,539,11,2,White);Box(960,534,2,11,White);}
        if(R.Due)Txt(FString::Printf(TEXT("餐箱剩余 %d 分钟"),int((R.Due-World.Time)/60)),55,395,26,Gold);
        if(R.Down||R.Return)
        {
            Box(377,448,1150,146,Ink);
            Txt(R.Down?TEXT("倒地   H 使用急救包或支付存款 50 求助"):TEXT("已死亡   可在大厅更换角色   世界继续计时"),415,468,34,Gold);
            Txt(FString::Printf(TEXT("剩余 %.1f 岛内分钟"),((R.Down?R.Down:R.Return)-World.Time)/60),415,530,26,White);return;
        }
    }
    if(Panel)
    {
        Box(604,108,1110,796,Ink);Box(604,108,7,796,Mint);
        if(Panel==2)
        {
            Txt(TEXT("澜湾导航    输入楼号    ")+Filter,660,147,34,Mint);
            Txt(TEXT("上下选择    退格删除    回车标记    M 关闭"),660,213,24,White);
            for(int J=Cursor/10*10;J<Results.Num()&&J<Cursor/10*10+10;++J)
            {
                int I=Results[J];Txt(FString::Printf(TEXT("LW%04d   %s   %.0f m"),I,*Addresses[I],FVector::Dist2D(R.Position,Doors[I])/100),660,287+J%10*55,25,J==Cursor?Gold:White);
            }
        }
        else if(Panel==5)
        {
            Txt(TEXT("补给站   上下选择   E 购买   J 关闭"),660,145,31,Mint);
            for(int I=Cursor/10*10;I<24&&I<Cursor/10*10+10;++I)
            {
                auto& Goods=Lan::Catalog[I];
                Txt(FString::Printf(TEXT("%s    %d x %d    %d g    价格 %d"),Goods.Name,Goods.Width,Goods.Height,Goods.Grams,Goods.Price),660,242+I%10*55,25,I==Cursor?Gold:White);
            }
        }
        else if(Panel==3)
        {
            Txt(TEXT("岛上来信    城区调度"),660,150,36,Mint);
            Txt(FString::Printf(TEXT("可接 %d    同行 %d    信誉 %d    库存 %d"),World.Orders,World.Peers.Num(),R.Trust,World.Stock),660,214,26,White);
            Txt(R.Due?TEXT("送至   ")+Addresses[R.Destination]:TEXT("首单   黄莺大道取餐箱送医院   工资 120"),660,289,28,Gold);
            Txt(TEXT("1  取货或恢复导航      2  签收交付"),660,377,28,White);
            Txt(TEXT("3  面包 12             4  急救包 45"),660,450,28,White);
            Txt(TEXT("5  存入 50             6  取出 50"),660,523,28,White);
            Txt(TEXT("7  信誉换票            8  报警"),660,596,28,White);
            Txt(TEXT("9  手枪 80             0  与同行卖票"),660,653,28,White);
            Txt(TEXT("云顶大厦 LW0001   医院 LW0039   面包店 LW0068"),660,720,24,Mint);
            Txt(TEXT("H  云顶休息两小时 10     P  挂断"),660,801,24,White);
        }
        else
        {
            Txt((Playing?TEXT("随身背包   "):TEXT("个人仓库   "))+Id,660,150,34,Mint);
            Txt(Playing?TEXT("上下选择   E 使用   R 旋转   B 关闭"):TEXT("上下选择   E 存取   F4 返回大厅"),660,221,24,White);
            int Count=R.Bag.Num()+(Playing?0:R.Vault.Num());
            if(!Count)Txt(TEXT("暂无物品"),660,300,28,White);
            for(int I=Cursor/9*9;I<Count&&I<Cursor/9*9+9;++I)
            {
                bool Bag=I<R.Bag.Num();auto& It=Bag?R.Bag[I]:R.Vault[I-R.Bag.Num()];
                Txt(FString::Printf(TEXT("%s  %s x%d  #%lld %s"),Bag?TEXT("背包"):TEXT("仓库"),Lan::Catalog[It.Kind].Name,It.Count,(long long)It.Id,(It.Id==R.Equipped||It.Id==R.Armor||It.Id==R.Helmet)?TEXT("已装备"):TEXT("")),660,300+I%9*55,27,I==Cursor?Gold:White);
            }
            int Width=Lan::Width[R.Size],Height=Lan::Height[R.Size];
            Txt(FString::Printf(TEXT("%s    %.1f kg"),Lan::Catalog[18+R.Size].Name,R.Mass()*.001),1300,225,23,White);
            for(int I=0;I<Width*Height;++I)
            {
                FLinearColor Col(.09,.14,.21);
                for(int J=0;J<R.Bag.Num();++J)if(Lan::Mask(R.Bag[J],R.Size)&(1ULL<<I))Col=J==Cursor?Gold:Mint;
                Box(1300+I%Width*62,298+I/Width*62+(R.Size==4&&I>=15?16:0),58,58,Col);
            }
            if(R.Return||R.Down)Txt(TEXT("暂时无法存取"),660,821,25,Gold);
        }
    }
    if(MessageTime>0){Box(612,913,840,54,Ink);Txt(Notice,632,922,26,Gold);}
}

void FLanwan::SyncGun(ARidgePawn& P)
{
    auto& R=World.People.FindChecked(Id);
    FLanItem* Item=nullptr;
    for(auto& It:R.Bag)
    {
        if(It.Id==ActiveGun){It.Loaded=P.Ammo[P.Slot];It.Spare=P.Reserve[P.Slot];}
        if(It.Id==R.Equipped&&(It.Kind==4||It.Kind==6)&&P.Health>0)Item=&It;
    }
    if(!Item||Panel){P.Firing=false;P.Zoom=false;}
    if(ActiveGun==(Item?Item->Id:0))return;
    P.Reload=0;P.Firing=false;P.Zoom=false;P.Action=0;
    Armed=Item!=nullptr;ActiveGun=Item?Item->Id:0;
    if(Item)
    {
        int Slot=Item->Kind==4?1:0;
        P.Pending=Slot;P.Names[Slot]=Slot?TEXT("usp"):TEXT("m4a1");P.Interval[Slot]=Slot?.22f:.098f;
        P.Capacity[Slot]=Slot?12:30;P.Ammo[Slot]=Item->Loaded;P.Reserve[Slot]=Item->Spare;
        P.Equip();
    }
    else
    {
        P.Gun->SetVisibility(false,true);P.ViewArms->SetVisibility(false,true);P.UniMesh->SetVisibility(false,true);
        P.Flash->SetIntensity(0);P.Eye->SetFieldOfView(87);P.Aim=0;
    }
}

void FLanwan::Encounter(ARidgePawn& P)
{
    auto& W=World;
    if(P.Sentry.IsValid())
    {
        auto* A=P.Sentry.Get();
        if(W.Site && A->Health>0 && FVector::Dist2D(A->GetActorLocation(),P.GetActorLocation())<10000)
        {
            W.Suspect=A->GetActorLocation();W.SuspectHP=A->Health;
            return;
        }
        if(A->Health<=0&&W.Site)
        {
            W.Site=0;W.SuspectHP=0;++W.Closed;Say(TEXT("已制止持械攻击   正当防卫"));
            A->SetLifeSpan(45);
        }
        else A->Destroy();
        P.Sentry.Reset();
        return;
    }
    if(!W.Site||W.SuspectHP<=0)return;
    FVector Pos=W.Suspect;
    double Distance=FVector::Dist2D(P.GetActorLocation(),Pos);
    if(Distance>7200||Distance<1200)return;
    FHitResult Floor;
    if(!P.GetWorld()->LineTraceSingleByChannel(Floor,Pos+FVector(0,0,160),Pos-FVector(0,0,280),ECC_Visibility,FCollisionQueryParams(NAME_None,true,&P)))return;
    Pos.Z=Floor.ImpactPoint.Z+92;
    if(P.GetWorld()->OverlapBlockingTestByChannel(Pos,FQuat::Identity,ECC_Pawn,FCollisionShape::MakeCapsule(31,87)))return;
    P.Sentry=P.GetWorld()->SpawnActor<ARidgeSentry>(Pos,FRotator(0,180,0));
    if(P.Sentry.IsValid())P.Sentry->Health=W.SuspectHP;
}

void FLanwan::Car(ARidgePawn& P,APlayerController& PC,float Dt)
{
    auto& W=World;
    auto& R=W.People.FindChecked(Id);
    if(!CarModel.IsValid())
    {
        if(CarTried)return;
        CarTried=true;
        TArray<uint8> Bytes;
        if(!FFileHelper::LoadFileToArray(Bytes,*(FPaths::ProjectContentDir()/TEXT("RidgeData/Lanwan/Car.bin"))))return;
        auto* Mesh=NewObject<UProceduralMeshComponent>(P.Island.Get());
        Mesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Mesh->RegisterComponent();
        CarModel=Mesh;
        FMemoryReader A(Bytes);
        while(!A.AtEnd()&&!A.IsError())
        {
            int M,N,K;A<<M<<N<<K;
            if(!P.Island->Surfaces.IsValidIndex(M)||N<=0||K<=0||K%3||N>500000||K>2000000)return;
            TArray<FVector> V,Normals;TArray<FColor> Colors;TArray<FVector2D> UV;TArray<int> Tri;
            for(int I=0;I<N;++I)
            {
                float B[11]={};A.Serialize(B,sizeof(B));
                V.Emplace(B[0]*100,B[1]*100,B[2]*100);Normals.Emplace(B[3],B[4],B[5]);
                Colors.Add(FLinearColor(B[6],B[7],B[8]).ToFColor(false));UV.Emplace(B[9],B[10]);
            }
            Tri.SetNumZeroed(K);A.Serialize(Tri.GetData(),4*K);
            if(A.IsError())return;
            for(int I=0;I<K;I+=3)Swap(Tri[I+1],Tri[I+2]);
            Mesh->CreateMeshSection(M,V,Tri,Normals,UV,Colors,{},false);
            Mesh->SetMaterial(M,P.Island->Surfaces[M]);
        }
        Mesh->SetWorldLocationAndRotation(W.CarPos,FRotator(0,W.Yaw,0));
        for(int Side:{-1,1})
        {
            auto* Beam=NewObject<USpotLightComponent>(P.Island.Get());
            Beam->SetupAttachment(Mesh);
            Beam->SetRelativeLocationAndRotation(FVector(234,61*Side,78),FRotator(-8,6*Side,0));
            Beam->SetInnerConeAngle(18);Beam->SetOuterConeAngle(35);
            Beam->SetCastShadows(false);Beam->SetAttenuationRadius(2850);
            Beam->SetLightColor(FLinearColor(1,.91,.74));
            Beam->SetIntensity(0);Beam->RegisterComponent();Lamps.Add(Beam);
            auto* Tail=NewObject<UPointLightComponent>(P.Island.Get());
            Tail->SetupAttachment(Mesh);Tail->SetRelativeLocation(FVector(-243,58*Side,77));
            Tail->SetLightColor(FLinearColor(1,.035,.012));Tail->SetCastShadows(false);
            Tail->SetAttenuationRadius(175);Tail->SetIntensity(0);Tail->RegisterComponent();Lamps.Add(Tail);
        }
    }
    auto* Mesh=CarModel.Get();
    bool Driver=W.Driver==Id;
    for(int L=0;L<Lamps.Num();++L)
    {
        if(!Lamps[L].IsValid())continue;
        float Power=L%2?(PC.IsInputKeyDown(EKeys::SpaceBar)?950.f:210.f):56000.f;
        Lamps[L]->SetIntensity(Driver?Power:0.f);
    }
    bool Use=PC.WasInputKeyJustPressed(EKeys::V)&&!Panel;
    auto* Scene=P.GetWorld();
    FCollisionQueryParams Q(NAME_None,true,&P);
    auto FloorAt=[&](FVector X,FVector& Out)
    {
        FHitResult H;
        if(!Scene->LineTraceSingleByChannel(H,X+FVector(0,0,48),X-FVector(0,0,80),ECC_Visibility,Q)||H.ImpactNormal.Z<.84)return false;
        Out=H.ImpactPoint+FVector(0,0,3);return true;
    };
    if(!Driver && Use && FVector::Dist(P.GetActorLocation(),W.CarPos)<440)
    {
        if(!W.Driver.IsEmpty()){Say(TEXT("座位已被占用"));return;}
        if(R.Cash<20||W.Fuel<=0){Say(TEXT("租车需 20 岛元并有余油"));return;}
        R.Cash-=20;W.Driver=Id;Driver=true;R.Equipped=0;SyncGun(P);Use=false;
        Store(P);
    }
    if(!Driver)return;
    if(Use && FMath::Abs(CarSpeed)<55)
    {
        for(int Side:{-1,1})
        {
            FVector Exit;
            if(!FloorAt(W.CarPos+FRotator(0,W.Yaw,0).RotateVector(FVector(0,Side*188,0)),Exit))continue;
            Exit.Z+=90;
            if(Scene->OverlapBlockingTestByChannel(Exit,FQuat::Identity,ECC_Pawn,FCollisionShape::MakeCapsule(34,88),Q))continue;
            W.Driver.Reset();CarSpeed=0;
            P.SetActorLocation(Exit);P.GetCharacterMovement()->SetMovementMode(MOVE_Walking);
            P.Eye->SetRelativeLocation(FVector(0,0,73));PC.SetControlRotation(FRotator(0,W.Yaw,0));Store(P);return;
        }
        Say(TEXT("两侧无法下车"));return;
    }
    P.GetCharacterMovement()->DisableMovement();
    P.Eye->PostProcessSettings.AutoExposureBias=-.4f;
    float Gas=Panel||W.Fuel<=0?0:int(PC.IsInputKeyDown(EKeys::W))-int(PC.IsInputKeyDown(EKeys::S));
    float Turn=Panel?0:int(PC.IsInputKeyDown(EKeys::D))-int(PC.IsInputKeyDown(EKeys::A));
    bool Brake=PC.IsInputKeyDown(EKeys::SpaceBar)||Panel;
    CarSpeed=FMath::FInterpConstantTo(CarSpeed,Brake?0:Gas>0?1300:Gas<0?-450:0,Dt,Brake?950:Gas?365:220);
    double Yaw=W.Yaw+Turn*Dt*FMath::Clamp(CarSpeed*.13f,-65.f,65.f);
    FRotator Rot(0,Yaw,0);
    FVector Target;
    double Travel=CarSpeed*FMath::Min(.07f,Dt);
    FHitResult Obstacle;
    FVector Half(230,98,67),Lift(0,0,91);
    if(FloorAt(W.CarPos+Rot.Vector()*Travel,Target) && FMath::Abs(Target.Z-W.CarPos.Z)<32 &&
       !Scene->SweepSingleByChannel(Obstacle,W.CarPos+Lift,Target+Lift,Rot.Quaternion(),ECC_Pawn,FCollisionShape::MakeBox(Half),Q))
    {
        W.Fuel=FMath::Max(0.f,W.Fuel-float(FMath::Abs(Travel)*.00014));
        W.CarPos=Target;W.Yaw=Yaw;
    }
    else CarSpeed=0;
    Mesh->SetWorldLocationAndRotation(W.CarPos,FRotator(0,W.Yaw,0));
    FVector Seat=W.CarPos+FVector(0,0,91);
    PC.SetControlRotation(FRotator(-14,W.Yaw,0));
    P.SetActorLocationAndRotation(Seat,FRotator(0,W.Yaw,0));
    FVector Offset=FRotator(0,W.Yaw,0).RotateVector(FVector(-745,0,282));
    FHitResult Block;
    FVector Pivot=Seat+FVector(0,0,108);
    FVector Camera=Seat+Offset;
    if(Scene->SweepSingleByChannel(Block,Pivot,Camera,FQuat::Identity,ECC_Visibility,FCollisionShape::MakeSphere(15),Q))Camera=Block.Location;
    P.Eye->SetWorldLocation(Camera);
}

void FLanwan::InitWild(ARidgePawn& P)
{
    auto* Map=P.Island.Get();
    if(!World.Wild.Num())
    {
        // The initial world is populated before the first view. No runtime respawns.
        FRandomStream Random(World.Seed);
        const FVector2D Groves[]={{570,1600},{640,1534},{436,998},{512,1338}};
        for(auto G:Groves)
        {
            for(int Try=0;Try<40;++Try)
            {
                float X=G.X+Random.FRandRange(-31,31),Y=G.Y+Random.FRandRange(-31,31);
                float Z=Map->Elevation(X,Y);
                if(Z<3||FMath::Abs(Map->Elevation(X+2,Y)-Z)>1.1||FMath::Abs(Map->Elevation(X,Y+2)-Z)>1.1)continue;
                FVector Spot(X*100,Y*100,Z*100+3);
                if(FVector::Dist2D(Spot,P.GetActorLocation())<18000)continue;
                bool Clear=true;
                for(int J=1;J<Doors.Num();++J)if(FVector::Dist2D(Spot,Doors[J])<18500){Clear=false;break;}
                if(!Clear)continue;
                FLanInfected Zed;Zed.Position=Spot;Zed.Goal=FVector(61500,157200,0);Zed.Heading=Random.FRandRange(0,360);
                World.Wild.Add(Zed);break;
            }
        }
    }
    Bodies.SetNum(World.Wild.Num());
    auto* Skin=LoadObject<USkeletalMesh>(nullptr,TEXT("/Game/CAST/AnRen/SK_AnRen.SK_AnRen"));
    if(!Skin)return;
    for(int I=0;I<Bodies.Num();++I)
    {
        auto& Z=World.Wild[I];if(!Z.HP)continue;
        auto* M=NewObject<USkeletalMeshComponent>(Map);
        M->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        M->SetSkeletalMesh(Skin);M->RegisterComponent();M->SetAnimationMode(EAnimationMode::AnimationSingleNode);
        M->SetWorldLocation(Z.Position);M->SetWorldScale3D(FVector(1,1,.96+.025*I));
        M->VisibilityBasedAnimTickOption=EVisibilityBasedAnimTickOption::OnlyTickPoseWhenRendered;
        auto* H=NewObject<UCapsuleComponent>(Map);H->InitCapsuleSize(31,85);
        H->SetCollisionEnabled(ECollisionEnabled::QueryOnly);H->SetCollisionResponseToAllChannels(ECR_Ignore);
        H->SetCollisionResponseToChannel(ECC_Visibility,ECR_Block);H->RegisterComponent();
        H->SetWorldLocation(Z.Position+FVector(0,0,86));Bodies[I].Mesh=M;Bodies[I].Hit=H;
        UE_LOG(LogTemp,Display,TEXT("LAN_WILD %d %s"),I,*Z.Position.ToString());
    }
}
void FLanwan::Shot(ARidgePawn& P,const FHitResult& Hit)
{
    bool Changed=false;
    for(int I=0;I<Bodies.Num();++I)
    {
        auto& Z=World.Wild[I];
        if(!Z.HP)continue;
        if(FVector::Dist2D(Z.Position,P.GetActorLocation())<11500)
        {Z.Alert=World.Time+960;Z.Goal=P.GetActorLocation();}
        if(Bodies[I].Hit.IsValid()&&Hit.GetComponent()==Bodies[I].Hit.Get())
        {
            Z.HP=FMath::Max(0,Z.HP-(Hit.ImpactPoint.Z-Z.Position.Z>142?95:32));Changed=true;
            if(!Z.HP)Bodies[I].Hit->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        }
    }
    if(Changed)Store(P);
}
void FLanwan::WildTick(ARidgePawn& P,float Dt)
{
    WildClock+=Dt;
    if(WildClock<.05f)return;
    float Step=FMath::Min(.2f,WildClock);WildClock=0;
    for(int I=0;I<Bodies.Num();++I)
    {
        auto& Z=World.Wild[I];auto& B=Bodies[I];
        if(!B.Mesh.IsValid()||!B.Hit.IsValid())continue;
        auto* Mesh=B.Mesh.Get();
        auto Pose=[&](int Index,FName Name)
        {
            if(B.Pose==Index)return;
            B.Pose=Index;
            if(auto* Clip=URidgeActions::BodyAction(Mesh->GetSkeletalMeshAsset(),Name,Index==3?FName(TEXT("cast")):NAME_None))
                Mesh->PlayAnimation(Clip,Index!=3);
        };
        if(!Z.HP){Pose(3,TEXT("Death.Forward"));continue;}
        FVector Here=P.GetActorLocation(),Eye=Z.Position+FVector(0,0,145);
        double Distance=FVector::Dist(Here,Eye);
        FCollisionQueryParams Q(NAME_None,true,&P);Q.AddIgnoredComponent(B.Hit.Get());
        bool See=Distance<3100&&!P.GetWorld()->LineTraceTestByChannel(Eye,Here,ECC_Visibility,Q);
        if(See){Z.Goal=Here;Z.Alert=World.Time+360;}
        bool Alert=World.Time<Z.Alert;
        if(See&&Distance<155)
        {
            Pose(2,TEXT("Unarmed.Interact"));
            if(World.Time>Z.NextHit&&World.Driver!=Id){Z.NextHit=World.Time+39;Hurt(P,13);}
            continue;
        }
        Pose(Alert?1:0,Alert?TEXT("Unarmed.Run"):TEXT("Unarmed.Walk"));
        if(Alert)Z.Heading=(Z.Goal-Z.Position).Rotation().Yaw;
        else Z.Heading+=Step*19*FMath::Sin(World.Time*.012+I);
        FRotator Facing(0,Z.Heading,0);
        FVector Target=Z.Position+Facing.Vector()*Step*(Alert?310:105);
        Target.Z=P.Island->Elevation(Target.X*.01,Target.Y*.01)*100+3;
        if(Distance<9500)
        {
            FHitResult H;
            if(!P.GetWorld()->LineTraceSingleByChannel(H,Target+FVector(0,0,80),Target-FVector(0,0,120),ECC_Visibility,Q)
               ||H.ImpactNormal.Z<.7){Z.Heading+=112;continue;}
            Target.Z=H.ImpactPoint.Z+3;
            FVector Lift(0,0,94);
            if(P.GetWorld()->SweepTestByChannel(Z.Position+Lift,Target+Lift,FQuat::Identity,ECC_Pawn,FCollisionShape::MakeCapsule(29,76),Q))
            {Z.Heading+=90;continue;}
        }
        if(Target.Z<95||FMath::Abs(Target.Z-Z.Position.Z)>32){Z.Heading+=120;continue;}
        Z.Position=Target;Mesh->SetWorldLocationAndRotation(Target,Facing+FRotator(0,-90,0));
        B.Hit->SetWorldLocation(Z.Position+FVector(0,0,86));
    }
}
