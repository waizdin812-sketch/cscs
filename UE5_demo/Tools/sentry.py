"""Bake the Ridge sentry. Work in centimetres with +X forward and +Y left."""
from math import sin,cos,pi,sqrt,radians,copysign
from pathlib import Path
import bpy
from mathutils import Matrix,Vector as V,Euler
from patrol_rig import Skin,at,smooth,between
from closeup import rifle,optic,glove

def T(p):return Matrix.Translation(V(p))
def R(x=0,y=0,z=0):return Euler(tuple(map(radians,(x,y,z)))).to_matrix().to_4x4()
def around(p,r):return T(p)@r@T(-V(p))
def seg(a,b,c,d):
    return T(c)@(V(b)-V(a)).rotation_difference(V(d)-V(c)).to_matrix().to_4x4()@T(-V(a))
def hinge(a,b,p,L):
    v=b-a
    axis=v.normalized()
    return (a+b)*.5+(V(p)-axis*axis.dot(V(p))).normalized()*sqrt(max(0,L*L-v.length_squared*.25))
def power(a,n):return copysign(abs(a)**n,a)

def library():
    # Quaternius UAL1 Standard, no root motion. Sample in a clean scene so
    # the source mannequin and its actions never enter the exported FBX.
    import hashlib
    path=Path("UAL1.glb")
    if hashlib.sha256(path.read_bytes()).hexdigest()!='69591853d817488edaa8fd9bf8fc1d821eaeaf789f8627b3cd23b41c4ed67997':
        raise ValueError("UAL1.glb differs from the Standard source")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene;sc.render.fps=30
    bpy.ops.import_scene.gltf(filepath=str(path.resolve()))
    rig=next(o for o in sc.objects if o.type=='ARMATURE')
    for track in rig.animation_data.nla_tracks:track.mute=True
    keys=['pelvis','Head','neck_01']+[b+'_'+s for s in 'lr' for b in ('thigh','calf','foot','ball','upperarm','lowerarm','hand')]
    clips={}
    for clip,first,last in [('Idle_Loop',0,60),('Walk_Loop',65,95),('Jog_Fwd_Loop',100,120),
                             ('Hit_Chest',220,232),('Death01',302,362)]:
        a=bpy.data.actions[clip+'_Armature'];rig.animation_data.action=a
        for f in range(first,last+1):
            tick=(f-first)/(last-first)*a.frame_range[1]
            sc.frame_set(int(tick),subframe=tick%1)
            def joint(name):
                p=rig.matrix_world@rig.pose.bones[name].head
                return V((-p.y+.05,p.x,p.z))*105
            clips[f]={key:joint(key) for key in keys}
        print(clip,first,last)
    return clips

