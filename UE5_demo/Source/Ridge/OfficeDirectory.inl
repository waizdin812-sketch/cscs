// All identities in the stock apartments, the precinct file and the journey
// table are allocated before any extra desks are added. A work order may
// reposition an ordinary employee, never convert a guard or a quest trigger.
void FLanwan::OpenOffices(ARidgePawn& P)
{
    auto* Map=P.Island.Get();
    if(!Map||(Map->FabricVersion!=8133&&!Map->ClassicFittings))return;
    const FString Directory=FPaths::ProjectContentDir()/
        (Map->ClassicFittings?TEXT("RidgeData/Citizens"):TEXT("RidgeData/Union"));
    TArray<uint8> MotionBytes;
    const FString Bank=IslandLayout::Survey()?FPaths::ProjectContentDir()/TEXT("RidgeData/Survey/OfficeMotion.bin"):Directory/TEXT("OfficeMotion.bin");
    if(!FFileHelper::LoadFileToArray(MotionBytes,*Bank))return;
    FMemoryReader Frames(MotionBytes);
    int32 Codec=0,Clips=0;
    Frames<<Codec<<Clips;
    if(Frames.IsError()||Codec!=13243||(Clips!=14&&Clips!=16))return;
    for(int32 I=0;I<Clips;++I)
    {
        int32 N=0;Frames<<N;
        if(Frames.IsError()||N<8||N>160||Frames.TotalSize()-Frames.Tell()<N*ResidentPose::Width*4)return;
        OfficeStart[I]=OfficeMoves.Num()/ResidentPose::Width;
        OfficeLength[I]=N;
        const int32 Offset=OfficeMoves.AddUninitialized(N*ResidentPose::Width);
        Frames.Serialize(OfficeMoves.GetData()+Offset,N*ResidentPose::Width*4);
    }
    if(Frames.IsError()||!Frames.AtEnd()){OfficeMoves.Reset();return;}
    for(int32 Model=0;Model<3;++Model)for(int32 Level=0;Level<2;++Level)
        if(!FPaths::FileExists(Directory/FString::Printf(TEXT("Wardrobe%d_%d.bin"),Model,Level)))
        {OfficeMoves.Reset();return;}
    // Older layouts share the motion and wardrobe, but have no indexed desks.
    if(Map->ClassicFittings)return;

    TArray<uint8> Raw;
    if(!FFileHelper::LoadFileToArray(Raw,*(Directory/TEXT("Office.bin"))))return;
    FMemoryReader Table(Raw);
    int32 Version=0,Original=0,Count=0,Kinds=0;
    Table<<Version<<Original<<Count<<Kinds;
    if(Table.IsError()||Version!=13241||Original<1||Original>Rooms.Num()||Count<1||Count>8192||
       Kinds!=12||Table.TotalSize()-Table.Tell()!=48*Count)return;

    auto SetDesk=[](FIslandRoom& R,int Door,int Job,int Variant,int Outfit,int Phase,int Shift,
                    FVector Floor,float Yaw)
    {
        R.A=Floor;R.B=Floor-FRotator(0,Yaw,0).Vector()*85;
        R.Role=1;R.Door=Door;R.Heading=R.StationYaw=Yaw;
        R.Activity=Job;R.Appearance=Variant;R.Outfit=Outfit;
        R.WorkOffset=Phase;R.Rota=Shift;
        if(Job<4)R.ActivitySound=TEXT("Keys");
    };
    int32 Sentries=0,Shoppers=0,Cashiers=0;
    for(const auto& Post:Map->DistrictDuty)
    {
        if(!Doors.IsValidIndex(Post.Door)||!Post.Kind)continue;
        auto& R=Rooms.AddDefaulted_GetRef();
        R.A=Post.A;R.B=Post.B;R.Door=Post.Door;
        R.Heading=R.StationYaw=Post.Heading;
        if(Post.Kind==1)
        {
            // Sentries remain members of the existing police and witness
            // system. Do not consume an officer from a dispatched unit.
            R.Role=4;R.OnGuard=true;R.B=R.A+FRotator(0,Post.Heading,0).Vector()*6;
            ++Sentries;
        }
        else if(Post.Kind==3)
        {
            R.Role=1;R.Appearance=Shoppers%3;R.Outfit=Shoppers%2+1;R.Rota=3;
            ++Shoppers;
        }
        else
        {
            SetDesk(R,Post.Door,Post.Job,Cashiers%3,Post.Kind==4?2:0,(Cashiers*17)%89,
                    Post.Kind==4?3:1,Post.A,Post.Heading);
            ++Cashiers;
        }
    }
    int32 Reused=0,Added=0;
    for(int32 K=0;K<Count;++K)
    {
        int32 Old,Door,Level,Job,Variant,Outfit,Offset,Shift;
        float X,Y,Z,Yaw;
        Table<<Old<<Door<<Level<<Job<<Variant<<Outfit<<Offset<<Shift<<X<<Y<<Z<<Yaw;
        const FVector Foot(X,Y,Z);
        if(Table.IsError()||!Doors.IsValidIndex(Door)||Level<1||Job<0||Job>=Kinds||
           Old>=Original||Old< -1||Variant<0||Variant>=3||Outfit<0||Outfit>2||Offset<0||Offset>=90||
           Shift<0||Shift>2||Foot.ContainsNaN()||!FMath::IsFinite(Yaw))continue;
        if(Old>=0)
        {
            if(Rooms[Old].Role!=1||Rooms[Old].Activity!=-1||FMath::Abs(Rooms[Old].A.Z-Foot.Z)>39)continue;
            ++Reused;
        }
        else ++Added;
        auto& R=Old>=0?Rooms[Old]:Rooms.AddDefaulted_GetRef();
        SetDesk(R,Door,Job,Variant,Outfit,Offset,Shift,Foot,Yaw);
        R.WorkOrder=K;
    }
    UE_LOG(LogTemp,Display,TEXT("OFFICES assigned=%d reused=%d extra=%d sentries=%d shop=%d passers=%d"),
        Count,Reused,Added,Sentries,Cashiers,Shoppers);
}
