"""Generate deterministic metric meshes and placements with Blender 4.3."""
import bpy, sys, math, random, json, shutil
from finishes import finishes
from math import sin, cos, pi, exp, sqrt
from pathlib import Path
from mathutils import Vector, Euler
R=random.Random(390)
rand=R.uniform
out=Path('scene/Ridge/Art')
out.mkdir(exist_ok=True,parents=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
materials={}
meshes={}
objects=[]

def mat(name,color=(1,1,1),texture=None,**kw):
    info=dict(color=color,**kw)
    if texture:
        path=Path('sources')/texture/'textures'
        if not path.exists(): raise FileNotFoundError(path)
        for role,tag in [('diff','diff'),('normal','nor_gl')]:
            f=next(path.glob('*_'+tag+'_*.jpg'),None)
            if f:
                dest='T_'+name+'_'+tag+'.jpg'
                shutil.copyfile(f,out/dest)
                info[role]=dest
    materials[name]=info
    return name

def place(key,x=0,y=0,z=0,s=1,yaw=0):
    objects.append([key,[x,y,z],s if isinstance(s,tuple) else (s,s,s),yaw])

def write(key,ob):
    bpy.ops.object.select_all(action='DESELECT')
    ob.select_set(True)
    bpy.context.view_layer.objects.active=ob
    meshes[key]=[m.name for m in ob.data.materials]
    print(key,len(ob.data.polygons),meshes[key],flush=True)
    bpy.ops.export_scene.fbx(filepath=str((out/(key+'.fbx')).absolute()),use_selection=True,object_types={'MESH'},bake_anim=False,add_leaf_bones=False,axis_forward='-Y',axis_up='Z',use_space_transform=False,mesh_smooth_type='FACE',path_mode='STRIP')

class Model:
    def __init__(self):
        self.v=[]; self.f=[]; self.uv=[]; self.tags=[]; self.smooth=[]
    def face(self,points,m,uv=None,smooth=False):
        n=len(self.v)
        self.v.extend(points)
        self.f.append(tuple(range(n,n+len(points))))
        self.tags.append(m)
        self.uv.extend(uv or [(0,0),(1,0),(1,1),(0,1)][:len(points)])
        self.smooth.append(smooth)
    def box(self,p,d,m,rot=(0,0,0)):
        tr=Euler(rot).to_matrix()
        pts=[Vector(p)+tr@Vector((a*d[0]/2,b*d[1]/2,c*d[2]/2)) for c in [-1,1] for a,b in [(-1,-1),(1,-1),(1,1),(-1,1)]]
        for ids in [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]:
            self.face([pts[i] for i in ids],m)
    def tube(self,a,b,r,m,n=10,taper=1):
        a,b=Vector(a),Vector(b)
        w=(b-a).normalized()
        u=w.orthogonal().normalized()*r
        v=w.cross(u)
        ring=[u*cos(i*2*pi/n)+v*sin(i*2*pi/n) for i in range(n)]
        for i,x in enumerate(ring):
            y=ring[(i+1)%n]
            self.face([a+x,a+y,b+y*taper,b+x*taper],m)
            self.face([a,a+y,a+x],m)
            self.face([b,b+x*taper,b+y*taper],m)
    def save(self,key,weld=False,bevel=0):
        mesh=bpy.data.meshes.new(key)
        mesh.from_pydata(self.v,[],self.f)
        uv=mesh.uv_layers.new()
        for l,p in zip(uv.data,self.uv): l.uv=p
        names=list(dict.fromkeys(self.tags))
        for k in names: mesh.materials.append(bpy.data.materials.get(k) or bpy.data.materials.new(k))
        for f,k,s in zip(mesh.polygons,self.tags,self.smooth):
            f.material_index=names.index(k)
            f.use_smooth=s
        ob=bpy.data.objects.new(key,mesh)
        bpy.context.collection.objects.link(ob)
        if weld or bevel:
            mod=ob.modifiers.new('join','WELD'); mod.merge_threshold=.0001
        if bevel:
            mod=ob.modifiers.new('edge','BEVEL'); mod.width=bevel; mod.segments=2
        write(key,ob)
if '--sentry' in sys.argv:
    import sentry
    sentry.build(Model)
    sys.exit(0)
if '--rig' in sys.argv:
    import patrol_rig
    patrol_rig.build(Model)
    sys.exit(0)
if '--close' in sys.argv:
    from closeup import build
    build(Model,mat,out)
    (out/'world.json').write_text(json.dumps(dict(close=True,materials=materials,meshes=meshes)))
    sys.exit(0)
mat('Soil',(.35,.62,.21),'grass_path_2')
mat('Granite',(.62,.64,.64),'rock_face_03')
mat('Track',(.75,.68,.57),'rocky_trail_02')
mat('Forest',(.45,.52,.37),'forest_floor')
mat('Roadbed',(.56,.49,.41),'asphalt_02',rough=.86)
mat('Chalk',(.21,.18,.12))
mat('Tar',(.022,.02,.019))
def bend(x): return 7*sin(x*.039)-.20*x+13*sin(x*.012)**2
def grade(x): return 1.5*sin(x*.045)+.7*sin(x*.023)
def height(x,y):
    d=abs(y-bend(x))
    hill=1.2*sin(x*.13+y*.075)+2*sin(y*.054-x*.03)+.52*sin(x*.35)*sin(y*.24)+.08*sin(x*1.1+y*.8)+.06*cos(y*1.7)
    base=grade(x)+max(0,d-6)*(.15+.075*sin(x*.04))
    far=max(0,math.hypot(x,y)-80)
    return base+min(1,max(0,(d-3.6)/9))*hill+far*(.194+.12*sin(.027*x+.013*y)+.064*sin(y*.05)+.015*cos(x*.14))+min(1,far/70)*(5*sin(.16*x+.08*y)+3*sin(.31*y+.05*x)+1.6*cos(.48*x-.18*y)+1.1*sin(.55*y+.37*x))
# A denser strip along the verge keeps the road crown and shoulders continuous.
xs=list(range(-460,-90,6))+list(range(-90,161))+list(range(162,501,4))
ys=list(range(-440,-44,5))+list(range(-44,45))+list(range(45,441,5))
val=Model()
for x,X in zip(xs,xs[1:]):
    for y,Y in zip(ys,ys[1:]):
        q=[(a,b+bend(a)) for a,b in [(x,y),(X,y),(X,Y),(x,Y)]]
        far=math.hypot(x,y)
        m='Granite' if far>165 and sin(x*.07+y*.06)>.1 else ('Forest' if far>85 else 'Soil')
        val.face([(a,-b,height(a,b)) for a,b in q[::-1]],m,[(a/4,b/4) for a,b in q[::-1]],True)
val.save('Valley',True);place('Valley')
road=Model()
for i in range(-160,320):
    x=i*.5
    for a,b,m,z in [(-4.96,4.96,'Roadbed',.072),(-2.97,-2.89,'Chalk',.085),(2.89,2.97,'Chalk',.085),(-.05,.05,'Chalk',.085)]:
        if m=='Chalk' and ((abs(a)<1 and i%16>6) or rand(0,1)<.04):continue
        def edge(t,k):
            return k+(sin(t*12)*.12+cos(t*5)*.18 if m in ("Track","Roadbed") else 0)
        q=[(t,edge(t,k)) for t,k in [(x,b),(x+.5,b),(x+.5,a),(x,a)]]
        road.face([(t,-bend(t)-k,grade(t)+z-.007*abs(k)-.018*max(0,abs(k)-3.3)) for t,k in q],m,[(.5+k/10,t/10) for t,k in q],True)
road.save('Road',True);place('Road')

mat('Armour',(.4,.52,.32),rough=.68)
mat('Camo',(.21,.26,.16),'asphalt_02',rough=.57)
mat('Rubber',(.012,.013,.014))
mat('Steel',(.13,.12,.094),rough=.38,metal=True)
mat('Glass',(.018,.046,.052),rough=.16,metal=True)
mat('Lamp',(2.4,.035,.006),lit=True)
mat('Ochre',(.44,.29,.08))
mat('Iron',(.105,.062,.037),'rock_face_03',metal=True)
# Eight-wheel reconnaissance vehicle. All details share one bevelled mesh.
a=Model()
a.box((0,0,1.08),(6.65,2.69,.83),'Camo')
a.box((-.27,0,1.66),(5.98,2.83,.57),'Armour')
a.box((3,0,1.56),(1.36,2.78,.27),'Armour',(0,.47,0))
a.box((-.1,0,2.0),(5.52,2.45,.15),'Steel')
for side in (-1,1):
    for x in (-2.22,-.88,.84,2.18):
        y=side*1.34
        def wheel(offset,r,dep,m):
            a.tube((x,y+side*offset,.59),(x,y+side*(offset+dep),.59),r,m,48)
        wheel(-.22,.576,.44,'Rubber')
        wheel(.22,.35,.03,'Steel')
        wheel(.25,.29,.06,'Armour')
        wheel(.31,.122,.04,'Camo')
        for j in range(32):
            t=2*pi*j/32
            for h in (-1,1):a.box((x+.572*cos(t),y+h*.116,.59+.572*sin(t)),(.039,.217,.073),'Rubber',(0,-t,.34*h))
            if j%4==0:
                a.tube((x+.21*cos(t),y+side*.31,.59+.21*sin(t)),(x+.21*cos(t),y+side*.34,.59+.21*sin(t)),.023,'Steel',6)
    a.box((0,side*1.47,1.3),(6.59,.4,.1),'Armour')
    for j in range(8):
        x=-2.8+j*.75
        a.box((x,side*1.445,1.71),(.70,.12,.57),R.choice(['Armour','Camo']),(side*.18,0,0))
        for dx in [-.29,.29]:
            a.box((x+dx,side*1.52,1.7),(.043,.04,.05),'Steel')
    for j in range(3):
        a.box((-3.31,side*(.7+j*.16),1.36),(.095,.11,.105),'Lamp')
    a.box((-3.2,side*1.25,.83),(.09,.43,.72),'Rubber')
    for j in range(11):
        a.box((-2.62+j*.12,side*.75,2.11),(.07,.74,.06),'Rubber')
    a.tube((-.91,.7*side,2.16),(-1.18,.75*side,4.2),.019,'Rubber',8,.32)
    for j in range(4):
        a.tube((.11+j*.14,side*.8,2.3),(.26+j*.14,side*1.06,2.55),.063,'Camo')
    a.box((2.24,side*.66,2.1),(.19,.6,.18),'Glass')
a.tube((.22,0,2.03),(.22,0,2.65),1.04,'Armour',10,.68)
a.tube((.15,0,2.65),(.15,0,2.75),.5,'Camo',16)
a.tube((.35,-.1,2.54),(4.93,-.57,2.86),.098,'Steel',14,.61)
a.tube((4.62,-.54,2.84),(5.03,-.58,2.87),.098,'Camo')
a.box((1,-.1,2.52),(.67,.52,.41),'Camo')
a.box((.14,.52,2.77),(.44,.32,.35),'Armour')
a.box((.36,.52,2.8),(.05,.26,.21),'Glass')
from carrier import rear
rear(a,mat)
for side in [-1,1]:
    for dx in [-2.3,-.5,1.7]:
        a.box((dx,side*1.31,2.13),(.85,.43,.41),'Camo')
        for edge in [-.32,.32]:a.box((dx+edge,side*1.31,2.13),(.043,.45,.45),'Steel')
for s in [-1,1]:
    for x in [-2.22,-.88,.84,2.18]:
        for radius in [.37,.48,.535]:
            def ring(t):return (x+radius*cos(t),s*1.566,.59+radius*sin(t))
            for i in range(36):a.tube(ring(i*pi/18),ring((i+1)*pi/18),.009,'Rubber',5)
    for i in range(4):
        a.box((-3.445,s*1.045,1.275+.055*i),(.023,.53,.011),'Steel')
    for i in range(19):
        a.tube((-2.94+i*.32,s*1.66,1.31),(-2.94+i*.32,s*1.68,1.31),.022,'Steel',8)
    for i in range(3):
        a.box((-3.34,s*1.22,.72+.09*i),(.02,.47,.02),'Camo')
    for i in range(10):
        a.box((-1.46+i*.14,s*1.55,1.73),(.087,.13,.42),'Camo')
a.save('Carrier',bevel=.009)
for x,y in [(12,1.32),(43,-1.4),(83,1.25)]:
    place('Carrier',x,bend(x)+y,grade(x)+.048,1,math.degrees(math.atan(bend(x+1)-bend(x))))
h=Model()
for rot in [(0,.8,0),(0,-.8,0),(1.57,0,0)]:
    for t in (-.09,.09):
        p=Euler(rot).to_matrix()@Vector((t,0,0))
        h.box(p,(.027,.205,2.4),'Iron',rot)
    h.box((0,0,0),(.18,.027,2.4),'Steel',rot)
h.save('Hedgehog',bevel=.009)
for x in (18,21,24,50,55,58,63):
    y=bend(x)-rand(3.2,5.1)
    place('Hedgehog',x,y,height(x,y)+.81,1,rand(-40,40))
# Broken verge stones and scree
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3)
rock=bpy.context.object
rock.data.materials.append(bpy.data.materials['Granite'])
for v in rock.data.vertices:
    v.co*=rand(.91,1.1)
    v.co.z=min(.68,v.co.z)*.85
