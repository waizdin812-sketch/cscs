"""Build one-metre FBX source meshes. Poly Haven CC0 glTF kits supply
field specimens. Road trees use procedural forks and real twig cutouts.
Every specimen retains its own actual base, scale and normal convention.
Run with Blender's bpy module. Outputs go into the import workspace.
"""
import sys,json,math
from pathlib import Path
import numpy as np
from PIL import Image
import bpy
from mathutils import Matrix,Vector
from math import sin,cos,pi,sqrt

library,leaf,out=map(Path,sys.argv[1:])
out.mkdir(parents=True,exist_ok=True)
catalog={}
assets={}
SPECIMENS=[
  (0,'grass_medium_01','small_b_LOD0',.52),
  (1,'grass_medium_02','a',.61),
  (2,'shrub_02','b',.41),
  (3,'shrub_03','b',.31),
  (4,'fern_02','a',.71),
  (5,'weed_plant_02','a_LOD0',.32),
  (6,'celandine_01','e_LOD0',.97),
  (7,'dandelion_01','c_LOD0',.31),
  (8,'rock_moss_set_01','rock04',.16),
  (9,'boulder_01','',.033),
  (16,'shrub_02','d',.23),
  (19,'grass_medium_01','tall_c_LOD0',.76),
  (20,'rock_moss_set_01','rock05',.041),
  (21,'rock_moss_set_01','rock01',.014),
  (22,'rock_moss_set_01','rock03',.108),
  (23,'grass_medium_02','c',.61),
  (24,'shrub_02','a',.53),
  (25,'grass_medium_01','tiny_a_LOD0',1.),
  (26,'fern_02','c',.46)]

def maps(key,diff,normal,leafmask=None,alpha=True,res=1024):
    prefix='T_Wild_'+key
    if key in assets:return
    c=Image.open(diff).convert('RGBA' if alpha else 'RGB')
    if leafmask:c.putalpha(Image.open(leafmask).convert('L'))
    c=c.resize((res,res),Image.Resampling.LANCZOS)
    if alpha:assert c.getchannel('A').getextrema()[0]<100,key
    c.save(out/(prefix+('_A' if alpha else '_C')+'.png'),compress_level=2)
    n=np.array(Image.open(normal).convert('RGB').resize((1024,1024),Image.Resampling.LANCZOS))
    n[:,:,1]=255-n[:,:,1]
    Image.fromarray(n).save(out/(prefix+'_N.png'),compress_level=2)
    assets[key]=alpha

def write(obj,index,slots,normalize=True,centre=False):
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.view_layer.objects.active=obj;obj.select_set(True)
    # Bake the glTF up axis, offset and object scale before measuring the root.
    obj.parent=None
    obj.location=(0,0,0)
    bpy.ops.object.transform_apply(location=False,rotation=True,scale=True)
    a=np.array([v.co[:] for v in obj.data.vertices])
    low=a.min(0);high=a.max(0)
    if normalize:
        height=high[2]-low[2];assert height>.001
        root=np.array([0,0,low[2]],float)
        if centre:root[:2]=(low[:2]+high[:2])*.5
        obj.data.transform(Matrix.Scale(1./height,4)@Matrix.Translation(Vector(-root)))
    obj.data.materials.clear()
    for label in slots:obj.data.materials.append(bpy.data.materials.new('Kit_'+label))
    export(obj,index,slots)

def export(obj,index,slots):
    key='SM_Ground%02d'%index
    obj.name=key
    bpy.context.view_layer.update()
    bpy.ops.export_scene.fbx(filepath=str(out/(key+'.fbx')),use_selection=True,object_types={'MESH'},
        bake_anim=False,axis_forward='-Y',axis_up='Z',use_mesh_modifiers=True,add_leaf_bones=False,
        mesh_smooth_type='FACE',use_tspace=False)
    dims=[round(x,4) for x in obj.dimensions]
    print('MESH160',key,dims,slots,len(obj.data.polygons))
    catalog[key]=dict(id=index,materials=slots,dims=dims)

def scan(index,source,suffix,ratio):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    path=library/source
    bpy.ops.import_scene.gltf(filepath=str(path/(source+'.gltf')))
    objs={o.name:o for o in bpy.data.objects if o.type=='MESH'}
    obj=objs[source+('_'+suffix if suffix else '')]
    alpha=source not in ('rock_moss_set_01','boulder_01')
    tex=path/'textures'
    maps(source,tex/(source+('_rgba_2k.png' if alpha else '_diff_2k.jpg')),tex/(source+'_nor_gl_2k.jpg'),
         alpha=alpha,res=2048 if source in ('grass_medium_01','fern_02') else 1024)
    if ratio<1.:
        bpy.context.view_layer.objects.active=obj
        reduce=obj.modifiers.new('Field','DECIMATE')
        reduce.ratio=ratio
        bpy.ops.object.modifier_apply(modifier=reduce.name)
    write(obj,index,[source],centre=not alpha)

