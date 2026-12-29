"""Close-range paint, granular court inlays and clipped grass."""
def surface(key,scan,size,strength,grain):
    start(key)
    p=node('WorldPosition',-3120,118)
    n=node('VertexNormalWS',-3120,324)
    tint=node('VertexColor',-1731,1351)
    dry=node('ScalarParameter',-1713,1578,parameter_name='Dry',default_value=1.)
    frame="""
float3 pos=float3(P)*.01;
float3 normal=normalize(float3(N));
float3 a=abs(normal);
float3 t=float3(1.,0.,0.),b=float3(0.,1.,0.);
if(max(a.x,a.y)>a.z){
 t=a.x>a.y?float3(0.,sign(normal.x),0.):float3(-sign(normal.y),0.,0.);
 b=float3(0.,0.,-1.);
}
"""
    def freq(d,y):
        return custom(frame+'return float2(dot(t,pos),dot(b,pos))/'+str(d)+';',dict(P=p,N=n),2,-2100,y)
    uv=freq(size,120)
    c=tex('T_'+scan+'_C',uv,0)
    nm=tex('T_'+scan+'_N',uv,287)
    wx=tex('T_Weather_M',freq(6.56,575),575)
    mud=tex('T_Weather_M',freq(18.9,843),843)
    flaw=tex('T_Fracture_M',freq(4.55,1123),1123)
    bump=custom(frame+"""
float3 q=t*M.x+b*M.y;
return normalize(normal+(q-normal*dot(q,normal))*"""+str(strength)+");",dict(P=p,N=n,M=nm),3,-712,774)
    mean=sum(meta[scan]['mean'])/3. if isinstance(meta[scan],dict) else .2
    body="""
float v=dot(C.rgb,float3(.26,.651,.089));
float base=clamp(v/$AVG,.19,2.18);
float abuse=smoothstep(.443,.79,W.g*.48+Wide.b*.31+W.b*.21);
float fade=smoothstep(.41,.73,Wide.g*.73+W.r*.27);
float3 colour=float3(T.rgb)*lerp(1.,base,$GRAIN);
colour=lerp(colour,dot(colour,float3(.29,.6,.11))*float3(1.1,1.03,.89),fade*.29);
colour*=.89+.23*W.r-.26*abuse-.31*Damage.b-.39*Damage.r*abuse;
float wet=1.-Dry;
return float4(colour*(1.-.31*wet),clamp(.74+.21*abuse-.14*fade-.41*wet,.23,.97));
""".replace('$AVG','%.7f'%mean).replace('$GRAIN',str(grain))
    col=custom(body,dict(C=c,W=wx,Wide=mud,Damage=flaw,T=tint,Dry=dry),4,-714,0)
    emit(col,bump)
surface('Painted','Limewash',1.856,.24,.23)
surface('Sport','Rubber',1.17,.73,.43)
surface('Lawn','Moss',2.217,.83,.84)
u.log('READY160 fields')