write('Stone',rock)
for j in range(450):
    x=rand(-32,120); y=bend(x)+R.choice([-1,1])*rand(4.6,69)
    r=rand(.13,2.4)*min(1,abs(y-bend(x))*.085)
    place('Stone',x,y,height(x,y)-r*.18,(r,r*.81,r*.75),rand(0,360))
# Telegraph line with sagging twin wires, insulators and warning bands.
p=Model()
mat('Pinewood',(.84,.61,.47),'forest_floor')
poles=[]
for x in range(-52,145,22):
    y=bend(x)+5.7
    z=height(x,y)
    p.tube((x,-y,z-.4),(x,-y,z+8.5),.155,'Pinewood',12,.65)
    p.box((x,-y,z+7.92),(.15,2.43,.17),'Pinewood')
    for i in range(3):p.tube((x,-y,z+.91+i*.22),(x,-y,z+1.02+i*.22),.16,'Chalk')
    for t in [-1,-.42,.42,1]:
        p.tube((x,-y+t,z+8),(x,-y+t,z+8.25),.062,'Glass')
        if poles:
            start=Vector(poles[-1])+Vector((0,t,0));end=Vector((x,-y+t,z+8.25))
            def wire(f): return start.lerp(end,f)-Vector((0,0,.82*sin(f*pi)))
            for j in range(16):p.tube(wire(j/16),wire((j+1)/16),.012,'Rubber',5)
    poles.append((x,-y,z+8.25))
