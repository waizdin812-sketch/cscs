"""Rasterize the same skinned FBX without a graphics device, on a metric grid."""
import bpy,ctypes as ct,sys,numpy as np,os
from PIL import Image
from pathlib import Path
from math import radians,cos,sin
lib=ct.CDLL(str(Path('raster.so').resolve()))
lib.start.argtypes=[ct.c_int,ct.c_int,ct.c_void_p,ct.c_void_p]
lib.draw.argtypes=[ct.c_int,ct.c_void_p,ct.c_int,ct.c_void_p,ct.c_void_p,ct.c_void_p,ct.c_int,ct.c_int]
lib.finish.argtypes=[ct.c_float,ct.c_float]
for f in [lib.start,lib.draw,lib.finish]:f.restype=None
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene;sc.render.fps=30;sc.render.threads_mode='FIXED';sc.render.threads=2
art=Path('scene/Ridge/Art')
bpy.ops.import_scene.fbx(filepath=str((art/'SK_Sentry.fbx').resolve()))
route=np.loadtxt(art/'route.csv',delimiter=',')
tex=np.ascontiguousarray(Image.open(art/'GignColor.png').convert('RGB'))
meshes=[]
def read(items,key,n,dtype):
    a=np.empty(len(items)*n,dtype=dtype)
    items.foreach_get(key,a)
    return a.reshape(-1,n)
for ob in sc.objects:
    if ob.type!='MESH':continue
    mesh=ob.data
    tri=read(mesh.loop_triangles,'vertices',3,'i')
    mat=mesh.materials[0].name
    uv=None
    if mat=='Gign':
        li=read(mesh.loop_triangles,'loops',3,'i')
        uv=read(mesh.uv_layers[0].data,'uv',2,'f')[li]
    meshes.append((ob,tri,uv,{'Patrol':1,'Steel':2,'Black':1}.get(mat,0)))
def draw(p,tri,uv,mat):
    lib.draw(len(p),p.ctypes.data,len(tri),tri.ctypes.data,uv.ctypes.data if uv is not None else None,tex.ctypes.data,tex.shape[0] if uv is not None else 0,mat)
def render(i):
    sc.frame_set(i+1)
    deps=bpy.context.evaluated_depsgraph_get()
    row=route[i];a=radians(row[3])
    cam=np.array([row[7:10]-row[:3],row[4:7]-row[:3]],dtype='f')
    if os.getenv('CAST_REVERSE'):
        x,y=(cam[0]-cam[1])[:2]
        cam[0,:2]=cam[1,:2]+np.array([-y,x])
    img=np.empty((1080,1920,3),np.uint8)
    lib.start(1920,1080,cam.ctypes.data,img.ctypes.data)
    # Map the FBX's right-handed rest axes to the road coordinates.
    rot=np.array([[-sin(a),cos(a),0],[cos(a),sin(a),0],[0,0,1]],dtype='f')
    for ob,tri,uv,mat in meshes:
        obj=ob.evaluated_get(deps)
        p=read(obj.data.vertices,'co',3,'f')
        tr=np.array(obj.matrix_world,dtype='f')*100
        pos=np.ascontiguousarray(p@(rot@tr[:3,:3]).T+rot@tr[:3,3])
        draw(pos,tri,uv,mat)
    if row[10]:
        dx,dy,dz=(19,72,84) if row[10]==2 else (25,46,45)
        for z,h,r,m in [(0,dz-4,0,3),(dz-4,dz,1,2)]:
            p=np.array([[x*(dx+r),y*(dy+r),v] for v in (z,h) for x,y in ((-1,-1),(1,-1),(1,1),(-1,1))],dtype='f')
            p+=row[11:14]-row[:3]
            tri=np.array([(q[0],q[j],q[j+1]) for q in [(0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)] for j in (1,2)],dtype='i')
            draw(p,tri,None,m)
    lib.finish(row[0],row[1])
    return Image.fromarray(img)
if sys.argv[1]=='check':
    out=Image.new('RGB',(1440,1080))
    for n,i in enumerate([61,166,240,490,650,805,905,1224,1280,1418,1509,1675]):
        out.paste(render(i).resize((480,270)),(n%3*480,n//3*270))
    out.save(sys.argv[2],quality=95)
else:
    k,m=map(int,sys.argv[1:])
    order=list(range(len(route)))
    if os.getenv('CAST_TURNS_ONLY') or os.getenv('CAST_DUAL'):
        import csv
        with (art/'takes.csv').open(encoding='utf-8-sig') as stream:
            turns={i for row in csv.reader(stream) if '_Turn_' in row[3]
                   for i in range(int(row[6]),int(row[7])+1)}
        if os.getenv('CAST_TURNS_ONLY'):
            order=[i for i in order if i in turns]
        else:
            order.sort(key=lambda i:i not in turns)
    for i in order[k::m]:
        if os.getenv('CAST_DUAL'):
            for folder in ('studio','reverse'):
                if folder=='reverse':os.environ['CAST_REVERSE']='1'
                else:os.environ.pop('CAST_REVERSE',None)
                render(i).save(f'{folder}/{i:05d}.jpg',quality=96,subsampling=0)
            if i%120==0:print(i,flush=True)
            continue
        folder='reverse' if os.getenv('CAST_REVERSE') else 'studio'
        render(i).save(f'{folder}/{i:05d}.jpg',quality=96,subsampling=0)
        if i%120==0:print(i,flush=True)
