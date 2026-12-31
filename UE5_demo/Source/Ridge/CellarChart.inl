// A local plan uses the same wall segments and clearances as the mesh.
// Masked passages remain a continuous wall until both rooms were visited.
if(Panel==2&&LocalChart&&CurrentCellar!=INDEX_NONE&&P.Island.IsValid())
{
    const auto& Register=P.Island->Shores.Directory;
    const auto* Vault=Register.Cellars.FindByPredicate([&](const Isles::FCellar& Entry){return Entry.Key==CurrentCellar;});
    const auto* SurveyBook=World.Chronicle.Books.Find(Id);
    if(Vault&&SurveyBook)
    {
        const FVector Position=(P.GetActorLocation()-FVector(0.,0.,P.GetSimpleCollisionHalfHeight()))*.01;
        const auto* Present=Vault->Chamber(Position);
        const uint32 Surveyed=SurveyBook->Visited.FindRef(Vault->Key);
        const V PlotOrigin(720,575);
        constexpr double Metre=52.;
        auto InkAt=[&](V Local){return PlotOrigin+Local*Metre;};
        const Color CanvasTint(.003,.011,.022),Brass(.98,.63,.20),Print(.44,.74,.77);
        Box(-O.X/S,-O.Y/S,C->SizeX/S,C->SizeY/S,CanvasTint);
        for(int32 GridX=-12;GridX<=12;++GridX)Box(PlotOrigin.X+GridX*Metre,135,1,780,Rule*.51f);
        for(int32 GridY=-8;GridY<=6;++GridY)Box(96,PlotOrigin.Y+GridY*Metre,1249,1,Rule*.51f);
        Text(TEXT("地下平面图"),98,51,38,White);
        Text(TEXT("B1    /    ")+Vault->Name,418,61,25,Print,780);
        int32 Opened=0;
        for(const auto& Room:Vault->Rooms)
        {
            if(!(Room.Flag()&Surveyed))continue;
            const V StartAt=InkAt(Room.Bounds.Min),EndAt=InkAt(Room.Bounds.Max);
            const V LabelAt=(StartAt+EndAt)*.5;
            const bool Selected=Present==&Room;
            Box(StartAt.X,StartAt.Y,EndAt.X-StartAt.X,EndAt.Y-StartAt.Y,Selected?High:Card);
            const double LabelWidth=FMath::Min(EndAt.X-StartAt.X-13.,Room.Name.Len()*20.);
            Text(Room.Name,LabelAt.X-LabelWidth*.5,LabelAt.Y-10,20,Selected?White:Print,LabelWidth);
            Text(FString::Printf(TEXT("%02d"),Opened+1),1444,316+Opened*46,19,Grey);
            Text(Room.Name,1500,313+Opened*46,23,Selected?Lime:White,310);
            if(Selected)Box(1424,316+Opened*46,4,21,Lime);
            ++Opened;
        }
        for(const auto& Wall:Vault->Walls)
        {
            if(!(Surveyed&Wall.Visible))continue;
            const V StartAt=InkAt(Wall.A),EndAt=InkAt(Wall.B);
            if(!Wall.Passage||(Wall.Passage==2&&(Wall.Visible&Surveyed)!=Wall.Visible))
                Line(StartAt,EndAt,6,Print);
            else
            {
                for(int32 Dash=0;Dash<9;Dash+=2)
                    Line(StartAt+(EndAt-StartAt)*(Dash/9.),StartAt+(EndAt-StartAt)*((Dash+1)/9.),2,Wall.Passage==2?Brass:Lime);
            }
        }
        const V Dot=InkAt(V(Position-Vault->Paving));
        const V Aim=V(1.,0.).GetRotated(P.GetControlRotation().Yaw);
        Line(Dot-Aim*7.,Dot+Aim*19.,5,Brass);
        for(double Turn:{-143.,143.})Line(Dot+Aim*19.,Dot+Aim*19.+Aim.GetRotated(Turn)*16.,4,Brass);
        Text(TEXT("N"),1298,62,22,Grey);Line({1306,48},{1306,60},2,Print);
        Line({1306,44},{1298,54},2,Print);Line({1306,44},{1314,54},2,Print);
        Box(96,973,Metre*2.,3,White);
        for(int32 Tick=0;Tick<=2;++Tick)Box(96+Tick*Metre,967,2,12,White);
        Text(TEXT("2 米"),220,962,20,Grey);
        Text(TEXT("当前位置"),360,960,22,Brass);Text(TEXT("门与通道"),581,960,22,Lime);
        Text(TEXT("仅记录亲自到过的空间"),889,960,22,Grey);
        Box(1390,82,1,904,Rule);
        Text(Vault->Name,1440,129,32,White,366);
        Text(FString::Printf(TEXT("地下  %.1f 米"),Vault->Paving.Z-Position.Z),1440,196,24,Print);
        Text(FString::Printf(TEXT("已探查  %d  处"),Opened),1440,248,22,Grey);
        Text(TEXT("M   关闭地图"),1441,848,22,Grey);
        Box(1440,910,390,74,High);
        Text(TEXT("U     切换到全岛地图"),1474,933,24,Lime,332);
        return;
    }
}