p.save('Power');place('Power')

# Fine seed heads and mixed grass along the road shoulder.
for k,c in enumerate([(.05,.11,.022),(.093,.137,.038),(.21,.215,.061),(.052,.087,.024)]):
    mat('Blade'+str(k),c)
for j in range(2):
    g=Model()
    for i in range(370):
        x,y=rand(-1.3,1.3),rand(-1.3,1.3)
        length=rand(.12,.58)*(.82+.29*sin(x*4+y))*(1 if j else .56)
        m='Blade'+str(R.choice([0,1,1,2,3]))
        for _ in range(9):
            angle=rand(0,2*pi)
            base=Vector((x+rand(-.06,.06),y+rand(-.06,.06),-.1))
            across=Vector((sin(angle),cos(angle),0))*rand(.004,.012)
            lean=Vector((cos(angle),-sin(angle),0))*length*rand(.25,.96)
            high=Vector((0,0,length*rand(.6,1.3)))
            mid=base+lean*.22+high*.69
            g.face([base-across,base+across,mid+across*.58,mid-across*.58],m)
            g.face([mid-across*.58,mid+across*.58,base+lean+high],m)
    g.save('Grass'+str(j))
for i in range(680):
    x=rand(-9,55); y=bend(x)+R.choice([-1,1])*(5.1+rand(0,1)**2*20)
    place('Grass'+str(i%2),x,y,height(x,y),rand(.68,1.4),rand(0,360))

