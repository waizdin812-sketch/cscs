# Authoring of island architecture, streets, cliffs, beaches and vegetation.
# The same orientation defines UVs and the normal basis. For the vertical
# projection V points down, including on rotated and mirrored houses.
PROJECT="""
float3 p=float3(WorldCm)*.01;
float3 n=normalize(float3(Geo));
float3 ax=abs(n);
float3 tx=float3(1.,0.,0.);
float3 ty=float3(0.,1.,0.);
if (max(ax.x,ax.y)>ax.z) {
 tx=normalize(float3(-n.y,n.x,0.));
 ty=float3(0.,0.,-1.);
} else if (ax.z<.999 && ax.z>.53) {
 tx=normalize(float3(-n.y,n.x,0.));
 ty=normalize(cross(tx,n));
}
float2 uv=float2(dot(p,tx),dot(p,ty));
"""
# Texture axes should not turn with interpolated normals on rocks or mouldings.
FIXED="""
float3 p=float3(WorldCm)*.01;
float3 n=normalize(float3(Geo));
float3 ax=abs(n);
float3 tx=float3(1.,0.,0.),ty=float3(0.,1.,0.);
if(max(ax.x,ax.y)>ax.z) {
 tx=ax.x>ax.y?float3(0.,sign(n.x),0.):float3(-sign(n.y),0.,0.);
 ty=float3(0.,0.,-1.);
}
float2 uv=float2(dot(p,tx),dot(p,ty));
"""
def frame(body=FIXED):
    global wp,vn,xy,world,dry,vc,dist
    wp=node('WorldPosition',-3860,200)
    vn=node('VertexNormalWS',-3860,470)
    xy=custom(body+'return uv;',dict(WorldCm=wp,Geo=vn),2,-3240,0)
    world=custom('return (float2(W.xy)*.01+1024.)/4096.;',dict(W=wp),2,-3240,580)
    dry=node('ScalarParameter',-1580,3650,parameter_name='Dry',default_value=1.)
    vc=node('VertexColor',-1580,3910)
    dist=node('PixelDepth',-1580,4170)
def coord(source,expr,y):
    return custom('return '+expr+';',dict(Q=source),2,-2250,y)
def freq(scale,y,primary=None):
    return coord(primary if primary is not None else xy,'float2(Q)/%.7f'%scale,y)
def common():
    return dict(WorldCm=wp,Geo=vn,Dry=dry,Paint=vc,RangeCm=dist)
def erosion(args,primary=None):
    q=primary if primary is not None else xy
    args['Wash']=tex('T_Weather_M',freq(7.32,1540,q),1540)
    args['Wide']=tex('T_Weather_M',coord(q,'float2(.034*Q.x+.017*Q.y,.034*Q.y-.017*Q.x)',1830),1830)
    args['Oxide']=tex('T_Weather_M',coord(q,'float2(Q.x/4.6,Q.y/15.2)',2120),2120)
    cr=coord(q,'float2(.163*Q.x-.062*Q.y,.062*Q.x+.163*Q.y)',2410)
    args['Cut']=tex('T_Fracture_M',cr,2410)
    return tex('T_Fracture_N',cr,2700)
def scan(args,tag,key,q,y):
    for i,k in enumerate('CNM'):args[tag+k]=tex('T_'+key+'_'+k,q,y+245*i)
def luminance(key):
    return max(.015,sum(a*b for a,b in zip(meta[key]['mean'],(.299,.587,.114))))
def subst(code,**kwargs):
    for key,v in kwargs.items():code=code.replace('$'+key,str(v))
    assert '$' not in code
    return code
