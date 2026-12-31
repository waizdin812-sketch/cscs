# Run as a UE PythonScript commandlet, after IslandRealism/graph.py. Sources
# are the newly baked surfaces in Art160 plus the slot declarations.
dest='/Game/Weathered/Isles'
import re

def scalar(key,initial,y):
    return node('ScalarParameter',-1120,y,parameter_name=key,default_value=float(initial))

def sampled(key,uv,y):
    obj=node('TextureSampleParameter2D',-1280,y,
        sampler_type=u.MaterialSamplerType.SAMPLERTYPE_MASKS,texture=texture('T_FI_Weather_M'),
        sampler_source=u.SamplerSourceMode.SSM_CLAMP_WORLD_GROUP_SETTINGS,parameter_name=key)
    wire(uv,obj,'UVs')
    return obj

def paint(idx,title,scan,metres,strength,metal):
    start(title)
    pos=node('WorldPosition',-3900,20)
    vn=node('VertexNormalWS',-3900,350)
    texcoord=node('TextureCoordinate',-3900,700,coordinate_index=2)
    flags=node('TextureCoordinate',-3900,1030,coordinate_index=3)
    vc=node('VertexColor',-3900,1330)
    crest=idx in (101,102,103,104,105,107,109)
    water=idx==108
    glass=idx==111
    time=node('Time',-3900,1660)
    if water or glass:
        props(mat,blend_mode=u.BlendMode.BLEND_TRANSLUCENT)
    if water:
        uv=custom('return float2(A)/6.9+float2(.028,.014)*T;',dict(A=texcoord,T=time),2,-2570,30)
    else:
        uv=custom('return float2(A)/%.7f;'%metres,dict(A=texcoord),2,-2570,30)
    stain=custom('return float2(A)*float2(.127,.089)+float2(.011,.019)*float2(A.y,-A.x);',dict(A=texcoord),2,-2460,490)
    patch=custom('return float2(.423*P.x-.271*P.y,.271*P.x+.423*P.y)*.01;',dict(P=pos),2,-2400,930)
    film=tex('T_FI_'+scan+'_M',uv,40)
    grain=tex('T_FI_'+scan+'_N',uv,310)
    tide=tex('T_FI_Weather_M',stain,580)
    flake=tex('T_FI_Snow_M',patch,850)
    bump=tex('T_FI_Snow_N',patch,1120)
    weatheruv=custom('return saturate((float2(P.xy)*.01+5120.)/12288.);',dict(P=pos),2,-2420,1710)
    snow=sampled('Coverage',weatheruv,1440)
    origin=node('VectorParameter',-3240,2020,parameter_name='PrintCenter',default_value=u.LinearColor(.0,.0,0.,0.))
    track=custom('return (float2(P.xy)-float2(O.xy))/6400.+.5;',dict(P=pos,O=origin),2,-2420,2020)
    tread=sampled('Footprints',track,1770)
    # Snow has a separate live field from falling flakes. Cleared lanes get
    # darker, wet wheel tracks. Steep and covered faces never fill.
    args=dict(Geo=vn,Use=flags,Storm=snow,Drift=flake,Air=tide,Tread=tread,TQ=track)
    cover=custom("""
float up=normalize(float3(Geo)).z;
float low=saturate(Use.x);
float wet=low*saturate(Storm.g*1.24);
float sun=0.58+0.35*Geo.y-0.14*Geo.x;
float cm=lerp(Storm.b,Storm.r,saturate(sun))*40.;
float drifts=.61+.69*Air.r+.34*(Air.b-.5)-.19*Geo.y;
float tracks=(1.-smoothstep(.42,.499,max(abs(TQ.x-.5),abs(TQ.y-.5))))*Tread.r;
float warmth=max(Use.x-1.,0.);
cm=max(0.,cm*drifts-warmth*4.6);
float top=smoothstep(.28,.76,up);
float full=low*top*smoothstep(0.,3.8,cm+1.86*(Drift.r-.5)+1.22*(Air.g-.5)-.5);
full*=smoothstep(.012,.3,cm);
return float3(full*(1.-.87*tracks),saturate(wet+full*tracks),saturate(cm/38.));
""",args,3,-488,1110)
    args=dict(P=pos,Geo=vn,Pigment=vc,Mat=film,Chalk=cover,Air=tide,Drift=flake,Use=flags)
    body="""
float3 n=normalize(float3(Geo));
float3 c=max(float3(Pigment.rgb),.005);
float3 t=float3(Mat);
float k=t.x*1.82+.11;
float age=saturate(.56*Air.g+.38*Air.r+.32*Air.b-.23);
float streak=smoothstep(.31,.89,Air.g)*(1.-abs(n.z));
float contact=(1.-smoothstep(.04,.88,Use.y))*saturate(Use.x)*streak;
float rough=t.y;
float occ=.32+.68*t.z;
float3 colour=c*k*occ*(.86+.24*Air.r);
colour*=1.-.17*streak-.39*contact;
"""
    if idx in (79,80,81,82,84,86,87,88,93,94,95,98,99,100,121):
        body+="""
float damage=smoothstep(.59,.86,age+.16*(1.-occ));
colour=lerp(colour,colour*float3(.59,.61,.36),damage*.52);
colour=lerp(colour,colour*float3(1.31,1.17,.99),smoothstep(.4,.66,Air.b)*.46);
rough+=.13*damage;
"""
    if crest:
        body+="""
float altitude=P.z*.01;
float slab=1.-smoothstep(.42,.83,n.z);
float shore=1.-smoothstep(.3,2.8,altitude);
colour=lerp(colour,colour*float3(.6,.71,.73),shore*.61);
colour*=.72+.49*Air.b;
colour=lerp(colour,lerp(float3(.089,.084,.073),float3(.29,.27,.24),t.x)*occ,slab*.76);
"""
    if idx in (90,91,92):
        body+="""
float patina=smoothstep(.52,.89,age+max(t.y-.38,0.)*.37);
colour=lerp(colour,colour*float3(.93,.62,.45),patina*.54);
"""
    if idx in (106,120):
        body+="""
colour*=.67+.53*Air.g;
colour*=1.-.32*smoothstep(.24,.89,age);
"""
    if water:
        body+="""
colour=lerp(colour,float3(.13,.32,.33),.07+t.x*.12);
rough=.075+t.y*.26;
"""
    if glass:
        body+="""
colour=colour*.25+float3(.03,.05,.07);
rough=.12;
"""
    body+="""
float wet=Chalk.y*saturate(.3+.72*Air.b+.13*n.z);
colour*=1.-.26*wet;
rough=lerp(rough,.11,wet*.94);
float3 powder=float3(.79,.853,.908)*(.8+.36*Drift.r)*(.94+.06*Air.r);
powder=lerp(powder*float3(.85,.91,1.),powder,saturate(.45+Chalk.z));
colour=lerp(colour,powder,Chalk.x);
return float4(saturate(colour),clamp(lerp(rough,.74+.12*Drift.g,Chalk.x),.05,.98));
"""
    col=custom(body,args,4,20,0)
    nrm=custom("""
float3 n=normalize(float3(Geo));
float3 tx=abs(n.z)>.68||abs(n.x)<=abs(n.y)?float3(1.,0.,0.):float3(0.,1.,0.);
tx=normalize(tx-n*dot(n,tx));
float3 ty=cross(n,tx);
float2 g=float2(Grain.xy)*%.4f;
float3 d=tx*g.x+ty*g.y;
d=lerp(d,float3(Bump.xy,0.)*.45,Chalk.x);
return normalize(n+d*(1.-Chalk.y*.46));
"""%strength,dict(Geo=vn,Grain=grain,Chalk=cover,Bump=bump),3,-16,820)
    metallic=custom('return %.4f*(1.-Chalk.x);'%metal,dict(Chalk=cover),1,24,1310)
    if water or glass:
        op=custom('return saturate(%.3f+.055*Grain.g+Chalk.x*.77);'%(.73 if water else .139),
                  dict(Grain=film,Chalk=cover),1,-370,2560)
        send(op,'OPACITY')
    if idx in (110,118,123,124,108,111,119):
        glow=scalar('Light',.13,2470)
        factor={110:'(.16+Lamp*3.7)',118:'1.26',123:'(.12+Lamp*6.2)',124:'2.9',108:'.16',111:'(.18+.12*Lamp)',119:'.39'}[idx]
        lum=custom('return float3(Base.rgb)*'+factor+';',dict(Base=col,Lamp=glow),3,6,2340)
        send(lum,'EMISSIVE_COLOR')
    if idx not in (111,112,113,114,115,116,117,118,122,123,124):
        local=scalar('SnowHeight',0.,2830)
        # Cap displacement on walking surfaces and carry the rest of the
        # pack in shoulder geometry and lighting. Slight branch deflection.
        shift='min(3.3,Depth*.14)' if idx in (82,106,120,101,102,103,104,105) else 'min(11.,Depth*.38)'
        if idx==109:shift='(-min(12.,Depth*.42)+sin(P.x*.05+P.y*.01+T*1.66)*1.61)'
        if water:shift='sin(.01*P.x+.014*P.y+T*1.84)*2.0+sin(.04*P.x-.022*P.y+T*2.)*.93'
        lift=custom('return float3(0.,0.,('+shift+')*saturate(Use.x)*smoothstep(.33,.86,Geo.z));',
            dict(Depth=local,P=pos,Geo=vn,Use=flags,T=time),3,-45,2760)
        send(lift,'WORLD_POSITION_OFFSET')
    emit(col,nrm,metallic)
for row in (root/'IslesFinishes.inl').read_text().splitlines():
    if row.startswith('FI('):
        n,name,_,tile,metres,strength,metal=re.fullmatch(r'FI\((.*)\)',row).group(1).split(', ')
        paint(int(n),name,tile,float(metres),float(strength),float(metal))
u.log('READY183 independent surfaces')