# Project dense glTF needle geometry into layered cutouts. Keep stems in 3D.
import numpy as np
from PIL import Image, ImageFilter
def cloud(name,idx):
    base=Path('sources')/name
    d=json.loads((base/(name+'.gltf')).read_text())
    buf=base/(name+'.bin')
    if not buf.is_file(): raise FileNotFoundError(buf)
    points=[]
    for pr in d['meshes'][idx]['primitives']:
        a=d['accessors'][pr['attributes']['POSITION']]
        v=d['bufferViews'][a['bufferView']]
        arr=np.fromfile(buf,'<f4',count=a['count']*3,offset=v.get('byteOffset',0)+a.get('byteOffset',0))
        assert arr.size==a['count']*3
        points.append(arr.reshape(-1,3))
    pts=np.concatenate(points)
    pts-=pts.min(axis=0)
    pts[:,[0,2]]-=pts[:,[0,2]].max(axis=0)/2
    print(name,pts.max(axis=0))
    return pts/pts[:,1].max()

def pine(key,species,idx,h):
    pts=cloud(species,idx)
    w=2.05*max(abs(pts[:,0]).max(),abs(pts[:,2]).max())
    g=Model()
    g.tube((0,0,-.35),(0,0,h*.97),h*.013,'Pinewood',10,.06)
    for j in range(3):
        t=j*pi/3
        u=pts[:,0]*cos(t)+pts[:,2]*sin(t)
        z=pts[:,1]
        q=pts[:,0]*sin(t)-pts[:,2]*cos(t)
        size=1536
        a=np.zeros((size,size,4),dtype=np.uint8)
        y=np.clip(((1-z)*(size-1)).astype(int),0,size-1)
        x=np.clip(((u/w+.5)*(size-1)).astype(int),0,size-1)
        light=np.clip(.61+.4*z+q/w*.55+.18*np.sin(z*90+u*15),.27,1.35)
        a[y,x,:3]=light[:,None]*np.array([87,105,64])
        a[y,x,3]=255
        tag=key+str(j)
        pic=Image.fromarray(a).filter(ImageFilter.MaxFilter(3))
        pic.save(out/(tag+'.png'))
        mat(tag,diff=tag+'.png',mask=True)
        r=Vector((cos(t),sin(t),0))*float(w*h/2)
        up=Vector((0,0,h))
        g.face([-r,r,r+up,-r+up],tag,[(0,0),(1,0),(1,1),(0,1)])
    g.save(key)
