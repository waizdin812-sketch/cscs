// Full screen cartography, in logical HUD pixels. Leave picking and routes in world space.
const Color Cyan(.075,.79,1), Ice(.68,.91,1), Quiet(.30,.52,.68), Ink(.003,.011,.026), Gold(1,.63,.12);
const bool Detail=MapRadius<80000;
const int Hover=HoverDoor();
const V Self=Project(Here);
Box(A.X-2,A.Y-2,1188,844,Color(.025,.12,.20));
Box(A.X,A.Y,1184,840,Color(.002,.008,.022));
V TL=Project({-102400,-102400}),BR=Project({307200,307200});
V L(FMath::Max(A.X,TL.X),FMath::Max(A.Y,TL.Y)),H(FMath::Min(B.X,BR.X),FMath::Min(B.Y,BR.Y));
if(P.LanChart&&H.X>L.X&&H.Y>L.Y)
{
    const Color MapTint=FMath::Lerp(Color(.058,.158,.33),Color(.19,.53,.89),float(FMath::Clamp((MapRadius-45000.)/120000.,0.,1.)));
    // Continue the deep water tone outside the square survey and mark the limit.
    if(L!=A||H!=B)
        C->K2_DrawTexture(P.LanChart,O+A*S,(B-A)*S,V(.001,.001),V(.0001,.0001),MapTint);
    C->K2_DrawTexture(P.LanChart,O+L*S,(H-L)*S,(L-TL)/(BR-TL),(H-L)/(BR-TL),MapTint);
}

// Batch the clipped geometry. No scene capture, including at maximum zoom.
using Ring=TArray<V,TInlineAllocator<12>>;
TArray<FCanvasUVTri> MeshTris;
MeshTris.Reserve(4096);
auto Fill=[&](Ring Points,Color Tint)
{
    for(int E=0;E<4&&Points.Num()>=3;++E)
    {
        int Axis=E%2;
        double Bound=(E<2?A:B)[Axis];
        Ring Out;
        V Prev=Points.Last();
        for(V Pt:Points)
        {
            bool PrevIn=E<2?Prev[Axis]>=Bound:Prev[Axis]<=Bound;
            bool PtIn=E<2?Pt[Axis]>=Bound:Pt[Axis]<=Bound;
            if(PrevIn!=PtIn)Out.Add(Prev+(Pt-Prev)*((Bound-Prev[Axis])/(Pt[Axis]-Prev[Axis])));
            if(PtIn)Out.Add(Pt);
            Prev=Pt;
        }
        Points=MoveTemp(Out);
    }
    for(int J=2;J<Points.Num();++J)
    {
        auto& T=MeshTris.AddDefaulted_GetRef();
        T.V0_Pos=O+Points[0]*S;T.V1_Pos=O+Points[J-1]*S;T.V2_Pos=O+Points[J]*S;
        T.V0_UV=T.V1_UV=T.V2_UV=V(1910,1910)/1920.;
        T.V0_Color=T.V1_Color=T.V2_Color=Tint;
    }
};
auto Stroke=[&](V From,V To,double Width,Color Tint)
{
    V D=(To-From).GetSafeNormal();
    V N=V(-D.Y,D.X)*(.5*Width);
    Fill({From+N,To+N,To-N,From-N},Tint);
};
auto Disc=[&](V At,double Radius,Color Tint)
{
    Ring Points;
    for(int J=0;J<12;++J)Points.Add(At+V(Radius,0).GetRotated(30.*J));
    Fill(MoveTemp(Points),Tint);
};
auto Flush=[&]()
{
    if(MeshTris.IsEmpty())return;
    FCanvasTriangleItem Item(V::ZeroVector,V::ZeroVector,V::ZeroVector,P.LanAtlas->GetResource());
    Item.TriangleList=MoveTemp(MeshTris);
    Item.BlendMode=SE_BLEND_Translucent;
    C->DrawItem(Item);
};
if(L!=A||H!=B)
{
    const Color Limit(.17,.58,.86,.28);
    for(double X:{TL.X,BR.X})if(X>A.X&&X<B.X)Stroke({X,L.Y},{X,H.Y},1.5,Limit);
    for(double Y:{TL.Y,BR.Y})if(Y>A.Y&&Y<B.Y)Stroke({L.X,Y},{H.X,Y},1.5,Limit);
}
const int Metres=MapRadius>100000?500:MapRadius>30000?100:MapRadius>9000?25:10;
double Grid=Metres*100*K;
V Start=Project(V::ZeroVector);
Start.X+=FMath::CeilToDouble((A.X-Start.X)/Grid)*Grid;
Start.Y+=FMath::CeilToDouble((A.Y-Start.Y)/Grid)*Grid;
const Color GridInk(.16,.54,.96,.078);
for(double X=Start.X;X<B.X;X+=Grid)Stroke({X,A.Y},{X,B.Y},1,GridInk);
for(double Y=Start.Y;Y<B.Y;Y+=Grid)Stroke({A.X,Y},{B.X,Y},1,GridInk);
if(Detail)for(double X=Start.X;X<B.X;X+=Grid)for(double Y=Start.Y;Y<B.Y;Y+=Grid)
{
    Stroke({X-3,Y},{X+3,Y},1,Color(.22,.63,.91,.26));
    Stroke({X,Y-3},{X,Y+3},1,Color(.22,.63,.91,.26));
}
// Terrain contours are at 10 m intervals, with heavier 50 m index lines.
const FBox2D Window(Origin-Half/K,Origin+Half/K);
const float DetailFade=FMath::Clamp(float((125000.-MapRadius)/85000.),0.f,1.f);
const Color LineTints[]={
    Color(.042,.62,.87,.52), Color(.046,.34,.62,.21),
    Color(.31,.69,1,.56), Color(.063,.46,.54,.21),Color(.08,.68,.63,.40)};
