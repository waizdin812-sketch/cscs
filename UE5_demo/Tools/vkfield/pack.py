"""Bake the existing Ridge FBX library into instanced triangle streams."""
from pathlib import Path
import json, math, sys
import bpy
import numpy as np
from PIL import Image

art, out = map(Path,sys.argv[1:3])
spec=json.loads((art/'world.json').read_text())
bpy.ops.wm.read_factory_settings(use_empty=True)
vertices, instances, draws, keys = [], [], [], []
nv=ni=total=0

def read(seq,field,n,typ=np.float32):
    a=np.empty(len(seq)*n,dtype=typ)
    seq.foreach_get(field,a)
    return a.reshape(len(seq),n)

for key,slots in spec['meshes'].items():
    if key=='Plume':continue
    group=[]
    for name,p,s,yaw in spec['objects']:
        if name!=key: continue
        x,y,z=p
        if key in ['Grass0','Grass1','Tuft','Brush'] and math.hypot(x,y)>58: continue
        if key.startswith('Spruce') and (x<-45 or abs(y)>140):continue
        d=math.radians(yaw)
        pitch=math.radians(4.2*math.cos(x*.045)) if key=='Carrier' else 0
        group.append([*p,d,*s,pitch])
    if not group:continue
    bpy.ops.import_scene.fbx(filepath=str((art/(key+'.fbx')).resolve()),use_image_search=False,use_manual_orientation=True,axis_forward='-Y',axis_up='Z')
    obj,=[o for o in bpy.context.selected_objects if o.type=='MESH']
    mesh=obj.data
    mesh.calc_loop_triangles()
    idx=read(mesh.loop_triangles,'loops',3,np.int32).ravel()
    v=read(mesh.vertices,'co',3)[read(mesh.loops,'vertex_index',1,np.int32).ravel()[idx]]
    uv=read(mesh.uv_layers.active.data,'uv',2)[idx]
    norm=read(mesh.corner_normals,'vector',3)[idx]
    uv[:,1]=1-uv[:,1]
    v[:,1]*=-1
    norm[:,1]*=-1
    mats=[]
    for j,slot in enumerate(mesh.materials):
        tag=slot.name.split('.')[0]
        if tag not in spec['materials']:tag=slots[j]
        if tag not in keys:keys.append(tag)
        mats.append(keys.index(tag))
    ids=read(mesh.loop_triangles,'material_index',1,np.int32).ravel()
    layer=np.repeat(np.array(mats)[ids],3)
    verts=np.column_stack((v,norm,uv,layer)).astype('f')
    assert np.isfinite(verts).all()
    vertices.append(verts)
    instances.extend(group)
    draws.append([len(v),len(group),nv,ni])
    nv+=len(v);ni+=len(group);total+=len(v)//3*len(group)
    print(key,len(v)//3,len(group),v.min(0),v.max(0),list(obj.scale),flush=True)
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete()
print('triangles',total,'materials',len(keys),keys)
np.concatenate(vertices).tofile(out/'verts')
np.array(instances,'f').tofile(out/'instances')
np.array(draws,'uint32').tofile(out/'draws')
size=1024
def tex(name):
    with Image.open(art/name) as im:
        return np.array(im.convert('RGBA').resize((size,size),Image.Resampling.LANCZOS))
with (out/'atlas').open('wb') as fp:
    for tag in keys:
        m=spec['materials'][tag]
        c=tex(m['diff']) if m.get('diff') else np.full((size,size,4),255,np.uint8)
        c[:,:,:3]=np.clip(c[:,:,:3]*np.power(m['color'],1/2.2),0,255)
        if not m.get('mask'):c[:,:,3]=255
        n=np.empty_like(c)
        n[:,:,:2]=tex(m['normal'])[:,:,:2] if m.get('normal') else 128
        n[:,:,2]=round(255*m.get('rough',.78))
        n[:,:,3]=140 if m.get('metal') else 0
        if m.get('roughmap'):
            r=tex(m['roughmap'])
            n[:,:,2]=r[:,:,1 if m.get('orm') else 0]
            if m.get('orm'):n[:,:,3]=r[:,:,2]
        for data in (c,n):
            img=Image.fromarray(data)
            for i in range(11):
                fp.write(img.tobytes())
                if i<10:img=img.resize((size>>(i+1),)*2,Image.Resampling.BOX)
(out/'layers').write_text(str(len(keys)*2))
print('ready')