pine('Fir','fir_tree_01',0,16)
pine('Pine','pine_sapling_medium',1,7)
for i in range(1640):
    x=rand(-95,325); y=rand(-210,210)
    if abs(y-bend(x))<9 or (x-55)**2+(y+20)**2<18**2:continue
    if sin(x*.09)+cos(y*.15)<-.63:continue
    place(R.choice(['Fir','Pine','Fir']),x,y,height(x,y)-.52,rand(.62,1.55),rand(0,360))
for i in range(122):
    x=rand(-25,120);y=bend(x)+R.choice([-1,1])*rand(7,33)
    if (x-55)**2+(y+20)**2<17**2: continue
    place(R.choice(['Fir','Pine']),x,y,height(x,y)-.24,rand(.55,1.3),rand(0,360))
# Local crowns use radial, cantilevered branches. Each spray has its own silhouette.
from PIL import ImageDraw
def frond():
    pic=Image.new('RGBA',(1024,1024))
    draw=ImageDraw.Draw(pic)
    def stroke(x,y,a,l,depth,tone):
        x2=x+l*cos(a);y2=y+l*sin(a)
        color=tuple(int(tone*k) for k in ([.85,.73,.51] if depth>=2 else [.77,1,.53]))
        draw.line((x,y,x2,y2),color,width=[2,4,7,15][depth])
        if depth:
            for j in range([0,30,19,20][depth]):
                f=rand(.04,1)
                side=(-1)**j
                stroke(x+f*(x2-x),y+f*(y2-y),a+side*rand(.45,1.21),l*rand(.21,.53)*(1-.72*f),depth-1,rand(65,139))
    stroke(38,512,0,905,3,73)
    pic.save(out/'Needles.png')
frond()
mat('Needles',(1,1,.95),diff='Needles.png',mask=True)
for idx in range(3):
    tree=Model()
    high=rand(13,19)
    tree.tube((0,0,-1.3),(0,0,high),.217,'Pinewood',14,.045)
    for j in range(174):
        f=(j+1)/175
        a=j*2.4+rand(-.23,.23)
        z=high*(.19+.80*f)
        L=rand(1.65,3.35)*(1-f**2)**.72
        direction=Vector((cos(a),sin(a),0))
        side=Vector((-sin(a),cos(a),0))
        up=Vector((0,0,1))
        start=up*z
        end=start+direction*L+up*L*rand(-.34+f*.39,.11+.37*f)
        tree.tube(start,end if f>.34 else start.lerp(end,.37),.031*(1-f*.8),'Pinewood',5,.1)
        if f<(.18+.1*idx) and rand(0,1)<.87: continue
        for t in range(5):
            base=start.lerp(end,.18+t*.146)
            tip=base+(direction+side*((-1)**t)*.61+up*rand(-.4,.7))*L*.54
            for angle in [rand(-.35,.35),rand(1.1,1.85)]:
                vec=(side*cos(angle)+up*sin(angle))*L*.32
                tree.face([base-vec,tip-vec,tip+vec,base+vec],'Needles')
    tree.save('Spruce'+str(idx))
