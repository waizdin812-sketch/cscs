"""Import one skinned patrol rig and its baked take into an isolated UE project."""
from pathlib import Path
import unreal as u
lib=u.EditorAssetLibrary
tools=u.AssetToolsHelpers.get_asset_tools()
dest='/Game/Patrol'
def setp(obj,**keys):
    for k,v in keys.items():obj.set_editor_property(k,v)
    return obj
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))/'Art'
task=setp(u.AssetImportTask(),filename=str(root/'SK_Patrol.fbx'),destination_path=dest,
          automated=True,save=True,replace_existing=False)
opt=setp(u.FbxImportUI(),automated_import_should_detect_type=False,import_mesh=True,
         import_as_skeletal=True,import_animations=True,create_physics_asset=False,
         import_materials=False,import_textures=False,mesh_type_to_import=u.FBXImportType.FBXIT_SKELETAL_MESH)
setp(opt.anim_sequence_import_data,use_default_sample_rate=False,custom_sample_rate=60,
     animation_length=u.FBXAnimationLengthImportType.FBXALIT_EXPORTED_TIME)
task.options=opt
tools.import_asset_tasks([task])
items=[lib.load_asset(p) for p in lib.list_assets(dest)]
u.log('RIG_CONTENT '+str([(o.get_name(),o.get_class().get_name()) for o in items]))
mesh=next(x for x in items if isinstance(x,u.SkeletalMesh))
seq=next(x for x in items if isinstance(x,u.AnimSequence))
assert abs(seq.get_play_length()-4.8)<.02
slots=list(mesh.get_editor_property('materials'))
for slot in slots:
    key=str(slot.get_editor_property('material_slot_name')).split('.')[0]
    material=lib.load_asset('/Game/Field/M_'+key)
    if not material:raise RuntimeError(key)
    material=lib.duplicate_asset('/Game/Field/M_'+key,dest+'/M_SK_'+key)
    material.set_editor_property('used_with_skeletal_mesh',True)
    u.MaterialEditingLibrary.recompile_material(material)
    if not lib.save_loaded_asset(material,False):raise RuntimeError(key)
    slot.set_editor_property('material_interface',material)
setp(mesh,materials=slots,positive_bounds_extension=u.Vector(60,60,60),negative_bounds_extension=u.Vector(60,60,60))
for slot in mesh.get_editor_property('materials'):
    mat=slot.get_editor_property('material_interface')
    assert mat and mat.get_name().startswith('M_SK_'),str(mat)
    u.log('BOUND '+mat.get_name())
for item in items:
    if not lib.save_loaded_asset(item,False):raise RuntimeError(item.get_path_name())
u.log('RIG_OK '+str((mesh.get_path_name(),seq.get_path_name(),seq.get_play_length(),len(slots))))
