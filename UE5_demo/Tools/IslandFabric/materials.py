"""Run with UE 5.6 PythonScript commandlet in a copy of Ridge. Output /Game/Cape/Lanwan."""
from pathlib import Path
import unreal as u
lib=u.EditorAssetLibrary
tools=u.AssetToolsHelpers.get_asset_tools()
mel=u.MaterialEditingLibrary
dest='/Game/Cape/Lanwan'
refresh=set()
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))/'Art/Fabric'
def setp(o,**kw):
    for k,v in kw.items():o.set_editor_property(k,v)
    return o
def get(name):
    path=dest+'/LW_'+name
    if name in refresh or not lib.does_asset_exist(path):
        task=setp(u.AssetImportTask(),filename=str(root/('LW_'+name+'.png')),destination_path=dest,
                  replace_existing=name in refresh,automated=True,save=False)
        tools.import_asset_tasks([task])
        ob=lib.load_asset(task.imported_object_paths[0])
        refresh.discard(name)
        if name=='Displays':
            setp(ob,srgb=True,compression_settings=u.TextureCompressionSettings.TC_DEFAULT,never_stream=True)
        else:
            setp(ob,srgb=False,compression_settings=u.TextureCompressionSettings.TC_MASKS)
        assert lib.save_loaded_asset(ob,False)
    return lib.load_asset(path)
def node(cls,x,y,**kw):
    return setp(mel.create_material_expression(mat,getattr(u,'MaterialExpression'+cls),x,y),**kw)
def wire(a,b,k='',channel=''):
    assert mel.connect_material_expressions(a,channel,b,k),k
def send(a,k,channel=''):
    assert mel.connect_material_property(a,channel,getattr(u.MaterialProperty,'MP_'+k)),k
def custom(code,inputs,dimension,x,y):
    expr=node('Custom',x,y,code=code,output_type=getattr(u.CustomMaterialOutputType,'CMOT_FLOAT'+str(dimension)),
        inputs=[setp(u.CustomInput(),input_name=k) for k in inputs])
    for k,v in inputs.items():wire(v,expr,k)
    return expr
def mask(a,rgb,y):
    expr=node('ComponentMask',-240,y,r=rgb,g=rgb,b=rgb,a=not rgb)
    wire(a,expr)
    return expr
def store():
    mel.recompile_material(mat)
    assert lib.save_loaded_asset(mat,False)
    u.log('BUILT '+mat.get_name())
def sample(name,uv,scale,x,y):
    a=node('Multiply',x-250,y)
    wire(uv,a,'A')
    wire(node('Constant2Vector',x-460,y+90,r=scale[0],g=scale[1]),a,'B')
    b=node('TextureSample',x,y,texture=get(name),sampler_type=u.MaterialSamplerType.SAMPLERTYPE_MASKS)
    wire(a,b,'UVs')
    return b

