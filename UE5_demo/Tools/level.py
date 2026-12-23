"""Run inside UnrealEditor -run=pythonscript. All distances in manifest are metres."""
import unreal as u
import os,json
from pathlib import Path
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))/'Art'
spec=json.loads((root/'world.json').read_text())
tools=u.AssetToolsHelpers.get_asset_tools()
lib=u.EditorAssetLibrary
me=u.MaterialEditingLibrary
editor=u.get_editor_subsystem(u.EditorActorSubsystem)
def setp(o,**kw):
    for k,v in kw.items(): o.set_editor_property(k,v)
    return o

def asset(file):
    name='/Game/Field/'+file.stem
    if lib.does_asset_exist(name): return lib.load_asset(name)
    task=setp(u.AssetImportTask(),filename=str(file),destination_path='/Game/Field',automated=True,save=True,replace_existing=True)
    if file.suffix=='.fbx':
        options=setp(u.FbxImportUI(),import_mesh=True,import_as_skeletal=False,import_materials=False,import_textures=False,automated_import_should_detect_type=False,mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH)
        setp(options.static_mesh_import_data,combine_meshes=True,auto_generate_collision=False,generate_lightmap_u_vs=False)
        task.options=options
    tools.import_asset_tasks([task])
    result=task.get_objects()
    if not result: raise RuntimeError(str(file))
    return result[0]

def material(key,info):
    name='M_'+key
    if lib.does_asset_exist('/Game/Field/'+name): return lib.load_asset('/Game/Field/'+name)
    m=tools.create_asset(name,'/Game/Field',u.Material,u.MaterialFactoryNew())
    m.set_editor_property('two_sided',True)
    def node(cls,x,y,**props):
        return setp(me.create_material_expression(m,cls,x,y),**props)
    def output(n,p): me.connect_material_property(n,'',getattr(u.MaterialProperty,'MP_'+p))
    col=node(u.MaterialExpressionConstant3Vector,-680,-250,constant=u.LinearColor(*info['color'],1))
    if info.get('diff'):
        tex=node(u.MaterialExpressionTextureSample,-700,0,texture=asset(root/info['diff']))
        mul=node(u.MaterialExpressionMultiply,-330,-150)
        me.connect_material_expressions(col,'',mul,'A')
        me.connect_material_expressions(tex,'RGB',mul,'B')
        col=mul
        if info.get('trans'):
            setp(m,blend_mode=u.BlendMode.BLEND_TRANSLUCENT,shading_model=u.MaterialShadingModel.MSM_UNLIT)
            me.connect_material_property(tex,'A',u.MaterialProperty.MP_OPACITY)
            output(col,'EMISSIVE_COLOR')
        if info.get('mask'):
            setp(m,blend_mode=u.BlendMode.BLEND_MASKED,opacity_mask_clip_value=0.27)
            me.connect_material_property(tex,'A',u.MaterialProperty.MP_OPACITY_MASK)
    if 'opacity' in info:
        setp(m,blend_mode=u.BlendMode.BLEND_TRANSLUCENT,shading_model=u.MaterialShadingModel.MSM_UNLIT)
        output(node(u.MaterialExpressionConstant,-175,120,r=info['opacity']),'OPACITY')
        output(col,'EMISSIVE_COLOR')
    output(col,'BASE_COLOR')
    if info.get('normal'):
        t=asset(root/info['normal'])
        setp(t,compression_settings=u.TextureCompressionSettings.TC_NORMALMAP,srgb=False,flip_green_channel=True)
        lib.save_loaded_asset(t)
        normal=node(u.MaterialExpressionTextureSample,-530,440,texture=t,sampler_type=u.MaterialSamplerType.SAMPLERTYPE_NORMAL)
        output(normal,'NORMAL')
    if info.get('roughmap'):
        t=asset(root/info['roughmap'])
        setp(t,srgb=False,compression_settings=u.TextureCompressionSettings.TC_MASKS)
        lib.save_loaded_asset(t)
        rm=node(u.MaterialExpressionTextureSample,-480,220,texture=t,sampler_type=u.MaterialSamplerType.SAMPLERTYPE_MASKS)
        if info.get('orm'):
            for channel, prop in [('R','AMBIENT_OCCLUSION'),('G','ROUGHNESS'),('B','METALLIC')]:
                me.connect_material_property(rm,channel,getattr(u.MaterialProperty,'MP_'+prop))
        else:
            me.connect_material_property(rm,'R',u.MaterialProperty.MP_ROUGHNESS)
    else:
        output(node(u.MaterialExpressionConstant,-180,180,r=info.get('rough',0.78)),'ROUGHNESS')
    if key.startswith(('Smoke','Blade','Needles')):
        # Spatial phase keeps adjacent patches in the same gust.
        smoke=key.startswith('Smoke')
        def pair(cls,a,b,y):
            op=node(cls,-440,y)
            me.connect_material_expressions(a,'',op,'A')
            me.connect_material_expressions(b,'',op,'B')
            return op
        def vector(x,y,z):
            return node(u.MaterialExpressionConstant3Vector,-980,750,constant=u.LinearColor(x,y,z,1))
        phase=pair(u.MaterialExpressionDotProduct,node(u.MaterialExpressionWorldPosition,-1200,610),vector(.0007,.0005,.00031),620)
        clock=pair(u.MaterialExpressionMultiply,node(u.MaterialExpressionTime,-1200,820),node(u.MaterialExpressionConstant,-940,900,r=.15 if smoke else .46),820)
        wave=node(u.MaterialExpressionSine,-320,740)
        me.connect_material_expressions(pair(u.MaterialExpressionAdd,phase,clock,750),'',wave,'')
        amp=vector(61,29,52) if smoke else vector(2.8,1.7,.3)
        output(pair(u.MaterialExpressionMultiply,wave,amp,970),'WORLD_POSITION_OFFSET')
    if info.get('metal'): output(node(u.MaterialExpressionConstant,-180,60,r=0.55),'METALLIC')
    if info.get('lit'): output(col,'EMISSIVE_COLOR')
    me.recompile_material(m)
    lib.save_loaded_asset(m)
    return m

