// Geometry for a door leaf is shared by all homes with the same construction.
// The only collision is the hinged ARidgeDoor leaf. This keeps Focus, gunfire,
// knocking, reversing and the existing anti-crush sweep on the same component.
struct FApartmentDoors
{
    struct FDoorSection
    {
        int32 Finish=0;
        FProcMeshSection Mesh;
    };
    TArray<FDoorSection> Styles[3];
    float Width=0,Height=0;
    bool Read(FMemoryReader& In)
    {
        In<<Width<<Height;
        if(In.IsError()||!FMath::IsFinite(Width)||!FMath::IsFinite(Height)||
            Width<100||Width>124||Height<215||Height>238)return false;
        for(auto& Style:Styles)
        {
            int32 Sections=0;
            In<<Sections;
            if(In.IsError()||Sections<1||Sections>8)return false;
            for(int32 I=0;I<Sections;++I)
            {
                auto& Kit=Style.AddDefaulted_GetRef();
                int32 V=0,N=0;
                In<<Kit.Finish<<V<<N;
                if(In.IsError()||V<3||V>20000||N<3||N%3||N>90000||
                    Kit.Finish<0||Kit.Finish>26||In.TotalSize()-In.Tell()<44*V+4*N)return false;
                auto& Part=Kit.Mesh;
                Part.ProcVertexBuffer.SetNum(V);
                for(FProcMeshVertex& Point:Part.ProcVertexBuffer)
                {
                    float Q[11];In.Serialize(Q,sizeof(Q));
                    for(float F:Q)if(!FMath::IsFinite(F))return false;
                    Point.Position=FVector(Q[0],Q[2],Q[1])*100.+FVector(0,0,1.4);
                    Point.Normal=FVector(Q[3],Q[5],Q[4]);
                    if(Point.Position.SizeSquared()>300.*300.||!Point.Normal.IsNormalized())return false;
                    Point.Color=FLinearColor(Q[6],Q[7],Q[8]).ToFColor(false);
                    const FVector U=FMath::Abs(Point.Normal.X)>.68?FVector::RightVector:FVector::ForwardVector;
                    Point.Tangent=FProcMeshTangent((U-Point.Normal*(U|Point.Normal)).GetSafeNormal(),FMath::Abs(Point.Normal.Z)<.68);
                    Point.UV0=Point.UV2=FVector2D(Q[9],Q[10]);
                    Point.UV1=Point.UV3=FVector2D::ZeroVector;
                    Part.SectionLocalBox+=Point.Position;
                }
                Part.ProcIndexBuffer.SetNumUninitialized(N);
                In.Serialize(Part.ProcIndexBuffer.GetData(),N*4);
                for(uint32 Index:Part.ProcIndexBuffer)if(Index>=uint32(V))return false;
                Part.bEnableCollision=false;
            }
        }
        return !In.IsError();
    }
};

