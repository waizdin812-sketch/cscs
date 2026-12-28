// The loaf follows the animated grip, including its vertical offsets at the
// three bites. It is part of the streamed mesh and never becomes street loot.
    void HoldBread(const float* Palette)
    {
        constexpr int Slot=5,Rows=11,Cols=15;
        const bool Created=Body->GetNumSections()>Slot;
        const float Scale=LastClip==ResidentPose::Bread?Palette[63*12+7]:0.f;
        if(Scale<=.035f||!Uniform)
        {
            if(Created&&Body->IsMeshSectionVisible(Slot))Body->SetMeshSectionVisible(Slot,false);
            return;
        }
        const FVector At(Palette[62*12+3],Palette[62*12+7],Palette[62*12+11]);
        TArray<FVector> Position,Normals;
        TArray<FVector2D> UV;
        TArray<int32> Faces;
        TArray<FColor> Colors;
        TArray<FProcMeshTangent> Tangents;
        Position.Reserve(Rows*Cols);Normals.Reserve(Rows*Cols);
        UV.Reserve(Rows*Cols);Tangents.Reserve(Rows*Cols);
        for(int R=0;R<Rows;++R)
        {
            const double Longitude=UE_PI*(double(R)/(Rows-1)-.5);
            double U=FMath::Sin(Longitude),D=FMath::Max(.022,FMath::Cos(Longitude));
            for(int J=0;J<Cols;++J)
            {
                double V=2.*UE_PI*J/Cols;
                const double C=FMath::Cos(V),S=FMath::Sin(V);
                bool Score=R%2==1&&R>1&&R<Rows-2&&S>.38;
                FVector Offset(9.1*U,5.35*C*D,D*S*(Score?3.53:S>0.?4.7:3.2));
                Position.Add(At+Offset*Scale);
                Normals.Add(FVector(.57*U,C*D,S*D).GetSafeNormal());
                UV.Emplace(double(R)/(Rows-1),double(J)/Cols);
                Tangents.Emplace(FVector(D,-C*U,-S*U).GetSafeNormal(),false);
                if(!Created)
                {
                    FLinearColor Crust=Score?FLinearColor(.91,.617,.24):
                        (S>0.?FLinearColor(.68,.303,.071):FLinearColor(.78,.415,.145));
                    Colors.Add(Crust.ToFColor(false));
                    if(R)
                    {
                        const int A=(R-1)*Cols+J,B=(R-1)*Cols+(J+1)%Cols;
                        Faces.Append({A,A+Cols,B+Cols,A,B+Cols,B});
                    }
                }
            }
        }
        if(!Created)
        {
            Body->SetMaterial(Slot,Body->GetMaterial(3));
            Body->CreateMeshSection(Slot,Position,Faces,Normals,UV,Colors,Tangents,false);
        }
        else
        {
            if(!Body->IsMeshSectionVisible(Slot))Body->SetMeshSectionVisible(Slot,true);
            Body->UpdateMeshSection(Slot,Position,Normals,UV,Colors,Tangents);
        }
    }