# The first two UVs are reserved for legacy islands and map-space coordinates.
# UV2 = metres in plane, UV3 = exposure and use classification. No per-instance MIDs.
profiles={
 'Brick':('Clay',(.61,.48),0.,1.),
 'Masonry':('Cast',(.91,.91),0.,.89),
 'Plaster':('Render',(1.12,1.12),0.,.9),
 'Tile':('Clay',(.72,.97),0.,.80),
 'Oak':('Grain',(2.8,.38),0.,.93),
 'Timber':('Grain',(2.8,.38),0.,1.07),
 'Setts':('Cast',(.91,.91),0.,1.03),
 'Metal':('Enamel',(.24,.24),.54,.85),
 'Satin':('Enamel',(.28,.28),.06,1.07),
 'Graphite':('Shell',(.19,.19),.01,1.),
 'Porcelain':('Enamel',(.21,.21),0.,.78),
 'Boards':('Grain',(2.31,.326),0.,.84),
 'Upholstery':('Flax',(.18,.18),0.,1.),
 'Tuff':('Tuff',(1.16,1.16),0.,1.),
 'Loam':('Loam',(.84,.84),0.,1.06),
 'Refractory':('Clay',(.443,.401),0.,1.02),
 'Glazed':('Enamel',(.27,.27),0.,.82),
 'LoopPile':('Pile',(.52,.52),0.,1.),
 'Acoustic':('Fibre',(.6,.6),0.,1.),
 'Worktop':('Grain',(2.8,.38),0.,1.),
 'Webbing':('Flax',(.18,.18),0.,1.),
 'Concourse':('Mosaic',(.83,.83),0.,1.),
}
common="""
float2 uv = float2(Metric);
float2 world = float2(Plan)*4096.-1024.;
float2 fw = max(fwidth(uv),0.00001);
float3 p = float3(Fine);
float3 col = float3(Paint);
float gloss = p.b;
float relief = p.g;
float exposure = saturate(UseData.x);
float travel = saturate(-UseData.y)*(1.-smoothstep(.16,.82,abs(uv.x)));
float2 batchUV = floor(world/float2(13.2,19.1));
float3 bh=frac(batchUV.xyx*float3(.1031,.1030,.0973));
bh+=dot(bh,bh.yzx+33.33);
float batch=frac((bh.x+bh.y)*bh.z);
float local=Broad.r-.5;
float intensity = p.r-.5;
"""
def joints(w,h,gap,stagger):
    return f"""
float2 size=float2({w},{h});
float2 lay=uv/size;
lay.x+=frac(floor(lay.y)*{stagger});
float2 unit=frac(lay);
float2 edge=min(unit,1.-unit)*size;
float2 grout=1.-smoothstep({gap}*.5-fw*.55,{gap}*.5+fw*.55,edge);
float visible=1.-smoothstep(.22,.9,max(fw.x/size.x,fw.y/size.y));
float joint=max(grout.x,grout.y)*visible;
float3 ph=frac(floor(lay).xyx*float3(.1031,.1030,.0973));
ph+=dot(ph,ph.yzx+33.33);
float fired=frac((ph.x+ph.y)*ph.z)-.5;
relief=lerp(relief,.03,joint);
"""
codes={
 'Concourse':joints(1.2,.6,.004,0.)+"""
// Precast terrazzo panels align with the stair datum. Inlaid strips divide
// the pours. Footfall burnishes a pair of cross-aisles and the route to the
// stair. The sheltered window edge retains its original satin finish.
float2 crossing = min(abs(uv-float2(0.,-3.62)),abs(uv-float2(0.,4.65)));
float aisle = min(max(crossing.x,-uv.y*-1.-4.64),crossing.y);
float walked = 1.-smoothstep(.29,1.23,aisle+.122*local);
float2 divider = abs(frac((uv+1.8)/3.6)-.5)*3.6;
float2 edgeBand = 1.-smoothstep(.006-.55*fw,.006+.55*fw,divider);
float band=max(edgeBand.x,edgeBand.y)*visible;
float speck = saturate(.95+.16*local+intensity*.94+.116*fired-.18*joint);
float3 base = lerp(float3(.79,.801,.793),float3(.871,.817,.746),batch);
col=col*lerp(base*speck,float3(.34,.344,.292),band);
gloss=clamp(gloss+.068-.086*walked+.064*fired+.31*joint-.075*band,.24,.77);
relief=.47+.37*(relief-.5)-.103*joint+.045*band;
""",
 'LoopPile':joints(.5,.5,.0019,0.)+"""
// Quarter-turn carpet tiles cut from one roll. Flattening at the chair
// tracks follows the backed-out wheels at the two long edges of the table.
float pileDir = frac(.5*(floor(lay.x)+floor(lay.y)))*2.;
float nap = dot(float2(.21,.33),float2(p.r-.5,p.g-.5));
float band=abs(abs(uv.y)-1.195+.064*local);
float castor=(1.-smoothstep(.14,.49,band))*(1.-smoothstep(1.05,1.66,abs(uv.x)));
float rip = 1.-smoothstep(.002,.012,max(fw.x,fw.y));
col*=(.97+intensity*.67+local*.36+fired*.104-.11*joint-.067*castor
    +rip*lerp(-nap,nap,pileDir));
gloss=.842-.097*castor+.13*(gloss-.78);
relief=.51+(relief-.5)*.51-.18*joint;
""",
 'Acoustic':joints(1.2,.6,.018,0.)+"""
// A mineral fibre panel seated on exposed white T profiles.
float face=1.-joint;
float edgeLight=1.-smoothstep(.009,.021,min(edge.x,edge.y));
col*=lerp(1.021,.968+.034*fired-.30*edgeLight*visible+.61*intensity,face);
gloss=lerp(.408,.866+intensity*.229,face);
relief=lerp(.72,relief*.52+.06,face);
""",
 'Worktop':"""
// Clear finish over a continuous ash veneer. Polish follows the contact band
// at the keyboard lip and the path to the mouse, on the upper surface only.
float deskFront=1.-smoothstep(.019,.197,abs(uv.y+.34+local*.044));
float reachable=1.-smoothstep(.4,.59,abs(uv.x+.03));
float mouseEdge=1.-smoothstep(.037,.092,abs(length((uv-float2(.27,-.12))*float2(.85,1.))-.112));
float hand=saturate(deskFront*reachable+.356*mouseEdge)*saturate(UseData.y);
float fibre=smoothstep(.12,.74,p.r);
col*=float3(.89,.815,.697)*(1.+intensity*1.19+local*.423-.036*hand);
gloss=clamp(.434+.68*(gloss-.48)-.091*hand,.29,.64);
relief=.47+(relief-.5)*.29+fibre*.023;
""",
 'Webbing':"""
float weaveVisible=1.-smoothstep(.001,.004,max(fw.x,fw.y));
float2 woven=sin(uv*float2(1745.329,1308.997));
float threads=saturate(max(woven.x,woven.y)*2.+.41);
col*=.895+.177*intensity+weaveVisible*(threads*.29-.126);
gloss=.726+.109*intensity;
relief=.467+.122*threads*weaveVisible+.14*(relief-.5);
""",
 'Boards':joints(1.26,.146,.0026,.361)+"""
// Staggered plank ends. Wear follows the path from the threshold to the sitting area.
float3 board = lerp(float3(.37,.239,.132),float3(.63,.444,.259),saturate(.53+fired*.69));
col*=board*(1.+.93*intensity+.41*local-.33*joint);
// Signed transverse distance is interpolated in metres. Evaluate the wear per
// pixel so a broad face can have both a polished path and unworn corners.
float route=1.-smoothstep(.18,.64,abs(UseData.y+.073*local));
gloss=lerp(.51,.39,route)+.38*(gloss-.64)+.126*joint;
relief=.43*relief+.33-.116*joint;
""",
 'Upholstery':"""
// Weft contrast disappears when a pixel covers more than a yarn.
float fibre=1.-smoothstep(.00062,.0021,max(fw.x,fw.y));
col*=.957+intensity*(.29+.92*fibre)+local*.41;
gloss=.808+(gloss-.816)*(.46+.54*fibre);
relief=.5+(relief-.5)*(.29+.71*fibre);
""",
 'Tuff':"""
// Moisture wicks into the rough foundation. North-facing faces dry slowly.
float damp=(1.-smoothstep(.04,.46,UseData.y-.23*local))*(1.-.58*exposure);
float lichen=smoothstep(.47,.67,Broad.r+.18*intensity)*damp;
col*=float3(.80,.818,.842)*(1.+intensity*.928+local*.588);
col=lerp(col*(1.-.245*damp),float3(.119,.143,.078)*(.79+.94*intensity),lichen*.78);
gloss-=.144*damp;
""",
 'Loam':"""
float bank=smoothstep(.024,.29,UseData.y+.06*local);
float soilWet=saturate(.81*(1.-bank)+.11*local);
col*=float3(.893,.814,.748)*(1.+intensity*1.32+local*.521-.17*soilWet);
gloss-=.149*soilWet;
""",
 'Refractory':"""
// The firing chamber, spalls and chimney are meshed independently.
float charLayer=saturate(UseData.y+intensity*.23+local*.35);
col*=lerp(float3(.841,.578,.431),float3(.179,.124,.093),charLayer)*(1.+.816*intensity+.62*local);
gloss=lerp(gloss,.91,charLayer);
""",
 'Glazed':joints(.30,.15,.0031,0.)+"""
col*=lerp(float3(.883,.921,.929)*(1.+.24*intensity+.058*fired),float3(.458,.432,.419),joint);
gloss=lerp(.281+.081*intensity,.744,joint);
relief=.5+(relief-.5)*.071-.148*joint;
""",
 'Tile':joints(.224,.336,.006,.5)+"""
float lap=1.-smoothstep(.0,.12,unit.y);
relief=lerp(relief,.85,lap*visible);
col*=float3(.65,.68,.68)*(1.+.82*intensity+.25*fired+.44*local-.29*joint-.13*lap*visible);
""",
 'Brick':joints(.24,.075,.010,.5)+"""
float3 clay=lerp(float3(.224,.071,.038),float3(.48,.211,.108),saturate(.64+fired*.86+local*1.2));
clay*=1.+intensity*.87+local*.54;
col*=lerp(clay,float3(.37,.319,.256)*(1.+.35*intensity),joint);
gloss+=.095*joint;
""",
 'Setts':joints(.60,.30,.007,.5)+"""
col*=lerp(float3(.44,.427,.4)*(1.+intensity+.27*fired+.67*local),float3(.135,.126,.112),joint);
gloss+=joint*.096;
""",
 'Masonry':"""
col*=float3(.52,.51,.478)*(1.+intensity*.94+local*.55);
if(UseData.y>1.5) {
"""+joints(2.8,1.90,.011,0.)+"""
col*=1.+fired*.115-.24*joint;
}
""",
 'Plaster':"""
col*=float3(.79,.771,.716)*(1.+intensity*.74+local*.76);
relief=.5+(relief-.5)*.44;
""",
 'Oak':"""
col*=float3(.73,.56,.395)*(1.+intensity*1.22+local*.61);
relief=.5+(relief-.5)*.52;
""",
 'Timber':"""
col*=float3(.86,.73,.61)*(1.+intensity*1.32+local*.72);
""",
 'Metal':"""
col*=float3(.66,.68,.71)*(1.+intensity*.69+local*.16);
relief=.5+(relief-.5)*.16;
""",
 'Satin':"""
col*=.88+intensity*.63+local*.12;
relief=.5+(relief-.5)*.13;
""",
 'Graphite':"""
col*=.87+intensity*.52;relief=.5+(relief-.5)*.12;
""",
 'Porcelain':"""
col*=.94+intensity*.27;relief=.5+(relief-.5)*.058;
"""}
sill="""
// Window drain ends, at the two lower corners of a standard bay. Upper spandrels are sheltered.
float2 bay=float2(abs(frac((uv.x+1.4)/2.8)-.5)*2.8,uv.y);
float drop=.745-bay.y;
float trail=saturate(1.-abs(bay.x-UseData.y+.033*local)/(.035+.042*saturate(drop)));
trail*=smoothstep(0.,.12,drop)*(1.-smoothstep(.19,.72,drop))*exposure;
col*=1.-trail*(.166+.46*intensity);
gloss-=.046*trail;
"""
# Perturb in the actual surface plane so reflected, rotated and sloped parts use the same relief.
normal="""
float3 px=ddx(float3(Centimetres));
float3 py=ddy(float3(Centimetres));
float3 nn=normalize(float3(GeomNormal));
float3 r1=cross(py,nn);
float3 r2=cross(nn,px);
float det=dot(px,r1);
float3 gradient=sign(det)*(ddx(Relief)*r1+ddy(Relief)*r2);
float3 slope=gradient/max(abs(det),.00001);
return normalize(nn-slope*min(1.,.65/max(.001,length(slope))));
"""
for name,(tex,size,metal,roughness) in profiles.items():
    label='M_'+name+'Built'
    if lib.does_asset_exist(dest+'/'+label):
        mat=lib.load_asset(dest+'/'+label)
        mel.delete_all_material_expressions(mat)
    else:mat=tools.create_asset(label,dest,u.Material,u.MaterialFactoryNew())
    setp(mat,two_sided=True,tangent_space_normal=False)
    if name=='Webbing':
        setp(mat,blend_mode=u.BlendMode.BLEND_MASKED,opacity_mask_clip_value=.31)
    uv,use=[node('TextureCoordinate',-2150,i*280,coordinate_index=i) for i in (2,3)]
    if name=='Webbing':
        apertures=custom("""
        float2 mm=float2(Metric)*float2(1745.329,1308.997);
        float2 thread=sin(mm);
        float gap=saturate(max(thread.x,thread.y)*2.65+.98);
        float hide=smoothstep(.87,2.35,max(fwidth(mm).x,fwidth(mm).y));
        return lerp(gap,1.,hide);
        """,dict(Metric=uv),1,-551,-685)
        send(apertures,'OPACITY_MASK')
    plan=custom('return (float2(Cm.xy)*.01+1024.)/4096.;',dict(Cm=node('WorldPosition',-2610,80)),2,-2150,100)
    if name=='Setts':
        # Long road strips reach far enough for half-float UVs to alias at walking distance.
        uv=custom('return abs(N.z)>.68 ? float2(Cm.xy)*.01 : float2(Local);',
                  dict(Cm=node('WorldPosition',-2610,260),N=node('VertexNormalWS',-2560,560),Local=uv),2,-1820,365)
    fine=sample(tex,uv,(1/size[0],1/size[1]),-1250,-200)
    # Two projections at unrelated scales, the coarse one continuous across construction joints.
    macro=custom('return float2(Plan)*4096.+float2(.32,-.51)*Cm.z*.01;',dict(Plan=plan,Cm=node('WorldPosition',-2450,1260)),2,-1900,1130)
    broad=sample(tex,macro,(1/11.7,1/13.4),-1250,1150)
    args=dict(Fine=fine,Broad=broad,Metric=uv,Plan=plan,UseData=use,Paint=node('VertexColor',-1160,270),
              Dryness=node('ScalarParameter',-1160,610,parameter_name='Dry',default_value=1.))
    code=common+codes[name]
    if name in ('Brick','Plaster','Masonry'):code+='if(UseData.y>.3 && UseData.y<1.4){'+sill+'}\n'
    code+="""
col*=1.+.027*travel;
gloss=clamp(gloss*ROUGH-.235*travel,.15,.97);
float wet=exposure*saturate(1.-Dryness);
return float4(saturate(col*(1.-wet*.28)),max(.094,gloss*(1.-wet*.85)));
""".replace('ROUGH',str(roughness))
    result=custom(code,args,4,-650,40)
    send(mask(result,True,0),'BASE_COLOR')
    send(mask(result,False,220),'ROUGHNESS')
    send(node('Constant',-270,368,r=metal),'METALLIC')
    amp=.37 if name in ('Brick','Setts') else .16 if name=='Masonry' else .09
    amp={'Tuff':.47,'Loam':.63,'Refractory':.25,'Glazed':.11,
         'Boards':.145,'Upholstery':.034,'LoopPile':.113,'Acoustic':.21,
         'Worktop':.069,'Webbing':.043,'Concourse':.138}.get(name,amp)
    height=custom(common+codes[name]+f'return relief*{amp};',args,1,-774,780)
    send(custom(normal,dict(Centimetres=node('WorldPosition',-975,1400),GeomNormal=node('VertexNormalWS',-979,1640),Relief=height),3,-350,840),'NORMAL')
    store()

