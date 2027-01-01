// The lobby and the residents use different rest axes and joint numbering.
// Consume the very same frame, reconstructing chains about operator pivots.
// No resident mesh is substituted for the selected operator.
void ARidgeLobby::IslandPose(const float* Data,int Frame,FVector At,double Yaw,bool Anchor,bool bOperatorFrame)
{
    if(!Data)
    {
        if(Observing)Observe(false,0,INDEX_NONE);
        return;
    }
    if(!Ready||!Player||Frame<0)return;
    if(!Observing)Observe(true,0,INDEX_NONE);
    if(!Observing)return;
    if(bOperatorFrame)
    {
        IslandSample(Data+Frame*64*12,At,Yaw,Anchor);
        return;
    }
    const float* In=Data+Frame*ResidentPose::Width;
    auto Rotate=[&](int Bone,FVector V)
    {
        const float* A=In+Bone*12;
        V.X=-V.X;
        return FVector(-(A[0]*V.X+A[1]*V.Y+A[2]*V.Z),A[4]*V.X+A[5]*V.Y+A[6]*V.Z,A[8]*V.X+A[9]*V.Y+A[10]*V.Z);
    };
    float Out[64*12]={};
    auto Point=[&](int Bone,FVector V)
    {
        const float* A=Out+Bone*12;
        return FVector(A[0]*V.X+A[1]*V.Y+A[2]*V.Z+A[3],A[4]*V.X+A[5]*V.Y+A[6]*V.Z+A[7],A[8]*V.X+A[9]*V.Y+A[10]*V.Z+A[11]);
    };
    auto Put=[&](int Bone,int Source,int Parent,FVector Pivot,FQuat Align=FQuat::Identity)
    {
        const FVector X=Rotate(Source,Align.GetAxisX()),Y=Rotate(Source,Align.GetAxisY()),Z=Rotate(Source,Align.GetAxisZ());
        const FVector Root=Rotate(0,FVector(.02,-1.76,105.58))+FVector(-In[3],In[7],In[11]);
        const FVector Delta=(Parent<0?Root:Point(Parent,Pivot))-X*Pivot.X-Y*Pivot.Y-Z*Pivot.Z;
        float* A=Out+12*Bone;
        for(int K=0;K<3;++K){A[4*K]=X[K];A[4*K+1]=Y[K];A[4*K+2]=Z[K];A[4*K+3]=Delta[K];}
    };
    auto Copy=[&](int To,int From){FMemory::Memcpy(Out+12*To,Out+12*From,12*sizeof(float));};
    Put(0,0,-1,FVector(0,0,99));
    Put(1,1,0,FVector(0,0,105));
    Put(39,15,1,FVector(0,0,118));
    Put(2,16,39,FVector(0,0,130));
    Put(3,17,2,FVector(0,-2,148));
    Put(4,2,3,FVector(0,-1,155));
    Copy(40,4);
    for(int K=0;K<2;++K)
    {
        const int S=K?-1:1,Arm=5+8*K,Leg=Arm+4,Src=K?9:3,Aux=21+9*K;
        const FVector Shoulder(S*15.9,-2.2,141),Elbow(S*28.2,-4.2,118),Hand(S*39.1,2,100);
        Put(Arm,K?19:18,2,FVector(6*S,-2,142));
        const FVector Axis(17.55*S,0,-17.55);
        Put(Arm+1,Src+3,Arm,Shoulder,FQuat::FindBetweenVectors(Elbow-Shoulder,Axis));
        Put(Arm+2,Src+4,Arm+1,Elbow,FQuat::FindBetweenVectors(Hand-Elbow,Axis));
        Put(Arm+3,Src+5,Arm+2,Hand,FQuat::FindBetweenVectors(FVector(3*S,2,-9),Axis));
        const FVector Hip(9*S,0,94),Knee(16*S,-3,52),Heel(21*S,-6,9);
        Put(Leg,Src,0,Hip,FQuat::FindBetweenVectors(Knee-Hip,FVector(0,0,-1)));
        Put(Leg+1,Src+1,Leg,Knee,FQuat::FindBetweenVectors(Heel-Knee,FVector(0,0,-1)));
        Put(Leg+2,Src+2,Leg+1,Heel);
        Put(Leg+3,K?21:20,Leg+2,FVector(22*S,4,3));
        for(int J=0;J<9;++J)Copy(Aux+J,J<2?Arm+1:J<5?Arm+2:J<7?Leg:Leg+1);
        Copy(41+11*K,0);
        for(int J=0;J<10;++J)Copy(42+11*K+J,Arm+3);
    }
    IslandSample(Out,At,Yaw,Anchor);
}
void ARidgeLobby::IslandSample(const float* Out,FVector At,double Yaw,bool Anchor)
{
    const int Limit=Points.Num();
    Turn=0;ActionPalette=Out;Pose(false);ActionPalette=nullptr;
    if(!Anchor&&Limit)
    {
        double Low=10000;
        for(const FVector& Vertex:Points)Low=FMath::Min(Low,Vertex.Z);
        At.Z-=Low;
    }
    SetActorLocationAndRotation(At,FRotator(0,Yaw-90,0));
}