for item in objects:
    key,(x,y,z),s,yaw=item
    if key in ('Fir','Pine'):
        if 156<=math.hypot(x,y)<285:
            item[0]='Spruce'+str(int(abs(x+y))%3)
            item[2]=tuple(v*(.45 if key=='Pine' else .83) for v in s)
            item[1][2]-=.65
        elif math.hypot(x,y)<156:
            item[0]='Spruce'+str(R.randrange(3))
            item[2]=tuple(v*(.49 if key=='Pine' else .94) for v in s)
        else:
            item[1][2]-=1.95
# Ragged outcrops punctuate the valley ridgelines.
for _ in range(620):
    x=rand(64,275); y=rand(-190,190)
    if abs(y-bend(x))<30:continue
    r=rand(1,8)
    place('Stone',x,y,height(x,y)-.31*r,(r,r*.8,r*rand(.6,1.35)),rand(0,360))

# Scanned broadleaf plants
for name,tag,count in [('wild_rooibos_bush','Brush',120),('grass_medium_01','Tuft',300)]:
    bpy.ops.import_scene.gltf(filepath=str(Path('sources',name,name+'.gltf').absolute()))
    choices=[o for o in bpy.context.selected_objects if o.type=='MESH']
    ob=max(choices,key=lambda o:len(o.data.polygons))
    ob.location=(0,0,0)
    ob.data.materials.clear()
    mat(tag,(1.2,1.4,.83),name)
    ob.data.materials.append(bpy.data.materials.new(tag))
    print(tag,ob.dimensions[:])
    scale=(1.35 if tag=='Brush' else .48)/max(ob.dimensions.z,.01)
    write(tag,ob)
    for i in range(count):
        x=rand(-6,72);y=bend(x)+R.choice([-1,1])*rand(4.4,18)
        place(tag,x,y,height(x,y)-.045,scale*rand(.54,1.4),rand(0,360))

# Water tower, diagonal bracing, guard rail and maintenance ladder.
tower=Model()
for i in range(6):
    t=i*pi/3
    def leg(phi,z):
        r=2.6-.072*z
        return (r*cos(phi),r*sin(phi),z)
    tower.tube(leg(t,-3),leg(t,12),.114,'Steel')
    for z in range(0,12,3):
        tower.tube(leg(t,z),leg(t+pi/3,z+3),.041,'Iron')
        tower.tube(leg(t,z+3),leg(t+pi/3,z),.041,'Steel')
tower.tube((0,0,10.7),(0,0,11.9),1.15,'Steel',36,2.2)
tower.tube((0,0,11.9),(0,0,16),2.55,'Chalk',40)
tower.tube((0,0,16),(0,0,17.8),2.84,'Steel',36,.05)
for j in range(7):
    tower.tube((0,0,11.96+j*.65),(0,0,12+j*.65),2.595,'Iron',40)
for y in [-.3,.3]:tower.tube((-2.78,y,-1),(-2.78,y,16.2),.047,'Iron')
for i in range(48):tower.tube((-2.78,-.3,.34*i),(-2.78,.3,.34*i),.03,'Steel')
tower.save('Tower')
place('Tower',48,-14,height(48,-14))
# Corrugated depot and field containers
mat('Canvas',(.49,.52,.31),'asphalt_02',rough=.91)
mat('Tin',(.44,.47,.45),'rock_face_03',rough=.51,metal=True)
shed=Model()
for i in range(24):
    def arch(j,x):
        t=j*pi/24
        return (x,5*cos(t),1.4+5*sin(t))
    shed.face([arch(i,-8),arch(i,8),arch(i+1,8),arch(i+1,-8)],'Canvas',[(0,0),(6,0),(6,.35),(0,.35)])
    for x in range(-8,9,2):
        shed.tube(arch(i,x),arch(i+1,x),.065,'Steel',6)
    for x in [-8,8]:
        shed.face([(x,0,1.4),arch(i,x),arch(i+1,x)],'Canvas')
