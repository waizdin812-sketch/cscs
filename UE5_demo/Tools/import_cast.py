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
assert abs(seq.get_play_length()-(len((root/'route.csv').read_text().splitlines())-1)/30)<.02
slots=list(mesh.get_editor_property('materials'))
tex=setp(u.AssetImportTask(),filename=str(root/'GignColor.png'),destination_path=dest,automated=True,save=True,replace_existing=False)
tools.import_asset_tasks([tex])
color=lib.load_asset(dest+'/GignColor')
assert color
me=u.MaterialEditingLibrary
for slot in slots:
    key=str(slot.get_editor_property('material_slot_name')).split('.')[0]
    u.log('CAST_SLOT '+key)
    if key=='Patrol':
        mat=lib.load_asset('/Game/Patrol/M_SK_Patrol')
        assert mat
    else:
        assert key in ['Gign','Steel','Black'],key
        mat=tools.create_asset('M_'+key,dest,u.Material,u.MaterialFactoryNew())
        setp(mat,used_with_skeletal_mesh=True,two_sided=True)
        def scalar(val,prop,y):
            n=setp(me.create_material_expression(mat,u.MaterialExpressionConstant,-350,y),r=val)
            me.connect_material_property(n,'',prop)
        if key=='Gign':
            rgb=setp(me.create_material_expression(mat,u.MaterialExpressionTextureSample,-640,0),texture=color)
            gain=setp(me.create_material_expression(mat,u.MaterialExpressionMultiply,-340,0),const_b=1.25)
            me.connect_material_expressions(rgb,'RGB',gain,'A')
        else:
            v=.047 if key=='Steel' else .011
            gain=setp(me.create_material_expression(mat,u.MaterialExpressionConstant3Vector,-350,0),constant=u.LinearColor(v,v,v*1.1,1))
        me.connect_material_property(gain,'',u.MaterialProperty.MP_BASE_COLOR)
        scalar(.67 if key=='Gign' else .37,u.MaterialProperty.MP_ROUGHNESS,340)
        if key=='Steel':scalar(.62,u.MaterialProperty.MP_METALLIC,490)
        me.recompile_material(mat)
        assert lib.save_loaded_asset(mat,False)
    slot.set_editor_property('material_interface',mat)
setp(mesh,materials=slots,positive_bounds_extension=u.Vector(125,125,160),negative_bounds_extension=u.Vector(125,125,160))
for item in items:
    assert lib.save_loaded_asset(item,False)
u.log('CAST_READY '+str((mesh.get_path_name(),seq.get_path_name(),seq.get_play_length(),len(slots))))
