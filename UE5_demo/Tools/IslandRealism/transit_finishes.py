"""Follow graph.py. Transit materials use local UVs even when moving in a turn.
Keep oxidation for exposed structures and use fine wear on brushed aluminium,
laminated safety glass and polymer seats.
"""
def coat(name,steel,rough,wear):
    start(name)
    props(mat,tangent_space_normal=True)
    uv=node('TextureCoordinate',-3400,0,coordinate_index=0)
    vc=node('VertexColor',-2730,600)
    x=custom('return float2(P)*float2(.41,.69);',dict(P=uv),2,-2470,0)
    y=custom('return float2(.8*P.x-.5*P.y,.5*P.x+.8*P.y)*.252;',dict(P=uv),2,-2460,470)
    scan=tex('T_Iron_M',x,220)
    tiny=tex('T_Iron_N',x,500)
    marks=tex('T_Weather_M',y,750)
    dirt=tex('T_Fracture_M',y,1030)
    expression="""
float3 pigment=max(float3(C.rgb),.008);
float streak=.011*sin(773.*P.y+cos(4.04*P.x))+.008*sin(392.2*P.y+.76*sin(11.3*P.x));
float wear=$W;
float patina=wear*(smoothstep(.6,.91,.78*B.b+.31*B.r+.32*A.b)*.36+min(1.,D.b+D.g*.23)*.23);
float scuffs=smoothstep(.74,.96,B.r*.6+.53*A.r)*.22*wear;
float rough=$R+.102*(A.r-.56)+.123*(B.g-.48)+patina*.31;
float3 base=pigment*clamp(.97+.29*wear*(A.g-.51)+.23*(B.r-.46)+streak,.76,1.17);
base*=1.-patina;
base+=scuffs*float3(.29,.275,.25);
return float4(base,clamp(rough,.19,.83));""".replace('$W',str(wear)).replace('$R',str(rough))
    col=custom(expression,dict(C=vc,P=uv,B=marks,A=scan,D=dirt),4,-710,0)
    norm=custom('return normalize(float3(float2(N.xy)*.126,1.));',dict(N=tiny),3,-732,820)
    metal=node('Constant',-698,1030,r=steel)
    emit(col,norm,metal)
def glazing():
    start('SafetyGlass')
    shade=next(getattr(u.MaterialShadingModel,k) for k in dir(u.MaterialShadingModel) if k.replace('_','').upper()=='MSMUNLIT')
    # All panes are closed solids. Rendering the back face a second time
    # would stack its full grazing reflection on the near face.
    props(mat,two_sided=False,blend_mode=u.BlendMode.BLEND_TRANSLUCENT,shading_model=shade)
    uv=node('TextureCoordinate',-3460,0,coordinate_index=0)
    f=node('Fresnel',-2540,550)
    dust=tex('T_Weather_M',custom('return float2(T)*.47;',dict(T=uv),2,-2480,120),200)
    a=custom('return clamp(.041+.18*pow(saturate(F),.71)+.062*smoothstep(.54,.89,B.r+.113*B.g),.033,.29);',dict(B=dust,F=f),1,-625,-100)
    tint=custom('return float3(.016,.027,.031)*(.45+.78*F+.33*B.g);',dict(F=f,B=dust),3,-622,500)
    send(a,'OPACITY');send(tint,'EMISSIVE_COLOR')
    save()

coat('Brushed',.594,.398,.594)
coat('Enamel',.093,.487,.361)
glazing()
u.log('READY160 transit finishes')
