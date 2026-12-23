"""Import one skinned sentry and its baked take into an isolated UE project."""
from pathlib import Path
import unreal as u
lib=u.EditorAssetLibrary
tools=u.AssetToolsHelpers.get_asset_tools()
dest='/Game/Sentry'
def setp(obj,**keys):
    for k,v in keys.items():obj.set_editor_property(k,v)
    return obj
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))/'Art'
task=setp(u.AssetImportTask(),filename=str(root/'SK_Sentry.fbx'),destination_path=dest,
          automated=True,save=True,replace_existing=False)
opt=setp(u.FbxImportUI(),automated_import_should_detect_type=False,import_mesh=True,
         import_as_skeletal=True,import_animations=True,create_physics_asset=False,
         import_materials=False,import_textures=False,mesh_type_to_import=u.FBXImportType.FBXIT_SKELETAL_MESH)
setp(opt.anim_sequence_import_data,use_default_sample_rate=False,custom_sample_rate=30,
     animation_length=u.FBXAnimationLengthImportType.FBXALIT_EXPORTED_TIME)
task.options=opt
tools.import_asset_tasks([task])
items=[lib.load_asset(p) for p in lib.list_assets(dest)]
u.log('RIG_CONTENT '+str([(o.get_name(),o.get_class().get_name()) for o in items]))
mesh=next(x for x in items if isinstance(x,u.SkeletalMesh))
seq=next(x for x in items if isinstance(x,u.AnimSequence))
assert abs(seq.get_play_length()-362/30)<.02
slots=list(mesh.get_editor_property('materials'))
colors={'Navy':((.61,1.06,3.35),.83),'Cordura':((.51,.72,1.27),.69),
        'Tape':((.79,.8,.76),.55),'Visor':((.007,.026,.035),.12)}
for slot in slots:
    key=str(slot.get_editor_property('material_slot_name')).split('.')[0]
    if key in colors:
        color,rough=colors[key]
        material=tools.create_asset('M_SK_'+key,dest,u.Material,u.MaterialFactoryNew())
        setp(material,used_with_skeletal_mesh=True,two_sided=True)
        me=u.MaterialEditingLibrary
        base=setp(me.create_material_expression(material,u.MaterialExpressionConstant3Vector,-500,0),constant=u.LinearColor(*color,1))
        if key in ('Navy','Cordura'):
            tex=setp(me.create_material_expression(material,u.MaterialExpressionTextureSample,-760,-240),
                     texture=lib.load_asset('/Game/Field/CloseWeaveBase'))
            tint=me.create_material_expression(material,u.MaterialExpressionMultiply,-320,-80)
            me.connect_material_expressions(base,'',tint,'A')
            me.connect_material_expressions(tex,'RGB',tint,'B')
            base=tint
        me.connect_material_property(base,'',u.MaterialProperty.MP_BASE_COLOR)
        r=setp(me.create_material_expression(material,u.MaterialExpressionConstant,-500,220),r=rough)
        me.connect_material_property(r,'',u.MaterialProperty.MP_ROUGHNESS)
        if key in ('Navy','Cordura'):
            normal=lib.load_asset('/Game/Field/CloseWeaveNormal')
            if normal:
                tex=setp(me.create_material_expression(material,u.MaterialExpressionTextureSample,-500,400),
                         texture=normal,sampler_type=u.MaterialSamplerType.SAMPLERTYPE_NORMAL)
                me.connect_material_property(tex,'RGB',u.MaterialProperty.MP_NORMAL)
        me.recompile_material(material)
        assert lib.save_loaded_asset(material,False)
    else:
        material=lib.load_asset('/Game/Patrol/M_SK_'+key)
    assert material,key
    slot.set_editor_property('material_interface',material)
setp(mesh,materials=slots,positive_bounds_extension=u.Vector(60,60,60),negative_bounds_extension=u.Vector(60,60,60))
for slot in mesh.get_editor_property('materials'):
    mat=slot.get_editor_property('material_interface')
    assert mat and mat.get_name().startswith('M_SK_'),str(mat)
    u.log('BOUND '+mat.get_name())
for item in items:
    if not lib.save_loaded_asset(item,False):raise RuntimeError(item.get_path_name())
u.log('RIG_OK '+str((mesh.get_path_name(),seq.get_path_name(),seq.get_play_length(),len(slots))))