class Geometry:
    def __init__(self):
        self.v=[];self.f=[];self.uv=[];self.mat=[]
    def quad(self,pts,uv,material):
        i=len(self.v)
        self.v.extend(pts)
        self.f.append((i,i+1,i+2,i+3));self.mat.append(material);self.uv.extend(uv)
    def triangle(self,pts,uv,material):
        i=len(self.v)
        self.v.extend(pts)
        self.f.append((i,i+1,i+2));self.mat.append(material);self.uv.extend(uv)
    def save(self,index,materials,centered=False):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        v=np.asarray(self.v)
        bottom=v[:,2].min()
        v[:,2]-=bottom
        h=v[:,2].max()
        v/=h
        if centered:
            v[:,:2]-=(v[:,:2].min(0)+v[:,:2].max(0))*.5
            v[:,2]-=.5
        m=bpy.data.meshes.new('Woodland')
        m.from_pydata(v.tolist(),[],self.f)
        m.update()
        uv=m.uv_layers.new(name='UVMap')
        for loop,st in zip(uv.data,self.uv):loop.uv=st
        for key in materials:m.materials.append(bpy.data.materials.new('Kit_'+key))
        for p,j in zip(m.polygons,self.mat):
            p.material_index=j;p.use_smooth=False
        shape=bpy.data.objects.new('Plant',m)
        bpy.context.collection.objects.link(shape)
        bpy.context.view_layer.objects.active=shape
        shape.select_set(True)
        export(shape,index,materials)


Z=np.array([0.,0.,1.])
def axis(t):return np.array([cos(t),sin(t),0.])
def unit(v):return v/max(.00001,np.linalg.norm(v))
def pipe(g,path,radii,n,wood=0):
    rings=[]
    v=0.
    for i,(p,r) in enumerate(zip(path,radii)):
        tangent=unit(path[min(i+1,len(path)-1)]-path[max(i-1,0)])
        right=unit(np.cross(tangent,np.array([1.,.27,.052]) if i==0 else side))
        side=unit(np.cross(right,tangent))
        band=[p+(right*cos(j*2*pi/n)+side*sin(j*2*pi/n))*r for j in range(n+1)]
        if i:
            u=2*pi*max(.049,r)/.714
            w=v+np.linalg.norm(p-path[i-1])/1.574
            for j in range(n):
                a,b=u*j/n,u*(j+1)/n
                g.quad((last[j],band[j],band[j+1],last[j+1]),[(a,v),(a,w),(b,w),(b,v)],wood)
            v=w
        last=band

def spray(g,rng,p,d,length,mat=1):
    # Each strip follows a real scanned two-sided sprig. Two planes hinged
    # at the midrib keep their volume when seen edge on.
    t=unit(d)
    right=unit(np.cross(axis(rng.uniform(0,2*pi)),t))
    x=right*length*rng.uniform(.139,.207)
    q=p+t*length*.5+Z*length*.043
    end=p+t*length-Z*length*.087
    a,b=rng.choice([(.007,.213),(.231,.449)])
    if rng.random()<.5:a,b=b,a
    g.quad((p-x,q-x,q+x,p+x),[(a,.034),(a,.51),(b,.51),(b,.034)],mat)
    g.quad((q-x,end-x*.73,end+x*.73,q+x),[(a,.51),(a,.997),(b,.997),(b,.51)],mat)