void FLanwan::MountDoor(ARidgePawn& P,ARidgeDoor& Door,int Type)
{
    if(!HomeParts||Type<0||Type>=3)return;
    auto* Art=NewObject<UProceduralMeshComponent>(&Door);
    Art->SetupAttachment(Door.GetRootComponent());
    Art->SetMobility(EComponentMobility::Movable);
    Art->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    Art->SetGenerateOverlapEvents(false);
    Art->ComponentTags.Add(TEXT("Interior"));
    Art->SetCanEverAffectNavigation(false);
    const FVector Size=Door.Leaf->GetRelativeScale3D()*100.;
    Art->SetRelativeScale3D(FVector(1.,Size.Y/HomeParts->Width,Size.Z/HomeParts->Height));
    Art->SetRelativeLocation(FVector(0,0,Door.Leaf->GetRelativeLocation().Z-.5*Size.Z-1.4*Size.Z/HomeParts->Height));
    int Index=0;
    for(const auto& Part:HomeParts->Styles[Type])
    {
        Art->SetProcMeshSection(Index,Part.Mesh);
        const auto* Finish=P.Island->IslandFinishes.Find(Part.Finish);
        if(Finish)Art->SetMaterial(Index,Finish->Get());
        else Art->SetMaterial(Index,P.Island->Surfaces[Part.Finish].Get());
        ++Index;
    }
    Art->RegisterComponent();
    Door.Leaf->SetVisibility(false);
    Door.Leaf->SetCastShadow(false);
}
void FLanwan::OpenHomes(ARidgePawn& P)
{
    if(!P.Island.IsValid()||P.Island->FabricVersion!=8133)return;
    const auto File=FPaths::ProjectContentDir()/TEXT("RidgeData/Union/Homes.bin");
    TArray<uint8> Bytes;
    if(!FFileHelper::LoadFileToArray(Bytes,*File))return;
    FMemoryReader Data(Bytes);
    int32 Version=0,Total=0,Base=0;Data<<Version<<Total<<Base;
    if(Data.IsError()||Version!=13244||Total<1||Total>4096||Base<=0||Base>Rooms.Num())return;
    auto Parts=MakeShared<FApartmentDoors>();
    if(!Parts->Read(Data)||Data.TotalSize()-Data.Tell()!=52*Total)return;
    struct FRecord
    {
        int32 Tenant,Door,Type;
        FVector Landing,Desk,Answer;
        float Yaw;
    };
    TArray<FRecord> Records;
    TSet<int32> Seen;
    for(int32 I=0;I<Total;++I)
    {
        auto& R=Records.AddDefaulted_GetRef();
        Data<<R.Tenant<<R.Door<<R.Type;
        float V[10];Data.Serialize(V,sizeof(V));
        if(Data.IsError()||R.Tenant>=Base||R.Tenant< -1||R.Type<0||R.Type>=3||
            R.Door<=0||!Doors.IsValidIndex(R.Door))return;
        for(float F:V)if(!FMath::IsFinite(F))return;
        R.Landing=FVector(V[0],V[1],V[2]);
        R.Desk=FVector(V[3],V[4],V[5]);
        R.Answer=FVector(V[6],V[7],V[8]);
        R.Yaw=V[9];
        if(FVector::DistSquared(R.Landing,R.Answer)>400.*400.||
           FVector::DistSquared(R.Landing,R.Desk)>680.*680.)return;
        if(R.Tenant<0)continue;
        if(Seen.Contains(R.Tenant)||Rooms[R.Tenant].Role!=0||
           FMath::Abs(Rooms[R.Tenant].A.Z-R.Landing.Z)>56.)return;
        Seen.Add(R.Tenant);
    }
    // Append only after all existing resident, street and office IDs have
    // been assigned. Older saves still address the same original people.
    HomeParts=Parts;
    int32 FlatOrder=0;
    // Homes.bin (13244) stores landings in building order, 380 cm per storey.
    // Number from the whole floor plan, even if some leaves are streamed out.
    TMap<FIntPoint,int> NextUnit;
    for(const auto& R:Records)
    {
        auto& Apartment=R.Tenant>=0?Rooms[R.Tenant]:Rooms.AddDefaulted_GetRef();
        Apartment.Door=R.Door;
        Apartment.Role=0;
        Apartment.A=R.Desk;
        Apartment.B=R.Answer;
        Apartment.HomeStyle=R.Type;
        Apartment.FlatOrder=FlatOrder++;
        Apartment.Landing=R.Landing;
        const int FloorNumber=1+FMath::RoundToInt((R.Landing.Z-Doors[R.Door].Z)/380.);
        const int Ordinal=++NextUnit.FindOrAdd(FIntPoint(R.Door,FloorNumber));
        Apartment.UnitNumber=FloorNumber*100+Ordinal;
        Apartment.StationYaw=R.Yaw;
    }
    UE_LOG(LogTemp,Display,TEXT("APARTMENTS flats=%d original=%d added=%d"),Total,Seen.Num(),Total-Seen.Num());
}
