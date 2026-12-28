// Village doors are unnumbered openings. Keep them out of the mission,
// police and extraction address lists. Append these people only after
// the urban residents, desk roster, apartment tenants and street posts.
namespace VillageLife
{
struct FSettlementName { int X,Y;const TCHAR* Title; };
static const FSettlementName Places[]={
#include "VillageNames.inl"
};
static const TCHAR* Work[]={
    TEXT("山货行店员"),TEXT("鱼行店员"),TEXT("售票员"),TEXT("木工"),
    TEXT("面包师"),TEXT("杂货铺店员"),TEXT("茶馆店员"),TEXT("修理师"),
    TEXT("街坊"),TEXT("采购员"),TEXT("农户"),TEXT("住户")
};
static FString Greeting(const FIslandRoom& Room)
{
    return FString(Places[Room.Village-1].Title)+TEXT("   /   ")+Work[Room.RuralTrade];
}
}

void FLanwan::OpenVillages(ARidgePawn& P)
{
    auto* Map=P.Island.Get();
    if(!Map||Map->FabricVersion!=8133||OfficeLength[15]==0||!HomeParts)return;
    TArray<uint8> Bytes;
    const FString File=FPaths::ProjectContentDir()/(IslandLayout::Survey()?TEXT("RidgeData/Survey/Neighbours.bin"):TEXT("RidgeData/Union/Neighbours.bin"));
    if(!FFileHelper::LoadFileToArray(Bytes,*File))return;
    FMemoryReader Reader(Bytes);
    int32 Version=0,Lots=0,Count=0;
    Reader<<Version<<Lots<<Count;
    if(Reader.IsError()||Version!=13245||Lots!=Map->VillagePorches.Num()||Count<Lots||
       Count>Lots*3||Reader.TotalSize()-Reader.Tell()!=64*Count)return;
    TArray<FIslandRoom> Pending;
    Pending.Reserve(Count);
    TSet<int32> Occupied;
    int Counters=0,Households=0;
    for(int32 I=0;I<Count;++I)
    {
        int32 Plot=0,Town=0,Assignment=0,Clip=0,Model=0,Style=0,Shift=0,Role=0;
        float V[8];
        Reader<<Plot<<Town<<Assignment<<Clip<<Model<<Style<<Shift<<Role;
        Reader.Serialize(V,sizeof(V));
        if(Reader.IsError()||!Map->VillagePorches.IsValidIndex(Plot)||Town<1||
           Town>int32(UE_ARRAY_COUNT(VillageLife::Places))||Assignment<0||
           Assignment>=int32(UE_ARRAY_COUNT(VillageLife::Work))||
           (Clip!=-1&&Clip!=14&&Clip!=15)||Model<0||Model>=3||Style<0||Style>=3||
           Shift<0||Shift>4||(Role!=1&&Role!=2&&Role!=5))return;
        const auto& Porch=Map->VillagePorches[Plot];
        const FVector A(V[0],V[1],V[2]),B(V[3],V[4],V[2]),Sill(V[6],V[7],V[2]);
        if(A.ContainsNaN()||B.ContainsNaN()||Sill.ContainsNaN()||!FMath::IsFinite(V[5])||
           !Sill.Equals(Porch.Sill,1.)||FVector::DistSquared(A,Sill)>FMath::Square(920.)||
           FVector::DistSquared(B,Sill)>FMath::Square(920.))return;
        FIslandRoom& R=Pending.AddDefaulted_GetRef();
        R.Village=Town;
        R.FarmLot=Plot;
        R.RuralTrade=Assignment;
        R.A=A;R.B=B;
        R.Landing=Porch.Sill+FVector(Porch.Outward,0.)*143.;
        R.Role=Role;R.Rota=Shift;
        R.Heading=R.StationYaw=V[5];
        R.Appearance=Model;R.Outfit=Style;
        R.WorkOffset=(Town*31+Plot*23+Assignment*7)%89;
        R.Activity=Clip;
        if(Assignment<8)++Counters;
        if(Assignment>=10)++Households;
        if(Assignment==4||Assignment==6||Assignment==11)R.ActivitySound=TEXT("Crockery");
        else if(Assignment==7||Assignment==10||Assignment==3)R.ActivitySound=TEXT("Tools");
        else if(Assignment==2||Assignment==5)R.ActivitySound=TEXT("Keys");
        Occupied.Add(Plot);
    }
    if(Occupied.Num()!=Lots||!Reader.AtEnd())return;
    Rooms.Append(MoveTemp(Pending));
    UE_LOG(LogTemp,Display,TEXT("VILLAGE_LIFE plots=%d counters=%d households=%d customers=%d"),
        Lots,Counters,Households,Count-Counters-Households);
}