for(const auto& Run:Contours)
{
    if(!Run.Bounds.Intersect(Window))continue;
    if((Run.Kind==3||Run.Kind==1)&&MapRadius>95000)continue;
    if(Run.Kind==2&&MapRadius>105000)continue;
    Color Shade=LineTints[Run.Kind];
    Shade.A*=Run.Kind==0?.44f+.56f*DetailFade:DetailFade;
    V Prev=Project(Run.Path[0]);
    for(int I=1;I<Run.Path.Num();++I)
    {
        V Pt=Project(Run.Path[I]);
        if((Pt-Prev).SizeSquared()<5&&I!=Run.Path.Num()-1)continue;
        if(FMath::Max(Pt.X,Prev.X)>=A.X&&FMath::Min(Pt.X,Prev.X)<=B.X&&
           FMath::Max(Pt.Y,Prev.Y)>=A.Y&&FMath::Min(Pt.Y,Prev.Y)<=B.Y)
        {
            if(Run.Kind==0&&Detail)Stroke(Prev,Pt,5,Color(.01,.39,.75,.11));
            Stroke(Prev,Pt,Run.Kind==0?1.55:Run.Kind==2?1.25:1.,Shade);
        }
        Prev=Pt;
    }
}

if(Detail)
{
    TArray<const FMapBlock*> Visible;
    for(const auto& Block:Blocks)
    {
        V D=Project(Block.Center)-Mid;
        double Pad=Block.Radius*K+48;
        if(FMath::Abs(D.X)<Half.X+Pad&&FMath::Abs(D.Y)<Half.Y+Pad)Visible.Add(&Block);
    }
    Visible.Sort([](const FMapBlock& Left,const FMapBlock& Right){return Left.Center.Y<Right.Center.Y;});
    for(const auto* Block:Visible)
    {
        Ring Foot;
        for(V Pt:Block->Outline)Foot.Add(Project(Pt));
        double Depth=FMath::Clamp(FMath::Sqrt(FMath::Max(0.,double(Block->Height)))*K*36.,2.,29.);
        V Lift(Depth*.34,-Depth);
        const auto& Ind=Block->Indices;
        Color Edge(.13,.64,.94);
        for(int J=0;J<Ind.Num();J+=3)
        {
            V Drop(-Depth*.42,Depth*.49);
            Fill({Foot[Ind[J]]+Drop,Foot[Ind[J+1]]+Drop,Foot[Ind[J+2]]+Drop},Color(.001,.003,.011,.72));
        }
        for(int J=0;J<Foot.Num();++J)
        {
            V U=Foot[J],W=Foot[(J+1)%Foot.Num()];
            V Dir=(W-U).GetSafeNormal();
            Color Side=Dir.X<-.35?Color(.018,.088,.17):Color(.009,.04,.095);
            Fill({U,W,W+Lift,U+Lift},Side);
            for(double Z=2;Z<Depth;Z+=3.6)
                Stroke(U+Lift*(Z/Depth),W+Lift*(Z/Depth),1,Color(.07,.50,.91,.27));
            Stroke(U,U+Lift,1,Color(.18,.65,1,.42));
        }
        for(int J=0;J<Ind.Num();J+=3)
        {
            Color RoofColor=Color(.028,.119,.218);
            int Begin=MeshTris.Num();
            Fill({Foot[Ind[J]]+Lift,Foot[Ind[J+1]]+Lift,Foot[Ind[J+2]]+Lift},RoofColor);
            for(int Idx=Begin;Idx<MeshTris.Num();++Idx)
            {
                auto& Tri=MeshTris[Idx];
                auto Shade=[&](V Point)
                {
                    V Rel=((Point-O)/S-Project(Block->Center)-Lift)/FMath::Max(1.,Block->Radius*K);
                    float T=FMath::Clamp(.52-.38*Rel.Y-.30*Rel.X,.0,1.);
                    return Color(.009+.028*T,.041+.136*T,.105+.208*T);
                };
                Tri.V0_Color=Shade(Tri.V0_Pos);Tri.V1_Color=Shade(Tri.V1_Pos);Tri.V2_Color=Shade(Tri.V2_Pos);
            }
        }
        // Intersect fine parallel lines with the actual roof polygon.
        if(MapRadius<20000 && Block->Radius*K>24)
        {
            V Dir(.8660254,-.5), Normal(.5,.8660254);
            double Midline=(Project(Block->Center)+Lift)|Normal;
            double Radius=Block->Radius*K;
            for(double Row=Midline-Radius;Row<Midline+Radius;Row+=6)
            {
                TArray<double,TInlineAllocator<8>> Hits;
                V Prev=Foot.Last()+Lift;
                for(V Pt:Foot)
                {
                    Pt+=Lift;
                    double U=Prev|Normal,W=Pt|Normal;
                    if((U<Row)!=(W<Row))Hits.Add((Prev+(Pt-Prev)*((Row-U)/(W-U)))|Dir);
                    Prev=Pt;
                }
                Hits.Sort();
                for(int I=1;I<Hits.Num();I+=2)
                    Stroke(Normal*Row+Dir*Hits[I-1],Normal*Row+Dir*Hits[I],1,Color(.21,.7,1,.09));
            }
        }
        for(int J=0;J<Foot.Num();++J)
        {
            V U=Foot[J]+Lift,W=Foot[(J+1)%Foot.Num()]+Lift;
            V Dir=(W-U).GetSafeNormal();
            Stroke(U,W,5,Color(Edge.R,Edge.G,Edge.B,.13));
            Stroke(U,W,1.45,Edge);
            if(Depth>5)
            {
                V N(-Dir.Y,Dir.X);
                Stroke(U+N*4,W+N*4,1,Color(Edge.R,Edge.G,Edge.B,.34));
                if((W-U).Size()>15)Stroke(U,U+Dir*7,2.3,Ice);
            }
        }
    }
}
TArray<V> Ribbon;
if(Navigating&&Path.IsValidIndex(StepIndex)&&(Indoors?HasExit:!Steering.IsNearlyZero()))
{
    for(int Pass=0;Pass<3;++Pass)
    {
        double Width=Pass==0?16:Pass==1?8:4;
        Color Tint=Pass==0?Color(1,.47,.02,.22):Pass==1?Ink:Gold;
        V Last=Project(Indoors?ExitRoad:Here);
        for(int I=StepIndex;I<Path.Num();++I)
        {
            V Q=Project(Path[I]);
            if((Q-Last).Size()<2&&I+1<Path.Num())continue;
            if(FMath::Max(Q.X,Last.X)>=A.X-8&&FMath::Min(Q.X,Last.X)<=B.X+8&&
                FMath::Max(Q.Y,Last.Y)>=A.Y-8&&FMath::Min(Q.Y,Last.Y)<=B.Y+8)
            {
                if(Pass==2)
                {
                    int Parts=FMath::Clamp(FMath::CeilToInt((Q-Last).Size()/15),1,100);
                    for(int Pnt=0;Pnt<Parts;++Pnt)Ribbon.Add(Last+(Q-Last)*(double(Pnt)/Parts));
                }
                Stroke(Last,Q,Width,Tint);
                if(Pass)Disc(Q,Width*.5,Tint);
            }
            Last=Q;
        }
    }
}
Flush();
// Give the route and map controls first choice of screen space.
TArray<FBox2D> Occupied;
Occupied.Emplace(A,V(650,188));
Occupied.Emplace(V(96,912),V(158+Grid,982));
Occupied.Emplace(V(1040,921),B);
if(Inside(Self))Occupied.Emplace(Self-V(23,23),Self+V(23,23));
if(Navigating&&Inside(Project(Goal)))
    Occupied.Emplace(Project(Goal)-V(22,22),Project(Goal)+V(22,22));
