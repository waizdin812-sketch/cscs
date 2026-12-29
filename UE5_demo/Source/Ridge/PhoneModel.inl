// Dimensions are in centimetres. X points through the glass towards the back.
// The screen, active tiles and animation use the same keypad in atlas pixels.
namespace PhoneModel
{
constexpr double Pixel=6.94/648.;
constexpr int Arc=9,Segments=4*Arc;

FVector Outline(int I,double X,double HalfWidth,double HalfHeight,double Radius)
{
    const int Corner=I/Arc;
    const double Theta=(Corner+double(I%Arc)/(Arc-1))*HALF_PI;
    return {X,(Corner==0||Corner==3?1.:-1.)*(HalfWidth-Radius)+Radius*FMath::Cos(Theta),
              (Corner<2?1.:-1.)*(HalfHeight-Radius)+Radius*FMath::Sin(Theta)};
}

int Key(int Number,int Index)
{
    if(Index>=7)return 12;
    for(int K=Index;K<6;++K)Number/=10;
    return Number%10==0?10:Number%10-1;
}

FVector2D ButtonCenter(int Cell)
{
    return Cell==12?FVector2D(324,1242):FVector2D(149+175*(Cell%3),524+176*(Cell/3));
}

FVector TouchPoint(int Number,int Index)
{
    const auto Center=ButtonCenter(Key(Number,Index));
    // Only the hand rig is mirrored.
    return {0,(324-Center.X)*Pixel,(702-Center.Y)*Pixel};
}

struct FGlass
{
    TArray<FVector> Points;
    TArray<FVector2D> UV;
    TArray<int32> Triangles;
    void Tile(double Y,double Z,double W,double H,double U,double V,double UW,double VH)
    {
        const int I=Points.Num();
        for(const FVector2D& D:{FVector2D(-.5,.5),FVector2D(.5,.5),FVector2D(.5,-.5),FVector2D(-.5,-.5)})
        {
            Points.Add(FVector(-.465,(Y+D.X*W-324)*Pixel,(702-Z-D.Y*H)*Pixel));
            UV.Add(FVector2D((U+D.X*UW)/1024.,(V+D.Y*VH)/2048.));
        }
        Triangles.Append({I,I+1,I+2,I,I+2,I+3});
    }
    void Glyph(int Value,double X,double Y,double W,double H)
    {
        Tile(X,Y,W,H,696+(Value%5)*72,52+(Value/5)*106,70,102);
    }
    void Draw(UProceduralMeshComponent& Mesh,int Section)
    {
        TArray<FVector> Normals;
        TArray<FColor> White;
        Normals.Init(-FVector::ForwardVector,Points.Num());
        White.Init(FColor::White,Points.Num());
        Mesh.CreateMeshSection(Section,Points,Triangles,Normals,UV,{},UV,{},White,{},false);
    }
};

void Build(UProceduralMeshComponent& Mesh)
{
    RidgeDrive::FShape Case;
    // Tangent rings form a continuous rounded polished edge, inset bezel and back.
    struct FRing {double X,Margin;FColor Color;};
    const FColor Glass(3,5,8),Black(9,13,18),Titanium(94,111,128),Edge(168,186,197);
    const FRing Rings[]={
        {-.44,.28,Glass},{-.44,.105,Black},{-.42,.063,Edge},{-.379,.016,Titanium},
        {-.32,0,FColor(45,58,71)},{.32,0,Titanium},{.38,.016,Edge},
        {.422,.063,Titanium},{.44,.12,Black},{.44,.19,FColor(36,50,66)}};
    auto Point=[&](int Layer,int I)
    {
        const auto& R=Rings[Layer];
        return Outline(I,R.X,3.70-R.Margin,7.83-R.Margin,1.08-R.Margin);
    };
    for(int I=0;I<Segments;++I)
    {
        const int J=(I+1)%Segments;
        constexpr int Last=UE_ARRAY_COUNT(Rings)-1;
        for(int K=0;K<Last;++K)
            Case.Quad(Point(K,I),Point(K,J),Point(K+1,J),Point(K+1,I),Rings[K].Color);
        Case.Quad(Point(Last,I),Point(Last,J),{.44,0,0},{.44,0,0},Rings[Last].Color);
        Case.Quad(Point(0,J),Point(0,I),{-.44,0,0},{-.44,0,0},Glass);
    }
    Case.Block({-.45,0,7.625},{.012,.94,.035},Titanium);
    Case.Block({-.465,0,7.625},{.008,.88,.022},Glass);
    Case.Block({-.03,3.706,2.66},{.126,.048,.80},Titanium);
    for(int K:{-1,1})
    {
        Case.Block({0,-3.706,3.25+K*.79},{.122,.048,.62},Titanium);
        for(int S:{-1,1})Case.Block({0,K*3.7,S*5.88},{.33,.007,.042},Black);
    }
    Case.Block({0,0,-7.83},{.13,.42,.01},Glass);
    for(int K=1;K<=5;++K)for(int S:{-1,1})
        Case.Block({0,S*(.7+K*.26),-7.83},{.065,.067,.01},Glass);
    Case.Finish(Mesh,LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Cape/M_Graphite.M_Graphite")));

    TArray<uint8> Bytes;
    const FString Atlas=FPaths::ProjectContentDir()/TEXT("RidgeData/Lanwan/Handset177.png");
    auto* Face=FFileHelper::LoadFileToArray(Bytes,*Atlas)?FImageUtils::ImportBufferAsTexture2D(Bytes):nullptr;
    auto* Parent=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Lanwan/M_LanScan.M_LanScan"));
    if(!Face||!Parent)
    {
        UE_LOG(LogTemp,Warning,TEXT("Could not load handset display %s"),*Atlas);
        return;
    }
    auto* Signal=UMaterialInstanceDynamic::Create(Parent,&Mesh);
    Signal->SetTextureParameterValue(TEXT("Albedo"),Face);
    FGlass Panel;
    Panel.Points.Add({-.45,0,0});Panel.UV.Add({324./1024.,702./2048.});
    for(int I=0;I<Segments;++I)
    {
        const FVector V=Outline(I,-.45,324*Pixel,702*Pixel,.847);
        Panel.Points.Add(V);
        Panel.UV.Add({(324+V.Y/Pixel)/1024.,(702-V.Z/Pixel)/2048.});
        Panel.Triangles.Append({0,1+I,1+(I+1)%Segments});
    }
    Panel.Draw(Mesh,1);
    Mesh.SetMaterial(1,Signal);
    Mesh.SetMaterial(2,Signal);
}

void Refresh(UProceduralMeshComponent& Mesh,int64& Previous,int Minute,int Number,double Time)
{
    if(!Mesh.GetProcMeshSection(1))return;
    const double Beat=IslandPhone::Beat(Time);
    const double Fraction=Beat-int(Beat);
    const int Active=Fraction>=.36&&Fraction<=.72?Key(Number,int(Beat)):INDEX_NONE;
    const int Count=Number<=0?0:Time<0?7:IslandPhone::Digits(Time);
    const int64 State=((int64(Minute)*10000000+Number)*8+Count)*16+(Active+1);
    if(State==Previous)return;
    Previous=State;
    FGlass Tiles;
    const int H=Minute/60,M=Minute%60;
    const int Digits[]={H/10,H%10,10,M/10,M%10};
    const double Positions[]={71,92,108,124,145};
    for(int I=0;I<5;++I)Tiles.Glyph(Digits[I],Positions[I],42,26,38);
    for(int I=0;I<Count;++I)
    {
        int Value=Number;
        for(int K=I;K<6;++K)Value/=10;
        const double X=324+(I-(Count-1)*.5)*59+(Count<=3?0:I<3?-8:8);
        Tiles.Glyph(Value%10,X,310,64,92);
    }
    if(Active>=0)
    {
        const auto Center=ButtonCenter(Active);
        Tiles.Tile(Center.X,Center.Y,154,154,750+(Active%2)*176,430+(Active/2)*176,154,154);
    }
    Tiles.Draw(Mesh,2);
}
}
