// Full screen cartography, in logical HUD pixels. Leave picking and routes in world space.
const Color Cyan(.075,.79,1), Ice(.68,.91,1), Quiet(.30,.52,.68), Ink(.003,.011,.026), Gold(1,.63,.12);
const bool Detail=MapRadius<80000;
const bool Expanded=AtlasRadius>204800.&&P.Island.IsValid()&&P.Island->FiveRelief;
const bool Overview=Expanded&&MapRadius>263000.;
const bool MapFronts=ChartWeather&&Expanded;
const int Hover=HoverDoor();
const V Self=Project(Here);
Box(A.X-2,A.Y-2,1284,1084,Color(.025,.12,.20));
Box(A.X,A.Y,1280,1080,Color(.002,.008,.022));
const double RadiusOfSurvey=Expanded?AtlasRadius:204800.;
V TL=Project(V(102400.-RadiusOfSurvey)),BR=Project(V(102400.+RadiusOfSurvey));
V L(FMath::Max(A.X,TL.X),FMath::Max(A.Y,TL.Y)),H(FMath::Min(B.X,BR.X),FMath::Min(B.Y,BR.Y));
if(Expanded&&H.X>L.X&&H.Y>L.Y)
{
    // The same relief, north and light direction cover all five regions.
    auto* Paper=P.Island->FiveRelief.Get();
    const Color PaperTint=FMath::Lerp(Color(.39,.48,.58),Color(.88,.94,1.),float(FMath::Clamp((MapRadius-30000.)/165000.,0.,1.)));
    if(L!=A||H!=B)
        C->K2_DrawTexture(Paper,O+A*S,(B-A)*S,V(.001,.001),V(.0001,.0001),PaperTint);
    C->K2_DrawTexture(Paper,O+L*S,(H-L)*S,(L-TL)/(BR-TL),(H-L)/(BR-TL),PaperTint);
    if(MapRadius<=32000.)
    {
        // Keep road geometry in exactly the same datum as the M cursor.
        const float ZoomAlpha=float(FMath::Clamp((32000.-MapRadius)/9000.,0.,1.));
        for(const auto& Sheet:Tiles)
        {
            if(Sheet.Key<64||!Sheet.Value.Get())continue;
            const V WorldCorner=ChartTileOrigin(Sheet.Key);
            const V SheetMin=Project(WorldCorner),SheetMax=Project(WorldCorner+V(51200.,51200.));
            const V FromUV(FMath::Max(A.X,SheetMin.X),FMath::Max(A.Y,SheetMin.Y));
            const V ToUV(FMath::Min(B.X,SheetMax.X),FMath::Min(B.Y,SheetMax.Y));
            if(FromUV.X>=ToUV.X||FromUV.Y>=ToUV.Y)continue;
            C->K2_DrawTexture(Sheet.Value.Get(),O+FromUV*S,(ToUV-FromUV)*S,
                (FromUV-SheetMin)/(SheetMax-SheetMin),(ToUV-FromUV)/(SheetMax-SheetMin),Color(.84,.92,1.,ZoomAlpha),BLEND_Translucent);
        }
    }
}
else if(P.LanChart&&H.X>L.X&&H.Y>L.Y)
{
    const Color MapTint=FMath::Lerp(Color(.058,.158,.33),Color(.19,.53,.89),float(FMath::Clamp((MapRadius-45000.)/120000.,0.,1.)));
    // Continue the deep water tone outside the square survey and mark the limit.
    if(L!=A||H!=B)
        C->K2_DrawTexture(P.LanChart,O+A*S,(B-A)*S,V(.001,.001),V(.0001,.0001),MapTint);
    C->K2_DrawTexture(P.LanChart,O+L*S,(H-L)*S,(L-TL)/(BR-TL),(H-L)/(BR-TL),MapTint);
    if(P.Island.IsValid()&&P.Island->CoastalRelief)
        C->K2_DrawTexture(P.Island->CoastalRelief,O+L*S,(H-L)*S,(L-TL)/(BR-TL),(H-L)/(BR-TL),MapTint,BLEND_Translucent);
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
auto Stroke=[&](V LineStart,V LineEnd,double Width,Color Tint)
{
    V D=(LineEnd-LineStart).GetSafeNormal();
    V N=V(-D.Y,D.X)*(.5*Width);
    Fill({LineStart+N,LineEnd+N,LineEnd-N,LineStart-N},Tint);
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
const int Metres=MapRadius>250000?1000:MapRadius>100000?500:MapRadius>30000?100:MapRadius>9000?25:10;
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
// Compatibility fallback for the old, platform-only survey.
if(CoastPost(2382)&&!(P.Island.IsValid()&&P.Island->CoastalRelief))
{
    const Color Concrete(.018,.105,.137),Asphalt(.008,.042,.071),Paint(.24,.59,.66);
    auto Deck=[&](double X,double Y,double W,double Depth,Color Shade)
    {
        const V Q=Project(V(X,Y)*100.),U(W*100*K,0),T(0,Depth*100*K);
        if(Q.X>B.X||Q.Y>B.Y||Q.X+U.X<A.X||Q.Y+T.Y<A.Y)return;
        Fill({Q,Q+U,Q+U+T,Q+T},Shade);
        Stroke(Q,Q+U,1,Paint);Stroke(Q+U,Q+U+T,1,Paint);
        Stroke(Q+U+T,Q+T,1,Paint);Stroke(Q+T,Q,1,Paint);
    };
    Deck(-845,-920,330,250,Concrete);
    Deck(-685.5,-790,11,120,Asphalt);
    Deck(-699,-807,38,24,Paint);
    Deck(-819.5,-828,89,54,Asphalt);
    Deck(-813.5,-881.5,83,49,Asphalt);
    Deck(-810.5,-701.5,65,23,Paint);
    for(double Y:{-803.,-745.})Deck(-614,Y,62,20,Paint);
    Deck(1323,-719,214,98,Concrete);
    Deck(1364,-688,132,36,Paint);
    Deck(1270,-810,320,92,Concrete);
    Deck(1418,-862,24,52,Asphalt);
    Deck(830,-908,1200,46,Asphalt);
    for(int Stripe=0;Stripe<24;++Stripe)
    {
        const double X=842.5+50*Stripe;
        Stroke(Project(V(X,-885)*100.),Project(V(X+25,-885)*100.),1.5,Ice);
    }
}
// Terrain contours are at 10 m intervals, with heavier 50 m index lines.
const FBox2D Window(Origin-Half/K,Origin+Half/K);
const float DetailFade=FMath::Clamp(float((125000.-MapRadius)/85000.),0.f,1.f);
const Color LineTints[]={
    Color(.042,.62,.87,.52), Color(.046,.34,.62,.21),
    Color(.31,.69,1,.56), Color(.063,.46,.54,.21),Color(.08,.68,.63,.40)};
if(!Overview)for(const auto& Run:Contours)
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
// Simplify the line in projected space. Always close the final seam even
// when its remaining segment is shorter than the normal screen tolerance.
const Color MetroInk(.034,.827,.628);
const Color MotorInk(.908,.398,.097),CoachInk(.384,.628,1.);
const Color IslandRoadInk(.775,.596,.289);
auto RouteOnChart=[&](const auto& Nodes,auto XY,Color Pigment,double Breadth)
{
    if(Nodes.Num()<2)return;
    V StartPos=Project(XY(Nodes[0])*100.);
    for(int32 J=1;J<Nodes.Num();++J)
    {
        const V EndPos=Project(XY(Nodes[J])*100.);
        if((EndPos-StartPos).SizeSquared()<36.&&J+1<Nodes.Num())continue;
        if(FMath::Max(StartPos.X,EndPos.X)>=A.X&&FMath::Min(StartPos.X,EndPos.X)<=B.X&&
            FMath::Max(StartPos.Y,EndPos.Y)>=A.Y&&FMath::Min(StartPos.Y,EndPos.Y)<=B.Y)
        {
            Stroke(StartPos,EndPos,Breadth+2.5,Ink);
            Stroke(StartPos,EndPos,Breadth,Pigment);
        }
        StartPos=EndPos;
    }
};
if(!Overview&&Streets.IsValid())
{
    RouteOnChart(Streets->Circuit,[](const V& Position){return Position;},IslandRoadInk,Detail?2.4:1.45);
    RouteOnChart(Streets->Line,[](const auto& Sample){return V(Sample.Center);},MotorInk,2.8);
    if(Detail)for(const auto& SlipRoad:Streets->Branches)
        RouteOnChart(SlipRoad,[](const V& Position){return Position;},MotorInk,1.4);
}
if(!Overview&&P.Island.IsValid()&&P.Island->Metro.Operational())
{
    auto AtRail=[](const FVector& Node){return V(Node);};
    RouteOnChart(P.Island->BusLine.Rail,AtRail,CoachInk,2.4);
    RouteOnChart(P.Island->Metro.Rail,AtRail,MetroInk,3.3);
}
// A broken line separates the actual sky route from navigable streets
// and the rails. Follow a single leg so the return does not double it.
const Color WingInk(.921,.788,.384);
if(!Overview&&P.Island.IsValid()&&P.Island->Flight.Operational())
{
    const auto& Journey=P.Island->Flight;
    V PreviousMark=Project(V(Journey.Samples[0].At));
    double AlongLine=0.;
    for(int32 I=3;I<Journey.Samples.Num()/2;I+=3)
    {
        const V EndMark=Project(V(Journey.Samples[I].At));
        const V Span=EndMark-PreviousMark;
        const double Distance=Span.Size();
        if(Distance<1.27)continue;
        if(FMath::Max(PreviousMark.X,EndMark.X)>=A.X&&FMath::Min(PreviousMark.X,EndMark.X)<=B.X&&
           FMath::Max(PreviousMark.Y,EndMark.Y)>=A.Y&&FMath::Min(PreviousMark.Y,EndMark.Y)<=B.Y)
        {
            for(double CursorAt=-AlongLine;CursorAt<Distance;CursorAt+=15.)
            {
                const double Until=FMath::Min(Distance,CursorAt+8.8);
                if(Until<=0.)continue;
                const V Left=PreviousMark+Span*(FMath::Max(CursorAt,0.)/Distance);
                const V Right=PreviousMark+Span*(Until/Distance);
                Stroke(Left,Right,3.1,Ink);Stroke(Left,Right,1.66,WingInk);
            }
        }
        AlongLine=FMath::Fmod(AlongLine+Distance,15.);
        PreviousMark=EndMark;
    }
}
#include "ChartCrossings.inl"
TArray<V> Ribbon;
if(Navigating&&Path.IsValidIndex(StepIndex)&&(Indoors?HasExit:EmbarkLine>=0||!Steering.IsNearlyZero()))
{
    for(int Pass=0;Pass<3;++Pass)
    {
        double Width=Pass==0?16:Pass==1?8:4;
        Color Tint=Pass==0?Color(1,.47,.02,.22):Pass==1?Ink:Gold;
        V Last=Project(Indoors?ExitRoad:Here);
        auto DrawStep=[&](V Q,bool Final)
        {
            if((Q-Last).Size()<2&&!Final)return;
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
        };
        V AtQuay=Indoors?ExitRoad:Here;
        for(int I=StepIndex;I<Path.Num();++I)
        {
            if(Expanded&&(Path[I]-AtQuay).SizeSquared()>2500.*2500.)
            {
                const int32 Via=Isles::Sailing(AtQuay,Path[I]);
                if(Via>=0)
                {
                    const auto& Ship=Isles::Boats[Via];
                    const bool Reverse=(AtQuay-V(Isles::Ports[Ship.To].Deck)*100.).Size()<700.;
                    for(int32 J=0;J<Ship.Channel.Num();++J)
                        DrawStep(Project(Ship.Channel[Reverse?Ship.Channel.Num()-1-J:J]*100.),false);
                }
            }
            DrawStep(Project(Path[I]),I+1==Path.Num());
            AtQuay=Path[I];
        }
    }
}
Flush();
// Give the route and map controls first choice of screen space.
TArray<FBox2D> Occupied;
Occupied.Emplace(A,V(576.,72));
if(Expanded)Occupied.Emplace(V(1099.,14.),V(1260.,70.));
Occupied.Emplace(V(10,1000),V(74+Grid,1080));
Occupied.Emplace(V(790,1006),B);
if(Inside(Self))Occupied.Emplace(Self-V(26,26),Self+V(26,26));
for(int ExitKey:World.Exits)
{
    const V ExitPos=Project(V(Marker(ExitKey)));
    Occupied.Emplace(ExitPos-V(30,17),ExitPos+V(30,17));
}
if(Navigating&&Inside(Project(Goal)))
    Occupied.Emplace(Project(Goal)-V(22,22),Project(Goal)+V(22,22));
// Reserve markers before placing any labels, including doors processed later.
TArray<int> LocalDoors;
if(!Overview)for(int J=1;J<Doors.Num();++J)
{
    if(!VisibleDoor(J))continue;
    if(Expanded&&J>=DistrictStart&&(J<DistrictStart+P.Island->Shores.Wards.Num()+int32(UE_ARRAY_COUNT(Isles::Ports))||MapRadius>68000.))continue;
    if(Expanded&&MapRadius>112000.&&J!=R.Destination&&J!=TargetDoor&&J!=Hover)continue;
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
struct FChartLabel { V At,Corner; double Width; FString Name; Color Ink; bool District; };
TArray<FChartLabel> NamesOnMap;
auto LabelAt=[&](V At,FString Name,Color Accent,bool District=false)
{
    if(Name.IsEmpty())return;
    if(NamesOnMap.ContainsByPredicate([&](const FChartLabel& Other){return Other.Name==Name&&(Other.At-At).SizeSquared()<4900.;}))return;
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
        NamesOnMap.Add(FChartLabel{At,Corner,Width,Name,Accent,District});
        return;
    }
};
#include "ChartRegions.inl"
if(!Overview&&P.Island.IsValid()&&P.Island->Flight.Operational())
{
    const auto& Timetable=P.Island->Flight;
    const double CurrentSecond=World.Time/24.;
    const auto Aircraft=Timetable.Sample(CurrentSecond);
    const V CentrePoint=Project(V(Aircraft.At));
    if(Inside(CentrePoint,17))
    {
        const V Forward=V(1.,0.).GetRotated(Aircraft.Attitude.Yaw);
        const V Wing=V(-Forward.Y,Forward.X);
        Disc(CentrePoint,13.81,Ink);
        Stroke(CentrePoint-Forward*10.,CentrePoint+Forward*10.,3.,WingInk);
        for(int32 Side:{-1,1})
        {
            Stroke(CentrePoint+Forward*3.,CentrePoint-Forward*2.+Wing*(10.*Side),2.75,WingInk);
            Stroke(CentrePoint-Forward*7.,CentrePoint-Forward*9.+Wing*(4.*Side),1.85,WingInk);
        }
        Occupied.Emplace(CentrePoint-V(15,15),CentrePoint+V(15,15));
        if(Detail||Aircraft.Stage>0)
            LabelAt(CentrePoint,FString::Printf(TEXT("LC 16%d  %s"),Aircraft.Leg+1,Aircraft.Leg?TEXT("往北湾"):TEXT("往西汀")),WingInk);
    }
    for(int32 Gate=0;Gate<2;++Gate)
    {
        const V Pt=Project(V(Timetable.Gates[Gate].Feet));
        if(!Inside(Pt,9.))continue;
        Disc(Pt,7.2,Ink);Disc(Pt,5.3,WingInk);Disc(Pt,2.74,Ink);
        Occupied.Emplace(Pt-V(9,9),Pt+V(9,9));
        FString GateText=Gate?TEXT("西汀 W1"):TEXT("北湾 A5");
        if(Detail)
        {
            const bool Ready=Aircraft.Leg==Gate&&Aircraft.Door>.988&&Aircraft.Seconds<Timetable.Gates[Gate].Dwell-7.84;
            const double Remaining=CoastRail::Wrap(Gate*CoastAir::FSchedule::Period+3.12-CurrentSecond,2.*CoastAir::FSchedule::Period);
            GateText+=Ready?FString(TEXT(" 登机")):FString::Printf(TEXT(" %d秒"),FMath::CeilToInt32(Remaining));
        }
        LabelAt(Pt,GateText,WingInk);
    }
}
// Reserve regional transfers before placing district and daily exit labels.
if(!Overview&&P.Island.IsValid())for(const auto& Stop:P.Island->Metro.Stops)
{
    const V Pt=Project(V(Stop.Lift.At)*100.);
    if(Stop.Interchange()&&Detail)
    {
        const V Secondary=Project(V(Stop.SecondLift.At)*100.);
        if(Inside(Secondary,11))
        {
            if(Inside(Pt,11))Stroke(Pt,Secondary,1.6,MetroInk);
            Disc(Secondary,7.2,Ink);Disc(Secondary,4.3,MetroInk);
            Occupied.Emplace(Secondary-V(8,8),Secondary+V(8,8));
            LabelAt(Secondary,TEXT("B  ")+Stop.SecondExit,MetroInk);
        }
    }
    if(!Inside(Pt,11))continue;
    Disc(Pt,8.5,Ink);Disc(Pt,6.3,MetroInk);Disc(Pt,3.,Ink);
    Occupied.Emplace(Pt-V(9,9),Pt+V(9,9));
    LabelAt(Pt,Stop.Title,MetroInk);
}
if(P.Island.IsValid()&&Detail)for(const auto& Stop:P.Island->BusLine.Stops)
{
    const V Pt=Project(V(Stop.Lift.At)*100.);
    if(!Inside(Pt,9))continue;
    Disc(Pt,6.3,Ink);Disc(Pt,4.6,CoachInk);
    if(Stop.Lift.Along.X>0.)LabelAt(Pt,TEXT("B1  ")+Stop.Title,CoachInk);
}
if(Streets.IsValid()&&Detail&&!Streets->Circuit.IsEmpty())
    for(int32 J=0;J<Streets->Circuit.Num()-1;J+=FMath::Max(1,Streets->Circuit.Num()/9))
    {
        const V Pt=Project(Streets->Circuit[J]*100.);
        if(Inside(Pt,11))LabelAt(Pt,TEXT("G2  环岛公路"),IslandRoadInk);
    }
if(Streets.IsValid()&&Detail)for(int32 J:{88,393,621})
    if(Streets->Line.IsValidIndex(J))
    {
        const V Pt=Project(V(Streets->Line[J].Center)*100.);
        if(Inside(Pt,11))LabelAt(Pt,TEXT("S1  环湾高速"),MotorInk);
    }
if(!Overview)for(int HubDoor:{2380,2382,2384})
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
    if(Overview)continue;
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
    FString PlaceName=MapRadius>65000.?Office.Name+TEXT("区"):Title;
    if(MapFronts)PlaceName+=WeatherTitle(Office.Center*.01);
    LabelAt(At,PlaceName,Ice,MapRadius>65000.);
}
// These are open-air destinations. Their centres remain walkable on the route grid.
if(!Overview)for(int Site=0;Site<2;++Site)
{
    const auto& Ruin=MapSites::Ruins[Site];
    const V At=Project(V(Ruin.X,Ruin.Y)*100.);
    if(!Inside(At,12))continue;
    const Color Rust(1,.39,.19);
    Disc(At,11,Ink);
    for(int J=0;J<4;++J)
        Stroke(At+V(0,-8).GetRotated(J*90.),At+V(0,-8).GetRotated((J+1)*90.),1.7,Rust);
    Disc(At,2.5,Rust);
    LabelAt(At,Ruin.Title,Rust);
}
if(Navigating&&Inside(Project(Goal)))
{
    V Dest=Project(Goal);
    FString StreetName,Name;
    if(TargetDoor<0||CoastPost(TargetDoor))Name=MarkerName(TargetDoor);
    else if(TargetDoor>0&&Addresses.IsValidIndex(TargetDoor))Addresses[TargetDoor].Split(TEXT(" "),&StreetName,&Name);
    if(!World.Exits.Contains(TargetDoor))
        LabelAt(Dest,Name.IsEmpty()?FString(TEXT("自定义目的地")):Name,Gold);
}
for(int Pass=0;Pass<2;++Pass)
for(int I:LocalDoors)
{
    if(Addresses[I].StartsWith(TEXT("地铁 M1")))continue;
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
if(!Overview&&(MapRadius>65000||LocalDoors.Num()<6))
{
    for(const auto& Place:MapSites::Landmarks)
    {
        V At=Project(V(Place.X,Place.Y)*100);
        if(!Inside(At,12))continue;
        Disc(At,9,Color(.08,.66,1,.26));Disc(At,4,Cyan);
        LabelAt(At,Place.Title,Ice);
    }
}
if(MapRadius<=78000.)
{
    for(const auto& Place:MapSites::Villages)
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
auto Plate=[&](V Top,double Width,double Height,double Bevel,Color Shade)
{
    Fill({Top+V(Bevel,0),Top+V(Width-Bevel,0),Top+V(Width,Bevel),Top+V(Width,Height-Bevel),
        Top+V(Width-Bevel,Height),Top+V(Bevel,Height),Top+V(0,Height-Bevel),Top+V(0,Bevel)},Shade);
};
for(const auto& Label:NamesOnMap)
{
    V Q=Label.Corner;
    double W=Label.Width;
    Color Tint=Label.Ink;
    V End=Q+V(FMath::Clamp(Label.At.X-Q.X,0.,W),FMath::Clamp(Label.At.Y-Q.Y,0.,33.));
    Stroke(Label.At,End,1.25,Color(Tint.R,Tint.G,Tint.B,.55));
    if(Label.District)
    {
        Plate(Q,W,33,7,Color(.19,.51,.71,.8));
        Plate(Q+V(1,1),W-2,31,6,Color(.006,.033,.064,.98));
        Stroke(Q+V(W*.34,0),Q+V(W*.66,0),2,Ice);
        continue;
    }
    Fill({Q,Q+V(W-8,0),Q+V(W,8),Q+V(W,33),Q+V(0,33)},Color(.002,.01,.024,.92));
    Stroke(Q,Q+V(0,33),2,Tint);
    Stroke(Q+V(W-8,0),Q+V(W,8),1.4,Tint);
}
for(int J:World.Exits)
{
    const V Pt=Project(V(Marker(J)));
    if(!Inside(Pt,15)||Pt.X<29||Pt.X>B.X-29)continue;
    const Color Mint=(Hover==J||(Navigating&&TargetDoor==J))?Gold:Color(.12,1,.62);
    if(Overview&&J!=Hover&&(!Navigating||J!=TargetDoor))
    {
        Disc(Pt,6.8,Ink);Disc(Pt,4.5,Mint);Disc(Pt,2.,Ink);
        continue;
    }
    Plate(Pt-V(29,15),58,30,8,Ink);
    Plate(Pt-V(27,13),54,26,6,Mint);
    Plate(Pt-V(25.5,11.5),51,23,5,Color(.002,.036,.042));
    V Gate=Pt-V(14,0);
    Stroke(Gate+V(-6,-7),Gate+V(-6,7),2,Mint);
    for(int Sign:{-1,1})
    {
        Stroke(Gate+V(-7,7*Sign),Gate+V(1,7*Sign),2,Mint);
        Stroke(Gate+V(3,4*Sign),Gate+V(7,0),2,Mint);
    }
    Stroke(Gate-V(3,0),Gate+V(7,0),2,Mint);
}
if(Navigating&&Inside(Project(Goal))&&!World.Exits.Contains(TargetDoor))
{
    const V Dest=Project(Goal);
    Disc(Dest,21,Color(1,.48,.02,.22));
    auto Gem=[&](double Size,Color Shade)
    {
        Fill({Dest-V(0,Size),Dest+V(Size,0),Dest+V(0,Size),Dest-V(Size,0)},Shade);
    };
    Gem(19,Ink);Gem(16,Gold);Gem(12,Ink);Gem(7,Gold);Disc(Dest,2.6,White);
}
if(Inside(Self,14))
{
    V F=V(P.GetControlRotation().Vector()).GetSafeNormal(),Side(-F.Y,F.X);
    const double Radius=Navigating&&(Project(Goal)-Self).Size()<40.?13.:19.;
    for(int Arc=-6;Arc<6;++Arc)
    {
        const V U=F.GetRotated(Arc*5.),W=F.GetRotated((Arc+1)*5.);
        Fill({Self,Self+U*54,Self+W*54},Color(.08,.73,1,.16));
        Stroke(Self+U*Radius,Self+W*Radius,4,White);
    }
    for(int J=0;J<32;++J)
    {
        V U=V(Radius,0).GetRotated(J*11.25),W=V(Radius,0).GetRotated((J+1)*11.25);
        Fill({Self,Self+U,Self+W},Ink);
        Stroke(Self+U,Self+W,2,Cyan);
    }
    for(int Sign:{-1,1})
        Fill({Self+F*Radius*.85,Self-F*Radius*.56+Side*(Sign*Radius*.54),Self-F*Radius*.27},Sign<0?White:Cyan);
}
Flush();
if(PeerFinder)
{
    const auto& Signal=PeerSignals.FindChecked(Id);
    const int Remaining=FMath::Max(0,FMath::CeilToInt(Signal.Ready-FPlatformTime::Seconds()));
    const Color Hot(1,.36,.08);
    Box(A.X+12,A.Y+120,350,34,Ink);
    Text(Remaining?FString::Printf(TEXT("上次探测  ·  冷却 %d 秒"),Remaining):FString(TEXT("按 N 重新探测")),A.X+26,A.Y+125,20,Hot,330);
    if(Signal.Skin.IsEmpty())Text(TEXT("未发现冒险者"),A.X+16,A.Y+84,24,Hot,300);
    else
    {
        const V Snapshot(Signal.Point.X,Signal.Point.Y);
        const V Pt=Project(Snapshot);
        const V Edge(FMath::Clamp(Pt.X,A.X+30,B.X-30),FMath::Clamp(Pt.Y,A.Y+90,B.Y-70));
        const bool Seen=Inside(Pt,14);
        if(Inside(Self,14)||Seen)Stroke(Self,Edge,2,Color(1,.36,.08,.55));
        Disc(Edge,15,Ink);Disc(Edge,11,Hot);Disc(Edge,4.5,White);
        Flush();
        FString Label=Names.FindRef(Signal.Skin);
        if(Label.IsEmpty())Label=Signal.Skin;
        const FString SignalCaption=FString::Printf(TEXT("探测位置  %s  %s  %.0f 米%s"),*World.OperatorCodes.FindRef(Signal.Skin),*Label,(Snapshot-Here).Size()*.01,Seen?TEXT(""):TEXT("  (超出当前视野)"));
        Box(A.X+12,A.Y+80,560,40,Ink);Box(A.X+12,A.Y+80,4,40,Hot);
        Text(SignalCaption,A.X+26,A.Y+88,22,White,540);
        if(Seen)Text(Label,Edge.X+20,Edge.Y-11,20,Hot,200);
    }
}
for(int J:World.Exits)
{
    const V Pt=Project(V(Marker(J)));
    if(Overview&&J!=Hover&&(!Navigating||J!=TargetDoor))continue;
    if(Inside(Pt,15)&&Pt.X>=29&&Pt.X<=B.X-29)
        Text(FString::Printf(TEXT("%02d"),J<0?-J:World.Exits.IndexOfByKey(J)+1),Pt.X-2,Pt.Y-10,18,White,25);
}
for(const auto& Label:NamesOnMap)Text(Label.Name,Label.Corner.X+13,Label.Corner.Y+6,20,Label.Ink,Label.Width-22);

// Instrument strip and scale.
Box(16,1016,Grid+38,48,Ink);
Box(33,1052,Grid,2,Cyan);
for(int J=0;J<=4;++J)Box(33+Grid*J/4,1046,1.5,8,Ice);
Text(Num(Metres)+TEXT(" m"),31,1022,19,Ice);
Box(1055,1028,205,34,Ink);
Text(FString::Printf(TEXT("X %04d   Y %04d"),int(Origin.X/100),int(Origin.Y/100)),1066,1035,19,Cyan,184);
FString WhereAmI=CurrentDistrict?CurrentDistrict->Name+TEXT("区"):FString();
if(Expanded)
{
    const int32 WardIndex=P.Island->Shores.Near(Here.X*.01,Here.Y*.01).Ward-15;
    if(P.Island->Shores.Wards.IsValidIndex(WardIndex))WhereAmI=P.Island->Shores.Wards[WardIndex].Name;
    else if(!Isles::FWorld::InCentre(Here.X*.01,Here.Y*.01))WhereAmI=TEXT("近海");
    Box(1108,22,145,40,MapFronts?Color(.018,.145,.245):Ink);
    Box(1108,60,145,2,MapFronts?Cyan:Rule);
    Text(TEXT("T   天气图层"),1120,30,21,MapFronts?White:Grey,122);
    if(Itinerary)
    {
        Box(922,22,175,40,LandOnly?Color(.018,.145,.245):Ink);
        Box(922,60,175,2,LandOnly?Gold:Cyan);
        Text(LandOnly?TEXT("G   陆路优先"):TEXT("G   可乘渡轮"),939,30,21,White,152);
    }
}
if(!WhereAmI.IsEmpty())
{
    Box(814,1028,236,34,Ink);
    Text(TEXT("所在区域   ")+WhereAmI,828,1034,20,Ice,210);
}
Box(18,19,40,48,Ink);Text(TEXT("N"),32,22,19,White);
Line({28,59},{38,44},2,Cyan);Line({38,44},{48,59},2,Cyan);
for(int J=0;J<4;++J)
{
    V Q(J%2?B.X:A.X,J>=2?B.Y:A.Y);
    Line(Q,Q+V(J%2?-24:24,0),2,Cyan);Line(Q,Q+V(0,J>=2?-24:24),2,Cyan);
}
if(ItemSearch&&!ChartTab)
{
    const auto Pins=PinLayout();
    for(int J=0;J<Pins.Num();++J)
    {
        const V At=Pins[J];
        if(!Inside(At,16))continue;
        const V SourcePoint=Project(V(RewardPins[J].Feet));
        const bool Focused=J==Cursor||(Mouse-At).Size()<=18.;
        if((SourcePoint-At).Size()>2.)Line(SourcePoint,At,2,Gold);
        Disc(At,18,Ink);Disc(At,15,Focused?White:Gold);Flush();
        Text(Num(J+1),At.X-(J==9?10:5),At.Y-10,19,Ink,24);
    }
    const int HoveredReward=PinAt(Mouse);
    if(RewardPins.IsValidIndex(HoveredReward))
    {
        const V RewardAnchor=Pins[HoveredReward];
        const double HintLeft=FMath::Clamp(RewardAnchor.X-175.,A.X+8.,B.X-358.);
        const double HintTop=RewardAnchor.Y<A.Y+150.?RewardAnchor.Y+24.:RewardAnchor.Y-71.;
        Box(HintLeft,HintTop,350,46,Ink);
        Text(IssuerLabel(RewardPins[HoveredReward]),HintLeft+12,HintTop+9,24,Gold,326);
    }
}
if(Hover&&Inside(Mouse)&&PinAt(Mouse)<0)
{
    double X=FMath::Min(Mouse.X+15,B.X-431),Y=FMath::Max(Mouse.Y-65,A.Y+66);
    Box(X,Y,426,54,Ink);Box(X,Y,4,54,Gold);Text(MarkerName(Hover),X+12,Y+12,24,Gold,400);
}
const TCHAR* Tabs121[]={TEXT("任务地点"),TEXT("新手任务"),TEXT("我的任务")};
for(int J=0;J<3;++J)
{
    int X=74+164*J;
    bool On=ChartTab==J;
    // Leave the northwest base marker clear at full-island zoom.
    Box(X,22,160,40,On?Color(.018,.145,.245):Lan::In(Mouse,X,22,160,40)?High:Ink);
    Box(X,60,160,2,On?Cyan:Rule);
    Text(Tabs121[J],X+36,29,22,On?White:Grey);
}
