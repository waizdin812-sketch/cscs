// Distances are in metres in Union. Use face-local courses, common datum on successive
// floors, and world coordinates for paving. Existing UVs on signs and glass stay intact.
if(InteriorSheet)
{
    // All triangles of the slab share the building's axes. The projected
    // cross-aisle from the stair stays aligned when a tower is mirrored.
    W.UV2=FVector2D(P.X*LengthA,P.Z*LengthC);
    W.UV3=FVector2D(0.,R.Finish==22?1.:0.);
}
else if(Tide && (R.Finish<=9||R.Finish==20||R.Finish==22||R.Finish==26||R.Finish==28||(R.Finish>=33&&R.Finish<=38)))
{
    const bool AlongX=FMath::Abs(P.NX)>FMath::Abs(P.NZ);
    const bool Wood=R.Finish==4||R.Finish==6;
    if(Flat && (R.Finish==8||R.Finish==28||R.Finish==7))
        W.UV2=FVector2D(Pos.X,Pos.Y)-PavingOrigin;
    else if(Wood && R.Model>=FabricBase)
        W.UV2=FVector2D(P.U,P.V);
    else
    {
        W.UV2=Flat?FVector2D(P.X*LengthA,P.Z*LengthC):
            FVector2D(AlongX?P.Z*LengthC:P.X*LengthA,P.Y*LengthB);
        if(Wood && k/4*4+3<Model.Count)
        {
            // Legacy furniture uses four independent corners per face.
            const auto* Q=Points+k/4*4;
            auto Span=[&](int I)
            {
                return FVector(FMath::Abs(Q[I].X-Q[0].X)*LengthA,
                    FMath::Abs(Q[I].Z-Q[0].Z)*LengthC,FMath::Abs(Q[I].Y-Q[0].Y)*LengthB);
            };
            const FVector D1=Span(1),D3=Span(3);
            const FVector D=D1.SizeSquared()>D3.SizeSquared()?D1:D3;
            if(Flat?D.Y>D.X:D.Z>FMath::Max(D.X,D.Y))Swap(W.UV2.X,W.UV2.Y);
        }
    }
    const bool Interior=Page.Kind==13||Page.Kind==15||Page.Kind==16||Page.Kind==12||
        Page.Kind==IslandRooms::Close||Page.Kind==IslandRooms::Solid||R.Finish==33||R.Finish==34||R.Finish==38;
    const bool Reveal=StandardWall && P.NZ<-.9f;
    double Exposure=Interior?0.:FMath::Clamp(Normal.Z*.69+.36-Normal.X*.17+Normal.Y*.19,0.,1.);
    double Use=0.;
    if(StandardWall)
    {
        if(!Reveal)Exposure=0.;
        else
        {
            Exposure*=FMath::Clamp((3.5-P.Y)*1.66,0.,1.);
            Use=DrainEdge;
        }
    }
    if(R.Finish==0&& !Flat && !StandardWall)Use=2.;
    if(EntryLanding && Flat && FMath::Abs(P.X)<1.)Use=-1.;
    if(R.Finish==33)Use=Flat?P.U:4.;
    if(R.Finish==35||R.Finish==36)Use=P.Y;
    if(R.Finish==37)Use=IslandRooms::Soot(P.X,P.Z,P.Y);
    W.UV3=FVector2D(Exposure,Use);
}
else if(Tide && R.Finish>=40 && R.Finish<=IslandRooms::SurfaceLast)
{
    // UVs here are physical metres on the panel or seat. They survive
    // rotation, reflection and the support cutout of a worktop.
    W.UV2=FVector2D(P.U,P.V);
    if(R.Finish==42 && Normal.Z>.965)W.UV3.Y=1.;
    if(R.Finish>=IslandRooms::Tablet)
    {
        W.UV3=FVector2D(FMath::Clamp(Normal.Z*.72+.32-Normal.X*.28+Normal.Y*.26,0.,1.),P.Y);
        if(R.Finish==IslandRooms::Tablet)
        {
            // UV0 remains the inscription atlas. Project the rock itself
            // in metres along the dominant face of the slab.
            W.UV2=Flat?FVector2D(P.X,P.Z):FVector2D(FacingX?P.Z:P.X,P.Y);
            // Plain masonry carries measured ground distance in its
            // unused atlas V. Lettered panels retain the full UV pair.
            if(P.U<0.)W.UV3.Y=P.V;
        }
    }
}
