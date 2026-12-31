const Color SeaLine(.38,.88,.98);
if(Expanded)
{
    for(const auto& Boat:Isles::Boats)
    {
        V SegmentStart=Project(V(Isles::Ports[Boat.From].Deck)*100.);
        double Progress=0.;
        auto TraceTo=[&](V ToPoint)
        {
            const V NextPoint=Project(ToPoint*100.);
            const double Length=(NextPoint-SegmentStart).Size();
            const V D=(NextPoint-SegmentStart).GetSafeNormal();
            if(FMath::Max(NextPoint.X,SegmentStart.X)>=A.X&&FMath::Min(NextPoint.X,SegmentStart.X)<=B.X&&
               FMath::Max(NextPoint.Y,SegmentStart.Y)>=A.Y&&FMath::Min(NextPoint.Y,SegmentStart.Y)<=B.Y)
            {
                for(double At=-Progress;At<Length;At+=14.)
                {
                    const double EndPoint=FMath::Min(Length,At+7.);
                    if(EndPoint<=0.)continue;
                    const V FromPt=SegmentStart+D*FMath::Max(At,0.),ToPt=SegmentStart+D*EndPoint;
                    Stroke(FromPt,ToPt,3.6,Ink);Stroke(FromPt,ToPt,2.,Boat.Cars()?Gold:SeaLine);
                }
            }
            Progress=FMath::Fmod(Progress+Length,14.);
            SegmentStart=NextPoint;
        };
        for(V Via:Boat.Channel)TraceTo(Via);
        TraceTo(V(Isles::Ports[Boat.To].Deck));
    }
}