def console_finish():
    global mat
    label='M_ConsoleBuilt'
    if lib.does_asset_exist(dest+'/'+label):
        mat=lib.load_asset(dest+'/'+label)
        mel.delete_all_material_expressions(mat)
    else:mat=tools.create_asset(label,dest,u.Material,u.MaterialFactoryNew())
    setp(mat,two_sided=False)
    ui=node('TextureSample',-1640,-20,texture=get('Displays'),sampler_type=u.MaterialSamplerType.SAMPLERTYPE_COLOR)
    uv=node('TextureCoordinate',-1680,470,coordinate_index=0)
    wire(uv,ui,'UVs')
    # The key legends share the sheet but receive no backlight. An IPS monitor
    # has a low-reflectance front film, the etched keys are comparatively matte.
    color=custom("""
    float glass = 1.-step(.8445,Coords.y);
    return float4(float3(Source)*lerp(1.,.19,glass),lerp(.548,.222,glass));
    """,dict(Source=ui,Coords=uv),4,-864,60)
    emitted=custom("""
    float glass = 1.-step(.8445,Coords.y);
    float f = saturate(abs(dot(normalize(float3(Eye)),normalize(float3(N)))));
    return float3(Source)*glass*(.132+.273*sqrt(f));
    """,dict(Source=ui,Coords=uv,N=node('VertexNormalWS',-1430,880),Eye=node('CameraVectorWS',-1480,1130)),3,-570,950)
    send(mask(color,True,110),'BASE_COLOR')
    send(mask(color,False,390),'ROUGHNESS')
    send(emitted,'EMISSIVE_COLOR')
    store()