# Do not combine two different arrangements of bricks or roof tiles at a
# pixel. The alpha channel is a stable selection for a whole building.
SOLID="""
float pick=$MIX;
float3 raw=lerp(float3(AC.rgb),float3(BC.rgb),pick);
float3 m=lerp(float3(AM.rgb),float3(BM.rgb),pick);
float3 pigment=max(float3(Paint.rgb),.009);
float gray=dot(raw,float3(.299,.587,.114));
float quotient=clamp(gray/lerp($LA,$LB,pick),.14,2.65);
float3 tint=lerp(float3(1.,1.,1.),pigment/max(.06,dot(pigment,float3(.3,.59,.11))),.56);
float3 base=lerp(raw*tint,pigment*quotient,$KEEP);
float3 colour=base*lerp(.94,1.05,Wide.r)*(.84+.32*Wash.r)*lerp(1.,m.g,.70);
float wall=1.-smoothstep(.2,.7,abs(n.z));
float above=p.z-(Level.r*256.-40.);
float contact=(1.-smoothstep(.02,.58+Wash.b*.42,above))*wall;
float dirt=saturate(Wide.r*.59+Wash.r*.62+Wash.b*.21-.25);
float runoff=smoothstep(.52,.81,Oxide.g+.08*(Wash.b-.5))*wall;
float strength=saturate(.2+1.17*Wide.b+.5*(Wash.r-.5));
float cracks=saturate(Cut.r+.37*Cut.g)*smoothstep(.19,.7,dirt);
float wear=saturate(.42*Wash.b+.36*Wide.r+.48*(1.-m.b));
float rough=clamp(m.r*$ROUGH+.14*(Wash.b-.5),.19,.97);
float wet=saturate(1.-Dry);
"""
MATERIALS={
'wall':"""
float leach=runoff*(.34+.84*dirt);
float bloom=smoothstep(.52,.85,dirt+.14*Wash.b)*smoothstep(.35,.79,Wide.g);
colour*=1.-.31*leach-.56*cracks;
colour=lerp(colour,colour*float3(.40,.382,.294),saturate(contact*.86+dirt*.17));
colour=lerp(colour,float3(.105,.108,.059)*(.38+.92*Wash.b),bloom*.54);
rough=lerp(rough,.94,saturate(.34*dirt+.34*contact));
""",
'wood':"""
float bleach=smoothstep(.48,.84,dirt+.09*Wash.b);
colour=lerp(colour,dot(colour,float3(.31,.59,.1))*float3(1.1,1.03,.94),bleach*.64);
colour*=1.-.35*contact-.21*runoff-.22*Cut.b;
rough=lerp(rough,.88,.5*bleach);
""",
'roof':"""
float moss=smoothstep(.58,.79,dirt+.26*Wash.g)*smoothstep(.1,.9,abs(n.z));
colour=lerp(colour,float3(.076,.089,.038)*(.4+Wash.b),moss*.63);
colour*=1.-.28*smoothstep(.48,.87,Oxide.g)-.38*cracks;
""",
'metal':"""
float corrosion=smoothstep(.61,.87,dirt+.19*runoff+.09*contact+.16*Cut.b);
colour=lerp(colour,float3(.26,.094,.033)*(.3+1.4*Wash.b),corrosion*.7);
rough=lerp(.24+.39*rough,.91,corrosion);
""",
'floor':"""
float grout=saturate(1.5-1.15*m.g-.64*m.b);
float grime=saturate(.58*dirt+.48*grout+.29*Cut.g);
float scuff=smoothstep(.47,.8,Wash.g)*smoothstep(.15,.73,Wide.b);
colour*=1.-.54*cracks-.24*Cut.b-.14*scuff;
colour=lerp(colour,colour*float3(.53,.445,.35),grime);
rough=clamp(rough+.21*grime-.18*scuff,.22,.93);
wet*=.08;
""",
'stone':"""
float lichen=smoothstep(.5,.87,dirt+.16*Wash.b)*smoothstep(.18,.66,n.z);
colour=lerp(colour,float3(.154,.155,.067)*(.22+1.5*Wash.b),lichen*.46);
colour*=1.-.33*contact-.26*runoff-.55*cracks;
""",
}
FINAL="""
float rain=wet*(.17+.76*saturate(n.z))*(.48+.74*Wide.g);
colour*=1.-.42*rain;
rough=lerp(rough,.145,saturate(rain));
return float4(clamp(colour,.003,.91),clamp(rough,.1,.99));
"""
# Albedo and normal use the same scan and identical blend weight.
RELIEF="""
float pick=$MIX;
float3 t=lerp(float3(AN),float3(BN),pick);
float2 d=t.xy*$AMP;
float2 k=float2(BreakN.xy);
d+=float2(.934*k.x+.356*k.y,-.356*k.x+.934*k.y)*$GAP*smoothstep(.24,.69,Wide.r*.59+Wash.r*.62+Wash.b*.21-.25);
float3 bump=tx*d.x+ty*d.y;
return normalize(n*max(.34,t.z)+bump-n*dot(bump,n));
"""
def solid(name,kind,a,b,size,size2,keep,rough,strength,crack,blend='building'):
    start(name)
    proj=PROJECT if kind in ('roof','floor') else FIXED
    frame(proj)
    args=common()
    args['Variant']=(vc,'A')
    scan(args,'A',a,freq(size,0),0)
    scan(args,'B',b,freq(size2,740),740)
    br=erosion(args)
    args['Level']=tex('T_Height_H',world,3000)
    args['BreakN']=br
    mix={'building':'step(.51,Variant)','weather':'smoothstep(.33,.79,.56*Wash.r+.44*Wide.r)','single':'0.'}[blend]
    code=subst(proj+SOLID+MATERIALS[kind]+FINAL,LA=luminance(a),LB=luminance(b),MIX=mix,KEEP=keep,ROUGH=rough)
    norm=subst(proj+RELIEF,MIX=mix,AMP=strength,GAP=crack)
    n=custom(norm,{k:args[k] for k in ('WorldCm','Geo','Variant','AN','BN','Wash','Wide','BreakN')},3,-730,880)
    col=custom(code,{k:v for k,v in args.items() if k not in ('AN','BN','BreakN')},4,-730,0)
    metal=custom('return .48*(1.-smoothstep(.5,.88,G.r+.1*G.g));',{'G':args['Wash']},1,-500,1270) if kind=='metal' else None
    emit(col,n,metal)
