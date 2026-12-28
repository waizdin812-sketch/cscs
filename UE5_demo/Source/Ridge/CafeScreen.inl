// The 48 frames are baked together. A vacant PC costs nothing. No texture
// uploads, collision, shadow or per-machine timers in a cafe.
void ARidgeIsland::LoadCafeAtlas()
{
    if(CafeAtlas)return;
    TArray<uint8> BytesIn;
    const auto File=FPaths::ProjectContentDir()/TEXT("RidgeData/Citizens/CafeGame.png");
    if(!FFileHelper::LoadFileToArray(BytesIn,*File))return;
    auto* Atlas=FImageUtils::ImportBufferAsTexture2D(BytesIn);
    if(!Atlas||Atlas->GetSizeX()!=2048||Atlas->GetSizeY()!=864)return;
    auto* Parent=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Lanwan/M_LanScan.M_LanScan"));
    if(!Parent)return;
    CafeAtlas=UMaterialInstanceDynamic::Create(Parent,this);
    if(CafeAtlas)CafeAtlas->SetTextureParameterValue(TEXT("Albedo"),Atlas);
}

void ARidgeIsland::CafeScreen(const TSharedPtr<FPineClerk>& Figure,int Cell,const FVector& At,
                              float View,float W,float H)
{
    if(!Figure||!CafeAtlas)return;
    if(Cell<0||Cell>=48||W<=0||H<=0)
    {
        if(Figure->DisplayFrame>=0)Figure->LeavePC();
        return;
    }
    auto* Part=Figure->Monitor.Get();
    const FRotator Angle(0,View,0);
    // Keep the sprite just inside the bezel, in front of the standard LCD.
    const FVector Centre=At-Angle.Vector()*.28;
    if(Part&&!Part->GetComponentLocation().Equals(Centre,.1))
    {
        Figure->LeavePC();Part=nullptr;
    }
    if(Part&&Cell==Figure->DisplayFrame)return;
    const double Left=(Cell%8*256+1.5)/2048.,Top=(Cell/8*144+1.5)/864.;
    const double Right=Left+253./2048.,Bottom=Top+141./864.;
    const TArray<FVector2D> UV={{Left,Bottom},{Right,Bottom},{Right,Top},{Left,Top}};
    const double Y=W*.5,Z=H*.5;
    const TArray<FVector> Corners={{0,-Y,-Z},{0,Y,-Z},{0,Y,Z},{0,-Y,Z}};
    if(!Part)
    {
        Part=NewObject<UProceduralMeshComponent>(this);
        Part->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Part->SetCanEverAffectNavigation(false);
        Part->SetMobility(EComponentMobility::Movable);
        Part->SetWorldLocationAndRotation(Centre,Angle);
        Part->SetCastShadow(false);
        TArray<FVector> Normals;
        TArray<FProcMeshTangent> Tangents;
        TArray<FColor> Colours;
        Normals.Init(-FVector::ForwardVector,4);
        Tangents.Init(FProcMeshTangent(FVector::RightVector,false),4);
        Colours.Init(FColor::White,4);
        Part->CreateMeshSection(0,Corners,{0,1,2,0,2,3},Normals,UV,{},UV,{},Colours,Tangents,false);
        Part->SetMaterial(0,CafeAtlas);
        Part->RegisterComponent();
        Figure->Monitor=Part;
    }
    else
        Part->UpdateMeshSection(0,Corners,{},UV,{},UV,{},TArray<FColor>(),{});
    Figure->DisplayFrame=Cell;
}
