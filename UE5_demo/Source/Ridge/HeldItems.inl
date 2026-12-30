// Props are owner-only render components. Ground and inventory objects keep
// their original transforms, materials, identity and gameplay lifetime.
namespace RidgeHands
{
using ECue=IslandActions::EHands;
constexpr int Ticket=-2,Lamp=-3,Roll=-4,Pad=-5,Pen=-6,Notebook=-7;
constexpr int Buckle=-8,ShortBox=-9,LongBox=-10;
constexpr int WaterBottle=614,Ratchet=203;

int Model(ECue Cue,int Item)
{
    switch(Cue)
    {
    case ECue::Card:return Ticket;
    case ECue::Light:return Lamp;
    case ECue::Treat:return Pad;
    case ECue::Wrap:return Roll;
    case ECue::Sign:return Pen;
    case ECue::Mend:return Item>=13&&Item<=15?Buckle:Ratchet;
    case ECue::Unfasten:return Buckle;
    case ECue::Adjust:return Item==7?ShortBox:Item==8?LongBox:Buckle;
    case ECue::Search: case ECue::Take: case ECue::Give: case ECue::Present: case ECue::Stow:
    case ECue::Drink: case ECue::Eat:return Item;
    default:return INDEX_NONE;
    }
}

void ModelMesh(UProceduralMeshComponent& Mesh,int Kind)
{
    Mesh.ClearAllMeshSections();
    Mesh.EmptyOverrideMaterials();
    if(Kind>=0&&FLanwan::ScannedMesh(&Mesh,Kind))return;
    const FColor Paper(232,232,220),Cloth(229,220,201),Ink(15,37,49),Blue(21,137,148),Edge(146,170,176);
    RidgeDrive::FShape Prop;
    switch(Kind)
    {
    case Ticket:
        Prop.Block({0,0,0},{.06,4.5,2.8},Paper);
        Prop.Block({-.067,-3.15,0},{.008,1.35,2.79},Ink);
        Prop.Block({-.069,-1.77,0},{.009,.065,2.79},Blue);
        Prop.Block({-.073,-3.15,-.12},{.012,.56,.56},Blue,FRotator(0,0,45).Quaternion());
        Prop.Block({-.09,-3.15,.2},{.01,.46,.46},Cloth,FRotator(0,0,45).Quaternion());
        Prop.Block({-.073,.30,1.38},{.008,1.36,.18},Ink);
        Prop.Block({-.073,.05,.79},{.008,1.11,.05},Blue);
        for(int K=0;K<3;++K)Prop.Block({-.073,.87,.12-.44*K},{.008,1.94-.16*K,.053},Ink);
        break;
    case Lamp:
        Prop.Lathe(-7,0,-7,2.1,Ink);
        Prop.Lathe(-7,2.1,-6.5,2.24,Edge);
        Prop.Lathe(-6.5,2.24,4,2.24,Ink);
        Prop.Lathe(4,2.24,6,3.38,Edge);
        Prop.Lathe(6,3.38,9,3.38,Ink);
        Prop.Lathe(9,3.38,9,2.98,Edge);
        Prop.Lathe(9,2.98,8.8,0,Paper);
        Prop.Block({2,0,2.24},{.78,.68,.18},Blue);
        break;
    case Roll: case Pad:
        // A folded pad, with soft bevels and an exposed strip of tape.
        for(int Sheet=0;Sheet<4;++Sheet)
        {
            const double Shift=.035*(Sheet%2);
            Prop.Block({0,Shift,-.51+.34*Sheet},{2.83-Shift,2.60+Shift,.174},Sheet%2?Paper:Cloth,
                FRotator(0,Sheet%2?2.:-1.,0).Quaternion());
        }
        Prop.Block({0,0,.687},{2.76,2.55,.065},Paper);
        if(Kind==Pad)
        {
            Prop.Block({-.55,.18,.76},{.30,1.04,.018},Blue);
            Prop.Block({-.55,.18,.76},{1.04,.30,.019},Blue);
        }
        else Prop.Block({-1.92,0,.76},{.17,2.53,.01},Edge);
        break;
    case Pen:
        Prop.Lathe(-6,.02,-4,.38,Edge);
        Prop.Lathe(-4,.38,-1,.38,Ink);
        Prop.Lathe(-1,.39,6.7,.39,Blue);
        Prop.Lathe(6.7,.39,7,.38,Edge);
        Prop.Lathe(7,.38,7,0,Blue);
        Prop.Block({5,0,.4},{2,.075,.065},Edge);
        break;
    default:
        // Missing scan: a sealed parcel, never a duplicate equipped weapon.
        Prop.Block({0,0,0},{6,8,5},FColor(147,105,64));
        Prop.Block({0,0,0},{6.05,1.2,5.05},Cloth);
        break;
    }
    Prop.Finish(Mesh,LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Cape/M_Graphite.M_Graphite")));
}

struct FLoad
{
    FVector Center=FVector::ZeroVector,Half=FVector::ZeroVector;
    FVector HandPoint=FVector::ZeroVector;
    FQuat Align=FQuat::Identity;
    double Scale=1,Radius=0;
    bool Two=false,Round=false,Flat=false,Palm=false,Stem=false,Handle=false,Shown=false,Extra=false;
    // Heights and cross sections measured on the upright scans, before
    // scaling. Wide heads and offset handles need a grip separate from the
    // centre of their bounding box. Use the same finger solver as for cans.
    void FitHandle(int Kind)
    {
        auto Fit=[&](FVector Point,double Width,bool Reverse=false,FVector Slope=FVector::UpVector)
        {
            const FVector Axis(Slope.X,-Slope.Y,Slope.Z);
            const FQuat Flip=Reverse?FRotator(180,0,0).Quaternion():FQuat::Identity;
            const FQuat Turn=Flip*FQuat::FindBetweenNormals(Axis.GetSafeNormal(),FVector::UpVector);
            Align=Turn*Align;
            const FVector Mirror(1,-1,1);
            HandPoint=Turn.RotateVector(Point*Mirror)*Mirror*Scale;
            Radius=FMath::Clamp(Width*Scale,1.08,3.35);
            Handle=true;
            Stem=false;
        };
        switch(Kind)
        {
        case 25: Fit({0,0,-9.1},1.10);break;                    // knife
        case 142:Fit({0,0,8.4},2.15,true);break;                // adjustable wrench
        case 167:Fit({.49,.53,4.6},2.08,true,{.145,.16,1});break;
        case 186:Fit({0,0,12.4},1.08,true);break;
        case 190:Fit({0,0,-5.0},2.65);break;
        case 197:Fit({0,0,5.6},1.12,true);break;
        case 200:Fit({0,1.96,9.9},1.49,true);break;
        case Ratchet:Fit({-1.2,0,-7.8},1.35);break;
        case 205:Fit({0,0,-1.3},1.24);break;
        case 208:Fit({0,-2.43,9.8},2.64,true);break;
        case 220:Fit({0,0,-8.3},1.08);break;                    // wooden mallet
        case 328:Fit({.27,-.2,4.3},1.15,true);break;
        case 332:Fit({0,-1.13,-10.4},1.35);break;
        case 348:Fit({0,0,-7.3},1.34);break;
        case 396:Fit({0,0,5.9},3.29,true);break;
        case 471:Fit({0,0,-5.1},2.14);break;                   // microphone
        case 710:Fit({0,0,-2.0},1.72);break;
        case 723:Fit({0,0,1.6},1.2,true);break;
        case 743:Fit({0,0,-2.4},1.61);break;
        case 813:Fit({0,0,2.3},2.0,true);break;
        default:break;
        }
    }
    FLoad(UProceduralMeshComponent* Mesh,int Kind,ECue Cue)
    {
        if(!Mesh||Kind==INDEX_NONE)return;
        const auto* Section=Mesh->GetProcMeshSection(0);
        if(!Section)return;
        const FBox& Bounds=Section->SectionLocalBox;
        Center=Bounds.GetCenter();Half=Bounds.GetExtent();
        if(Kind<0)return;

        // Most scans are stored standing. Turn elongated tools up along their
        // longest axis. Present flat trays and heavy objects across both palms.
        const bool Drink=Cue==ECue::Drink;
        const double Max=FMath::Max(.1,Half.GetMax());
        const double Mid=Half.X+Half.Y+Half.Z-Max-Half.GetMin();
        const double Min=Half.GetMin();
        const bool Tool=Max>Mid*2.34&&Mid<=5.8&&Max>5.;
        Flat=!Drink&&!Tool&&Min<=1.42&&Mid>=2.88&&Max<=8.7;
        Palm=!Drink&&!Flat&&!Tool&&((Max<=5.2&&Min<1.74)||Mid<2.);
        Two=!Drink&&!Tool&&!Flat&&!Palm&&(Max>8.8||Mid>5.15||(Half.Z<Min+.01&&Mid>4.7));
        if(Flat||Palm)
        {
            if(Min==Half.Y)
            {
                Align=FRotator(0,90,0).Quaternion();Swap(Half.X,Half.Y);
            }
            else if(Min==Half.Z)
            {
                Align=FRotator(90,0,0).Quaternion();Swap(Half.X,Half.Z);
            }
            if(Half.Z>Half.Y)
            {
                Align=FRotator(0,0,90).Quaternion()*Align;Swap(Half.Y,Half.Z);
            }
            if(Palm)
            {
                Align=FRotator(90,0,0).Quaternion()*Align;Swap(Half.X,Half.Z);
            }
        }
        else if(Two)
        {
            if(Half.X>Half.Y*1.08)
            {
                Align=FRotator(0,90,0).Quaternion();Swap(Half.X,Half.Y);
            }
            Scale=FMath::Min(1.,FMath::Min(12.2/Half.Y,FMath::Min(9.45/Half.Z,10.4/Half.X)));
        }
        else
        {
            if(Tool&&Max==Half.X){Align=FRotator(90,0,0).Quaternion();Swap(Half.Z,Half.X);}
            else if(Tool&&Max==Half.Y){Align=FRotator(0,0,-90).Quaternion();Swap(Half.Z,Half.Y);}
            const double Width=FMath::Max(.2,(Half.X+Half.Y)*.5);
            Scale=FMath::Min(1.,FMath::Min(3.35/Width,19./Half.Z));
            Round=!Drink&&!Tool&&Half.Z<Width*1.42;
            Stem=Tool&&Width*Scale<1.;
            Radius=FMath::Clamp(Width*Scale*(Round?.94:1.),Round?2.15:1.08,Round?3.15:3.35);
            if(Tool&&!Drink)FitHandle(Kind);
        }
        Half*=Scale;
        if(!Handle)HandPoint.Z=Round?-.68:-FMath::Clamp(Half.Z*.24,0.,FMath::Max(0.,Half.Z-3.5));
    }
    // The source hand component has negative Y scale. The prop is a normal
    // unmirrored mesh, including its label. Reflect its motion only.
    void Attach(UProceduralMeshComponent& Mesh,const FVector& At,const FQuat& Q)
    {
        const FQuat Rotation=FQuat(-Q.X,Q.Y,-Q.Z,Q.W)*Align;
        Mesh.SetRelativeTransform(FTransform(Rotation,FVector(At.X,-At.Y,At.Z)-
            Rotation.RotateVector(Center*Scale),FVector(Scale)));
        Shown=true;
    }
    void Detail(UProceduralMeshComponent& Mesh,const FVector& At,const FQuat& Q,FVector Size=FVector(1))
    {
        Mesh.SetRelativeTransform(FTransform(FQuat(-Q.X,Q.Y,-Q.Z,Q.W),FVector(At.X,-At.Y,At.Z),Size));
        Extra=true;
    }
};
}