// Reserve markers before placing any labels, including doors processed later.
TArray<int> LocalDoors;
for(int J=1;J<Doors.Num();++J)
{
    if(!VisibleDoor(J))continue;
    V Pt=Project(V(Doors[J]));
    if(!Inside(Pt,8))continue;
    V Pad=World.Exits.Contains(J)?V(13,13):V(5,5);
    Occupied.Emplace(Pt-Pad,Pt+Pad);
    LocalDoors.Add(J);
}
LocalDoors.Sort([&](int First,int Second)
{
    return (V(Doors[First])-Origin).SizeSquared()<(V(Doors[Second])-Origin).SizeSquared();
});
if(ChartTab==1)for(int J=0;J<10;++J)
{
    V Pt=Badge(J);
    Occupied.Emplace(Pt-V(21,21),Pt+V(21,21));
}
for(V Centre:{V(-46000,132200),V(283400,69200)})
{
    const V Pt=Project(Centre);
    if(Inside(Pt,12))Occupied.Emplace(Pt-V(12,12),Pt+V(12,12));
}
struct FChartLabel { V At,Corner; double Width; FString Name; Color Ink; };
TArray<FChartLabel> NamesOnMap;
auto LabelAt=[&](V At,FString Name,Color Accent)
{
    if(Name.IsEmpty())return;
    double Width=FMath::Min(224.,Name.Len()*20.+28);
    for(int Place=0;Place<16;++Place)
    {
        double DX=Place%2?-Width-22:22;
        double DY=(Place/2)%2?12:-45;
        if(Place>=4&&Place<8)DY+=DY>0?40:-40;
        if(Place>=8)
        {
            DX=Place%2?-Width-15:15;
            if(Place<10)DY=-16;
            else if(Place<12){DX=Place%2?-Width+10:-10;DY=-66;}
            else if(Place<14){DX=Place%2?-Width+10:-10;DY=34;}
            else {DX=-Width*.5;DY=Place%2?-84:51;}
        }
        V Corner=At+V(DX,DY);
        FBox2D Bounds(Corner-V(5,4),Corner+V(Width+5,37));
        if(!Inside(Bounds.Min,7)||!Inside(Bounds.Max,7))continue;
        if(Occupied.ContainsByPredicate([&](const FBox2D& Other){return Bounds.Intersect(Other);}))continue;
        if(Accent!=Gold&&Ribbon.ContainsByPredicate([&](V Pos){return Bounds.IsInside(Pos);}))continue;
        Occupied.Add(Bounds);
        NamesOnMap.Add(FChartLabel{At,Corner,Width,Name,Accent});
        return;
    }
};
// Reserve the three regional hubs before placing district and daily exit labels.
for(int HubDoor:{2380,2382,2384})
{
    if(!CoastPost(HubDoor)||(Navigating&&HubDoor==TargetDoor))continue;
    const V Pt=Project(V(Doors[HubDoor]));
    if(Inside(Pt,8))LabelAt(Pt,HubDoor==2380?FString(TEXT("西北军事基地")):MarkerName(HubDoor),Cyan);
}
// A district is the area nearest its precinct. Dispatch separately uses the road graph.
const FIslandPrecinct* CurrentDistrict=nullptr;
const Color PoliceBlue(.13,.57,1.);
for(const auto& Office:Stations)
{
    V Centre(Office.Center);
    if(!CurrentDistrict||(Here-Centre).SizeSquared()<(Here-V(CurrentDistrict->Center)).SizeSquared())
        CurrentDistrict=&Office;
    if(MapRadius>65000.)
    {
        Ring Cell={{-102400,-102400},{307200,-102400},{307200,307200},{-102400,307200}};
        for(const auto& Neighbor:Stations)
        {
            if(&Office==&Neighbor||!Cell.Num())continue;
            V Normal=V(Neighbor.Center)-Centre,Bisector=Centre+Normal*.5;
            Ring Out;
            V Prev=Cell.Last();
            for(V Point:Cell)
            {
                double U=(Prev-Bisector)|Normal,W=(Point-Bisector)|Normal;
                if((U<0)!=(W<0))Out.Add(Prev+(Point-Prev)*(U/(U-W)));
                if(W<0)Out.Add(Point);
                Prev=Point;
            }
            Cell=MoveTemp(Out);
        }
        for(int K2=0;K2<Cell.Num();++K2)
            Stroke(Project(Cell[K2]),Project(Cell[(K2+1)%Cell.Num()]),1.,Color(.32,.74,.93,.22));
    }
    V At=Project(V(Doors[Office.Door]));
    if(!Inside(At,12)||World.Exits.Contains(Office.Door)||(Navigating&&TargetDoor==Office.Door))continue;
    Disc(At,10,Ink);Disc(At,7,Office.Door==Hover?Gold:PoliceBlue);
    Fill({At+V(-4,-3),At+V(4,-3),At+V(3,2),At+V(0,5),At+V(-3,2)},White);
    FString Address,Title;Addresses[Office.Door].Split(TEXT(" "),&Address,&Title);
    LabelAt(At,MapRadius>65000.?Office.Name+TEXT("区"):Title,Ice);
}
// These are open-air destinations. Their centres remain walkable on the route grid.
for(int Site=0;Site<2;++Site)
{
    const V At=Project(Site?V(283400,69200):V(-46000,132200));
    if(!Inside(At,12))continue;
    const Color Rust(1,.39,.19);
    Disc(At,11,Ink);
    for(int J=0;J<4;++J)
        Stroke(At+V(0,-8).GetRotated(J*90.),At+V(0,-8).GetRotated((J+1)*90.),1.7,Rust);
    Disc(At,2.5,Rust);
    LabelAt(At,Site?TEXT("东岸窑场废墟"):TEXT("松鸦岭乱葬岗"),Rust);
}
if(Navigating&&Inside(Project(Goal)))
{
    V Dest=Project(Goal);
    for(int J=0;J<4;++J)
    {
        V U=V(1,0).GetRotated(J*90.);
        Stroke(Dest+U*14,Dest+U*24,2,Gold);
    }
    Disc(Dest,19,Color(1,.55,.04,.23));Disc(Dest,11,Gold);Disc(Dest,8,Ink);Disc(Dest,4,Gold);
    FString StreetName,Name;
    if(TargetDoor<0||CoastPost(TargetDoor))Name=MarkerName(TargetDoor);
    else if(TargetDoor>0&&Addresses.IsValidIndex(TargetDoor))Addresses[TargetDoor].Split(TEXT(" "),&StreetName,&Name);
    LabelAt(Dest,Name.IsEmpty()?FString(TEXT("自定义目的地")):Name,Gold);
}
for(int J:World.Exits)
{
    V Pt=Project(V(Marker(J)));
    if(!Inside(Pt,14))continue;
    Color Mint(.09,1,.63);
    Disc(Pt,12,Ink);
    for(int Side:{-1,1})
    {
        V End=Pt+V(Side*6,0);
        Stroke(End,Pt+V(0,-6),2,Mint);Stroke(End,Pt+V(0,6),2,Mint);
    }
    Occupied.Emplace(Pt-V(12,12),Pt+V(12,12));
    LabelAt(Pt,MarkerName(J),Mint);
}
for(int Pass=0;Pass<2;++Pass)
for(int I:LocalDoors)
{
    if(Stations.ContainsByPredicate([&](const auto& Place){return Place.Door==I;}))continue;
    V At=Project(V(Doors[I]));
    const bool Landmark=CoastPost(I)&&(I==2380||I==2382||I==2384);
    bool Important=Landmark||I==1||I==39||I==68||I==140||I==R.Destination;
    if(Important!=(Pass==0)||!Inside(At,8)||World.Exits.Contains(I)||(Navigating&&I==TargetDoor))continue;
    Color Tint=I==Hover?Gold:Important?Cyan:I>Built?Quiet:Ice;
    double Size=Important?5:Detail?3.:1.5;
    Disc(At,Size+2,Ink);Disc(At,Size,Tint);
    if(Important)Disc(At,2,Ink);
    if(Landmark||I==Hover||(!Important&&MapRadius>65000))continue;
    if(!Important&&MapRadius>30000&&NamesOnMap.Num()>=16)continue;
    FString StreetName,Name;
    if(!Addresses[I].Split(TEXT(" "),&StreetName,&Name))Name=MarkerName(I);
    if(Name.EndsWith(TEXT("无铭旧楼"))&&MapRadius>22000)continue;
    if(Name.Len()>8&&Name.Contains(TEXT("号")))
    {
        FString Left,Right;
        if(Name.Split(TEXT("号"),&Left,&Right)&&!Right.IsEmpty())
            Name=Right+FString::Printf(TEXT(" %03d"),I);
    }
    LabelAt(At,Name,Tint);
}
if(MapRadius>65000||LocalDoors.Num()<6)
{
    struct FLandmark {double X,Y;const TCHAR* Title;};
    const FLandmark Places[]={{320,157,TEXT("松岭山口")},{-153,1902,TEXT("灯笼巷")},{915,1988,TEXT("石堤码头")},{2640,2561,TEXT("邻里中心")},{1932,270,TEXT("中央车站")},{1074,-69,TEXT("海峡大桥")},{437,-519,TEXT("童梦乐园")}};
    for(auto& Place:Places)
    {
        V At=Project(V(Place.X,Place.Y)*100);
        if(!Inside(At,12))continue;
        Disc(At,9,Color(.08,.66,1,.26));Disc(At,4,Cyan);
        LabelAt(At,Place.Title,Ice);
    }
}
if(MapRadius<=78000.)
{
    struct FVillageLabel { double X,Y;const TCHAR* Title; };
    static const FVillageLabel Villages[]={
#include "VillageNames.inl"
    };
    for(const auto& Place:Villages)
    {
        V At=Project(V(Place.X,Place.Y)*100.);
        if(!Inside(At,15))continue;
        const Color Moss(.24,.91,.73);
        Disc(At,8,Ink);
        Stroke(At+V(-5,1),At+V(0,-4),1.6,Moss);
        Stroke(At+V(5,1),At+V(0,-4),1.6,Moss);
        Stroke(At+V(-3,3),At+V(3,3),1.6,Moss);
        LabelAt(At,Place.Title,Moss);
    }
}
for(const auto& Label:NamesOnMap)
{
    V Q=Label.Corner;
    double W=Label.Width;
    Color Tint=Label.Ink;
    V End=Q+V(FMath::Clamp(Label.At.X-Q.X,0.,W),FMath::Clamp(Label.At.Y-Q.Y,0.,33.));
    Stroke(Label.At,End,1.25,Color(Tint.R,Tint.G,Tint.B,.75));
    Fill({Q,Q+V(W-8,0),Q+V(W,8),Q+V(W,33),Q+V(0,33)},Color(.002,.01,.024,.92));
    Stroke(Q,Q+V(0,33),2,Tint);
    Stroke(Q+V(W-8,0),Q+V(W,8),1.4,Tint);
}
if(Inside(Self,14))
{
    V F=V(P.GetControlRotation().Vector()).GetSafeNormal(),Side(-F.Y,F.X);
    Fill({Self,Self+F*52+Side*27,Self+F*52-Side*27},Color(.12,.77,1,.17));
    Disc(Self,19,Color(.06,.84,1,.29));Disc(Self,14,Ink);
    Fill({Self+F*13,Self-F*9+Side*9,Self-F*5},White);
    Fill({Self+F*13,Self-F*5,Self-F*9-Side*9},Cyan);
}
Flush();
for(const auto& Label:NamesOnMap)Text(Label.Name,Label.Corner.X+13,Label.Corner.Y+6,20,Label.Ink,Label.Width-22);

