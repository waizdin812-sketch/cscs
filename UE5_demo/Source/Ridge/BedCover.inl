// Included by FPineClerk. The fitted knit mesh drives a light throw on top
// of the permanent linen. All calculations are in the resident's local cm.
// The side of the bed and amount turned back are authored on the clip.
    void BedCover(const float* Bones)
    {
        constexpr int Slot=4;
        if(LastClip!=ResidentPose::Bed||!Uniform)
        {
            if(Body->GetNumSections()>Slot&&Body->IsMeshSectionVisible(Slot))
                Body->SetMeshSectionVisible(Slot,false);
            return;
        }
        Spread(Body.Get(),Slot,BedWidth,BedTone,Bones,this);
    }

    static void Spread(UProceduralMeshComponent* Target,int Slot,float WidthCM,int Tone,
                       const float* Bones,const FPineClerk* Sleeper)
    {
        constexpr int Span=25,Across=25,Total=(Span+2)*Across;
        static const FLinearColor Weave[]={
            FLinearColor(.114,.322,.30),FLinearColor(.346,.166,.136),
            FLinearColor(.111,.198,.351),FLinearColor(.277,.223,.342)};
        const double Side=Bones[62*12+3]<0.f?-1.:1.;
        const double Fold=FMath::Clamp(Bones[63*12+11],0.f,1.f);
        const bool AtFoot=Bones[62*12+3]==0.f;
        const double Length=145.-(AtFoot?12.:111.)*Fold;
        // In a tight bedroom put the fold to one side, leaving the path
        // at the foot of the bed clear. The quilt follows the real width.
        const double Width=(WidthCM+3.)*(AtFoot?1.-.787*Fold:1.);
        const double Foot=AtFoot?33.:-67.;
        const double Back=AtFoot?-.5*(WidthCM+3.):-31.-Width;
        double Height[Span*Across]{};
        // Rasterise the dressed body, then spread its support at the scale
        // of a padded quilt. Include fingertips at rest. The fringe lifts
        // off the hand as the sleeper takes hold of the upper seam.
        auto Drape=[&](const TArray<FVector>& Part)
        {
        for(const FVector& V:Part)
        {
            const double Along=AtFoot?-V.Y:V.X*Side;
            const double Lateral=AtFoot?V.X:V.Y;
            if(V.Z<68.||V.Z>114.||Lateral>Back+Width||Lateral<Back||Along>Foot+Length+1.)continue;
            const int I=FMath::RoundToInt((Along-Foot)*(Span-1)/Length);
            const int J=FMath::RoundToInt((Lateral-Back)*(Across-1)/Width);
            if(I<0||I>=Span||J<0||J>=Across)continue;
            auto& H=Height[I*Across+J];
            H=FMath::Max(H,V.Z+2.4);
        }
        };
        if(Sleeper&&Fold<.999)
        {
            Drape(Sleeper->Sections[3].Points);
            if(Fold<.45)Drape(Sleeper->Sections[0].Points);
        }
        TArray<FVector> Position,Normals;
        TArray<FProcMeshTangent> Tangents;
        TArray<FVector2D> Coords;
        TArray<FColor> Colors;
        TArray<int32> Tris;
        Position.Reserve(Total);Normals.Reserve(Total);Tangents.Reserve(Total);
        const bool Create=Target->GetNumSections()<=Slot;
        if(Create){Colors.Reserve(Total);Coords.Reserve(Total);Tris.Reserve(6*(Span+1)*(Across-1));}
        for(int R=0;R<Span+2;++R)
        for(int J=0;J<Across;++J)
        {
            const int I=FMath::Clamp(R-1,0,Span-1);
            const double U=I/double(Span-1),V=J/double(Across-1);
            double Z=71.+Fold*(8.+3.*FMath::Sin(19.*U+1.5*V));
            if(Sleeper&&Fold<.999)
            for(int X=FMath::Max(0,I-6);X<=FMath::Min(Span-1,I+6);++X)
            for(int Y=FMath::Max(0,J-6);Y<=FMath::Min(Across-1,J+6);++Y)
            {
                const double Peak=Height[X*Across+Y];
                if(Peak<Z)continue;
                double D2=FMath::Square((X-I)*Length/(Span-1))+FMath::Square((Y-J)*Width/(Across-1));
                Z=FMath::Max(Z,Peak+4.-.023*D2);
            }
            Z+=1.07*FMath::Sin(39.*V+1.5*U)+.69*FMath::Sin(21.*V+4.*U)+.81*FMath::Sin(22.*U-3.*V);
            Z-=FMath::Max(0.,FMath::Abs(V-.5)-.422)*178.;
            if(R==0||R==Span+1)Z=61.;
            const double End=R==0?-1.54:R==Span+1?1.5:0.;
            if(AtFoot)Position.Emplace(Back+V*Width,-(Foot+U*Length+End),Z);
            else Position.Emplace(Side*(Foot+U*Length+End),Back+V*Width,Z);
            if(Create)
            {
                Coords.Emplace(U*1.56,V*1.62);
                const auto Dye=I==3||I==Span-4?FLinearColor(.84,.48,.166):
                    I<2||I>Span-3||J==0||J==Across-1?FLinearColor(.799,.731,.538):
                    Weave[Tone&3];
                Colors.Add(Dye.ToFColor(false));
                if(R&&J)
                {
                    const int D=R*Across+J,A=D-Across-1;
                    int B=A+1,C=D-1;
                    if(Side<0.)Swap(B,C);
                    Tris.Append({A,B,D,A,D,C});
                }
            }
        }
        for(int I=0;I<Total;++I)
        {
            const FVector X=(Position[I+(I<Total-Across?Across:0)]-Position[I-(I>=Across?Across:0)]).GetSafeNormal();
            const FVector Y=Position[I+(I%Across==Across-1?0:1)]-Position[I-(I%Across==0?0:1)];
            Normals.Add((X^Y).GetSafeNormal()*Side);
            Tangents.Emplace(X,false);
        }
        if(Create)
        {
            if(Sleeper)Target->SetMaterial(Slot,Target->GetMaterial(3));
            Target->CreateMeshSection(Slot,Position,Tris,Normals,Coords,Colors,Tangents,false);
        }
        else
        {
            if(!Target->IsMeshSectionVisible(Slot))Target->SetMeshSectionVisible(Slot,true);
            Target->UpdateMeshSection(Slot,Position,Normals,Coords,Colors,Tangents);
        }
    }
