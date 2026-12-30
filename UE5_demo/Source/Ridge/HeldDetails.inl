namespace RidgeHands
{
// The water bottle scan has a distinct cap above its 21.1 cm seal. Split
// only the view copy. Keep the original bounds as the grip reference.
constexpr double LidCenter=22.02;
bool RemoveCap(UProceduralMeshComponent& Bottle,UProceduralMeshComponent& Lid)
{
    const auto* Surface=Bottle.GetProcMeshSection(0);
    if(!Surface||FMath::Abs(Surface->SectionLocalBox.Max.Z-23.)>.12)return false;
    FProcMeshSection Body=*Surface,Top;
    Body.ProcIndexBuffer.Reset();
    TMap<uint32,int32> Copied;
    const auto& Tri=Surface->ProcIndexBuffer;
    for(int I=0;I+2<Tri.Num();I+=3)
    {
        double Z=0.;
        for(int J=0;J<3;++J)Z+=Surface->ProcVertexBuffer[Tri[I+J]].Position.Z;
        if(Z<21.10*3.)
        {
            Body.ProcIndexBuffer.Append(&Tri[I],3);continue;
        }
        for(int J=0;J<3;++J)
        {
            const uint32 Old=Tri[I+J];
            if(!Copied.Contains(Old))
            {
                FProcMeshVertex V=Surface->ProcVertexBuffer[Old];
                V.Position.Z-=LidCenter;
                Top.SectionLocalBox+=V.Position;
                Copied.Add(Old,Top.ProcVertexBuffer.Add(V));
            }
            Top.ProcIndexBuffer.Add(Copied.FindChecked(Old));
        }
    }
    if(Top.ProcIndexBuffer.IsEmpty()||Body.ProcIndexBuffer.IsEmpty())return false;
    Lid.SetProcMeshSection(0,Top);
    Lid.SetMaterial(0,Bottle.GetMaterial(0));
    Bottle.SetProcMeshSection(0,Body);
    RidgeDrive::FShape Neck;
    const FColor Glass(122,180,201),Water(30,79,112);
    Neck.Lathe(20.7,1.81,21.8,1.64,Glass);
    Neck.Lathe(21.8,1.64,21.8,1.37,Glass);
    Neck.Lathe(21.8,1.37,20.56,1.37,Water);
    Neck.Lathe(20.56,1.37,20.56,0,Water);
    const FQuat Up=FRotator(90,0,0).Quaternion();
    for(auto& V:Neck.Points)V=Up.RotateVector(V);
    for(auto& V:Neck.Normals)V=Up.RotateVector(V);
    Neck.Finish(Bottle,LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Cape/M_Graphite.M_Graphite")),1);
    return true;
}

FVector Signature(double Progress)
{
    const double L=FMath::Clamp(Progress,0.,1.);
    return FVector(-5.4+1.09*FMath::Sin(6.*L*PI)+L*.94,2.3-6.*L+.54*FMath::Sin(L*8.*PI),.31);
}

void MakeDetail(UProceduralMeshComponent& Main,UProceduralMeshComponent& Second,int Kind)
{
    Second.ClearAllMeshSections();
    Second.EmptyOverrideMaterials();
    if(Kind==WaterBottle){RemoveCap(Main,Second);return;}
    auto* Material=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Cape/M_Graphite.M_Graphite"));
    RidgeDrive::FShape Part;
    if(Kind==Roll)
    {
        // The cuff is tapered, then fitted along the skinned forearm at runtime.
        const FColor Edge(167,157,144),Cloth(228,219,196),Fold(241,236,218);
        Part.Lathe(-3.,.83,-3.,.925,Edge);
        for(int Layer=0;Layer<6;++Layer)
        {
            const double X=Layer-3.,R=.925+Layer*.033;
            Part.Lathe(X,R,X+.92,R+.041,Layer%2?Fold:Cloth);
            Part.Lathe(X+.92,R+.041,X+1.,R+.033,Edge);
        }
        Part.Lathe(3.,1.123,3.,1.03,Edge);
        Part.Finish(Second,Material);
    }
    else if(Kind==Pen)
    {
        const FColor Back(47,65,72),Page(244,239,222),Clip(145,163,174),Rule(145,161,164);
        Part.Block({0,0,0},{10.,7.15,.21},Back);
        Part.Block({-.1,0,.231},{9.32,6.43,.03},Page);
        Part.Block({8.93,0,.325},{.91,3.08,.14},Clip);
        Part.Block({6.26,-2.95,.27},{.54,2.25,.009},FColor(24,102,119));
        for(int J=0;J<6;++J)
            Part.Block({4.57-1.24*J,0,.27},{.044,5.3,.01},Rule);
        Part.Block({-6.7,1.,.27},{.047,4.45,.01},Back);
        Part.Finish(Second,Material);
        for(int J=0;J<18;++J)
        {
            // Mirror the stroke into the board's unreflected mesh.
            const FVector A=Signature(J/18.)*FVector(1,-1,1),B=Signature((J+1)/18.)*FVector(1,-1,1);
            RidgeDrive::FShape Ink;
            Ink.Block((A+B)*.5,FVector(FVector::Dist(A,B)*.5+.034,.054,.009),
                FColor(24,62,98),(B-A).Rotation().Quaternion());
            Ink.Finish(Second,Material,J+1);
            Second.SetMeshSectionVisible(J+1,false);
        }
    }
}
}
