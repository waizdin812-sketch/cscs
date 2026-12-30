"""Append to graph.py when importing the fine cloth and animal data maps."""
def yarn(name,source,scale,depth,shade,roughness):
    start(name)
    uv=node('TextureCoordinate',-2140,274)
    dry=node('ScalarParameter',-1330,883,parameter_name='Dry',default_value=1.)
    col=node('VertexColor',-1640,40)
    geo=node('VertexNormalWS',-1725,916)
    world=node('WorldPosition',-2132,512)
    st=custom('return float2(UV)*'+str(scale)+';',dict(UV=uv),2,-1800,227)
    fine=tex('T_'+source+'_M',st,364)
    shadecode="""
float damp=saturate(1.-Dry);
float fibre=float(Pile.b)-.5;
float3 pigment=max(.003,float3(Pigment.rgb));
return float4(saturate(pigment*(1.+fibre*HUE)*(1.-.35*damp)),saturate(MATTE-.341*damp+.135*fibre));
""".replace('HUE',str(shade)).replace('MATTE',str(roughness))
    colour=custom(shadecode,dict(Pigment=col,Pile=fine,Dry=dry),4,-726,0)
    # Tangent axes follow this surface in motion. Normalise each safely
    # even when a narrow triangle is seen edge-on.
    normal=custom("""
float3 n=normalize(float3(BaseN));
float3 a=ddx(float3(Pos)),b=ddy(float3(Pos));
float3 ac=cross(n,a),bc=cross(b,n);
float2 u=ddx(float2(Q)),v=ddy(float2(Q));
float3 t=bc*u.x+ac*v.x;
float3 r=bc*u.y+ac*v.y;
float inv=rsqrt(max(1.e-11,max(dot(t,t),dot(r,r))))*sign(dot(a,bc));
return normalize(n-STR*inv*(t*(Pile.r-.5)+r*(Pile.g-.5)));
""".replace('STR',str(depth)),dict(BaseN=geo,Pos=world,Q=st,Pile=fine),3,-827,716)
    emit(colour,normal)
yarn('Bristle','Bristle',2.133,.472,.873,.78)
yarn('Twill','Twill',3.126,.621,.511,.796)
u.log('READY160 woven surfaces')
