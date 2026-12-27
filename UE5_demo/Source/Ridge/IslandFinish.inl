// Distances are in metres in Union. Use face-local courses, common datum on successive
// floors, and world coordinates for paving. Existing UVs on signs and glass stay intact.
if(Tide && (R.Finish<=9||R.Finish==20||R.Finish==22||R.Finish==26||R.Finish==28))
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
    const bool Interior=Page.Kind==13||Page.Kind==15||Page.Kind==16||Page.Kind==12;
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
    W.UV3=FVector2D(Exposure,Use);
}