for path in sorted(root.glob('*.wav')):
    sound=asset(path)
    sound.set_editor_property('sound_asset_compression_type',u.SoundAssetCompressionType.PCM)
    lib.save_loaded_asset(sound,False)
mats={k:material(k,d) for k,d in spec['materials'].items()}
meshes={}
for k,slots in spec['meshes'].items():
    mesh=asset(root/(k+'.fbx'))
    for i,slot in enumerate(mesh.get_editor_property('static_materials')):
        key=str(slot.get_editor_property('material_slot_name')).split('.')[0]
        if key not in mats: key=slots[i]
        mesh.set_material(i,mats[key])
    if k in ('Valley','Road','Carrier','Stone','Hedgehog','Sack','Case','Freight','Depot','Tower'):
        mesh.get_editor_property('body_setup').set_editor_property('collision_trace_flag',u.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
    lib.save_loaded_asset(mesh,False)
    meshes[k]=mesh
if spec.get('close'):
    u.log('CLOSE_READY '+str(list(meshes)))
else:
    world=u.EditorLoadingAndSavingUtils.new_blank_map(False)
    def spawn(cls,p=(0,0,0),yaw=0,pitch=0):
        return editor.spawn_actor_from_class(cls,u.Vector(*(100*v for v in p)),u.Rotator(roll=0,pitch=pitch,yaw=yaw))
    for k,p,s,yaw in spec['objects']:
        a=spawn(u.StaticMeshActor,p,180+yaw,(-4.2*__import__("math").cos(p[0]*.045) if k=="Carrier" else 0))
        c=a.static_mesh_component
        c.set_static_mesh(meshes[k])
        a.set_actor_scale3d(u.Vector(*s))
        a.set_folder_path(k)
        if k in ('Fir','Pine','Sapling','Brush','Tuft','Grass0','Grass1'):
            c.set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
        if k in ('Plume','Debris','Chips') or k.startswith('Spruce'):
            c.set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
        if k=="Plume": setp(c,cast_shadow=False)
    spawn(u.PlayerStart,spec['start'],0,-5)
    spawn(u.SkyAtmosphere)
    sun=spawn(u.DirectionalLight,(0,0,80),-44,-25).light_component
    sun.set_mobility(u.ComponentMobility.MOVABLE)
    setp(sun,intensity=6.05,atmosphere_sun_light=True,light_color=u.Color(r=255,g=240,b=216,a=255),dynamic_shadow_distance_movable_light=18000,dynamic_shadow_cascades=4,light_source_angle=1.85)
    sky=spawn(u.SkyLight,(0,0,100)).light_component
    sky.set_mobility(u.ComponentMobility.MOVABLE)
    setp(sky,real_time_capture=True,intensity=1.34,light_color=u.Color(r=220,g=235,b=255,a=255))
    fog=spawn(u.ExponentialHeightFog,(0,0,0)).get_component_by_class(u.ExponentialHeightFogComponent)
    setp(fog,fog_density=0.034,fog_height_falloff=0.22)
    fog.set_volumetric_fog(True)
    cloud=spawn(u.VolumetricCloud)
    volume=spawn(u.PostProcessVolume)
    setp(volume,unbound=True)
    grade=volume.get_editor_property('settings')
    setp(grade,override_color_saturation=True,color_saturation=u.Vector4(.94,.98,1,.87),
         override_color_gain=True,color_gain=u.Vector4(.99,1,1.02,1),
         override_auto_exposure_bias=True,auto_exposure_bias=-.61,
         override_color_contrast=True,color_contrast=u.Vector4(1,1,1,1.025),
         override_color_gamma_shadows=True,color_gamma_shadows=u.Vector4(1,1,1,1.105),
         override_color_gain_highlights=True,color_gain_highlights=u.Vector4(1,1,1,.91),
         override_bloom_intensity=True,bloom_intensity=.22)
    setp(volume,settings=grade)
    if not u.EditorLoadingAndSavingUtils.save_map(world,'/Game/Ridge'): raise RuntimeError('map save failed')
    u.log('RIDGE_READY '+str(len(spec['objects'])))
