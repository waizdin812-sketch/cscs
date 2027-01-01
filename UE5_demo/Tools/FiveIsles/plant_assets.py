"""Append to IslandRealism/graph.py for the UE PythonScript commandlet.
Import only the local silva collection. Source definitions in grove.py and
herbarium.py remain independent of the centre specimens and forecasts.
"""
dest='/Game/Weathered/Isles/Woods'
def grove_surface(label):
    leaf=label!='Furrow'
    grass=label=='Tussock'
    distant=label=='Crown'
    start('Isles'+label)
    props(mat,tangent_space_normal=False,used_with_instanced_static_meshes=True,two_sided=leaf)
    if leaf:
        foliage()
        props(mat,opacity_mask_clip_value=.256 if distant else .321 if not grass else .25)
    uv=node('TextureCoordinate',-2300,127)
    var=node('PerInstanceRandom',-2485,647)
    origin=node('WorldPosition',-2850,1084)
    axis=node('VertexNormalWS',-2321,1595)
    moment=node('Time',-2251,2191)
    prefix='T_Wild_Isles'+label
    film=tex(prefix+('_A' if leaf else '_C'),uv,10)
    grain=None if distant else tex(prefix+'_N',uv,306)
    field=custom('return saturate((float2(P.xy)*.01+5120.)/12288.);',dict(P=origin),2,-1974,1244)
    blanket=node('TextureSampleParameter2D',-1312,1231,
        sampler_type=u.MaterialSamplerType.SAMPLERTYPE_MASKS,texture=texture('T_Wild_IslesRime_M'),
        sampler_source=u.SamplerSourceMode.SSM_CLAMP_WORLD_GROUP_SETTINGS,parameter_name='Coverage')
    wire(field,blanket,'UVs')
    if leaf:
        fade=node('PerInstanceFadeAmount',-1500,871)
        if grass:
            # The two reed beds stay above the drifts. A shorter clump
            # bends under load and disappears as a whole so the cut
            # tips can never be suspended over a buried stem.
            mask=custom("""
int bladeIndex=(int)floor(UV.x*4.);
bool longGrass=UV.y<.5&&(bladeIndex==1||bladeIndex==2);
float depth=40.*lerp(Storm.b,Storm.r,.24+.54*V);
float soft=(UV.y>.5&&bladeIndex>0) ? .73 : 1.;
float cover=smoothstep((5.4+V*9.7)*soft,(16.4+V*21.6)*soft,depth);
return saturate(A*F*(longGrass?1.:1.-cover));
""",dict(A=(film,'A'),F=fade,UV=uv,Storm=blanket,V=var),1,-502,966)
        else:mask=custom('return saturate(A*F);',dict(A=(film,'A'),F=fade),1,-497,1023)
        send(mask,'OPACITY_MASK')
    # Storm.r and .b are the sunlit and sheltered snow depths, in 40 cm units.
    # Coarse crowns use albedo and branch height as the brush for silhouettes.
    dust='saturate(.19+abs(N.z)*.81)' if leaf else 'smoothstep(.52,.93,N.z)'
    if distant:dust='smoothstep(.008,.122,Base.g)'
    body="""
float3 p=float3(P)*.01;
float grain=.511+.217*sin(p.x*1.528-p.z*1.347+p.y*.617)+.199*sin(p.y*3.21-p.x*1.83+p.z*5.032);
float3 c=float3(Base.rgb);
float luma=dot(c,float3(.319,.553,.128));
float3 range=lerp(float3(.707,.823,.754),float3(1.218,1.107,.963),V);
float change=smoothstep(.68,1.,V)*(.021+luma*.89);
c*=range*(.867+.217*grain);
"""
    if leaf:
        body+="""
c=lerp(c,c*float3(1.36,.872,.692),saturate(change*1.62));
"""
    body+="""
float up="""+dust+""";
float wet=saturate(Storm.g*1.38);
float depth=lerp(Storm.b,Storm.r,.24+.54*grain)*40.;
float brush=smoothstep(.19,5.6,depth*(.58+.84*grain))*smoothstep(.22,.81,up+.54*(grain-.512))*.946;
"""
    if grass:
        body+="""
float tip=1.-frac(UV.y*2.);
float loaded=smoothstep(.89,14.7,depth)*smoothstep(.07,.78,tip+.258*grain);
brush=max(brush,loaded*(.64+.343*grain));
c=lerp(c,float3(.168,.145,.109)*(.737+grain*.51),smoothstep(1.,11.,depth)*.765);
"""
    elif leaf:
        body+="""
float branch=smoothstep(.015,.22,luma);
float salt=sin(4.721*p.z+.633*p.x)*sin(p.y*3.381+p.z*.83);
float hold=smoothstep(.47,21.,depth)*smoothstep(.18,.77,up+.33*grain+.169*salt);
brush=max(brush,hold*.93)*(.686+.29*branch);
"""
    body+="""
c*=1.-.232*wet;
float3 snow=lerp(float3(.496,.562,.663),float3(.864,.908,.964),grain);
return float4(saturate(lerp(c,snow,brush)),lerp(.764-.36*wet,.829,brush));
"""
    inputs=dict(P=origin,V=var,Base=film,Storm=blanket,N=axis)
    if grass:inputs['UV']=uv
    color=custom(body,inputs,4,-601,-114)
    if leaf:send(custom('return saturate(float3(Col.rgb)*float3(.39,.461,.246));',dict(Col=color),3,106,493),'SUBSURFACE_COLOR')
    if distant:
        nrm=custom('return normalize(float3(N.xy*.23,abs(N.z)*.26+.851));',dict(N=axis),3,-456,221)
    else:
        nrm=custom("""
float3 n=normalize(float3(N));
float3 tx=abs(n.x)>.753?float3(0.,1.,0.):float3(1.,0.,0.);
tx=normalize(tx-dot(tx,n)*n);
float3 ty=cross(n,tx);
float3 sum=n+"""+('.27' if leaf else '.59')+"""*(Grain.x*tx+Grain.y*ty);
return normalize("""+('float3(sum.xy*.66,.53+.53*abs(sum.z))' if leaf else 'sum')+""");
""",dict(N=axis,Grain=grain),3,-530,263)
    send(node('Constant',-296,1593,r=.18 if leaf else .24),'SPECULAR')
    if leaf and not distant:
        depth=node('ScalarParameter',-1774,1965,parameter_name='SnowHeight',default_value=0.)
        power='2.' if grass else '4.13'
        tip='1.-frac(UV.y*2.)' if grass else '1.-frac(UV.y*4.)'
        movement="""
float3 p=float3(P)*.01;
float degree=saturate("""+tip+""");
float lag=sin(T*1.52+p.x*.238+p.y*.394)+.442*sin(T*2.019+p.y*1.178+p.z*.735)+.217*sin(T*3.55+p.z*2.04+p.x);
float3 q=float3(.876,.456,-.26)*lag*(.82+.392*V)*"""+power+""";
"""
        if grass:
            motion="""
float fold=smoothstep(.04,18.,Depth);
int strand=(int)floor(UV.x*4.);
bool reed=UV.y<.5&&(strand==1||strand==2);
float arc=fold*(reed?5.6:3.3)*(.5+.5*V);
q.xy=q.xy*(1.-fold*.72)+float2(.369,.94)*arc;
q.z-=min(reed?13.:20.,Depth*(reed?.497:.935))*(.83+.29*V);
return q*degree*(.69+.31*degree);
"""
        else:
            motion="""
q.z-=min(13.,Depth*.42);
return q*degree*degree;
"""
        sway=custom(movement+motion,dict(P=origin,Depth=depth,T=moment,UV=uv,V=var),3,-609,1887)
        send(sway,'WORLD_POSITION_OFFSET')
    emit(color,nrm)
    return mat