// Instrument strip and scale.
Box(105,925,Grid+38,48,Ink);
Box(122,961,Grid,2,Cyan);
for(int J=0;J<=4;++J)Box(122+Grid*J/4,955,1.5,8,Ice);
Text(Num(Metres)+TEXT(" m"),120,931,19,Ice);
Box(1055,937,205,34,Ink);
Text(FString::Printf(TEXT("X %04d   Y %04d"),int(Origin.X/100),int(Origin.Y/100)),1066,944,19,Cyan,184);
if(CurrentDistrict)
{
    Box(814,937,236,34,Ink);
    Text(TEXT("所在区域   ")+CurrentDistrict->Name+TEXT("区"),828,943,20,Ice,210);
}
Box(102,154,40,48,Ink);Text(TEXT("N"),116,157,19,White);
Line({112,194},{122,179},2,Cyan);Line({122,179},{132,194},2,Cyan);
for(int J=0;J<4;++J)
{
    V Q(J%2?B.X:A.X,J>=2?B.Y:A.Y);
    Line(Q,Q+V(J%2?-24:24,0),2,Cyan);Line(Q,Q+V(0,J>=2?-24:24),2,Cyan);
}
if(Hover&&Inside(Mouse))
{
    double X=FMath::Min(Mouse.X+15,B.X-431),Y=FMath::Max(Mouse.Y-65,A.Y+66);
    Box(X,Y,426,54,Ink);Box(X,Y,4,54,Gold);Text(MarkerName(Hover),X+12,Y+12,24,Gold,400);
}
const TCHAR* Tabs121[]={TEXT("地点索引"),TEXT("新手任务"),TEXT("我的委托")};
for(int J=0;J<3;++J)
{
    int X=146+164*J;
    bool On=ChartTab==J;
    // Leave the northwest base marker clear at full-island zoom.
    Box(X,152,160,32,On?Color(.018,.145,.245):Lan::In(Mouse,X,152,160,32)?High:Ink);
    Box(X,182,160,2,On?Cyan:Rule);
    Text(Tabs121[J],X+36,155,22,On?White:Grey);
}
