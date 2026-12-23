"""Offline lighting proof using the original Ridge geometry, layout, and cast take."""
from pathlib import Path
import bpy,json,math,sys,os,csv
from mathutils import Vector as V, Matrix as M
from math import sin,cos,radians,pi
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
s.render.engine='CYCLES'
s.cycles.device='CPU'
s.cycles.samples=6
if os.environ.get('ORBIT_CUDA'):
    prefs=bpy.context.preferences.addons['cycles'].preferences
    prefs.compute_device_type='CUDA'
    devices=prefs.get_devices_for_type('CUDA')
    gpus=[d for d in devices if d.type=='CUDA']
    print('Visible CUDA devices',[(d.name,d.id) for d in gpus])
    assert len(gpus)==1 and 'H20' in gpus[0].name
    for d in prefs.devices:d.use=d.type=='CUDA'
    s.cycles.device='GPU'
    s.cycles.samples=10
s.cycles.max_bounces=2
s.cycles.diffuse_bounces=1
s.cycles.glossy_bounces=1
s.cycles.transparent_max_bounces=10
s.cycles.use_denoising=True
s.render.threads_mode='FIXED';s.render.threads=16
s.render.use_persistent_data=True
s.render.resolution_percentage=100
s.render.resolution_x=1280;s.render.resolution_y=720
s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=96
s.render.use_file_extension=True
s.view_settings.view_transform='AgX'
s.view_settings.look='AgX - Medium High Contrast'
s.view_settings.exposure=.28
art=Path(sys.argv[1])
spec=json.load(open(art/'world.json'))
cast=Path('scene/Ridge/Art').resolve()
def material(m,info):
 m.use_nodes=True
 nodes=m.node_tree.nodes;link=m.node_tree.links.new
 bs=nodes.get('Principled BSDF')
 bs.inputs['Roughness'].default_value=info.get('rough',.76)
 bs.inputs['Specular IOR Level'].default_value=.29
 bs.inputs['Metallic'].default_value=.5 if info.get('metal') else 0
 col=(*info.get('color',[1,1,1]),1)
 bs.inputs['Base Color'].default_value=col
 if 'diff' in info:
    tex=nodes.new('ShaderNodeTexImage')
    tex.image=bpy.data.images.load(str(art/info['diff']),check_existing=True)
    mix=nodes.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY'
    mix.inputs[0].default_value=1
    mix.inputs[2].default_value=col
    link(tex.outputs['Color'],mix.inputs[1]);link(mix.outputs[0],bs.inputs['Base Color'])
    if info.get('mask'):
        mask=nodes.new('ShaderNodeMath');mask.operation='GREATER_THAN';mask.inputs[1].default_value=.27
        link(tex.outputs['Alpha'],mask.inputs[0]);link(mask.outputs[0],bs.inputs['Alpha'])
 if info.get('normal') and m.name in ('Roadbed','Track','Soil','Granite'):
    n=nodes.new('ShaderNodeTexImage');n.image=bpy.data.images.load(str(art/info['normal']),check_existing=True)
    n.image.colorspace_settings.name='Non-Color'
    norm=nodes.new('ShaderNodeNormalMap');norm.inputs[0].default_value=.6
    link(n.outputs[0],norm.inputs['Color']);link(norm.outputs[0],bs.inputs['Normal'])
def read(path):
 bpy.ops.object.select_all(action='DESELECT')
 bpy.ops.import_scene.fbx(filepath=str(path),use_image_search=False)
 return [o for o in bpy.context.selected_objects if o.type=='MESH']
scene_models={}
for k,p,scale,yaw in spec['objects']:
 if k=='Plume' or math.hypot(p[0],p[1])>95:continue
 if k not in scene_models:
    ob=read(art/(k+'.fbx'))[0]
    scene_models[k]=ob
    print(k,ob.dimensions,ob.scale)
    for m in ob.data.materials:
        name=m.name.split('.')[0]
        if name in spec['materials']:material(m,spec['materials'][name])
 else:
    ob=scene_models[k].copy();s.collection.objects.link(ob)
 ob.location=p[0],-p[1],p[2]
 ob.rotation_euler=(0,radians(4.2*cos(p[0]*.045)) if k=='Carrier' else 0,-radians(yaw))
 ob.scale=scale
s.render.fps=30
actors=read(cast/'SK_Sentry.fbx')
s.frame_set(1)
deps=bpy.context.evaluated_depsgraph_get()
baked=[]
for ob in actors:
 ev=ob.evaluated_get(deps)
 mesh=bpy.data.meshes.new_from_object(ev,depsgraph=deps)
 mesh.transform(M.Translation((-.8,.12,.006693))@M.Rotation(pi/2,4,'Z')@M.Scale(.01,4))
 obj=bpy.data.objects.new('Baked',mesh);s.collection.objects.link(obj)
 key=mesh.materials[0].name.split('.')[0]
 if key=='Gign':
    material(mesh.materials[0],{'color':[1.23]*3,'diff':str(cast/'GignColor.png'),'rough':.64})
    print('character',obj.dimensions)
    for poly in mesh.polygons:poly.use_smooth=True
 else:material(mesh.materials[0],{'color':[.045,.047,.052] if key=='Steel' else [.012]*3,'rough':.34,'metal':True})
 ob.hide_render=True
for obj in list(s.objects):
 if obj.type=='ARMATURE':obj.hide_render=True
world=bpy.data.worlds.new('Ridge Sky');s.world=world;world.use_nodes=True
sky=world.node_tree.nodes.new('ShaderNodeTexSky');sky.sky_type='NISHITA'
sky.sun_disc=False;sky.sun_elevation=radians(25);sky.sun_rotation=radians(224)
bg=world.node_tree.nodes['Background'];bg.inputs[1].default_value=.22
world.node_tree.links.new(sky.outputs[0],bg.inputs[0])
def light(name,kind,p,energy,col):
 l=bpy.data.lights.new(name,kind);l.energy=energy;l.color=col
 o=bpy.data.objects.new(name,l);s.collection.objects.link(o);o.location=p
 return o
sun=light('Evening','SUN',(0,0,20),6.05,(1,.84,.67));sun.data.angle=radians(1.85)
sun.rotation_euler=V((.646,.629,-.423)).to_track_quat('-Z','Y').to_euler()
fill=light('Fill','AREA',(.7,-1,2.25),85,(1,.94,.86))
fill.data.shape='DISK';fill.data.size=2
fill.rotation_euler=(V((-.8,.12,1.35))-fill.location).to_track_quat('-Z','Y').to_euler()
camera=bpy.data.cameras.new('Lens');s.camera=bpy.data.objects.new('Camera',camera);s.collection.objects.link(s.camera)
camera.angle=radians(59);camera.dof.use_dof=True;camera.dof.aperture_fstop=3.4;camera.dof.focus_distance=3.54
rows=list(csv.reader((cast/'route.csv').open()))
def draw(i):
 row=list(map(float,rows[i]))
 def pos(j):return V((row[j],-row[j+1],row[j+2]))*.01
 eye=pos(7);s.camera.location=eye;s.camera.rotation_euler=(pos(4)-eye).to_track_quat('-Z','Y').to_euler()
 s.render.filepath=str(Path('light',f'{i:04d}.jpg').resolve())
 bpy.ops.render.render(write_still=True)
for i in range(*map(int,sys.argv[2:])):draw(i)