def import_tree(rec,place):
    key=rec['key']
    options=props(u.FbxImportUI(),import_mesh=True,import_as_skeletal=False,import_materials=False,
                 import_textures=False,automated_import_should_detect_type=False,mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH)
    props(options.static_mesh_import_data,combine_meshes=True,auto_generate_collision=False,generate_lightmap_u_vs=False)
    task=props(u.AssetImportTask(),filename=str(root/(key+'.fbx')),destination_path=place,
               options=options,automated=True,replace_existing=False,save=False)
    tools.import_asset_tasks([task])
    mesh=task.get_objects()[0]
    assert mesh.get_name()==key,key
    names=[str(m.material_slot_name) for m in mesh.get_editor_property('static_materials')]
    assert len(names)==len(rec['slots']),(key,names,rec)
    for i,name in enumerate(names):
        label=next((s for s in rec['slots'] if s in name),rec['slots'][i])
        mesh.set_material(i,surfaces[label])
    bounds=mesh.get_bounding_box()
    assert abs(bounds.max.z-bounds.min.z-100.*rec['height'])<2.,(key,bounds,rec)
    return mesh

surfaces={label:grove_surface(label) for label in ('Coppice','Tussock','Furrow','Crown')}
# Commandlets can start without the editor UI and its live subsystems.
# LOD operations depend on the explicit mesh arguments only.
editor=u.get_editor_subsystem(u.StaticMeshEditorSubsystem) or u.get_default_object(u.StaticMeshEditorSubsystem)
specimens=json.loads((root/'groves.json').read_text())
assert len(specimens)==24
for tree in specimens:
    full=import_tree(tree['full'],dest+'/Meshes')
    if 'mid' in tree:
        medium=import_tree(tree['mid'],'/Game/Nursery')
        far=import_tree(tree['far'],'/Game/Nursery')
        for j,other in enumerate((medium,far),1):
            assert editor.set_lod_from_static_mesh(full,j,other,0,True)==j
        assert editor.get_lod_count(full)==3
        u.log('LODI183 '+str([m.material_slot_name for m in full.get_editor_property('static_materials')]))
        # Transition distances are relative to the screen radius, so a
        # large conifer can be identified for longer than a low orchard.
        editor.set_lod_screen_sizes(full,[1.,.193,.041])
    assert lib.save_loaded_asset(full,False)
    u.log('SPECIMEN183 '+full.get_name()+' lodding='+str(editor.get_lod_screen_sizes(full)))
u.log('GROVES183 island canopy ready')