for s in [-1,1]:
    shed.box((0,s*5,-.65),(16,.15,4.1),'Canvas')
    shed.box((s*8,0,-.63),(.1,10,4.1),'Canvas')
    shed.box((s*8.12,0,1.2),(.12,6,4),'Rubber')
    for y in [-3,3]:shed.box((s*8.25,y,1),(.22,.16,5),'Steel')
shed.save('Depot')
place('Depot',63,-20,height(63,-20),1,16)
cargo=Model()
cargo.box((0,0,1.1),(6,2.4,2.7),'Tin')
for s in [-1,1]:
    for j in range(26):
        cargo.box((-2.91+j*.23,s*1.236,1.12),(.102,.089,2.61),'Camo')
    for z in [-.17,2.46]:
        cargo.box((0,s*1.24,z),(6.2,.12,.13),'Steel')
    cargo.box((-3.03,s*.58,1.13),(.1,1.13,2.49),'Canvas')
    for y in [.15,.93]:cargo.tube((-3.14,s*y,0),(-3.14,s*y,2.29),.037,'Steel')
cargo.save('Freight',bevel=.012)
for x,y in [(41,-10),(44,-22),(71,-8),(80,9)]:
    place('Freight',x,y,height(x,y),1,rand(-18,18))

# Wind-sheared smoke layers, procedurally seeded optical density.
gen=np.random.default_rng(624)
yy,xx=np.mgrid[0:1024,0:512]
v=1-yy/1024
def noise(nx,ny):
    a=gen.random((ny,nx),dtype=np.float32)
    return np.asarray(Image.fromarray(a).resize((512,1024),Image.Resampling.BICUBIC))-.5
for j in range(2):
    n=sum(noise(k,k*2)*s for k,s in [(5,.67),(11,.44),(28,.23),(61,.17),(130,.075)])
    x=(xx-235)/512-.25*v+.13*n
    density=np.exp(-(x/(.03+.23*v))**2)*np.clip((1-v)*1.75,0,1)*np.clip(.56+n*1.65,0,1)
    rgba=np.zeros((1024,512,4),dtype=np.uint8)
    rgba[:,:,:3]=np.clip(37+105*v[:,:,None]+n[:,:,None]*92,16,220)
    rgba[:,:,3]=np.clip(density*316,0,255)
    tag='Smoke'+str(j)
    Image.fromarray(rgba).save(out/(tag+'.png'))
    mat(tag,diff=tag+'.png',trans=True)
plume=Model()
for i in range(4):
    d=Vector((sin(i*.71),cos(i*.71),0))*10
    u=Vector((2,0,35))
    plume.face([-d,d,d+u,-d+u],'Smoke'+str(i%2))
plume.save('Plume')
for x,y in [(43,bend(43)-1.4),(114,-31)]:
    place('Plume',x,y,height(x,y)+1.4)

# Debris on the shoulder and occasional chips in the carriageway.
chips=Model()
for i in range(2600):
    x=rand(-6,49)
    k=R.choice([-1,1])*(3.54+rand(-.6,.87))
    if i%8==0:k=rand(-3,3)
    y=bend(x)+k
    z=grade(x)+(.049 if abs(k)<3.29 else .005)
    r=rand(.006,.041)
    chips.box((x,-y,z),(r*1.44,r,r*.88),R.choice(['Granite','Forest','Track']),(rand(-.4,.4),rand(-.3,.3),rand(0,6)))
chips.save('Chips');place('Chips')
# Staggered earth-filled sacks, flattened top, stitched waist and end ties.
mat('Hessian',(.92,.75,.47))
mat('Thread',(.17,.114,.044))
bag=Model()
def sack(t,a):
    f=1-.38*abs(t)**5+.04*sin(19*t+3*a)+.018*cos(36*t-4*a)
    return (.423*t+.012*cos(a*2+t*6),.216*f*math.copysign(abs(cos(a))**.52,cos(a)),.132*f*math.copysign(abs(sin(a))**.54,sin(a))+.012*sin(t*6+a)-.016*t*t)