def drive(mats,c,f):
    from math import atan2,degrees
    dying=f>=302
    pain=220<=f<=232
    moving=65<=f<=120
    jogging=100<=f<=120
    src=c['pelvis']
    center=(c['thigh_l']+c['thigh_r'])*.5
    hips=V((center.x,center.y,center.z+1.6))
    if dying:hips.z+=10*smooth((f-320)/17)
    else:hips.x=0
    line=c['Head']-src
    shoulders=c['upperarm_l']-c['upperarm_r']
    yaw=degrees(atan2(-shoulders.x,shoulders.y))
    roll=degrees(atan2(-line.y,line.z))
    lean=degrees(atan2(line.x,line.z))
    if not dying:
        yaw*=.57
        if pain:lean-=2
        elif not moving:lean=6+lean*.3
        else:lean=lean*.68
    else:
        roll*=.35
        lean=max(-91,lean)
    hip=T(hips-V((0,0,94)))
    body=hip@around((0,0,94),R(roll,lean,yaw))
    head=body@around((0,0,153),R(0,-lean*(.12 if dying else .65),-yaw*.6+ (14*sin(f*pi/30) if f<=60 else 0)))
    # Preserve two-handed rifle contact during locomotion. On death release
    # the carbine while the arms follow the source elbows and wrists.
    w=body@T((6,-9,162 if dying or pain else 146))@R(0,-9 if dying or pain else 10,6)
    drop=smooth((f-311)/23) if dying else 0
    gun=w.lerp(T((-24,38,6))@R(91,1,34),drop)
    mats.update(hips=hip,spine=body,head=head,weapon=gun,mag=gun,muzzle=gun)
    for l,s in [('L',1),('R',-1)]:
        def j(name):return c[name+'_'+l.lower()]
        y=11*s
        a=hips+V((0,y,0))
        foot=j('foot').copy()
        toe=j('ball')-foot
        pitch=degrees(atan2(-toe.z,toe.x))-31
        if not dying:
            if moving:
                foot.x*=.67 if jogging else .74
                foot.z=10+max(0,foot.z-11)*(.7 if jogging else .86)
                foot.y=foot.y*.7+s*5
                pitch*=.64
            else:
                foot=V((7*s,13*s,10))
                pitch=0
        else:
            foot.z=max(10,foot.z)
            pitch=max(-87,min(52,pitch))
        guide=j('calf')-(j('thigh')+j('foot'))*.5
        knee=hinge(a,foot,guide.normalized()+V((.14,.06*s,0)),44.8)
        mats['thigh'+l]=seg((0,y,94),(0,y,52),a,knee)
        mats['shin'+l]=seg((0,y,52),(0,y,10),knee,foot)
        mats['boot'+l]=T(foot)@R(0,pitch,7*s)@T((0,-y,-10))
        y=21*s
        shoulder=body@V((0,y,146))
        origin=V((42,7.7,-13) if s==1 else (13,-5.6,-18))
        arm=w
        if dying:
            hand=j('hand').copy()
            hand.z=max(9,hand.z)
            hand=shoulder+(hand-shoulder).normalized()*min((hand-shoulder).length,60)
            arm=w.lerp(T(hand)@R(0,145,25*s)@T(-origin),smooth((f-306)/20))
        wrist=arm@origin
        pole=V((-.32,s*.54,-1))
        if dying:pole=pole.lerp((j('lowerarm')-(j('upperarm')+j('hand'))*.5).normalized(),smooth((f-306)/20))
        elbow=hinge(shoulder,wrist,pole,31)
        mats['arm'+l]=seg((0,y,146),(0,y,114),shoulder,elbow)
        mats['elbow'+l]=seg((0,y,114),(0,y,85),elbow,wrist)
        mats['palm'+l]=arm