def tree(index,style,crown=False):
    rng=np.random.default_rng(18238+index)
    g=Geometry()
    lean=axis(rng.uniform(0,2*pi))
    height=(7.653,9.43,6.79)[style]
    spread=(2.52,2.03,2.727)[style]
    if not crown:
        for j in range(8):
            t=axis(j*.784+rng.normal(0,.064))
            pipe(g,[t*.68,t*.278+Z*.176,Z*.58],[.041,.183,.158],6)
        trunk=[lean*(.342*t*t)+Z*t*height+axis(t*8)*t*.189 for t in np.linspace(0,.885,12)]
        pipe(g,trunk,np.linspace(.225,.033,12),10)
    else:
        height=2.127
        spread=1.018
        trunk=[Z*t for t in np.linspace(0,1.53,12)]
    count=13 if crown else 21
    for i in range(count):
        k=i/(count-1)
        t=2.39996*i+.538*style+rng.uniform(-.39,.39)
        j=round((2.75 if not crown else 0)+k*(7.3 if not crown else 9.34))
        base=trunk[j]
        r=spread*(.81+.21*sin(k*pi))*(1.-k**3*.83)*rng.uniform(.83,1.168)
        extent=height*rng.uniform(.17,.231) if not crown else .507
        mid=base+axis(t)*r*.35+Z*extent*.68
        end=base+axis(t+.181)*r*.852+Z*extent
        rad=(.028 if crown else .097)*(1.-k*.559)
        pipe(g,[base,mid,end],[rad,rad*.724,rad*.194],4 if crown else 6)
        for h in range(4 if crown else 6):
            sign=(-1 if h%2 else 1)
            a=t+sign*(.477+1.29*rng.random())
            foot=mid+(end-mid)*rng.uniform(.08,.971)
            u=foot+axis(a)*r*.337+Z*extent*rng.uniform(-.279,.582)
            pipe(g,[foot,u],[rad*.337,rad*.065],3 if crown else 4)
            for n in range(6 if crown else 10):
                base0=foot+(u-foot)*rng.random()
                branch=axis(a+rng.uniform(-2.21,2.21))
                ray=branch*rng.uniform(.54,1.149)+Z*rng.uniform(-.91,1.37)
                spray(g,rng,base0,ray,rng.uniform(.355,.657) if crown else rng.uniform(.658,1.409))
    g.save(index,['bark','leaf'],crown)

def tuft(index):
    # Solid ribbons instead of stretching a cutout of a whole plant onto
    # each blade. U encodes maturity, V the individual blade's bend weight.
    rng=np.random.default_rng(778+index)
    g=Geometry()
    clumps,stems,radius,height,width,yellow={
        17:(6,16,.44,.355,.015,.11),18:(5,14,.29,.266,.017,.23),
        27:(11,12,.429,.212,.014,.08),28:(5,11,.271,.319,.012,.63),
        29:(4,14,.257,.142,.014,.24)}[index]
    for j in range(clumps):
        theta=2.399963*j+rng.normal(0,.24)
        origin=axis(theta)*sqrt(j/clumps)*radius
        size=height*rng.uniform(.69,1.16)
        ochre=rng.random()<yellow
        for i in range(stems):
            rot=i*2.39996+rng.uniform(-.67,.67)
            arc=axis(rot)
            reach=rng.random()**.632
            foot=origin+arc*reach*.32*size
            h=size*(1.-.447*reach)*rng.uniform(.638,1.261)
            stem=arc*(reach+.16)*size*rng.uniform(.34,.79)
            middle=foot+stem*.282+Z*h*.68
            tip=foot+stem+Z*h+axis(theta)*.11*h
            width1=width*rng.uniform(.643,1.304)*.5
            rt=axis(rot+1.571+rng.uniform(-.6,.6))*width1
            rt2=axis(rot+1.571+rng.uniform(-.37,.37))*width1*.744
            u=rng.uniform(.774,1.) if ochre or rng.random()<.04 else rng.uniform(.04,.73)
            g.quad((foot-rt,foot+rt,middle+rt2,middle-rt2),[(u-.018,0),(u+.018,0),(u+.015,.529),(u-.015,.529)],0)
            g.triangle((middle-rt2,middle+rt2,tip),[(u-.015,.529),(u+.015,.529),(u,1.)],0)
        if index==28:
            # A narrow, weathered oat panicle.
            tip=origin+Z*size*1.3+axis(theta)*.128
            right=axis(theta+1.57)*.0027
            g.quad((origin-right,origin+right,tip+right,tip-right),[(.88,0),(.9,0),(.9,1),(.88,1)],0)
            for i in range(9):
                foot=tip-(tip-origin)*i*.021
                a=axis(i*2.399)*.022+Z*.029
                g.triangle((foot-right,foot+right,foot+a),[(.82,.8),(.94,.8),(.95,1.)],0)
    g.save(index,['sward'])

if __name__=='__main__':
    for entry in SPECIMENS:scan(*entry)
    bark=library/'island_tree_01/textures'
    maps('bark',bark/'island_tree_01_diff_2k.jpg',bark/'island_tree_01_nor_gl_2k.jpg',alpha=False,res=2048)
    maps('leaf',leaf/'leaves_diff.jpg',leaf/'leaves_nor_gl.jpg',leaf/'leaves_alpha.jpg',True,1024)
    for j in range(6):tree(10+j,j%3,j>=3)
    for j in (17,18,27,28,29):tuft(j)
    (out/'flora.json').write_text(json.dumps(dict(meshes=catalog,maps=assets),indent=2))

