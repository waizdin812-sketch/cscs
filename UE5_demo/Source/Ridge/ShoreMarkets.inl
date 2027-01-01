// Selected by the same window and building record used to position the
// shopkeeper. Goods are real item codes. The estimate and the transaction
// both use the ordinary market quote and the visitor's actual backpack.
namespace Isles
{
    constexpr int32 OriginDesk=-1831,TargetDesk=-1832,ReturnSample=-1833;
    constexpr int32 ManifestStep=-1834;
    inline int32 SupplySlot(int32 WindowNumber,int32 GoodsCode)
    {
        // The full window identifier separates adjacent stalls. The sign
        // also keeps these counts apart from the equipment shop stock.
        return -(WindowNumber-700000)*1024-GoodsCode;
    }
    inline int32 AvailableGoods(const FChronicle& Records,int32 WindowNumber,int32 GoodsCode,double Seconds)
    {
        const int32 Place=SupplySlot(WindowNumber,GoodsCode);
        if(Records.Restock.FindRef(Place)>Seconds)return Records.Stock.FindRef(Place);
        return 3+int32((uint32(WindowNumber)*13u+uint32(GoodsCode)*47u)%6u);
    }
    inline const FSite* DestinationWindow(const FDirectory& Borough,const FTravellerNotes* Notes)
    {
        if(!Notes||!Notes->Parcel.Destination)return nullptr;
        const int32 Lookup=Notes->Progress.FindRef(TargetDesk);
        return Borough.Services.Contains(Lookup)?Borough.Find(Lookup):nullptr;
    }
    inline int32 ResearchStop(int32 Ticket)
    {
        // These assignments require a visit to a second, physical station.
        // Each observation must be returned to the issuing desk.
        switch(Ticket)
        {
        case 2021100:return 2021101; // equatorial mount
        case 2022100:return 2022101; // thermometer screen
        case 2023100:return 2023101; // wind pump
        case 2029100:return 2029101; // wetland transect
        case 2030100:return 2030101; // salt beds
        case 2032100:return 2032140; // tower overlook
        case 2036100:return 2036110; // exhibition intake
        case 2044100:return 2044101; // rigging
        case 2045100:return 2045112; // marina
        case 2046100:return 2046101; // air store
        case 2047100:return 2047101; // logbook
        case 2049100:return 2049101; // launch signal
        case 2050100:return 2050120; // lagoon transect
        case 2052100:return 2052130; // ship's bridge
        case 2053100:return 2053120; // cliff observatory
        case 2054100:return 2054101; // spring
        case 2055100:return 2055120; // moorings
        case 2057100:return 2057101; // oyster beds
        case 2058100:return 2058102; // headland
        case 2059100:return 2059102; // generator
        case 2060100:return 2060110; // rescue pool
        case 2063100:return 2063102; // fog catcher
        case 2064100:return 2064110; // cameras
        default:return 0;
        }
    }
    inline int32 CargoTo(int32 WardNumber)
    {
        // Cross-island manifests, including both ends of the southern arc.
        switch(WardNumber)
        {
        case 15:return 2016100;case 16:return 2018100;case 17:return 2015100;
        case 18:return 2019100;case 19:return 2020100;case 20:return 2016100;
        case 21:return 2022100;case 22:return 2021100;
        case 23:return 2024100;case 24:return 2027100;case 25:return 2026100;
        case 26:return 2028100;case 27:return 2025100;case 28:return 2029100;
        case 29:return 2030100;case 30:return 2023100;
        case 31:return 2032100;case 32:return 2033100;case 33:return 2034100;
        case 34:return 2036100;case 35:return 2031100;case 36:return 2035100;
        case 37:return 2038100;case 38:return 2039100;case 39:return 2040200;
        case 40:return 2037100;
        case 41:return 2043100;case 42:return 2045100;case 43:return 2046100;
        case 44:return 2043100;case 45:return 2047100;case 46:return 2044100;
        case 47:return 2041100;case 48:return 2042100;case 49:return 2048100;
        case 50:return 2051100;case 51:return 2049100;case 52:return 2055100;
        case 53:return 2054100;case 54:return 2052100;case 55:return 2053100;
        case 56:return 2057100;case 57:return 2058100;case 58:return 2059100;
        case 59:return 2060100;case 60:return 2056100;case 61:return 2063100;
        case 62:return 2061100;case 63:return 2064100;case 64:return 2062100;
        default:return 0;
        }
    }
    inline const TCHAR* Shipment(int32 WardNumber)
    {
        switch(WardNumber)
        {
        case 15:return TEXT("药食补给");case 16:return TEXT("急救包");case 17:return TEXT("新磨面粉");
        case 18:return TEXT("修船木料");case 19:return TEXT("训练绳");case 20:return TEXT("救援扣件");
        case 21:return TEXT("探空记录");case 22:return TEXT("风口雪样");
        case 23:return TEXT("风泵轴承");case 24:return TEXT("收割机零件");case 25:return TEXT("鲜梨");
        case 26:return TEXT("河鲜");case 27:return TEXT("干麦");case 28:return TEXT("环志册");
        case 29:return TEXT("滩涂水样");case 30:return TEXT("畜盐");
        case 31:return TEXT("换乘凭单");case 32:return TEXT("捐赠档案");case 33:return TEXT("试验报告");
        case 34:return TEXT("急救耗材");case 35:return TEXT("剧院联票");case 36:return TEXT("舞台灯具");
        case 37:return TEXT("焊丝");case 38:return TEXT("船舶铭牌");case 39:return TEXT("冷链食材");
        case 40:return TEXT("夜班餐券");case 41:return TEXT("港务邮袋");case 42:return TEXT("帆布缝线");
        case 43:return TEXT("减压药品");case 44:return TEXT("救生物资");case 45:return TEXT("灯塔配件");
        case 46:return TEXT("训练浮标");case 47:return TEXT("灯塔邮件");case 48:return TEXT("盐渍鱼货");
        case 49:return TEXT("渔网补片");case 50:return TEXT("旧缆样段");case 51:return TEXT("牵引索");
        case 52:return TEXT("灯船货箱");case 53:return TEXT("观测底片");case 54:return TEXT("岩样");
        case 55:return TEXT("夜巡记录");case 56:return TEXT("防水帆篷");case 57:return TEXT("潮位报告");
        case 58:return TEXT("航标线圈");case 59:return TEXT("备用蓄电池");case 60:return TEXT("救护吊带");
        case 61:return TEXT("海雾灯芯");case 62:return TEXT("玻璃灯罩");case 63:return TEXT("雾水样本");
        case 64:return TEXT("曝光底片");default:return TEXT("寄递件");
        }
    }
    inline bool CareService(const FString& Trade)
    {
        return Trade==TEXT("triage")||Trade==TEXT("health")||Trade==TEXT("medical")||
               Trade==TEXT("pharmacy")||Trade==TEXT("pharma");
    }
    inline const FLanItem* WornItem(const FLanRunner& Buyer)
    {
        return Buyer.Bag.FindByPredicate([&](const FLanItem& Piece)
        {
            return Piece.Durability>=0&&Piece.Durability<100&&Piece.Id>0&&
                (Piece.Id==Buyer.Helmet||Piece.Id==Buyer.Armor);
        });
    }
    inline int32 PublicOffice(int32 Office)
    {
        return Office>=31100&&Office<=31139?3160+(Office-31100)/10:Office==3164?3162:Office;
    }
    inline bool DeskOpen(const FChronicle& Records,const FDirectory& Borough,const FServicePoint& Window,double Now)
    {
        const int32 Workplace=PublicOffice(Window.Office);
        const auto* Shopfront=Borough.Find(Workplace);
        return Shopfront&&Shopfront->Open(Now)&&Records.Closed.FindRef(Workplace)<=Now&&Records.Closed.FindRef(Window.Office)<=Now;
    }
}