for i in range(14):
    s=i/7-1
    for j in range(16):
        a=j*pi/8
        bag.face([sack(s,a),sack(s,a+pi/8),sack(s+1/7,a+pi/8),sack(s+1/7,a)],'Hessian',[(s,j/16),(s,(j+1)/16),(s+1/7,(j+1)/16),(s+1/7,j/16)],True)
    for a in [0,pi]:bag.tube(sack(s,a),sack(s+1/7,a),.005,'Thread',5)
for s in [-1,1]:
    for i in range(16):
        bag.face([sack(s,i*pi/8),sack(s,(i+1)*pi/8),(.44*s,0,0)],'Hessian')
bag.save('Sack',True)
for x,y,ang,n in [(6,-3.36,78,7),(8.4,-5.7,4,5),(32,6.2,12,6),(36,-8.4,78,9)]:
    for j in range(4):
        for i in range(n-j%2):
            dx=(i+.5*(j%2)-n/2)*.79
            px=x+dx*cos(math.radians(ang));py=y+dx*sin(math.radians(ang))
            place('Sack',px+rand(-.04,.04),py+rand(-.05,.05),height(px,py)+.106+j*.203,(rand(.98,1.09),rand(.98,1.22),rand(.9,1.08)),ang+rand(-10,10))

# Splintered trunks, fallen branches, burnt carriageway, supply cases.
debris=Model()
mat('Char',(.018,.016,.014))
mat('Splinter',(.3,.196,.09))
for x,k in [(9,-6),(23,7),(47,-5),(38,6),(67,-9)]:
    y=bend(x)+k
    z=height(x,y)
    p=Vector((x,-y,z-.35))
    q=p+Vector((.18,.08,rand(1.4,3.6)))
    debris.tube(p,q,.24,'Pinewood',11,.66)
    for i in range(11):
        a=q+Vector((.13*cos(i),.13*sin(i),-.13))
        debris.tube(a,a+Vector((.025,.02,rand(.13,.59))),.047,'Splinter',5,.02)
    debris.tube(p+Vector((0,0,.5)),p+Vector((3.5,0,.4)),.16,'Pinewood',10,.71)
for j in range(720):
    x=rand(-5,65)
    k=R.choice([-1,1])*rand(3.17,5.15)
    p=Vector((x,-bend(x)-k,max(height(x,bend(x)+k),grade(x)+.07-.007*abs(k))))
    debris.tube(p,p+Vector((rand(.05,.33),rand(-.14,.14),.01)),rand(.003,.015),'Pinewood',5,.38)
for j in range(130):
    x=rand(40,48)
    k=rand(-3.2,1.3)
    debris.box((x,-bend(x)-k,grade(x)+.056),(rand(.12,.91),rand(.09,.55),rand(.03,.12)),R.choice(['Char','Rubber','Steel']),(0,rand(-.2,.2),rand(0,6)))
debris.save('Debris');place('Debris')
case=Model()
case.box((0,0,.205),(.89,.5,.4),'Camo')
case.box((0,0,.394),(.91,.52,.062),'Armour')
for s in [-1,1]:
    case.box((s*.31,0,.21),(.046,.529,.447),'Steel')
    case.box((0,s*.261,.28),(.2,.025,.055),'Iron')
    for j in range(4):case.box((s*.137+j*.017,s*.26,.22),(.01,.014,.07),'Chalk')
case.save('Case',bevel=.005)
for x,y in [(7,-4.1),(8,-4.8),(30,6),(43,-8),(60,-13),(34,-6)]:
    for j in range(2):place('Case',x,y,height(x,y)+.435*j,1,rand(-19,19))
for j in range(210):
    x=rand(-7,75)
    y=bend(x)+R.choice([-1,1])*rand(4.6,6.4)
    place('Grass0',x,y,height(x,y),rand(.35,.87),rand(0,360))
finishes(out,materials)
import viewmodel, shoulder
viewmodel.build(Model,mat,out)
import closeup
closeup.build(Model,mat,out)
shoulder.paint(out,materials)
import arsenal
arsenal.build(Model,mat,out)
(out/'world.json').write_text(json.dumps(dict(materials=materials,meshes=meshes,objects=objects,start=[0,-2.68,1.3])))

