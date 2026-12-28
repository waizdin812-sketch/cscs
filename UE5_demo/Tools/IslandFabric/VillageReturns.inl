// Attach non-blocking service hardware to the solid rear wall in village.house.
// Match physical dimensions and face orientation, independent of packed model IDs.
if(Tide && Page.Kind==10 && (R.Finish==1||R.Finish==3) && Model.Count>=228 && Model.Count<700)
{
    double Half46=0.;
    for(int32 I46=0; I46<Model.Count; ++I46)
    {
        const auto& Q46=Points[I46];
        if(Q46.NZ>.98 && FMath::Abs(Q46.Z-4.155)<.002 && FMath::Abs(Q46.Y-3.12)<.002 &&
            (FMath::Abs(Q46.X-4.15)<.002 || FMath::Abs(Q46.X-4.55)<.002))
            Half46=Q46.X;
    }
    const bool Depot46=Model.Count==228||Model.Count==252;
    if(Half46>0. || Depot46)
    {
        const int32 Seed46=FMath::Abs(FMath::RoundToInt(O.X*7+O.Y*13));
        const double Hand46=(Seed46&1)?1.:-1.;
        const FLinearColor Iron46(.092,.112,.119), Trim46(.46,.424,.345), Zinc46(.26,.275,.23), Wood46(.264,.142,.081);
        auto Box46=[&](int32 Mat46,FLinearColor Paint46,double X46,double Y46,double Z46,double W46,double D46,double H46)
        {
            auto& Out46=Batches.FindOrAdd(-1-Mat46);
            const FVector Axes46[]={A,C,B};
            const double Size46[]={W46,D46,H46};
            const FVector Center46=O+A*X46+C*Y46+B*Z46;
            for(int J46=0;J46<3;++J46)for(int Side46:{-1,1})
            {
                const int I46=(J46+1)%3,K46=(J46+2)%3;
                const FVector N46=Axes46[J46].GetSafeNormal()*Side46;
                const int32 Start46=Out46.ProcVertexBuffer.Num();
                for(int Corner46=0;Corner46<4;++Corner46)
                {
                    const double S46=Size46[I46]*((Corner46==1||Corner46==2)?.5:-.5);
                    const double T46=Size46[K46]*(Corner46>=2?.5:-.5);
                    const FVector P46=Center46+N46*(.5*Size46[J46])+Axes46[I46]*S46+Axes46[K46]*T46;
                    auto& V46=Out46.ProcVertexBuffer.AddDefaulted_GetRef();
                    V46.Position=P46*100.; V46.Normal=N46;
                    V46.Tangent=FProcMeshTangent(Axes46[I46].GetSafeNormal(),false);
                    V46.UV0=V46.UV2=FVector2D(S46,T46);
                    V46.UV1=FVector2D((P46.X+1024)/4096,(P46.Y+1024)/4096);
                    V46.UV3=FVector2D(.86,0.);
                    V46.Color=Paint46.ToFColor(false);
                    Out46.SectionLocalBox+=V46.Position;
                }
                const bool Flip46=((Axes46[I46]^Axes46[K46])|N46)>0;
                for(int Id46:{0,1,2,0,2,3})Out46.ProcIndexBuffer.Add(Start46+(Flip46?(4-Id46)%4:Id46));
            }
        };
        if(Depot46)
        {
            // Fit each unobstructed gable end using its four wall corners.
            for(int I46=0;I46+3<Model.Count;I46+=4)
            {
                const auto* Q46=Points+I46;
                if(FMath::Abs(Q46->NY)>.01)continue;
                const bool X46=FMath::Abs(Q46->NX)>.99;
                FBox Face46(ForceInit);
                for(int K46=0;K46<4;++K46)Face46+=FVector(Q46[K46].X,Q46[K46].Z,Q46[K46].Y);
                const auto Ext46=Face46.GetSize();
                const auto Mid46=Face46.GetCenter();
                const double Width46=X46?Ext46.Y:Ext46.X;
                if(Width46<4. || Ext46.Z<2.45 || (X46?Ext46.X:Ext46.Y)>.01)continue;
                const double Sign46=X46?Q46->NX:Q46->NZ;
                if((X46?Mid46.X:Mid46.Y)*Sign46<2.)continue;
                auto Fit46=[&](int M46,FLinearColor Color46,double U46,double Off46,double Z46,double L46,double D46,double H46)
                {
                    Box46(M46,Color46,Mid46.X+(X46?Sign46*Off46:U46),Mid46.Y+(X46?U46:Sign46*Off46),
                        Face46.Min.Z+Z46,X46?D46:L46,X46?L46:D46,H46);
                };
                const double H46=Ext46.Z;
                Fit46(0,Zinc46,0,.052,.25,Width46,.13,.49);
                Fit46(9,Iron46,0,.09,H46-.1,Width46,.22,.18);
                for(int S46:{-1,1})
                {
                    const double XBay46=S46*Width46*.245;
                    Fit46(9,Iron46,XBay46,.05,1.72,1.81,.14,1.24);
                    for(int J46=0;J46<3;++J46)
                        Fit46(20,FLinearColor(.135,.23,.28),XBay46+(J46-1)*.56,.136,1.72,.51,.048,1.08);
                    Fit46(0,Trim46,XBay46,.16,1.08,2.01,.37,.13);
                    Fit46(9,Zinc46,XBay46,.25,2.42,2.14,.54,.1);
                    Fit46(9,Iron46,S46*(Width46*.5-.28),.12,H46*.5,.126,.18,H46);
                }
            }
        }
        else
        {
        // Capped plinth, cornice and corner returns.
        Box46(0,Trim46,0,4.19,.19,Half46*2,.14,.48);
        Box46(0,Zinc46,0,4.21,.45,Half46*2+.06,.21,.065);
        Box46(4,Wood46,0,4.21,2.98,Half46*2,.17,.19);
        for(int S46:{-1,1})
        {
            Box46(4,Wood46,S46*(Half46-.114),4.19,1.67,.19,.125,2.47);
            Box46(0,Trim46,S46*Half46,0,.18,.11,8.32,.52);
            Box46(0,Zinc46,S46*(Half46+.07),0,.925,.27,2.73,.114);
            for(int T46:{-1,1})
                Box46(4,Wood46,S46*(Half46+.045),1.31*T46,1.75,.105,.151,1.76);
        }
        // Louvered utility bay, offset service panel and pipe brackets.
        const double L46=1.58*Hand46;
        Box46(9,Iron46,L46,4.205,1.94,1.69,.12,1.04);
        for(int I46=0;I46<10;++I46)
            Box46(9,Zinc46,L46,4.3,1.5+.098*I46,1.57,.096,.043);
        Box46(0,Trim46,L46,4.32,1.38,1.92,.39,.12);
        Box46(9,Iron46,L46,4.36,2.55,2.05,.62,.075);
        const double Pipe46=-Hand46*(Half46-.57);
        Box46(9,Zinc46,Pipe46,4.31,1.56,.114,.126,3.08);
        for(double Z46:{.28,1.23,2.72})
            Box46(9,Iron46,Pipe46,4.26,Z46,.18,.28,.06);
        Box46(9,Iron46,Pipe46,4.44,.18,.15,.32,.15);
        const double Panel46=-Hand46*(.93+.24*(Seed46%6));
        Box46(9,Zinc46,Panel46,4.26,1.46,.72,.23,.86);
        Box46(9,Iron46,Panel46,4.382,1.61,.46,.03,.19);
        for(int S46:{-1,1})
            Box46(9,Iron46,Panel46+.18*S46,4.21,.54,.045,.062,1.08);
        if(Seed46%3)
        {
            Box46(4,Wood46,-Panel46,4.41,.64,1.62,.45,.39);
            for(int I46=0;I46<5;++I46)
                Box46(4,Trim46,-Panel46,4.65,.48+.075*I46,1.67,.045,.05);
        }
        }
    }
}