PAVING="""
float3 p=float3(WorldCm)*.01;
float3 n=normalize(float3(Geo));
float dirt=saturate(.48*Wide.r+.51*Wash.r+.22*Wash.b-.11);
float damage=smoothstep(.39,.68,dirt+.092*(Oxide.b-.5));
float fractures=saturate(Cut.r+.45*Cut.g)*damage;
float wet=saturate(1.-Dry);
float film=wet*smoothstep(.32,.67,.63*Wide.g+.37*Wash.r+.12*Cut.g);
float pick=$MIX;
float3 raw=lerp(float3(AC.rgb),float3(BC.rgb),pick);
float3 m=lerp(float3(AM.rgb),float3(BM.rgb),pick);
float contrast=clamp(dot(raw,float3(.299,.587,.114))/lerp($LA,$LB,pick),.15,2.5);
float3 original=float3(Old.rgb);
float3 colour=lerp(raw,original*contrast,$KEEP);
float rough=clamp(m.r*.75+.17*Wash.b+.07,.30,.97);
"""
USE={
'tar':"""
// Guard paint stripes. Use the road's own lane coordinate, where available.
float paint=smoothstep(.31,.67,dot(original,float3(.299,.587,.114)));
float gutter=smoothstep(.26,.40,abs(Tex.x-.5));
float mud=smoothstep(.58,.83,dirt+.13*gutter+.08*Oxide.r);
colour*=.83+.29*Wide.r+.09*(Wash.b-.5);
colour=lerp(colour,colour*float3(1.23,.965,.69)+float3(.035,.024,.011),mud*.77);
colour*=1.-.68*fractures-.23*Cut.b;
float patch=smoothstep(.59,.63,Wide.g+.1*Oxide.r+.08*Cut.b);
colour*=.95+.085*Wash.r-.17*patch;
rough-=.085*patch;
colour=lerp(colour,original*(.8+.3*Wash.b)*(1.-.64*fractures),paint);
""",
'paving':"""
float pit=saturate(Cut.b+.39*Cut.g);
float edge=saturate(1.22-m.g-.35*m.b);
float accumulated=saturate(.54*dirt+.52*damage+.43*edge);
float lichen=damage*smoothstep(.49,.77,Wash.g+.23*edge);
colour=lerp(colour,colour*float3(.61,.505,.418),accumulated*.82);
colour=lerp(colour,float3(.12,.128,.076)*(.6+Wash.b),lichen*.45);
colour*=1.-.69*fractures-.31*pit;
rough=clamp(rough+.24*edge+.12*pit-.09*Oxide.g,.33,.98);
""",
'sand':"""
float tide=1.-smoothstep(.18,3.68,p.z+.64*(Wide.g-.5)+.14*Wash.b);
colour=lerp(raw*float3(1.47,1.22,.95),original*contrast,.17);
colour*=.79+.32*Wide.r+.12*Wash.b;
colour*=1.-.34*tide;
rough=lerp(.87,.28,tide);
""",
'soil':"""
float channel=smoothstep(.39,.79,dirt);
colour=lerp(raw*.84,original*contrast,.38);
colour*=.89+.22*Wide.r-.3*channel-.14*Cut.g;
rough=.93-.18*channel;
""",
}
PAVE_END="""
colour*=lerp(1.,m.g,.66)*(1.-.26*wet-.23*film);
rough=lerp(rough,.14,saturate(film+.21*wet));
return float4(clamp(colour,.004,.88),clamp(rough,.08,.98));
"""
def paving(name,kind,a,b,size,size2,keep,normal,crack):
    inherited=name not in ('Sand','Lane')
    start(name,'/Game/Ground142/M_'+name+'142' if inherited else None)
    frame(FIXED)
    args=common()
    args['Tex']=node('TextureCoordinate',-2530,3400,coordinate_index=0)
    if inherited:
        args['Old']=mel.get_material_property_input_node(mat,u.MaterialProperty.MP_BASE_COLOR)
        assert args['Old']
    else:args['Old']=vc
    scan(args,'A',a,freq(size,0),0)
    scan(args,'B',b,freq(size2,740),740)
    args['BreakN']=erosion(args)
    mix={'tar':'smoothstep(.57,.79,Wide.r*.54+Wash.r*.46)*.88',
         'paving':'smoothstep(.51,.77,Wide.r*.42+Wash.r*.58)*.37',
         'sand':'smoothstep(.48,.81,Wash.r*.67+Wide.r*.33)*.71',
         'soil':'smoothstep(.4,.64,Wide.r*.67+Wash.r*.33)*.84'}[kind]
    code=subst(PAVING+USE[kind]+PAVE_END,MIX=mix,LA=luminance(a),LB=luminance(b),KEEP=keep)
    norm=subst(FIXED+RELIEF,MIX=mix,AMP=normal,GAP=crack)
    n=custom(norm,{k:args[k] for k in ('WorldCm','Geo','AN','BN','Wash','Wide','BreakN')},3,-630,6700)
    col=custom(code,{k:v for k,v in args.items() if k not in ('AN','BN','BreakN')},4,-630,6000)
    emit(col,n)