console_finish()

def plot_finish():
    global mat
    label='M_PlotBuilt'
    if lib.does_asset_exist(dest+'/'+label):
        mat=lib.load_asset(dest+'/'+label)
        mel.delete_all_material_expressions(mat)
    else:mat=tools.create_asset(label,dest,u.Material,u.MaterialFactoryNew())
    setp(mat,two_sided=False)
    atlas=node('TextureSample',-1620,90,texture=get('Displays'),sampler_type=u.MaterialSamplerType.SAMPLERTYPE_COLOR)
    coords=node('TextureCoordinate',-1850,320,coordinate_index=0)
    wire(coords,atlas,'UVs')
    # Reverse the linework on dark CAD views for dry ink plots on uncoated stock.
    printed=custom("""
    float4 q=float4(float3(Source),1.);
    float2 cell=floor(float2(At)*float2(4.,2048./288.));
    float k=cell.y*4.+cell.x;
    float3 paperTint=float3(.91,.864,.753);
    float ink=1.-smoothstep(.015,.57,dot(q.rgb,float3(.23,.66,.11)));
    float reverse=1.-step(.1,min(abs(k-1.),abs(k-8.)));
    return paperTint*lerp(.084,.944,lerp(1.-ink,ink,reverse));
    """,dict(Source=atlas,At=coords),3,-750,90)
    send(printed,'BASE_COLOR')
    send(node('Constant',-220,310,r=.766),'ROUGHNESS')
    store()

