from pathlib import Path
import unreal as u
lib=u.EditorAssetLibrary
def setp(x,**kw):
    for k,v in kw.items():x.set_editor_property(k,v)
    return x
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))/'Art'
task=setp(u.AssetImportTask(),filename=str(root/'AnRen.fbx'),destination_path='/Game/Orbit',automated=True,save=True,replace_existing=False)
o=setp(u.FbxImportUI(),automated_import_should_detect_type=False,import_mesh=True,import_as_skeletal=False,import_animations=False,import_materials=False,import_textures=False,mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH)
setp(o.static_mesh_import_data,combine_meshes=True,auto_generate_collision=False,generate_lightmap_u_vs=False)
task.options=o
u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
mesh=lib.load_asset('/Game/Orbit/AnRen')
assert mesh
for i,slot in enumerate(mesh.get_editor_property('static_materials')):
    name=str(slot.get_editor_property('material_slot_name')).split('.')[0]
    mat=lib.load_asset('/Game/Sentry/M_'+name)
    assert mat,name
    mesh.set_material(i,mat)
    u.log('MATERIAL '+str(name))
assert lib.save_loaded_asset(mesh,False)
u.log('ORBIT READY '+str(mesh.get_bounds()))