# A continuous terrain surface. Two-level erosion and organic distribution
# are keyed off the elevation field, native forest centres and the route mask.
BIOME="""
float3 p=float3(WorldCm)*.01;
float3 n=normalize(float3(Geo));
float slope=1.-abs(n.z);
// Normal and colour use exactly the same multiscale weathering field.
// Break up the long bands across the island's rounded ridge crests.
float elevation=smoothstep(25.,163.,p.z);
float distant=smoothstep(4700.,31400.,RangeCm);
float plate=saturate(.66*Fold.r+.34*Fold.g+.38*(Basin.g-.5)+.22*(Wide.b-.5));
float friable=smoothstep(.226,.8,plate+.34*(Basin.b-.5)+.27*(Fine.b-.5));
float humid=saturate(.39*Fold.b+.41*Basin.b+.23*Wide.g+.117*(n.x-n.y));
float low=saturate(.44*Basin.b+.36*Region.g+.31*Route.b);
float litter=smoothstep(.12,.69,Basin.r+.51*(Fine.r-.5));
float grassZone=.64*Basin.g+.21*Wide.r+.15*Fine.r;
// Street surveys are projected vertically. Keep asphalt off a cliff
// where a new cutting or a stepped footpath replaces the original road.
float roadgrade=1.-smoothstep(.022,.078,slope);
float path=roadgrade*smoothstep(.19,.68,Route.r+.15*(Fine.b-.5));
float verge=roadgrade*smoothstep(.05,.49,Route.r+.28*(Fine.r-.46))*(1.-smoothstep(.48,.87,Route.r));
// Shoulders feather into gravel in reaction to bare patches and runoff.
float shoulder=smoothstep(.22,.84,Route.g+.357*(Fine.b-.5)+.458*(Wide.r-.5));
verge=max(verge,shoulder*.92*(1.-path));
float phase=p.z*(.98+.147*Fold.g)+.109*p.x+.157*p.y+9.41*Fold.r+1.41*Wide.g;
float strata=sin(phase+.861*sin(phase*.57+2.4*Fold.b)+.61*Fine.b)*.5+.5;
float outcrop=max(.81*Region.b,smoothstep(.03,.34,slope));
float rock=smoothstep(.53,.91,outcrop+.31*(Fine.r-.5)+.38*(Basin.g-.5)+.18*(Wide.r-.5)+.09*strata)*(1.-path);
rock*=1.-.77*friable*(1.-smoothstep(.22,.66,slope));
float grain=smoothstep(.21,.79,Fine.r*.56+Wide.r*.44);
float bare=smoothstep(.49,.72,.32*Wide.r+.23*Fine.r+.26*Basin.g+.18*low+.21*Region.r+.14*(Fine.b-.5));
float soil=saturate(.88*bare+Region.r*.79+verge*.97+.036*low);
float beach=(1.-smoothstep(1.46,3.24,p.z+.45*(Wide.r-.5)))*(1.-rock);
float drygrass=smoothstep(.47,.787,grassZone+.11*(Fine.b-.5)-.17*low+.10*slope);
float seam=smoothstep(.25,.67,Fine.r*.72+Wide.r*.28);
float axisMix=smoothstep(-.24,.24,abs(n.x)-abs(n.y));
float steep=smoothstep(.054,.27,slope);
float blocks=smoothstep(.14,.84,.58*plate+.42*Wide.g+.16*(Basin.b-.5)+.089*(Fine.g-.5));
float faceScale=lerp(.21,.78,distant)*(.78+.26*blocks);
"""
WILD=BIOME+"""
float3 blade=lerp(float3(Grass.rgb)*float3(.259,.464,.291),float3(DryGrass.rgb)*float3(.477,.453,.279),drygrass*.93);
blade*=lerp(float3(1.063,.919,.798),float3(.712,.856,.747),humid);
float3 shade=lerp(float3(Mud.rgb)*.96,float3(Trail.rgb)*.62,seam);
float3 turf=lerp(blade,shade,soil);
float3 fall=lerp(turf,float3(Litter.rgb)*float3(.475,.591,.57),litter*(.53+.42*grain));
float3 stone=lerp(float3(Cliff.rgb),lerp(float3(FaceY.rgb),float3(FaceX.rgb),axisMix),steep);
float3 outer=lerp(float3(Shelf.rgb),lerp(float3(BedY.rgb),float3(BedX.rgb),axisMix),steep);
stone=lerp(stone,outer,faceScale);
stone=lerp(stone,stone.bgr,.347)*(.49+.36*Wide.r+.11*Fine.b+.108*strata+.119*Fold.g);
stone*=lerp(float3(.698,.727,.821),float3(1.193,1.164,1.069),smoothstep(.19,.77,plate));
stone*=lerp(float3(.79,.858,.812),float3(1.28,1.18,1.05),smoothstep(.31,.765,Basin.g));
float colonised=smoothstep(.33,.76,.51*low+.23*Basin.g+.28*Fine.r+.27*Wide.r-.33*slope);
float seams=smoothstep(.4,.88,.421*Fold.g+.217*Wide.g+.189*Basin.b+.264*Fine.r-.127*n.x);
stone=lerp(stone,float3(Scree.rgb)*float3(.56,.61,.47),.42*colonised+.17*(1.-blocks));
stone=lerp(stone,blade*float3(.48,.494,.41),saturate(.693*seams+.281*humid*friable));
stone*=1.-.286*seams*smoothstep(.46,.91,humid);
float3 land=lerp(fall,stone,rock);
land=lerp(land,float3(Sand.rgb)*float3(1.46,1.25,1.08),beach);
land=lerp(land,float3(Farm.rgb)*.95,Region.a*.91);
land*=lerp(.76,1.131,plate)*(1.-.112*elevation);
land*=.79+.19*Wide.r+.29*Basin.g+.19*(Fine.b-.5)-.24*low-.26*litter;
float3 road=lerp(float3(Tarmac.rgb)*1.05,float3(Trail.rgb)*.93,verge);
road*=1.-.64*Fault.r*(.29+.7*Wide.b)-.25*Fault.b;
float3 colour=lerp(land,road,path);
float moisture=saturate(1.-Dry);
float water=smoothstep(.46,.76,.58*low+.29*Wide.r+.27*Fine.r+.14*Route.b)*moisture*(1.-steep);
colour*=1.-.134*Route.b*(1.-path)*(.43+.96*Fine.g);
float rough=lerp(.88,.76,path)-.35*water;
colour*=1.-.37*moisture-.24*water;
return float4(clamp(colour,.006,.81),clamp(rough-.31*water,.11,.96));
"""
WILD_NORMAL=BIOME+"""
float3 t=lerp(float3(NGrass),float3(NMud),soil*.93);
t=lerp(t,float3(NLitter),litter*(.53+.42*grain));
t=lerp(t,float3(NSand),beach);
t=lerp(t,float3(NFarm),Region.a);
t=lerp(t,float3(NRoad),path);
float3 bump=float3(t.xy,0.);
float3 rx=float3(0.,NX.x*sign(n.x),-NX.y);
float3 ry=float3(-NY.x*sign(n.y),0.,-NY.y);
float3 cliff=lerp(float3(NTop.xy,0.),lerp(ry,rx,axisMix),steep);
float3 bx=float3(0.,BigX.x*sign(n.x),-BigX.y);
float3 by=float3(-BigY.x*sign(n.y),0.,-BigY.y);
float3 slab=lerp(float3(BigTop.xy,0.),lerp(by,bx,axisMix),steep);
cliff=lerp(cliff,slab,faceScale);
bump=lerp(bump,cliff*lerp(1.48,.89,distant)+.22*float3(NMud.xy,0.),rock);
return normalize(n*.82+bump-n*dot(bump,n));
"""
def terrain():
    # Import the two freshly baked masks before constructing M_Tide.
    # Interchange imports during graph editing can leave TextureSample
    # without its texture in a game load even when editor reload succeeds.
    for key in ('T_Woodland_M','T_Routes_M'):
        texture(key)
    start('Tide')
    frame()
    plane=custom('return float2(W.xy)*.01;',dict(W=wp),2,-2720,100)
    # The rotation and low-frequency warp are in metres. The two cliff
    # scales are independent, so exposed faces do not form a tiled grid
    # when viewed from a climbing or banking aircraft.
    folded=custom("""float2 q=float2(World.xy)*.01;
        float2 seed=q+.167*float(World.z)*.01+7.1*sin(.0221*q.yx-.0118*q);
        return float2(.73*seed.x-.487*seed.y,.487*seed.x+.73*seed.y)/143.731;""",
        dict(World=wp),2,-2280,-510)
    args=dict(WorldCm=wp,Geo=vn,RangeCm=dist,Fold=tex('T_Weather_M',folded,-510),
              Basin=tex('T_Woodland_M',world,0),
              Region=(tex('/Game/Ground142/LW_ReliefMap',world,310,'M'),'RGBA'),
              Route=tex('T_Routes_M',world,620,'M'),
              Fine=tex('T_Weather_M',freq(6.13,940,plane),940),
              Wide=tex('T_Weather_M',coord(plane,'float2(.022*Q.x-.019*Q.y,.022*Q.y+.019*Q.x)',1250),1250))
    col=dict(args,Dry=dry,Fault=tex('T_Fracture_M',freq(7.94,1580,plane),1580))
    norm=dict(args)
    scans=[('Grass','Moss',2.42,'NGrass'),('DryGrass','Steppe',3.63,''),('Mud','Silt',2.15,'NMud'),
           ('Trail','Chip',2.83,''),('Litter','Needles',2.02,'NLitter'),('Cliff','Granite',5.05,'NTop'),
           ('Sand','Shore',2.27,'NSand'),('Tarmac','Rubber',4.72,'NRoad'),('Farm','Wheat',3.04,'NFarm'),
           ('Scree','Grit',3.16,'')]
    for i,(key,asset,size,nm) in enumerate(scans):
        y=1900+i*530
        uv=(custom("""float2 q=float2(Q);
            q+=.87*sin(q.yx*.137+q*.189)+1.843*sin(q*.136-q.yx*.084);
            return float2(.814*q.x-.581*q.y,.581*q.x+.814*q.y)/5.05;""",
            dict(Q=plane),2,-2170,y)if key=='Cliff' else freq(size,y,plane))
        col[key]=tex('T_'+asset+'_C',uv,y)
        if nm:norm[nm]=tex('T_'+asset+'_N',uv,y+250)
    for i,(key,axis) in enumerate([('X','float2(W.y*sign(N.x),-W.z)'),('Y','float2(-W.x*sign(N.y),-W.z)')]):
        y=7320+i*530
        uv=custom('float2 q='+axis+'*.01; return (q+.77*sin(q.yx*.37)+1.212*sin(q.yx*.113+q*.203)+2.16*sin(q.yx*.082-q*.117))/5.48;',dict(W=wp,N=vn),2,-2170,y)
        col['Face'+key]=tex('T_Granite_C',uv,y)
        norm['N'+key]=tex('T_Granite_N',uv,y+250)
    for i,(key,axis) in enumerate([('X','float2(W.y*sign(N.x),-W.z)'),
                                   ('Y','float2(-W.x*sign(N.y),-W.z)'),('Top','float2(W.xy)')]):
        y=8510+i*530
        uv=custom('float2 q='+axis+'''*.01;
            float2 w=q+6.31*sin(q.yx*.051-q*.067)+4.12*sin(.103*q.yx+.045*q);
            return w/float2(24.013,17.331);''',dict(W=wp,N=vn),2,-2170,y)
        col['Shelf' if key=='Top' else 'Bed'+key]=tex('T_Granite_C',uv,y)
        norm['Big'+key]=tex('T_Granite_N',uv,y+250)
    emit(custom(WILD,col,4,-700,400),custom(WILD_NORMAL,norm,3,-700,2850))
