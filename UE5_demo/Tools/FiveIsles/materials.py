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

def geology(pos,vn,vc,texcoord,flags,film,grain):
    # The terrain grid passes its world metre coordinates in UV2 and 2
    # in UV3.y. Authored cliffs, stone walls and other props share some
    # slots, but retain their own charts and their own surface profiles.
    # The *same function* runs across all adjacent terrain materials.
    # Switching a triangle's majority slot must not cut through a hillside.
    region=custom("""
float3 p=float3(P)*.01;
return float2(.00517*p.x-.00403*p.y,.00418*p.x+.00483*p.y)+p.z*float2(.00459,.00191);
""",dict(P=pos),2,-3320,-1550)
    blanket=tex('T_FI_Weather_M',region,-1520)
    warped=custom("""
float3 p=float3(P)*.01;
float2 uv=float2(.0231*p.x-.02979*p.y,.01848*p.x+.02883*p.y);
return uv+float2(.01811,.02179)*p.z+.78*(Cover.rb-.5);
""",dict(P=pos,Cover=blanket),2,-2900,-1024)
    folds=tex('T_FI_Granite_M',warped,-1140)
    mixture=custom("""
float3 p=float3(P)*.01;
float3 n=normalize(float3(N));
float3 c=max(.001,float3(Colour.rgb));
float chroma=(c.g-.49*c.r-.51*c.b)/max(.095,c.r+c.g+c.b);
float erosion=.19*(Cover.g-.48)+.14*(Band.r-.51);
float turf=smoothstep(.058,.195,chroma+erosion);
float ore=1.-smoothstep(.62,.93,n.z+.63*erosion);
float salt=smoothstep(.027,.241,c.r-c.b+.43*erosion)*(1.-smoothstep(3.41,11.47,p.z+1.97*erosion));
float cliff=max(ore,(1.-turf)*(1.-salt));
float grid=(abs(Use.y-2.)<.008&&length(float2(A)-p.xy)<6.01)?1.:0.;
return float4(grid,cliff,salt*(1.-ore),turf*(1.-ore));
""",dict(P=pos,N=vn,Colour=vc,Use=flags,A=texcoord,Cover=blanket,Band=folds),4,-1310,-1762)
    plane=custom("""
float3 p=float3(P)*.01;
float2 uv=float2(.184*p.x-.187*p.y,.172*p.x+.196*p.y);
return uv+.15*(Band.rg-.5)+.71*(Cover.gb-.5);
""",dict(P=pos,Cover=blanket,Band=folds),2,-2440,-847)
    turf=tex('T_FI_Meadow_M',plane,-873)
    sprigs=tex('T_FI_Meadow_N',plane,-692)
    shore=tex('T_FI_Shoal_M',warped,-542)
    cliff=custom("""
float3 p=float3(P)*.01;
float2 uv=float2(-.023*p.y+.0376*p.x,.042*p.z+.008*p.x-.012*p.y);
return uv+.14*(Band.bg-.48)+.692*(Cover.rg-.56);
""",dict(P=pos,Band=folds,Cover=blanket),2,-2440,-440)
    bank=tex('T_FI_Weather_M',cliff,-375)
    # Independent vertical projections avoid a stretched grass pattern
    # on the south-facing and east-facing sides of the same outcrop.
    def exposure(axis,slot,scale):
        coord=custom("""
float3 p=float3(P)*.01;
float2 uv=float2(%s,p.z+.105*p.x-.072*p.y)*%.6f;
return uv+.24*(Band.rg-.47)+.52*(Cloud.gb-.45)+.137*(Face.br-.49);
"""%(axis,scale),dict(P=pos,Band=folds,Cloud=blanket,Face=bank),2,-1980,slot)
        return (tex('T_FI_Granite_M',coord,slot),tex('T_FI_Granite_N',coord,slot+133))
    x,xn=exposure('p.y-.151*p.z',-236,.16977)
    y,yn=exposure('p.x+.079*p.z',-1782,.14137)
    crag=custom("""
float3 n=normalize(float3(N));
float3 w=pow(abs(n),float3(3.,3.,3.));
w/=max(.001,w.x+w.y+w.z);
float3 stone=w.x*XFace+w.y*YFace+w.z*float3(Band);
float3 rock=stone;
rock.r+=.09*(Strata.r-.5);
float3 cover=lerp(float3(Turf),float3(Shore),Mix.z);
float3 m=lerp(cover,rock,Mix.y);
m.r+=.21*(Cloud.r-.52)+.145*(Cloud.b-.46);
m.b+=.118*(Cloud.g-.56);
return lerp(float3(Prop),saturate(m),Mix.x);
""",dict(N=vn,XFace=x,YFace=y,Band=folds,Strata=bank,Cloud=blanket,Turf=turf,Shore=shore,
         Mix=mixture,Prop=film),3,-644,-1057)
    relief=custom("""
float3 n=normalize(float3(N));
float3 w=pow(abs(n),float3(3.,3.,3.));
w/=max(.001,w.x+w.y+w.z);
float2 glade=float2(Turf.xy);
glade=float2(.706*glade.x+.708*glade.y,-.708*glade.x+.706*glade.y);
float2 stone=w.x*float2(XFace.xy)+w.y*float2(YFace.xy)+w.z*float2(XFace.y,-YFace.x);
float2 d=lerp(glade*.78,stone*1.41,Mix.y);
return lerp(float3(Prop),normalize(float3(d,sqrt(max(.08,1.-dot(d,d))))),Mix.x);
""",dict(N=vn,Turf=sprigs,XFace=xn,YFace=yn,Mix=mixture,Prop=grain),3,-674,-477)
    return crag,relief,blanket,bank,mixture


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
    terrain=idx in (98,100,101,102,103,104,105)
    if terrain:
        film,grain,blanket,shelf,mix=geology(pos,vn,vc,texcoord,flags,film,grain)
        args.update(Mat=film,Cloud=blanket,Layer=shelf,Blend=mix)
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
    if idx in (98,100,103):
        body+="""
float3 posm=float3(P)*.01;
float tilted=posm.z+.107*posm.x-.071*posm.y+1.24*(Cloud.r-.5)+1.37*(Layer.g-.4);
float bed=sin(.677*tilted)+.53*sin(2.21*tilted+Cloud.b*4.1);
float seam=1.-smoothstep(.05,.43,abs(bed+.21*(Air.g-.5)));
float wash=smoothstep(.27,.68,.51*Cloud.g+.49*Layer.r+.09*bed);
float lichen=smoothstep(.40,.70,Cloud.b+.12*Air.g)*smoothstep(.42,.91,n.z);
colour*=lerp(float3(.59,.57,.56),float3(1.07,1.055,1.02),wash);
colour*=1.-.376*seam*saturate(.98-n.z*.78);
colour=lerp(colour,colour*float3(.65,.83,.46),lichen*.48);
rough=clamp(rough+.105*seam,.24,.97);
"""
    if idx in (101,102,104,105):
        body+="""
float swale=smoothstep(.36,.65,.57*Cloud.b+.43*Layer.r-.16*(Cloud.r-.43));
float drypatch=smoothstep(.33,.68,.64*Cloud.g+.31*Air.b+.14*Layer.b);
colour*=lerp(float3(.61,.78,.71),float3(1.09,1.01,.92),swale);
colour*=lerp(float3(1.,1.,1.),float3(1.29,1.01,.82),drypatch*.63);
"""
    if terrain:
        # Compute this branch from the interpolated colour and shared
        # slope masks, independent of the majority slot of each facet.
        body+="""
float3 worldM=float3(P)*.01;
// Intersect joint sets across changing orientations. No constant-height
// bands: on cliffs one period of a bed would run all the way across a bay.
float2 cut=float2(.066*worldM.x+.043*worldM.y-.017*worldM.z,
                  .013*worldM.x-.021*worldM.y+.115*worldM.z);
cut+=1.039*(Cloud.gb-.5)+.212*(Layer.rg-.5)+.082*(t.rg-.5);
float2 root=floor(cut),sub=frac(cut);
float best=8.,second=9.,facet=0.;
[unroll] for (int j=-1;j<=1;++j) {
    [unroll] for (int i=-1;i<=1;++i) {
        float2 off=float2(i,j);
        float3 h=frac((root+off).xyx*float3(.1031,.1030,.0973));
        h+=dot(h,h.yzx+33.33);
        float2 pin=frac((h.xx+h.yz)*h.zy);
        float2 axis=off+.15+.7*pin-sub;
        float d2=dot(axis,axis);
        facet=d2<best?pin.x:facet;
        second=min(second,max(best,d2));best=min(best,d2);
    }
}
float gap=second-best;
float breakage=smoothstep(.244,.731,.53*Cloud.g+.52*Layer.b);
float fault=(1.-smoothstep(.009,.078,gap))*breakage;
float runoff=smoothstep(.212,.783,.42*Cloud.g+.374*Layer.r+.223*Layer.g);
float dunes=smoothstep(.34,.62,.41*Cloud.b+.451*Layer.r+.169*Air.g);
float sparse=smoothstep(.356,.654,.63*Cloud.g+.31*Air.b+.14*Layer.b);
float steepFace=1.-smoothstep(.416,.847,n.z);
float hue=smoothstep(.415,.67,.607*Cloud.b+.391*Layer.g)*smoothstep(.327,.872,n.z);
float3 flatTint=c*lerp(float3(.63,.73,.59),float3(1.14,1.03,.92),dunes);
flatTint*=lerp(float3(1.,1.,1.),float3(1.39,1.019,.823),sparse*.71);
float3 darkBed=lerp(float3(.037,.039,.046),float3(.074,.056,.041),Cloud.b);
float3 lightBed=lerp(float3(.27,.281,.283),float3(.234,.192,.141),Cloud.g);
float3 stoneTint=lerp(c,lerp(darkBed,lightBed,t.x),.37+.49*steepFace);
stoneTint*=lerp(float3(.421,.45,.506),float3(1.04,.987,.93),runoff);
stoneTint*=1.-(.57*fault+.215*breakage*(1.-facet))*saturate(1.1-n.z*.64);
stoneTint=lerp(stoneTint,stoneTint*float3(.564,.848,.428),hue*.81);
float3 groundTint=lerp(flatTint,stoneTint,Blend.y);
groundTint*=lerp(float3(.726,.871,.824),float3(1.,1.,1.),smoothstep(.34,2.794,worldM.z));
groundTint*=k*occ*(.82+.293*lerp(Air.r,Layer.b,Blend.y))*(1.-.186*streak*(1.-Blend.y));
colour=lerp(colour,groundTint,Blend.x);
rough=lerp(rough,clamp(t.y+.129*fault*Blend.y,.24,.97),Blend.x);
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
    if terrain:strength=.892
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
        if terrain:shift='min(3.3,Depth*.14)'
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