class Officer(Skin):
    def weight(self,p):
        if not self.joint:return {self.part:1}
        parent,z=self.joint
        return between(self.part,parent,smooth((p[2]*100-z+5)/10))
    def use(self,part,joint=None):
        self.part=part
        self.joint=joint
    def link(self,k,p,a):
        self.bone(k,p,V(a)*.01)
        self.use(k)
    def profile(self,x,y,rows,m='Navy',shape=.86,fold=0,n=32):
        # Rounded sections with narrowing cuffs and asymmetric fabric creases.
        def point(row,i):
            z,w,d,*shift=row
            a=i*2*pi/n
            ripple=fold*(.55*sin(z*1.24+2*cos(a*2+z*.18))+.31*cos(5*a+z*.32)+.14*sin(12*a+z))
            return V((x+(shift[0] if shift else 0)+(w+ripple)*power(cos(a),shape),
                      y+(d+ripple)*power(sin(a),shape),z))*.01
        for j,(lo,hi) in enumerate(zip(rows,rows[1:])):
            for i in range(n):
                self.face([point(row,k) for row,k in [(lo,i),(lo,i+1),(hi,i+1),(hi,i)]],m,
                    [(k/n,row[0]/34) for row,k in [(lo,i),(lo,i+1),(hi,i+1),(hi,i)]],True)
        for row,direction in [(rows[0],-1),(rows[-1],1)]:
            self.face([point(row,i*direction) for i in range(n)],m,
                [(.5+.5*cos(i*2*pi/n),.5+.5*sin(i*2*pi/n)) for i in range(n)])
    def pad(self,p,size,m='Guard',shape=.36):
        x,y,z=p;a,b,h=V(size)*.5
        self.profile(x,y,[(z+h*i,a*j,b*j) for i,j in [(-1,.81),(-.87,.97),(-.68,1),(.68,1),(.87,.97),(1,.81)]],m,shape,n=20)
    def bar(self,p,d,m='Underlay'):
        self.box(V(p)*.01,V(d)*.01,m)
    def cord(self,a,b,r,m='RubberLip'):
        self.tube(V(a)*.01,V(b)*.01,.01*r,m)
    def label(self,x,z,back=1):
        self.pad((x,0,z),(1,23,7),'RubberLip')
        # Sewn stencilled SWAT patch, viewed from either side.
        glyphs=('F88FF11F','99999FF6','699FF999','F6666666')
        for k,glyph in enumerate(glyphs):
            for j,row in enumerate(glyph):
                for i in range(4):
                    if int(row,16)&(8>>i):
                        self.bar((x+back*.55,-back*(9.5-5*k-i),z+2.45-.70*j),(.18,1.02,.71),'Tape')
    def uniform(self):
        self.link('root',None,(0,0,0))
        self.link('hips','root',(0,0,94))
        self.profile(0,0,[(83,8,13),(89,13,17),(98,13.8,17.6),(108,12,15)])
        self.pad((0,0,102),(29,38,6),'Underlay',.72)
        self.pad((14.6,0,102),(2,8,4),'Oxide')
        self.link('spine','hips',(0,0,102))
        self.profile(0,0,[(102,12,16),(111,13,17),(134,15,20),(146,13,21),(151,10,17),(154,8,8)])
        self.profile(0,0,[(108,14,17),(110,16,18),(133,17,20),(140,16,18),(147,13,12)],'Cordura',.56)
        for s in (-1,1):
            self.pad((s*15,0,127),(5,31,35),'Cordura')
            self.label(s*17.7,137,s)
            for j in range(6):
                self.pad((s*17.8,0,111+j*3.8),(1,30,2.5),'Guard')
                for i in range(-3,4):self.bar((s*18.35,4*i,111+j*3.8),(.18,.27,2.45),'Underlay')
            self.pad((0,s*13,146),(26,7,11),'Cordura')
            self.pad((12,s*13,144),(4,6.3,6),'RubberLip')
            self.bar((14.1,s*13,144),(.4,5,1),'Oxide')
            for y in (6,13):
                self.pad((10,s*y,101),(10,6.4,9),'Guard')
                self.pad((13,s*y,103),(5.5,6.6,4),'Cordura')
            self.pad((-6,s*18,104),(14,6,11),'Guard')
            self.pad((-6,s*21,106),(13,2,4),'Cordura')
        for y in (-10,0,10):
            self.pad((19,y,122),(5,7.8,19),'GunOil')
            self.pad((20,y,119),(7,9.3,17),'Cordura')
            for z in (114,118,122):self.pad((23.4,y,z),(1,8.7,2.2),'Guard')
            self.cord((23,y,126),(18,y,132),.46)
        self.pad((14,-15,133),(7,7,15),'RubberLip')
        self.pad((17.6,-15,136),(1,5,3),'Visor')
        for j in range(5):self.bar((17.8,-15,134-j),(.4,5,.44),'Oxide')
        self.cord((14,-16,140),(14,-16,149),.58)
        for s in (-1,1):
            self.cord((14,s*11,149),(18,s*12,135),.84)
            for z in (108,112,116,120):self.bar((24,s*10,z+4),(.2,2,.45),'Underlay')
        self.pad((-20,0,122),(9,27,24),'Cordura')
        self.pad((-24,0,122),(3,22,19),'Guard')
        self.cord((-15,15,125),(-16,16,170),.43)
        for i in range(24):
            self.cord((13,-14+.5*cos(i),141+i*.7),(13,-14+.5*cos(i+1),141+(i+1)*.7),.29)
        self.link('head','spine',(1,0,153))
        self.profile(2,0,[(148,8,8),(155,8,8),(158,9,8,2),(161,11,9,2),(169,12,9.6),(174,11,9),(180,6,7)],'Underlay')
        self.pad((13,0,162),(6.6,15,10),'Guard',.78)
        for z in range(159,165):self.pad((16.1,0,z),(1,7,.48),'RubberLip')
        self.pad((11.4,0,170),(8,21,8.8),'RubberLip',.65)
        self.pad((14,0,170.4),(5.2,19.8,6.7),'Visor',.82)
        for s in (-1,1):
            self.cord((12,6*s,161),(15,8*s,161),3.2,'RubberLip')
            self.cord((15,8*s,161),(16,8.5*s,161),2.65,'Oxide')
            self.cord((16,8.5*s,161),(16.3,8.7*s,161),2.18,'Underlay')
            for z in (160,161,162):self.bar((16.4,8.7*s,z),(.23,3,.34),'GunOil')
            self.pad((8,8*s,178),(6,3,2),'Guard')
            self.cord((14,3*s,177),(3,11*s,172),.34,'Underlay')
        self.pad((16,0,167.2),(1.8,4,2.7),'Underlay')
        self.profile(1,0,[(171,13,11),(173,14,12),(176,13.7,11.8),(180,11.8,10.6),(183,8,7),(184,3,3)],'Cordura')
        self.profile(1,0,[(171,13.4,11.4),(172.3,14.2,12.2)],'Guard')
        self.pad((14,0,176),(3,7,5.5),'GunOil')
        self.pad((15.6,0,176),(1.7,4.6,3),'Oxide')
        for s in (-1,1):
            self.use("head")
            self.pad((0,10.8*s,168),(9,5,12),'RubberLip',.8)
            self.pad((0,13*s,168),(7,2,9),'Guard')
            self.pad((1,11.6*s,175),(15,2,3.6),'GunOil')
            for x in (-4,0,4):self.pad((x,s*12.8,175),(1,.6,1),'HardEdge')
            self.limbs(s)
        self.use('head')
        self.cord((0,13,167),(11,12,161),.42)
        self.cord((11,12,161),(17,4,161),.42)
        self.pad((17,4,161),(2,4,2),'Underlay')
    def limbs(self,s):
        l='L' if s==1 else 'R'
        y=s*11
        self.link('thigh'+l,'hips',(0,y,94))
        self.profile(0,y,[(z,8+.08*(z-51),8+.053*(z-51)) for z in range(49,96)],fold=.62)
        self.pad((0,y+s*9,73),(16,6,20),'Navy')
        self.pad((0,y+s*12,79),(16,2,6),'Cordura')
        self.pad((0,y,63),(19.6,19.4,2),'Guard',.85)
        self.pad((2,y+9*s,61),(4,2,5),'Oxide')
        self.pad((0,y,60),(18,18,3),'Underlay',.8)
        self.link('shin'+l,'thigh'+l,(0,y,52))
        self.use('shin'+l,('thigh'+l,52))
        self.profile(0,y,[(z,6+.055*(z-15),6+.052*(z-15)) for z in range(15,56)],fold=.60)
        self.use('shin'+l)
        self.pad((7,y,49),(8,15,18),'Underlay',.64)
        self.pad((10,y,49),(4,13,14),'Guard',.7)
        for z in (45,48,51,54):self.pad((12,y,z),(.9,10,1),'RubberLip')
        self.pad((0,y,39),(17,16,3),'Underlay',.8)
        self.link('boot'+l,'shin'+l,(0,y,10))
        self.pad((0,y,13),(16,14,18),'Guard',.82)
        self.pad((5,y,6),(29,14,10),'Guard',.64)
        self.pad((5,y,2),(30,15,4),'RubberLip')
        for j in range(5):
            self.cord((9,y-4,10+j*2),(8,y+4,12+j*2),.45)
            self.cord((9,y+4,10+j*2),(8,y-4,12+j*2),.45)
        y=21*s
        self.link('arm'+l,'spine',(0,y,146))
        self.profile(0,y,[(z,7.6+.05*(z-115),7.5+.05*(z-115)) for z in range(113,147)]+[(150,8,8),(154,5,5),(155,2,2)],fold=.42)
        self.pad((0,y+s*8,136),(13,3,15),'Cordura')
        for j in range(3):self.bar((0,y+s*9.6,138-j*2),(9,.4,1),'Inlay')
        self.link('elbow'+l,'arm'+l,(0,y,114))
        self.use('elbow'+l,('arm'+l,114))
        self.profile(0,y,[(z,5+.094*(z-85),5+.094*(z-85)) for z in range(83,118)],fold=.46)
        self.use('elbow'+l)
        self.pad((0,y,93),(13,13,3),'Underlay',.85)
        self.pad((0,y+s*6,93),(5,2.4,5),'Oxide')
        self.pad((0,y+s*7,93),(4,1,4),'Visor')
        self.pad((0,y,88),(12,12,6),'Guard',.85)
        self.pad((0,y,113),(16,16,10),'Cordura',.82)
    def geometry(self):
        self.uniform()
        self.link('weapon','spine',(0,0,0))
        self.link('muzzle','weapon',(79,0,-7.6))
        self.link('mag','weapon',(31,0,-14))
        rifle(self,lambda name:self.use('mag' if name.startswith('magazine') else 'weapon'))
        self.use('weapon');optic(self)
        for l,pt in [('L',(42,7.7,-13)),('R',(13,-5.6,-18))]:
            self.link('palm'+l,'elbow'+l,pt)
            glove(self,l=='L',lambda *_:None)
    def pose(self,f):
        walk=65<=f<=95
        run=100<=f<=120
        phase=2*pi*((f-65)/30 if walk else (f-100)/20 if run else 0)
        sway=sin(phase)
        scan=sin(f*pi/30) if f<60 else 0
        ready=smooth((f-125)/15)
        shot=at(f,[(145,0),(146,1),(150,0),(295,0),(296,1),(301,0)])
        load=at(f,[(155,0),(166,1),(201,1),(215,0)])
        reach=at(f,[(156,0),(169,1),(200,1),(214,0)])
        pull=at(f,[(170,0),(181,1),(186,1),(198,0)])
        hurt=at(f,[(220,0),(223,1),(231,0)])
        down=smooth((f-235)/33) if f<=271 else 0
        bent=smooth((f-275)/15)
        drop=around((0,0,94),R(0,-89*down,-14*down))
        fall=T((-34*down,7*down,-77*down))@drop
        pelvis=V((-11*bent,2*sway,94-33*bent+(2.6 if run else 1.4)*sin(2*phase)))
        hip=T(pelvis-V((0,0,94)))
        body=hip@around((0,0,100),R(-4*hurt,7+7*run+9*bent-18*hurt,4*sway+8*scan+11*load))
        head=body@around((1,0,153),R(0,-6-6*bent+10*hurt,18*scan+7*load))
        weapon=body@T((6-4*shot,-9,145+17*ready+1.3*scan-5*load+4*bent))@R(32*load,14-22*ready-6*shot-8*bent+4*sway+19*load-34*down,6+20*load+52*down)
        mag=weapon@T((4*pull,3*pull,-21*pull))
        mats={'root':Matrix.Identity(4),'hips':hip,'spine':body,'head':head,'weapon':weapon,'mag':mag,'muzzle':weapon}
        for l,s in [('L',1),('R',-1)]:
            a=pelvis+V((0,11*s,0))
            step=phase+(0 if s==1 else pi)
            stride=32 if run else 22 if walk else 0
            foot=V((s*(7+8*bent)+stride*cos(step),s*(13+4*bent),10+max(0,-sin(step))*(20 if run else 12)))
            knee=hinge(a,foot,(1,.25*s,0),45)
            y=11*s
            mats['thigh'+l]=seg((0,y,94),(0,y,52),a,knee)
            mats['shin'+l]=seg((0,y,52),(0,y,10),knee,foot)
            mats['boot'+l]=T(foot)@R(0,20*max(0,-sin(step)),9*s)@T((0,-y,-10))
            hand=mag@T((-14*reach,0,-13*reach))@around((47.8,0,-9.8),R(0,-72*reach,0)) if s==1 else weapon
            y=21*s
            shoulder=body@V((0,y,146))
            wrist=hand@V((42,7.7,-13) if s==1 else (13,-5.6,-18))
            elbow=hinge(shoulder,wrist,(-.32,s*.54,-1),31)
            mats['arm'+l]=seg((0,y,146),(0,y,114),shoulder,elbow)
            mats['elbow'+l]=seg((0,y,114),(0,y,85),elbow,wrist)
            mats['palm'+l]=hand
        if f in self.clips:
            drive(mats,self.clips[f],f)
        for k,(parent,_,_) in self.bones.items():
            b=self.rig.pose.bones[k]
            rest=self.rest[k]
            local=mats[parent].inverted()@mats[k] if parent else fall
            m=rest.inverted()@local@rest
            b.location=m.translation
            q=m.to_quaternion()
            if q.dot(b.rotation_quaternion)<0:q.negate()
            b.rotation_quaternion=q
            for key in ('location','rotation_quaternion'):b.keyframe_insert(key,frame=f,group=k)

def build(Model):
    import sys
    if '--showcase' in sys.argv:
        from sentry_showcase import sample, Review
        cls=Review
        clips=sample()
    else:
        cls=Officer
        clips=library()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene
    sc.render.fps=30;sc.frame_start=0;sc.frame_end=max(clips)
    Officer.box=Model.box;Officer.tube=Model.tube
    obj=cls();obj.clips=clips;obj.geometry()
    sc.unit_settings.scale_length=.01
    obj.bind()
    for f in range(sc.frame_end+1):obj.pose(f)
    sc.frame_set(0)
    bpy.ops.wm.save_as_mainfile(filepath=str(Path('Sentry.blend').resolve()),compress=True)
    bpy.ops.export_scene.fbx(filepath=str(Path('scene/Ridge/Art/SK_Sentry.fbx').resolve()),use_selection=True,
        object_types={'ARMATURE','MESH'},use_mesh_modifiers=False,add_leaf_bones=False,
        axis_forward='-Y',axis_up='Z',use_space_transform=False,mesh_smooth_type='FACE',
        bake_anim=True,bake_anim_use_all_actions=False,bake_anim_use_nla_strips=False,
        bake_anim_simplify_factor=0,bake_anim_step=1)
