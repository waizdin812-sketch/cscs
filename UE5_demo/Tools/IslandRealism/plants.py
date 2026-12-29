"""Append to graph.py to import vegetation and physical ground clutter."""
def plantmat(label,masked):
    start('Wild_'+label)
    props(mat,tangent_space_normal=True,used_with_instanced_static_meshes=True,two_sided=masked)
    if masked:
        foliage()
        props(mat,opacity_mask_clip_value=.297 if label!='leaf' else .377)
    coord=node('TextureCoordinate',-2010,400)
    var=node('PerInstanceRandom',-1490,832)
    prefix='T_Wild_'+label
    base=tex(prefix+('_A' if masked else '_C'),coord,0)
    bump=tex(prefix+'_N',coord,312)
    if masked:
        # Break up even rows and hedge colours without changing the scan UV.
        a='float3(.91,1.02,.81)' if label=='leaf' else 'float3(.87,1.018,.829)'
        color=custom("""
float f=Var;
float3 c=float3(Source.rgb);
float3 tint=lerp(float3(.76,.847,.709),float3(1.23,1.083,.908),f);
float3 yellow=dot(c,float3(.31,.55,.14))*float3(1.03,.754,.357);
return saturate(lerp(c*"""+a+"""*tint,yellow,.243*smoothstep(.736,1.,f)));
""",dict(Source=base,Var=var),3,-704,-52)
        send(base,'OPACITY_MASK','A')
        send(custom('return saturate(float3(C.rgb)*float3(.57,.65,.38));',dict(C=color),3,-356,387),'SUBSURFACE_COLOR')
        # Wind acts on the twig clusters, independently of the bark. Use
        # world coordinates so adjacent cards travel as one leafy bough.
        if label=='leaf':
            world=node('WorldPosition',-1616,1232)
            time=node('Time',-1616,1473)
            shift=custom("""
float3 p=float3(W)*.01;
float wave=sin(p.x*.828+p.y*.652+T*1.51)+.393*sin(p.z*1.81-p.y+.84*p.x+3.02*T);
return float3(.876,.484,.221)*wave*(1.17+.82*Var);
""",dict(W=world,T=time,Var=var),3,-657,1101)
            send(shift,'WORLD_POSITION_OFFSET')
    else:
        color=custom('return float3(C.rgb)*(.71+.45*Var);',dict(C=base,Var=var),3,-711,-69)
    send(color,'BASE_COLOR')
    send(bump,'NORMAL')
    send(node('Constant',-417,620,r=.726 if masked else .847),'ROUGHNESS')
    send(node('Constant',-417,817,r=.206 if masked else .289),'SPECULAR')
    save()
    return mat

def mesh(key,row,masters):
    path=dest+'/Meshes/'+key
    if lib.does_asset_exist(path):asset=lib.load_asset(path)
    else:
        ui=props(u.FbxImportUI(),import_mesh=True,import_as_skeletal=False,import_materials=False,
                 import_textures=False,automated_import_should_detect_type=False,mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH)
        props(ui.static_mesh_import_data,combine_meshes=True,auto_generate_collision=False,generate_lightmap_u_vs=False)
        task=props(u.AssetImportTask(),filename=str(root/(key+'.fbx')),destination_path=dest+'/Meshes',
                   options=ui,automated=True,replace_existing=False,save=False)
        tools.import_asset_tasks([task])
        asset=task.get_objects()[0]
    assert asset.get_name()==key,(key,asset.get_name())
    slots=[str(k.material_slot_name) for k in asset.get_editor_property('static_materials')]
    assert len(slots)==len(row['materials']),(key,slots)
    for j,name in enumerate(slots):
        tag=next((k for k in row['materials'] if k in name),row['materials'][j])
        asset.set_material(j,masters[tag])
    assert lib.save_loaded_asset(asset,False)
    box=asset.get_bounding_box()
    h=box.max.z-box.min.z
    u.log('SPECIMEN160 '+key+' '+str(slots)+' height='+str(h)+' base='+str(box.min.z))
    assert 98.5<h<101.5,key

def pasture():
    start('Wild_sward')
    foliage()
    props(mat,tangent_space_normal=False,two_sided=True,used_with_instanced_static_meshes=True)
    coord=node('TextureCoordinate',-2010,400)
    var=node('PerInstanceRandom',-1901,738)
    fade=node('PerInstanceFadeAmount',-1477,1784)
    world=node('WorldPosition',-1878,1104)
    vn=node('VertexNormalWS',-1878,-507)
    time=node('Time',-1878,1352)
    color=custom("""
float tip=saturate(1.-UV.y);
float2 p=float2(W.xy)*.01;
float patch=.51+.27*sin(.73*p.x-.54*p.y)+.18*sin(p.x*.312+p.y*.794);
float3 fresher=lerp(float3(.053,.106,.023),float3(.128,.183,.046),patch);
float3 straw=lerp(float3(.185,.143,.058),float3(.347,.299,.138),saturate(Var));
float3 rgb=lerp(fresher,straw,smoothstep(.68,.98,UV.x+.12*(Var-.5)));
return rgb*(.46+.81*tip)*(.73+.53*Var+.27*(UV.x-.4));
""",dict(UV=coord,W=world,Var=var),3,-718,-117)
    send(color,'BASE_COLOR')
    send(custom('return float3(C.rgb)*float3(.61,.611,.343);',dict(C=color),3,-343,355),'SUBSURFACE_COLOR')
    send(node('Constant',-509,578,r=.81),'ROUGHNESS')
    send(node('Constant',-509,801,r=.153),'SPECULAR')
    send(custom('return normalize(float3(N.xy*.54,abs(N.z)*.43+.854));',dict(N=vn),3,-740,-578),'NORMAL')
    send(fade,'OPACITY_MASK')
    send(custom("""
float3 p=float3(W)*.01;
float wave=sin(p.x*.82-p.y*.693+T*1.76)+.567*sin(p.y*2.7+T*3.61);
float tip=saturate(1.-UV.y);
return float3(.928,.536,-.08)*wave*tip*tip*(.728+1.049*Var);
""",dict(UV=coord,Var=var,W=world,T=time),3,-684,1208),'WORLD_POSITION_OFFSET')
    save()
    return mat

def landscape():
    data=json.loads((root/'flora.json').read_text())
    masters={key:plantmat(key,value) for key,value in data['maps'].items()}
    masters['sward']=pasture()
    for key,row in sorted(data['meshes'].items()):mesh(key,row,masters)
    u.log('READY160 plants')
landscape()
