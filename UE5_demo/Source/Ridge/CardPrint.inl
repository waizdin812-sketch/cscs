// Print the resident's details once when accepting the card. The type is
// baked onto its surface, so it follows the grip and the fingers occlude it.
namespace RidgeHands
{
// The HUD imports these images as transient, uncompressed BGRA textures.
// Read their local alpha masks without a GPU readback or a second PNG decode.
class FCardAlphabet
{
    FTexture2DMipMap* Page=nullptr;
    const FColor* Pixels=nullptr;
    int Columns=0,Side=0;
public:
    FCardAlphabet(UTexture2D* Atlas,int Cells)
    {
        auto* Data=Atlas?Atlas->GetPlatformData():nullptr;
        if(!Data||Data->PixelFormat!=PF_B8G8R8A8||Data->Mips.IsEmpty())return;
        auto& Mip=Data->Mips[0];
        if(Mip.SizeX%Cells||Mip.SizeX<Cells||Mip.SizeY<Mip.SizeX/Cells||
            Mip.BulkData.GetBulkDataSize()<int64(Mip.SizeX)*Mip.SizeY*4||!Mip.BulkData.IsBulkDataLoaded())return;
        Columns=Cells;Side=Mip.SizeX/Cells;
        Page=&Mip;
        Pixels=static_cast<const FColor*>(Page->BulkData.LockReadOnly());
    }
    FCardAlphabet(const FCardAlphabet&)=delete;
    FCardAlphabet& operator=(const FCardAlphabet&)=delete;
    ~FCardAlphabet(){if(Page)Page->BulkData.Unlock();}
    bool Ready()const{return Pixels!=nullptr;}
    void Letter(TArrayView64<FColor> Out,int Stride,int Slot,int X,int Y,int Size,FColor Ink)const
    {
        if(!Pixels||Slot<0||Slot/Columns>=Page->SizeY/Side||X<0||Y<0||X+Size>Stride||
           (Y+Size)*Stride>Out.Num())return;
        const int Base=(Slot/Columns*Page->SizeX+Slot%Columns)*Side;
        for(int Row=0;Row<Size;++Row)
        {
            const FColor* Src=Pixels+Base+((2*Row+1)*Side/(2*Size))*Page->SizeX;
            FColor* Dest=Out.GetData()+(Y+Row)*Stride+X;
            for(int I=0;I<Size;++I)
            {
                const int A=Src[(2*I+1)*Side/(2*Size)].A;
                if(!A)continue;
                auto Print=[A](int Paper,int Dye){return uint8((Paper*(255-A)+Dye*A+127)/255);};
                auto& Color=Dest[I];
                Color=FColor(Print(Color.R,Ink.R),Print(Color.G,Ink.G),Print(Color.B,Ink.B));
            }
        }
    }
};

void PrintContact(ARidgePawn& Player,UProceduralMeshComponent& Card,int Person)
{
    const auto& Town=Player.Lan;
    if(!Town.World.Community.People.IsValidIndex(Person))return;
    auto* Surface=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Lanwan/M_LanScan.M_LanScan"));
    if(!Surface)return;
    constexpr int Width=600,Height=532;
    FImage Print(Width,Height,ERawImageFormat::BGRA8,EGammaSpace::sRGB);
    auto Page=Print.AsBGRA8();
    const FColor Paper(246,244,231),Ink(13,34,43),Sea(9,101,108);
    for(FColor& Pixel:Page)Pixel=Paper;
    for(int Y=267;Y<271;++Y)for(int X=35;X<559;++X)Page[Y*Width+X]=Sea;
    {
        FCardAlphabet Main(Player.LanAtlas.Get(),64),More(Town.LifeGlyphs.Get(),32),Special(Town.PrecinctGlyphs.Get(),2);
        if(!Main.Ready())return;
        auto Line=[&](const FString& Str,int Y,int Size,int Limit,FColor Color)
        {
            int Length=0;
            for(TCHAR Ch:Str)Length+=Ch<128?59:100;
            Size=FMath::Min(Size,Limit*100/FMath::Max(Length,1));
            int X=30;
            for(TCHAR Ch:Str)
            {
                if(Ch!=TEXT(' '))
                {
                    if(const int* Letter=Town.Font.Find(Ch))Main.Letter(Page,Width,*Letter,X,Y,Size,Color);
                    else if(const int* Glyph=Town.LifeLetters.Find(Ch))More.Letter(Page,Width,*Glyph,X,Y,Size,Color);
                    else if(Ch==TEXT('鹭')||Ch==TEXT('溪'))Special.Letter(Page,Width,Ch==TEXT('鹭')?0:1,X,Y,Size,Color);
                }
                X+=Ch<128?Size*59/100:Size;
            }
        };
        Line(Town.World.Community.Name(Person),25,103,482,Ink);
        FString Number=FString::FromInt(IslandPhone::NumberValue(Person));
        Number.InsertAt(3,TEXT(' '));
        Line(Number,145,94,454,Sea);
        FString Place,Unit;
        const FString Home=Town.PhoneAddress(Person);
        if(!Home.Split(TEXT(" "),&Place,&Unit))Place=Home;
        Line(Place,301,53,505,Ink);
        Line(Unit,380,50,468,Ink);
    }
    UTexture2D* Face=FImageUtils::CreateTexture2DFromImage(Print);
    if(!Face)return;
    auto* PrintMaterial=UMaterialInstanceDynamic::Create(Surface,&Card);
    PrintMaterial->SetTextureParameterValue(TEXT("Albedo"),Face);
    PhoneModel::FGlass Label;
    Label.Points={{-.10,-1.68,-2.66},{-.10,4.32,-2.66},{-.10,4.32,2.66},{-.10,-1.68,2.66}};
    Label.UV={{0,1},{1,1},{1,0},{0,0}};
    Label.Triangles={0,1,2,0,2,3};
    Label.Draw(Card,1);
    Card.SetMaterial(1,PrintMaterial);
}
}