namespace Isles
{
    static TArray<int32> Wares(const FServicePoint& Shop)
    {
        const FString& Trade=Shop.Trade;
        switch(Shop.Office)
        {
        case 1510:return {60,63,65,67,39};
        case 1610:case 6010:return {5,2,510,311};
        case 1710:return {39,34,45};
        case 1711:return {57,81,31};
        case 1810:return {218,301,523};
        case 2110:case 6411:return {218,468,234};
        case 2210:case 2211:return {523,510,125,612};
        case 2310:return {610,55,57,40};
        case 2410:return {142,146,191,193};
        case 2510:case 2511:return {622,62,31,337};
        case 2610:
            switch(Shop.Window%10)
            {
            case 1:return {68,72,304};
            case 2:return {54,77,67};
            case 3:return {45,38,612};
            case 4:return {74,75,81,611};
            default:return {304,305,68,306};
            }
        case 2710:return {77,39,50};
        case 2810:case 3310:case 3311:return {397,219,394,485};
        case 2910:case 5310:return {218,397,225};
        case 3160:return Shop.Window%10?TArray<int32>{404,400,401,405}:TArray<int32>{438,440,416,415};
        case 31101:return {438,440,439};
        case 31102:return {416,415,440,481};
        case 31103:return {405,406,407,408};
        case 31105:return {142,15,482};
        case 3161:return {323,337,453,347};
        case 31111:return {323,324,325,326};
        case 31112:return {453,219,347};
        case 31113:return {13,14,15,489};
        case 3162:return Shop.Window%10?TArray<int32>{668,684,672,666}:TArray<int32>{60,65,75,81};
        case 31121:return {610,55,39,614,68};
        case 31122:return {330,610,611,614};
        case 3163:return {254,486,499,488};
        case 31131:return {84,487,489,485};
        case 31132:return {302,312,319,321};
        case 31133:return {225,234,468,466};
        case 3164:return {39,41,34,69,613};
        case 3212:return {35,36,37,49,613};
        case 3412:case 5410:return {614,612,609};
        case 3510:return {612,613,47};
        case 3710:case 5110:case 5610:return {13,14,15,489};
        case 3810:case 5910:return {27,28,142,165};
        case 4020:return {1,35,37,38,56};
        case 4110:return {68,72,49,306};
        case 4210:return {438,347,486};
        case 4270:return {486,347};
        case 4271:return {304,305,306};
        case 4272:return {68,72};
        case 4273:return {79,667,670};
        case 4274:return {609,684,666};
        case 4275:return {572,68};
        case 4276:return {13,14,489};
        case 4277:return {39,41,50};
        case 4278:return {397,394};
        case 4279:return {304,305,306};
        case 4280:return {489,14,15};
        case 4281:return {15,142,523,614};
        case 4510:if(Trade==TEXT("food"))return {62,613,608};break;
        case 4810:return {68,72,572};
        case 4910:return {373,225,483};
        case 5010:return {315,318,225};
        case 5510:return {54,64,68,572};
        case 5511:
            switch(Shop.Window%3)
            {
            case 2055110%3:return {672,684,666,668};
            case 2055111%3:return {68,572,72};
            default:return {438,337,489};
            }
        case 5710:return {304,306,614};
        case 5810:return {397,523,218};
        case 6110:return {28,165,482};
        case 6211:return Shop.Window%10?TArray<int32>{49,56,614,613}:TArray<int32>{614,5,142,489};
        case 6310:return {697,702,397};
        case 6410:return {510,523,484,218};
        default:break;
        }
        // Independent street shops use the same public product IDs,
        // mass, backpack limits and restock clock as every other till.
        // Select by craft, so moving a storefront cannot change its trade.
        if(Trade==TEXT("bake"))return {41,50,31,34,603};
        if(Trade==TEXT("post"))return {498,391,397,395};
        if(Trade==TEXT("climb"))return {301,300,311,510};
        if(Trade==TEXT("noodle"))return {73,36,56,966};
        if(Trade==TEXT("preserve"))return {57,81,624,639};
        if(Trade==TEXT("tea"))return {964,963,608,47};
        if(Trade==TEXT("tool"))return {142,143,145,162};
        if(Trade==TEXT("grill"))return {53,54,64,67};
        if(Trade==TEXT("camera"))return {240,468,234,229};
        if(Trade==TEXT("coffee"))return {968,613,46,49};
        if(Trade==TEXT("salvage"))return {165,451,482,28};
        if(Trade==TEXT("book"))return {397,384,394,395};
        if(Trade==TEXT("provision"))return {614,39,40,61,38};
        if(Trade==TEXT("soup"))return {37,38,39,71};
        if(Trade==TEXT("dairy"))return {610,961,600,969};
        if(Trade==TEXT("sew"))return {13,14,15,396};
        if(Trade==TEXT("seed"))return {173,171,168,640};
        if(Trade==TEXT("cellar"))return {617,621,600,362};
        if(Trade==TEXT("scale"))return {489,139,15,141};
        if(Trade==TEXT("pharma"))return {970,973,974,977,700};
        if(Trade==TEXT("floral"))return {171,170,173,503};
        if(Trade==TEXT("basket"))return {139,489,14};
        if(Trade==TEXT("fresh"))return {65,66,610,600,617,627};
        if(Trade==TEXT("design"))return {753,755,752,384};
        if(Trade==TEXT("toy"))return {402,405,373,378,400};
        if(Trade==TEXT("record"))return {474,247,462,232};
        if(Trade==TEXT("kiln"))return {356,362,398,385};
        if(Trade==TEXT("tyre"))return {142,478,475,477};
        if(Trade==TEXT("fish"))return {68,72,660};
        if(Trade==TEXT("pearl"))return {381,383,355,499};
        if(Trade==TEXT("tackle"))return {304,305,306,140};
        if(Trade==TEXT("sail"))return {13,14,138,503};
        if(Trade==TEXT("smoke"))return {33,64,50,74};
        if(CareService(Trade))return {5,2,30};
        if(Trade==TEXT("crag"))return {300,301,311};
        if(Trade==TEXT("oars")||Trade==TEXT("boat"))return {315,318,483};
        if(Trade==TEXT("dive"))return {315,712};
        if(Trade==TEXT("repair"))return {142,15,28};
        if(Trade==TEXT("food")||Trade==TEXT("meal"))return {1,56,49,62};
        if(Trade==TEXT("supplies"))return {614,45,5};
        if(Trade==TEXT("study")||Trade==TEXT("books"))return {397,394};
        return {};
    }
    static FString ReportAt(const FSite& Depot,double ClockSeconds,int32 IslandSeed)
    {
        const auto Now=IslandClimate::At(Depot.Door,ClockSeconds,IslandSeed);
        const auto Next=IslandClimate::At(Depot.Door,ClockSeconds+10800.,IslandSeed);
        const auto Cover=IslandClimate::Ground(Depot.Door,ClockSeconds,IslandSeed);
        if(Cover.DepthCm>.12f)
            return FString::Printf(TEXT("%s  %.1f℃  积雪 %.1f 厘米   三小时后%s"),Now.Description(),Now.Celsius,Cover.DepthCm,Next.Description());
        return FString::Printf(TEXT("%s  %.1f℃  风速 %.1f 米/秒   三小时后%s"),Now.Description(),Now.Celsius,Now.Wind,Next.Description());
    }
    static FString NextBoat(const FSite& Desk,double Seconds,int32& PortNumber)
    {
        PortNumber=0;
        double Gap=1.e16;
        for(int32 Pier=0;Pier<int32(UE_ARRAY_COUNT(Ports));++Pier)
        {
            const double Distance=FVector::DistSquared2D(Desk.Door,Ports[Pier].Deck);
            if(Distance<Gap){Gap=Distance;PortNumber=Pier;}
        }
        int32 Delay=2880;
        const FFerry* Sail=nullptr;
        const int32 Minutes=int32(FMath::Fmod(Seconds/60.,1440.));
        for(const auto& Vessel:Boats)
        {
            if(PortNumber!=Vessel.From&&PortNumber!=Vessel.To)continue;
            const int32 WaitFor=Vessel.Wait(PortNumber,Minutes);
            if(WaitFor<Delay){Delay=WaitFor;Sail=&Vessel;}
        }
        if(!Sail)return TEXT("查不到离港船班");
        const int32 AtPier=(Minutes+Delay)%1440;
        return FString::Printf(TEXT("%s %02d:%02d 至%s"),Ports[PortNumber].Title,AtPier/60,AtPier%60,Ports[Sail->Other(PortNumber)].Title);
    }
}