def execute():
    # Balanced vertex tint for everything which carries authored livery.
    for spec in (
        ('Masonry','wall','Cast','Mortar',3.86,3.17,.48,1.,1.,.64,'weather'),
        ('Brick','wall','Red','Wash',2.98,2.56,.33,.98,1.04,.38),
        ('Plaster','wall','Lime','Rose',3.17,3.72,.67,1.,.76,.58,'weather'),
        ('Timber','wood','Beams','Lath',1.45,1.67,.49,1.,.76,.09),
        ('Tile','roof','Slate','Clay',1.87,1.95,.30,1.,1.12,.13),
        ('Oak','wood','Ash','Pine',1.46,1.87,.71,1.,.53,0.),
        ('Metal','metal','Iron','Stone',2.87,1.07,.83,.86,.45,0.,'weather'),
        ('Rock','stone','Granite','Grit',4.45,3.65,.33,1.,1.14,.62,'weather'),
        ('Satin','metal','Iron','Stone',3.32,.93,.90,.76,.3,0.,'weather'),
        ('Porcelain','floor','Terrazzo','Terrazzo',2.63,2.63,.65,.83,.59,.24,'single'),
        ('Boards','floor','Deck','Pine',2.94,2.9,.34,.93,.74,.09),
        ('Glazed','floor','Porcelain','Quarry',2.17,2.48,.42,.72,.85,.19),
        ('Concourse','floor','Plaza','Terrazzo',3.06,2.65,.62,.8,.75,.4),
        ('Salt','wall','Rough','Lime',3.74,4.31,.78,.95,.84,.68,'weather'),
        ('Corrugated','metal','Tin','Tin',2.21,2.21,.62,.9,.87,.0,'single'),
        ('Gravel','stone','Grit','Chip',1.52,1.94,.26,1.,.95,.19,'weather'),
        ('Stucco','wall','Limewash','Cast',2.95,3.23,.65,.99,.79,.56,'weather'),
        ('Paver','floor','Pavement','Pavement',2.59,2.59,.52,.94,1.,.55,'single'),
        ('Green','stone','Moss','Steppe',2.21,2.94,.42,1.,1.,.0,'weather'),
        ('Loam','stone','Silt','Bed',1.94,2.35,.24,.91,1.,.0,'weather'),
    ):solid(*spec)
    for spec in (
        ('Tar','tar','Rubber','Patch',4.43,3.86,.38,.80,.89),
        ('Roadbed','tar','Rubber','Patch',4.81,3.19,.45,.82,.88),
        ('Setts','paving','Pavement','Cast',2.97,3.82,.39,1.07,.64),
        ('Apron','paving','Cast','Stone',3.87,2.19,.43,.94,.81),
        ('Lane','soil','Chip','Gravel',2.83,2.07,.28,1.,.36),
        ('Furrow','soil','Wheat','Bed',3.,2.62,.37,1.29,0.),
        ('Sand','sand','Shore','Gravel',2.27,2.89,.21,1.03,0.),
    ):paving(*spec)
    terrain()
    u.log('READY160 surfaces')
execute()
