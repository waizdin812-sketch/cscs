"""Skinned first person arms, weapon and a frame-addressable animation take.
Work in Blender metres, write centimetres to UE. +X forward, +Y left.
"""
from pathlib import Path
from math import pi, sin, radians
from mathutils import Vector, Matrix, Euler
import bpy
from closeup import glove, rifle, sleeve, optic

FPS=60
END=288
OUT=Path("scene/Ridge/Art")
WRISTS={'l':(.421,.077,-.129),'r':(.130,-.056,-.181)}
ELBOWS={'l':(.117,.28,-.275),'r':(-.165,-.25,-.325)}
FINGERS=('little','ring','middle','index','thumb')
def clamp(t):return max(0.,min(1.,t))
def smooth(t):
    t=clamp(t)
    return t*t*(3-2*t)
def at(t,keys):
    for (a,x),(b,y) in zip(keys,keys[1:]):
        if t<=b:return x+(y-x)*smooth((t-a)/(b-a))
    return keys[-1][1]
def translate(p):return Matrix.Translation(Vector(p)*100)
def motion(pivot,pos=(0,0,0),angles=(0,0,0)):
    r=Euler([radians(x) for x in angles]).to_matrix().to_4x4()
    return translate(pos)@translate(pivot)@r@translate(pivot).inverted()
def between(a,b,w):
    if w<=0:return {a:1.}
    if w>=1:return {b:1.}
    return {a:1-w,b:w}

