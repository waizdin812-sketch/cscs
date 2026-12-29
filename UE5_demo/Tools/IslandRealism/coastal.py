"""Append to graph.py. The near mesh follows the viewer while the phase of
the wave field is always in absolute world metres. Opaque rendering avoids
seeing the deep-rail geometry from above shallow stretches of coastline."""
def ocean():
    start('Estuary')
    wp=node('WorldPosition',-3700,140)
    cp=node('CameraPositionWS',-3700,440)
    tm=node('Time',-3700,740)
    wind=node('ScalarParameter',-3700,1010,parameter_name='Chop',default_value=.28)
    wet=node('ScalarParameter',-3700,1270,parameter_name='Dry',default_value=1.)
    args=dict(SeaPos=wp,EyePos=cp,AgeS=tm,Chop=wind)
    wave="""
float2 p=float2(SeaPos.xy)*.01;
float dst=length(float3(EyePos)-float3(SeaPos))*.01;
float f=1.-smoothstep(48.,135.,dst);
float t=AgeS;
float c=.66+1.13*saturate(Chop);
float a=dot(p,float2(.128,.137))-t*1.354;
float b=dot(p,float2(.353,-.155))-t*1.946;
float e=dot(p,float2(-.239,.772))-t*2.819;
"""
    wpo=custom(wave+"""
float h=(.106*sin(a)+.071*sin(b)+.045*sin(e)+.019*sin(2.*e-.93))*c*f;
return 100.*float3(.077*cos(a)*c*f,.042*cos(b)*c*f,h);""",args,3,-762,2042)
    send(wpo,'WORLD_POSITION_OFFSET')
    def uv(code,y):
        return custom('float2 p=float2(SeaPos.xy)*.01;float t=AgeS;return '+code+';',dict(SeaPos=wp,AgeS=tm),2,-2630,y)
    x1=uv('p/29.833-float2(.0238,.0193)*t',-346)
    x2=uv('float2(.846*p.x-.534*p.y,.534*p.x+.846*p.y)/10.23-float2(.022,.067)*t',105)
    x3=uv('float2(.611*p.x+.792*p.y,.611*p.y-.792*p.x)/3.917-float2(.043,.073)*t',490)
    shelf=uv('(p+1024.)/4096.',931)
    a1=tex('T_Estuary_N',x1,-367)
    a2=tex('T_Estuary_N',x2,10)
    a3=tex('T_Estuary_N',x3,311)
    crest=tex('T_Estuary_M',x1,665)
    foam=tex('T_Estuary_M',x2,1090)
    level=tex('T_Height_H',shelf,1481)
    nc=wave+"""
float2 gradient=.106*cos(a)*float2(.128,.137)+.071*cos(b)*float2(.353,-.155)
    +(.045*cos(e)+.038*cos(2.*e-.93))*float2(-.239,.772);
float2 n2=float2(.846*N2.x+.534*N2.y,.846*N2.y-.534*N2.x);
float2 n3=float2(.611*N3.x-.792*N3.y,.792*N3.x+.611*N3.y);
float2 d=.235*float2(N1.xy)+.21*n2+.15*n3*(1.-.73*smoothstep(43.,123.,dst));
float attenuation=1.-smoothstep(146.,850.,dst)*.79;
return normalize(float3((-gradient*.895+d)*c*attenuation,1.));"""
    normal=custom(nc,dict(**args,N1=a1,N2=a2,N3=a3),3,-625,765)
    code=wave+"""
float bed=Level.r*256.-40.;
float space=min(min(p.x+1024.,3072.-p.x),min(p.y+1024.,3072.-p.y));
float depth=lerp(23.,max(0.,-bed),smoothstep(0.,22.,space));
float turb=smoothstep(.07,4.9,depth);
float deep=smoothstep(2.,22.,depth);
float3 surf=float3(.047,.182,.172);
float3 depthColor=lerp(float3(.017,.112,.119),float3(.005,.038,.061),deep);
float3 base=lerp(surf,depthColor,turb);
float mottling=saturate(.29*A.r+.33*A.b+.38*B.r);
base*=.772+.451*mottling;
float shore=1.-smoothstep(.06,1.46,depth);
float chop=A.b*.49+B.b*.46+.154*cos(e+2.*B.r-.28*t);
float white=smoothstep(.922,.984,chop)*saturate(.23+1.12*Chop);
float wash=smoothstep(.54,.98,.33*A.g+.37*B.g+.19*B.b+shore*.751);
float shallows=saturate(shore*(.08+.89*wash)+white*(.49+.51*B.r));
float3 colour=lerp(base,float3(.707,.79,.77),shallows);
float rough=.174+.064*Chop+.067*(1.-Dry)+.049*(B.g-.38)+.36*shallows;
return float4(colour,saturate(rough));"""
    col=custom(code,dict(**args,A=crest,B=foam,Level=level,Dry=wet),4,-653,30)
    spec=node('Constant',-183,1273,r=.342)
    send(spec,'SPECULAR')
    emit(col,normal)

def lantern():
    start('Silk')
    vc=node('VertexColor',-1699,-497)
    dawn=node('ScalarParameter',-1750,0,parameter_name='Night',default_value=.28)
    wp=node('WorldPosition',-1750,310)
    col=custom("""
float lines=sin(P.z*2.93)*sin(P.x*2.184+P.y*2.734);
float val=.864+lines*.064;
return max(float3(.041,.019,.007),float3(C.rgb))*val;""",dict(P=wp,C=vc),3,-682,-136)
    lamp=custom("""
float folds=.83+.115*sin(P.z*.985);
return (float3(C.rgb)+float3(.212,.027,.006))*folds*(.067+2.18*Night);""",dict(P=wp,C=vc,Night=dawn),3,-660,350)
    send(col,'BASE_COLOR');send(lamp,'EMISSIVE_COLOR')
    send(node('Constant',-341,705,r=.817),'ROUGHNESS')
    save()

ocean()
lantern()
u.log('READY160 estuary and lights')
