# Run inside UE with the existing IslandFabric graph helpers prepended.
dest='/Game/Ground142'
root=root.parent/'Ground142'
for asset in ('ReliefMap','Fracture'):get(asset)
def rgba(tex):
    out=node('AppendVector',-700,4780)
    wire(tex,out,'A','RGB');wire(tex,out,'B','A')
    return out
def masks(asset,uv,scale,y):
    path=('/Game/Cape/Lanwan' if asset in ('Loam','Road','Litter','Cast') else dest)+'/LW_'+asset
    tex=lib.load_asset(path)
    assert tex,path
    coords=custom(f'return float2(Q)*{scale};',dict(Q=uv),2,-1660,y)
    sample=node('TextureSample',-1200,y,texture=tex,sampler_type=u.MaterialSamplerType.SAMPLERTYPE_MASKS,
                sampler_source=u.SamplerSourceMode.SSM_WRAP_WORLD_GROUP_SETTINGS)
    wire(coords,sample,'UVs')
    return sample
common142="""
float2 pos=float2(Meters);
float distFade=1.-smoothstep(18.,105.,DistanceCm*.01);
float wet=saturate(1.-Dryness);
float fleck=(Cut.r-.50)*.72+(Bits.r-.49)*.88;
float macro=Broad.a-.48;
float repair=smoothstep(.54,.572,Wide.a+.071*macro);
float chip=Cut.b*(.4+Wide.b);
float fractured=saturate(Wide.g*1.18+Cut.g*.43)*smoothstep(.15,.59,Broad.a);
float fracture=fractured*(.55+.45*distFade);
float dirt=saturate(Region.r+.46*macro+.13*(Wide.a-.55));
float basin=saturate(.53*Region.g+.6*Broad.a+.32*(Wide.a-.45));
float film=smoothstep(.57,.71,basin)*smoothstep(.09,.57,wet);
float3 c=float3(0.,0.,0.);
float height=0.;
float rough=.81;
"""
paved="""
float parts=1.+fleck+.41*macro-.39*fracture-.31*chip+.1*repair;
float3 binder=float3(.089,.094,.099)*parts;
float3 gravel=float3(.255,.215,.161)*(.64+.75*Wide.r+fleck*.78);
c=lerp(binder,gravel,dirt*.58);
rough=.75-.11*repair+.14*fracture+.11*chip+.19*(Bits.b-.5);
height=.21*fleck-.53*fracture-.17*chip+.078*repair;
"""
furrow="""
float ridge=cos(pos.x*6.283185/3.+.15*Wide.a);
float rows=.63*ridge+.22*sin(pos.x*24.+3.*Broad.a)+.15*sin(pos.x*39.+2.*Wide.a);
float3 dirtBed=float3(.126,.071,.037)*(.94+.26*rows+fleck+.62*macro);
dirtBed=lerp(dirtBed,float3(.32,.23,.144),chip*.36);
"""
terrain="""
float zone=smoothstep(.12,.84,Route.r);
float drysoil=saturate(.23+.52*macro+.28*(Wide.a-.5)+dirt*.73);
float steep=smoothstep(.29,.88,Region.b+.24*macro);
float3 leaf=clamp(float3(Humus.rgb)*1.3,.034,.56)*float3(.74,.86,.56);
float3 dust=clamp(float3(Earth.rgb),.048,.48)*float3(.98,.87,.69);
float3 stone=clamp(float3(Rock.rgb),.065,.51)*float3(.90,.91,.89);
float3 cover=lerp(leaf,dust,drysoil);
cover=lerp(cover,stone,steep);
float exposure=saturate(.91+macro*.35-.39*Region.g);
float3 wild=lerp(Original.rgb*(.91+.29*Wide.a+fleck*.49),cover*exposure,.31+.35*dirt+.22*steep);
wild=lerp(wild,dirtBed,Region.a);
float3 lane=lerp(Original.rgb*.92,c,.56);
float shore=smoothstep(.27,2.9,Elevation*.01);
c=lerp(Original.rgb,lerp(wild,lane,zone),shore);
height=lerp(.23*fleck+.24*(Earth.r+Humus.g)+.17*steep*Rock.r+.084*rows*Region.a,height,zone)*shore;
rough=lerp(clamp(OldR.r,.45,.94),lerp(.87+.05*drysoil,rough,zone),shore*.66);
film*=shore*(1.-steep)*lerp(.41,1.,zone);
"""
apron="""
float2 scale=float2(4.62,5.76);
float2 cell=pos/scale;
float2 span=max(fwidth(pos),.0001);
float2 edge=abs(frac(cell+.5)-.5)*scale;
float2 g=1.-smoothstep(.006-span*.5,.009+span*.6,edge);
float seam=max(g.x,g.y)*(1.-smoothstep(.055,.26,max(span.x,span.y)));
float tint=frac(52.982*frac(dot(floor(cell),float2(.06711,.00584))));
float shoulder=exp(-min(edge.x,edge.y)*13.);
float distress=saturate(.32+macro+.45*Wide.a+.22*Cast.g);
float3 slab=lerp(float3(.18,.18,.17),float3(.36,.34,.302),tint*.38+.22+macro*.27);
slab*=.95+.55*fleck+.53*(Cast.r-.5)-.31*fracture-.21*chip-.42*seam-.18*shoulder*distress;
float2 q=pos-float2(-671.,-715.);
float rut=exp(-pow((abs(q.x-.13*q.y)-1.37)/.26,2.))*smoothstep(-4.,1.,q.y)*(1.-smoothstep(8.,26.,q.y));
float row=1.-smoothstep(3.4,5.6,abs(pos.y+727.));
float tire=exp(-pow((abs(frac((pos.x+741.)/9.+.5)-.5)*9.-1.34)/.22,2.))*row*smoothstep(-826.,-810.,pos.x)*(1.-smoothstep(-745.,-738.,pos.x));
float rubber=saturate(rut+tire)*saturate(.74+1.24*macro+.52*fleck);
c=slab*(1.-.39*rubber);
height=.18*fleck-.48*fracture-.21*chip-.58*seam+.15*Cast.g;
rough=.78-.11*rubber+.1*seam+.18*(Cast.b-.5);
film=saturate(film+shoulder*wet*.24);
"""
finish="""
c*=1.-.32*wet-.21*film;
rough=lerp(rough*(1.-wet*.38),.14,.89*film);
height*=distFade*(1.-.84*film);
"""
for name in ['Tide','Tar','Roadbed','Setts','Apron','Lane','Furrow']:
    key='M_'+name+'142'
    inherit=name in ('Tide','Tar','Roadbed','Setts')
    if inherit:
        mat=lib.duplicate_asset('/Game/Cape/Lanwan/M_'+name+'Built',dest+'/'+key)
    else:mat=tools.create_asset(key,dest,u.Material,u.MaterialFactoryNew())
    assert mat,name
    cm=node('WorldPosition',-2690,5550)
    world=custom('return float2(W.xy)*.01;',dict(W=cm),2,-2220,5550)
    atlas=custom('return (float2(P)+1024.)/4096.;',dict(P=world),2,-1930,6000)
    spin=custom('return float2(.831*P.x-.556*P.y,.556*P.x+.831*P.y);',dict(P=world),2,-1940,7100)
    args=dict(Meters=world,Dryness=node('ScalarParameter',-1250,4510,parameter_name='Dry',default_value=.8 if name=='Tide' else 1.),
        DistanceCm=node('PixelDepth',-1320,4050),Region=rgba(masks('ReliefMap',atlas,1.,4800)),
        Cut=rgba(masks('Fracture',world,1/5.79,5240)),Wide=rgba(masks('Fracture',spin,1/14.67,5660)),
        Broad=rgba(masks('Fracture',world,1/63.81,6160)),Bits=masks('Road',spin,1/1.36,6700))
    if inherit:
        for param,prop in [('Original','BASE_COLOR'),('OldR','ROUGHNESS')]:
            old=mel.get_material_property_input_node(mat,getattr(u.MaterialProperty,'MP_'+prop))
            assert old
            args[param]=old
    code=common142+paved
    if name=='Tide':
        args.update(Route=node('TextureSample',-1300,7290,texture=lib.load_asset('/Game/Cape/Tide_R'),const_coordinate=1,sampler_type=u.MaterialSamplerType.SAMPLERTYPE_MASKS),
          Elevation=custom('return float(W.z);',dict(W=cm),1,-1830,7430),
          Earth=pine('Soil',world,(.43,.43),-1240,7900),Humus=pine('Forest',spin,(.31,.31),-1280,8370),Rock=pine('Granite',spin,(.19,.19),-1240,8790))
        code+=furrow+terrain
    elif name=='Apron':
        args['Cast']=masks('Cast',world,.47,7240)
        code+=apron.replace('pow((abs(q.x-.13*q.y)-1.37)/.26,2.)','pow(abs(abs(q.x-.13*q.y)-1.37)/.26,2.)').replace('pow((abs(frac((pos.x+741.)/9.+.5)-.5)*9.-1.34)/.22,2.)','pow(abs(abs(frac((pos.x+741.)/9.+.5)-.5)*9.-1.34)/.22,2.)')
    elif name=='Furrow':
        code+=furrow+'c=dirtBed; height=rows*.33+fleck*.43; rough=.89; film*=.31;'
    elif inherit:
        code+='c=lerp(Original.rgb*(1.+.35*fleck+.26*macro-.29*fracture),c,BLEND); rough=lerp(OldR.r,rough,.48);'.replace('BLEND','.12' if name=='Setts' else '.33')
    code+=finish
    finishNode=custom(code+'return float4(clamp(c,.003,.89),clamp(rough,.09,.98));',args,4,420,5410)
    send(mask(finishNode,True,5200),'BASE_COLOR')
    send(mask(finishNode,False,5650),'ROUGHNESS')
    if not inherit or name=='Tide':
        setp(mat,tangent_space_normal=False)
        relief=custom(code+'return height;',args,1,-218,6470)
        bumped=custom(normal,dict(Centimetres=cm,GeomNormal=node('VertexNormalWS',-355,7180),Relief=relief),3,428,6610)
        send(bumped,'NORMAL')
    store()
u.log('EARTH142 READY')