class Skin:
    def __init__(self):
        self.v=[];self.polys=[];self.uv=[];self.slots=[];self.smooth=[];self.weights=[]
        self.indices={};self.bones={};self.part='receiver';self.hand={};self.side='l'
    def bone(self,k,parent,p,q=None):
        if q is None:q=Vector(p)+Vector((0,.022,0))
        self.bones[k]=(parent,Vector(p),Vector(q))
    def fingers(self,raw,coords):
        side=self.side
        # Identify fingers on the unposed base before knuckles overlap.
        def channel(p):
            x,y,z=p;t=-z
            if x>44+max(0,t-100)*.64 and t<120:return 4
            return sum(x>j for j in (-23,1,22))
        for i,name in enumerate(FINGERS):
            tip=(162,190,203,186,110)[i]
            start=(94,98,100,100,44)[i]
            stops=[start,start+.44*(tip-start),start+.748*(tip-start),tip]
            keys=[name+'_'+str(k+1)+'_'+side for k in range(3)]
            rows=[(-p[2],q) for p,q in zip(raw,coords) if channel(p)==i]
            pivots=[]
            for h in stops:
                near=[Vector(q) for t,q in rows if abs(t-h)<3.2]
                pivots.append(sum(near,Vector())/len(near))
            for k,key in enumerate(keys):
                self.bone(key,keys[k-1] if k else 'hand_'+side,pivots[k],pivots[k+1])
            for t,q in rows:
                k=2 if t>stops[2]-6 else 1 if t>stops[1]-6 else 0
                w=smooth((t-stops[k]+6)/12)
                self.hand[id(q)]=between(keys[k-1] if k else 'hand_'+side,keys[k],w)
    def weight(self,p):
        if self.part=='hand':return self.hand[id(p)]
        if self.part!='sleeve':return {self.part:1.}
        s=self.side
        a,b=Vector(ELBOWS[s]),Vector(WRISTS[s])
        t=(Vector(p)-a).dot(b-a)/(b-a).length_squared
        return between('forearm_'+s,'hand_'+s,smooth((t-.57)/.30))
    def face(self,pts,m,uv=None,smooth=False):
        face=[]
        for p in pts:
            w=self.weight(p)
            key=tuple(round(float(x),6) for x in p)+tuple(w.keys())
            if key not in self.indices:
                self.indices[key]=len(self.v)
                self.v.append(Vector(p)*100);self.weights.append(w)
            face.append(self.indices[key])
        if len(set(face))<len(face):return
        self.polys.append(tuple(face));self.uv.extend(uv or [(0,0),(1,0),(1,1),(0,1)][:len(pts)])
        self.smooth.append(smooth);self.slots.append(m)
    def geometry(self):
        from mathutils import Euler
        # Share the hard-surface primitives with the static props.
        self.bone('root',None,(0,0,0))
        self.bone('receiver','root',(.217,0,-.10))
        for name,p in [('bolt',(.238,0,-.076)),('charging_handle',(.163,0,-.061)),
                       ('trigger',(.264,0,-.128)),('magazine',(.314,0,-.134)),
                       ('muzzle',(.790,0,-.076))]:
            self.bone(name,'receiver',p)
        def part(n):
            self.part=next((k for k in ('bolt','charging_handle','trigger','magazine') if n.startswith(k+'_')),'receiver')
        rifle(self,part)
        self.part='receiver';optic(self)
        for s in ('l','r'):
            self.side=s
            self.bone('forearm_'+s,'root',ELBOWS[s],WRISTS[s])
            self.bone('hand_'+s,'forearm_'+s,WRISTS[s],(.472,.02,-.116) if s=='l' else (.207,-.03,-.166))
            self.part='hand';glove(self,s=='l',self.fingers)
            self.part='sleeve';sleeve(self,s=='l')
    def bind(self):
        geo=bpy.data.meshes.new('RidgeArms')
        geo.from_pydata(self.v,[],self.polys)
        uv=geo.uv_layers.new()
        for l,p in zip(uv.data,self.uv):l.uv=p
        keys=list(dict.fromkeys(self.slots))
        for k in keys:geo.materials.append(bpy.data.materials.new(k))
        for p,m,s in zip(geo.polygons,self.slots,self.smooth):
            p.use_smooth=s;p.material_index=keys.index(m)
        mesh=bpy.data.objects.new('RidgeArms',geo)
        bpy.context.collection.objects.link(mesh)
        self.rig=rig=bpy.data.objects.new('Armature',bpy.data.armatures.new('Rig'))
        bpy.context.collection.objects.link(rig)
        bpy.context.view_layer.objects.active=rig
        bpy.ops.object.mode_set(mode='EDIT')
        for k,(parent,a,b) in self.bones.items():
            bone=rig.data.edit_bones.new(k);bone.head=a*100;bone.tail=b*100
            if parent:bone.parent=rig.data.edit_bones[parent]
        bpy.ops.object.mode_set(mode='OBJECT')
        groups={k:mesh.vertex_groups.new(name=k) for k in self.bones}
        for i,w in enumerate(self.weights):
            for k,weight in w.items():groups[k].add([i],float(weight),'REPLACE')
        mesh.parent=rig
        mesh.modifiers.new('Animated grip','ARMATURE').object=rig
        bpy.ops.object.select_all(action='DESELECT')
        mesh.select_set(True);rig.select_set(True)
        print('Skin:',len(self.v),len(self.polys),len(groups),keys)
        self.rest={b.name:b.matrix_local.copy() for b in rig.data.bones}
    def pose(self,f):
        # A take with neutral boundaries. The game samples each range independently.
        # 0..120 breath, 124..136 impulse, 140..260 mag change, 264..288 raise.
        t=f-140
        pulse=at(f,[(124,0),(126,1),(129,.34),(133,-.08),(136,0)])
        raise_in=at(f,[(264,0),(278,1),(283,.32),(288,0)])
        breath=sin(f*pi/60) if f<=120 else 0
        cant=at(t,[(0,0),(5,.08),(20,1.03),(27,1),(40,.98),(51,.89),(66,.91),
                   (80,1),(85,1.044),(92,.985),(98,.9),(115,-.033),(120,0)])
        # Roll to show the well. Counter at the shoulder during the seating impulse.
        seat=at(t,[(79,0),(84,1),(87,-.26),(94,0)])
        gun=motion((.21,0,-.085),(.045*cant-.015*pulse,.006*breath-.015*cant,
            .134*cant+.010*seat+.002*breath-.019*raise_in),
            (31*cant-1.1*pulse-6*raise_in,-4*cant-1.05*pulse+2*raise_in,10*cant-.6*pulse))
        transforms={'root':Matrix.Identity(4),'receiver':gun}
        release=at(t,[(27,0),(31,.016),(42,.154),(51,.278),(57,.46),(61,.46),
                       (68,.204),(74,.113),(78,.089),(84,0)])
        arc=at(t,[(37,0),(52,1),(58,1),(68,.29),(77,0)])
        mag=motion((.325,0,-.23),(.22*release-.13*arc,.035*arc,-release),(-12*arc,16*arc,18*arc))
        transforms['magazine']=gun@mag
        transforms['trigger']=gun@motion((.264,0,-.128),(0,0,0),(0,12*pulse,0))
        transforms['bolt']=gun@translate((-.044*max(pulse,0),0,0))
        grip=at(t,[(4,0),(24,1),(92,1),(112,0)])
        loose=at(t,[(3,0),(12,1),(24,.02),(28,0),(89,0),(97,1),(112,0)])
        reach=at(t,[(5,0),(15,1),(24,0),(90,0),(102,1),(113,0)])
        # Palm rotates around its grip centre. Magazine and hand share a transform
        # throughout the pull, offscreen exchange, alignment and seating.
        palm=motion((.478,0,-.098),(-.142*grip,.058*reach,-.136*grip-.047*reach),
                    (10*reach,-72*grip,-6*grip+6*reach))
        for s in ('l','r'):
            hand=gun@mag@palm if s=='l' else gun
            a,b=Vector(ELBOWS[s])*100,Vector(WRISTS[s])*100
            target=hand@b
            direction=(target-a).normalized()
            r=(b-a).rotation_difference(direction).to_matrix().to_4x4()
            transforms['forearm_'+s]=Matrix.Translation(target)@r@Matrix.Translation(-b)
            transforms['hand_'+s]=hand
            for j,name in enumerate(FINGERS):
                tr=hand
                for link in range(1,4):
                    k=name+'_'+str(link)+'_'+s
                    if s=='l':
                        angle=(12,24,28)[link-1]*loose*(1.15-.08*j)
                        rot=(angle+grip*2,0,loose*(j-1.5)*2) if j<4 else (0,-angle*.44,angle*.40)
                    else:
                        rot=(0,0,(-7*pulse+cant*2) if name=='index' else -.65*pulse)
                    tr=tr@motion(self.bones[k][1],angles=rot);transforms[k]=tr
        for k,(p,_,_) in self.bones.items():
            if k not in transforms:continue
            b=self.rig.pose.bones[k];rest=self.rest[k]
            mat=rest.inverted()@(transforms[p].inverted() if p else Matrix.Identity(4))@transforms[k]@rest
            b.location=mat.translation
            q=mat.to_quaternion()
            if q.dot(b.rotation_quaternion)<0:q.negate()
            b.rotation_quaternion=q
            for prop in ['location','rotation_quaternion']:b.keyframe_insert(prop,frame=f,group=k)