plot_finish()

def copy_source(source,name):
    target=dest+'/M_'+name+'Built'
    if lib.does_asset_exist(target):
        assert lib.delete_asset(target)
    return lib.duplicate_asset(source,target)

# The centre courses are laid along the swept strip. Keep authored edge falloff and
# tangent-space aggregate relief, with independent road repairs and wheel paths.
for name,source in [('Tar','/Game/Cape/M_Tar'),('Roadbed','/Game/Field/M_Roadbed')]:
    mat=copy_source(source,name)
    old=mel.get_material_property_input_node(mat,u.MaterialProperty.MP_BASE_COLOR)
    base_rough=mel.get_material_property_input_node(mat,u.MaterialProperty.MP_ROUGHNESS)
    geom=mel.get_material_property_input_node(mat,u.MaterialProperty.MP_NORMAL)
    assert old and base_rough and geom
    metric=node('TextureCoordinate',-2050,2180,coordinate_index=2)
    strip=node('TextureCoordinate',-2050,2370,coordinate_index=0)
    wet=node('ScalarParameter',-920,2790,parameter_name='Dry',default_value=1.)
    fine=sample('Road',metric,(1/1.6,1/1.6),-1350,1840)
    wide=custom("return float2(Pos.xy)*.01;",dict(Pos=node('WorldPosition',-2420,1760)),2,-2020,1700)
    repair=sample('Cast',wide,(1/28.1,1/17.3),-1390,1440)
    wheels=('''
float across=Track.x*4.;
float wheel=abs(frac((across+.13)/3.64)-.5)*3.64;
float polished=1.-smoothstep(.19,.46,abs(wheel-.804));
float verge=smoothstep(.338,.485,abs(frac(Track.x)-.5));
float3 mixIn=lerp(float3(.095,.098,.096),float3(.245,.193,.114),verge*.37);
float3 binder=lerp(mixIn,Source.rgb,.60);
''' if name=='Roadbed' else '''
float across=Track.x*5.8;
float wheel=abs(frac(across/3.43)-.5)*3.43;
float polished=1.-smoothstep(.15,.395,abs(wheel-.788));
float3 binder=lerp(float3(.064,.068,.073),Source.rgb,.44);
''')
    new=custom(wheels+"""
float repair=smoothstep(.493,.53,Spread.r);
float fleck=1.+1.23*(Chips.r-.49);
float3 col=binder*fleck*(.98+.065*repair-.054*polished);
float gloss=clamp(.45*OriginalGloss.r+.55*Chips.b-.076*polished+.056*(repair-.5),.35,.92);
return float4(saturate(col*(.68+.32*Dryness)),gloss*(.48+.52*Dryness));
""",dict(Track=strip,Source=old,OriginalGloss=base_rough,Chips=fine,Spread=repair,Dryness=wet),4,-350,1900)
    send(mask(new,True,1700),'BASE_COLOR')
    send(mask(new,False,2010),'ROUGHNESS')
    store()

