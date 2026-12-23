"""Bake the displayed pose into a static mesh for a GPU skinning control."""
import bpy
from pathlib import Path
from mathutils import Matrix as M
from math import pi
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.render.fps=30
bpy.ops.import_scene.fbx(filepath=str(Path('scene/Ridge/Art/SK_Sentry.fbx').resolve()))
sc.frame_set(1)
deps=bpy.context.evaluated_depsgraph_get()
objects=[]
for ob in list(sc.objects):
    if ob.type!='MESH' or ob.data.materials[0].name=='Patrol':continue
    ev=ob.evaluated_get(deps)
    mesh=bpy.data.meshes.new_from_object(ev,depsgraph=deps)
    mesh.transform(M.Rotation(pi/2,4,'Z')@M.Scale(.01,4))
    obj=bpy.data.objects.new('AnRen',mesh);sc.collection.objects.link(obj)
    if mesh.materials[0].name=='Gign':
        for poly in mesh.polygons:poly.use_smooth=True
        assert 1.6<obj.dimensions.z<2.
    objects.append(obj)
bpy.ops.object.select_all(action='DESELECT')
for obj in objects:obj.select_set(True)
bpy.context.view_layer.objects.active=objects[0]
bpy.ops.export_scene.fbx(filepath=str(Path('still/Ridge/Art/AnRen.fbx').resolve()),use_selection=True,bake_anim=False,axis_forward='-Y',axis_up='Z',use_space_transform=False,mesh_smooth_type='FACE',path_mode='STRIP')