def build(Model):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene;sc.unit_settings.scale_length=1.0
    sc.render.fps=FPS;sc.frame_start=0;sc.frame_end=END
    OUT.mkdir(parents=True,exist_ok=True)
    Skin.box=Model.box;Skin.tube=Model.tube
    # glTF importer converts metres into scene units. Switch to cm only after import.
    obj=Skin();obj.geometry()
    assert max(abs(x) for v in obj.v for x in v)<110, "unexpected first-person mesh scale"
    sc.unit_settings.scale_length=.01
    obj.bind()
    for frame in range(END+1):obj.pose(frame)
    obj.rig.animation_data.action.name='PatrolMotion'
    sc.frame_set(0)
    bpy.ops.wm.save_as_mainfile(filepath=str(Path('PatrolRig.blend').resolve()),compress=True)
    bpy.ops.export_scene.fbx(filepath=str((OUT/'SK_Patrol.fbx').resolve()),use_selection=True,
        object_types={'ARMATURE','MESH'},use_mesh_modifiers=False,add_leaf_bones=False,
        axis_forward='-Y',axis_up='Z',use_space_transform=False,mesh_smooth_type='FACE',
        bake_anim=True,bake_anim_use_all_actions=False,bake_anim_use_nla_strips=False,
        bake_anim_simplify_factor=0,bake_anim_step=1)