# Retain the authored four-channel shore/rock/path mask, terrain normals and colour blending.
mat=copy_source('/Game/Cape/M_Tide','Tide')
old=mel.get_material_property_input_node(mat,u.MaterialProperty.MP_BASE_COLOR)
dry=mel.get_material_property_input_node(mat,u.MaterialProperty.MP_ROUGHNESS)
assert old and dry
plan=custom('return (float2(Cm.xy)*.01+1024.)/4096.;',dict(Cm=node('WorldPosition',-2760,3840)),2,-2300,3840)
masktex=node('TextureSample',-1510,3320,texture=lib.load_asset('/Game/Cape/Tide_R'),const_coordinate=1,sampler_type=u.MaterialSamplerType.SAMPLERTYPE_MASKS)
fine=sample('Road',plan,(2560,2560),-1410,3770)
broad=sample('Road',plan,(131,183),-1410,4150)
ground=sample('Courts',plan,(1,1),-1410,4620)
new=custom("""
float coverage=smoothstep(.08,.9,MaskMap.r);
float asphalt=.52+.68*RoadBed.r+.37*(Paving.r-.5);
float3 albedo=lerp(float3(Original),float3(Original)*asphalt+float3(.011,.009,.008)*RoadBed.r,coverage);
float rough=lerp(1.,clamp(.36+.69*RoadBed.b+.17*(Paving.r-.5),.58,1.12),coverage);
float3 weights=saturate(Yard.rgb*(1.13+.86*(Paving.g-.5)))*(1.-coverage);
float3 soil=float3(.245,.176,.107)*(.6+.81*RoadBed.g);
float3 gravel=float3(.355,.317,.25)*(.49+1.02*RoadBed.r);
albedo=lerp(lerp(lerp(albedo,soil,weights.r),gravel,weights.g),soil*.66,weights.b);
rough=lerp(rough,1.04-.18*weights.g,saturate(dot(weights,1.)));
return float4(albedo,rough*Dryness);
""",dict(Yard=ground,MaskMap=masktex,RoadBed=fine,Paving=broad,Original=old,Dryness=dry),4,90,3550)
send(mask(new,True,3760),'BASE_COLOR')
send(mask(new,False,4020),'ROUGHNESS')
store()
u.log('FABRIC_MATERIALS_READY')
